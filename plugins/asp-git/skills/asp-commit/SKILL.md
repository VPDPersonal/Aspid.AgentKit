---
name: asp-commit
description: Commit Git changes and push by default, or push existing commits only. Exclude status inquiries and message drafts.
allowed-tools: >-
  Bash(git diff:*) Bash(git switch -c:*) Bash(git commit:*)
  Bash(sh "${CLAUDE_SKILL_DIR}/scripts/ctx.sh" *) Bash(sh "${CLAUDE_SKILL_DIR}/scripts/check-length.sh" *)
---

**Push only** publishes existing commits even with local edits. Never stage, commit or rename.

**Commit** pushes after success unless local only. A clean tree alone never warrants a push.

Verify worktree, branch and active operations. Reuse current evidence or run
`sh "$skill_dir/scripts/ctx.sh" "$worktree"` with absolute skill and worktree paths.
Respect explicit destinations and assigned branches. For new commits on the default branch
or detached HEAD, create a topic branch unless directed otherwise. Use `asp-branch` for naming
when available. Otherwise follow project rules or a clear pattern in recent merged PR heads
or existing branches. Ask on conflict. Default to `type/short-purpose` if evidence is sparse.

Explicit paths or hunks narrow scope. Otherwise include session changes and related Unity
asset and folder `.meta` files. Leave unrelated edits alone. Check staged and unstaged
content for overlap and secrets. Use `git --literal-pathspecs` for whole files.
See [exceptions](references/exceptions.md) for mixed edits, deletions, renames, untracking,
nested repos or failures.

Write an English imperative Conventional Commit with optional project scope, ≤72 characters
and no final period. Batch safe steps. Respect hooks. Never publish secrets.
History rewrites require explicit authorization.

Verify the commit contents. Before pushing, check the remote, destination ref and outgoing range.
Confirm delivery and reuse the published SHA for any requested PR.
Ask only about unresolved scope, destination or branch naming.
Report short SHA, branch and push result.
