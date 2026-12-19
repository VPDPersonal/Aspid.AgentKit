"""Plan or apply a scoped cleanup using Git facts and caller-verified host evidence."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys


def git(*args, cwd=None, check=True, stdin=""):
    result = subprocess.run(["git", "--no-optional-locks", "--no-replace-objects", *args],
                            cwd=cwd, input=stdin, text=True, errors="surrogateescape",
                            capture_output=True)
    if check and result.returncode:
        raise RuntimeError(f"git {args[0]} failed")
    return result


def local_refs():
    rows = git("for-each-ref", "--format=%(refname:strip=2) %(objectname) %(symref)",
               "refs/heads").stdout.splitlines()
    return {name: sha for name, sha, symref in (row.split(" ", 2) for row in rows) if not symref}


def remote_refs(remote):
    rows = git("ls-remote", "--symref", remote, "HEAD", "refs/heads/*").stdout.splitlines()
    refs, default = {}, None
    for row in rows:
        value, ref = row.split("\t")
        if ref.startswith("refs/heads/"):
            refs[ref[11:]] = value
        elif value.startswith("ref: refs/heads/"):
            default = value[16:]
    if not default or default not in refs:
        raise RuntimeError("Unverified remote default branch")
    return refs, default


def worktrees():
    records = git("worktree", "list", "--porcelain", "-z").stdout.rstrip("\0").split("\0\0")
    result = {}
    for record in records:
        fields = dict((key, value) for key, _, value in
                      (line.partition(" ") for line in record.split("\0")))
        result[Path(fields["worktree"])] = (fields.get("branch", "")[11:], fields.get("HEAD"),
                                             "locked" in fields or "prunable" in fields)
    return result


def authored_tips(names):
    # A fresh branch also passes --merged. Only count commits made since its creation.
    if not names:
        return set()
    refs = "".join(f"refs/heads/{name}\n" for name in names)
    rows = git("log", "-g", "--stdin", "--no-notes", "--format=%gD%x09%H%x09%gs",
               "--grep-reflog=^commit", "--grep-reflog=^Branch: copied ", stdin=refs)
    tips, copied = set(), set()
    for row in rows.stdout.splitlines():
        ref, sha, action = row.split("\t", 2)
        name = ref.partition("@{")[0][11:]
        if action.startswith("Branch: copied "):
            # git branch --copy inherits older reflog entries from its source.
            copied.add(name)
        elif name not in copied and action.startswith("commit"):
            tips.add((name, sha))
    return tips


def candidates(args, local, remote, default):
    base = remote[args.base]
    merged = set(git("for-each-ref", "--merged=" + base, "--format=%(objectname)",
                     "refs/heads", "refs/remotes").stdout.splitlines())
    keep = {*args.keep, default, args.base}
    own = authored_tips(local.keys() - keep)
    landed = set()
    for name, head, result in args.landed:
        if not all(re.fullmatch(f"[0-9a-f]{{{len(base)}}}", sha) for sha in (head, result)):
            raise RuntimeError("Expected full head and merge result SHAs")
        if result not in merged:
            if git("merge-base", "--is-ancestor", result, base, check=False).returncode:
                continue
            merged.add(result)
        landed.add((name, head))
    reasons = {}
    for scope, refs in (("local", local), ("remote", remote)):
        for name, sha in refs.items():
            tip = name, sha
            if name in keep:
                reason = "protected/active"
            elif tip in landed or (sha in merged and tip in own):
                reason = ""
            elif sha in merged:
                reason = "no completion evidence"
            else:
                reason = "not verified merged"
            reasons[scope, name] = reason
    return reasons


def unsafe_tree(path, name, sha):
    operations = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_START",
                  "rebase-apply", "rebase-merge", "sequencer")
    try:
        directory = Path(git("rev-parse", "--absolute-git-dir", cwd=path).stdout.rstrip("\n"))
        if any((directory / op).exists() for op in operations):
            return "operation in progress"
        # Status can hide tracked edits under assume-unchanged or skip-worktree.
        flags = git("ls-files", "-v", "-z", cwd=path).stdout
        if re.search(r"(?:^|\0)[a-zS] ", flags):
            return "hidden index entries"
        status = git("status", "--porcelain=v2", "-z", "--branch", "--no-ahead-behind",
                     "--untracked-files=normal", "--ignored=matching", "--ignore-submodules=none",
                     cwd=path).stdout.split("\0")
    except (OSError, RuntimeError):
        return "unavailable"
    if f"# branch.oid {sha}" not in status or f"# branch.head {name or '(detached)'}" not in status:
        return "checkout changed"
    if any(line and not line.startswith("# ") for line in status):
        return "changes or untracked/ignored files"
    return ""


def clean_trees(args, trees, reasons, local, base):
    kept, removed = {}, set()
    for path, (name, sha, locked) in trees.items():
        reason = reasons.get(("local", name), "unverified branch")
        if not name:
            reason = "detached"
            if (str(path), sha) in args.idle and not git(
                    "merge-base", "--is-ancestor", sha, base, check=False).returncode:
                reason = ""
        if path in (next(iter(trees)), Path.cwd(), args.caller) or path in args.caller.parents:
            reason = "primary/current"
        elif name and local.get(name) != sha:
            reason = "checkout changed"
        elif locked:
            reason = "locked/unavailable"
        elif args.only and args.only != "worktrees":
            reason = "outside scope"
        elif not reason:
            reason = unsafe_tree(path, name, sha)
        if not reason and args.apply:
            if git("worktree", "remove", "--", str(path), check=False).returncode:
                reason = "removal refused"
        if reason:
            kept[path] = reason
        else:
            removed.add(path)
    return kept, removed


def delete_local(targets):
    if not targets:
        return
    # update-ref checks the expected SHA under lock. Exclude worktrees ourselves,
    # including detached checkouts whose original branch is in use by rebase/bisect.
    common = Path(git("rev-parse", "--git-common-dir").stdout.rstrip("\n"))
    for directory in (common, *(common / "worktrees").glob("*")):
        if any((directory / op).exists() for op in ("rebase-merge", "rebase-apply", "BISECT_START")):
            return
    busy = {name for name, _, _ in worktrees().values()}
    deletes = "".join(f"delete refs/heads/{name} {sha}\n" for name, sha in targets.items()
                      if name not in busy)
    if not deletes:
        return
    result = git("update-ref", "--no-deref", "--stdin", stdin=deletes, check=False)
    if not result.returncode:
        keys = git("config", "--local", "--name-only", "--get-regexp", r"^branch\.", check=False)
        configured = {key.rsplit(".", 1)[0] for key in keys.stdout.splitlines()}
        for name in targets.keys() - local_refs().keys():
            if f"branch.{name}" in configured:
                git("config", "--local", "--remove-section", f"branch.{name}", check=False)


def delete_remote(remote, targets):
    if targets:
        leases = [f"--force-with-lease=refs/heads/{name}:{sha}" for name, sha in targets.items()]
        deletes = [f":refs/heads/{name}" for name in targets]
        git("push", "--porcelain", "--no-follow-tags", *leases, remote, *deletes, check=False)


def cleanup(args):
    args.caller = Path.cwd()
    os.chdir(args.worktree)
    os.chdir(git("rev-parse", "--show-toplevel").stdout.rstrip("\n"))
    if args.remote not in git("remote").stdout.splitlines() or args.remote.startswith("-"):
        raise RuntimeError("Expected a configured remote")
    url = git("remote", "get-url", args.remote).stdout
    if url != git("remote", "get-url", "--push", "--all", args.remote).stdout:
        raise RuntimeError("Fetch and push destinations differ")
    if git("config", "--bool", "--get", f"remote.{args.remote}.mirror", check=False).stdout.strip() == "true":
        raise RuntimeError("Refusing a mirror remote")
    remote, default = remote_refs(args.remote)
    if args.base not in remote:
        raise RuntimeError("Missing remote base")
    local, trees = local_refs(), worktrees()
    reasons = candidates(args, local, remote, default)
    kept, removed = clean_trees(args, trees, reasons, local, remote[args.base])
    checked_out = {trees[path][0] for path in kept}
    targets = {"local": {}, "remote": {}}
    for (scope, name), reason in reasons.items():
        if reason:
            continue
        if scope == "local" and name in checked_out:
            reasons[scope, name] = "checked out"
        elif args.only and args.only != scope:
            reasons[scope, name] = "outside scope"
        else:
            targets[scope][name] = (local if scope == "local" else remote)[name]

    if args.apply:
        delete_local(targets["local"])
        delete_remote(args.remote, targets["remote"])
        local = local_refs()
        remote, _ = remote_refs(args.remote)
        trees = worktrees()
        removed.difference_update(trees)
    counts = {}
    lines = []
    for scope, refs in (("local", local), ("remote", remote)):
        planned = targets[scope].keys()
        counts[scope] = len(planned - refs.keys()) if args.apply else len(planned)
        for name, sha in refs.items():
            reason = reasons.get((scope, name)) or ("changed/refused" if args.apply else "remove")
            lines.append(f"{scope} {name} {sha[:12]} {reason}")
    for path, (name, sha, _) in trees.items():
        reason = kept.get(path, "changed/refused" if args.apply else "remove")
        lines.append(f"tree {name or sha} {str(path)!r} {reason}")
    print("removed" if args.apply else "preview", f"local={counts['local']}",
          f"remote={counts['remote']}", f"worktrees={len(removed)}")
    print(*lines, sep="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("worktree", type=Path)
    parser.add_argument("--remote", required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--keep", action="append", default=[])
    parser.add_argument("--landed", nargs=3, action="append", default=[], metavar=("NAME", "HEAD", "RESULT"))
    parser.add_argument("--idle", nargs=2, action="append", default=[], metavar=("PATH", "HEAD"))
    parser.add_argument("--only", choices=("local", "remote", "worktrees"))
    parser.add_argument("--apply", action="store_true")
    options = parser.parse_args()
    options.idle = {(str(Path(path).resolve()), sha) for path, sha in options.idle}
    if any(os.environ.get(key) for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE")):
        parser.error("Clear Git directory and index overrides")
    os.environ.update(GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    try:
        cleanup(options)
    except (OSError, RuntimeError) as error:
        sys.exit(f"Cleanup incomplete: {error}")
