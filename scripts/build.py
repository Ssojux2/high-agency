#!/usr/bin/env python3
"""Assemble the per-harness plugins from the shared skills and the host adapters.

    skills/                              shared, harness-neutral guidance (source of truth)
    roles/                               shared role prompts; each host adds its own frontmatter
    hosts/<host>/adapter/                what only that harness needs (manifest, hooks, routing,
                                         role frontmatter, doctor)
    hosts/<host>/plugins/high-agency/    generated: shared skills and roles overlaid with the adapter
    hosts/<host>/{tests,scripts,...}     that harness's regression suite, validators, and docs

Apart from adapter/, hosts/<host>/ is laid out exactly like that harness's standalone repository.

Usage:
    python scripts/build.py                  rebuild every host's plugin
    python scripts/build.py --check          fail if a committed plugin differs from a fresh build
    python scripts/build.py --export HOST DEST
                                             mirror hosts/HOST (without adapter/) into DEST, a checkout
                                             of that harness's standalone repository
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / "skills"
ROLES = ROOT / "roles"
HOSTS = ROOT / "hosts"
PLUGIN = "high-agency"
# The only shared file a host may replace: which models and roles exist is host knowledge.
HOST_OWNED = {"skills/high-agency-coding/references/model-routing.md"}
SKIP_DIRS = {"__pycache__", ".pytest_cache"}
SKIP_SUFFIXES = {".pyc"}
# Each host's manifest, used to check that every build carries the same version.
MANIFESTS = {
    "claude-code": ".claude-plugin/plugin.json",
    "codex": ".codex-plugin/plugin.json",
    "antigravity": "plugin.json",
}


class File(bytes):
    """File content plus whether it is executable, so hook launchers keep their mode."""
    executable = False


def files_under(base: Path) -> dict[str, File]:
    found = {}
    for path in sorted(base.rglob("*")):
        relative = path.relative_to(base)
        if not path.is_file() or SKIP_DIRS & set(relative.parts) or path.suffix in SKIP_SUFFIXES:
            continue
        found[relative.as_posix()] = entry = File(path.read_bytes())
        entry.executable = os.access(path, os.X_OK)
    return found


def assemble(host: str) -> dict[str, File]:
    plugin = {f"skills/{name}": data for name, data in files_under(SHARED).items()}
    roles = files_under(ROLES)
    for name, data in files_under(HOSTS / host / "adapter").items():
        if name in plugin and name not in HOST_OWNED:
            raise SystemExit(f"{host}: {name} is shared guidance; edit skills/ instead of overriding it")
        role = name.removeprefix("agents/")
        if name.startswith("agents/") and role in roles:
            # The host owns the frontmatter (tools, model, effort); the prompt is shared.
            # Join with the checkout's own line ending, so a CRLF checkout builds what it committed.
            newline = b"\r\n" if b"\r\n" in data else b"\n"
            merged = File(data.rstrip(b"\r\n") + newline * 2 + roles[role])
            # Windows reports every file as executable; keep whatever the host file reported.
            merged.executable = data.executable
            data = merged
        plugin[name] = data
    return plugin


def hosts() -> list[str]:
    return sorted(path.name for path in HOSTS.iterdir() if path.is_dir())


def version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def check_versions() -> list[str]:
    problems = []
    for host in hosts():
        manifest = json.loads((HOSTS / host / "adapter" / MANIFESTS[host]).read_text(encoding="utf-8"))
        if manifest.get("version") != version():
            problems.append(f"{host}: manifest version {manifest.get('version')} != VERSION {version()}")
    return problems


def write(plugin: dict[str, File], destination: Path) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    for name, data in plugin.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(0o755 if data.executable else 0o644)


def differences(plugin: dict[str, File], destination: Path) -> list[str]:
    current = files_under(destination) if destination.exists() else {}
    names = sorted(set(plugin) | set(current))
    return [
        name for name in names
        if plugin.get(name) != current.get(name)
        or getattr(plugin.get(name), "executable", None) != getattr(current.get(name), "executable", None)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--export", nargs=2, metavar=("HOST", "DEST"))
    arguments = parser.parse_args()

    problems = check_versions()
    if arguments.export:
        host, destination = arguments.export
        if host not in hosts():
            raise SystemExit(f"unknown host {host!r}; choose from {', '.join(hosts())}")
        destination = Path(destination).resolve()
        write(assemble(host), destination / "plugins" / PLUGIN)
        # Everything else is copied over the checkout; nothing outside the plugin is deleted.
        for name, data in files_under(HOSTS / host).items():
            if name.startswith(("adapter/", f"plugins/{PLUGIN}/")):
                continue
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            target.chmod(0o755 if data.executable else 0o644)
        print(f"exported {host} -> {destination}")
    else:
        for host in hosts():
            plugin, destination = assemble(host), HOSTS / host / "plugins" / PLUGIN
            if arguments.check:
                problems += [f"{host}: {name} is stale" for name in differences(plugin, destination)]
            else:
                write(plugin, destination)
                print(f"built {destination.relative_to(ROOT)} ({len(plugin)} files)")
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
