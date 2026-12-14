"""Check new-PR context in temporary Git repositories without a GitHub connection."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugins/asp-git/skills/asp-pr/scripts/ctx.sh"
REPO = "github.company.invalid/org/project"
HEAD_BRANCH = "fix/publish"
STUB = """
import json
import os
import sys

args = sys.argv[1:]
with open(os.environ["TEST_GH_LOG"], "a") as log:
    log.write(json.dumps(args) + "\\n")

if args[:2] == ["repo", "view"]:
    if os.environ.get("TEST_GH_FAIL") == "repo":
        sys.exit(1)
    if os.environ.get("TEST_GH_EMPTY"):
        print("https://github.company.invalid/org/project")
    else:
        print("https://github.company.invalid/org/project stable")
elif args[0] == "api":
    if os.environ.get("TEST_GH_FAIL") == "api":
        sys.exit(1)
    head = os.environ.get("TEST_GH_HEAD", "fix/publish")
    if os.environ.get("TEST_GH_EXISTING") and f"head=my-fork:{head}" in args:
        print(json.dumps(dict(number=12, state="open", draft=True, base="release/1.2",
                              url="https://github.company.invalid/org/project/pull/12",
                              headRepo="my-fork/project", headRef=head,
                              headSha="123abc"), separators=(",", ":")))
else:
    sys.exit(2)
"""


class PullRequestContext(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.sandbox = Path(temporary.name).resolve()
        self.repo = self.sandbox / "test worktree"
        self.bin = self.sandbox / "bin"
        self.bin.mkdir()
        self.log = self.sandbox / "gh.jsonl"
        (self.bin / "git").symlink_to(shutil.which("git"))
        gh = self.bin / "gh"
        gh.write_text(f"#!{sys.executable}\n{STUB}")
        gh.chmod(0o755)
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith(("GIT_", "GH_", "TEST_GH_"))}
        self.env.update(HOME=str(self.sandbox), XDG_CONFIG_HOME=str(self.sandbox / "config"),
                        PATH=f"{self.bin}:/bin:/usr/bin", GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull, TEST_GH_LOG=str(self.log))
        self.git("init", "-q", "-b", "stable", str(self.repo), cwd=self.sandbox)
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "Initial", "--allow-empty")
        self.git("switch", "-qc", HEAD_BRANCH)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env,
                              capture_output=True, text=True, check=True).stdout.strip()

    def context(self, *args, status=0):
        result = subprocess.run(["/bin/sh", SCRIPT, *args], cwd=self.sandbox, env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        return result.stdout.splitlines()

    def requests(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def test_require_explicit_worktree(self):
        self.assertEqual([], self.context(status=2))
        self.assertEqual([], self.context(self.sandbox, status=1))
        self.assertEqual([], self.requests())

    def test_target_is_not_overridden_by_git_environment(self):
        self.env["GIT_DIR"] = str(self.repo / ".git")
        self.env["GIT_WORK_TREE"] = str(self.repo)
        self.assertEqual([], self.context(self.sandbox, status=1))
        self.assertEqual([], self.requests())

    def test_uses_remote_default_even_with_stale_tracking_and_sibling(self):
        self.git("remote", "add", "origin", "https://github.com/someone/fork.git")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.git("branch", "sibling")
        self.assertEqual([
            f"HEAD {HEAD_BRANCH} {self.git('rev-parse', 'HEAD')}",
            f"REPO {REPO}",
            "DEFAULT_BRANCH stable",
            "BASE_CANDIDATE stable default",
            "PR unknown head-owner-unspecified",
        ], self.context(self.repo))
        request, = self.requests()
        self.assertEqual(request[:3], ["repo", "view", "--json"])

    def test_base_candidate_precedence(self):
        self.git("config", f"branch.{HEAD_BRANCH}.gh-merge-base", "release/1.2")
        self.assertIn("BASE_CANDIDATE release/1.2 config", self.context(self.repo))
        self.assertIn("BASE_CANDIDATE integration explicit",
                      self.context(self.repo, REPO, "", "integration"))
        self.assertIn("BASE unknown invalid-explicit",
                      self.context(self.repo, REPO, "", "invalid ref", status=1))

    def test_existing_fork_pr_reports_its_structured_base(self):
        self.env["TEST_GH_EXISTING"] = "1"
        result = self.context(self.repo, REPO, "my-fork", "", HEAD_BRANCH)
        self.assertIn("BASE_CANDIDATE stable default", result)
        match, = (json.loads(line.removeprefix("PR ")) for line in result if line.startswith("PR {"))
        self.assertEqual(match["base"], "release/1.2")
        self.assertEqual(match["headRef"], HEAD_BRANCH)
        self.assertEqual(match["headRepo"], "my-fork/project")
        self.assertEqual(match["headSha"], "123abc")
        repo, lookup = self.requests()
        self.assertEqual(repo[:3], ["repo", "view", REPO])
        self.assertEqual(lookup[:7], ["api", "--hostname", "github.company.invalid", "--method",
                                      "GET", "--paginate", "repos/org/project/pulls"])
        self.assertIn("head=my-fork:fix/publish", lookup)
        query = lookup[lookup.index("--jq") + 1]
        self.assertIn(".base.ref", query)
        self.assertNotIn(".title", query)
        self.assertNotIn(".body", query)

    def test_no_pr_and_api_failure_are_distinct(self):
        self.assertIn("PR none", self.context(self.repo, REPO, "org", "", HEAD_BRANCH))
        self.env["TEST_GH_FAIL"] = "api"
        self.assertIn("PR unknown lookup-failed", self.context(self.repo, REPO, "org", "", HEAD_BRANCH))

    def test_lookup_uses_published_name_after_a_one_off_push(self):
        self.git("switch", "--detach", "-q")
        self.env.update(TEST_GH_EXISTING="1", TEST_GH_HEAD="published-topic")
        result = self.context(self.repo, REPO, "my-fork", "", "published-topic")
        self.assertTrue(result[0].startswith("HEAD detached "))
        match, = (json.loads(line.removeprefix("PR ")) for line in result if line.startswith("PR {"))
        self.assertEqual(match["headRef"], "published-topic")
        self.assertIn("head=my-fork:published-topic", self.requests()[1])

    def test_configured_push_refspec_requires_verified_remote_branch(self):
        self.git("config", "remote.origin.push", "HEAD:refs/heads/published-topic")
        self.env.update(TEST_GH_EXISTING="1", TEST_GH_HEAD="published-topic")
        result = self.context(self.repo, REPO, "my-fork")
        self.assertIn("PR unknown head-branch-unspecified", result)
        self.assertEqual(len(self.requests()), 1)
        result = self.context(self.repo, REPO, "my-fork", "", "published-topic")
        self.assertTrue(result[0].startswith(f"HEAD {HEAD_BRANCH} "))
        self.assertTrue(any(line.startswith("PR {") for line in result))
        self.assertIn("head=my-fork:published-topic", self.requests()[-1])

    def test_invalid_published_branch_stops_before_remote_lookup(self):
        result = self.context(self.repo, REPO, "org", "", "invalid ref", status=2)
        self.assertIn("PR unknown invalid-head-branch", result)
        self.assertEqual([], self.requests())

    def test_repo_lookup_failure_keeps_only_config_candidate(self):
        self.git("config", f"branch.{HEAD_BRANCH}.gh-merge-base", "release/1.2")
        self.env["TEST_GH_FAIL"] = "repo"
        self.assertEqual([
            "REPO unknown lookup-failed", "PR unknown repository-unresolved",
            "BASE_CANDIDATE release/1.2 config",
        ], self.context(self.repo)[1:])
        self.assertEqual(len(self.requests()), 1)

    def test_empty_remote_and_detached_head(self):
        self.env["TEST_GH_EMPTY"] = "1"
        self.git("switch", "--detach", "-q")
        lines = self.context(self.repo, REPO, "my-fork")
        self.assertTrue(lines[0].startswith("HEAD detached "))
        self.assertEqual(lines[-2:], ["BASE unknown no-default", "PR unknown head-branch-unspecified"])
        self.assertEqual(len(self.requests()), 1)

    def test_unborn_and_ambiguous_name(self):
        self.git("tag", HEAD_BRANCH)
        self.assertTrue(self.context(self.repo)[0].startswith(f"HEAD {HEAD_BRANCH} "))
        self.git("switch", "--orphan", "fresh")
        self.assertEqual(self.context(self.repo, REPO, "org")[0], "HEAD fresh unborn")

    def test_without_gh(self):
        (self.bin / "gh").unlink()
        self.env["PATH"] = str(self.bin)
        self.assertEqual([
            "REPO unknown gh-unavailable", "PR unknown gh-unavailable",
            "BASE unknown repository-unresolved",
        ], self.context(self.repo)[1:])


if __name__ == "__main__":
    unittest.main()
