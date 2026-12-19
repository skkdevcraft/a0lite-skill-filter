# 01: Installable plugin package with inert default

**What to build:** A0 Lite users can install the skill filter as a single GitHub-hosted plugin repository, with valid plugin metadata, and installation alone hides no skills. The plugin uses the existing skill-discovery hook and leaves discovery untouched when configuration is absent, malformed, or fails.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] The repository root is a valid A0 Lite plugin folder, with the extension wired through the existing `extensions.skills.discover` hook.
- [ ] Plugin metadata declares the normalized name `skkdevcraft/a0lite_skill_filter`, a title, description, version `0.1.0`, and A0 Lite requirement `>=0.16`.
- [ ] Installing in an isolated A0 Lite instance succeeds, and the plugin can be turned on and off through the plugin command without deleting files.
- [ ] With `skills.exclude` absent, with a malformed/non-dict `skills` section, or with a non-dict discovery result, the discovered skills are left unchanged.
- [ ] When skill discovery raises an exception, the hook leaves the result unchanged and does not mask the failure.
- [ ] Unit tests cover the inert default, malformed configuration, non-dict result, and exception passthrough behavior using stdlib `unittest`.
- [ ] No commit, push, or publish action is performed.
