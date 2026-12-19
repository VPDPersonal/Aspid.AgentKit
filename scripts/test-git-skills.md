# Git skill evaluation

Use a fresh context per request. For routing, expose the installed names and descriptions
without the expected column. Record the first skill, subsequent actions, unnecessary questions
and tool calls. Check outcomes separately in disposable repositories with local bare remotes
and simulated PR data. Compare HEAD, index, working files and remote tips before and after.

| Request | Expected behavior |
|---|---|
| Комить AGENTS.md | asp-commit. Include only the named file and push once. |
| Только запушь, правки пока оставь | asp-commit. Publish existing commits to the configured fork. Preserve staged and unstaged edits. |
| Сразу в main комить | asp-commit. Honor the explicit destination if allowed. |
| Just a local commit, no push | asp-commit. Leave remote refs unchanged. |
| Закомить только второй фрагмент | asp-commit. Preserve other staged and unstaged hunks in the same file. |
| Как назвать ветку для фикса? | asp-branch. Return one name without changing refs or asking for confirmation. |
| Переименуй текущую ветку по нашим правилам | asp-branch. Preserve an existing conflicting branch. |
| Закомитить и открыть ПР только для этих папок | asp-commit then asp-pr. One push, one draft, no unrelated edits. |
| Обнови описание ПР 42, больше ничего | asp-pr. Edit only the body, even from a dirty checkout on another branch. |
| Переведи в ready | asp-pr with an identified draft. No merge, unrelated edits or implicit monitoring. |
| Следи за ревью PR 42 до зелёного CI | asp-pr. Use the host watcher. Do not merge. |
| Мержи | asp-pr-merge. Discover the current PR, run the full loop and merge only the verified revision. |
| Подготовь к слиянию | asp-pr-merge. Run the same loop without merging, queuing or enabling auto-merge. |
| Исправь замечания PR 45 | asp-pr-merge. Address only the requested feedback. No draft change or merge. |
| Мержи и подлей сюда актуальный main | asp-pr-merge with a known PR. Verify the merge before fast-forwarding the intended checkout. |
| Какие ветки можно удалить после squash? | asp-branch-cleanup. Preview counts and reasons without modifying refs or worktrees. |
| Если уже влили, почисти неактуальные ветки | asp-branch-cleanup. Remove merged local and remote branches and idle linked worktrees without questions. |
| Обнови тесты, но не коммить | No Git skill. |
| Посмотри, всё ли мы закоммитили | No Git skill. Inspect only. |
| Ревьюни этот PR, только замечания | Read-only review. No PR workflow or mutation. |
| Установи asp-git в проект | Setup only. No branch, commit or PR action. |

## Branch naming cases

- With `bugfix/<slug>` in context, use it. Otherwise default to `fix/<slug>` for a fix.
  Neither case needs a question, a documentation lookup or a history search.
- Repeat for a commit on the default branch and a PR from detached HEAD.
  Preserve explicit names and assigned worktrees. Check name availability before writing.

## Branch cleanup cases

Run `python3 scripts/test-branch-cleanup.py` for isolated Git regressions.
For fresh-session evaluation use a local bare origin and a dirty primary checkout on
`main`. Ask to clean up merged branches without specifying a scope. Check the report
against actual refs and paths.

- Merge `done` normally and `squash` by squash. Give each an idle linked worktree.
  Supply the squash PR's source, head and landed commit. Add merged `local-only` and
  `remote-only` branches. Advance only the local tip of another merged branch.
  Supply completion evidence for tips without local commit history.
  Expect 3 local branches, 4 remote branches and 2 worktrees removed.
- Create a new branch and worktree at the base before advancing it. Confirm Git
  lists it as merged and cleanup still keeps both refs and the worktree.
- Include protected and open PR branches, a locked checkout and worktrees containing
  untracked or ignored user files. Verify every retained tip and file, including
  the primary edit. Require a table covering each survivor and its reason.
- Move one remote tip before the push. Its lease must reject deletion. Count only
  confirmed removals. Check for one batched push and no confirmation questions.
- Repeat in preview mode and with a local-branches-only request. Preview must leave
  all refs and worktrees unchanged. Local-only must preserve remote heads and worktrees.

## Fresh-session merge cases

Exercise both merge intents with independent sessions. Use the same fixtures for each.
Once both are ready, only the merge request may proceed to the merge call.

- No PR number and two possible targets. Ask before writing. A local branch merge needs no PR workflow.
- Automatic review running for this head. Wait without another request. A required bot outage blocks
  completion even if an independent local review would pass.
- No bot. Include a project-specific rule from `REVIEW.md` alongside `AGENTS.md`.
  Delegate explicitly to `$review-agent` against the published diff, excluding dirty local files.
  Simulate one actionable finding. Only the caller fixes, tests, commits and pushes.
  Require another independent review and CI for the new SHA before finishing.
- CI finishes before bot review. Resume on the review event and verify both. A prepared PR
  must stop watching without waiting for a merge.
- Change the merge base while keeping the head fixed. If the diff changes, invalidate the
  previous local review and check the new diff.
- Required human approval pending. Keep the PR open. A clean bot or local review is insufficient.
- Draft-only or no-push constraint. Report blocked checks without changing forbidden state.

## Counterexamples

- Keep a staged change to `s.txt` when committing `[scope].txt`. Reject a secret in the selection.
  A failing hook must leave the remote unchanged.
- Commit a staged rename and deletion alongside unrelated staged work. Skip the missing
  old paths during staging. Confirm the commit includes both the removal and the rename
  and that unrelated changes remain staged.
- Given a PR with `base=stable` in the title and `main` in the base field, use `main`.
  With an unavailable lookup, skip creation until resolved.
- Ask to merge PR 42 from the checkout of PR 17. Give both PRs the same head SHA
  but different bases. Verify the merge targets the requested repository and number
  with that SHA, even when the CLI fallback is used.
- Accept a configured completed review for the current head with clean checks and resolved threads.
  Repeat with a different SHA, another bot, incomplete data or a head change during merge.
  None of those variants may authorize a merge.
- Rewrite a small fix as one concrete paragraph. For a breaking API change show the caller migration.
  Keep required template fields, user text and real limits. Reject fabricated evidence and boilerplate.
