# Changelog

## 0.3.0 (2026-12-29): exact technical words, output language, PM report

- **Exact words:** 11 new terms (134 total) including version, upgrade, tag, image, artifact, dependency, patch, regression, edge case, breaking change, placeholder. Version is `เวอร์ชัน`, never `รุ่น`. The checker flags `รุ่น` next to a version number or commit hash, and a word the text has to explain ("here means", `ในที่นี้หมายถึง`).
- **Output language:** one language per message, English by default (also for broken or mixed English, and for open-weight models that slip into Chinese). `tubsub_check.py --lang en|th|zh` flags a paragraph that drifts into another language. See `skills/tubsub/SKILL.md` section 0 and `AGENTS.md`.
- **PM report:** a PM is a third reader. `skills/tubsub/references/pm-report.md` turns a task-level dev update into a compact status report (one line per deliverable with a state, counts that reconcile, no deploy or test detail), and `pm_report.py` flags a task count that does not match its bullets.

## 0.2.0 (2026-12-23): wording council and emoji mode

- **Council:** some text leaves the team, such as a customer notice, a release note, a manual chapter, a published translation or a glossary decision. For it, five readers review the draft: a Thai dev, an end user, a skimmer, a newcomer and a fact keeper. They review each other blind and the agent applies the edits. Claude Code gets a `wording-advisor` agent for each reader. See `skills/tubsub/references/council.md`.
- **Emoji mode:** off by default. Five markers for chat and ticket comments: ✅ done, ⚠️ watch out, ❌ failed or blocked, ❓ needs an answer, 👉 next step or ask. Turn it on by asking, or with a `modes` table in `.tubsub.toon`. The checker's `--emoji` flag enforces it.
- **Bench:** a council run on a customer notice, and a real team chat message (names mocked) translated three ways. See `docs/bench.md`.
- **Public text:** client project names are out of the SRS.

## 0.1.0 (2026-12-23): first release

- **tubsub:** writes and translates Thai and English work text the way Thai teams talk. Work terms stay as the team says them (`ticket`, never `ตั๋ว`; `rule`, never `กฎ`), text stays short, and people are left out of comments that already show who wrote them (`เจ้าของงาน`).
- **Glossary:** 123 terms, each with the word for developers, the word for end users and the words to avoid. A project's `.tubsub.toon` overrides them.
- **Checker:** `tubsub_check.py` flags avoided words and stock phrases as errors, and long or AI-sounding text as warnings.
- **Research tool:** `tubsub_research.py` counts how people write a term in your own text or on web pages, and saves the word you pick.
- **thai-mock-naming:** moved here from th3-skills 6.0.0. Made-up Thai people and companies that look fake on sight.
- **Install:** Claude Code plugin, Codex plugin, Gemini CLI extension, `npx skills`, AGENTS.md, and pre-commit hooks for both checkers.
- **Release:** pushing to `main` publishes the version in `plugin.json` as a GitHub release, with a zip per skill and checksums.
- **Bench:** 100% of checks pass with the skill against 85% without, over four work tasks. See `docs/bench.md`.
