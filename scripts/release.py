#!/usr/bin/env python3
"""Check, package and describe a tubsub release. Run from the repo root.

    release.py check      every manifest has the same name, version and keywords; CHANGELOG.md has the section
    release.py build      dist/: one zip per skill from the committed files, SHA256SUMS, notes.md, tag, title
    release.py topics     the gh command that sets the GitHub repo topics from the keywords
    release.py --selftest
"""
import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

NAME = "tubsub"
REPO = "th3r-dev/tubsub"
CHANGELOG = "CHANGELOG.md"
TOPIC = re.compile(r"^[a-z0-9][a-z0-9-]{0,49}$")
MANIFESTS = [
    (".claude-plugin/plugin.json", lambda d: (d["name"], d["version"])),
    (".claude-plugin/marketplace.json", lambda d: (d["plugins"][0]["name"], d["plugins"][0]["version"])),
    (".codex-plugin/plugin.json", lambda d: (d["name"], d["version"])),
    (".agents/plugins/marketplace.json", lambda d: (d["plugins"][0]["name"], d["plugins"][0]["version"])),
    ("gemini-extension.json", lambda d: (d["name"], d["version"])),
]


def load(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def version(root):
    return load(root, ".claude-plugin/plugin.json")["version"]


def keywords(root):
    return load(root, ".claude-plugin/plugin.json").get("keywords", [])


def skills(root):
    return [Path(s).name for s in load(root, ".claude-plugin/plugin.json")["skills"]]


def section(root, ver):
    """The title and the CHANGELOG lines under '## <ver> (<date>): <title>', up to the next '## '."""
    lines = (root / CHANGELOG).read_text(encoding="utf-8").splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("## %s (" % ver)), None)
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    heading = re.match(r"## \S+ \(\d{4}-\d{2}-\d{2}\): (.+)", lines[start])
    return (heading.group(1) if heading else None), "\n".join(lines[start + 1:end]).strip()


def check(root):
    errors = []
    seen = {path: read(load(root, path)) for path, read in MANIFESTS}
    if set(seen.values()) != {(NAME, version(root))}:
        errors += ["%s: %s %s" % (path, value[0], value[1]) for path, value in seen.items()]
    if load(root, ".codex-plugin/plugin.json").get("keywords") != keywords(root):
        errors.append(".codex-plugin/plugin.json keywords differ from .claude-plugin/plugin.json")
    bad = [k for k in keywords(root) if not TOPIC.match(k)]
    if bad or not 0 < len(keywords(root)) <= 20:
        errors.append("keywords must be 1 to 20 GitHub topics (a-z, 0-9, -): %s" % (bad or len(keywords(root))))
    for skill in skills(root):
        if "\nname: %s\n" % skill not in (root / "skills" / skill / "SKILL.md").read_text(encoding="utf-8"):
            errors.append("skills/%s/SKILL.md: frontmatter name is not %s" % (skill, skill))
    title, body = section(root, version(root))
    if not title or not body:
        errors.append("%s needs '## %s (YYYY-MM-DD): short title' with notes under it" % (CHANGELOG, version(root)))
    for error in errors:
        print(error)
    if not errors:
        print("release %s ok" % version(root))
    return 1 if errors else 0


def build(root):
    """Write dist/ from the committed tree, so an uncommitted file never ships."""
    dist = root / "dist"
    dist.mkdir(exist_ok=True)
    for old in dist.iterdir():
        old.unlink()
    archive = subprocess.run(["git", "archive", "--format=tar", "HEAD", "skills"], cwd=root, check=True,
                             capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        members = sorted((m for m in tar.getmembers() if m.isfile()), key=lambda m: m.name)
        for skill in skills(root):
            prefix = "skills/%s/" % skill
            with zipfile.ZipFile(dist / ("%s.zip" % skill), "w", zipfile.ZIP_DEFLATED) as zipped:
                for member in (m for m in members if m.name.startswith(prefix)):
                    zipped.writestr(skill + "/" + member.name[len(prefix):], tar.extractfile(member).read())
    sums = ["%s  %s" % (hashlib.sha256(p.read_bytes()).hexdigest(), p.name) for p in sorted(dist.glob("*.zip"))]
    (dist / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    ver = version(root)
    title, body = section(root, ver)
    (dist / "tag").write_text("v%s\n" % ver, encoding="utf-8")
    (dist / "title").write_text("v%s: %s\n" % (ver, title), encoding="utf-8")
    install = [
        "## Install",
        "",
        "- Claude Code: `/plugin marketplace add %s`, then `/plugin install %s@%s`" % (REPO, NAME, NAME),
        "- Codex: `codex plugin marketplace add %s`, then `codex plugin add %s`" % (REPO, NAME),
        "- Gemini CLI: `gemini extensions install https://github.com/%s`" % REPO,
        "- Any agent with skills: `npx skills add %s`" % REPO,
        "- Or unzip one skill below into your agent's skills folder.",
    ]
    (dist / "notes.md").write_text(body + "\n\n" + "\n".join(install) + "\n", encoding="utf-8")
    return sorted(p.name for p in dist.iterdir())


def topics(root):
    print("gh repo edit %s --add-topic %s" % (REPO, ",".join(keywords(root))))
    return 0


def selftest():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        manifest = {"name": NAME, "version": "1.2.0", "keywords": ["thai", "i18n"], "skills": ["./skills/alpha"]}
        for path, _ in MANIFESTS:
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            data = {"plugins": [{"name": NAME, "version": "1.2.0"}]} if "marketplace" in path else manifest
            (root / path).write_text(json.dumps(data), encoding="utf-8")
        (root / "skills/alpha").mkdir(parents=True)
        (root / "skills/alpha/SKILL.md").write_text("---\nname: alpha\n---\n", encoding="utf-8")
        (root / CHANGELOG).write_text(
            "# Changelog\n\n## 1.2.0 (2027-01-02): new things\n\n- new\n\n## 1.1.0 (2027-01-01): old\n\n- old\n",
            encoding="utf-8")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "add", "-A"], cwd=root, check=True)
        subprocess.run(git + ["commit", "-qm", "t"], cwd=root, check=True)
        (root / "skills/alpha/uncommitted.md").write_text("x", encoding="utf-8")
        failures = []
        if check(root) != 0:
            failures.append("a consistent tree failed check")
        if build(root) != ["SHA256SUMS", "alpha.zip", "notes.md", "tag", "title"]:
            failures.append("dist/ has the wrong files")
        with zipfile.ZipFile(root / "dist/alpha.zip") as zipped:
            if zipped.namelist() != ["alpha/SKILL.md"]:
                failures.append("zip holds %r; an uncommitted file must not ship" % zipped.namelist())
        notes = (root / "dist/notes.md").read_text(encoding="utf-8")
        if "- new" not in notes or "- old" in notes:
            failures.append("notes must hold only this version's section")
        if (root / "dist/title").read_text(encoding="utf-8") != "v1.2.0: new things\n":
            failures.append("wrong title")
        (root / "gemini-extension.json").write_text(json.dumps({"name": NAME, "version": "1.1.0"}), encoding="utf-8")
        if check(root) != 1:
            failures.append("a version mismatch passed check")
    for failure in failures:
        print("FAIL " + failure)
    print("selftest: %d/6 passed" % (6 - len(failures)))
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", nargs="?", choices=["check", "build", "topics"])
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    root = Path.cwd()
    if args.selftest:
        return selftest()
    if args.command == "check":
        return check(root)
    if args.command == "build":
        print("\n".join(build(root)))
        return 0
    if args.command == "topics":
        return topics(root)
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
