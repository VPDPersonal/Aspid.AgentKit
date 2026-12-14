#!/bin/sh
# Keep the working copy and leave unrelated staged changes in the caller's index.
set -eu
if [ "$#" -ne 2 ] || [ -z "$1" ] || { [ ! -f "$2" ] && [ ! -L "$2" ]; }; then
  echo 'Usage: untrack.sh <subject> <tracked-file>' >&2
  exit 2
fi
sh "$(dirname "$0")/check-length.sh" "$1"

if [ -n "${GIT_DIR:-}${GIT_COMMON_DIR:-}${GIT_INDEX_FILE:-}${GIT_WORK_TREE:-}" ]; then
  echo 'Run untrack.sh from the intended worktree without Git directory or index overrides.' >&2
  exit 1
fi
base=$(git rev-parse --verify HEAD)
git_dir=$(git rev-parse --absolute-git-dir)
for operation in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply sequencer; do
  if [ -e "$git_dir/$operation" ]; then
    printf 'Finish the active Git operation before untracking (%s).\n' "$operation" >&2
    exit 1
  fi
done
unmerged=$(git ls-files --unmerged)
if [ -n "$unmerged" ]; then
  echo 'Resolve the unmerged index before untracking.' >&2
  exit 1
fi
if ! git --literal-pathspecs diff --cached --quiet "$base" -- "$2"; then
  echo 'Review staged changes to the requested file first.' >&2
  exit 1
fi

temp_dir=$(mktemp -d)
trap 'rm -rf -- "$temp_dir"' EXIT
(
  export GIT_INDEX_FILE="$temp_dir/index"
  git read-tree "$base"
  git --literal-pathspecs rm --quiet --cached -- "$2"
  # Check once on all Git versions and again inside commit on Git with config-based hooks.
  export ASPID_UNTRACK_BASE="$base"
  guard=$(cat <<'CHECK'
if [ "$(git rev-parse --verify HEAD)" != "$ASPID_UNTRACK_BASE" ]; then
  echo 'HEAD changed before commit. Recheck the worktree.' >&2
  exit 1
fi
CHECK
  )
  sh -c "$guard"
  git -c "hook.asp-untrack-$$.event=pre-commit" -c "hook.asp-untrack-$$.command=$guard" commit -m "$1"
)

commit=$(git rev-parse HEAD)
if ! git --literal-pathspecs diff --cached --quiet "$base" -- "$2" ||
   ! git --literal-pathspecs restore --source="$commit" --staged -- "$2"; then
  printf 'Commit %s created. The real index still needs review for the requested file.\n' "$commit" >&2
  exit 1
fi
