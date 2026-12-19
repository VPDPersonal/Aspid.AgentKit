# Writing for reviewers

Use plain English. Explain what someone will notice and the reason they would miss in the diff.
A small fix can fit in two sentences. For a typical change, 30–80 words of visible prose
is a useful guide. Follow required templates, remove unused optional sections and keep
the author's wording when editing.

Choose the smallest example that makes the change clear. These are alternatives.

## A fix

> If you staged a README edit and then stopped tracking a local config file, both changes
> could end up in one commit. The removal now uses a temporary index. The README edit
> stays staged and the config file stays on disk.

## A breaking API change

> **Breaking change.** Drop `memberName` from `BindSafely` and `UnbindSafely`.
>
> ```diff
> - binder.BindSafely(in context, memberName);
> + binder.BindSafely(in context);
> ```
>
> If the third binder throws, binding stops and the first two stay bound.
> During cleanup, the remaining binders still get a chance to release their resources.

## A large generated diff

> Start with the lifecycle tests. Can a View recover after initialization fails?
> The generated API reference accounts for 1,056 files because each binder page
> also lists its extension methods.

## Final pass

- Include a measured comparison, a short diff, a diagram or [matched captures](media.md)
  when it saves reading. State what to look for. Link the actual migration or review entry point.
- Keep blockers, compatibility limits and required actions visible. Use an alert for a real
  decision. Put useful test detail under a short result, for example
  `<details><summary>12 PlayMode tests passed on Unity 6000.6.5f1</summary>`.
  Report only verified results and name consequential gaps. Skip routine CI narration.
- Refresh the description against the full current diff after material changes.
  Cut title echoes, generic claims, file inventories, session history and filler headings.
  Avoid repeating the same fact in text and code.
