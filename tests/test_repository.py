"""The repository's generated plugins match their sources and share one set of guidance."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
ROLES = ROOT / "roles"
HOSTS = sorted(path for path in (ROOT / "hosts").iterdir() if path.is_dir())
HOST_OWNED = "high-agency-coding/references/model-routing.md"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def plugin(host: Path) -> Path:
    return host / "plugins/high-agency"


class BuildTests(unittest.TestCase):
    def test_committed_plugins_match_a_fresh_build(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/build.py"), "--check"], capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_three_harnesses_are_packaged(self):
        self.assertEqual([host.name for host in HOSTS], ["antigravity", "claude-code", "codex"])


class SharedGuidanceTests(unittest.TestCase):
    def test_every_harness_ships_the_same_skills(self):
        shared = sorted(path.relative_to(SKILLS).as_posix() for path in SKILLS.rglob("*.md"))
        self.assertIn(HOST_OWNED, shared)
        for host in HOSTS:
            for name in shared:
                built = plugin(host) / "skills" / name
                self.assertTrue(built.is_file(), built)
                same = built.read_bytes() == (SKILLS / name).read_bytes()
                # Only the routing reference is host knowledge.
                self.assertEqual(same, name != HOST_OWNED, f"{host.name}: {name}")

    def test_every_bundled_role_uses_the_shared_prompt(self):
        prompts = {path.name: path.read_text(encoding="utf-8") for path in ROLES.glob("*.md")}
        self.assertEqual(len(prompts), 6)
        for host in HOSTS:
            agents = plugin(host) / "agents"
            if not agents.is_dir():
                continue
            self.assertEqual(sorted(path.name for path in agents.glob("*.md")), sorted(prompts))
            for name, prompt in prompts.items():
                self.assertTrue((agents / name).read_text(encoding="utf-8").endswith(prompt), f"{host.name}: {name}")

    def test_shared_guidance_names_no_vendor_model(self):
        vendor = re.compile(r"\b(haiku|sonnet|opus|fable|gpt-|luna|terra|astra|gemini|flash_lite)\b", re.I)
        for path in [*SKILLS.glob("*/SKILL.md"), SKILLS / HOST_OWNED, *ROLES.glob("*.md")]:
            self.assertIsNone(vendor.search(path.read_text(encoding="utf-8")), path)


class MarketplaceTests(unittest.TestCase):
    def test_root_marketplaces_point_at_the_generated_plugins(self):
        claude = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        entry = claude["plugins"][0]
        self.assertEqual((claude["version"], entry["version"]), (VERSION, VERSION))
        self.assertTrue((ROOT / entry["source"] / ".claude-plugin/plugin.json").is_file())
        codex = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        self.assertTrue((ROOT / codex["plugins"][0]["source"]["path"] / ".codex-plugin/plugin.json").is_file())

    def test_every_manifest_carries_the_repository_version(self):
        manifests = [
            "hosts/claude-code/plugins/high-agency/.claude-plugin/plugin.json",
            "hosts/codex/plugins/high-agency/.codex-plugin/plugin.json",
            "hosts/codex/plugins/high-agency/plugin.json",
            "hosts/antigravity/plugins/high-agency/plugin.json",
        ]
        for name in manifests:
            self.assertEqual(json.loads((ROOT / name).read_text())["version"], VERSION, name)
        self.assertIn(f"Current version: **{VERSION}**", (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
