---
name: tubsub
description: >-
  Write and translate Thai and English for work the way Thai teams actually talk: short, plain, and with work
  terms kept as the team says them (ทับศัพท์), never forced into dictionary Thai. Use WHENEVER you write or
  translate Thai or English text a person will read: a Jira or GitHub ticket, PR, commit message, release note,
  user manual, UI string, error message, notice, chat or email to a Thai team or customer; whenever you translate
  English to Thai or Thai to English; and when the user says "แปลเป็นไทย", "เขียนไทยให้อ่านง่าย", "ภาษาแข็ง",
  "อ่านยาก", "ยาวไป", "too much info", "hard to read", "localize", "ทับศัพท์", or complains that ticket became
  ตั๋ว, rule became กฎ or deploy became ปรับใช้. Not for code identifiers or text quoted verbatim from a screen or
  a source.
---

# tubsub

Say less, in the words the reader already uses. Most bad Thai from an agent has two causes. One is a work term put
into a word nobody on the team says: ticket as `ตั๋ว`, rule as `กฎ`, deploy as `ปรับใช้`. The other is too much text.
Fix those two and most of the rest follows.

## 0. Output language

Write in the reader's language, and keep the whole message in one language. English by default, including when the request is in broken or mixed English, or when an open-weight model is answering (open-weight models often slip into Chinese). Switch everything to Thai or Chinese only when the user writes in it or asks for it. A report that drifts into another language mid-task is a bug: translate it back to the active language. The three languages are English (`en`), Thai (`th`) and Chinese (`zh`).

Guard it with the checker: `tubsub_check.py --lang en draft.md` flags any paragraph in another language.

## 1. Who reads it

Decide first. It picks the word for every term.

| Reader | Text | Work terms |
|---|---|---|
| **dev**: the team | ticket, PR, commit, review, chat, internal doc | as the team says them: mostly English (`ticket`, `deploy`, `merge`) |
| **user**: not IT | UI string, manual, notice, customer email | plain Thai that needs no IT knowledge (`เรื่องที่แจ้ง`, `ขึ้นระบบ`, `เข้าสู่ระบบ`) |
| **pm**: tracks deliverables and dates | a status update, a progress report, a line for a steering meeting | the user words, fewer of them; name the deliverable, not the task |

Words that appear on a screen are copied exactly as the screen shows them, even when this file would pick another.

A **PM** report is its own shape, not a shorter dev report: one line per deliverable with a state (`เสร็จแล้ว`,
`90% เหลือ ...`), counts that reconcile, no deploy or test detail. See [`references/pm-report.md`](references/pm-report.md).

## 2. Say less

- Put the result or the ask first. Background comes after it, and only if the reader needs it.
- One idea per sentence. A Thai paragraph over about 350 characters, or an English sentence over about 28 words,
  is too long. Split it, or cut it.
- Cut what the reader already knows, what they can't act on, and the story of how you got there.
- Keep every number, name, date, "not" and failure. Shorter must never change the meaning.
- A translation can be shorter than its source. Translate what it means, not each word.

## 3. Pick each word

Look the term up in [`references/glossary.toon`](references/glossary.toon). The `dev` and `user` columns say what
to write. The `avoid` column lists the words that read wrong. For a term that isn't listed, ask: **would a Thai developer say
this word aloud at stand-up?** If they would say the English word, keep it in Latin script. If they would use a Thai
word everyone uses (ไฟล์, ฐานข้อมูล, คอลัมน์), use it. Never invent a literal translation.

| English | dev | user | never |
|---|---|---|---|
| ticket | ticket | เรื่องที่แจ้ง | `ตั๋ว` |
| rule | rule | เงื่อนไข | `กฎ` |
| deploy | deploy | ขึ้นระบบ | `ปรับใช้`, `ดีพลอย` |
| merge | merge | รวม | `ผสาน` |
| branch | branch | branch | `กิ่ง` |
| query | query | ค้นหา | `การสอบถาม`, `ควิรี` |
| schema | schema | โครงสร้างข้อมูล | `สคีมา`, `เค้าร่าง` |
| record | record | รายการ | `ระเบียน` |
| library | library | library | `ห้องสมุดโค้ด` |
| update | อัปเดต | อัปเดต | `อัพเดท` |
| version | เวอร์ชัน | เวอร์ชัน | `รุ่น` (a hardware model) |

- One term, one form, for the whole document. Don't write `deploy` in one line and `ดีพลอย` in the next.
- Thai-script loanwords follow Royal Institute spelling: อัปเดต, อัปโหลด, ลิงก์, แอป, เซิร์ฟเวอร์.
- **Name the exact thing.** `1.4.2` is a version, `c3e2c87` is a commit, `web-api:1.4.2` is an image. Write
  `web-api commit c3e2c87`, not a general word the reader has to decode.
- **Never explain a word you picked.** If the text needs "`รุ่น` here means version", `รุ่น` is the wrong word.
  Write `เวอร์ชัน` and delete the explanation. This holds in English too. Explain a term only when the reader must
  learn it, because it is on their screen or they will meet it again.
- **People: leave them out by default.** A ticket comment or a commit already shows who wrote it, so `เคาะแล้ว 22 พ.ย.`
  says enough. Never write `เจ้าของงาน` or another calque of "the owner". When it matters who else decided,
  write their name or a role the reader knows (PM, ลูกค้า).
- Context still wins: `ตั๋ว` is right for a flight, `กฎ` is right for a law. The glossary's `allow` column lists them.

**Project words.** A project can fix its own terms in a `.tubsub.toon` at its root, in the same format. A row
there replaces the base row with the same `en`:

```text
terms[1]{en,dev,user,avoid,allow,note}:
  operator,ผู้ประกอบอุตสาหกรรม,ผู้ประกอบอุตสาหกรรม,ผู้ประกอบการ,,owner's term
```

Read the project file before writing, if there is one.

## Research a word

When you aren't sure how people write a term, count it in human-written text before you pick:

```bash
uv run --no-project python <this skill>/scripts/tubsub_research.py term deploy --corpus ~/team-chat --url <a Thai tech article>
uv run --no-project python <this skill>/scripts/tubsub_research.py add deploy --dev deploy --user "ขึ้นระบบ" --avoid "ปรับใช้"
```

`term` shows the glossary card, then how often each form appears in the sources, with a line for each. `add` saves
the decision in `.tubsub.toon`, so the checker and the next agent follow it. Folders listed in a `corpus` table in
`.tubsub.toon` (`corpus[N]{path,note}:`) are searched by default. Count only text that people wrote. Agent-written
tickets show what agents already do, not what the team says. With no local text, search the web for Thai pages that
use the term and pass their URLs. Tell the user what you found and the word you picked, so they learn it too.

## 4. Thai sentences

From kien-thai's frames, the ones that matter most in work text:

- **Topic first.** `ข้อมูลพวกนี้ ระบบจะ sync ทุก 5 นาที`, not `ระบบทำการ sync ข้อมูลพวกนี้ทุก ๆ 5 นาที`.
- **Condition and time first.** `พอ traffic พุ่ง DB ก็เริ่ม timeout`. `ถ้า… ให้…` for steps.
- **Spaces end sentences, not periods.** No `.` mid-paragraph.
- **Close the clause** with `ด้วย`, `แล้ว` or `ต่างหาก` where Thai needs one. Use `ก็` for pacing.
- **Drop the subject** once it's clear. Don't use `มัน` for "it".
- **At most one `ซึ่ง` and one `ดังนั้น` per paragraph.**
- **Never:** `ทำการ`, `ในส่วนของ`, `ในเรื่องของ`, `การที่…นั้น`, `มีความสำคัญ` (write `สำคัญ`), `โดยสรุปแล้ว`,
  `เป็นที่ทราบกันดีว่า`, `ในยุคปัจจุบัน`, `ปฏิเสธไม่ได้ว่า`, `อย่างมหาศาล`.
- **Register:** docs and tickets take no `ครับ` / `ค่ะ` and need no `คุณ`. A chat reply may be polite. A user manual
  speaks to the reader directly (`กด **บันทึก**`).

## 5. English sentences

From humanizer, the habits that make English read machine-made:

- Plain words: use, help, show, also. Not `delve`, `leverage`, `seamless`, `crucial`, `pivotal`, `showcase`, `additionally`.
- No "not X but Y", no groups of three for rhythm, no one-line closers, no em dashes, no bold for decoration.
- Say what changed and why. Not how important it is.

## 6. Check it

The checker flags avoided terms, banned phrases and `รุ่น` next to a version number or commit hash as errors. It
flags a word that has to be explained ("here means", `ในที่นี้หมายถึง`), long text, periods mid-paragraph, dashes and
AI-tell words as warnings. Code, backticks and URLs are skipped. It is stdlib-only Python 3.8+:

```bash
uv run --no-project python <this skill>/scripts/tubsub_check.py draft.md
echo "เปิดตั๋วไว้แล้ว" | uv run --no-project python <this skill>/scripts/tubsub_check.py -
```

Fix every error. Read every warning and fix it unless the text needs it. The checker can't judge meaning, so
read the result once as the reader would.

## 7. Council for text that leaves the team

Some text leaves the team: a customer notice, a release note, a manual chapter, a published translation or a
glossary decision. For those, convene the wording council in [`references/council.md`](references/council.md). Five readers each review the draft through
one lens. They are a Thai dev, an end user, a skimmer, a newcomer, and a fact keeper who holds it against the source. They
review each other blind, and you apply the edits. On Claude Code each reader runs as the plugin's `wording-advisor`
agent. Skip the council for chat and internal tickets, where the checker is enough.

## 8. Emoji mode

Off by default. Turn it on when the user asks ("emoji mode", "ใส่ emoji", "แบบมี emoji") or when the project's
`.tubsub.toon` has a `modes` table with an `emoji` row:

```toon
modes[1]{name}:
  emoji
```

It is for chat, ticket comments and status updates, where a reader scans for what is done and what needs them.
Five markers, each with one meaning:

| Marker | Means | Example |
|---|---|---|
| ✅ | done | `✅ ทำไว้แล้ว` |
| ⚠️ | watch out, a risk | `⚠️ ระวังตอน POC` |
| ❌ | failed or blocked | `❌ deploy ไม่ผ่าน` |
| ❓ | needs an answer | `❓ ใช้ dump รอบไหน` |
| 👉 | next step, or the ask | `👉 ขอดูแผน Dev` |

- One marker, at the start of a heading or a line. Never mid-sentence, never two on a line.
- The words still say it. A reader who can't see the emoji loses nothing.
- No other emoji, and none in commits, code, manuals or documents.

The checker enforces it with `--emoji`, or on its own when `.tubsub.toon` turns the mode on.

## Examples

**Ticket (dev).** Source: "This ticket deploys the new firewall rule. It was tested on staging and is ready to merge."

- Literal: `ตั๋วนี้เป็นการปรับใช้กฎใหม่ของไฟร์วอลล์ ซึ่งได้ทำการทดสอบในสภาพแวดล้อมทดสอบแล้ว ดังนั้นจึงพร้อมสำหรับการผสาน`
- tubsub: `ticket นี้ deploy firewall rule ตัวใหม่ test บน staging ผ่านแล้ว พร้อม merge`

**Notice (user).** Source: "We have deployed a new release that improves the login experience. Please refresh
your browser."

- Literal: `เราได้ทำการปรับใช้รุ่นใหม่ซึ่งช่วยยกระดับประสบการณ์การเข้าสู่ระบบ กรุณาฟื้นฟูหน้าเบราว์เซอร์ของท่าน`
- tubsub: `ระบบอัปเดตแล้ว เข้าสู่ระบบได้เร็วขึ้น ถ้ายังเห็นหน้าเดิมให้กดรีเฟรช`

**PR description (English).**

- Before: `This PR introduces a comprehensive refactor of the authentication module — not only improving maintainability but also enhancing security, ensuring a seamless experience.`
- tubsub: "Moves the token checks into one function. Fixes the expired-token bypass (#42)."

## Related skills

- [thai-mock-naming](../thai-mock-naming/SKILL.md), in this repo: when the text names a made-up Thai person or
  company (a demo, a manual, seed data, a screenshot), use its marker names (`ทดสอบ นามสมมุติ`), never a real-looking
  name.
- [kien-thai](https://github.com/chakrit/kien-thai): long Thai prose.
- [humanizer](https://github.com/blader/humanizer): long English prose.

## Credits

Thai rules adapted from [kien-thai](https://github.com/chakrit/kien-thai) by Chakrit Wichian. English rules
adapted from [humanizer](https://github.com/blader/humanizer) by Siqi Chen. Both are MIT licensed.
