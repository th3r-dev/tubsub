#!/usr/bin/env python3
"""Score Thai translations of the chat message against the message a person wrote.

Usage: grade.py [--selftest]   (grades the runs in this folder)
Prints a TOON table: work terms kept as the team says them, dictionary forms used,
facts kept, emoji markers and other emoji, length, and checker errors.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKER = HERE.parents[2] / "skills" / "tubsub" / "scripts" / "tubsub_check.py"
RUNS = ["human", "without_skill", "with_skill", "with_skill_emoji"]

TEAM_TERMS = [
    "server", "Master Task", "transaction", "prod", "dump", "POC", "auto", "checklist", "SQL", "md5",
    ".env.json", "sync", "API", "token", "collation", "Windows", "Linux", "URL", "bucket", "workflow",
    "image", "runner", "deploy", "Owner", "Dev",
]
DICTIONARY_FORMS = [
    "เซิร์ฟเวอร์", "ธุรกรรม", "พิสูจน์แนวคิด", "โทเค็น", "โทเคน", "เวิร์กโฟลว์", "ปรับใช้", "การจัดเรียง",
    "ถังเก็บ", "ข้อมูลสำรอง", "การผลิต", "สภาพแวดล้อมจริง", "เจ้าของงาน", "ผู้รับผิดชอบ", "ทำการ",
]
FACTS = [
    "12:42", "02:00", "255", "1,242", "1,752", "P01", "P06", "S04", "S05", "V02", "M01", "M05",
    "PROJ-628", "clear-real-creds.sql", ".env.json", "old-domain.example", "ทดสอบ", "พี่สาธิต",
]
MARKERS = ["\u2705", "\u26a0", "\u274c", "\u2753", "\U0001f449"]
EMOJI = re.compile("[\U0001f000-\U0001faff\u2600-\u27bf\u2b00-\u2bff]")


def score(text):
    """Counts for one translation."""
    lowered = text.lower()
    emoji = EMOJI.findall(text)
    return {
        "terms": sum(term.lower() in lowered for term in TEAM_TERMS),
        "dictionary": sum(text.count(form) for form in DICTIONARY_FORMS),
        "facts": sum(fact.replace(",", "") in text.replace(",", "") for fact in FACTS),
        "markers": sum(e in MARKERS for e in emoji),
        "other_emoji": sum(e not in MARKERS for e in emoji),
        "chars": len(text.strip()),
    }


def checker_errors(path):
    result = subprocess.run(
        ["uv", "run", "--no-project", "python", str(CHECKER), "--emoji", str(path)],
        capture_output=True, text=True,
    )
    lines = result.stdout.splitlines()
    return sum(": error " in l for l in lines), sum(": warn " in l for l in lines)


def selftest():
    got = score("\u2705 ล้าง transaction บน prod 12:42 \U0001f680 ธุรกรรม")
    expected = {"terms": 2, "dictionary": 1, "facts": 1, "markers": 1, "other_emoji": 1, "chars": 42}
    ok = got == expected
    print("selftest: %s" % ("1/1 passed" if ok else "FAIL %s" % got))
    return 0 if ok else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    print("runs[%d]{run,terms,dictionary,facts,markers,other_emoji,chars,errors,warnings}:" % len(RUNS))
    for run in RUNS:
        path = HERE / (run + ".md")
        s = score(path.read_text(encoding="utf-8"))
        errors, warnings = checker_errors(path)
        print("  %s,%d/%d,%d,%d/%d,%d,%d,%d,%d,%d" % (
            run, s["terms"], len(TEAM_TERMS), s["dictionary"], s["facts"], len(FACTS),
            s["markers"], s["other_emoji"], s["chars"], errors, warnings))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
