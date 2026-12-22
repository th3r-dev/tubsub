#!/usr/bin/env python3
"""Grade a tubsub bench iteration: writes grading.json and eval_metadata.json for skill-creator's aggregator.

Usage: grade.py <workspace>/iteration-N
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import tubsub_check

EVALS = json.loads((Path(__file__).resolve().parent / "evals.json").read_text(encoding="utf-8"))["evals"]


def has(*words):
    return lambda text: all(w in text for w in words)


def lacks(*words):
    return lambda text: not any(w in text for w in words)


def matches(pattern):
    return lambda text: re.search(pattern, text) is not None


CHECKS = {
    1: [
        ("rule stays in Latin script, never กฎ", lambda t: "rule" in t and "กฎ" not in t),
        ("keeps 37 orders and PENDING", has("37", "PENDING")),
        ("keeps staging and the dev branch", has("staging", "dev")),
        ("keeps do-not-rollback", matches(r"(ห้าม|ไม่)[^\n]{0,10}rollback")),
        ("deploy, merge and branch stay in Latin script", has("deploy", "merge", "branch")),
    ],
    2: [
        ("keeps date and times", has("9 มกราคม", "22:00", "23:00")),
        ("says users can't log in with the Thai UI word", has("เข้าสู่ระบบ")),
        ("no deploy/release jargon for end users", lacks("deploy", "release", "ดีพลอย", "ปรับใช้")),
        ("says data is safe", has("ไม่ได้รับผลกระทบ")),
        ("under 300 characters", lambda t: len(t.strip()) < 300),
    ],
    3: [
        ("keeps 1.2 million, created_at and 15 January", has("1.2 ล้าน", "created_at", "15 มกราคม")),
        ("query, record, index, deploy and production as devs say them", has("query", "record", "index", "deploy", "production")),
        ("no stock phrase left (ในส่วนของ, การที่…นั้น, ทำการ, มีความสำคัญ, โดยสรุปแล้ว)", lacks("ในส่วนของ", "ทำการ", "มีความสำคัญ", "โดยสรุปแล้ว", "อย่างมหาศาล")),
        ("under 60% of the source length", lambda t: len(t.strip()) < 0.6 * 389),
    ],
    4: [
        ("names issue #212", has("#212")),
        ("says 4 tests", matches(r"\b4 tests\b")),
        ("says no API changes", matches(r"(?i)no API changes")),
        ("under 90 words", lambda t: len(t.split()) < 90),
    ],
}


def grade(run_dir, eval_id):
    text = (run_dir / "outputs" / "output.md").read_text(encoding="utf-8")
    findings = tubsub_check.check_text(text, tubsub_check.load_glossary())
    errors = [f for f in findings if f[1] == "error"]
    warnings = [f for f in findings if f[1] == "warn"]
    expectations = [{
        "text": "checker: 0 errors (no avoided term, no stock phrase)",
        "passed": not errors,
        "evidence": "; ".join(f[3] for f in errors) or "0 errors",
    }, {
        "text": "checker: 0 warnings",
        "passed": not warnings,
        "evidence": "; ".join(f[3] for f in warnings) or "0 warnings",
    }]
    for name, check in CHECKS[eval_id]:
        passed = bool(check(text))
        expectations.append({"text": name, "passed": passed, "evidence": "output.md" + ("" if passed else ": not met")})
    passed = sum(e["passed"] for e in expectations)
    result = {
        "expectations": expectations,
        "summary": {"passed": passed, "failed": len(expectations) - passed, "total": len(expectations),
                    "pass_rate": round(passed / len(expectations), 3)},
        "checker": {"errors": len(errors), "warnings": len(warnings)},
    }
    (run_dir / "grading.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def main():
    iteration = Path(sys.argv[1])
    for case in EVALS:
        eval_dir = next(iteration.glob("eval-%d-*" % case["id"]))
        (eval_dir / "eval_metadata.json").write_text(json.dumps({
            "eval_id": case["id"], "eval_name": case["name"], "prompt": case["prompt"],
            "assertions": [n for n, _ in CHECKS[case["id"]]],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        for run in sorted(eval_dir.glob("*_skill/run-*")):
            config = run.parent.name
            if (run / "outputs" / "output.md").is_file():
                r = grade(run, case["id"])
                print("%-40s %-14s %d/%d  errors=%d warnings=%d" % (eval_dir.name, config + "/" + run.name, r["summary"]["passed"],
                      r["summary"]["total"], r["checker"]["errors"], r["checker"]["warnings"]))


if __name__ == "__main__":
    main()
