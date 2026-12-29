#!/usr/bin/env python3
"""Flag a PM status report that invites questions: a task count that does not match the bullets under it.

A line claiming a number of tasks (17 งาน, 8 ข้อ, 5 tasks) directly above a bullet list of a different size
reads as "17 done" but "5 shown", so the PM asks which is right. Blank lines and sub-bullets are skipped;
a number not followed by a bullet list (an outcome like 60 รายการ) is left alone.

Usage: pm_report.py FILE... | -   [--selftest]
"""
import argparse
import os
import re
import sys
from pathlib import Path

UNITS = ["งาน", "ข้อ", "เรื่อง", "รายการ", "tasks", "items", "jobs"]
COUNT = re.compile(r"(?<![\d.])(\d{1,4})\s*(" + "|".join(UNITS) + r")\b")
BULLET = re.compile(r"^\s*[-*+•]\s+\S")
BLANK = re.compile(r"^\s*$")


def bullet_block(lines, start):
    """Number of top-level bullets in the list that begins at or just after `start`, else 0."""
    index = start
    while index < len(lines) and BLANK.match(lines[index]):
        index += 1
    indent = None
    count = 0
    while index < len(lines):
        line = lines[index]
        if BLANK.match(line):
            break
        match = BULLET.match(line)
        if not match:
            break
        lead = len(line) - len(line.lstrip())
        if indent is None:
            indent = lead
        if lead <= indent:
            count += 1
        index += 1
    return count


def check_text(text):
    """[(line, message)] for each count that does not match the bullet list under it."""
    lines = text.splitlines()
    found = []
    for number, line in enumerate(lines, 1):
        if BULLET.match(line):
            continue
        for value, unit in COUNT.findall(line):
            shown = bullet_block(lines, number)
            if shown >= 2 and shown != int(value):
                found.append((number, "says %s %s but %d items follow: reconcile the count or drop it"
                              % (value, unit, shown)))
    return sorted(found)


def selftest():
    cases = [
        ("เสร็จแล้ว 17 งาน\n- a\n- b\n- c\n- d\n- e\n", 1),
        ("เสร็จแล้ว 5 งาน\n- a\n- b\n- c\n- d\n- e\n", 0),
        ("ปรับปรุงระบบ อัปเดตแล้วกว่า 60 รายการ\n\nหัวข้อถัดไป\n", 0),
        ("backup test ผ่าน 126 ข้อ ลอง restore ได้ครบ 255 ตาราง\n", 0),
        ("ย้ายระบบขึ้น server ใหม่เสร็จ\n- PROD พร้อม\n- UAT พร้อม\n", 0),
        ("ปิดงาน 8 ข้อ\n- x\n", 0),
        ("done 3 tasks\n- one\n- two\n", 1),
        ("- เสร็จ 4 งาน\n- a\n- b\n", 0),
        ("เสร็จ 17 งาน\n- a\n  - sub\n- b\n", 1),
    ]
    failed = 0
    for text, expected in cases:
        got = len(check_text(text))
        if got != expected:
            failed += 1
            print("FAIL %r: expected %d, got %d" % (text[:30], expected, got))
    if inside_cwd("report.md") != os.path.join(os.path.realpath(os.getcwd()), "report.md"):
        failed += 1
        print("FAIL inside_cwd keeps a local path")
    if inside_cwd(os.path.join("..", "..", "etc", "passwd")) is not None:
        failed += 1
        print("FAIL inside_cwd rejects a path that escapes the working directory")
    print("selftest: %d/%d passed" % (len(cases) + 2 - failed, len(cases) + 2))
    return 1 if failed else 0


def inside_cwd(path):
    base = os.path.realpath(os.getcwd())
    full = os.path.realpath(path)
    return full if full == base or full.startswith(base + os.sep) else None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="*", help="files to check, or - for stdin")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.paths:
        parser.error("give a file, or - for stdin")
    total = 0
    for name in args.paths:
        if name == "-":
            text = sys.stdin.read()
        else:
            safe = inside_cwd(name)
            if not safe:
                print("%s: outside the working directory, skipped" % name, file=sys.stderr)
                continue
            text = Path(safe).read_text(encoding="utf-8")
        for number, message in check_text(text):
            total += 1
            print("%s:%d: %s" % (name, number, message))
    print("%d findings" % total, file=sys.stderr)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
