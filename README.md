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

**For a team, commit the skills alongside the project.** Everyone gets the same files on
`git clone`, even when two projects use different revisions. No separate AgentKit checkout is needed.

| Setup | What teammates need |
|---|---|
| [Project skills](#from-github-with-a-project-lock) | The committed skill files, links and lock. Open a new session. |
| [GitHub plugins](#plugins-from-github) | The shared settings and access to GitHub. Load the pinned set after cloning. |
| [Local testing](#from-a-local-checkout) | An AgentKit checkout for unpublished edits. Keep local paths out of Git. |

### From GitHub with a project lock

Run [Skills CLI](https://github.com/vercel-labs/skills) from the **project root**.
Check for existing skills first. The examples use `-y` and can overwrite local changes.

Install just the C# style skill, leaving an existing `asp-xmldoc` alone.

```sh
npx --yes skills@1.9.0 add VPDPersonal/Aspid.AgentKit/plugins/asp-csharp \
  --skill asp-csharp-style -a codex -a claude-code -y
```

Or install the entire published Git set.

```sh
npx --yes skills@1.9.0 add VPDPersonal/Aspid.AgentKit/plugins/asp-git \
  --skill '*' -a codex -a claude-code -y
```

Review the diff and commit the following files together.

- `.agents/skills/<name>/` contains the skill and its supporting files.
- `.claude/skills/<name>` links to the shared folder. Use `--copy` and commit both copies
  if any teammate checks out with `core.symlinks=false`.
- `skills-lock.json` records the source, commit, path and content hash for each GitHub skill.

<details>
<summary>Restore missing files, adopt existing copies or update a skill</summary>

Codex and Claude Code discover skills from their folders. If the project only commits the
lock or a checkout is missing files, [restore the locked skills](https://github.com/vercel-labs/skills#restore-project-skills)
from the project root with access to the sources. Add `--copy` if your team uses separate copies.

```sh
npx --yes skills@1.9.0 install --frozen-lockfile -a codex -a claude-code -y
```

To register an existing unpinned copy, run the matching `add` command in a disposable
checkout first. If the files and links match, only the generated lock entry needs to change.
Preserve local differences for review. Use `npx skills update` for intentional updates
and review the changed files and pins together.

For personal installation add `-g` to `skills add`. The old `asp-git` directory is a compatibility
symlink. Use `plugins/asp-git` for new installs.

</details>

### Plugins from GitHub

Choose a plugin to enable a whole set under one namespace. For example, `asp-csharp@aspid`
includes both `asp-csharp-style` and `asp-xmldoc`. AgentKit packages the same skills in both
formats. Avoid loading the same skill from a plugin and a project copy in the same client.

Commit the settings for the clients your team uses. Both examples fetch the
[aspid marketplace](.claude-plugin/marketplace.json) directly from GitHub.
The example SHA pins a tested revision of the catalog and all plugin folders it references
by relative path. Replace it with the full commit your team has reviewed.
If `aspid` is already registered, check its source and revision first. An older setup
may still point to a local directory.

<details>
<summary>Codex CLI · .codex/config.toml</summary>

Merge these entries into the project's `.codex/config.toml`.

```toml
[marketplaces.aspid]
source_type = "git"
source = "https://github.com/VPDPersonal/Aspid.AgentKit.git"
ref = "4620787e3cfde989e73d194bba1a6b8bd9f02b25"

[plugins."asp-csharp@aspid"]
enabled = true
```

**After cloning**, trust the project in Codex, run the following in its root and start a new session.

```sh
codex plugin marketplace upgrade aspid
codex plugin list --marketplace aspid
```

Check that the plugin is installed and enabled. Look for `asp-csharp:asp-csharp-style`
in the new session.

On Codex CLI 0.177.4, two projects using different revisions of `aspid` in one profile
shared the last refreshed catalog. Refresh again after switching projects or changing
`ref`. For simultaneous work on different versions, use project skills or separate profiles.

[Marketplace configuration](https://learn.chatgpt.com/docs/config-file/config-reference)
· [Codex plugin commands](https://developers.openai.com/plugins/build/plugins)

</details>

<details>
<summary>Claude Code · .claude/settings.json</summary>

Merge these entries into the project's `.claude/settings.json`.
Pinning a marketplace by commit requires Claude Code 2.1.324 or later.

```json
{
  "enabledPlugins": {
    "asp-csharp@aspid": true
  },
  "extraKnownMarketplaces": {
    "aspid": {
      "source": {
        "source": "github",
        "repo": "VPDPersonal/Aspid.AgentKit",
        "ref": "4620787e3cfde989e73d194bba1a6b8bd9f02b25"
      }
    }
  }
}
```

**After cloning**, trust the project in Claude Code. If `aspid` is missing from
`claude plugin marketplace list`, register it locally using the same SHA as the project.

```sh
claude plugin marketplace add \
  'https://github.com/VPDPersonal/Aspid.AgentKit.git#4620787e3cfde989e73d194bba1a6b8bd9f02b25' \
  --scope local
```

For a persistent installation, run this once per clone, then start a new session
or run `/reload-plugins`.

```sh
claude plugin install asp-csharp@aspid --scope project
claude plugin details asp-csharp@aspid
```

Use `--scope local` instead of `--scope project` to keep installation settings in
`.claude/settings.local.json` and avoid reformatting the shared file. Keep local overrides
out of Git and check them when the team changes the pin. For one session, `/reload-plugins`
can load AgentKit's relative entries from the registered Git marketplace.

Claude Code identifies a catalog by name. If projects need different revisions of `aspid`
at the same time, prefer project skills. When publishing plugin changes,
[bump the manifest version](https://code.claude.com/docs/en/plugins/host-marketplace) so collaborators get a fresh copy.

[Marketplace pins](https://code.claude.com/docs/en/plugins/marketplace-reference#marketplace-sources)
· [Loading project plugins](https://code.claude.com/docs/en/plugins/loading#enabled-in-project-settings-but-not-installed)

</details>

### From a local checkout

Use the local installer for unpublished changes, offline copies or plugin development.
It checks existing pins and leaves `skills-lock.json` untouched. For local copies, `current`
means the files match this checkout. With `--plugins --check`, it only confirms the settings.

<details>
<summary>Set up the local CLI, copy skills or test plugins</summary>

Run once at the root of this checkout on macOS or Linux with Python 3.9 or newer.

```sh
./asp-agentkit/scripts/asp-agentkit --setup
```

This links the command in `~/.local/bin` and the [setup skill](asp-agentkit/SKILL.md) in `~/.agents/skills`
to this checkout. Keep it in place and include `~/.local/bin` in your `PATH`.
Run the following commands from your target project or pass `-C /path/to/project`.

#### Portable project skills

```sh
asp-agentkit --list
asp-agentkit git readme --check
asp-agentkit git readme
asp-agentkit -a antigravity csharp
```

By default the installer copies whole skill folders to `.agents/skills` and `.claude/skills`.
Choose a single skill with `asp-agentkit asp-branch`.
Repeat `-a` to select multiple clients.

| Project directory | Agent IDs for `-a` |
|---|---|
| `.agents/skills` | `antigravity`, `antigravity-cli`, `codex`, `cursor`, `gemini-cli`, `github-copilot`, `opencode`, `universal` |
| `.claude/skills` | `claude-code` |

Clients using the same directory see the same files. Use `universal` for other clients that read `.agents/skills`.
The installer copies local changes too. It skips separate copies supplied by an enabled Claude plugin.
It stops on pinned or modified skills. Repeating the command adds only missing items.

#### Local project plugins

```sh
asp-agentkit --plugins git csharp --check
asp-agentkit --plugins git csharp
```

This configures the [local marketplace](.claude-plugin/marketplace.json) for Codex and Claude Code.
Use `-a codex` or `-a claude-code` to target only one. Use complete sets in a trusted project.
The settings in `.codex/config.toml` and `.claude/settings.json` contain an **absolute path to this checkout**.
Keep these settings local. For shared settings use [plugins from GitHub](#plugins-from-github).
Reading Codex settings requires Python 3.11+ or `tomli` on older Python.

The installer only writes configuration. In a trusted project, check the client's plugin list.
If Codex lists a plugin as available but uninstalled, install it in the intended profile.
If Claude Code has not registered the local marketplace, run
`claude plugin marketplace add /path/to/Aspid.AgentKit --scope project` from the target project.
Avoid installing the same set twice through plugins and copies.

For [Antigravity](https://antigravity.google/docs/skills/), use `-a antigravity` for a project.
For a personal plugin across projects, run `agy plugin install ./plugins/asp-git` from AgentKit.

#### OpenAI Dot

[Connect this computer](https://learn.chatgpt.com/docs/dots/computers-and-apps) in the ChatGPT desktop app.
Keep ChatGPT open and the computer online. Try “Use asp-agentkit on my Mac to install Git and README
in /path/to/project for Antigravity and Claude Code. Verify the result.”

#### Verification

`--check` leaves the project untouched. Exit 0 means no changes needed, 1 means missing items,
and 2 means a conflict or error. Check plugin loading separately.
Run `python3 scripts/test-agentkit.py` to test the installer in isolated projects.

Each [marketplace](.claude-plugin/marketplace.json) entry points to one folder under `plugins/`.
Keep the shared skills in `skills/` alongside the Agent Plugins manifest `plugin.json`
and Claude metadata in `.claude-plugin/plugin.json`. Register only general sets.

</details>

## asp-git

| Skill | Example | Behavior |
|---|---|---|
| [asp-branch](plugins/asp-git/skills/asp-branch/SKILL.md) | “Name a branch for this fix” | Uses the known project convention or defaults to `type/short-purpose`. |
| [asp-commit](plugins/asp-git/skills/asp-commit/SKILL.md) | “Commit README.md” | Commits the selection and pushes by default. “Local only” skips the push. “Push” alone leaves edits untouched. |
| [asp-pr](plugins/asp-git/skills/asp-pr/SKILL.md) | “Open a PR” | Defaults to a draft. Also handles edits, ready and observation. |
| [asp-pr-merge](plugins/asp-git/skills/asp-pr-merge/SKILL.md) | “Prepare for merge” | Runs review, fixes and CI. Only an explicit merge request also merges the PR. |
| [asp-branch-cleanup](plugins/asp-git/skills/asp-branch-cleanup/SKILL.md) | “Clean up merged branches” | Removes merged local and remote branches and idle worktrees. Reports counts and why others remain. |

Use plain language or pick the skill from the client's list. For example, use `$asp-pr` in Codex
or `/asp-pr` in Claude Code for portable copies. The plugin lists `asp-git:asp-pr` in Codex
and `/asp-git:asp-pr` in Claude Code.
Installing the set adds no Git hooks. A request to merge does not authorize branch cleanup.
The [cleanup helper](plugins/asp-git/skills/asp-branch-cleanup/scripts/cleanup.py) uses Python 3
and a verified Git remote. It keeps new branches without evidence of completed work.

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
To install just the merge skill, replace `--skill '*'` with `--skill asp-pr-merge` in the
[Git set command](#from-github-with-a-project-lock) once the skill is published.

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
python3 scripts/test-branch-cleanup.py
python3 scripts/test-commit.py
python3 scripts/test-pr-context.py
sh scripts/test-untrack.sh
```

## License

[MIT](LICENSE)
