# Record format

Use UTF-8 Markdown. Keep ADRs directly in `docs/decisions/` and specs in `docs/specs/`.
Start with YAML between `---` lines followed by a single-line `# Title`.
Choose lowercase, hyphenated filenames and match the repository's path casing on every OS.

| Field | Meaning |
| --- | --- |
| `status` | Omit on architecture pages. Other records require `proposed`, `accepted` or `superseded`. Only references allow `retired`. |
| `date` | ISO date of the proposal or decision. Optional on architecture pages. Preserve the original decision date after replacement. |
| `tags` | Nonempty list of concise domain and technical terms. Quote YAML booleans and numbers. |
| `source` | Required for design references. A single-line title or URL, searchable with `--query`. |
| `paths` | Optional list of project-relative files and directory prefixes. End directories with `/`. |
| `superseded_by` | Required only on a superseded record. Give its direct successor's filename. |
| `supersedes` | Optional list of directly replaced filenames in the same directory. |

A path like `config/display/` covers files under that directory. Use literal paths without globs.
Metadata-only search reads the header and title. Text search also considers the filename stem, source and body.
Missing paths, wrong casing and file/directory mismatches warn because a feature may outlive its files.
Search ranks current architecture and accepted records ahead of proposals and superseded records.
Within each group, path matches take priority over general tags or text.

## Current architecture

Link from the root `ARCHITECTURE.md` to focused pages under `docs/architecture/`.
Search walks this directory recursively. Use `--type architecture` to limit results to these pages.
Each page needs a title and `tags`. Include `paths` for the source files and directories it covers.
Omit `status`, `supersedes` and `superseded_by`. Any `--status` filter excludes architecture.

Describe what the system does today, its dependencies and how to verify it.
Update the page in place as code changes. Keep the reasons for significant choices in ADRs
and observable behavior in specs. Link to those records to avoid duplicating rules.

When `docs/architecture/` exists, validation also checks local links in the root
`ARCHITECTURE.md` if present. Navigation files named `README.md` without YAML in this tree
are link-checked and excluded from search. Other pages require front matter.

## Design areas

The catalog walks `docs/design/` recursively. Area names come from directories. Use the same
conventions for interface, character, environment and other topics, without special UI filenames.

| Location under `docs/design/` | Role |
| --- | --- |
| `art-direction.md` | Shared guide for atmosphere, visual goals and constraints. |
| `<area>/<topic>.md` | Guide with current rules, exceptions, examples and checks. Areas may nest. |
| `decisions/NNNN-<title>.md` | Design decision record (DDR) explaining a significant tradeoff. |
| `<area>/references/<slug>.md` | Study for one area. Keep shared studies in the root `references/`. |
| `media/` at any depth | Supporting files. Excluded from the catalog. |

Use the same metadata for guides and DDRs as for specs and ADRs. Plain Markdown pages without
front matter, such as navigation READMEs, are link-checked but excluded from search. Each file
under a reference or decision folder is a record. Keep replacement chains in one directory.

`--area characters` selects the subtree plus records tagged `characters`, including shared references
and technical decisions. Use `--area characters/faces` for a narrower scope. Tags, paths and query
apply within that selection. The accepted shared direction comes first even when those terms miss.
An explicit type or status still excludes it if incompatible. Use the area name as a tag on DDRs
and shared records to make them discoverable from that area.

## Design references

Keep one stable filename per study. Link to that record from specs or design notes so a later
review can recover the original evidence. Store lightweight, shareable previews under
`media/<slug>/` next to the reference and link from the record with standard Markdown. Prefer a durable source
link for large files. Record provenance and usage constraints separately from design approval.

- `proposed` is a candidate. Use `--type reference --status accepted` for current direction.
- For a replacement, follow the same two-way links as an ADR. Update current guidance to point
  to the replacement. Preserve the old source and explain why the direction changed.
- For a withdrawal without replacement, set `retired` and note why. Remove it from current guidance.
- Search hides historical references unless explicitly filtered by `--status superseded` or
  `--status retired`. Validation still checks them. ADR and spec searches retain their usual history.

Validation checks relative links in nested guides and navigation pages. Broken destinations fail
validation. Links from current guides or navigation to historical records warn so deliberate
comparisons can retain them.

## Replacing a decision

While a replacement is proposed, link to the accepted record in prose. On acceptance,
add both directions in the same change. For example, in `0001-local.md` set

```yaml
status: superseded
superseded_by: 0002-shared.md
```

In `0002-shared.md` set

```yaml
status: accepted
supersedes: [0001-local.md]
```

The validator checks both directions, cycles, ADR and DDR number uniqueness and relative Markdown file
and image destinations within the project. External URLs and heading anchors are outside its scope.
Exit 0 means success, including an empty search. Exit 1 reports document errors. Exit 2 means invalid arguments.
