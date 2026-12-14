---
name: asp-agentkit
description: Choose, check or install Aspid.AgentKit skills with skills-lock.json or local project plugins and copies. Supports Codex, Claude Code, Antigravity and OpenAI Dot.
---

# Set up Aspid.AgentKit

Work on the computer with the project. For OpenAI Dot, use a local task on that computer.
Check project instructions, existing skills, plugins, links and locks. For advice, stay read-only.
Select the requested skills or recommend the smallest useful set. Preserve pinned and differing files.

- `git` covers branch naming and cleanup, commits, pushes, PRs and merge preparation at the Git root.
- `csharp` covers C# style and XML documentation. Keep its EditorConfig as a reference.
- `readme` covers Aspid documentation conventions and link checks.
- `release` covers release verification and drafting announcements.

Look for library-specific skills in the repository that provides the library.
Installing a package or enabling automation is outside this workflow.

## Published project skills

Prefer the GitHub source for shared projects, especially when `skills-lock.json` exists.
Use the project's Skills CLI version when specified. For example, from the project root
this installs just the C# style skill for Codex and Claude Code.

```sh
npx --yes skills@1.9.0 add VPDPersonal/Aspid.AgentKit/plugins/asp-csharp --skill asp-csharp-style -a codex -a claude-code -y
```

Select the matching plugin and clients. Use `--skill '*'` only for an entire requested set.
Omit `-g` for projects. Keep the default relative Claude link where used.
Use `--copy` only when the project needs separate copies.

The command can overwrite files. Check for conflicts before using `-y`. For existing unpinned copies,
stage the install in a disposable project with the same lock and compare all files and links.
If identical, use the CLI-generated lock after verifying only the intended entries changed.
Verify source, commit, skill path, hash and client discovery. Never invent a pin or silently
substitute local files for an unpublished skill.

## Local checkout

Use local copies for unpublished edits or explicit offline installs. Local copies and plugins
leave the lock unchanged. Run `~/.local/bin/asp-agentkit --list` or use the
[installer](scripts/asp-agentkit) in the original checkout.

Defaults cover the shared `.agents/skills` directory and Claude Code.
Use `-a antigravity`, `-a codex` or `-a universal` for the shared directory alone.
Repeat `-a` for multiple clients. A client sharing a directory can discover all skills there.

Use `--plugins` for whole sets when local Codex or Claude Code plugins are requested.
It writes this machine's absolute checkout path to project settings.
Keep those settings local. Avoid combining plugin and copy delivery for the same client and set.
Do not run `agy plugin install` for a project request because it installs at user scope.

## Check local installation

```sh
~/.local/bin/asp-agentkit -C "$project" git readme --check
~/.local/bin/asp-agentkit -C "$project" -a antigravity git --check
~/.local/bin/asp-agentkit -C "$project" --plugins git csharp --check
```

Choose one matching command. Exit 0 means no changes needed, 1 means missing items, 2 means conflict or error.
For an installation request, repeat the chosen command without `--check` if needed and check again.
Report changes, skips and conflicts.
A configuration check alone cannot confirm plugin loading. Verify discovery separately where available.
Do not commit files, change trust or broaden permissions as part of setup.
