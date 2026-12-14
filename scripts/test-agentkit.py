"""Run the AgentKit CLI against isolated home and project directories."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "asp-agentkit/scripts/asp-agentkit"
GIT_SKILLS = {"asp-branch", "asp-branch-cleanup", "asp-commit", "asp-pr", "asp-pr-merge"}


class AgentKit(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.project = self.home / "My Project"
        self.project.mkdir()
        (self.project / ".git").mkdir()
        self.shared = self.project / ".agents/skills"
        self.claude = self.project / ".claude/skills"

    def run_cli(self, *args, status=0, tool=SCRIPT):
        result = subprocess.run([tool, *args], cwd=self.project, text=True, capture_output=True,
                                env=dict(os.environ, HOME=str(self.home)))
        self.assertEqual(status, result.returncode, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_setup_and_project(self):
        self.run_cli("--setup")
        self.run_cli("--setup")
        tool = self.home / ".local/bin/asp-agentkit"
        self.assertTrue((self.home / ".agents/skills/asp-agentkit/SKILL.md").samefile(SCRIPT.parents[1] / "SKILL.md"))
        self.assertIn("asp-branch", self.run_cli("--list", tool=tool))
        self.run_cli("git", "--check", status=1, tool=tool)
        self.assertEqual([".git"], os.listdir(self.project))
        self.run_cli("git", tool=tool)
        self.assertFalse((self.project / "skills-lock.json").exists())
        for folder in (self.shared, self.claude):
            self.assertEqual(GIT_SKILLS, set(os.listdir(folder)))
            for skill in folder.iterdir():
                self.assertFalse(skill.is_symlink())
                self.assertTrue((skill / "SKILL.md").is_file())
            self.assertTrue((folder / "asp-pr/scripts/ctx.sh").is_file())
        self.assertEqual(2 * len(GIT_SKILLS), self.run_cli("git", "--check").count("current"))
        self.assertEqual(2 * len(GIT_SKILLS), self.run_cli("git").count("current"))

    def test_merge_skill_installs_independently(self):
        self.run_cli("asp-pr-merge")
        for folder in (self.shared, self.claude):
            self.assertEqual(["asp-pr-merge"], os.listdir(folder))
            self.assertTrue((folder / "asp-pr-merge/SKILL.md").is_file())
        self.run_cli("asp-pr-merge", "--check")

    def test_local_copy_reports_unlocked_status_and_preserves_project_lock(self):
        lock = self.project / "skills-lock.json"
        original = '{"version":2,"skills":{"other":{"source":"owner/repo"}}}'
        lock.write_text(original)
        for args, code in ((["--check"], 1), ([], 0), (["--check"], 0)):
            output = self.run_cli("asp-csharp-style", *args, status=code)
            self.assertIn("skills-lock.json", output)
            self.assertIn("skills add", output)
            self.assertEqual(original, lock.read_text())
            if code == 1:
                self.assertFalse(self.shared.exists())
        self.assertTrue((self.shared / "asp-csharp-style/SKILL.md").is_file())
        self.assertFalse((self.shared / "asp-xmldoc").exists())

    def test_git_helpers_in_portable_copies(self):
        self.run_cli("git", "-a", "codex")
        paths = [self.shared / skill / "scripts/check-length.sh" for skill in ("asp-commit", "asp-pr")]
        self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())
        for length, code in ((72, 0), (73, 1)):
            result = subprocess.run(["sh", paths[0], "x" * length], capture_output=True)
            self.assertEqual(code, result.returncode)
        for skill in GIT_SKILLS:
            folder = self.shared / skill
            for file in [folder / "SKILL.md", *folder.glob("references/*.md")]:
                for target in re.findall(r"(?<!!)\[[^]\n]*\]\(([^)]+)\)", file.read_text()):
                    if "://" not in target and not target.startswith("#"):
                        path = (file.parent / target.split("#")[0]).resolve()
                        self.assertIn(folder, path.parents)
                        self.assertTrue(path.is_file(), target)

    def test_setup_preserves_existing_tool(self):
        path = self.home / ".local/bin/asp-agentkit"
        path.parent.mkdir(parents=True)
        path.write_text("custom")
        self.run_cli("--setup", status=2)
        self.assertEqual("custom", path.read_text())
        self.assertFalse((self.home / ".agents").exists())

    def test_select_clients_and_skills(self):
        self.run_cli("asp-branch", "-a", "claude-code")
        self.assertFalse(self.shared.exists())
        self.assertEqual(["asp-branch"], os.listdir(self.claude))
        self.assertTrue((self.claude / "asp-branch/references/conventions.md").is_file())
        self.run_cli("asp-git", "asp-branch", "-a", "cursor", "-a", "codex")
        self.assertEqual(GIT_SKILLS, set(os.listdir(self.shared)))
        self.assertEqual(["asp-branch"], os.listdir(self.claude))
        self.run_cli("git", "typo", status=2)
        self.assertEqual(["asp-branch"], os.listdir(self.claude))

    def test_modified_skill_prevents_partial_install(self):
        self.run_cli("asp-pr", "-a", "claude-code")
        file = self.claude / "asp-pr/SKILL.md"
        file.write_text("edited")
        self.run_cli("git", status=2)
        self.assertFalse(self.shared.exists())
        self.assertEqual("edited", file.read_text())

    def test_nested_project_and_parent_lock(self):
        nested = self.project / "Unity"
        nested.mkdir()
        lock = self.project / "skills-lock.json"
        for value in ({"asp-pr": {}}, {"alias": {"skillName": "asp-commit"}}):
            original = json.dumps({"skills": value})
            lock.write_text(original)
            self.run_cli("-C", nested, "git", status=2)
            self.assertEqual(original, lock.read_text())
            self.assertFalse(list(nested.iterdir()))
        lock.write_text("invalid")
        self.run_cli("git", status=2)
        self.assertFalse(self.shared.exists())
        lock.unlink()
        self.run_cli("git")
        self.run_cli("-C", nested, "git", status=2)
        self.assertFalse(list(nested.iterdir()))

    def test_shared_and_foreign_links(self):
        self.claude.parent.mkdir()
        self.claude.symlink_to("../.agents/skills")
        self.run_cli("git")
        self.assertTrue((self.claude / "asp-branch").samefile(self.shared / "asp-branch"))
        self.claude.unlink()
        self.claude.mkdir()
        (self.claude / "asp-branch").symlink_to("../../.agents/skills/asp-branch")
        self.run_cli("git")
        (self.claude / "asp-branch").unlink()
        (self.claude / "asp-branch").symlink_to(self.home / "external")
        self.run_cli("git", status=2)
        self.assertFalse((self.home / "external").exists())

    def test_foreign_parent(self):
        self.shared.parent.symlink_to(self.home)
        self.run_cli("git", status=2)
        self.assertFalse((self.home / "skills").exists())
        self.assertFalse(self.claude.exists())

    def test_claude_plugin_only_skips_claude_copies(self):
        self.claude.parent.mkdir()
        settings = self.claude.parent / "settings.json"
        original = json.dumps({"enabledPlugins": {"asp-git@aspid": True}})
        settings.write_text(original)
        self.assertIn("skipped", self.run_cli("git"))
        self.assertEqual(GIT_SKILLS, set(os.listdir(self.shared)))
        self.assertFalse(self.claude.exists())
        local = self.claude.parent / "settings.local.json"
        local.write_text(json.dumps({"enabledPlugins": {"asp-git@aspid": False}}))
        self.run_cli("git")
        self.assertEqual(GIT_SKILLS, set(os.listdir(self.claude)))
        self.assertEqual(original, settings.read_text())

    def test_only_listed_bundles_are_exposed(self):
        kit = self.home / "Kit"
        script = kit / SCRIPT.relative_to(ROOT)
        script.parent.mkdir(parents=True)
        shutil.copy2(SCRIPT, script)
        for name in ("asp-example", "asp-unlisted"):
            folder = kit / "plugins" / name / "skills" / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text("example")
        manifest = kit / ".claude-plugin/marketplace.json"
        manifest.parent.mkdir()
        manifest.write_text(json.dumps({"name": "aspid", "plugins": [
            {"name": "asp-example", "source": "./plugins/asp-example"}]}))
        self.assertNotIn("unlisted", self.run_cli("--list", tool=script))
        self.run_cli("unlisted", tool=script, status=2)
        self.run_cli("example", tool=script)
        self.assertEqual({"asp-example"}, set(os.listdir(self.shared)))

    def test_manifest_consistency(self):
        data = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        seen = set()
        for item in data["plugins"]:
            folder = ROOT / item["source"]
            native = json.loads((folder / "plugin.json").read_text())
            claude = json.loads((folder / ".claude-plugin/plugin.json").read_text())
            self.assertEqual(item["name"], folder.name)
            for key in ("name", "version", "description", "license"):
                self.assertEqual(native[key], claude[key])
            self.assertEqual(item["description"], native["description"])
            for path in (folder / "skills").glob("*/SKILL.md"):
                self.assertNotIn(path.parent.name, seen)
                seen.add(path.parent.name)
                self.assertIn("name: " + path.parent.name, path.read_text().split("---")[1])

    def test_portable_agents_share_one_copy(self):
        self.run_cli("git", "csharp", "readme", "release", "-a", "antigravity", "-a", "antigravity-cli")
        self.assertFalse(self.claude.exists())
        self.assertEqual(10, len(list(self.shared.glob("*/SKILL.md"))))
        self.assertTrue((self.shared / "asp-csharp-style/references/.editorconfig").is_file())
        self.assertTrue((self.shared / "asp-readme/scripts/check_readme.py").is_file())
        self.run_cli("git", "-a", "universal", "--check")
        self.run_cli("mvvm", status=2)
        self.run_cli("collections", status=2)

    def test_plugin_config_preserves_settings(self):
        config = self.project / ".codex/config.toml"
        config.parent.mkdir()
        before = '# Keep this comment\n[features]\nexample = true\n'
        config.write_text(before)
        settings = self.project / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text('{"enabledPlugins":{"other@other":true},"language":"russian"}')
        self.run_cli("--plugins", "git", "release", "--check", status=1)
        self.assertEqual(before, config.read_text())
        self.run_cli("--plugins", "git", "release")
        current = config.read_text()
        self.assertTrue(current.startswith(before))
        self.assertIn('[plugins."asp-git@aspid"]', current)
        self.assertIn('[plugins."asp-release@aspid"]', current)
        self.assertNotIn("asp-csharp", current)
        data = json.loads(settings.read_text())
        self.assertTrue(data["enabledPlugins"]["other@other"])
        self.assertTrue(data["enabledPlugins"]["asp-git@aspid"])
        self.assertEqual("russian", data["language"])
        self.assertEqual(str(ROOT), data["extraKnownMarketplaces"]["aspid"]["source"]["path"])
        self.run_cli("--plugins", "git", "release", "--check")
        self.run_cli("--plugins", "git", "release")
        self.assertEqual(current, config.read_text())
        self.run_cli("git", "-a", "antigravity", status=2)
        self.assertFalse(self.shared.exists())
        self.assertFalse(self.claude.exists())

    def test_plugin_preflight(self):
        config = self.project / ".codex/config.toml"
        settings = self.project / ".claude/settings.json"
        self.run_cli("--plugins", "asp-commit", status=2)
        self.run_cli("--plugins", "git", "-a", "antigravity", status=2)
        lock = self.project / "skills-lock.json"
        lock.write_text('{"skills":{"asp-pr":{}}}')
        self.run_cli("--plugins", "git", status=2)
        lock.unlink()
        self.assertFalse(config.exists())
        self.assertFalse(settings.exists())
        settings.parent.mkdir()
        settings.write_text('{"enabledPlugins":{"asp-git@aspid":false}}')
        self.run_cli("--plugins", "git", status=2)
        self.assertFalse(config.exists())
        settings.unlink()
        config.parent.mkdir()
        config.write_text('[marketplaces.aspid]\nsource_type="git"\n')
        self.run_cli("--plugins", "git", status=2)
        self.assertFalse(settings.exists())
        config.unlink()
        config.symlink_to(self.home / "config")
        self.run_cli("--plugins", "git", status=2)
        self.assertFalse((self.home / "config").exists())
        config.unlink()
        self.run_cli("git", "-a", "antigravity")
        self.run_cli("--plugins", "git", status=2)
        self.assertFalse(config.exists())
        self.assertFalse(settings.exists())


if __name__ == "__main__":
    unittest.main()
