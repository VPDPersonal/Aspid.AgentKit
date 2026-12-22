---
name: asp-agentkit
description: Choose, check or install general Aspid.AgentKit skills and project plugins for Codex, Claude Code, Antigravity and other Agent Skills clients. Use for AgentKit setup requests, including from OpenAI Dot.
---

# Set up Aspid.AgentKit

Use the computer with the project and AgentKit checkout. For Dot, use a local task on that computer.
If access is unavailable, explain the connection requirement. Run `~/.local/bin/asp-agentkit --list`
or use the [installer](scripts/asp-agentkit) in the original checkout. A copied installer needs its checkout.

Check project instructions, existing skills, plugin sources and locks. For advice, stay read-only.
Select only the requested sets or recommend the smallest useful combination.

- `git` covers Aspid branch, commit and PR conventions at the Git root.
- `csharp` covers C# style and XML documentation. Keep its EditorConfig as a reference.
- `readme` covers Aspid documentation conventions and link checks.
- `project-docs` covers finding, writing and validating ADRs, specs, design guides, DDRs and references.
- `release` covers release verification and drafting announcements.

Look for library-specific skills in the repository that provides the library.
Installing a package or enabling automation is outside this workflow.

## Choose delivery

Use portable copies for a team, a subset of skills or a mix of agents.
Defaults cover the shared `.agents/skills` directory and Claude Code.
Use `-a antigravity`, `-a codex` or `-a universal` for the shared directory alone.
Repeat `-a` for multiple clients. A client sharing a directory can discover all skills there.

Use `--plugins` for whole sets when local Codex or Claude Code plugins are requested.
It writes this machine's absolute checkout path to project settings.
Keep those settings local. Avoid combining plugin and copy delivery for the same client and set.
Do not run `agy plugin install` for a project request because it installs at user scope.

## Check and install

```sh
~/.local/bin/asp-agentkit -C "$project" git readme --check
~/.local/bin/asp-agentkit -C "$project" -a antigravity git --check
~/.local/bin/asp-agentkit -C "$project" --plugins git csharp --check
```

Choose one matching command. Exit 0 means no changes needed, 1 means missing items, 2 means conflict or error.
For an installation request, repeat the chosen command without `--check` if needed and check again.
Keep pinned and differing files intact. Report changes, skips and conflicts.
A configuration check alone cannot confirm plugin loading. Verify discovery separately where available.
Do not commit files, change trust or broaden permissions as part of setup.
