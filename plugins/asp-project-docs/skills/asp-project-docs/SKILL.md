---
name: asp-project-docs
description: Find and maintain current architecture, ADRs, behavior specs, design guides, design decisions (DDRs) and visual references. Use when changing or reviewing a project.
---

# Project architecture, decisions, specs and design

Run the [CLI](scripts/asp-project-docs.py) from the target repository root.
Replace `<skill>` with this skill's directory. The same commands work on macOS, Windows and Linux.
With Python 3.9+ and the dependencies in the script header installed, `python` can replace `uv run`.

## Find applicable records

Search the catalogs before changing behavior, settings, assets, dependencies or tooling.
Translate the task into subsystem terms and include likely file paths, even for non-code changes.

```sh
uv run "<skill>/scripts/asp-project-docs.py" search --tags rendering,quality --path "config/display.json"
uv run "<skill>/scripts/asp-project-docs.py" search --type architecture --path "src/rendering/camera.cs"
uv run "<skill>/scripts/asp-project-docs.py" search --type spec --query "arrival"
uv run "<skill>/scripts/asp-project-docs.py" search --area lighting --status accepted
uv run "<skill>/scripts/asp-project-docs.py" search --type reference --tags lighting --status accepted
```

- Tags, repeated paths and text are alternatives. Type and status narrow the results.
  Tags match whole terms. Only `--query` scans document bodies. The default limit is 10.
- For visual changes, start with `--area <topic>`. Read the shared art direction and the relevant
  guides before opening individual references. Also search technical constraints by affected path
  without an area filter. A shared direction hit alone does not establish a topic-specific rule.
- Open the relevant records and follow replacement links. Architecture pages describe the current
  implementation. Check them against the source. A status filter excludes these pages.
  Use accepted rules for implementation and treat proposals as options.
  If results are incomplete, try synonyms, search the source tree and recheck paths as scope changes.
  A broken catalog may return partial results with exit 1.

## Maintain records

- Keep `ARCHITECTURE.md` a short map of systems and entry points. Put implementation details
  in [architecture pages](assets/architecture.md) under `docs/architecture/`. Update them
  with the implementation. Omit decision status and link to relevant ADRs and specs.
- For a cross-system or hard-to-reverse choice, record one ADR in
  `docs/decisions/NNNN-<title>.md` using the [ADR template](assets/adr.md).
  Take the next four-digit number starting at 0001. Preserve earlier rationale when superseding.
- For observable behavior with multiple outcomes, maintain one spec per feature in
  `docs/specs/<feature>.md` using the [spec template](assets/spec.md).
  Change accepted rules and tests together. For a defect, restore the agreed behavior.
- Maintain shared visual principles in `docs/design/art-direction.md` and actionable guidance in
  `docs/design/<area>/<topic>.md` using the [guide template](assets/guide.md).
  Record a consequential visual tradeoff in `docs/design/decisions/NNNN-<title>.md` with the
  [DDR template](assets/ddr.md). Number DDRs separately from ADRs. Link the current guide and rationale.
- Record visual studies in the area's `references/` or the shared `docs/design/references/`
  using the [reference template](assets/reference.md). Link from the relevant design guidance.
  Check what the source illustrates before opening media. An accepted reference informs direction
  without authorizing reuse or defining behavior. [Archive](references/metadata.md#design-references)
  unused references instead of deleting their history.
- Mark decisions and specs `accepted` when the project adopts them. Keep open choices
  `proposed`. Follow the project's review process and the [metadata rules](references/metadata.md).
  Keep project-specific terminology and language. Leave existing unstructured records intact
  unless the task includes migration.

After edits run `uv run "<skill>/scripts/asp-project-docs.py" validate`.
Resolve errors in scope and check warnings against the intended tree.
Validation checks file structure and references. Verify behavior against the actual project separately.
