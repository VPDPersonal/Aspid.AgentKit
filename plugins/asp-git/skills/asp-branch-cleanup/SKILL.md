---
name: asp-branch-cleanup
description: Clean up obsolete Git branches on request. Exclude routine merges, syncs and worktree removal.
---

Default to local branches. For advice or a dry run, report candidates without changing refs.
Verify any prerequisite merge first. Sync the requested checkout only when asked, using fast-forward only.

- Check status, worktrees, default and protected branches, current remote tips and open PRs.
  Refresh stale evidence. Preserve dirty and untracked files. Leave worktrees and stashes intact.
- Keep default and protected branches, open PR heads and bases, stack parents
  and branches checked out in any worktree.
  Require evidence that the exact tip landed in the intended base.
  For squash or rebase, match the merged PR's source repository, branch and head SHA,
  and confirm the merge result reached the base. A missing upstream proves nothing.
- Recheck each candidate immediately before deletion. Skip uncertain or moved tips.
  Try `git branch -d` first. If refused, use `-D` only for an already authorized deletion
  with independent proof of integration.
  Remote deletion needs an explicit request and a lease on the verified remote SHA.

Verify refs, worktrees and status. Summarize removals and explain retained candidates.
