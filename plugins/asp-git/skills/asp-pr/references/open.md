# Opening a PR

Confirm the intended worktree, host, destination repository, source repository and head.
Reuse a confirmed push for the same SHA. Publish existing commits directly when sufficient.
Use `asp-commit` for intended edits if available. Respect local-only and no-commit requests.
Create a topic branch before publishing work from a default branch or detached HEAD.
Keep assigned branches. For a new name use `asp-branch` when available. Otherwise follow
project rules or a clear pattern in recent merged PR heads or existing branches.
Ask on conflict. Default to `type/short-purpose` if evidence is sparse.
For forks, qualify the head with the fork owner.

For the optional CLI lookup, set `skill_dir` to this skill's absolute directory.
Pass the worktree, destination (`host/owner/repo`), source owner and published branch
name without the `refs/heads/` prefix. Leave the base argument empty to use the candidate.

```sh
sh "$skill_dir/scripts/ctx.sh" "$worktree" "$repo" "$head_owner" "" "$published_branch"
```

- Confirm the branch on the source remote using the push result or the resolved push
  refspec. The local branch may have a different name, and several remote branches may
  point at the same commit. Without the branch name, the helper returns `PR unknown`.
- Check matches by source repository and ref. An open PR has its own verified base.
  Avoid duplicates after a partial failure. Reuse closed or merged branches only on request.
  Resolve `unknown` before writing. It does not mean no PR exists.
- For a new PR, check the explicit target, repository and stack rules, then
  `branch.<name>.gh-merge-base`, then the destination default. Use configured `gh-stack`
  for stacks. Verify the candidate exists on the destination. A nearby branch or
  differently named upstream is insufficient evidence.
- Compare outgoing commits and the three-dot diff against the fresh base.
  Resolve missing history, unrelated commits, submodule changes and ambiguous targets first.
  Apply repository checks, label rules and template before creating the draft.
  Validate the title with `sh "$skill_dir/scripts/check-length.sh" "$title"` or the project validator.
- With `gh pr create`, pass explicit `--repo`, `--base`, `--head`, `--draft`, `--title` and
  `--body-file`. Verify URL, base, head SHA, draft state, labels and rendered content.
  Link the PR in the host when required.
