# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `SKILL.md`: "The same rule applies to blocks" section. The core-first check now covers block themes, where building a custom block for something core already ships is the same mistake one layer up, and more expensive because a custom block also reimplements the accessibility and keyboard behaviour core maintains. Defers the full decision model to the `wordpress-7-blocks-patterns-best-practices` skill.
- `SKILL.md`: frontmatter description now names block themes, so the skill is reachable for block work and not PHP-only.
- `scripts/validate-skill.py` and a CI step that runs it. Parses the YAML frontmatter of every markdown file that declares one and asserts that `SKILL.md` has a well-formed, single-line `name` and `description`, the expected skill name, a closed frontmatter fence, and a non-empty body.

### Changed

- `SKILL.md`: adding a library that is not already in the project now requires proposing it and getting approval, rather than being "worth flagging". A new dependency is a trust decision, not a note in the PR.

### Fixed

- `SKILL.md`: invalid YAML in the frontmatter description. A colon followed by a space inside an unquoted plain scalar is a mapping indicator, so the entire frontmatter block failed to parse and the skill could not be discovered by `name` or `description`. The CI job was named "Lint and validate" but its only step was markdownlint, which strips frontmatter with a regex and never parses it, so the break passed CI cleanly.

## [0.1.0] - 2026-07-11

### Added

- Initial `wordpress-native-apis` agent skill (`SKILL.md`), genericized from a client project's internal rule file: the native-first decision process, the `WP_List_Table` case in depth, a reinvention-to-native-API lookup table, and the vetted-library and custom-code exception rules.

[Unreleased]: https://github.com/84emllc/claude-wordpress-native-apis-skill/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/84emllc/claude-wordpress-native-apis-skill/releases/tag/v0.1.0
