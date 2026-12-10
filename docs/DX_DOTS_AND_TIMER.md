# DX dots and timer evidence — 9 December 2026

This investigation supports removing our arbitrary default 180-second cutoff. It does **not** establish the complete commercial maze-change or bonus formula. No timer-extension or new scoring rule was guessed.

## Sources and observations

- [Manufacturer's CHOMPionship Deluxe manual, Rev. 1 May 2022, printed page 14](https://ftp.bandainamco-am.com/Ecommerce/Site/Content/PDFs/Pac-Man%20Battle%20Royale%20Chompionship%20DX%20Manual_5_12_revise_Edit.pdf): the shown Deluxe 8-Player settings include Lives to Start 3 and Bonus Life at 10,000. No match-duration setting appears on this page. Absence from that page alone does not prove that no other firmware/configuration has a limit.
- [Released eight-station DX footage, Harold Zheng](https://www.youtube.com/watch?v=qcO9tzgsdjo): one orange human station plays across the approximately five-minute recording, with score/life indicators and no visible shared match countdown. Retained ending observations show a separate CONTINUE countdown, 6 at 5:11 and 2 at 5:15, followed by the title/logo. This is a post-death continue offer, not evidence of an extendable match timer.
- Fresh browser inspection of that footage around **1:05, 1:08–1:10 and 1:15** shows a second transition (B to C). Orange reads approximately 10,380 both before and during the transition, then approximately 10,530 after play resumes. A cyan **3000** popup appears near the cyan actor; orange is not given an all-survivor bonus. Small white dots remain visible in left/right regions shortly before the transition. The exact pickup/threshold/trigger is not isolated. Thus the transition itself must not be treated as proof that the last ordinary dot was eaten.
- The independently retained **5:02–5:04 C-to-D** sequence shows another 3000 popup, this time orange, plus maze compression/expansion, refill and actors remaining in the field. See `audits/revision16_reference.md`. Two observed 3000 awards do not determine their recipient condition, stage dependence or every transition's award.
- [Haid3rs DX footage](https://www.youtube.com/watch?v=43DcDXxEgzk), retained 9:24–9:35 observations, independently supports a roughly ten-second final-life continue window. Actual paid continuation was not observed.
- [Arcade Heroes' March 2022 footage description](https://www.youtube.com/watch?v=CU0WTUkJVW8) explicitly describes scoring until lives run out. This is **near-production** software and only corroboration, not independent released-DX proof.

The research tab was closed. No reference video was downloaded or bundled. Cabinet software revision and operator settings in the videos remain unknown.

## Implemented correction

New profiles and the packaged two-keyboard preset now use life survival (`match_seconds=0`). The lobby describes surviving on lives; the existing in-game and spectator views already display LIFE SURVIVAL. Losing the final human life still gives the existing continue offer, and play ends when no living human or active offer remains. There is no match countdown to extend in this default mode.

Explicit saved operator time limits are preserved. F11 → Time limit → 0 saves survival for an older profile; `--untimed` overrides a saved time limit for that launch. Positive limits remain an explicitly custom score-attack option, and clearing a maze does not add time in that option. The user's live game was not interrupted or silently modified.

## Not resolved or changed

The existing `not dots` transition trigger and **500 to every living actor** are still adaptation rules, not DX-verified rules. The latter is contradicted as a general description of the observed first transition. They were **not** replaced with an invented last-dot, all-player, stage-scaled or time-extension rule. Exact clear-trigger and bonus attribution require clearer continuous evidence or a rule specification. This task is only partially fulfilled; do not call it an exact DX match.

Tests validate our corrected default, existing timed option, progression and continue behavior; they cannot verify undocumented commercial rules.

Local verification: the 430-test Windows integration run passed 428 checks; two historical timed-mode fixtures were then given explicit positive limits and both passed (19.305s), preserving their original assertions. All 430 checks have passed across those runs. Focused default/lobby/continue/cabinet coverage also passed. No physical-controller or commercial-rule certification is implied.
