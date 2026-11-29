# World Dispatch — Sunday 29 November 2026: The World in One Day

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/claymoreth/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/claymoreth/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for [make.fun news-image-20261129](https://make.fun/bounty/news-image-20261129)
($100, top 50; deadline Monday 1 December 2026 07:00 WIB).

One 1024×1024 newspaper front page summing up the day's world news in
**35 stories across 7 regions and 22 fields** (outside Indonesia), from
Mana's 29 Nov 2026 summary. Layout follows the reference newspaper Mana
sent on 29 Nov 2026 ("Friday 27 November 2026", 40 STORIES · 11 REGIONS ·
19 FIELDS): small top line ("THE WORLD ON ONE PAGE" / "35 STORIES ·
7 REGIONS · 22 FIELDS · EVERY ONE FROM SUNDAY 29 NOVEMBER 2026"), big
serif date, red italic ticker, 7 coloured region tabs, a dark
"SUNDAY IN UTC" strip (events listed with no invented times), heroes
1–3 with "WHY IT MATTERS" lines + a "THE DAY IN NUMBERS" sidebar,
cards 4–13 (2 rows × 5) with drawn scenes, a numbered fact badge on
every scene and a green OFFICIAL badge on every story, briefs 14–35 in
two columns ("ALSO ON SUNDAY 29 NOVEMBER"), a "WHERE IT HAPPENED"
world map with numbered pins 1–13, a red-outline DATE CHECK box, a
"HOW SURE" legend (OFFICIAL / REPORTED / CLAIM / SOURCES), a sources
line, and a navy footer. Built directly at 1024×1024.

This replaces the earlier World Dispatch layout (commit `58dbcb3c`,
1024×936) — that entry was superseded by Mana's order to match the
reference newspaper 100% and must not be submitted.

## Files

- `entry.png` — the rendered page, 1024×1024, 232,411 bytes,
  SHA-256 `508a4c578fe56b04ef98ad9213e4fc4237138646bb51c10c061613c466aa51b7`
- `main.py` — the entrypoint (Python standard library only): copies
  the pre-rendered `entry.png` to `/output/entry.png`. Deterministic:
  two runs write exactly the same bytes. The page itself was rendered
  by a PIL script during development; the entrypoint is a plain copier
  because the grader's pinned Python image ships no PIL and no system
  fonts, so a renderer cannot run there.
- `render.py` — the build script that draws `entry.png` with PIL
  (Liberation fonts from `/usr/share/fonts/` on the build machine only).
  Deterministic: two renders are byte-identical (verified).

## Notes

- All 35 stories appear exactly once, numbered in display order:
  heroes 1–3, cards 4–13, briefs 14–35. Map pins 1–13 match the
  featured stories they point to; nudges keep the close pairs apart
  (Riyadh/Jerusalem, Kyiv/Tbilisi, The Hague/Madrid) — verified no two
  pins are closer than 20 px.
- Sources line is honest: "Sources: Mana's 29 Nov summary · Scenes are
  drawn illustrations, not photographs." No wire agency is claimed.
- SUNDAY IN UTC lists the day's key events without invented times;
  DATE CHECK states every story happened or was first reported on
  Sunday 29 November 2026 (in any time zone).
- Verification (29 Nov 2026, before submit): render 2× byte-identical;
  copier tested from `/tmp` with a fake `MAKEFUN_BOT_DIR` (exit 0, output
  SHA matches the source); full-page + 2× zoom crops read (top line,
  date, ticker, tabs, UTC strip, all 3 heroes, both card rows, briefs,
  map, DATE CHECK, HOW SURE, footer) — all headlines, list items and
  box text legible, no badge or number on top of any scene except the
  intended number badge (top-left) and fact badge (top-right), no
  overlap. Cards 1–13 each carry a thick black box (~3 px) around the
  whole card — scene, city/tag header, headline, summary, WHY IT
  MATTERS line (heroes only), "Mana's summary" line and OFFICIAL
  badge — drawn exactly as Mana marked it on the entry with a black
  marker (29 Nov 2026 ~20:52 WIB); neighbouring cards share a box
  side so each row's edges run continuous, the sidebar and briefs
  14–35 have none. The earlier thin navy boxes hugging only the
  headline text were removed. Three small defects
  found in the first render and fixed: card 6 ("Mana's summary" +
  OFFICIAL one line lower than its row-mates) — its summary was
  shortened to 2 lines so the row aligns; badge 13 covered 1–2 stars
  of the EU flag in the Tbilisi scene — the flag was shifted right;
  map labels "ATLANTIC" and "PACIFIC OCEAN" were partly covered by
  pins 8 and 11 — both labels moved to open ocean (South Atlantic /
  South Pacific) and re-verified clear.
  Earlier defects fixed in the first render: the Kyiv
  hero summary and the Duterte card summary were truncated mid-sentence
  (2-line cap) — cap raised to 3 lines and the layout rebalanced;
  map pins 3 (Kyiv) and 1 (Riyadh) were hidden behind pins 6 and 13 —
  nudges reworked and re-verified; the DATE CHECK box had a gap between
  its intro and its items — box height now follows the intro text.
- This entry is NOT submitted yet — submission only on Mana's fresh
  GAS SUBMIT after prereview.
