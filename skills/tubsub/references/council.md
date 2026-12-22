# Wording council

Five readers attack a draft from opposed angles, review each other blind, and the chairman (you) turns that into
edits. The method is the th3-skills SRS council (after Karpathy's LLM Council): one model, five lenses. Here every
lens is a reader of the text, because a wording problem is always one reader stumbling where another doesn't.

## When to convene

Use it for text that leaves the team or is hard to take back. Skip it for chat replies and internal tickets, because
the checker is enough there.

- A customer notice, a release note, a manual chapter, an email to a client.
- A translation that will be published.
- A glossary decision that changes how the whole team writes a term (`.tubsub.toon`).

## The five readers

The lenses pull against each other: the Thai dev against the end user, the skimmer against the fact keeper, and
the newcomer between them.

| Reader | Reads the draft as | Flags |
|---|---|---|
| **Thai dev** | a developer on the team, at stand-up speed | dictionary Thai for work terms (`ตั๋ว`, `กฎ`, `ปรับใช้`), a term that switches form, stiff calques |
| **End user** | someone who is not IT, with the screen open | jargon they can't act on, a step that isn't one action, words that differ from the screen |
| **Skimmer** | a busy reader with ten seconds | the ask that isn't first, sentences that say nothing, what to cut. Proposes the shortest version |
| **Newcomer** | someone new, with no context | undefined terms, insider shorthand, "who is that" (`เจ้าของงาน`), dates or links that only make sense inside |
| **Fact keeper** | the source, held side by side | a number, name, date, "not" or failure that was lost or changed, a claim the source doesn't make |

For a text in English only, the Thai dev reads it as a Thai developer reading English. Easy words beat idioms.

## Step A: convene (parallel)

Spawn five subagents in one turn. On Claude Code use the plugin's `wording-advisor` agent. Elsewhere, use any agent
on a mid tier. Every brief shares the same prefix so the prompt cache holds:

```
You are one reader on a wording council. Your lens: <READER>: <row above>.
Stay in your lens; another reader covers each other angle.
The tubsub rules are in <skill dir>/SKILL.md and the terms in <skill dir>/references/glossary.toon.

<the draft>
<the source, if it is a translation or a rewrite>

Write 100-250 words. Quote the exact words you mean. No preamble.
End with at most three edits, each one line: "<old words>" -> "<new words>".
Done = every edit quotes words that are in the draft.
```

## Step B: blind peer review (parallel, skip for short text)

For a draft over about 150 words or 600 Thai characters, shuffle the five responses, label them A-E, and spawn five
reviewers (one tier lower is fine):

```
Five anonymous readers reviewed this draft. <draft> <A..E>
Under 150 words:
1. Which edit would help the real reader most, and why?
2. Which edit would make the text worse?
3. What did all five miss?
Done = all three answered, each citing a letter or quoting the draft.
```

## Step C: chairman (inline)

Un-blind the letters, read everything, and decide. One reader with the stronger reason beats four who agree.
Then apply:

1. Edit the draft. The Fact keeper's findings are not optional: a lost number or "not" is always fixed.
2. Run the checker on the result and fix every error.
3. Report to the user in plain words: the edits made, the ones rejected and why, and any word worth learning (the
   reader who flagged it says why it matters).

For a glossary decision, the five readers judge the candidate words (with `tubsub_research.py term` counts as
evidence) instead of a draft, and the chairman saves the pick with `tubsub_research.py add`.

## Rules

- The council doesn't ask the user anything. Its verdict is the decision. List what it decided in the report.
- No subagents (or no parallel runs): write the five readings one after another, each before reading the next, and
  skip Step B. Say so in the report.
- Cost: 5 to 10 subagent calls. Convene it for text worth that, not for every sentence.
