# Report to a PM

A PM tracks deliverables and dates, decides what is next, and reports upward. They do not run a deploy or
read a test count. From a dev update they need two things: what moved since last time, and anything that
needs a decision. A dev report answers neither directly, so the PM asks.

## The bug this fixes

```
2. ย้าย Server เสร็จแล้ว 17 งาน
• Server PROD และ UAT พร้อมแล้ว และ UAT ใช้งานได้แล้ว
• ติดตั้ง web-api และ web-app บน PROD ใหม่แล้ว เปิดหน้า login ได้
• ปุ่ม deploy บน PROD ใหม่ใช้ได้แล้ว และ rollback web-api ผ่าน
• เครื่องมือดูแลข้อมูลและ backup test ผ่าน 126 ข้อ ลอง restore ได้ครบ 255 ตาราง
• Cutover วันเสาร์ 9 ม.ค. downtime 1 ชั่วโมง
```

The PM reads "17 งาน", counts 5 bullets, and asks `เสร็จแล้ว 17 งาน แต่ bullet มี 5 ข้อ อันนี้คือยังไงนะครับ`.
The bullets are dev steps, not the 17 tasks, and `backup test 126 ข้อ`, `restore 255 ตาราง`, `rollback` are
detail the PM cannot act on. Every line invites a question.

## The transform

Turn each group of dev tasks into one line the PM already tracks.

1. **Group by deliverable, not by task or by person.** A system, a feature, a milestone, one line each. Drop
   the task count and the names; the update already shows who sent it.
2. **State first.** Start the line with where it stands:
   - `เสร็จแล้ว`: done and usable
   - `NN% เหลือ <what is left>`: in progress; name the work that remains, not the work that is done
   - `รอ <blocker>` or `ยังไม่เริ่ม`: blocked or not started
3. **Keep only facts the PM uses:** a go-live date, downtime, a number they report upward (`ปิดได้ 60 เรื่อง`).
   Drop deploy, rollback, backup, restore, UAT and test counts. That detail stays in the dev report.
4. **Every count reconciles.** If the line says `17 งาน`, the PM expects to see 17. Show the 17, or write the
   outcome instead (`ย้ายระบบขึ้น server ใหม่เสร็จ`). A count that does not match what follows is the main
   reason a PM asks back.
5. **Only the change** since the last report. Not the whole backlog.
6. **A decision or a risk** the PM must act on goes on its own short line.

## The example, rewritten for a PM

```
อัปเดต 9 ม.ค.
- แก้ปัญหาหลังเปิดใช้งาน: ปิดได้แล้วกว่า 60 เรื่อง
- ย้ายระบบขึ้น server ใหม่: เสร็จแล้ว ใช้งานได้ทั้ง PROD และ UAT
- go-live เสาร์ 9 ม.ค. ระบบปิด 1 ชม.
```

The shape the PM asked for, when work is still open:

```
- ระบบ A: เสร็จแล้ว
- งาน B: 90% เหลือทดสอบกับข้อมูลจริง
- งาน C: รอลูกค้ายืนยัน scope
```

## Check it

`pm_report.py` flags the count bug mechanically: a line that claims a number of tasks (`17 งาน`, `8 ข้อ`,
`5 tasks`) directly above a bullet list of a different size.

```bash
uv run --no-project python <this skill>/scripts/pm_report.py draft.md
echo "เสร็จแล้ว 17 งาน" | uv run --no-project python <this skill>/scripts/pm_report.py -
```

The wording still follows the main rules: look up each term in [`glossary.toon`](glossary.toon), say less, and
run [`tubsub_check.py`](../scripts/tubsub_check.py) on the draft.

## Checklist

- [ ] One line per deliverable the PM tracks, not per dev task.
- [ ] Each line starts with a state: done, `NN% เหลือ ...`, or waiting.
- [ ] No deploy, rollback, backup, restore or test count.
- [ ] Every number reconciles with what the reader can see.
- [ ] Only what changed since last time, plus any decision the PM must make.
