# 02: Configurable exclusion rules and name matching

**What to build:** A0 Lite users can configure `skills.exclude` as a single string, a list of strings, or an empty list. Blank entries are ignored, and unmatched skills remain untouched. Skills can be hidden by exact folder name or by name glob, with changes taking effect after `/reload`.

**Blocked by:** 01: Installable plugin package with inert default

**Status:** ready-for-agent

- [ ] `skills.exclude` accepts either a single string or a list of strings; entries are stripped and blank entries are dropped.
- [ ] `"exclude": []` keeps all discovered skills, and an absent `exclude` setting behaves as an empty list.
- [ ] An exact name entry hides the skill with that folder name.
- [ ] A name glob entry hides all matching skill folder names.
- [ ] Non-matching skills are retained in the discovery result.
- [ ] Configuration changes are applied after `/reload`.
- [ ] Unit tests cover pattern extraction, exact-name matching, name-glob matching, and unmatched skills retained.
