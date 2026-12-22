#!/usr/bin/env python3
"""Checker recall on a randomized dictionary-word passage: how many stiff dictionary slots get flagged.

Usage: dict_recall.py <dir with terms.toon, passage.md, used.toon> [rewrite.md ...]
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import tubsub_check


def main():
    root = Path(sys.argv[1])
    terms = {r["en"]: r for r in tubsub_check.parse_toon((root / "terms.toon").read_text(encoding="utf-8"))["terms"]}
    used = tubsub_check.parse_toon((root / "used.toon").read_text(encoding="utf-8"))["used"]
    findings = tubsub_check.check_text((root / "passage.md").read_text(encoding="utf-8"), tubsub_check.load_glossary())
    flagged = {(n, m.split(" -> ")[0]) for n, _, rule, m in findings if rule == "term"}
    scored = [u for u in used if terms[u["en"]]["dictionary"] != terms[u["en"]]["said"]]
    hit = [u for u in scored if any(n == int(u["line"]) and w in u["dictionary"] for n, w in flagged)]
    missed = Counter(u["en"] + " = " + u["dictionary"] for u in scored if u not in hit)
    covered = {u["en"] for u in hit}
    print("slots scored: %d (of %d; %d skipped where dictionary == said)" % (len(scored), len(used), len(used) - len(scored)))
    print("caught: %d (%.0f%%), distinct terms caught: %d" % (len(hit), 100.0 * len(hit) / len(scored), len(covered)))
    print("missed terms (%d distinct):" % len(missed))
    for term, count in missed.most_common():
        print("  %dx %s -> said: %s" % (count, term, terms[term.split(" = ")[0]]["said"]))
    forms = sorted({u["dictionary"] for u in used}, key=len, reverse=True)
    for rewrite in sys.argv[2:]:
        text = Path(rewrite).read_text(encoding="utf-8")
        left = [f for f in forms if f in text]
        print("%s: %d of %d dictionary forms survive: %s" % (Path(rewrite).name, len(left), len(forms), ", ".join(left)))


if __name__ == "__main__":
    main()
