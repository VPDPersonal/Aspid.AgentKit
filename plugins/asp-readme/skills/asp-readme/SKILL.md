---
name: asp-readme
description: Create, edit, review or translate an Aspid project README.
---

# Aspid READMEs

For new READMEs and redesigns, choose the [visual](references/visual-readme.md) or
[library](references/library-readme.md) example. Replace `{{...}}` with project facts.
Keep unrelated sections intact for targeted edits.

## Default structure

1. **Header.** Put the project name in the banner and alt text. Add an H1 if there is no visible title.
   Follow with linked badges, purpose, audience and language switcher.
2. **Installation.** Include a copyable command or URL, updates, versions, channels and exact minimum version.
   For Unity UPM, place the illustration next to three steps and the Git URL below.
   Put troubleshooting in a collapsible block.
3. **Features.** Show user tasks with short examples or illustrations and link to documentation.
   Remove unused imports and boilerplate while keeping resource cleanup such as `using var`.
   Keep detailed API references and tutorials in the docs.
4. **Resources.** Link existing samples, API reference, documentation and changelog.
5. **Support.** Request project and environment versions and reproduction steps.
   On the next line, link **Open an issue** and **Star on GitHub** to the tracker and project.

## Verification

Run the project's checks for affected material. For a new README, run all applicable checks.
If the project has no path checker, use [check_readme.py](scripts/check_readme.py).

```bash
uv run /path/to/asp-readme/scripts/check_readme.py --root /path/to/repository README.md
```

The script verifies Markdown and HTML file paths and filename case.
Check anchors, external URLs and site-root links separately.

- Match installation details, badges and links against manifests and releases.
  Install and test the documented version when adding or changing installation steps or performing a full verification.
  Mention affected versions next to workarounds.
- Run or compile changed examples with their imports against the documented version.
- Keep translations in sync and check language switchers.
- Use project assets or an approved editable template. Verify text, key frames, loops and static alternatives.
  When the package excludes images, link to accessible release media and check the packaged README.
- Check alignment and wrapping at narrow and wide sizes on the target surface.
