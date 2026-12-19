import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import a0lite

ROOT = Path(__file__).resolve().parents[1]
A0LITE_SITE = str(Path(next(iter(a0lite.__path__))).resolve().parent)
PLUGIN_NAME = "skkdevcraft/a0lite_skill_filter"
TEST_SKILLS = ("alpha", "omarchy-a", "omarchy-b", "keep")

SUPPORT_EXTENSION = '''"""Test-only source and command, used only inside the isolated A0 Lite instance."""

import json
import shutil
from pathlib import Path

from core import config
from core.commands import command
from core.extensions import Call, before


@before("extensions.plugins.manifest")
async def manifest(call: Call) -> None:
    if call.args[0].startswith("local:"):
        repo = Path(call.args[0].removeprefix("local:"))
        call.result = json.loads((repo / "plugin.json").read_text(encoding="utf-8"))


@before("extensions.plugins.download")
async def download(call: Call) -> None:
    src, folder = call.args
    if src.startswith("local:"):
        repo = Path(src.removeprefix("local:"))
        shutil.copytree(repo, folder, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
        call.result = "local"


@command("configure-test", "Write test exclusions")
def configure_test(args: str) -> None:
    config.save({"skills": {"exclude": ["alpha", "omarchy-*"]}})
'''


def skill_blocks(output: str) -> list[dict[str, str]]:
    """The Skills sections of /info output, as name -> path maps."""
    blocks = []
    current = None
    for line in output.splitlines():
        if line.rstrip() == "Skills:":
            current = {}
            blocks.append(current)
            continue
        if current is None:
            continue
        if not line.startswith("  "):
            current = None
            continue
        entry = line[2:].strip()
        if not entry:
            continue
        name, sep, path = entry.partition("  ")
        if sep:
            current[name.strip()] = path.strip()
    return blocks


class IsolatedEndToEndTests(unittest.TestCase):
    def test_installs_and_filters_skills_after_reload(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            home = base / "home"
            a0lite_home = base / "a0lite"
            config_root = a0lite_home / "config" / ".a0lite"
            work = base / "work"
            for directory in (home, config_root / "extensions", work):
                directory.mkdir(parents=True, exist_ok=True)

            for name in TEST_SKILLS:
                skill = home / ".agents" / "skills" / name
                skill.mkdir(parents=True)
                (skill / "SKILL.md").write_text(
                    f"---\nname: {name}\ndescription: {name} test skill\n---\n",
                    encoding="utf-8",
                )

            (config_root / "extensions" / "isolated_test_support.py").write_text(
                SUPPORT_EXTENSION,
                encoding="utf-8",
            )

            env = os.environ.copy()
            for key in list(env):
                if key == "A0LITE_SESSION" or key.startswith("A0LITE"):
                    env.pop(key)
            env["HOME"] = str(home)
            env["USERPROFILE"] = str(home)
            env["A0LITE_HOME"] = str(a0lite_home)
            env["PYTHONPATH"] = os.pathsep.join(
                part for part in (A0LITE_SITE, env.get("PYTHONPATH", "")) if part
            )
            self.assertNotIn("A0LITE_SESSION", env)
            self.assertNotEqual(home.resolve(), Path.home().resolve())
            self.assertNotEqual(a0lite_home.resolve(), (Path.home() / ".a0lite").resolve())

            def run(args=(), input_text=None):
                return subprocess.run(
                    [sys.executable, "-m", "a0lite", *args],
                    cwd=work,
                    env=env,
                    input=input_text,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    timeout=60,
                )

            install = run(["plugins", "install", "-y", f"local:{ROOT}"])
            self.assertEqual(install.returncode, 0, install.stdout)
            self.assertIn(f"Installed {PLUGIN_NAME}", install.stdout)

            installed = config_root / "plugins" / "skkdevcraft" / "a0lite_skill_filter"
            self.assertTrue((installed / "plugin.json").is_file())
            self.assertTrue((installed / "extensions" / "skill_filter.py").is_file())
            record = json.loads((installed / ".install.json").read_text(encoding="utf-8"))
            self.assertEqual(record["source"], f"local:{ROOT}")
            self.assertFalse((config_root / "config.json").exists())

            session_dir = Path("/tmp") / (
                f"a0lite-{os.geteuid()}-"
                f"{hashlib.sha256(os.fsencode(a0lite_home.resolve())).hexdigest()[:16]}"
            )
            existed = session_dir.exists()
            try:
                session = run(input_text="/info\n/configure-test\n/reload\n/info\n/exit\n")
            finally:
                if not existed:
                    shutil.rmtree(session_dir, ignore_errors=True)

            self.assertEqual(session.returncode, 0, session.stdout)
            blocks = skill_blocks(session.stdout)
            self.assertEqual(len(blocks), 2, session.stdout)
            before, after = blocks

            for name in TEST_SKILLS:
                self.assertIn(name, before, session.stdout)
                self.assertTrue(Path(before[name]).is_relative_to(home), before[name])

            for name in ("alpha", "omarchy-a", "omarchy-b"):
                self.assertNotIn(name, after, session.stdout)
            self.assertIn("keep", after, session.stdout)
            self.assertTrue(Path(after["keep"]).is_relative_to(home), after["keep"])
            if "a0lite_docs" in before:
                self.assertIn("a0lite_docs", after, session.stdout)

            saved = json.loads((config_root / "config.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["skills"]["exclude"], ["alpha", "omarchy-*"])
            self.assertIn(str(config_root), session.stdout)

            real_home = Path(os.environ.get("HOME") or Path.home())
            real_a0lite = Path(os.environ.get("A0LITE_HOME") or (real_home / ".a0lite"))
            real_config = (real_a0lite / "config" / ".a0lite").resolve()
            self.assertNotEqual(real_config, config_root.resolve())
            self.assertNotIn(str(real_config), session.stdout)


if __name__ == "__main__":
    unittest.main()
