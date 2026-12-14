---
name: asp-branch
description: Name, create or rename Git branches. Exclude switching and cleanup requests.
---

Suggest a name unless asked to create or rename. Respect explicit names and assigned worktrees.

Follow project rules and checks. If unknown, consult agent instructions and `CONTRIBUTING.md`,
then recent merged PR heads or existing branches. Follow the dominant pattern for similar
work, ignoring generated names.

On conflict, show examples and ask. Offer to document inferred or agreed rules
in the project guide or root `AGENTS.md`. Wait for approval before editing docs.

With little evidence, default to a Conventional Commits type and English kebab-case,
e.g. `fix/handle-null-target` (2–5 words, ≤40 characters, no agent prefix).

Before changes, check worktree, starting ref and name availability.
Preserve branches and edits. Confirm the result.
