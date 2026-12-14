# Choosing a branch name

Stop once the convention for this kind of work is clear.

1. Check applicable project instructions (`AGENTS.md`, `CLAUDE.md`), `CONTRIBUTING.md`
   and relevant Git documentation. Respect naming checks in CI, hooks and repository rules.
2. If undocumented, sample recent merged PR **head branch names** for similar work.
   Use remote branches, then local branches if needed. Skip unavailable sources.
   Separate release and stack workflows. Ignore bot branches and generated worktree
   names unless they are part of the project's convention.
3. Follow a clearly dominant pattern. Infer only what the examples support.
   For example, repeated `bugfix/PROJ-123-short-purpose` names suggest a ticket ID.
   Use the actual ticket or ask if required. Never invent one.

If credible patterns compete or written rules conflict with known practice, show examples
and ask which convention to follow before choosing a name. Only offer names that pass
known checks.
With little or no evidence, use the skill default and briefly flag the assumption.

When you first infer a clear convention, offer to document it alongside the result.
If resolving a conflict, include the offer in the same question. Skip the offer for
the default alone. Only edit documentation with approval. Use the project's existing guide
or `## Git` in the root `AGENTS.md` if no guide exists. Keep one source of truth and leave
installed skills untouched.
