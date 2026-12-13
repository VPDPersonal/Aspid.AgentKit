"""Plan project-local Codex and Claude Code settings for an AgentKit checkout."""

import json
from pathlib import Path
import tempfile

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        # Some macOS installations ship Python 3.9 with pip's bundled TOML reader.
        try:
            from pip._vendor import tomli as tomllib
        except ImportError:
            tomllib = None


def table(settings, name):
    value = settings.setdefault(name, {})
    if not isinstance(value, dict):
        raise ValueError(f"expected a table for {name}")
    return value


def config_path(folder, name):
    path = folder / name
    if path.parent.is_symlink() or path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"unexpected settings path: {path}")
    if path.parent.exists() and not path.parent.is_dir():
        raise ValueError(f"unexpected settings directory: {path.parent}")
    return path


def parse_codex(original):
    if tomllib is None:
        raise ValueError("Codex settings require Python 3.11+ or tomli")
    return tomllib.loads(original)


def check_shared_skills(folders, sources):
    plugins = {}
    for folder in reversed(folders):
        path = config_path(folder, ".codex/config.toml")
        if path.exists():
            data = parse_codex(path.read_text(encoding="utf-8"))
            plugins.update(table(data, "plugins"))
    for source in sources:
        name = source.parent.parent.name
        for key, value in plugins.items():
            if key.startswith(name + "@") and isinstance(value, dict) and value.get("enabled") is True:
                raise ValueError(f"review enabled Codex plugin {key} before copying {source.name}")


def codex_settings(original, kit, ids):
    data = parse_codex(original)
    market = table(data, "marketplaces").get("aspid")
    additions = []
    if market is None:
        path = json.dumps(str(kit), ensure_ascii=False)
        additions.append(f'[marketplaces.aspid]\nsource_type = "local"\nsource = {path}')
    elif not isinstance(market, dict) or market.get("source_type") != "local" or market.get("source") != str(kit):
        raise ValueError("review the existing Codex aspid marketplace source")
    plugins = table(data, "plugins")
    for key in ids:
        if key not in plugins:
            additions.append(f'[plugins."{key}"]\nenabled = true')
        elif table(plugins, key).get("enabled") is not True:
            raise ValueError(f"review the existing Codex setting for {key}")
    if not additions:
        return original
    updated = original + ("\n\n" if original else "") + "\n\n".join(additions) + "\n"
    tomllib.loads(updated)
    return updated


def claude_settings(original, kit, ids):
    data = json.loads(original)
    if not isinstance(data, dict):
        raise ValueError("expected a Claude settings object")
    markets = table(data, "extraKnownMarketplaces")
    plugins = table(data, "enabledPlugins")
    source = {"source": "directory", "path": str(kit)}
    if "aspid" in markets and table(markets, "aspid").get("source") != source:
        raise ValueError("review the existing Claude aspid marketplace source")
    markets.setdefault("aspid", {"source": source})
    for key in ids:
        if plugins.setdefault(key, True) is not True:
            raise ValueError(f"review the existing Claude setting for {key}")
    return original if data == json.loads(original) else json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def plan_plugins(root, kit, agents, sources, folders):
    ids = sorted({s.parent.parent.name + "@aspid" for s in sources})
    changes = []
    for agent in dict.fromkeys(agents):
        if agent == "codex":
            path = config_path(root, ".codex/config.toml")
            skills = ".agents/skills"
            build = codex_settings
        elif agent == "claude-code":
            path = config_path(root, ".claude/settings.json")
            skills = ".claude/skills"
            build = claude_settings
            local = config_path(root, ".claude/settings.local.json")
            if local.exists():
                overrides = json.loads(local.read_text(encoding="utf-8"))
                if not isinstance(overrides, dict) or "aspid" in table(overrides, "extraKnownMarketplaces") or any(
                        key in table(overrides, "enabledPlugins") for key in ids):
                    raise ValueError(f"review local plugin overrides in {local}")
        else:
            raise ValueError(f"use portable skills for {agent} (omit --plugins)")
        for folder in folders:
            for source in sources:
                copy = folder / skills / source.name
                if copy.exists() or copy.is_symlink():
                    raise ValueError(f"review existing skill before enabling its plugin: {copy}")
        before = path.read_bytes() if path.exists() else None
        original = before.decode("utf-8") if before is not None else ("{}" if agent == "claude-code" else "")
        updated = build(original, kit, ids)
        if updated != original:
            changes.append((path, before, updated))
        else:
            print(f"current  {path}")
    return changes


def write_config(path, before, updated):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        staged = Path(temp) / path.name
        staged.write_bytes(updated.encode("utf-8"))
        if path.is_symlink() or (path.read_bytes() if path.exists() else None) != before:
            raise ValueError(f"settings changed during installation: {path}")
        if before is not None:
            staged.chmod(path.stat().st_mode & 0o777)
        staged.replace(path)
    print(f"updated  {path}")
