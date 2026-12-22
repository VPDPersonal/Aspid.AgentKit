"""Exercise the portable project docs CLI through its public commands."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = (
    Path(__file__).resolve().parents[1]
    / "plugins/asp-project-docs/skills/asp-project-docs/scripts/asp-project-docs.py"
)
ADR = "docs/decisions/0001-rendering.md"
SPEC = "docs/specs/boarding.md"


class ProjectDocsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="project docs ")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value.encode("utf-8"))

    def document(self, path, *, status="accepted", tags="[rendering]", fields="", body="", crlf=False):
        value = (
            f"---\nstatus: {status}\ndate: 2026-12-21\ntags: {tags}\n{fields}"
            f"---\n# Посадка и графика\n\n{body}\n"
        )
        self.write(path, value.replace("\n", "\r\n") if crlf else value)

    def command(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, str(CLI), *args],
            cwd=self.root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
        )
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout, result.stdout + result.stderr

    def test_templates_validate_after_filling_in_the_date(self):
        for kind, path in (("adr", ADR), ("spec", SPEC)):
            template = CLI.parents[1] / "assets" / f"{kind}.md"
            self.write(path, template.read_text(encoding="utf-8").replace("YYYY-MM-DD", "2026-12-21"))
            self.command("validate")
        out, _ = self.command("search", "--status", "proposed")
        self.assertIn(ADR, out)
        self.assertIn(SPEC, out)

    def test_search_returns_metadata_for_query_tags_or_path(self):
        self.document(ADR, fields='paths: ["Assets/Render Settings/"]\n', crlf=True)
        self.document(SPEC, status="proposed", tags="[boarding]", body="УНИКАЛЬНОЕ правило входа")
        out, _ = self.command(
            "search", "--path", r"Assets\Render Settings\Web.asset",
            "--query", "уникальное", "--tags", "boarding,unknown",
        )
        for text in (ADR, SPEC, "accepted", "proposed", "Посадка и графика"):
            self.assertIn(text, out)
        self.assertNotIn("УНИКАЛЬНОЕ правило входа", out)
        bounded, _ = self.command("search", "--path", "Assets/Render SettingsExtra/Web.asset")
        self.assertNotIn(ADR, bounded)

    def test_path_takes_priority_over_a_shared_tag(self):
        self.document(ADR)
        self.document(SPEC, fields="paths: [src/ui/]\n", tags="[display]")
        out, _ = self.command("search", "--tags", "rendering", "--path", "src/ui/view.cs", "--limit", "1")
        self.assertIn(SPEC, out)
        self.assertNotIn(ADR, out)
        self.assertIn("src/ui/", out)

    def test_search_is_case_insensitive_and_scans_bodies_only_on_request(self):
        self.document(ADR, tags="[WebGL]", body="Размер сборки")
        out, _ = self.command("search", "--tags", "webgl")
        self.assertIn(ADR, out)
        out, _ = self.command("search", "--tags", "сборки")
        self.assertNotIn(ADR, out)
        out, _ = self.command("search", "--query", "РАЗМЕР СБОРКИ")
        self.assertIn(ADR, out)
        self.assertNotIn("Размер сборки", out)

    def test_invalid_metadata_and_nonportable_paths(self):
        for fields in ("status: proposed", "paths: [/tmp]", "paths: [../other]", "paths: ['C:/Temp']",
                       "date: 2026-01-01", "superseded_by: absent.md"):
            with self.subTest(fields=fields):
                self.document(SPEC, fields=fields + "\n")
                self.command("validate", status=1)
        self.command("search", "--path", "../other", status=2)
        self.command("search", "--limit", "0", status=2)

    def test_search_filters_and_result_limit(self):
        self.document(ADR)
        self.document(SPEC, status="proposed")
        for options in (("--type", "spec"), ("--status", "proposed")):
            out, _ = self.command("search", "--tags", "rendering,boarding", *options)
            self.assertIn(SPEC, out)
            self.assertNotIn(ADR, out)
        out, _ = self.command("search", "--tags", "rendering", "--limit", "1")
        self.assertEqual(sum(path in out for path in (ADR, SPEC)), 1)
        self.command("search", "--type", "invalid", status=2)

    def test_validation_accepts_links_and_warns_on_future_paths(self):
        self.write("Assets/Render Settings/Web.asset", "")
        self.document(
            ADR,
            fields='paths: ["Assets/Render Settings/", "Assets/Future.asset"]\n',
            body=(
                "[Asset](../../Assets/Render%20Settings/Web.asset)\n\n"
                "[Website](https://example.com/path)\n\n"
                "```md\n[Example](missing.md)\n```"
            ),
            crlf=True,
        )
        _, diagnostics = self.command("validate")
        self.assertIn("Assets/Future.asset", diagnostics)
        self.assertNotIn("Render Settings", diagnostics)

    def test_validation_rejects_invalid_yaml_missing_fields_and_link_targets(self):
        for content in (
            "---\nstatus: [\n---\n# Invalid",
            "---\nstatus: accepted\ndate: 2026-12-21\n---\n# Missing tags",
            "---\nstatus: accepted\ndate: 2026-12-21\ntags: [rendering]\n---\nNo heading",
        ):
            with self.subTest(content=content):
                self.write(ADR, content)
                _, diagnostics = self.command("validate", status=1)
                self.assertIn("0001-rendering.md", diagnostics)
        self.document(ADR, body="[Missing](no-longer.md)")
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("no-longer.md", diagnostics)

    def test_validation_rejects_duplicate_decision_numbers(self):
        self.document(ADR)
        self.document("docs/decisions/0001-other.md")
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("0001", diagnostics)
        self.assertIn("duplicate", diagnostics.casefold())

    def test_supersession_requires_reciprocal_links_and_no_cycles(self):
        replacement = "docs/decisions/0002-new.md"
        self.document(ADR, status="superseded")
        self.command("validate", status=1)

        self.document(ADR, status="superseded", fields="superseded_by: 0002-new.md\n")
        self.document(replacement)
        self.command("validate", status=1)

        self.document(replacement, fields="supersedes: [0001-rendering.md]\n")
        self.command("validate")

        self.document(
            ADR, status="superseded",
            fields="superseded_by: 0002-new.md\nsupersedes: [0002-new.md]\n",
        )
        self.document(
            replacement, status="superseded",
            fields="superseded_by: 0001-rendering.md\nsupersedes: [0001-rendering.md]\n",
        )
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("cycl", diagnostics.casefold())


if __name__ == "__main__":
    unittest.main()
