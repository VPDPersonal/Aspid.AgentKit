---
name: asp-branch
description: Name, create or rename Git branches. Exclude switching and cleanup requests.
---

Suggest a name unless a change was requested. Respect explicit names, assigned worktrees
and project conventions, including release and stack exceptions.

Default to a Conventional Commits type and a short English kebab-case purpose,
e.g. `fix/handle-null-target`. Aim for 2–5 words and ≤40 characters without agent prefixes.

Before writing, verify the worktree, starting ref and name availability.
Preserve existing branches and edits. Confirm the resulting name.
