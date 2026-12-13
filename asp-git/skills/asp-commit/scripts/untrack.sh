#!/bin/sh
# Keep the working copy and leave unrelated staged changes in the caller's index.
set -eu
if [ "$#" -ne 2 ] || [ -z "$1" ] || { [ ! -f "$2" ] && [ ! -L "$2" ]; }; then
  echo 'Usage: untrack.sh <subject> <tracked-file>' >&2
  exit 2
fi
sh "$(dirname "$0")/check-length.sh" "$1"
export GIT_LITERAL_PATHSPECS=1
if ! git diff --cached --quiet HEAD -- "$2"; then
  echo 'Review staged changes to the requested file first.' >&2
  exit 1
fi

temp_dir=$(mktemp -d)
trap 'rm -rf -- "$temp_dir"' EXIT
(
  export GIT_INDEX_FILE="$temp_dir/index"
  git read-tree HEAD
  git rm --quiet --cached -- "$2"
  git commit -m "$1"
)
git restore --staged -- "$2"
