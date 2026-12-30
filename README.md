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
| [git](#asp-git) | `asp-branch`, `asp-commit`, `asp-pr` |
| [csharp](plugins/asp-csharp/skills) | `asp-csharp-style`, `asp-xmldoc` |
| [readme](plugins/asp-readme/skills) | `asp-readme` |
| [project-docs](#asp-project-docs) | `asp-project-docs` |
| [release](plugins/asp-release/skills) | `asp-release-verify`, `asp-release-posts` |

## Install

### From GitHub

Install one set from the repository root with [skills](https://github.com/vercel-labs/skills).
For another set, replace `asp-git` with the corresponding plugin directory under [plugins](plugins).

```sh
npx skills add VPDPersonal/Aspid.AgentKit/plugins/asp-git --copy
```

The old `asp-git` directory is a compatibility symlink for local checkouts that support symlinks.
Use `plugins/asp-git` for new installs. Add `-g` for personal installation.
Use `npx skills update` for these installations. AgentKit preserves pinned skills.

### From a local checkout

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

The installer only writes configuration. Open the client's plugin list to refresh and check discovery.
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

## asp-project-docs

Use [Code First](plugins/asp-project-docs/skills/asp-project-docs/SKILL.md#code-first)
to document intent, tradeoffs and risks that are hard to infer from the source.
The CLI discovers notes in `docs/architecture/` alongside decisions (ADRs), specs, design guides,
design decisions (DDRs) and visual references. Architecture notes have no approval status.
A root `ARCHITECTURE.md` is optional and can describe project-wide principles.
Search by area to see shared art direction alongside a topic's guides and references.
Keep cross-topic references in `docs/design/references/` and link them from multiple guides.
Check [metadata and replacement links](plugins/asp-project-docs/skills/asp-project-docs/references/metadata.md)
locally before review.

From the project root, install the skill for Codex and Claude Code.

```sh
npx skills add VPDPersonal/Aspid.AgentKit/plugins/asp-project-docs --copy -a codex -a claude-code
```

Run the CLI with [uv](https://docs.astral.sh/uv/) on macOS, Windows, or Linux.

```sh
uv run .agents/skills/asp-project-docs/scripts/asp-project-docs.py search --tags rendering
uv run .agents/skills/asp-project-docs/scripts/asp-project-docs.py search --type architecture --path src/rendering/
uv run .agents/skills/asp-project-docs/scripts/asp-project-docs.py search --area lighting --status accepted
uv run .agents/skills/asp-project-docs/scripts/asp-project-docs.py validate
```

For a local AgentKit checkout, select the set with `asp-agentkit project-docs`.
With a Claude-only installation, use the script under `.claude/skills/`.

## asp-git

| Skill | What it does |
|---|---|
| `asp-branch` | Branch names: `<type>/<short-description>`. The other two skills load it |
| `asp-commit` | Commits only the files of the current session and pushes them |
| `asp-pr` | Draft PR with a short Why / What body; update, ready and merge |

Call a skill by name, `/asp-pr`, or in plain words: "commit", "push", "open a PR".

### Requirements

- [GitHub CLI](https://cli.github.com) (`gh`) for `asp-pr`, version 2.99 or newer for screenshots in the PR body.
- [gh-stack](https://github.com/github/gh-stack) and its skill for stacked pull requests.

### Repository rules

A repository can add its own rules for `asp-pr` in `.claude/asp-pr.md`: the scopes, the labels and a `Review loop`
section for the optional review workflow. Marking a PR ready does not authorize merging it.

For Unity Editor visuals, `asp-pr` can attach files produced by `asp-unity-capture` or another capture tool.
It does not require the separate `unity-capture` agent.

## License

[MIT](LICENSE)
