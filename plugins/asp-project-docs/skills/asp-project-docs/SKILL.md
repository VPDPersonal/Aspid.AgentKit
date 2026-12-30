---
name: asp-project-docs
description: Find, write and review project documentation using Code First. Use for architecture constraints, decisions (ADRs and DDRs), behavior specs, design guides and visual references.
---

# Project architecture, decisions, specs and design

## Code First

Use Code First by default. Follow explicit project conventions, including spec-first work
and public API documentation requirements.

Establish current behavior from code, tests, configuration and relevant assets.
Accepted records describe intent. If the two disagree, flag the discrepancy and check
whether the change was intentional before revising a rule. For a defect, restore the
agreed behavior. Prefer regression tests for reproducible failures and assert outcomes
that survive refactoring.

Before adding prose, ask what a maintainer would miss after reading the source.
Keep the rationale, constraints, exceptions and non-obvious failure modes. Skip component
inventories, call sequences and copied settings. Link to the source for changing details.
A behavior-preserving refactor alone needs no new prose. Repair any links or paths it breaks.

## Find applicable records

Run the [CLI](scripts/asp-project-docs.py) from the target repository root.
Replace `<skill>` with this skill's directory. The same commands work on macOS, Windows and Linux.
With Python 3.9+ and the dependencies in the script header installed, `python` can replace `uv run`.

Before a change or review, search by affected paths and subsystem tags. Start without a
status filter so the results include architecture notes. Narrow the search as needed.

```sh
uv run "<skill>/scripts/asp-project-docs.py" search --tags rendering,quality --path "config/display.json"
uv run "<skill>/scripts/asp-project-docs.py" search --type architecture --path "src/rendering/camera.cs"
uv run "<skill>/scripts/asp-project-docs.py" search --type spec --query "arrival"
uv run "<skill>/scripts/asp-project-docs.py" search --area lighting
uv run "<skill>/scripts/asp-project-docs.py" search --type reference --tags lighting --status accepted
```

- Tags, repeated paths and text are alternatives. Type and status narrow the results.
  Tags match whole terms. Only `--query` scans document bodies. The default limit is 10.
- For visual changes, start with `--area <topic>`. Read the shared art direction and the relevant
  guides before opening individual references. Also search technical constraints by affected path
  without an area filter. A shared direction hit alone does not establish a topic-specific rule.
- Open relevant records and follow replacement links. Treat proposals as options.
  If results are incomplete, try synonyms, search the source tree and recheck paths as scope changes.
  A broken catalog may return partial results with exit 1.

## Maintain records

- Use [architecture notes](assets/architecture.md) under `docs/architecture/` for risks that
  are easy to miss across boundaries. Describe the trigger, impact and prevention.
  Remove warnings when their cause is gone.
- A root `ARCHITECTURE.md` is optional. Reserve it for principles that apply across the project.
  The CLI discovers notes and decisions automatically. No manual index is needed.
- For a cross-system or hard-to-reverse choice, record one ADR in
  `docs/decisions/NNNN-<title>.md` using the [ADR template](assets/adr.md).
  Take the next four-digit number starting at 0001. Preserve earlier rationale when superseding.
- For observable behavior with multiple outcomes, keep the intended result and exceptions
  in one [spec](assets/spec.md) per feature under `docs/specs/`. Change accepted rules
  and tests together when the project adopts new behavior.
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

## Review

For conflicts with accepted rules, cite the rule, trigger and observable impact.
Check for an agreed replacement. Verify documented risks against the source and flag
obsolete workarounds or prose that only repeats the implementation.

After edits run `uv run "<skill>/scripts/asp-project-docs.py" validate`.
Resolve errors in scope and check warnings against the intended tree. The CLI checks structure
and links. Verify behavior separately in the project.
