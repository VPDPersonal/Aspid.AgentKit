#!/bin/sh
# Report local worktree and tracking facts without changing refs or contacting remotes.
set -eu
if [ "$#" -ne 1 ] || [ -z "$1" ]; then
  echo 'Usage: ctx.sh <worktree>' >&2
  exit 2
fi
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_INDEX_FILE
CDPATH='' cd -- "$1"

# Read porcelain paths relative to the root. Quote unusual characters.
print_context() {
  status=$(git --no-optional-locks -c core.quotePath=true -c status.relativePaths=false \
    status --porcelain=v2 --branch --ahead-behind --untracked-files=normal </dev/null)
  IFS= read -r top
  IFS= read -r git_dir
  if IFS= read -r _; then
    # A newline in either path prevents splitting the two output lines.
    git_dir=$(git rev-parse --absolute-git-dir)
    top='(path contains a newline)'
  fi
  printf 'WORKTREE %s\n' "$top"
  for operation in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply sequencer; do
    if [ -e "$git_dir/$operation" ]; then
      printf 'OPERATION %s\n' "$operation"
    fi
  done

  branch=${status#*'# branch.head '}
  branch=${branch%%'
'*}
  ref="refs/heads/$branch"
  [ "$branch" != '(detached)' ] || ref=HEAD
  facts=$(git for-each-ref --format='%(refname)%09%(push:remotename)%09%(push)%09%(symref)' \
    "$ref" 'refs/remotes/*/HEAD')
  # A configured destination can be a credential-bearing URL.
  if [ -n "$facts" ]; then
    printf '%s\n' "$facts" | awk -F '\t' -v branch="$ref" '
      $1 == branch {
        if ($2 != "" && $2 != "." && $2 !~ /[:@[:space:]]/)
          print "GIT_PUSH_REMOTE " $2
        if ($3 ~ /^refs\//) print "PUSH_TRACKING_REF " $3
      }
      $1 ~ /^refs\/remotes\// && $4 != "" { print "CACHED_DEFAULT_REF " $4 }
    '
  fi
  printf '%s\n' "$status"
}

# Run both independent reads concurrently. Missing path lines fail the consumer.
git rev-parse --show-toplevel --absolute-git-dir | print_context
