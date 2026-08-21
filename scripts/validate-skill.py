#!/usr/bin/env python3
"""Validate the frontmatter of every markdown file that declares it.

markdownlint strips YAML frontmatter with a regex and never parses it, so
invalid frontmatter passes a markdown lint cleanly while leaving the skill
unloadable by any harness that reads name and description. This closes that gap.
"""

import pathlib
import sys

import yaml

REPO = pathlib.Path(__file__).resolve().parent.parent
REQUIRED_KEYS = ("name", "description")
SKILL_NAME = "wordpress-native-apis"


class StrictLoader(yaml.SafeLoader):
    """SafeLoader that rejects duplicate mapping keys.

    PyYAML silently keeps the last value for a duplicated key, but js-yaml -- what
    JS-based harnesses parse frontmatter with -- throws by default. Accepting a
    duplicate here would pass CI and still fail to load downstream.
    """


def _no_duplicate_keys(loader, node, deep=False):
    seen = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise yaml.YAMLError("duplicate key %r in mapping" % key)
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


StrictLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _no_duplicate_keys
)

errors = []


def split_frontmatter(text):
    """Return the frontmatter block, or None if the file declares none."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 3)
    if end == -1:
        return False
    return text[4:end + 1]


for path in sorted(REPO.rglob("*.md")):
    if "node_modules" in path.parts:
        continue
    rel = path.relative_to(REPO)
    text = path.read_text(encoding="utf-8")
    block = split_frontmatter(text)

    if block is None:
        if rel.name == "SKILL.md":
            errors.append("%s: no YAML frontmatter; the skill cannot be discovered" % rel)
        continue

    if block is False:
        errors.append("%s: frontmatter opens with --- but is never closed" % rel)
        continue

    try:
        data = yaml.load(block, Loader=StrictLoader)
    except yaml.YAMLError as exc:
        errors.append("%s: frontmatter is not valid YAML: %s" % (rel, str(exc).replace("\n", " ")))
        continue

    if not isinstance(data, dict):
        errors.append("%s: frontmatter must be a mapping, got %s" % (rel, type(data).__name__))
        continue

    if rel.name != "SKILL.md":
        continue

    for key in REQUIRED_KEYS:
        value = data.get(key)
        if value is None:
            errors.append("%s: frontmatter is missing required key '%s'" % (rel, key))
        elif not isinstance(value, str) or not value.strip():
            errors.append("%s: frontmatter key '%s' must be a non-empty string" % (rel, key))
        elif "\n" in value:
            errors.append("%s: frontmatter key '%s' must be a single-line scalar" % (rel, key))

    if data.get("name") != SKILL_NAME:
        errors.append("%s: frontmatter name is %r, expected %r" % (rel, data.get("name"), SKILL_NAME))

    if not text[len(block) + 8:].strip():
        errors.append("%s: file has frontmatter but no body" % rel)

if errors:
    print("Skill validation failed:", file=sys.stderr)
    for err in errors:
        print("  - %s" % err, file=sys.stderr)
    sys.exit(1)

print("Skill validation passed.")
