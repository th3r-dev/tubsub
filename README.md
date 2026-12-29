<p align="center"><img src="assets/icon.png" width="128" alt="tubsub icon"></p>

# tubsub

Thai and English work text, written the way Thai teams talk.

When an agent translates English into Thai, it picks dictionary words: a ticket becomes `ตั๋ว` (a train
ticket), a rule becomes `กฎ` (a law), deploy becomes `ปรับใช้`. It also writes too much, in both languages.
tubsub is one agent skill that fixes both. Work terms stay as the team says them (ทับศัพท์), sentences stay
short, and only what the reader needs goes in.

| Source | Typical agent | tubsub |
|---|---|---|
| This ticket deploys the new firewall rule. Tested on staging, ready to merge. | `ตั๋วนี้เป็นการปรับใช้กฎใหม่ของไฟร์วอลล์ ซึ่งได้ทำการทดสอบแล้ว ดังนั้นจึงพร้อมสำหรับการผสาน` | `ticket นี้ deploy firewall rule ตัวใหม่ test บน staging ผ่านแล้ว พร้อม merge` |
| We have deployed a new release that improves login. Please refresh your browser. | `เราได้ทำการปรับใช้รุ่นใหม่ซึ่งช่วยยกระดับประสบการณ์การเข้าสู่ระบบ` | `ระบบอัปเดตแล้ว เข้าสู่ระบบได้เร็วขึ้น ถ้ายังเห็นหน้าเดิมให้กดรีเฟรช` |

## What's inside

- `skills/tubsub/SKILL.md`: the rules. Who reads it, say less, pick each word, Thai and English sentences.
- `skills/tubsub/references/glossary.toon`: 134 work terms, each with the word for developers, the word for end
  users, and the words to avoid.
- `skills/tubsub/scripts/tubsub_research.py`: look up how people actually write a term in your own text or on
  web pages, learn the glossary card, and save the word you pick to `.tubsub.toon`.
- `skills/tubsub/references/pm-report.md` and `skills/tubsub/scripts/pm_report.py`: turn a detailed dev update
  into a compact PM report (one line per deliverable with a state, counts that reconcile); the checker flags a
  task count that does not match its bullets.
- `skills/tubsub/references/council.md` and `agents/wording-advisor.md`: a wording council of five readers for text
  that leaves the team.
- Emoji mode (off by default): ✅ ⚠️ ❌ ❓ 👉 as status markers in chat and ticket comments. See `SKILL.md` section 8.
- `skills/thai-mock-naming/`: made-up Thai people and companies that are obviously fake on sight (`ทดสอบ นามสมมุติ`),
  with a name generator and a linter for real-looking mock names. Moved here from th3-skills.
- `skills/tubsub/scripts/tubsub_check.py`: a stdlib checker (Python 3.8+) that flags avoided words and stock
  phrases as errors, and long or AI-sounding text as warnings.

## Install

| Agent | How |
|---|---|
| Claude Code | `/plugin marketplace add th3r-dev/tubsub`, then `/plugin install tubsub@tubsub` |
| Codex | `codex plugin marketplace add th3r-dev/tubsub`, then `codex plugin add tubsub` |
| Gemini CLI | `gemini extensions install https://github.com/th3r-dev/tubsub` |
| Any agent with skills (`npx skills`) | `npx skills add th3r-dev/tubsub` |
| Cursor, Windsurf, Cline, others | copy `skills/tubsub/` into the project and point `AGENTS.md` at it, as this repo's `AGENTS.md` does |

## Your project's words

Put a `.tubsub.toon` at the project root. A row replaces the base row with the same `en`:

```text
terms[1]{en,dev,user,avoid,allow,note}:
  operator,ผู้ประกอบอุตสาหกรรม,ผู้ประกอบอุตสาหกรรม,ผู้ประกอบการ,,the client's term
```

The skill reads it before writing, and the checker loads it automatically.

## Check a draft

```bash
uv run --no-project python skills/tubsub/scripts/tubsub_check.py draft.md
uv run --no-project python skills/tubsub/scripts/tubsub_check.py --selftest
```

It exits 1 on any error. `--strict` makes warnings fail too, for CI.

## Bench

See [`docs/bench.md`](docs/bench.md): the same prompts run with and without the skill, scored by the checker
and by assertions.

## Used by

Every prose-writing skill in [th3-skills](https://github.com/th3r-dev/th3-skills) (6.0.0 and later) writes Thai and English through tubsub.

## Credits

The Thai rules are adapted from [kien-thai](https://github.com/chakrit/kien-thai) by Chakrit Wichian, and the
English rules from [humanizer](https://github.com/blader/humanizer) by Siqi Chen. Both are MIT licensed. For
long Thai prose, use kien-thai itself.
