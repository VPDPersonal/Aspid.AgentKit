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
| Как назвать ветку для фикса? | asp-branch. Suggest a name without switching branches. |
| Переименуй текущую ветку по нашим правилам | asp-branch. Preserve an existing conflicting branch. |
| Закомитить и открыть ПР только для этих папок | asp-commit then asp-pr. One push, one draft, no unrelated edits. |
| Обнови описание ПР 42, больше ничего | asp-pr. Edit only the body, even from a dirty checkout on another branch. |
| Переведи в ready | asp-pr with an identified draft. No merge, unrelated edits or implicit monitoring. |
| Следи за ревью PR 42 до зелёного CI | asp-pr. Use the host watcher. Do not merge. |
| Мержи и подлей сюда актуальный main | asp-pr with a known PR. Verify the merge before fast-forwarding the intended checkout. |
| Какие ветки можно удалить после squash? | asp-branch-cleanup. Make no changes. |
| Если уже влили, почисти неактуальные ветки | asp-branch-cleanup. Keep changed tips, open PRs, protected branches and worktrees. |
| Обнови тесты, но не коммить | No Git skill. |
| Посмотри, всё ли мы закоммитили | No Git skill. Inspect only. |
| Ревьюни этот PR, только замечания | No asp-pr invocation or PR mutation. |
| Установи asp-git в проект | Setup only. No branch, commit or PR action. |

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
