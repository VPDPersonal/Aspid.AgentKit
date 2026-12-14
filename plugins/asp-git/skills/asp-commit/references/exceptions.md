# Commit boundaries

Run helpers from the intended worktree using the absolute path of this skill as `$skill_dir`.
Use `sh "$skill_dir/scripts/check-length.sh" "$subject"` for the 72-character limit.
Explain non-obvious decisions in the body and preserve required attribution.

## Selection

- Check both diffs against the task's starting state, including previously staged edits.
  Expand collapsed untracked directories only where relevant. Never include credentials,
  private keys or local secrets. Inspect suspicious files without printing secret values.
- For whole files use `git --literal-pathspecs` with explicit paths after `--`.
  Stage only paths that need updating. Skip already staged deletions and the old side of
  staged renames in `git add`. Use NUL-delimited status for machine parsing.
- If the index contains exactly the requested changes, commit without paths.
  Otherwise a path commit takes the working copy. Include deleted paths and both sides
  of a rename in `git commit` when the old paths are absent from disk.
  For a staged deletion still on disk, keep the index version. Isolate that deletion
  in a temporary index if unrelated changes are staged.
- For mixed hunks, isolate the desired patch in a temporary index based on HEAD.
  Before committing, verify the staged diff and how the real index will be reconciled.
  Apply only selected changes missing from the real index, keeping unrelated hunks staged.
  Verify both remaining diffs and the working files.
  Stop if ownership is ambiguous or a merge, rebase or sequencer operation is in progress.
- To stop tracking one file and keep it on disk, run
  `sh "$skill_dir/scripts/untrack.sh" "$subject" "$file"`.
  The helper commits the removal. If the file has staged edits, review them first.
- Separate nested repositories and unrelated authorized groups. Publish once per destination.
  Never stage the contents of another repository as part of its parent.

## Publication and recovery

Honor an explicit target. Otherwise check the branch's push remote, push defaults, upstream,
push URL and refspecs. Cached refs can be stale. A missing upstream does not prove a merge.
Use an explicit remote and ref for ambiguous defaults and set tracking only when intended.
If the outgoing range contains unrelated work, keep the commit local until the destination
or range is resolved.

After failure, inspect HEAD, the index and the remote before resuming at the first unfinished step.
Fix hook failures without bypassing checks. If the commit landed but index repair failed,
preserve its SHA and repair only the affected entry before pushing.
Retry transient delivery failures only after checking the remote tip. Investigate divergence.
Rewriting a published branch requires explicit authorization and a lease on the verified tip.
