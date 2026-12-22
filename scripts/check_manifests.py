#!/usr/bin/env python3
"""Fail when the install manifests disagree on the plugin name or version."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS = [
    (".claude-plugin/plugin.json", lambda d: (d["name"], d["version"])),
    (".claude-plugin/marketplace.json", lambda d: (d["plugins"][0]["name"], d["plugins"][0]["version"])),
    (".codex-plugin/plugin.json", lambda d: (d["name"], d["version"])),
    (".agents/plugins/marketplace.json", lambda d: (d["plugins"][0]["name"], d["plugins"][0]["version"])),
    ("gemini-extension.json", lambda d: (d["name"], d["version"])),
]


def main():
    seen = {}
    for path, read in MANIFESTS:
        seen[path] = read(json.loads((ROOT / path).read_text(encoding="utf-8")))
    skill = (ROOT / "skills/tubsub/SKILL.md").read_text(encoding="utf-8")
    if "\nname: tubsub\n" not in skill:
        print("skills/tubsub/SKILL.md: frontmatter name is not tubsub")
        return 1
    if len(set(seen.values())) != 1:
        for path, value in seen.items():
            print("%s: %s %s" % (path, *value))
        return 1
    print("manifests agree: %s %s" % next(iter(seen.values())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
