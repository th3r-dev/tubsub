# Changelog

## 0.1.0 (2026-12-23): first release

- **tubsub:** writes and translates Thai and English work text the way Thai teams talk. Work terms stay as the team says them (`ticket`, never `ตั๋ว`; `rule`, never `กฎ`), text stays short, and people are left out of comments that already show who wrote them (`เจ้าของงาน`).
- **Glossary:** 123 terms, each with the word for developers, the word for end users and the words to avoid. A project's `.tubsub.toon` overrides them.
- **Checker:** `tubsub_check.py` flags avoided words and stock phrases as errors, and long or AI-sounding text as warnings.
- **Research tool:** `tubsub_research.py` counts how people write a term in your own text or on web pages, and saves the word you pick.
- **thai-mock-naming:** moved here from th3-skills 6.0.0. Made-up Thai people and companies that look fake on sight.
- **Install:** Claude Code plugin, Codex plugin, Gemini CLI extension, `npx skills`, AGENTS.md, and pre-commit hooks for both checkers.
- **Release:** pushing to `main` publishes the version in `plugin.json` as a GitHub release, with a zip per skill and checksums.
- **Bench:** 100% of checks pass with the skill against 85% without, over four work tasks. See `docs/bench.md`.
