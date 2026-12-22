# Bench: a real team chat message

A person on a Thai dev team wrote this message about a server move. It is the reference. The names, the old domain
and the ticket key are replaced with marker names (`ทดสอบ`, `พี่สาธิต`, `old-domain.example`, `PROJ-628`), and
everything else is as written. The real message is not in this repo.

- [`human.md`](human.md): the message, mocked.
- [`source_en.md`](source_en.md): the same message in English, with one context line. This is what the agents got.
- Three Sonnet runs translated it back to Thai: without the skill, with it, and with it in emoji mode.

## Result

| Run | Team terms kept | Dictionary forms | Facts kept | Emoji markers | Other emoji | Characters | Checker |
|---|---|---|---|---|---|---|---|
| **human** | 25/25 | 0 | 18/18 | 2 (✅ ⚠️) | 0 | 1,070 | 0 errors, 0 warnings |
| without skill | 25/25 | 0 | 18/18 | 0 | 0 | 1,181 | 0, 0 |
| with skill | 25/25 | 0 | 18/18 | 0 | 0 | 1,137 | 0, 0 |
| with skill, emoji mode | 25/25 | 0 | 18/18 | 4 (✅ ⚠️ ❓ 👉) | 0 | 1,130 | 0, 0 |

- **The checker passes the human message** with 0 errors and 0 warnings in emoji mode. Real team Thai doesn't trip it.
- **Emoji mode is the only run that keeps the human's layout:** `✅ ทำไว้แล้ว` and `⚠️ ระวังตอน POC` as the two section
  heads. It also marks the closing question with ❓ and the ask with 👉, which the human wrote as one line.
- **Without the skill** the section heads are plain text, and it's the longest at 1,181 characters against 1,070.
  The skill run used bold heads instead.
- **This bench can't separate the runs on terms.** The English source already says `transaction`, `dump`, `token`
  and so on, so all three kept 25 of 25. The term gap shows when the source is formal English. See the ticket bench
  in [`../../bench.md`](../../bench.md), where the run without the skill used `กฎ` four times.
- **Small slips, not counted:** `store sync` and `ไปที่ store` in two runs where the human wrote `ร้าน`. That's English
  where Thai is the team word, which is the opposite of the usual problem.

Each output is in this folder: [`without_skill.md`](without_skill.md), [`with_skill.md`](with_skill.md),
[`with_skill_emoji.md`](with_skill_emoji.md).

## Rerun

```bash
cd docs/bench/chat-message
uv run --no-project python grade.py human.md without_skill.md with_skill.md with_skill_emoji.md
```

`grade.py` counts the 25 work terms the human kept in English, 15 dictionary forms, and 18 facts (times, counts,
step ids, file names, mock names). It also runs the checker with `--emoji`. One run per setup, so there's no
variance figure.
