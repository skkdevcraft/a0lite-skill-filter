# 03: Path and folder exclusion

**What to build:** A0 Lite users can exclude skills by path or path glob using entries containing `/`, starting with `~`, or starting with `.`. Pointing at a skill folder hides that skill, and pointing at a folder excludes all skills beneath it.

**Blocked by:** 02: Configurable exclusion rules and name matching

**Status:** ready-for-agent

- [ ] Entries containing `/`, starting with `~`, or starting with `.` are treated as path or path-glob rules.
- [ ] Paths expand `~`, ignore trailing slashes, and match against the skill's folder path and discovered `SKILL.md` path.
- [ ] A folder path excludes the skill in that folder and every skill in descendant folders.
- [ ] Path globs hide matching skill paths while leaving unmatched skills intact.
- [ ] Unit tests cover path entries with `~`, `.`, and `/`, folder prefix exclusion of descendants, path globs, and non-matching skills retained.
