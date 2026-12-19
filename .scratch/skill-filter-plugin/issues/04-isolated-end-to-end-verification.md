# 04: Isolated end-to-end plugin verification

**What to build:** A repeatable verification proves in an isolated A0 Lite instance that the plugin installs from the local repository or test source, hides nothing by default, and filters configured skills after configuration and `/reload`, without touching the user's real A0 Lite state, configuration, or home directory.

**Blocked by:** 01: Installable plugin package with inert default, 02: Configurable exclusion rules and name matching, 03: Path and folder exclusion

**Status:** ready-for-agent

- [ ] The verification runs an isolated A0 Lite instance with its own state and configuration.
- [ ] The plugin installs into that instance from the local repository or test source.
- [ ] With no exclusions configured, all test skills remain available.
- [ ] After configuring `skills.exclude` and reloading, the configured skills are excluded and unmatched skills remain.
- [ ] The user's real A0 Lite config and home directory are not used or modified.
- [ ] The verification is runnable again without manual cleanup outside its isolated area.
