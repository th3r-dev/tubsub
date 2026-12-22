# Bench

Five tests, all run on 2026-12-23 with Claude Sonnet as the writer. A "with skill" run read `skills/tubsub/SKILL.md`
first. A baseline run was told not to read any skill. Every output is in [`bench/`](bench/).

## 1. Four work tasks (skill-creator method)

Same prompt, with and without the skill, one run each. Each run is graded by `skills/tubsub/evals/grade.py`: the
checker's error and warning counts, plus 3 to 5 fact and wording assertions per task. The totals come from
skill-creator's `aggregate_benchmark`.

| Task | With skill | Without | What the baseline missed |
|---|---|---|---|
| Ticket, English to Thai (dev) | 7/7 | 5/7 | wrote `กฎ` for rule 4 times |
| Maintenance notice, English to Thai (end users) | 7/7 | 6/7 | longer than 300 characters (it explained cache and refresh in brackets) |
| Stiff Thai paragraph, rewrite | 6/6 | 5/6 | not under 60% of the source length |
| PR description, English | 6/6 | 6/6 | nothing |
| **Pass rate** | **100%** | **85%** | **+15 points** |

Cost: the skill added 5.1 s and about 6,400 tokens per run ([`benchmark.md`](bench/benchmark.md)).

The ticket is the clearest case:

| Without skill | With skill |
|---|---|
| `แก้กฎให้อนุญาตช่วง IP ของ gateway` | `แก้ rule ให้ allow IP range ของ gateway` |

## 2. 1,000 random dictionary words

An agent that never saw the glossary wrote 184 work terms, each with its stiff dictionary Thai (`webhook` as
`ตะขอเว็บ`, `hash` as `เนื้อสับ`). A seeded script (`random.seed(7)`) then filled 158 slots in a 1,037-word Thai
status report with those words ([`bench/dict-1000/`](bench/dict-1000/)).

| Measure | Result |
|---|---|
| Checker recall, glossary before this test (77 terms) | **35/158 slots, 22%.** This is the independent number |
| Checker recall after adding 44 vetted misses (122 terms) | 111/158, 70%. Fitted to this set, so not independent |
| Dictionary forms left after "rewrite for the dev team", with skill | 0 of 102 |
| Same, without skill | 1 of 102 (`ชุดข้อมูล`, which is normal Thai) |

What this shows:

- A word list catches only the terms it holds. The long tail (`กุญแจต่างด้าว` for foreign key) needs the skill's
  rule, "would a Thai developer say this aloud at stand-up?", not more rows.
- When the prompt already says "use the words the team says", the skill adds nothing here. The gap shows when the agent
  translates from English and picks the words itself, as in test 1 and test 3 below.
- Dictionary forms that are normal Thai (`ธุรกรรม`, `ชุดข้อมูล`, `การผลิต`, `บัญชีขาว`) were not added. Flagging them
  would be false alarms.
- The random fill makes some sentences meaningless ("ระบบพยายาม framework"). Both rewriting agents said so. The test
  counts words, not meaning.

## 3. A 4-page paper: malicious URL detection with machine learning

A methods and evaluation-protocol paper with no experimental results. Its only number is a worked base-rate example,
labelled as assumed.

| Version | Length | Checker |
|---|---|---|
| [English, with skill](bench/paper/en_with_skill.md) | 2,152 words before references | 0 errors, 0 warnings |
| [Thai, with skill](bench/paper/th_with_skill.md) | 6,970 Thai characters | 0 errors, 0 warnings |
| [Thai, without skill](bench/paper/th_without_skill.md) | 7,013 Thai characters | 15 errors (`คุณลักษณะ` for feature 13 times, `ระเบียน`, `กฎ`), 6 long paragraphs |

`คุณลักษณะ` is the usual word for an ML feature in formal Thai papers. Whether the skill should flag it in academic
writing is the owner's call. A project can allow it with a `.tubsub.toon` row.

The references were written from memory by the agents. They match real papers, but nobody checked them online.

## 4. Wording council

The five-reader council run on the baseline notice from test 1, which already had 0 checker errors. It found
the order, an ambiguous `ข้อมูล` and a missing "after logging in" step. See [`bench/council/`](bench/council/).

## 5. A real team chat message

A message a Thai dev wrote, mocked, translated back from English three ways. Emoji mode was the only run that kept
the human's `✅` and `⚠️` section heads. The checker passes the human message with 0 errors. See
[`bench/chat-message/`](bench/chat-message/).

## Rerun

```bash
uv run --no-project python skills/tubsub/evals/grade.py skills/tubsub-workspace/iteration-1
uv run --no-project python skills/tubsub/evals/dict_recall.py docs/bench/dict-1000 docs/bench/dict-1000/rewrite_with_skill.md docs/bench/dict-1000/rewrite_without_skill.md
```

The writing runs need an agent: follow skill-creator's "Running and evaluating test cases" with the prompts in
`skills/tubsub/evals/evals.json`. Put each run in `iteration-N/eval-<id>-<name>/<config>/run-1/outputs/output.md`.

## Limits

- One run per task, so there is no variance yet. skill-creator recommends 3.
- The grader is mine, written alongside the skill, so it measures what I thought mattered. A Thai native has not
  reviewed the outputs or the glossary.
- Baseline agents ran in an environment where kien-thai and humanizer are installed. They were told not to load
  them.
