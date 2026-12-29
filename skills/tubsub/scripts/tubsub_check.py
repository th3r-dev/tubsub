#!/usr/bin/env python3
"""Flag Thai and English prose that a Thai team would stumble on.

Errors: a work term in a word nobody on the team says (ticket as ตั๋ว, rule as กฎ), รุ่น next to a
version number or commit hash, and Thai stock phrases that mark machine writing. Warnings: a word the
text has to explain ("here means"), periods mid-paragraph in Thai,
long Thai paragraphs, long English sentences, em dashes, English AI-tell words.
In emoji mode, also any emoji outside the five markers, or not at the start of a line.

Output language: --lang en|th|zh flags any paragraph that drifts into another language (an open-weight
model answering in Chinese when the output should be English). Off unless --lang is given.

Usage: tubsub_check.py FILE... | -   [--glossary FILE] [--lang CODE] [--emoji] [--strict] [--quiet] [--selftest]
A `.tubsub.toon` in the working directory is loaded on top of the base glossary; a `modes`
table with an `emoji` row there turns emoji mode on.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

BASE_GLOSSARY = Path(__file__).resolve().parent.parent / "references" / "glossary.toon"
PROJECT_GLOSSARY = ".tubsub.toon"

THAI_CHAR = re.compile(r"[\u0E00-\u0E7F]")
HAN_CHAR = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
LANG_NAMES = {"en": "English", "th": "Thai", "zh": "Chinese"}
THAI_PERIOD = re.compile(r"(\S+)\.\s+(?=[\u0E01-\u0E5B])")
INLINE_CODE = re.compile(r"`[^`\n]*`")
URL = re.compile(r"https?://\S+")
EN_WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
TOON_HEADER = re.compile(r"^\s*(\w+)\[(\d+)\]\{([^}]*)\}:\s*$")

RELEASE_ID = r"(?:v\d+(?:\.\d+)*|\d+\.\d+\.\d+|(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40})"
MODEL_WORD_FOR_VERSION = re.compile(r"(?<!วัย)รุ่น[^\n]{0,30}?(?<![A-Za-z0-9.])" + RELEASE_ID + r"(?![A-Za-z0-9])")
GLOSS = re.compile(r"\bhere means\b|(?:ในที่นี้|ตรงนี้)\s*(?:หมายถึง|หมายความว่า)", re.IGNORECASE)

THAI_PARAGRAPH_LIMIT = 350
EN_SENTENCE_LIMIT = 28
CONNECTORS = ("ซึ่ง", "ดังนั้น")

EMOJI_MARKERS = {"\u2705": "done", "\u26a0": "watch out", "\u274c": "failed or blocked", "\u2753": "needs an answer", "\U0001f449": "next step or ask"}
EMOJI = re.compile("[\U0001f000-\U0001faff\u2600-\u27bf\u2b00-\u2bff]\ufe0f?")
LINE_START = re.compile(r"^\s*(?:#+|[-*+>]|\d+[.)])?\s*(?:\*\*)?")

FORBIDDEN_TH = [
    ("ในยุคปัจจุบัน", ""),
    ("ในโลกปัจจุบัน", ""),
    ("เป็นที่ทราบกันดีว่า", ""),
    ("เป็นที่รู้กันว่า", ""),
    ("ปฏิเสธไม่ได้ว่า", ""),
    ("เป็นสิ่งสำคัญที่ต้องตระหนัก", ""),
    ("มีความสำคัญ", ""),
    ("ในเรื่องของ", ""),
    ("ในส่วนของ", ""),
    ("อย่างมหาศาล", ""),
    ("โดยสรุปแล้ว", ""),
    ("กล่าวโดยสรุป", ""),
    ("นั่นเอง!", ""),
    ("ทำการ", "วันทำการ|เวลาทำการ|ทำการบ้าน|ที่ทำการ"),
    ("(?<![\u0E01-\u0E2E])การที่[^\n]{0,40}?(?<!เท่า)นั้น", ""),
]

AI_WORDS_EN = [
    "delve", "delves", "leverage", "leveraging", "seamless", "seamlessly", "crucial", "pivotal",
    "tapestry", "testament", "showcase", "showcasing", "underscore", "underscores", "meticulous",
    "meticulously", "vibrant", "intricate", "interplay", "garner", "bolster", "bolstered",
    "additionally", "furthermore", "moreover", "it's worth noting", "in today's", "plays a key role",
]
AI_WORDS_RE = re.compile(r"\b(" + "|".join(re.escape(w) for w in AI_WORDS_EN) + r")\b", re.IGNORECASE)


def parse_toon(text):
    """Read the tabular arrays of a TOON document into {name: [row dict, ...]}."""
    tables = {}
    fields = None
    name = None
    for line in text.splitlines():
        header = TOON_HEADER.match(line)
        if header:
            name = header.group(1)
            fields = [f.strip() for f in header.group(3).split(",")]
            tables[name] = []
            continue
        if fields is None or not line.strip():
            continue
        if not line.startswith(" "):
            fields = None
            continue
        values = next(csv.reader([line.strip()]))
        values += [""] * (len(fields) - len(values))
        tables[name].append(dict(zip(fields, (v.strip() for v in values))))
    return tables


def project_modes():
    """Mode names from the `modes` table of the project file."""
    if not Path(PROJECT_GLOSSARY).is_file():
        return set()
    rows = parse_toon(Path(PROJECT_GLOSSARY).read_text(encoding="utf-8")).get("modes", [])
    return {row.get("name", "").lower() for row in rows}


def load_glossary(extra=None):
    """Base glossary, then the project file, then --glossary; later rows replace earlier ones by `en`."""
    paths = [BASE_GLOSSARY]
    if Path(PROJECT_GLOSSARY).is_file():
        paths.append(Path(PROJECT_GLOSSARY))
    if extra:
        paths.append(Path(extra))
    terms = {}
    for path in paths:
        for row in parse_toon(path.read_text(encoding="utf-8")).get("terms", []):
            terms[row["en"].lower()] = row
    return list(terms.values())


def split_bar(value):
    return [v for v in (value or "").split("|") if v]


def blank(match):
    return " " * len(match.group(0))


def mask_lines(text):
    """Prose lines with code blocks, inline code and URLs blanked, so line and column numbers hold."""
    masked = []
    in_fence = False
    lines = text.splitlines()
    front_end = frontmatter_end(lines)
    for number, line in enumerate(lines):
        if number <= front_end:
            masked.append("")
            continue
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            masked.append("")
            continue
        if in_fence:
            masked.append("")
            continue
        masked.append(URL.sub(blank, INLINE_CODE.sub(blank, line)))
    return masked


def frontmatter_end(lines):
    """Index of the closing --- of a YAML frontmatter block, or -1 when there is none."""
    if not lines or lines[0].strip() != "---":
        return -1
    for number, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return number
    return -1


def blank_words(line, words):
    for word in sorted(words, key=len, reverse=True):
        line = line.replace(word, " " * len(word))
    return line


def avoid_hits(line, row):
    line = blank_words(line, split_bar(row.get("allow")))
    taken = []
    hits = []
    for word in sorted(split_bar(row.get("avoid")), key=len, reverse=True):
        start = line.find(word)
        while start != -1:
            span = (start, start + len(word))
            if not any(a < span[1] and span[0] < b for a, b in taken):
                taken.append(span)
                hits.append(word)
            start = line.find(word, start + 1)
    return hits


def forbidden_hits(line):
    hits = []
    for pattern, allow in FORBIDDEN_TH:
        clean = blank_words(line, split_bar(allow))
        hits += [m.group(0) for m in re.finditer(pattern, clean)]
    return hits


def paragraphs(masked):
    """(first line number, joined text) for each block of prose lines; headings, tables and list items stand alone."""
    block = []
    start = 0
    for number, line in enumerate(masked, 1):
        stripped = line.strip()
        standalone = stripped.startswith(("#", "|", "- ", "* ", ">")) or re.match(r"\d+\.\s", stripped)
        if not stripped or standalone:
            if block:
                yield start, " ".join(block)
                block = []
            if stripped and not stripped.startswith(("#", "|")):
                yield number, stripped
            continue
        if not block:
            start = number
        block.append(stripped)
    if block:
        yield start, " ".join(block)


def is_sentence_period(word):
    """A period after a Thai word ends a sentence; after an abbreviation (น. พ.ศ. มี.ค.) it doesn't."""
    thai = THAI_CHAR.findall(word)
    return bool(thai) and "." not in word and len(thai) > 2 and THAI_CHAR.match(word[-1]) is not None


def thai_ratio(text):
    letters = [c for c in text if not c.isspace()]
    return len(THAI_CHAR.findall(text)) / len(letters) if letters else 0.0


def emoji_hits(line):
    """Messages for each emoji that breaks emoji mode: not a marker, a second one, or not at the line start."""
    found = []
    start = LINE_START.match(line).end()
    for index, match in enumerate(EMOJI.finditer(line)):
        mark = match.group(0).rstrip("\ufe0f")
        if mark not in EMOJI_MARKERS:
            found.append("%s is not a marker: use %s" % (mark, " ".join(EMOJI_MARKERS)))
        elif index:
            found.append("%s: one marker per line" % mark)
        elif match.start() != start:
            found.append("%s: put the marker at the start of the line" % mark)
    return found


def term_hint(row):
    use = row.get("dev") or row["en"]
    user = row.get("user")
    return use if not user or user == use else "%s (end users: %s)" % (use, user)


def version_hits(raw, masked):
    """รุ่น used for a version or commit. The id is often in backticks, so match the raw line but skip รุ่น inside code."""
    return [m.group(0) for m in MODEL_WORD_FOR_VERSION.finditer(raw) if masked[m.start():m.start() + 4] == "รุ่น"]


def line_findings(line, glossary, emoji):
    """(level, rule, message) for one masked line."""
    found = [("error", "term", "%s -> %s" % (word, term_hint(row))) for row in glossary for word in avoid_hits(line, row)]
    found += [("error", "phrase", "%s: cut it or say it plainly" % phrase) for phrase in forbidden_hits(line)]
    found += [("warn", "gloss", "%s: a word that needs explaining is the wrong word, write the meaning" % m.group(0)) for m in GLOSS.finditer(line)]
    if any(is_sentence_period(m.group(1)) for m in THAI_PERIOD.finditer(line)):
        found.append(("warn", "period", "Thai period mid-paragraph: let a space end the sentence"))
    if "\u2014" in line:
        found.append(("warn", "dash", "em dash: use a comma, a colon or two sentences"))
    found += [("warn", "ai-word", "%s: use a plain word" % word) for word in AI_WORDS_RE.findall(line)]
    if emoji:
        found += [("warn", "emoji", message) for message in emoji_hits(line)]
    return found


def paragraph_findings(para):
    """(level, rule, message) for one paragraph: length, and repeated connectors in Thai."""
    if thai_ratio(para) < 0.2:
        lengths = (len(EN_WORD.findall(s)) for s in re.split(r"(?<=[.!?])[*_)\"'`]*\s+", para))
        return [("warn", "length", "English sentence of %d words: split it" % n) for n in lengths if n > EN_SENTENCE_LIMIT]
    found = []
    if len(para) > THAI_PARAGRAPH_LIMIT:
        found.append(("warn", "length", "Thai paragraph of %d characters: cut or split" % len(para)))
    counts = ((c, para.count(c)) for c in CONNECTORS)
    found += [("warn", "connector", "%s %d times in one paragraph" % (c, n)) for c, n in counts if n > 1]
    return found


def lang_hits(para, expect):
    """Messages for a paragraph written in a language other than the expected output language."""
    found = []
    if expect != "zh" and len(HAN_CHAR.findall(para)) >= 4:
        found.append("paragraph in Chinese: the output language is %s, translate it" % LANG_NAMES[expect])
    if expect != "th" and THAI_CHAR.search(para) and thai_ratio(para) > 0.5:
        found.append("paragraph in Thai: the output language is %s, translate it" % LANG_NAMES[expect])
    return found


def check_text(text, glossary, emoji=False, expect_lang=None):
    """Return [(line, level, rule, message)] for one document."""
    masked = mask_lines(text)
    found = [(n,) + f for n, line in enumerate(masked, 1) for f in line_findings(line, glossary, emoji)]
    found += [(n, "error", "term", "%s -> เวอร์ชัน for a version, commit for a hash" % hit)
              for n, (raw, line) in enumerate(zip(text.splitlines(), masked), 1) for hit in version_hits(raw, line)]
    found += [(n,) + f for n, para in paragraphs(masked) for f in paragraph_findings(para)]
    if expect_lang:
        found += [(n, "error", "lang", m) for n, para in paragraphs(masked) for m in lang_hits(para, expect_lang)]
    return sorted(found)


def selftest():
    glossary = load_glossary()
    cases = [
        ("เปิดตั๋วไว้แล้ว", {"term"}),
        ("เปิด ticket ไว้แล้ว", set()),
        ("ซื้อตั๋วเครื่องบินไว้แล้ว", set()),
        ("เพิ่มกฎใน firewall", {"term"}),
        ("ตามกฎหมายแรงงาน", set()),
        ("ต้องทำการ deploy ก่อน", {"phrase"}),
        ("ส่งภายใน 3 วันทำการ", set()),
        ("นำไปปรับใช้บน server", {"term"}),
        ("ใช้คำสั่ง `ตั๋ว` เป็นตัวอย่าง", set()),
        ("```\nตั๋ว\n```", set()),
        ("ในส่วนของระบบ", {"phrase"}),
        ("การที่ระบบล่มนั้นเกิดจาก DB", {"phrase"}),
        ("ดูรายการที่มีสถานะ Completed เท่านั้น", set()),
        ("เอกสารกรณีทดสอบระบบ", set()),
        ("ระบบทำงานเร็วขึ้น. ใช้ memory น้อยลง", {"period"}),
        ("เวลา 22:00 น. ช่วงนี้ใช้ไม่ได้", set()),
        ("ปี พ.ศ. 2570 เดือน มี.ค. นี้", set()),
        ("We delve into the code.", {"ai-word"}),
        ("Fix it now \u2014 today.", {"dash"}),
        ("ก" * 400, {"length"}),
        (" ".join(["word"] * 30) + ".", {"length"}),
        ("ซึ่งระบบ ซึ่งทีม", {"connector"}),
        ("---\ndescription: ตั๋ว\n---\nเปิด ticket", set()),
        ("อัพเดทเวอร์ชันแล้ว", {"term"}),
        ("รุ่น web-api c3e2c87 อยู่บน staging", {"term"}),
        ("ใช้รุ่น `c3e2c87` อยู่", {"term"}),
        ("อัปเดตเป็นรุ่น 2.0.8", {"term"}),
        ("web-api commit c3e2c87 อยู่บน staging", set()),
        ("เวอร์ชัน 2.0.8 ขึ้นแล้ว", set()),
        ("แว่นตาอัจฉริยะทุกรุ่น และมือถือรุ่น 5.5 นิ้ว", set()),
        ("วัยรุ่นใช้แอป v2 เยอะ", set()),
        ("ใช้ `รุ่น 2.0.8` เป็นตัวอย่าง", set()),
        ("\"รุ่น\" here means version.", {"gloss"}),
        ("รอบ ในที่นี้หมายถึง sprint", {"gloss"}),
        ("เคาะแล้ว (เจ้าของงาน)", {"term"}),
        ("ผู้รับเหมาส่งงานให้เจ้าของงานก่อสร้าง", set()),
    ]
    emoji_cases = [
        ("\u2705 ทำไว้แล้ว", set()),
        ("\u26a0\ufe0f ระวังตอน POC", set()),
        ("- \U0001f449 ขอดูแผน Dev", set()),
        ("## \u274c deploy ไม่ผ่าน", set()),
        ("\U0001f680 deploy แล้ว", {"emoji"}),
        ("deploy แล้ว \u2705", {"emoji"}),
        ("\u2705 \u2705 เสร็จ", {"emoji"}),
        ("ใช้ `\U0001f680` เป็นตัวอย่าง", set()),
    ]
    failed = 0
    if check_text("\U0001f680 deploy แล้ว", glossary):
        failed += 1
        print("FAIL emoji checks stay off unless asked")
    for text, expected in emoji_cases:
        got = {rule for _, _, rule, _ in check_text(text, glossary, emoji=True)}
        if got != expected:
            failed += 1
            print("FAIL emoji %r: expected %s, got %s" % (text[:40], sorted(expected), sorted(got)))
    lang_cases = [
        ("\u5bf9 phayanak-ai.asia \u6267\u884c\u7cfb\u7edf\u5316 API \u53d1\u73b0\u5e76\u4ea7\u51fa coverage \u8bb0\u5f55 serves goal #50", "en", {"lang"}),
        ("Run the api.txt wordlist against the host, read-only.", "en", set()),
        ("\u0e23\u0e31\u0e19 wordlist api.txt \u0e01\u0e31\u0e1a host \u0e19\u0e35\u0e49 \u0e2d\u0e48\u0e32\u0e19\u0e2d\u0e22\u0e48\u0e32\u0e07\u0e40\u0e14\u0e35\u0e22\u0e27", "en", {"lang"}),
        ("\u0e23\u0e31\u0e19 wordlist api.txt \u0e01\u0e31\u0e1a host \u0e19\u0e35\u0e49 \u0e2d\u0e48\u0e32\u0e19\u0e2d\u0e22\u0e48\u0e32\u0e07\u0e40\u0e14\u0e35\u0e22\u0e27", "th", set()),
        ("\u5bf9 phayanak-ai.asia \u6267\u884c\u7cfb\u7edf\u5316 API \u53d1\u73b0", "zh", set()),
        ("Open a ticket \u0e40\u0e23\u0e37\u0e48\u0e2d\u0e07\u0e17\u0e35\u0e48\u0e41\u0e08\u0e49\u0e07 for this.", "en", set()),
        ("deploy v1.4.2", "en", set()),
    ]
    for text, lang, expected in lang_cases:
        got = {rule for _, _, rule, _ in check_text(text, glossary, expect_lang=lang)}
        if got != expected:
            failed += 1
            print("FAIL lang %s %r: expected %s, got %s" % (lang, text[:30], sorted(expected), sorted(got)))
    for text, expected in cases:
        got = {rule for _, _, rule, _ in check_text(text, glossary)}
        if got != expected:
            failed += 1
            print("FAIL %r: expected %s, got %s" % (text[:40], sorted(expected), sorted(got)))
    project = parse_toon("terms[1]{en,dev,user,avoid,allow,note}:\n  operator,ผู้ประกอบอุตสาหกรรม,ผู้ประกอบอุตสาหกรรม,ผู้ประกอบการ,,\n")
    merged = {r["en"]: r for r in glossary}
    merged.update({r["en"]: r for r in project["terms"]})
    if {r for _, _, r, _ in check_text("ผู้ประกอบการส่งแบบ", list(merged.values()))} != {"term"}:
        failed += 1
        print("FAIL project override")
    override = dict(merged)
    override["ticket"] = dict(merged["ticket"], avoid="")
    if check_text("เปิดตั๋วไว้แล้ว", list(override.values())):
        failed += 1
        print("FAIL project row replaces base row")
    total = len(cases) + len(emoji_cases) + len(lang_cases) + 3
    print("selftest: %d/%d passed" % (total - failed, total))
    return 1 if failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="*", help="files to check, or - for stdin")
    parser.add_argument("--glossary", help="extra TOON glossary; its rows replace base rows with the same en")
    parser.add_argument("--lang", choices=["en", "th", "zh"], help="output language: flag paragraphs that drift into another language")
    parser.add_argument("--emoji", action="store_true", help="emoji mode: allow only the five markers, one at the start of a line")
    parser.add_argument("--strict", action="store_true", help="warnings fail too")
    parser.add_argument("--quiet", action="store_true", help="print nothing, exit code only")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.paths:
        parser.error("give a file, or - for stdin")
    glossary = load_glossary(args.glossary)
    emoji = args.emoji or "emoji" in project_modes()
    errors = warnings = 0
    for name in args.paths:
        text = sys.stdin.read() if name == "-" else Path(name).read_text(encoding="utf-8")
        for number, level, rule, message in check_text(text, glossary, emoji, args.lang):
            errors += level == "error"
            warnings += level == "warn"
            if not args.quiet:
                print("%s:%d: %s %s: %s" % (name, number, level, rule, message))
    if not args.quiet:
        print("%d errors, %d warnings" % (errors, warnings), file=sys.stderr)
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
