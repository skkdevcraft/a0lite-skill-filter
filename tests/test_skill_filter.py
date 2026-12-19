import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

import a0lite

A0LITE = Path(next(iter(a0lite.__path__)))
if str(A0LITE) not in sys.path:
    sys.path.insert(0, str(A0LITE))

from core import config  # noqa: E402
from core.extensions import Call, extensible  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("skill_filter", ROOT / "extensions" / "skill_filter.py")
skill_filter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(skill_filter)


class SkillFilterTests(unittest.TestCase):
    def setUp(self):
        self.skills = {
            "alpha": types.SimpleNamespace(path=Path("/tmp/skills/alpha/SKILL.md")),
            "beta": types.SimpleNamespace(path=Path("/tmp/skills/beta/SKILL.md")),
        }

    def run_hook(self, settings=None, result=None, exception=None):
        call = Call(
            func=lambda: None,
            args=(),
            kwargs={},
            result=self.skills if result is None else result,
            exception=exception,
        )
        with mock.patch.object(config, "load", return_value=settings or {}):
            skill_filter.exclude(call)
        return call

    def assert_unchanged(self, call, expected):
        self.assertEqual(call.result, expected)
        for name, skill in expected.items():
            self.assertIs(call.result[name], skill)

    def test_absent_exclude_leaves_skills_unchanged(self):
        for settings in ({}, {"skills": {}}):
            with self.subTest(settings=settings):
                call = self.run_hook(settings)
                self.assert_unchanged(call, self.skills)

    def test_malformed_skills_section_leaves_skills_unchanged(self):
        for settings in ({"skills": ["bad"]}, {"skills": "bad"}, {"skills": None}):
            with self.subTest(settings=settings):
                call = self.run_hook(settings)
                self.assert_unchanged(call, self.skills)

    def test_non_dict_discovery_result_is_untouched(self):
        result = ["alpha", "beta"]
        call = self.run_hook({"skills": {"exclude": ["alpha"]}}, result=result)
        self.assertIs(call.result, result)

    def test_exception_is_not_masked(self):
        error = RuntimeError("discovery failed")
        sentinel = object()
        call = self.run_hook(result=sentinel, exception=error)
        self.assertIs(call.result, sentinel)
        self.assertIs(call.exception, error)

        def failing():
            raise error

        failing.__module__ = "extensions.skills"
        failing.__qualname__ = "discover"
        wrapped = extensible(failing)
        with self.assertRaisesRegex(RuntimeError, "discovery failed") as raised:
            wrapped()
        self.assertIs(raised.exception, error)

    def test_patterns_extraction(self):
        cases = [
            ("  alpha  ", ["alpha"]),
            ([" alpha ", "", "   ", "beta*"], ["alpha", "beta*"]),
            ([], []),
            (None, []),
            (42, []),
            ({"alpha": True}, []),
        ]
        for value, expected in cases:
            with self.subTest(value=value):
                settings = {"skills": {"exclude": value}}
                with mock.patch.object(config, "load", return_value=settings):
                    self.assertEqual(skill_filter.patterns(), expected)

        for settings in ({}, {"skills": {}}):
            with self.subTest(settings=settings):
                with mock.patch.object(config, "load", return_value=settings):
                    self.assertEqual(skill_filter.patterns(), [])

    def test_exact_name_excludes_only_that_folder_name(self):
        skills = {
            "alpha": types.SimpleNamespace(path=Path("/tmp/skills/alpha/SKILL.md")),
            "alphabet": types.SimpleNamespace(path=Path("/tmp/skills/alphabet/SKILL.md")),
            "beta": types.SimpleNamespace(path=Path("/tmp/skills/beta/SKILL.md")),
        }
        call = self.run_hook({"skills": {"exclude": "alpha"}}, result=skills)
        self.assertEqual(set(call.result), {"alphabet", "beta"})
        self.assertIs(call.result["alphabet"], skills["alphabet"])
        self.assertIs(call.result["beta"], skills["beta"])

    def test_name_glob_excludes_all_matching_folder_names(self):
        skills = {
            "omarchy-a": types.SimpleNamespace(path=Path("/tmp/skills/omarchy-a/SKILL.md")),
            "omarchy-b": types.SimpleNamespace(path=Path("/tmp/skills/omarchy-b/SKILL.md")),
            "other": types.SimpleNamespace(path=Path("/tmp/skills/other/SKILL.md")),
        }
        call = self.run_hook({"skills": {"exclude": ["omarchy-*"]}}, result=skills)
        self.assertEqual(set(call.result), {"other"})
        self.assertIs(call.result["other"], skills["other"])

    def test_tilde_path_excludes_skill(self):
        home_skill = types.SimpleNamespace(path=Path.home() / ".agents/skills/alpha/SKILL.md")
        other = types.SimpleNamespace(path=Path.home() / ".agents/skills/beta/SKILL.md")
        skills = {"alpha": home_skill, "beta": other}
        call = self.run_hook({"skills": {"exclude": ["~/.agents/skills/alpha/"]}}, result=skills)
        self.assertEqual(set(call.result), {"beta"})
        self.assertIs(call.result["beta"], other)

    def test_dot_path_excludes_skill_folder(self):
        rel = types.SimpleNamespace(path=Path(".agents/skills/alpha/SKILL.md"))
        other = types.SimpleNamespace(path=Path(".agents/skills/beta/SKILL.md"))
        skills = {"alpha": rel, "beta": other}
        call = self.run_hook({"skills": {"exclude": ".agents/skills/alpha"}}, result=skills)
        self.assertEqual(set(call.result), {"beta"})
        self.assertIs(call.result["beta"], other)

    def test_absolute_path_excludes_skill_folder_and_skill_file(self):
        alpha = types.SimpleNamespace(path=Path("/tmp/skills/alpha/SKILL.md"))
        other = types.SimpleNamespace(path=Path("/tmp/skills/beta/SKILL.md"))
        skills = {"alpha": alpha, "beta": other}
        for pattern in ("/tmp/skills/alpha", "/tmp/skills/alpha/", "/tmp/skills/alpha/SKILL.md"):
            with self.subTest(pattern=pattern):
                call = self.run_hook({"skills": {"exclude": pattern}}, result=skills)
                self.assertEqual(set(call.result), {"beta"})
                self.assertIs(call.result["beta"], other)

    def test_folder_prefix_excludes_descendant_skills(self):
        top = types.SimpleNamespace(path=Path("/tmp/skills/alpha/SKILL.md"))
        nested = types.SimpleNamespace(path=Path("/tmp/skills/group/beta/SKILL.md"))
        other = types.SimpleNamespace(path=Path("/tmp/other/alpha/SKILL.md"))
        skills = {"alpha": top, "beta": nested, "alpha-other": other}
        call = self.run_hook({"skills": {"exclude": "/tmp/skills"}}, result=skills)
        self.assertEqual(set(call.result), {"alpha-other"})
        self.assertIs(call.result["alpha-other"], other)

    def test_path_glob_excludes_matching_paths(self):
        a = types.SimpleNamespace(path=Path("/tmp/skills/omarchy-a/SKILL.md"))
        b = types.SimpleNamespace(path=Path("/tmp/skills/omarchy-b/SKILL.md"))
        other = types.SimpleNamespace(path=Path("/tmp/skills/other/SKILL.md"))
        skills = {"omarchy-a": a, "omarchy-b": b, "other": other}
        call = self.run_hook({"skills": {"exclude": "/tmp/skills/omarchy-*"}}, result=skills)
        self.assertEqual(set(call.result), {"other"})
        self.assertIs(call.result["other"], other)

        call = self.run_hook({"skills": {"exclude": "*/skills/omarchy-a/SKILL.md"}}, result=skills)
        self.assertEqual(set(call.result), {"omarchy-b", "other"})

    def test_non_matching_paths_are_retained(self):
        call = self.run_hook(
            {"skills": {"exclude": ["/tmp/elsewhere", "~/.agents/skills/none*", ".agents/none"]}}
        )
        self.assert_unchanged(call, self.skills)

    def test_unmatched_skills_are_retained(self):
        call = self.run_hook({"skills": {"exclude": ["missing", "none-*", "  "]}})
        self.assert_unchanged(call, self.skills)

    def test_changed_configuration_applies_on_next_discovery(self):
        call = self.run_hook({"skills": {"exclude": "alpha"}})
        self.assertEqual(set(call.result), {"beta"})

        call = self.run_hook({"skills": {"exclude": []}})
        self.assert_unchanged(call, self.skills)

    def test_plugin_metadata(self):
        import json

        meta = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["name"], "skkdevcraft/a0lite_skill_filter")
        self.assertTrue(meta["title"])
        self.assertTrue(meta["description"])
        self.assertEqual(meta["version"], "0.1.0")
        self.assertEqual(meta["a0lite"], ">=0.16")
        self.assertTrue((ROOT / "extensions" / "skill_filter.py").is_file())


if __name__ == "__main__":
    unittest.main()
