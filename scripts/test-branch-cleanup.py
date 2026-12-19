"""Exercise branch cleanup against isolated repositories and local bare remotes."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLEANUP = Path(__file__).resolve().parents[1] / (
    "plugins/asp-git/skills/asp-branch-cleanup/scripts/cleanup.py"
)


class BranchCleanupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repo = self.root / "primary checkout"
        self.origin = self.root / "origin.git"
        self.env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        self.env.update(
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_TERMINAL_PROMPT="0",
            XDG_CONFIG_HOME=str(self.root / "config"),
        )
        self.git("init", "-q", "-b", "main", self.repo, cwd=self.root)
        self.git("init", "-q", "--bare", "-b", "main", self.origin, cwd=self.root)
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        (self.repo / ".gitignore").write_text("cache/\n")
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "Initial commit")
        self.git("remote", "add", "origin", self.origin)
        self.git("push", "-q", "origin", "main")
        self.git("remote", "set-head", "origin", "main")

    def git(self, *args, cwd=None):
        result = subprocess.run(
            ["git", *args], cwd=cwd or self.repo, env=self.env, text=True, capture_output=True
        )
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout.strip()

    def cleanup(self, *args, checkout=None):
        result = subprocess.run(
            [sys.executable, CLEANUP, checkout or self.repo, "--remote", "origin", "--base", "main", *args],
            cwd=self.root, env=self.env, text=True, capture_output=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertTrue(result.stdout.strip())
        return result.stdout

    def report(self, output, expected):
        self.assertEqual(expected, output.splitlines()[0], output)

    def topic(self, name, *, squash=False):
        self.git("switch", "-qc", name)
        file = name.replace("/", "-") + ".txt"
        (self.repo / file).write_text(name + "\n")
        self.git("add", file)
        self.git("commit", "-qm", name)
        head = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "main")
        if squash:
            self.git("merge", "-q", "--squash", name)
            self.git("commit", "-qm", "Squash " + name)
        else:
            self.git("merge", "-q", "--no-ff", "-m", "Merge " + name, name)
        return head, self.git("rev-parse", "HEAD")

    def worktree(self, branch, *options):
        path = self.root / (branch.replace("/", "-") + " checkout")
        self.git("worktree", "add", "-q", *options, path, branch)
        return path

    def publish(self, *branches):
        self.git("push", "-q", "origin", "main", *branches)

    def heads(self, cwd=None):
        rows = self.git("for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads", cwd=cwd)
        return dict(row.split() for row in rows.splitlines())

    def test_cleanup_removes_confirmed_merged_refs_and_idle_worktree(self):
        self.topic("done")
        tree = self.worktree("done")
        self.publish("done")

        self.report(self.cleanup("--apply"), "removed local=1 remote=1 worktrees=1")
        self.assertEqual({"main"}, set(self.heads()))
        self.assertEqual({"main"}, set(self.heads(self.origin)))
        self.assertFalse(tree.exists())

    def test_fresh_branch_and_worktree_survive_even_after_base_advances(self):
        base = self.git("rev-parse", "main")
        self.git("branch", "feat/next")
        self.git("branch", "--copy", "main", "feat/copied")
        tree = self.worktree("feat/next")
        self.topic("done")
        self.publish("feat/next", "feat/copied", "done")
        self.assertIn("feat/next", self.git("branch", "--merged", "main"))

        output = self.cleanup("--apply")
        self.report(output, "removed local=1 remote=1 worktrees=0")
        self.assertIn("feat/next", output)
        for branch in ("feat/next", "feat/copied"):
            self.assertEqual(base, self.heads()[branch])
            self.assertEqual(base, self.heads(self.origin)[branch])
        self.assertEqual(base, self.git("rev-parse", "HEAD", cwd=tree))

    def test_explicit_merge_evidence_allows_a_remote_only_branch(self):
        head, landed = self.topic("done")
        self.publish("done")
        self.git("branch", "-d", "done")

        self.report(self.cleanup("--apply"), "removed local=0 remote=0 worktrees=0")
        self.assertEqual(head, self.heads(self.origin)["done"])
        self.report(
            self.cleanup("--apply", "--landed", "done", head, landed),
            "removed local=0 remote=1 worktrees=0",
        )
        self.assertNotIn("done", self.heads(self.origin))

    def test_squash_requires_evidence_for_exact_head_and_landed_commit(self):
        head, landed = self.topic("squash", squash=True)
        tree = self.worktree("squash")
        self.publish("squash")

        wrong_head = self.cleanup("--apply", "--landed", "squash", landed, landed)
        self.report(wrong_head, "removed local=0 remote=0 worktrees=0")
        self.assertEqual(head, self.heads()["squash"])
        self.assertEqual(head, self.heads(self.origin)["squash"])
        self.assertTrue(tree.is_dir())

        wrong_result = self.cleanup("--apply", "--landed", "squash", head, head)
        self.report(wrong_result, "removed local=0 remote=0 worktrees=0")
        output = self.cleanup("--apply", "--landed", "squash", head, landed)
        self.report(output, "removed local=1 remote=1 worktrees=1")
        self.assertNotIn("squash", self.heads())
        self.assertNotIn("squash", self.heads(self.origin))
        self.assertFalse(tree.exists())

    def test_keeps_protected_and_open_refs(self):
        self.topic("stable")
        self.topic("open")
        tree = self.worktree("open")
        self.publish("stable", "open")
        before = (self.heads(), self.heads(self.origin))

        output = self.cleanup("--apply", "--keep", "stable", "--keep", "open")
        self.report(output, "removed local=0 remote=0 worktrees=0")
        self.assertEqual(before, (self.heads(), self.heads(self.origin)))
        self.assertTrue(tree.is_dir())

    def test_keeps_current_locked_dirty_and_ignored_worktrees(self):
        for branch in ("current", "locked", "dirty", "ignored", "done"):
            self.topic(branch)
        current = self.worktree("current")
        locked = self.worktree("locked", "--lock")
        dirty = self.worktree("dirty")
        ignored = self.worktree("ignored")
        done = self.worktree("done")
        self.git("config", "status.showUntrackedFiles", "no")
        (dirty / "notes.txt").write_text("untracked\n")
        (ignored / "cache").mkdir()
        (ignored / "cache" / "notes.txt").write_text("ignored\n")
        (self.repo / ".gitignore").write_text("cache/\nlocal/\n")
        self.publish()
        before = self.heads()

        output = self.cleanup("--apply", checkout=current)
        self.report(output, "removed local=1 remote=0 worktrees=1")
        self.assertEqual({name: sha for name, sha in before.items() if name != "done"}, self.heads())
        self.assertEqual("current", self.git("branch", "--show-current", cwd=current))
        self.assertTrue(locked.is_dir())
        self.assertIn("\nlocked", self.git("worktree", "list", "--porcelain"))
        self.assertEqual("untracked\n", (dirty / "notes.txt").read_text())
        self.assertEqual("ignored\n", (ignored / "cache" / "notes.txt").read_text())
        self.assertEqual("cache/\nlocal/\n", (self.repo / ".gitignore").read_text())
        self.assertFalse(done.exists())

    def test_preview_and_local_only_preserve_remote_and_worktrees(self):
        self.topic("free")
        self.topic("checked-out")
        tree = self.worktree("checked-out")
        self.publish("free", "checked-out")
        all_refs = self.git("for-each-ref")
        remote = self.heads(self.origin)
        trees = self.git("worktree", "list", "--porcelain")

        self.report(self.cleanup(), "preview local=2 remote=2 worktrees=1")
        self.assertEqual(all_refs, self.git("for-each-ref"))
        self.assertEqual(remote, self.heads(self.origin))
        self.assertEqual(trees, self.git("worktree", "list", "--porcelain"))

        self.report(self.cleanup("--apply", "--only", "local"), "removed local=1 remote=0 worktrees=0")
        self.assertEqual({"main", "checked-out"}, set(self.heads()))
        self.assertEqual(remote, self.heads(self.origin))
        self.assertEqual(trees, self.git("worktree", "list", "--porcelain"))
        self.assertTrue(tree.is_dir())

    def test_hidden_tracked_edits_survive_a_clean_status(self):
        for branch, flag in (("hidden", "--assume-unchanged"), ("sparse", "--skip-worktree")):
            self.topic(branch)
            tree = self.worktree(branch)
            self.git("update-index", flag, ".gitignore", cwd=tree)
            (tree / ".gitignore").write_text("private changes\n")
            self.assertEqual("", self.git("status", "--porcelain", cwd=tree))
        self.publish()
        self.report(self.cleanup("--apply"), "removed local=0 remote=0 worktrees=0")
        for branch in ("hidden", "sparse"):
            file = self.root / (branch + " checkout") / ".gitignore"
            self.assertEqual("private changes\n", file.read_text())

    def test_local_delete_rejects_stale_sha(self):
        head, _ = self.topic("moved")
        self.git("switch", "-q", "moved")
        self.git("commit", "--allow-empty", "-qm", "Continue work")
        self.git("switch", "-q", "main")
        before = self.heads()
        # Inject the stale plan directly at the delete boundary, with real Git ref locking.
        subprocess.run(
            [sys.executable, "-c", "import runpy,sys; runpy.run_path(sys.argv[1])"
             "['delete_local']({'moved': sys.argv[2]})", CLEANUP, head],
            cwd=self.repo, env=self.env, check=True,
        )
        self.assertEqual(before, self.heads())

    def test_remote_race_does_not_delete_new_tip_or_block_other_deletions(self):
        self.topic("moved")
        self.topic("done")
        self.publish("moved", "done")
        hook = self.repo / ".git/hooks/pre-push"
        hook.write_text(
            "#!/bin/sh\n"
            "echo push >> .git/pushes\n"
            'git --git-dir="../origin.git" update-ref refs/heads/moved refs/heads/main\n'
        )
        hook.chmod(0o755)
        output = self.cleanup("--only", "remote", "--apply")
        self.report(output, "removed local=0 remote=1 worktrees=0")
        self.assertEqual("push\n", (self.repo / ".git/pushes").read_text())
        self.assertIn("remote moved", output)
        self.assertEqual(self.heads()["main"], self.heads(self.origin)["moved"])
        self.assertNotIn("done", self.heads(self.origin))

    def test_detached_requires_exact_idle_evidence_and_only_deletes_worktree(self):
        head, _ = self.topic("done")
        tree = self.worktree("done", "--detach")
        self.publish("done")
        args = ["--only", "worktrees", "--apply"]
        self.report(self.cleanup(*args), "removed local=0 remote=0 worktrees=0")
        self.assertTrue(tree.exists())
        self.report(self.cleanup(*args, "--idle", tree, head), "removed local=0 remote=0 worktrees=1")
        self.assertFalse(tree.exists())
        self.assertEqual(head, self.heads()["done"])
        self.assertEqual(head, self.heads(self.origin)["done"])

    def test_local_and_remote_tips_are_classified_independently(self):
        head, _ = self.topic("advanced")
        self.publish("advanced")
        self.git("switch", "-q", "advanced")
        self.git("commit", "-qm", "New local work", "--allow-empty")
        local_tip = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "main")

        self.assertEqual(head, self.heads(self.origin)["advanced"])
        self.report(self.cleanup("--apply"), "removed local=0 remote=1 worktrees=0")
        self.assertEqual(local_tip, self.heads()["advanced"])
        self.assertNotIn("advanced", self.heads(self.origin))


if __name__ == "__main__":
    unittest.main()
