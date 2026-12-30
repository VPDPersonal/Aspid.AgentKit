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
REFERENCE = "docs/design/references/carriage.md"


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
        templates = {
            "adr": ADR, "spec": SPEC, "reference": REFERENCE,
            "guide": "docs/design/characters/eyes.md",
            "ddr": "docs/design/decisions/0001-expressions.md",
        }
        for kind, path in templates.items():
            template = CLI.parents[1] / "assets" / f"{kind}.md"
            self.write(path, template.read_text(encoding="utf-8").replace("YYYY-MM-DD", "2026-12-21"))
            self.command("validate")
        out, _ = self.command("search", "--status", "proposed")
        for path in templates.values():
            self.assertIn(path, out)

    def test_architecture_template_validates_without_substitutions(self):
        template = CLI.parents[1] / "assets/architecture.md"
        page = "docs/architecture/carriage.md"
        self.write(page, template.read_text(encoding="utf-8"))
        self.command("validate")
        out, _ = self.command("search", "--type", "architecture")
        self.assertIn(page, out)

    def test_discovery_does_not_depend_on_root_architecture_links(self):
        page = "docs/architecture/rendering/shadows.md"
        self.write("src/shadows.py", "")
        self.write(page, "---\ntags: [shadows]\npaths: [src/shadows.py]\n---\n# Shadow budget\n")
        self.document(ADR, fields="paths: [src/]\n")
        self.command("validate")
        before, _ = self.command("search", "--path", "src/shadows.py")
        self.assertIn(page, before)
        self.assertIn(ADR, before)

        self.write("ARCHITECTURE.md", "# Principles\n\nKeep the renderer portable.\n")
        self.command("validate")
        after, _ = self.command("search", "--path", "src/shadows.py")
        self.assertEqual(before, after)

    def test_architecture_search_and_status_filters(self):
        page = "docs/architecture/carriage/lighting.md"
        self.write(page, "---\ntags: [lighting]\npaths: [Assets/Lighting/]\n"
                         "---\n# Lighting\n\nCeiling fixtures update at runtime.\n")
        self.document(ADR, tags="[lighting]")
        self.document(SPEC, tags="[lighting]", status="proposed")
        for criteria in ((), ("--tags", "lighting"),
                         ("--path", "Assets/Lighting/Fixture.asset"), ("--query", "ceiling fixtures")):
            with self.subTest(criteria=criteria):
                out, _ = self.command("search", *criteria)
                self.assertIn(f"{page} [architecture] Lighting", out)
        out, _ = self.command("search", "--type", "architecture")
        self.assertIn(page, out)
        self.assertNotIn(ADR, out)
        self.assertNotIn(SPEC, out)
        out, _ = self.command("search", "--tags", "lighting", "--path", "Assets/Lighting/Fixture.asset",
                              "--limit", "1")
        self.assertIn(page, out)
        for status, record in (("accepted", ADR), ("proposed", SPEC)):
            with self.subTest(status=status):
                out, _ = self.command("search", "--status", status)
                self.assertIn(record, out)
                self.assertNotIn(page, out)

    def test_architecture_validation_checks_metadata_paths_and_links(self):
        page = "docs/architecture/carriage/lighting.md"
        index = "docs/architecture/README.md"
        self.write("ARCHITECTURE.md", "# Architecture\n\n[Lighting](docs/architecture/carriage/lighting.md)\n")
        self.write(index, "# Index\n\n[Lighting](carriage/lighting.md)\n")
        self.write("Assets/Lighting/Fixture.asset", "")
        metadata = "---\ntags: [lighting]\npaths: [Assets/Lighting/, Assets/Old.asset]\n"
        body = "---\n# Lighting\n\n[Fixture](../../../Assets/Lighting/Fixture.asset)\n"
        self.write(page, metadata + body)
        _, diagnostics = self.command("validate")
        self.assertIn("Assets/Old.asset", diagnostics)
        self.assertNotIn("Assets/Lighting/", diagnostics)
        out, _ = self.command("search")
        self.assertNotIn(index, out)
        self.assertNotIn("ARCHITECTURE.md", out)

        for field in ("status: accepted", "supersedes: [old.md]", "superseded_by: new.md", "date: invalid"):
            with self.subTest(field=field):
                self.write(page, metadata + field + "\n" + body)
                _, diagnostics = self.command("validate", status=1)
                self.assertIn(page, diagnostics)
                self.assertIn(field.split(":")[0], diagnostics)

        self.write(page, "---\npaths: [Assets/Lighting/]\n" + body)
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("tags", diagnostics)

        self.write(page, metadata + body + "\n[Missing](missing-detail.md)\n")
        self.write(index, "# Index\n\n[Missing](missing-index.md)\n")
        self.write("ARCHITECTURE.md", "# Architecture\n\n[Missing](docs/architecture/missing-root.md)\n")
        _, diagnostics = self.command("validate", status=1)
        for missing in ("missing-detail.md", "missing-index.md", "missing-root.md"):
            self.assertIn(missing, diagnostics)

    def test_architecture_checks_are_opt_in_and_flag_stale_links(self):
        self.write("ARCHITECTURE.md", "# Map\n\n[Lighting](lighting.md)")
        self.command("validate")
        self.write("ARCHITECTURE.md", "# Map\n\n[Lighting](docs/architecture/lighting.md)")
        page = "docs/architecture/lighting.md"
        self.write(page, "# Lighting")
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("missing YAML", diagnostics)
        self.document(REFERENCE, status="retired", fields="source: Photo\n")
        self.write(page, "---\ndate: 2026-12-21\ntags: [lighting]\n---\n# Lighting\n"
                         "[Photo](../design/references/carriage.md)")
        _, diagnostics = self.command("validate")
        self.assertIn(page, diagnostics)
        self.assertIn("retired", diagnostics)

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

    def test_link_in_document_heading_is_validated(self):
        self.document(SPEC)
        spec = self.root / SPEC
        spec.write_text(spec.read_text(encoding="utf-8").replace("# Посадка", "# [Title](missing.md)"),
                        encoding="utf-8")
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("missing.md", diagnostics)

    def test_scope_spelling_matches_case_sensitive_path_search(self):
        self.write("Assets/Lighting/Fixture.asset", "fixture")
        self.document(ADR, fields="paths: [assets/Lighting/, Assets/Lighting/fixture.asset]\n")
        _, diagnostics = self.command("validate")
        self.assertIn("assets/Lighting/", diagnostics)
        self.assertIn("Assets/Lighting/fixture.asset", diagnostics)
        self.document(ADR, fields="paths: [Assets/Lighting/, Assets/Lighting/Fixture.asset]\n")
        _, diagnostics = self.command("validate")
        self.assertNotIn("warning", diagnostics)

    def test_link_spelling_is_portable_across_filesystems(self):
        self.write("docs/design/media/Test File.png", "preview")
        for link in ("media/test%20File.png", "Media/Test%20File.png"):
            with self.subTest(link=link):
                self.document(SPEC, body=f"![Preview](../design/{link})")
                self.command("validate", status=1)
        self.document(SPEC, body="![Preview](../design/media/Test%20File.png)")
        self.command("validate")

    def test_validation_rejects_duplicate_decision_numbers(self):
        self.document(ADR)
        self.document("docs/decisions/0001-other.md")
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("0001", diagnostics)
        self.assertIn("duplicate", diagnostics.casefold())

    def test_reference_search_by_source_tag_and_path(self):
        self.document(ADR)
        self.document(
            REFERENCE,
            fields='source: Rail Museum\npaths: ["Assets/Train Interior/"]\n',
        )
        for args in (
            ("--query", "rail museum"),
            ("--tags", "rendering"),
            ("--path", r"Assets\Train Interior\Carriage.prefab"),
        ):
            with self.subTest(args=args):
                out, _ = self.command("search", "--type", "reference", *args)
                self.assertIn(REFERENCE, out)
                self.assertNotIn(ADR, out)

    def test_reference_history_requires_explicit_status(self):
        active, proposed, retired, replaced = (
            f"docs/design/references/{name}.md"
            for name in ("current", "candidate", "retired", "previous")
        )
        source = "source: Rail Museum\n"
        self.document(active, fields=source + "supersedes: [previous.md]\n")
        self.document(proposed, status="proposed", fields=source)
        self.document(retired, status="retired", fields=source)
        self.document(replaced, status="superseded", fields=source + "superseded_by: current.md\n")
        self.command("validate")
        for filters in ((), ("--type", "reference")):
            out, _ = self.command("search", *filters)
            for path in (active, proposed):
                self.assertIn(path, out)
            for path in (retired, replaced):
                self.assertNotIn(path, out)
        for status, path in (("retired", retired), ("superseded", replaced)):
            out, _ = self.command("search", "--type", "reference", "--status", status)
            self.assertIn(path, out)
            self.assertNotIn(active, out)

    def test_reference_validation_checks_source_and_local_images(self):
        for fields in ("", "source: '  '\n", "source: [Rail Museum]\n"):
            with self.subTest(fields=fields):
                self.document(REFERENCE, fields=fields)
                self.command("validate", status=1)
        self.document(
            REFERENCE, fields="source: https://example.com/archive\n",
            body="![Carriage](media/carriage%20interior.png)",
        )
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("carriage interior.png", diagnostics.replace("%20", " "))
        self.write("docs/design/references/media/carriage interior.png", "fixture")
        self.command("validate")

    def test_design_guide_reports_stale_references_and_broken_links(self):
        guide = "docs/design/lighting.md"
        self.write(guide, "# Light\n\n[Sample](references/carriage.md)")
        self.document(REFERENCE, fields="source: Station photo\n")
        _, diagnostics = self.command("validate")
        self.assertNotIn("warning", diagnostics)
        self.document(REFERENCE, status="retired", fields="source: Station photo\n")
        _, diagnostics = self.command("validate")
        self.assertIn("warning", diagnostics)
        self.assertIn(guide, diagnostics)
        self.assertIn("retired", diagnostics)
        self.write(guide, "[Missing](references/missing.md)")
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("missing.md", diagnostics)

    def test_retired_status_is_invalid_for_adrs_and_specs(self):
        for path in (ADR, SPEC):
            with self.subTest(path=path):
                self.document(path, status="retired")
                _, diagnostics = self.command("validate", status=1)
                self.assertIn(path, diagnostics)
                (self.root / path).unlink()

    def test_area_search_includes_shared_direction_and_matching_nested_guides(self):
        direction = "docs/design/art-direction.md"
        guide = "docs/design/characters/passengers/faces.md"
        other = "docs/design/characters-extra/faces.md"
        proposed = "docs/design/characters/hair.md"
        self.document(direction, tags="[atmosphere]")
        self.document(guide, tags="[faces]", body="Mixed expressions")
        self.document(other, tags="[faces]")
        self.document(proposed, status="proposed", tags="[hair]")
        self.write("docs/design/characters/README.md", "# Index\n\n[Faces](passengers/faces.md)")
        out, _ = self.command("search", "--area", "characters")
        for path in (direction, guide, proposed):
            self.assertIn(path, out)
        self.assertNotIn(other, out)
        self.assertNotIn("README.md", out)
        self.assertTrue(out.startswith(direction))
        out, _ = self.command("search", "--area", r"characters\passengers")
        self.assertIn(guide, out)
        self.assertNotIn(proposed, out)
        self.command("search", "--area", "../other", status=2)
        for criteria in (("--tags", "faces"), ("--query", "Mixed expressions"), ("--path", "Assets/Unused")):
            with self.subTest(criteria=criteria):
                out, _ = self.command("search", "--type", "guide", "--area", "characters", *criteria)
                self.assertIn(direction, out)
                self.assertNotIn(other, out)
                if criteria[0] != "--path":
                    self.assertIn(guide, out)
        out, _ = self.command("search", "--area", "characters", "--status", "proposed")
        self.assertIn(proposed, out)
        self.assertNotIn(direction, out)
        out, _ = self.command("search", "--area", "characters", "--type", "ddr")
        self.assertNotIn(direction, out)

    def test_ddr_numbers_are_unique_within_their_own_catalog(self):
        decision = "docs/design/decisions/0001-faces.md"
        self.document(ADR)
        self.document(decision, tags="[characters]")
        self.command("validate")
        out, _ = self.command("search", "--type", "ddr", "--area", "characters")
        self.assertIn(decision, out)
        self.assertNotIn(ADR, out)
        self.document("docs/design/decisions/0001-eyes.md")
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("duplicate", diagnostics.casefold())

    def test_nested_reference_names_and_shared_reference_tags(self):
        basename = "sample.md"
        face = f"docs/design/characters/passengers/references/{basename}"
        train = f"docs/design/environment/references/{basename}"
        shared = f"docs/design/references/{basename}"
        for path in (face, train, shared):
            self.document(path, tags="[characters]" if path == shared else "[study]",
                          fields="source: Photo\n")
        self.write("docs/design/characters/passengers/references/media/notes.md", "Media notes")
        self.command("validate")
        out, _ = self.command("search", "--type", "reference", "--area", "characters")
        self.assertIn(face, out)
        self.assertIn(shared, out)
        self.assertNotIn(train, out)
        self.assertNotIn("media/notes.md", out)

    def test_nested_guide_links_warn_for_history_and_fail_for_missing_targets(self):
        guide = "docs/design/characters/passengers/faces.md"
        reference = "docs/design/characters/passengers/references/photo.md"
        self.document(reference, status="retired", fields="source: Photo\n")
        self.document(guide, body="[Photo](references/photo.md)")
        _, diagnostics = self.command("validate")
        self.assertIn("warning", diagnostics)
        self.assertIn(guide, diagnostics)
        self.assertIn("retired", diagnostics)
        self.write(guide, "# Faces\n\n[Missing](references/missing.md)")
        _, diagnostics = self.command("validate", status=1)
        self.assertIn("missing.md", diagnostics)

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
