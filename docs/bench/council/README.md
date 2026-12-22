# Council run: maintenance notice

The wording council from [`council.md`](../../../skills/tubsub/references/council.md), run on 2026-12-23 on the notice a
baseline agent translated without the skill ([`../runs/eval-2-maintenance-notice-en-to-th-user.without_skill.md`](../runs/eval-2-maintenance-notice-en-to-th-user.without_skill.md)).
That draft already passed the checker with 0 errors. The council's job was what the checker can't see.

Five Sonnet readers ran in parallel, with no blind review because the draft is under 600 Thai characters. Each
reader took 8 to 15 seconds.

| Reader | Edits proposed | Kept |
|---|---|---|
| Thai dev | `ข้อมูลของคุณจะไม่ได้รับผลกระทบ` reads word for word. `หากหน้าแดชบอร์ดไม่แสดงขึ้นมา` reads like a manual. `ในช่วงเวลานี้` is long | 2 of 3 |
| End user | refresh the page and then log in. Say "after logging in" before "the dashboard". The cache step can't be done from the sentence alone | 2 of 3 |
| Skimmer | lead with "can't log in" and the time. Cut `เป็นเวอร์ชันใหม่` | 1 of 3 |
| Newcomer | name the app. Gloss "dashboard". `ข้อมูล` could be misread as the cache data | 1 of 3 |
| Fact keeper | none: every fact, date and "not" survived. 9 January 2027 is a Saturday | n/a |

**Kept**

- Lead with the impact and the time, then the reason (Skimmer). This is also Thai's time-first order.
- `การอัปเดตนี้ไม่กระทบข้อมูลของคุณ` (Thai dev and Newcomer, separately). It ties "data" to the update, not to the
  cache sentence just before it.
- `ถ้าเข้าสู่ระบบแล้วหน้าแดชบอร์ดไม่ขึ้น` (End user and Thai dev). Without it, a user still on the login page thinks
  the dashboard failed.
- `กดรีเฟรช (โหลดหน้าเว็บใหม่)`. The End user's case for the gloss beat the Skimmer's case for cutting it, because
  the readers are not IT.

**Rejected**

- `[ชื่อแอป]` and `[ช่องทางช่วยเหลือ]`: the source names neither. These are open questions for whoever sends the
  notice, not edits.
- `หน้าแดชบอร์ด (หน้าแรกหลังเข้าสู่ระบบ)`: nobody confirmed that's true. The Fact keeper's rule wins.

**Result** ([`final.md`](final.md)), 280 characters against 306, checker 0 errors and 0 warnings:

```text
วันเสาร์ที่ 9 มกราคม 2570 เวลา 22:00 ถึง 23:00 น. จะเข้าสู่ระบบไม่ได้ เพราะเราจะอัปเดตระบบ

หลังอัปเดตเสร็จ กรุณากดรีเฟรช (โหลดหน้าเว็บใหม่) ถ้าเข้าสู่ระบบแล้วหน้าแดชบอร์ดไม่ขึ้น ให้ล้างแคชของเบราว์เซอร์ (ข้อมูลเว็บที่เบราว์เซอร์เก็บไว้ชั่วคราว)

การอัปเดตนี้ไม่กระทบข้อมูลของคุณ
```

What it shows: the checker found nothing in this draft, but the council found the order, the ambiguous `ข้อมูล` and
the missing "after logging in" step. It also left two questions only the sender can answer. It cost 5 subagent
calls, about 357k tokens in total, most of it each reader loading the skill and glossary.
