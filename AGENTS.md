# AGENTS.md

Instructions for agents and human contributors working in this repository.

## What this repo is

A single agent skill (`SKILL.md`) that pushes native-WordPress-API-first decisions over custom implementations.

## Hard rules

1. **Keep the reinvention lookup table accurate to current WordPress core.** Every row names a specific core function or class (`WP_List_Table`, `wp_remote_get`, `dbDelta`, etc.). If a function is deprecated or superseded in a future WordPress release, update the table rather than leaving a stale recommendation -- a skill that recommends deprecated APIs actively causes the harm it exists to prevent.

2. **The `WP_List_Table` caveat about `@access private` must stay attached to the recommendation.** Don't strip the caveat to make the guidance look cleaner; it's the difference between "safe to extend directly" and "copy the class into your plugin," which matters for anything distributed to third-party sites.

3. **Don't blur "native-first" into "core-only."** The Vetted Libraries and When Custom Is Justified sections are load-bearing exceptions, not footnotes. A contributor tightening this skill must not delete the legitimate escape hatches while tightening the main rule.

## Conventions

- Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`). Semantic Versioning. Keep a Changelog.
- GitHub Actions pinned to commit SHAs, not moving tags.
- Do not commit generated junk.
