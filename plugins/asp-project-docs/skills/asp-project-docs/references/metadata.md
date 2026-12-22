# Record format

Use UTF-8 Markdown directly in `docs/decisions/` or `docs/specs/`.
Start with YAML between `---` lines followed by a single-line `# Title`.
Choose lowercase, hyphenated filenames and match the repository's path casing on every OS.

| Field | Meaning |
| --- | --- |
| `status` | `proposed`, `accepted` or `superseded`. Use `accepted` only for confirmed rules. |
| `date` | ISO date of the proposal or decision. Preserve the original decision date after replacement. |
| `tags` | Nonempty list of concise domain and technical terms. Quote YAML booleans and numbers. |
| `paths` | Optional list of project-relative files and directory prefixes. End directories with `/`. |
| `superseded_by` | Required only on a superseded record. Give its direct successor's filename. |
| `supersedes` | Optional list of directly replaced filenames in the same directory. |

A path like `config/display/` covers files under that directory. Use literal paths without globs.
Metadata-only search reads the header and title. Text search also considers the filename stem and body.
A missing path is a warning because a feature may precede its files or outlive them.
Search ranks accepted records first, then proposals, then superseded records.
Within a status, path matches take priority over general tags or text.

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

The validator checks both directions, cycles, ADR number uniqueness and relative Markdown file
and image destinations within the project. External URLs and heading anchors are outside its scope.
Exit 0 means success, including an empty search. Exit 1 reports document errors. Exit 2 means invalid arguments.
