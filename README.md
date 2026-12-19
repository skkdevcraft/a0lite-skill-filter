# A0 Lite Skill Filter

[![A0 Lite Plugin](https://api.agent-zero.ai/lite/plugins/badge.svg?repo=skkdevcraft/a0lite-skill-filter)](https://www.agent-zero.ai/p/lite/plugins/?repo=skkdevcraft/a0lite-skill-filter)

Filter skills out of A0 Lite's context with rules in `skills.exclude`. Installing the plugin is inert: the default excludes no skills.

## Installation

Install the plugin in A0 Lite:

```
/plugins install skkdevcraft/a0lite-skill-filter
```

Turn it on or off with:

```
/plugins on skkdevcraft/a0lite_skill_filter
/plugins off skkdevcraft/a0lite_skill_filter
```

## Configuration

You can configure the exclusion list by asking the agent directly, for example:

```
please, add ~/.agent/skills to the exclusion list
```

Or edit `config.json` yourself. Add `skills.exclude` to `config.json`. The value may be a single string or a list of strings; blank entries are ignored.

Exact skill names and name globs:

```json
{
  "skills": {
    "exclude": "superwhisper"
  }
}
```

```json
{
  "skills": {
    "exclude": ["superwhisper", "omarchy-*"]
  }
}
```

Paths and path globs: an entry containing `/`, starting with `~`, or starting with `.` is treated as a path or path glob. A folder path excludes every skill beneath it.

```json
{
  "skills": {
    "exclude": ["~/.agents/skills", "./vendor/skills", "/opt/skills/my-skill", "~/projects/*/skills"]
  }
}
```

Keep all skills while the plugin is installed:

```json
{
  "skills": {
    "exclude": []
  }
}
```

When `skills.exclude` is absent, it behaves as an empty list and no skills are excluded. Configuration changes take effect after `/reload`.

## License

MIT — see [LICENSE](LICENSE).
