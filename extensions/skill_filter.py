"""Leave skills out of the context: `skills.exclude` in `config.json`, empty by default so installing hides nothing.

An entry is a skill name or glob (`superwhisper`, `omarchy-*`) or a path or glob (`~/.agents/skills`,
`~/.agents/skills/*`, `/path/to/skill`). A folder excludes everything under it. Set `"exclude": []` to keep all.
Takes effect after `/reload`.
"""

import fnmatch
import os
from pathlib import Path

from core import config
from core.extensions import Call, after

DEFAULT = []  # nothing is excluded when config.json has no `skills.exclude`


def patterns() -> list[str]:
    """The exclude entries of `skills.exclude`, or DEFAULT when the setting is absent."""
    section = config.load().get("skills")
    if not isinstance(section, dict) or "exclude" not in section:
        return list(DEFAULT)
    value = section["exclude"]
    if isinstance(value, str):
        entries = [value]
    elif isinstance(value, list):
        entries = [str(entry) for entry in value]
    else:
        return list(DEFAULT)
    return [entry.strip() for entry in entries if entry.strip()]


def matches(skill, pattern: str) -> bool:
    """Whether a skill's name or path matches one entry."""
    folder = Path(skill.path).parent
    if "/" in pattern or pattern.startswith(("~", ".")):
        full = os.path.expanduser(pattern).rstrip("/")
        target = str(folder)
        return (
            target == full
            or target.startswith(full + "/")
            or fnmatch.fnmatch(target, full)
            or fnmatch.fnmatch(str(skill.path), full)
        )
    return fnmatch.fnmatch(folder.name, pattern)


@after("extensions.skills.discover")
def exclude(call: Call) -> None:
    """Drop the discovered skills matched by the exclude entries."""
    if call.exception or not isinstance(call.result, dict):
        return
    rules = patterns()
    call.result = {
        name: skill
        for name, skill in call.result.items()
        if not any(matches(skill, pattern) for pattern in rules)
    }