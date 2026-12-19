# 02: Configurable exclusion rules and name matching

**What to build:** A0 Lite users can configure `skills.exclude` as a single string, a list of strings, or an empty list. Blank entries are ignored, and unmatched skills remain untouched. Skills can be hidden by exact folder name or by name glob, with changes taking effect after `/reload`.

**Blocked by:** 01: Installable plugin package with inert default

**Status:** resolved

- [x] `skills.exclude` accepts either a single string or a list of strings; entries are stripped and blank entries are dropped.
- [x] `"exclude": []` keeps all discovered skills, and an absent `exclude` setting behaves as an empty list.
- [x] An exact name entry hides the skill with that folder name.
- [x] A name glob entry hides all matching skill folder names.
- [x] Non-matching skills are retained in the discovery result.
- [x] Configuration changes are applied after `/reload`.
- [x] Unit tests cover pattern extraction, exact-name matching, name-glob matching, and unmatched skills retained.
