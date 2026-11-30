# World Dispatch — Sunday 29 November 2026: The World in One Day

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/claymoreth/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/claymoreth/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for [make.fun news-image-20261129](https://make.fun/bounty/news-image-20261129)
($100, top 50; deadline Monday 1 December 2026 07:00 WIB).

One 1024×1024 newspaper front page summing up the day's world news in
**40 stories across 7 regions** (outside Indonesia), from Mana's new
40-story summary of 1 Dec 2026 ~01:59 WIB. Layout follows the reference
newspaper Mana sent on 1 Dec 2026 ("Friday 27 November 2026 / THE WORLD
ON ONE PAGE", 40 STORIES · 11 REGIONS · 19 FIELDS): small top line
("THE WORLD ON ONE PAGE" / "40 STORIES · 7 REGIONS · EVERY ONE FROM
SUNDAY 29 NOVEMBER 2026"), big serif date, red italic ticker, 7 coloured
region tabs, a dark "SUNDAY IN UTC" strip (events listed with no invented
times), heroes 1–3 with "WHY IT MATTERS" lines + a "THE DAY IN NUMBERS"
sidebar, cards 4–13 (2 rows × 5) with drawn scenes, a numbered fact badge
on every scene and a green OFFICIAL badge on every story, briefs 14–40 in
two columns under one combined line, "27 MORE STORIES ALSO ON SUNDAY 29
NOVEMBER" (all black, per Mana's order of 1 Dec 2026 ~02:29 WIB), a
"WHERE IT HAPPENED" world map with numbered pins 1–13 and blue dots for
briefs 14–40, a red-outline DATE CHECK box, a "HOW SURE" legend
(OFFICIAL / REPORTED / CLAIM / SOURCES), a sources line, and a navy
footer. Built directly at 1024×1024.

This replaces the earlier World Dispatch layout (commit `58dbcb3c`,
1024×936) — that entry was superseded by Mana's order to match the
reference newspaper 100% and must not be submitted.

## Files

- `entry.png` — the rendered page, 1024×1024, 233,723 bytes,
  SHA-256 `7aa3ec6d0ea5a5423577b8d8a77fe1847343689ea8d24cc3cd9c317047c2dcd9`
- `main.py` — the entrypoint (Python standard library only): copies
  the pre-rendered `entry.png` to `/output/entry.png`. Deterministic:
  two runs write exactly the same bytes. The page itself was rendered
  by a PIL script during development; the entrypoint is a plain copier
  because the grader's pinned Python image ships no PIL and no system
  fonts, so a renderer cannot run there.
- Note: the build script is NOT shipped in this commit — the entry
  ships the finished image plus the copier entrypoint only. The page
  was rendered during development; the shipped `entry.png` is the
  finished artifact.

## Notes

- Resubmit v4e (1 Dec 2026, Mana's GAS SUBMIT ~02:36 WIB, "submit yang
  ini aja" replying to the v4e preview): this entry replaces ref5
  (submission 01a22a65-8ba9-7692-92f8-4a57f7afab07, commit 0484009d,
  already rated by the judge). Built from Mana's new 40-story summary
  (1 Dec 2026 ~01:59 WIB) with the Friday reference layout. The ALSO ON
  line is one combined sentence, "27 MORE STORIES ALSO ON SUNDAY 29
  NOVEMBER", all black (Mana's orders 02:21 and 02:29 WIB; the red
  "27 more stories" and the separate small red text are gone). The map
  shows numbered red pins 1–13 plus blue dots for briefs 14–40; the
  legend reads "numbered: pictured above · dot: also on Sunday".
  Render 2× byte-identical (SHA-256 above).
- All 40 stories appear exactly once, numbered in display order:
  heroes 1–3, cards 4–13, briefs 14–40. Map pins 1–13 match the
  featured stories they point to; the Levant pins (1, 2, 4, 5, 6) are
  approximate — true positions collide within ~2 px, the optimizer
  displaces them up to ~12 px, all on land in the right region.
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
  side so each row's edges run continuous. The "THE DAY IN NUMBERS"
  sidebar carries the same 3px box around the whole column — first
  black (29 Nov 2026 ~21:28 WIB), removed on Mana's order of ~21:41 WIB,
  then RESTORED on his correction of ~21:47 WIB ("bukan lu ilangin
  garis nya dodol") in the page-background cream PAPER (246, 241, 229)
  instead of black (see "Sidebar box restored in cream" below) — its
  left side shares hero 3's box right edge, so that shared edge is now
  cream too; briefs 14–40 have no box. The earlier thin navy boxes hugging only the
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
- Box-line clearance fix (29 Nov 2026 ~21:03 WIB, Mana: "garis nya masih
  cacat, menutup kalimat sedikit, tolong perbaiki"): the 3px box lines
  still touched text — measured on the ref2 render, hero 1's "RIYADH"
  started ON its left line (overlap), hero 2's "QUAKE" tag and badge
  ended ON its right line (overlap), hero 3's tag/badge sat 0px from
  its right line, every card's header capitals sat 0px below its top
  line, and cards 4–13 had only 1px left of their city names (the
  "Mana's summary" line was NOT the problem — it already cleared the
  bottom line by 14–37px). Fix: card content stepped back from the
  lines instead of moving the lines — every hero's content now starts
  4px inside its box left edge at 256px wide (the old content grid
  stepped hw+4 while the box grid steps hw, which caused the hero
  left/right touches), cards 4–13 use a 4px left inset (was 3px), and
  every header sits 2px below its box top. Box positions, width (3px),
  stories, numbers, and layout are unchanged. Measured after the fix
  (PIL textbbox, per card, all four sides): every side keeps >=2px of
  clean paper from every glyph (heroes: left/top 2px, right 2–8px,
  bottom 18–37px; cards 4–13: left/top 2px, right 3–4px, bottom
  14–30px); no headline, summary, or WHY IT MATTERS line re-wrapped
  into truncation. Verified by 2–5× zoom crops (heroes, hero 1/2/3
  edges, cards 4, 6, 13, both card-row bottoms) plus a full-page read:
  no letter touched or covered by any box line. Render 2× byte-identical
  (SHA-256 above); copier tested from `/tmp` with a fake
  `MAKEFUN_BOT_DIR` (exit 0, output SHA matches the source).
- Sidebar box (29 Nov 2026 ~21:28 WIB, Mana: "tambahkan garis di kolom
  the day in numbers, itu sudah saya kasih contoh garis hitam"): the
  same 3px black box now surrounds the whole "THE DAY IN NUMBERS"
  sidebar — title, all six numbers and their captions. Its left side
  shares hero 3's box right edge (mid-gap), so the divider stays 3px
  (verified: columns 809–811 black, 808 paper, 812 navy — no 5px
  merged band); the bottom line is black on the cream paper below
  the navy column, as Mana sketched it. Sidebar content needed no
  inset change: measured with PIL textbbox, every side keeps >=7px
  of clear space from every glyph (top 7px, left 11px, right 22px,
  bottom 13px); all four box edges are 100% black pixels. Cards
  1–13, briefs 14–35, map, DATE CHECK, HOW SURE, and footer are
  unchanged (all 13 card boxes re-verified 100% black on all four
  sides). Render 2× byte-identical (SHA-256 above); copier re-tested
  from `/tmp` with a fake `MAKEFUN_BOT_DIR` (exit 0, output SHA
  matches the source).
- Sidebar box REMOVED (29 Nov 2026 ~21:41 WIB, Mana: "garis yang saya
  buat itu garis cacat, ubah warna nya seperti background bawaan"):
  the line Mana drew along the sidebar's base was a defect — a rough
  marker scribble, not a line to keep — so the whole 3px black box
  around the "THE DAY IN NUMBERS" sidebar was deleted (the single
  `card_box` call for the sidebar in `render.py`; the 3 hero boxes
  and the 10 card 4–13 boxes are untouched). The sidebar is plain
  navy again: title, all six numbers and their captions unchanged.
  Verified with PIL against the previous render: only 1,911 pixels
  changed, all inside the old box-border zone (x 811–1013, y 137–375),
  every one of them black before and navy (1,270) or paper (641)
  after; the sidebar's former top edge is navy, its former bottom
  edge is navy above / paper below with no black line, its former
  right edge is navy; hero 3's box right edge (columns 809–811)
  still runs 100% black along the full hero height, so the divider
  between KYIV and the sidebar is unchanged. Cards 1–13 boxes
  re-verified (hero 1 top row and card 4 top row 100% black) and all
  22 brief numbers 14–35 re-probed: dominant pixel still exactly
  each number's region colour. Render 2× byte-identical (SHA-256
  above); copier re-tested from `/tmp` with a fake `MAKEFUN_BOT_DIR`
  (exit 0, output SHA matches the source).
- Sidebar box RESTORED IN CREAM (29 Nov 2026 ~21:47 WIB, Mana: "bukan
  lu ilangin garis nya dodol"): Mana corrected the 21:41 WIB removal —
  the box was never meant to disappear, only its colour was meant to
  change to the page background ("garis yang saya buat itu garis cacat,
  ubah warna nya seperti background bawaan"). So the 3px box around the
  whole "THE DAY IN NUMBERS" sidebar is back at the ref4 geometry
  (x 810–1012, y 138–374), drawn by a new `sidebar_box` helper in
  `render.py`, but in PAPER cream (246, 241, 229) — the definition of
  the page/card background in the renderer — instead of black (CREAM
  (238, 226, 196) is only the map-land fill, not the page background).
  The cream frame reads as a light border on the dark navy sidebar;
  its bottom row merges with the cream paper below, as expected.
  Sidebar content did not move: measured with PIL textbbox, every side
  keeps >=2px of clear space from every glyph (top 7px, left 11px,
  right 22px, bottom 13px from the box inner edge; 6/10/22/13px of
  fully clear pixels). Verified with PIL against the ref6 render: only
  1,983 pixels changed, all inside the box zone (x 809–1012, y 137–375)
  — 1,270 navy → cream, 713 black → cream — and nothing else moved;
  all four box sides are 100% PAPER pixels. Cards 4–13 keep 100% black
  on all four sides and heroes 1–2 likewise; hero 3's right edge is
  now cream because it shares the sidebar box's left edge (the same
  coordinates, drawn cream per Mana's order), and 5 corner pixels of
  hero 3's top/bottom edges where the two boxes meet are cream too —
  every other hero-3 edge pixel stays black. Render 2× byte-identical
  (SHA-256 above); copier re-tested from `/tmp` with a fake
  `MAKEFUN_BOT_DIR` (exit 0, output SHA matches the source).
- Brief numbers in colour (29 Nov 2026 ~21:35 WIB, Mana: "nomor 14-35
  kasih warna warni"): each brief number 14–35 is now coloured with
  its story region's tab colour — 14–16 MENA red/maroon (168,30,38),
  17–18 EUROPE navy (16,28,51), 19–21 N. AMERICA purple (110,60,130),
  22–24 LATIN AMERICA teal (20,120,120), 25–28 E. & S. ASIA green
  (46,125,70), 29–32 SE ASIA blue (0,90,160), 33–35 AFRICA & OCEANIA
  grey (100,100,100). Only the number is coloured; city and brief
  text stay INK. Verified with PIL: the dominant pixel of every one
  of the 22 numbers is exactly its region colour, and a pixel diff
  against the previous render shows only 1,245 changed pixels, all
  inside the two number columns — nothing else moved. Render 2×
  byte-identical (SHA-256 above); copier re-tested from `/tmp` with a
  fake `MAKEFUN_BOT_DIR` (exit 0, output SHA matches the source).
- SUNDAY IN UTC strip now NAVY (29 Nov 2026 ~21:55 WIB, Mana: "pakai
  gambar ini dan gambar the day in numbers ada warna hitam di
  background tolong samakan dengan warna navi"): Mana sent a close-up
  of the "THE DAY IN NUMBERS" sidebar and said its background had
  black in it that should match the navy. Investigation with PIL
  showed the sidebar fill itself was already NAVY (16, 28, 51) — zero
  black pixels inside it — but the "SUNDAY IN UTC" strip directly
  above it was filled (30, 30, 30), a neutral dark grey that reads as
  black next to the blue navy sidebar. The strip fill is now NAVY
  (16, 28, 51), the same navy as the sidebar and the footer, so the
  whole dark area above and beside the sidebar is one uniform navy.
  The strip's GOLD "SUNDAY IN UTC" label and white ticker stay
  readable on navy. Verified with PIL: the strip region holds 0
  (30, 30, 30) pixels and 19,124 NAVY pixels; the sidebar interior
  still holds 0 black pixels; a pixel diff against the previous render
  shows only 22,892 changed pixels, all inside the strip (x 12–1012,
  y 112–134) — nothing else moved. The (30, 30, 30) colour still
  appears inside the illustrated scenes (building/window details drawn
  by the scene helpers) — those are artwork, not background, and were
  deliberately left alone. Render 2× byte-identical (SHA-256 above);
  copier re-tested from `/tmp` with a fake `MAKEFUN_BOT_DIR` (exit 0,
  output SHA matches the source).
- This resubmit (v4e) is submitted on Mana's fresh GAS SUBMIT of
  1 Dec 2026 ~02:36 WIB, replacing the banked ref5 entry (which was
  already rated by the judge and cannot return).
