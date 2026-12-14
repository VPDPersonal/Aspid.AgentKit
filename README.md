<div align="center">

# Aspid.AgentKit

The [Agent Skills](https://agentskills.io) I use to develop my projects

<sub>Antigravity · Claude Code · Codex · Cursor · Gemini CLI · GitHub Copilot · other agents</sub>

[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-blue)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

</div>

## Sets

Skills specific to a library live in the library's own repository.

| Set | Skills |
|---|---|
| [git](#asp-git) | `asp-branch`, `asp-branch-cleanup`, `asp-commit`, `asp-pr`, `asp-pr-merge` |
| [csharp](plugins/asp-csharp/skills) | `asp-csharp-style`, `asp-xmldoc` |
| [readme](plugins/asp-readme/skills) | `asp-readme` |
| [release](plugins/asp-release/skills) | `asp-release-verify`, `asp-release-posts` |

## Install

### From GitHub with a project lock

For shared projects, run [Skills CLI](https://github.com/vercel-labs/skills) from the project root.
Choose the skills and clients before running these commands. They can overwrite existing files.
Use the first example for the entire Git set or the second for C# style alone.

```sh
npx --yes skills@1.9.0 add VPDPersonal/Aspid.AgentKit/plugins/asp-git --skill '*' -a codex -a claude-code -y
npx --yes skills@1.9.0 add VPDPersonal/Aspid.AgentKit/plugins/asp-csharp --skill asp-csharp-style -a codex -a claude-code -y
```

Commit the generated `skills-lock.json` with the installed files and links. Check that only the
requested entries changed. By default Claude Code links to the shared copy in `.agents/skills`.
Add `--copy` for separate copies. Use `npx skills update` for managed updates.
For a personal installation outside the project, add `-g`.

When adopting an existing local copy, try the command in a disposable checkout first.
If all skill files and links match, only the generated lock entry needs to change.
Preserve any local differences for review. The old `asp-git` path is a compatibility symlink.
Use `plugins/asp-git` for new installs.

### From a local checkout

Use the local installer for unpublished changes, offline copies or local plugins.
It checks existing pins and leaves `skills-lock.json` untouched. A local `current` result
means the files match this checkout. It does not verify GitHub provenance.

Run once at the root of this checkout on macOS or Linux with Python 3.9 or newer.

```sh
./asp-agentkit/scripts/asp-agentkit --setup
```

This links the command in `~/.local/bin` and the [setup skill](asp-agentkit/SKILL.md) in `~/.agents/skills`
to this checkout. Keep it in place and include `~/.local/bin` in your `PATH`.
Run the following commands from your target project or pass `-C /path/to/project`.

### Portable project skills

```sh
asp-agentkit --list
asp-agentkit git readme --check
asp-agentkit git readme
asp-agentkit -a antigravity csharp
```

By default the installer copies whole skill folders to `.agents/skills` and `.claude/skills`.
Commit the copies to share them with the team. Choose a single skill with `asp-agentkit asp-branch`.
Repeat `-a` to select multiple clients.

| Project directory | Agent IDs for `-a` |
|---|---|
| `.agents/skills` | `antigravity`, `antigravity-cli`, `codex`, `cursor`, `gemini-cli`, `github-copilot`, `opencode`, `universal` |
| `.claude/skills` | `claude-code` |

Clients using the same directory see the same files. Use `universal` for other clients that read `.agents/skills`.
The installer copies local changes too. It skips separate copies supplied by an enabled Claude plugin.
It stops on pinned or modified skills. Repeating the command adds only missing items.

### Local project plugins

```sh
asp-agentkit --plugins git csharp --check
asp-agentkit --plugins git csharp
```

This configures the [local marketplace](.claude-plugin/marketplace.json) for Codex and Claude Code.
Use `-a codex` or `-a claude-code` to target only one. Use complete sets in a trusted project.
The settings in `.codex/config.toml` and `.claude/settings.json` contain an **absolute path to this checkout**.
Keep these settings local. For shared repositories prefer portable skills.
Reading Codex settings requires Python 3.11+ or `tomli` on older Python.

The installer only writes configuration. In a trusted project, check the client's plugin list.
If Codex lists a plugin as available but uninstalled, install it in the intended profile.
If Claude Code has not registered the local marketplace, run
`claude plugin marketplace add /path/to/Aspid.AgentKit --scope project` from the target project.
Avoid installing the same set twice through plugins and copies.

For [Antigravity](https://antigravity.google/docs/skills/), use `-a antigravity` for a project.
For a personal plugin across projects, run `agy plugin install ./plugins/asp-git` from AgentKit.

### OpenAI Dot

[Connect this computer](https://learn.chatgpt.com/docs/dots/computers-and-apps) in the ChatGPT desktop app.
Keep ChatGPT open and the computer online. Try “Use asp-agentkit on my Mac to install Git and README
in /path/to/project for Antigravity and Claude Code. Verify the result.”

### Verification

`--check` leaves the project untouched. Exit 0 means no changes needed, 1 means missing items,
and 2 means a conflict or error. Check plugin loading separately.
Run `python3 scripts/test-agentkit.py` to test the installer in isolated projects.

Each [marketplace](.claude-plugin/marketplace.json) entry points to one folder under `plugins/`.
Keep the shared skills in `skills/` alongside the Agent Plugins manifest `plugin.json`
and Claude metadata in `.claude-plugin/plugin.json`. Register only general sets.

## asp-git

| Skill | Example | Behavior |
|---|---|---|
| [asp-branch](plugins/asp-git/skills/asp-branch/SKILL.md) | “Name a branch for this fix” | Suggests a name. Creates or renames only on request. |
| [asp-commit](plugins/asp-git/skills/asp-commit/SKILL.md) | “Commit README.md” | Commits the selection and pushes by default. “Local only” skips the push. “Push” alone leaves edits untouched. |
| [asp-pr](plugins/asp-git/skills/asp-pr/SKILL.md) | “Open a PR” | Defaults to a draft. Also handles edits, ready and observation. |
| [asp-pr-merge](plugins/asp-git/skills/asp-pr-merge/SKILL.md) | “Prepare for merge” | Runs review, fixes and CI. Only an explicit merge request also merges the PR. |
| [asp-branch-cleanup](plugins/asp-git/skills/asp-branch-cleanup/SKILL.md) | “Clean up merged branches” | Verifies merge evidence and worktrees. Defaults to local branches. |

Use plain language or pick the skill from the client's list. For example, use `$asp-pr` in Codex
or `/asp-pr` in Claude Code for portable copies. The plugin lists `asp-git:asp-pr` in Codex
and `/asp-git:asp-pr` in Claude Code.
Installing the set adds no Git hooks. A request to merge does not authorize branch cleanup.

### Branch names

When a new branch needs a name, `asp-branch` reuses project rules. If none are documented,
it looks at [recent merged PRs and existing branches](plugins/asp-git/skills/asp-branch/references/conventions.md).
It asks when conventions conflict and falls back to names like `fix/handle-null-target`
when evidence is sparse. It can offer to record an inferred convention in the project guide
or `AGENTS.md`. Writing it requires approval.

### Pull requests

Use the host's PR tools or [GitHub CLI](https://cli.github.com) for GitHub operations.
For CLI media uploads, check for `--attach`. Use [gh-stack](https://github.com/github/gh-stack)
when the project uses that workflow.

Follow the project template and any scopes, labels and review rules in `.claude/asp-pr.md`.
[Write for reviewers](plugins/asp-git/skills/asp-pr/references/writing.md) with a short example
or comparison when it helps. For Unity Editor visuals use `asp-unity-capture` directly when available.

### Preparing and merging

In a fresh session, [asp-pr-merge](plugins/asp-git/skills/asp-pr-merge/SKILL.md) identifies the PR
from the request, a linked PR or the published branch. It checks the current revision,
addresses actionable findings and repeats verification after each push. “Prepare for merge”
stops before merging. “Merge” runs the same checks and merges only the verified revision.
“Mark ready” changes draft status only. The Git set includes both PR skills.
For a standalone copy, install `asp-agentkit asp-pr-merge` in the target project.

The project chooses the reviewer. With a configured bot, verify its result for the current head.
Without one, the skill requests an independent local review using `$review-agent` where available.
Local findings cannot satisfy required GitHub approvals.

Keep shared review criteria under `## Code Review Rules` in the applicable `AGENTS.md`
for [Codex on GitHub](https://learn.chatgpt.com/docs/third-party/github).
The merge skill also reads an optional repository `REVIEW.md` explicitly and passes those
rules to the local reviewer. Installing the skill leaves Codex settings unchanged.

### Local checks

Run the installer and Git tests without publishing anything. The Git fixtures use temporary repositories,
local remotes and a simulated GitHub CLI. Check [routing and behavior](scripts/test-git-skills.md) separately.

```sh
python3 scripts/test-agentkit.py
python3 scripts/test-commit.py
python3 scripts/test-pr-context.py
sh scripts/test-untrack.sh
```

## License

[MIT](LICENSE)
