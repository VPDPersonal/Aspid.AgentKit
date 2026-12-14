---
name: asp-branch
description: Name, create or rename Git branches. Exclude switching and cleanup requests.
---

Choose a branch name from the task or changes unless the user supplied one.
Respect assigned worktrees.

Use the project convention in context or default to `type/short-purpose` without asking.

The default uses a Conventional Commits type and English kebab-case,
e.g. `fix/handle-null-target` (2–5 words, ≤40 characters, no agent prefix).

Before changes, check worktree, starting ref and name availability.
Preserve branches and edits. Verify the result.
