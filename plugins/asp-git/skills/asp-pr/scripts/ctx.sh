#!/bin/sh
# Read identity and base candidates for a new PR. Existing PR actions use the PR identifier.
set -eu

if [ "$#" -lt 1 ] || [ "$#" -gt 5 ] || [ -z "$1" ]; then
  printf '%s\n' 'Usage: ctx.sh <worktree> [<host/owner/repo> [<head-owner> [<base-branch> [<published-branch>]]]]' >&2
  exit 2
fi
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR
if ! CDPATH='' cd -- "$1" || [ "$(git rev-parse --is-inside-work-tree 2>/dev/null)" != true ]; then
  printf '%s\n' 'Target is not a Git worktree.' >&2
  exit 1
fi

head_ref=$(git symbolic-ref --quiet HEAD) || head_ref=
branch=${head_ref#refs/heads/}
sha=$(git rev-parse --verify HEAD 2>/dev/null) || sha=
printf 'HEAD %s %s\n' "${branch:-detached}" "${sha:-unborn}"

repository=${2:-}
head_owner=${3:-}
base=${4:-}
published_branch=${5:-}
case "$head_owner" in
  *[!a-zA-Z0-9_-]*) printf '%s\n' 'PR unknown invalid-head-owner'; exit 2 ;;
esac
case "$repository" in
  -*) printf '%s\n' 'REPO unknown invalid-repository'; exit 2 ;;
esac
if [ -n "$published_branch" ] && ! git check-ref-format "refs/heads/$published_branch"; then
  printf '%s\n' 'PR unknown invalid-head-branch'
  exit 2
fi

source=explicit
if [ -z "$base" ] && [ -n "$branch" ]; then
  base=$(git config --get "branch.$branch.gh-merge-base") || base=
  source=config
fi
if [ -n "$base" ] && ! git check-ref-format "refs/heads/$base"; then
  printf 'BASE unknown invalid-%s\n' "$source"
  exit 1
fi

export GH_PROMPT_DISABLED=1
unresolved_base() {
  if [ -n "$base" ]; then
    printf 'BASE_CANDIDATE %s %s\n' "$base" "$source"
  else
    printf '%s\n' 'BASE unknown repository-unresolved'
  fi
}
if ! command -v gh >/dev/null 2>&1; then
  printf '%s\n' 'REPO unknown gh-unavailable' 'PR unknown gh-unavailable'
  unresolved_base
  exit 0
fi
if [ -n "$repository" ]; then
  set -- "$repository"
else
  set --
fi
if ! metadata=$(gh repo view "$@" --json url,defaultBranchRef \
  --jq '[.url, .defaultBranchRef.name] | map(select(. != null)) | join(" ")' 2>/dev/null); then
  printf '%s\n' 'REPO unknown lookup-failed' 'PR unknown repository-unresolved'
  unresolved_base
  exit 0
fi

url=${metadata%% *}
repository=${url#https://}
case "$url:$repository" in
  https://*:*/*/*) ;;
  *) printf '%s\n' 'REPO unknown unexpected-url' 'PR unknown repository-unresolved'; exit 1 ;;
esac
host=${repository%%/*}
owner_repo=${repository#*/}
default=
case "$metadata" in *" "*) default=${metadata#* } ;; esac

printf 'REPO %s\n' "$repository"
[ -z "$default" ] || printf 'DEFAULT_BRANCH %s\n' "$default"
if [ -z "$base" ]; then
  base=$default
  source=default
fi
if [ -n "$base" ]; then
  printf 'BASE_CANDIDATE %s %s\n' "$base" "$source"
else
  printf '%s\n' 'BASE unknown no-default'
fi

if [ -z "$head_owner" ]; then
  printf '%s\n' 'PR unknown head-owner-unspecified'
elif [ -z "$published_branch" ]; then
  printf '%s\n' 'PR unknown head-branch-unspecified'
elif matches=$(gh api --hostname "$host" --method GET --paginate "repos/$owner_repo/pulls" \
  --raw-field "state=all" --raw-field "head=$head_owner:$published_branch" --raw-field "per_page=100" \
  --jq '.[] | {number, state: (if .merged_at then "merged" else .state end), draft, url: .html_url, base: .base.ref, headRepo: .head.repo.full_name, headRef: .head.ref, headSha: .head.sha} | tojson' 2>/dev/null); then
  if [ -n "$matches" ]; then
    printf '%s\n' "$matches" | while IFS= read -r match; do printf 'PR %s\n' "$match"; done
  else
    printf '%s\n' 'PR none'
  fi
else
  printf '%s\n' 'PR unknown lookup-failed'
fi
