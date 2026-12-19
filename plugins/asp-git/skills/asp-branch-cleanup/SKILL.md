---
name: asp-branch-cleanup
description: Preview or remove merged local and remote branches and idle worktrees. Exclude routine merges and syncs.
---

Clean without asking. Batch checks for remote, base, protections, open PRs and active work.
For advice, preview or incomplete checks, omit `--apply` and never fetch.
Otherwise fetch missing commits once if needed. Run the [helper](scripts/cleanup.py) once.

```sh
python3 "$skill_dir/scripts/cleanup.py" "$worktree" --remote "$remote" --base "$base" --apply
```

- Repeat `--keep NAME` for protected or long-lived branches, open PR heads and bases,
  stack parents, active work and uncertain candidates.
- `--landed NAME HEAD RESULT` requires full SHAs from a merged PR matching source repo,
  branch and base. For independently confirmed completed work merged by ancestry,
  use the exact tip for both SHAs.
- `--idle ABSOLUTE_PATH HEAD` requires a completed detached worktree.
- Respect narrower scope with `--only local`, `--only remote` or `--only worktrees`.

Recheck failures before retrying. Use the helper's verified or planned counts
(local, remote, worktrees) and tabulate all remaining branches and worktrees
with location, path and reason. Mark unknowns.
