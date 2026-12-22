# SRS: tubsub

## 1. Purpose

Agents writing Thai pick dictionary words for work terms. A ticket becomes `ตั๋ว`,
a rule becomes `กฎ`, deploy becomes `ปรับใช้`. They also write too much, in both languages. Thai readers stumble on
the words and skim past the length. tubsub is one skill, usable by any coding agent, that writes Thai and English
the way Thai teams talk. It keeps work terms as the team says them (ทับศัพท์), uses short sentences and says only
what the reader needs. The open question is whether a short skill plus a glossary measurably changes an agent's output.

## 2. Scope

- In scope: one skill (`skills/tubsub/`), a base glossary, a project glossary override, a checker script, install
  manifests for Claude Code, Codex, Gemini CLI, `npx skills` and AGENTS.md readers, and a with/without-skill bench.
- Out of scope: other languages, a Thai-native model route (kien-thai owns it), a UI, publishing to any
  marketplace (that needs a public GitHub repo, which the owner decides).

## 3. Background / Prior Art

- kien-thai (Chakrit Wichian, MIT; owner's fork `th3r-dev/kien-thai`): seven Thai frames, the four-bucket
  ทับศัพท์ guide, a forbidden-phrase list. Its commit 473a88c already fixed ticket → `ตั๋ว` by hand.
- humanizer (Siqi Chen, MIT): English AI-tell list, used here in a short form.
- A client workbench CLAUDE.md: the three mistakes seen most often in practice: work terms forced into Thai script or
  Thai words, forbidden phrases, periods mid-paragraph. It also shows a project term override
  (`ผู้ประกอบอุตสาหกรรม`, never `ผู้ประกอบการ`).
- A client manual WRITING.md: on-screen words verbatim, end-user register, one action per step.
- Packaging follows ponytail's multi-agent layout: `.claude-plugin`, `.codex-plugin`, `.agents/plugins`,
  `gemini-extension.json`, `skills/<name>/SKILL.md`, `AGENTS.md`.

## 4. Functional Requirements

- FR-1: The checker shall report every glossary `avoid` word found in prose, with the word to use, and skip text
  in code spans, code blocks, URLs and the row's `allow` words.
- FR-2: The checker shall report every Thai forbidden phrase found in prose.
- FR-3: The checker shall warn on a Thai period mid-paragraph, a Thai paragraph over 350 characters, an English
  sentence over 28 words, an em dash, and an English AI-tell word.
- FR-4: The checker shall load `.tubsub.toon` from the working directory, or `--glossary <file>`, and a row there
  shall replace the base row with the same `en`.
- FR-5: The checker shall exit 1 when it finds an error, 0 otherwise; `--strict` makes warnings fail too.
- FR-6: `--selftest` shall run the checker's own cases and exit 0 only if all pass.
- FR-7: Every manifest shall carry the same name and version; `scripts/release.py check` shall fail otherwise.
- FR-8: The skill shall be installable from its `skills/tubsub/SKILL.md` path alone (no plugin needed).

## 5. Non-Functional Requirements

- Stdlib-only Python, 3.8 to 3.13, run through uv.
- SKILL.md under 200 lines, so it costs little context when it loads.

## 6. Assumptions

- Name `tubsub` (from ทับศัพท์): short, says the main fix, no collision found on the skill marketplaces checked.
  The owner asked for a "localizer"; renaming is one find-and-replace before the first publish.
- Separate repo `~/Desktop/Project/tubsub`, not in th3-skills, as asked. Local only: no GitHub repo, no push.
- Glossary in TOON (owner's rule for new data files). Bench files stay JSON because skill-creator's scripts read JSON.
- Council (plans step 2.2): run inline by the builder, not as ten subagents, to save tokens (agent-kit cost).
- No ticket: no tracker for a repo that has no remote yet. Branch `feat/tubsub-skill` off `dev`.
- The glossary is a starting list written by the builder. A Thai native has to review it before release.

## 7. Success Criteria

- Selftest and manifest check pass on Python 3.8 and 3.13.
- On the bench, with-skill outputs have fewer checker errors than without-skill outputs, summed over all evals,
  and pass more assertions. If they don't, the skill has not proven itself.

## 8. Council Review

- Contrarian: a word list can't know context (`ตั๋ว` for a flight is right). Accepted: `allow` column and warnings
  phrased as suggestions.
- First principles: the job is to say less, in the reader's words. The glossary is a tool for that, not the
  skill itself. Accepted: SKILL.md opens with "say less", then words.
- Expansionist: support every agent host. Rejected beyond five: Cursor/Windsurf/Cline read AGENTS.md already.
- Outsider: an end user doesn't say "ticket" either. Accepted: the glossary has `dev` and `user` columns.
- Executor: the bench is the proof. The checker doubles as the grader, so scores don't rest on taste alone.
- Verdict: build it as specified. First move: the checker and its selftest.
