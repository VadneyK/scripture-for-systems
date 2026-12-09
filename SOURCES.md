# Sources: where each file came from, what was removed, how it was checked

Nothing was written new where a cleaned version already existed. The author had already published two small
MIT projects from the same private setup. This folder gathers the parts that carry the scripture-grounded
rules and adds the pages that explain them.

| File | Source | Changed here |
|---|---|---|
| `principles/principles.md` | https://github.com/open-scripture-systems/truth-in-love | unchanged |
| `prompts/check-draft.md`, `prompts/money-pause.md` | https://github.com/open-scripture-systems/truth-in-love | unchanged |
| `checks/heart_check.py`, `checks/reader_check.py`, `checks/test_checks.py` | https://github.com/open-scripture-systems/truth-in-love (`scripts/`) | one path in a comment |
| `hooks/ship_guard.py` | https://github.com/VadneyK/steward-hub (`hooks/ship-guard.py`) | unchanged |
| `coordination/lock.py` | https://github.com/VadneyK/steward-hub (`tools/lock.py`) | unchanged |
| `coordination/STEWARDSHIP-RULES.md` | https://github.com/VadneyK/steward-hub (`template/docs/RULES.md`) | unchanged; it names other files of that kit |
| `scripts/leak_scan.py` | https://github.com/VadneyK/steward-hub (`scripts/leak_scan.py`) | adapted to this folder |
| `hooks/send_gate.py`, `hooks/test_hooks.py` | the author's private send gate | rewritten as a standalone file: the yes, the promise check, the send window, banned characters. Names, accounts, dates and the stories behind each check removed. |
| `README.md`, `RULES.md`, `AT-WORK.md` | the author's private standing rules, his table of scriptural boundaries and his work standard | written new for this folder, generalised |

`reader_check.py` follows the US Plain Writing Act guidance as packaged in surendranb/writing-skills (MIT).
Scripture references point to the Berean Standard Bible (public domain). No Bible text is included.

## What was removed

- Names of people, and what was said to or by them.
- The employer, its products, customers and coworkers.
- The church, its leaders, its statement of faith and its internal tools.
- Email addresses, account names, machine names, folder paths and dates of incidents.
- His own facts (career record, amounts, giving) and his voice profile.
- The incident behind each rule. Only the rule, the passage and the mechanism remain.

## Licences

| Files | Licence | Why |
|---|---|---|
| `README.md`, `RULES.md`, `AT-WORK.md`, `SOURCES.md` | CC BY 4.0 (`LICENSE-CC-BY-4.0`) | Prose written for this folder. CC BY is the usual choice for text: reuse and adapt with credit. |
| `checks/`, `hooks/`, `coordination/lock.py`, `scripts/`, `Makefile` | MIT (`LICENSE`) | Code. Creative Commons advises against its licences for software. |
| `principles/`, `prompts/`, `coordination/STEWARDSHIP-RULES.md` | MIT (`LICENSE`) | Copied unchanged from the two MIT projects above, so they keep that licence. |

Copyright in all of it is the author's, named in `LICENSE`.

## How it was checked

`make check` runs the tests and `scripts/leak_scan.py`: secret patterns, email addresses, phone-number
shapes, home-folder paths, em and en dashes, and a private denylist of names kept outside this folder. The
scan can only find what it is told to look for. Read the folder once yourself before sharing it.

## Verse table

The passage chosen for each rule in `RULES.md` is **proposed**. The author has not yet confirmed the
pairings.
