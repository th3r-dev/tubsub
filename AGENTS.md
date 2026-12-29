# tubsub

When you write or translate Thai or English text that a person will read (tickets, PRs, commits, release notes,
manuals, UI strings, notices, chat), follow `skills/tubsub/SKILL.md`. Read it before writing. It is short.

The rules in brief:

- Say less. Put the result first, one idea per sentence, and keep every number, name and "not".
- Work terms stay as a Thai team says them. Look them up in `skills/tubsub/references/glossary.toon`:
  `ticket`, never `ตั๋ว`. `rule`, never `กฎ`. `deploy`, never `ปรับใช้`.
- Name the exact thing: `1.4.2` is a version (`เวอร์ชัน`, never `รุ่น`), `c3e2c87` is a commit. If a word needs
  "X here means Y", write Y.
- If the project has a `.tubsub.toon`, read it first. Its terms win.
- Check a draft with `uv run --no-project python skills/tubsub/scripts/tubsub_check.py <file>` (stdlib, Python 3.8+).
