#!/usr/bin/env python3
"""Find out how people actually write a work term, learn it, and save the decision for the next agent.

  tubsub_research.py term deploy [--form ดีพลอย] [--corpus DIR] [--url URL]
      The term's glossary card, then how often each form (English, the dev and user words, the avoided words,
      any --form) appears in human-written text: folders (--corpus, or the corpus table of .tubsub.toon)
      and web pages (--url). Shows a line where each form is used.
  tubsub_research.py add owner --dev "..." [--user ...] [--avoid a|b] [--allow ...] [--note ...]
      Write or replace the term in ./.tubsub.toon. The checker and the skill read it from then on.
  tubsub_research.py --selftest
"""
import argparse
import csv
import html
import io
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tubsub_check

TEXT_SUFFIXES = {".md", ".txt", ".json", ".toon", ".csv", ".html", ".htm", ".rst"}
SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__", "dist", "build"}
MAX_BYTES = 5 * 1024 * 1024
FIELDS = ["en", "dev", "user", "avoid", "allow", "note"]
TAG = re.compile(r"<(script|style)\b.*?</\1>|<[^>]+>", re.IGNORECASE | re.DOTALL)


def project_corpus():
    path = Path(tubsub_check.PROJECT_GLOSSARY)
    if not path.is_file():
        return []
    return [row["path"] for row in tubsub_check.parse_toon(path.read_text(encoding="utf-8")).get("corpus", [])]


def corpus_texts(dirs):
    for root in dirs:
        root = Path(root).expanduser()
        files = [root] if root.is_file() else sorted(root.rglob("*"))
        for path in files:
            if path.suffix.lower() not in TEXT_SUFFIXES or not path.is_file():
                continue
            if SKIP_DIRS.intersection(path.parts) or path.stat().st_size > MAX_BYTES:
                continue
            yield str(path), path.read_text(encoding="utf-8", errors="ignore")


def page_text(url):
    request = urllib.request.Request(url, headers={"User-Agent": "tubsub-research"})
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read(MAX_BYTES).decode("utf-8", errors="ignore")
    return html.unescape(TAG.sub(" ", raw))


def form_pattern(form):
    if re.search(r"[A-Za-z]", form):
        return re.compile(r"(?<![A-Za-z])" + re.escape(form) + r"(?![A-Za-z])", re.IGNORECASE)
    return re.compile(re.escape(form))


def forms_for(en, row, extra):
    forms = [en]
    if row:
        forms += [row.get("dev", ""), row.get("user", "")]
        forms += tubsub_check.split_bar(row.get("avoid"))
    forms += extra
    seen = []
    for form in forms:
        if form and form not in seen:
            seen.append(form)
    return seen


def count_forms(forms, sources, allow):
    """{form: [count, [(source, snippet), ...]]} with the row's allow words blanked first."""
    patterns = {f: form_pattern(f) for f in forms}
    found = {f: [0, []] for f in forms}
    for name, text in sources:
        clean = tubsub_check.blank_words(text, allow)
        for form, pattern in patterns.items():
            for match in pattern.finditer(clean):
                found[form][0] += 1
                if len(found[form][1]) < 2:
                    start, end = max(0, match.start() - 45), match.end() + 45
                    snippet = " ".join(text[start:end].split())
                    found[form][1].append((name, snippet))
    return found


def find_row(en):
    for row in tubsub_check.load_glossary():
        if row["en"].lower() == en.lower():
            return row
    return None


def cmd_term(args):
    row = find_row(args.en)
    if row:
        print("%s  dev: %s  user: %s" % (row["en"], row.get("dev"), row.get("user")))
        if row.get("avoid"):
            print("  avoid: %s" % row["avoid"].replace("|", ", "))
        if row.get("note"):
            print("  note: %s" % row["note"])
    else:
        print("%s is not in the glossary yet." % args.en)
    sources = list(corpus_texts(args.corpus or project_corpus()))
    for url in args.url:
        try:
            sources.append((url, page_text(url)))
        except OSError as error:
            print("  could not read %s: %s" % (url, error))
    if not sources:
        print("\nNo text to search. Point --corpus at human-written text (team chat, tickets people wrote, Thai tech")
        print("blogs) or pass --url. Agent-written text only shows what agents already do.")
        return 0
    avoid = set(tubsub_check.split_bar(row.get("avoid"))) if row else set()
    found = count_forms(forms_for(args.en, row, args.form), sources, tubsub_check.split_bar(row.get("allow")) if row else [])
    print("\nIn %d source(s):" % len(sources))
    for form, (count, examples) in sorted(found.items(), key=lambda kv: -kv[1][0]):
        print("  %5d  %s%s" % (count, form, "  (avoid)" if form in avoid else ""))
        for name, snippet in examples:
            print("         %s: ...%s..." % (Path(name).name if not name.startswith("http") else name, snippet))
    used = [(c, f) for f, (c, _) in found.items() if c and f not in avoid]
    if used:
        print("\nMost written: %s. Save it with: add %s --dev \"%s\"" % (max(used)[1], args.en, max(used)[1]))
    return 0


def toon_row(values):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="").writerow(values)
    return "  " + buffer.getvalue()


def write_terms(path, rows):
    """Replace the terms table in a TOON file, or append one, keeping every other table."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    block = ["terms[%d]{%s}:" % (len(rows), ",".join(FIELDS))] + [toon_row([r.get(f, "") for f in FIELDS]) for r in rows]
    start = next((i for i, l in enumerate(lines) if l.startswith("terms[")), None)
    if start is None:
        lines = lines + ([""] if lines else []) + block
    else:
        end = start + 1
        while end < len(lines) and lines[end].startswith(" "):
            end += 1
        lines = lines[:start] + block + lines[end:]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_add(args):
    path = Path(tubsub_check.PROJECT_GLOSSARY)
    rows = tubsub_check.parse_toon(path.read_text(encoding="utf-8")).get("terms", []) if path.is_file() else []
    new = {"en": args.en, "dev": args.dev, "user": args.user or args.dev, "avoid": args.avoid,
           "allow": args.allow, "note": args.note}
    rows = [r for r in rows if r["en"].lower() != args.en.lower()] + [new]
    write_terms(path, rows)
    print("saved %s in %s (%d project terms)" % (args.en, path, len(rows)))
    return 0


def selftest():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "chat.md").write_text("deploy เสร็จแล้ว\nพรุ่งนี้ deploy อีกรอบ\nนำไปปรับใช้บน prod\n", encoding="utf-8")
        (root / "law.md").write_text("ตามกฎหมาย แก้ rule ใน firewall\n", encoding="utf-8")
        (root / "node_modules").mkdir()
        (root / "node_modules" / "x.md").write_text("deploy deploy deploy\n", encoding="utf-8")
        row = find_row("deploy")
        found = count_forms(forms_for("deploy", row, []), corpus_texts([tmp]), [])
        if found["deploy"][0] != 2:
            failures.append("deploy counted %d, expected 2 (node_modules skipped)" % found["deploy"][0])
        if found["ปรับใช้"][0] != 1:
            failures.append("ปรับใช้ counted %d, expected 1" % found["ปรับใช้"][0])
        rule = find_row("rule")
        found = count_forms(forms_for("rule", rule, []), corpus_texts([tmp]), tubsub_check.split_bar(rule["allow"]))
        if found["กฎ"][0] != 0 or found["rule"][0] != 1:
            failures.append("กฎหมาย must not count as กฎ: %r" % {k: v[0] for k, v in found.items()})
        target = root / ".tubsub.toon"
        target.write_text("corpus[1]{path,note}:\n  ~/chat,team chat\n", encoding="utf-8")
        write_terms(target, [{"en": "owner", "dev": "drop it, the comment author shows who", "avoid": "เจ้าของงาน"}])
        write_terms(target, [{"en": "owner", "dev": "PM", "avoid": "เจ้าของงาน"}])
        tables = tubsub_check.parse_toon(target.read_text(encoding="utf-8"))
        if tables.get("corpus", [{}])[0].get("path") != "~/chat":
            failures.append("corpus table lost on write")
        if [r["dev"] for r in tables.get("terms", [])] != ["PM"]:
            failures.append("terms not replaced: %r" % tables.get("terms"))
        if "," not in tubsub_check.parse_toon("terms[1]{en,dev}:\n" + toon_row(["a", "x, y"]) + "\n")["terms"][0]["dev"]:
            failures.append("a comma inside a field did not round-trip")
    for failure in failures:
        print("FAIL " + failure)
    print("selftest: %d/5 passed" % (5 - len(failures)))
    return 1 if failures else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--selftest", action="store_true")
    sub = parser.add_subparsers(dest="cmd")
    term = sub.add_parser("term", help="glossary card and real usage of each form")
    term.add_argument("en")
    term.add_argument("--form", action="append", default=[], help="another way to write it")
    term.add_argument("--corpus", action="append", default=[], help="folder or file of human-written text")
    term.add_argument("--url", action="append", default=[], help="web page to count in")
    add = sub.add_parser("add", help="save a term in ./.tubsub.toon")
    add.add_argument("en")
    add.add_argument("--dev", required=True)
    add.add_argument("--user", default="")
    add.add_argument("--avoid", default="")
    add.add_argument("--allow", default="")
    add.add_argument("--note", default="")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.cmd == "term":
        return cmd_term(args)
    if args.cmd == "add":
        return cmd_add(args)
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
