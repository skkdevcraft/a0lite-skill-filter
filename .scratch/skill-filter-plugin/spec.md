Status: ready-for-agent

## Problem Statement

A0 Lite users who want to stop selected skills from appearing in the agent's context currently have to hand-copy `skill_filter.py` into a `.a0lite/extensions/` folder. There is no installable, updateable, or versioned distribution of the extension, no documented configuration, and no tests protecting its matching behavior.

## Solution

Distribute `skill_filter.py` as a single A0 Lite plugin in its own GitHub repository (`skkdevcraft/a0lite-skill-filter`, normalized plugin name `skkdevcraft/a0lite_skill_filter`). Users install it through A0 Lite's plugin mechanism, configure exclusions with `skills.exclude` in `config.json`, and reload. Installation is inert until configured: the default exclusion list is empty.

## User Stories

1. As an A0 Lite user, I want to install skill filtering from GitHub with `/plugins install skkdevcraft/a0lite-skill-filter`, so that I do not have to copy a Python file by hand.
2. As an A0 Lite user, I want the plugin to have a proper `plugin.json` with name, title, description, version, and A0 Lite version requirement, so that `/plugins` and the Lite plugin index can present and check it.
3. As an A0 Lite user, I want the plugin to be a single plugin repository with the extension at its root, so that the repository itself is a valid plugin source.
4. As an A0 Lite user, I want to turn the plugin on and off with `/plugins on|off skkdevcraft/a0lite_skill_filter`, so that I can control it without deleting files.
5. As an A0 Lite user, I want installing the plugin to hide no skills until I configure exclusions, so that installation never silently changes my available skills.
6. As an A0 Lite user, I want to exclude skills by exact name (`superwhisper`), so that a single named skill disappears from context.
7. As an A0 Lite user, I want to exclude skills by name glob (`omarchy-*`), so that a family of skills disappears from context.
8. As an A0 Lite user, I want to exclude a skill folder by path or path glob using `~`, `.`, or `/` entries, so that skills from a specific location are hidden.
9. As an A0 Lite user, I want a folder path to exclude everything beneath it, so that pointing at a skills directory hides all skills inside it.
10. As an A0 Lite user, I want a `skills.exclude` value to accept either a single string or a list of strings, so that simple and multi-rule configurations both work.
11. As an A0 Lite user, I want blank entries to be ignored, so that sloppy configuration does not cause surprises.
12. As an A0 Lite user, I want `"exclude": []` to keep all skills, so that I can explicitly disable filtering while the plugin is installed.
13. As an A0 Lite user, I want an absent `skills.exclude` setting to behave as an empty list, so that the plugin is inert by default and does not require configuration to be safe.
14. As an A0 Lite user, I want configuration changes to apply after `/reload`, so that I can trust when they take effect.
15. As an A0 Lite user, I want unmatched skills to remain untouched, so that filtering only removes what I asked to remove.
16. As an A0 Lite user, I want the extension to leave the discovered skills intact when skill discovery raises an exception, so that a discovery failure is not masked.
17. As an A0 Lite user, I want malformed or non-dict `skills` configuration handled without crashing, so that a bad config does not break skill discovery.
18. As a plugin maintainer, I want focused unit tests for pattern extraction and skill matching, so that future changes do not regress the matching rules.
19. As a plugin maintainer, I want an isolated A0 Lite end-to-end verification that the plugin installs and filters skills, so that packaging and hook wiring are proven, not assumed.
20. As a potential user, I want a README with the required A0 Lite plugin badge, install instructions, and configuration examples, so that I can understand and use the plugin without reading source.
21. As a potential user, I want an MIT `LICENSE`, so that the plugin's redistribution terms are clear.
22. As a plugin maintainer, I want no commit, push, or publish actions performed as part of this phase, so that I control when the repository is made public.

## Implementation Decisions

- The repository root is the plugin folder. It contains `plugin.json`, the extension at `extensions/skill_filter.py`, and `README.md`.
- `plugin.json` declares `name: "skkdevcraft/a0lite_skill_filter"`, `title`, `description`, `version: "0.1.0"`, and `a0lite: ">=0.16"`.
- The existing extension logic is preserved rather than redesigned:
  - Setting: `skills.exclude` in `config.json`.
  - Default when absent or when the `skills` section is malformed/non-dict, or `exclude` is absent: empty list `[]` (changed from the prototype's `["~/.agents/skills"]`).
  - A value may be a string or a list; entries are stripped strings and blanks are dropped.
  - Entry matching:
    - An entry containing `/`, starting with `~`, or starting with `.` is treated as a path/glob. It is expanded with `~`, trailing slashes stripped, and matched against the skill's folder path, its discovered `SKILL.md` path, and a prefix check (`target == full` or `target.startswith(full + "/")`) so a folder excludes all descendants.
    - Any other entry is a skill folder-name glob matched with `fnmatch`.
  - The extension hooks `@after("extensions.skills.discover")`, returns early if the call has an exception or its result is not a dict, and otherwise replaces the result dict with only unmatched skills.
- Configuration is config-only in this phase. No `/skill-filter` command, dialog, or other interactive interface is added; an interactive interface is planned for a later phase.
- Packaging and distribution use A0 Lite's plugin contract: plugin folder layout, `plugin.json` metadata, and GitHub as the install source. No loose-file distribution is provided.
- README includes the A0 Lite plugin badge for `skkdevcraft/a0lite-skill-filter`, install instructions, and `skills.exclude` configuration examples, and states that changes take effect after `/reload`.
- Add an MIT `LICENSE`.
- No commit, push, or publication is part of this phase.

## Testing Decisions

- Tests should assert external behavior of the extension's seam: what enters the skill-discovery hook result and what comes out, plus the public pattern/matching helpers where useful. Tests should not mock internals of A0 Lite beyond providing minimal fake skill objects with `path`.
- Test modules:
  - Pattern extraction from `config.json` (`skills.exclude` absent, empty list, string, list, blank entries, malformed `skills` section).
  - Matching behavior: exact skill name, name glob, path entry with `~`/`.`/`/`, folder prefix exclusion of descendants, path glob, and non-matching skills retained.
  - Hook behavior against the `extensions.skills.discover` seam: filters matched skills, leaves unmatched skills, leaves result unchanged on exception, leaves result unchanged on non-dict result.
- Prior art: there is currently no test suite in this repository; use stdlib `unittest` to match A0 Lite's own testing style and avoid new dependencies.
- End-to-end verification runs in an isolated A0 Lite instance with its own state, installs the plugin from the local repository or test source, configures `skills.exclude`, and confirms the configured skills are excluded. Do not use the user's real A0 Lite config or home directory for this verification.
- The existing seam at `extensions.skills.discover` is the highest seam in the extension; reuse it rather than introducing new seams.

## Out of Scope

- The `/skill-filter` interactive command or any UI/dialog for managing rules.
- Changing matching semantics beyond preserving the prototype's behavior.
- A loose-file distribution method separate from the plugin.
- Publishing to GitHub or the Lite index; committing and pushing; creating a release.
- Additional plugin features beyond the single extension, metadata, docs, license, and tests.

## Further Notes

- This spec synthesizes the grilling decisions already settled; no further interview is needed.
- The plugin repository coordinates are `skkdevcraft/a0lite-skill-filter` on GitHub; `skkdevcraft/a0lite_skill_filter` is the normalized plugin name used by A0 Lite.
- A0 Lite in this environment is version 0.16.0.
