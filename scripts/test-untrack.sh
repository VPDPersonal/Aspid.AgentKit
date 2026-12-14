#!/bin/sh
# Check the commit, the real index and the working copy without using a remote.
set -eu
helper=$(CDPATH='' cd -- "$(dirname "$0")/../plugins/asp-git/skills/asp-commit/scripts" && pwd)/untrack.sh
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_COMMON_DIR
export HOME="$tmp" XDG_CONFIG_HOME="$tmp/config" GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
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

# A literal pathspec must not affect the matching sibling.
echo literal > '[scope]'
echo sibling > s
git --literal-pathspecs add -- '[scope]' s
git commit -qm 'test: add pathspec fixture' -- ':(literal)[scope]' s
sh "$helper" 'test: untrack literal path' '[scope]'
[ "$(git diff --name-status HEAD^ HEAD)" = "$(printf 'D\t[scope]')" ]
[ "$(cat '[scope]')" = literal ]
[ "$(git show HEAD:s)" = sibling ]

# Test in a linked worktree to exercise Git operation paths and its separate index.
git worktree add -q -b untrack-case "$tmp/linked"
cd "$tmp/linked"
git config user.name Test
git config user.email test@example.invalid
echo tracked > target
git add -- target
git commit -qm 'test: add target'
base=$(git rev-parse HEAD)
if GIT_INDEX_FILE="$tmp/alternate-index" sh "$helper" 'test: reject index override' target >"$tmp/log" 2>&1; then
  echo 'Untracking accepted a foreign index' >&2
  exit 1
fi
grep -Fq 'without Git directory or index overrides' "$tmp/log"
[ "$(git rev-parse HEAD)" = "$base" ]
git switch -qc incoming
echo incoming > incoming
git add -- incoming
git commit -qm 'test: add incoming file'
git switch -q untrack-case
git merge --no-commit --no-ff incoming
merge_head=$(git rev-parse --verify MERGE_HEAD)
index=$(git write-tree)
if sh "$helper" 'test: reject active merge' target >"$tmp/log" 2>&1; then
  echo 'Untracking finished an active merge' >&2
  exit 1
fi
grep -Fq 'MERGE_HEAD' "$tmp/log"
[ "$(git rev-parse HEAD)" = "$base" ]
[ "$(git rev-parse --verify MERGE_HEAD)" = "$merge_head" ]
[ "$(git write-tree)" = "$index" ]
git merge --abort
for operation in CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply sequencer; do
  marker=$(git rev-parse --git-path "$operation")
  touch "$marker"
  if sh "$helper" 'test: reject operation' target >"$tmp/log" 2>&1; then
    printf 'Untracking ignored %s\n' "$operation" >&2
    exit 1
  fi
  grep -Fq "$operation" "$tmp/log"
  [ "$(git rev-parse HEAD)" = "$base" ]
  [ -f "$marker" ]
  rm -- "$marker"
done

# Simulate an index read failure before the helper can replace its index.
mkdir "$tmp/bin"
ASPGIT_TEST_GIT=$(command -v git)
export ASPGIT_TEST_GIT
cat >"$tmp/bin/git" <<'WRAPPER'
#!/bin/sh
case "$1" in ls-files) exit 17 ;; esac
exec "$ASPGIT_TEST_GIT" "$@"
WRAPPER
chmod +x "$tmp/bin/git"
if PATH="$tmp/bin:$PATH" sh "$helper" 'test: reject unreadable index' target >"$tmp/log" 2>&1; then
  echo 'Untracking ignored an index read failure' >&2
  exit 1
fi
[ "$(git rev-parse HEAD)" = "$base" ]

mkdir "$tmp/hooks"
git config core.hooksPath "$tmp/hooks"
# Refused commits must preserve HEAD, the index and the working file.
for hook in pre-commit commit-msg; do
  printf '#!/bin/sh\nexit 1\n' >"$tmp/hooks/$hook"
  chmod +x "$tmp/hooks/$hook"
  if sh "$helper" 'test: respect hooks' target >"$tmp/log" 2>&1; then
    echo "Untracking bypassed $hook" >&2
    exit 1
  fi
  [ "$(git rev-parse HEAD)" = "$base" ]
  git diff --cached --quiet
  [ "$(cat target)" = tracked ]
  rm -- "$tmp/hooks/$hook"
done

# Force a real-index write failure after Git records the commit.
cat >"$tmp/hooks/post-commit" <<'HOOK'
#!/bin/sh
unset GIT_INDEX_FILE
touch "$(git rev-parse --git-path index).lock"
HOOK
chmod +x "$tmp/hooks/post-commit"
if sh "$helper" 'test: report partial success' target >"$tmp/log" 2>&1; then
  echo 'Untracking concealed a failed index update' >&2
  exit 1
fi
new=$(git rev-parse HEAD)
grep -Fq "Commit $new created." "$tmp/log"
[ "$(git rev-parse HEAD^)" = "$base" ]
[ "$(git diff --name-status HEAD^ HEAD)" = "$(printf 'D\ttarget')" ]
[ "$(git show :target)" = tracked ]
[ "$(cat target)" = tracked ]
rm -- "$(git rev-parse --git-path index).lock"

# Advance the real branch after the helper takes its snapshot.
git init -q "$tmp/race"
cd "$tmp/race"
git config user.name Test
git config user.email test@example.invalid
echo keep > target
echo before > other
git add -- target other
git commit -qm initial
cat >"$tmp/bin/git" <<'WRAPPER'
#!/bin/sh
set -eu
case " $* " in
  *" $RACE_AT "*)
    if [ -n "${GIT_INDEX_FILE:-}" ]; then
      (
        unset GIT_INDEX_FILE
        echo "$RACE_AT" > other
        "$ASPGIT_TEST_GIT" commit -qm concurrent -- other
        "$ASPGIT_TEST_GIT" rev-parse HEAD > "$RACE_TIP"
      )
    fi
    ;;
esac
exec "$ASPGIT_TEST_GIT" "$@"
WRAPPER
export RACE_TIP="$tmp/concurrent"
for step in read-tree commit; do
  # Older Git versions can only check immediately before starting git commit.
  if [ "$step" = commit ] && ! git -c hook.probe.event=pre-commit -c hook.probe.command=true \
    hook list pre-commit >/dev/null 2>&1; then continue; fi
  rm -f "$RACE_TIP"
  if PATH="$tmp/bin:$PATH" RACE_AT="$step" sh "$helper" 'test: untrack' target >"$tmp/log" 2>&1; then
    echo "Untracking overwrote a concurrent commit at $step" >&2
    exit 1
  fi
  grep -Fq 'HEAD changed' "$tmp/log"
  [ "$(git rev-parse HEAD)" = "$(cat "$RACE_TIP")" ]
  [ "$(git show HEAD:other)" = "$step" ]
  [ "$(git show HEAD:target)" = keep ]
  git diff --quiet HEAD
done
echo 'Untracking checks passed.'
