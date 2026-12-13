#!/bin/sh
# Check the commit, the real index and the working copy without using a remote.
set -eu
helper=$(CDPATH='' cd -- "$(dirname "$0")/../plugins/asp-git/skills/asp-commit/scripts" && pwd)/untrack.sh
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null HOME="$tmp"
git init -q "$tmp/repo"
cd "$tmp/repo"
git config user.name Test
git config user.email test@example.invalid
mkdir folder
echo tracked > 'folder/local config'
echo original > other
git add -- 'folder/local config' other
git commit -qm initial
echo staged > other
git add -- other
echo unstaged > other
cd folder
echo edited > 'local config'
git add -- 'local config'
before=$(git write-tree)
if sh "$helper" 'test: stop tracking' 'local config' >"$tmp/log" 2>&1; then
  echo 'Unexpected removal of staged changes' >&2
  exit 1
fi
grep -Fq 'Review staged changes' "$tmp/log"
[ "$before" = "$(git write-tree)" ]
git restore --staged -- 'local config'
sh "$helper" 'test: stop tracking' 'local config'
[ "$(cat 'local config')" = edited ]
cd ..
[ "$(git diff --name-status HEAD^ HEAD)" = "$(printf 'D\tfolder/local config')" ]
[ "$(git diff --cached --name-only)" = other ]
[ "$(git show :other)" = staged ]
[ "$(cat other)" = unstaged ]
echo 'Untracking checks passed.'
