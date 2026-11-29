# World Dispatch — Sunday 29 November 2026: The World in One Day

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/claymoreth/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/claymoreth/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for [make.fun news-image-20261129](https://make.fun/bounty/news-image-20261129)
($100, top 50; deadline Monday 1 December 2026 07:00 WIB).

One 1024×936 newspaper front page summing up the day's world news in
**35 stories across 7 regions** (outside Indonesia), from Mana's 29 Nov 2026
summary. Layout follows the World Dispatch entry of 28 November 2026
(submitted, round 3, commit `fa1f4866`): masthead + navy ticker, a 4×3 grid
of featured cards with drawn scenes, three numbered story lists (13–20,
21–27, 28–35), a GLOBAL SNAPSHOT world map, a STORY LOCATOR map with
numbered pins, THE DAY IN UTC / DATE CHECK / EARLIER EVENTS boxes, and a
navy sources strip. Built directly at 1024×936 so the 1024×1024 gate
passes (the 28 Nov lesson: a 1312×1199 page failed the gate).

## Files

- `entry.png` — the rendered page, 1024×936, 156,603 bytes,
  SHA-256 `94dbbf8dc30134546e7f98922f6ac49a491ad52702514ff80a4d4a4c00853cd8`
- `main.py` — the entrypoint (Python standard library only): copies
  the pre-rendered `entry.png` to `/output/entry.png`. Deterministic:
  two runs write exactly the same bytes. The page itself was rendered
  by a PIL script during development; the entrypoint is a plain copier
  because the grader's pinned Python image ships no PIL and no system
  fonts, so a renderer cannot run there.
- `render.py` — the build script that draws `entry.png` with PIL
  (DejaVu fonts from `/usr/share/fonts/` on the build machine only).
  Deterministic: two renders are byte-identical (verified).

## Notes

- All 35 stories appear exactly once, numbered in display order:
  featured 1–12, then lists 13–20, 21–27, 28–35. Map pins 1–12 match
  the featured stories they point to; the snapshot map carries one red
  dot per story (35).
- Sources line is honest: "Sources: Mana's 29 Nov summary · Scenes are
  drawn illustrations, not photographs." No wire agency is claimed.
- THE DAY IN UTC lists the day's key events without invented times;
  EARLIER EVENTS describes ongoing context only, with no invented dates.
- Verification (29 Nov 2026, before submit): render 2× byte-identical;
  copier tested from `/tmp` with a fake `MAKEFUN_BOT_DIR` (exit 0, output
  SHA matches the source); full-page + 2× zoom crops read (masthead,
  all 3 card rows, lists, footer maps) — all headlines, list items and
  box text legible, no badge or number on top of any scene, no overlap.
  Two defects found in the first render and fixed: 7 list items wrapped
  to a second line that the divider crossed (and row 35's second line
  was clipped at the box edge) — all 7 shortened to one line, verified
  single-line by measurement; the "CLOSED" sign on the bank card was
  wider than its white box — box widened, font reduced.
- This entry is NOT submitted yet — submission only on Mana's fresh
  GAS SUBMIT after prereview.
