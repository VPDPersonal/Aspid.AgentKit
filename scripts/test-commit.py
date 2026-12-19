"""Exercise commit context against local repositories and push destinations."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


CONTEXT = Path(__file__).resolve().parents[1] / (
    "plugins/asp-git/skills/asp-commit/scripts/ctx.sh"
)


class CommitContextTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.path = Path(scratch.name)
        self.repo = self.path / "worktree with spaces"
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(HOME=str(self.path), XDG_CONFIG_HOME=str(self.path / "config"),
                        GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q", "-b", "stable", self.repo, cwd=self.path)
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("commit", "-qm", "Initial commit", "--allow-empty")

    def git(self, *args, cwd=None):
        return self.run_command("git", *args, cwd=cwd or self.repo, check=True).stdout.strip()

    def run_command(self, *args, cwd, check=False):
        return subprocess.run(
            args, cwd=cwd, env=self.env, text=True, capture_output=True, check=check
        )

    def context(self, *args):
        return self.run_command("sh", CONTEXT, *args, cwd=self.path)

    def test_requires_explicit_worktree_and_propagates_git_failure(self):
        self.assertEqual(2, self.context().returncode)
        context = self.context(self.path)
        self.assertNotEqual(0, context.returncode)
        self.assertEqual("", context.stdout)

    def test_explicit_target_wins_over_inherited_git_environment(self):
        self.env.update(GIT_DIR=str(self.repo / ".git"), GIT_WORK_TREE=str(self.repo))
        self.assertNotEqual(0, self.context(self.path).returncode)

    def test_nested_directory_preserves_quoted_names_and_untracked_status(self):
        self.git("config", "status.showUntrackedFiles", "no")
        nested = self.repo / "nested"
        nested.mkdir()
        (nested / "tracked.txt").touch()
        self.git("add", "--", "nested/tracked.txt")
        self.git("commit", "-qm", "Track a nested file")
        (nested / "odd\nname [x].txt").touch()
        context = self.context(nested)
        self.assertEqual(0, context.returncode, context.stderr)
        self.assertIn(f"WORKTREE {self.repo.resolve()}\n", context.stdout)
        self.assertIn('? "nested/odd\\nname [x].txt"\n', context.stdout)
        self.assertIn("# branch.head stable\n", context.stdout)

    def test_remote_facts_and_credential_redaction(self):
        origin = self.path / "origin.git"
        fork = self.path / "fork.git"
        for remote, path in (("origin", origin), ("fork", fork)):
            self.git("init", "-q", "--bare", "-b", "stable", path, cwd=self.path)
            self.git("remote", "add", remote, path)
            self.git("push", remote, "stable")
            self.git("remote", "set-head", remote, "stable")
        self.git("branch", "--set-upstream-to=origin/stable")
        self.git("config", "remote.pushDefault", "fork")
        self.git("config", "push.default", "current")
        context = self.context(self.repo)
        self.assertEqual(0, context.returncode, context.stderr)
        self.assertIn("GIT_PUSH_REMOTE fork\n", context.stdout)
        self.assertIn("PUSH_TRACKING_REF refs/remotes/fork/stable\n", context.stdout)
        self.assertIn("CACHED_DEFAULT_REF refs/remotes/fork/stable\n", context.stdout)
        self.assertIn("CACHED_DEFAULT_REF refs/remotes/origin/stable\n", context.stdout)
        self.assertIn("# branch.upstream origin/stable\n", context.stdout)
        self.git("config", "branch.stable.pushRemote", "https://fake:secret@example.invalid/repo")
        context = self.context(self.repo)
        self.assertEqual(0, context.returncode, context.stderr)
        self.assertNotIn("fake:secret", context.stdout + context.stderr)
        self.assertNotIn("GIT_PUSH_REMOTE", context.stdout)

    def test_worktree_path_with_trailing_newline(self):
        renamed = self.repo.with_name("worktree\n")
        self.repo.rename(renamed)
        context = self.context(renamed)
        self.assertEqual(0, context.returncode, context.stderr)
        self.assertIn("WORKTREE (path contains a newline)\n", context.stdout)
        self.assertIn("# branch.head stable\n", context.stdout)

    def test_linked_worktree_reports_operation_without_branch_decision(self):
        linked = self.path / "linked"
        self.git("worktree", "add", "-q", "-b", "claude/example", linked)
        git_dir = Path(self.git("rev-parse", "--absolute-git-dir", cwd=linked))
        (git_dir / "sequencer").mkdir()
        context = self.context(linked)
        self.assertEqual(0, context.returncode, context.stderr)
        self.assertIn("OPERATION sequencer\n", context.stdout)
        self.assertIn("# branch.head claude/example\n", context.stdout)
        self.assertNotIn("BRANCH rename", context.stdout)

    def test_detached_and_unborn_worktrees(self):
        self.git("switch", "-q", "--detach")
        context = self.context(self.repo)
        self.assertEqual(0, context.returncode, context.stderr)
        self.assertIn("# branch.head (detached)\n", context.stdout)
        self.git("switch", "-q", "--orphan", "unborn")
        context = self.context(self.repo)
        self.assertEqual(0, context.returncode, context.stderr)
        self.assertIn("# branch.oid (initial)\n", context.stdout)
        self.assertIn("# branch.head unborn\n", context.stdout)


if __name__ == "__main__":
    unittest.main()
