---
name: asp-project-docs
description: Find decisions, specs and design references by topic, source or affected paths. Use when planning or reviewing changes governed by these records, curating visual references, or maintaining and validating the catalogs.
---

# Project decisions, specifications and design references

Run the [CLI](scripts/asp-project-docs.py) from the target repository root.
Replace `<skill>` with this skill's directory. The same commands work on macOS, Windows and Linux.
With Python 3.9+ and the dependencies in the script header installed, `python` can replace `uv run`.

## Find applicable records

Search the catalogs before changing behavior, settings, assets, dependencies or tooling.
Translate the task into subsystem terms and include likely file paths, even for non-code changes.

```sh
uv run "<skill>/scripts/asp-project-docs.py" search --tags rendering,quality --path "config/display.json"
uv run "<skill>/scripts/asp-project-docs.py" search --type spec --query "arrival"
uv run "<skill>/scripts/asp-project-docs.py" search --type reference --tags lighting --status accepted
```

- Tags, repeated paths and text are alternatives. Type and status narrow the results.
  Tags match whole terms. Only `--query` scans document bodies. The default limit is 10.
- Open relevant records and follow replacement links. Use accepted rules for implementation.
  Treat proposals as options. If results are incomplete, try synonyms, search the source tree
  and recheck paths as scope changes. A broken catalog may return partial results with exit 1.

## Maintain records

- For a cross-system or hard-to-reverse choice, record one ADR in
  `docs/decisions/NNNN-<title>.md` using the [ADR template](assets/adr.md).
  Take the next four-digit number starting at 0001. Preserve earlier rationale when superseding.
- For observable behavior with multiple outcomes, maintain one spec per feature in
  `docs/specs/<feature>.md` using the [spec template](assets/spec.md).
  Change accepted rules and tests together. For a defect, restore the agreed behavior.
- For design work, record each source or distinct study in `docs/design/references/<slug>.md`
  using the [reference template](assets/reference.md). Link from the relevant design guidance.
  Check what the source illustrates before opening media. An accepted reference informs direction
  without authorizing reuse or defining behavior. [Archive](references/metadata.md#design-references)
  unused references instead of deleting their history.
- Follow the [metadata and replacement rules](references/metadata.md).
  Keep project-specific terminology and language. Leave existing unstructured records intact
  unless the task includes migration.

After edits run `uv run "<skill>/scripts/asp-project-docs.py" validate`.
Resolve errors in scope and check warnings against the intended tree.
Validation checks file structure and references. Verify behavior against the actual project separately.
