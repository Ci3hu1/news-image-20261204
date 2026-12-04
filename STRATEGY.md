# STRATEGY.md — news-image-20261204

## The judge brief (what is scored, point by point)

The judge is z-ai/glm-5.3-flash on OpenRouter, no news feed. It weighs,
most important first:

1. **One day, named.** Specific events of that day, recognisable, and the
   date it sums up. An image naming no day, or showing events from before
   13 November 2026 as its day's news, loses.
2. **Selection and breadth.** The day's most consequential stories, across
   regions and fields — not one country's or one beat's.
3. **It reads.** A viewer who missed the day can tell what happened from
   the image alone; nothing self-contradictory, implausible or false.
4. **Faithful.** What happened, as reported, without hype or speculation
   shown as fact.
5. **Craft.** One clear composition, drawn cleanly, legible at ~300px,
   no smears, artefacts or garbled text.

Ranking: 3 Swiss rounds + playoff among the top 52; win rate is a
Bradley-Terry point estimate; exact ties go to playoff games, then
smaller file, then earlier receipt. Entries close 6 Dec 07:00 WIB;
results by 20 Dec 2026. 50 paid places share $100 (1st $20).

## What we did

- **32 sourced stories, 8 regions, all from Friday 4 December 2026.**
  Every story happened on, or was first reported on, 4 Dec 2026 (see
  NOTES.md for the per-story source and date). Region count is explicit
  on the page: Europe 4, Mideast 3, Asia-Pacific 3, Africa 3,
  N. America 11, Latin America 2, Global 4, Oceania 2.
- **Own recipe — "Swiss Signal", not the cream newspaper.** The field is
  dominated by near-identical cream serif front pages. Ours is white
  paper, ink black, one signal red, one deep blue, grotesque sans
  throughout (Liberation Sans Bold), an asymmetric Swiss grid, a black
  stat band, and numbered red pins on a flat world map. No serif, no
  cream, no newspaper masthead voice. Same recipe as the 3 Dec build,
  new stories, new hero scenes, new unique detail.
- **One detail no other entry has:** Musk pledging two SpaceX shares
  for every US child in an $18 billion AI charm offensive — a specific
  number, a specific image (story 4, "MUSK'S $18B SHARES"), also in the
  stat band.
- **3 illustrated heroes** (Trump at TSMC, Huang grilled, Kyiv mall
  hit) + **10 illustrated cards** (4–13) + **19-item ALSO list**
  (14–32), each story numbered, each with a drawn scene — no text-only
  grid. A UTC timeline (6 slots, hours approximate), a world map with
  numbered pins 1–13 and dots for 14–32, a 3-number stat band, and a
  DATE CHECK box.
- **Date discipline (the NI22 lesson).** Two big stories that belong to
  other days — Warren Buffett's death (1 Dec) and Kim's China visit
  ending (3 Dec) — are NOT in the main list. They appear only in the
  DATE CHECK box, framed as EXCLUDED, so the header "ALL FROM FRIDAY"
  stays true. Borderline stories are framed on their 4 December angle:
  the Huang hearing is the overnight fallout (AP summary 00:39 UTC),
  the Kyiv mall strike is the overnight report, the RBI decision and
  the TSMC groundbreaking are today's scheduled events.
- **300px legibility (METHOD-v2, measured).** Headlines 24px bold,
  decks 20px bold 1 line ≤8 words, stats 36px bold, timeline 20px bold,
  footer 16px bold 1 line, leading 1.2×, tracking +1 on 20px bold,
  ≤18 words per hero panel, no region/source labels inside panels.
  Rendered at 2048px, downscaled LANCZOS to 1024px, USM(2,150,3).
  The 300px preview (preview-300.png) was read before submit: masthead,
  3 hero headlines, stats band and map all read at 300px.

## What we tried and dropped

- A cream serif newspaper front page (the field's dominant recipe) —
  rejected on purpose: copying the dominant pattern is the
  familiar-but-losing trap, and the brief rewards a composition that
  reads, not a format that matches.
- 36+ stories in a dense grid — rejected: NI22 v2 proved a 36-story
  text grid collapses into an illegible blur at 300px. 32 stories with
  big panels and illustrated cards instead.
- Including Buffett's death and Kim's visit in the main list —
  rejected: both belong to other days; the judge penalised off-day
  dilution in NI22. They live only in DATE CHECK as excluded.
- Leading with the Huang hearing as hero 1 — rejected: the TSMC
  groundbreaking is the day's scheduled set-piece (Trump + $265B +
  Reagan Forum keynote), so it leads; Huang is hero 2.

## Expected outcome

- Gate: PNG 1024×1024, 283,995 bytes (< 1 MiB), deterministic copy
  program (stdlib only, two runs byte-identical — verified by tests).
- Dev heat: the poster should beat the 13-November house images
  clearly on criterion 1 (explicit 4 December date everywhere) and
  hold its own on breadth (32 stories, 8 regions) and craft (300px
  legibility verified by preview).
- Risk: the field is ~2,000 entries; the final is a 3-match lottery
  after the playoff cut, so a strong dev score is necessary but not
  sufficient. The live score + judge reasons after submit will guide
  v2 (likely: more illustrated cards, or a second hero angle).

## Proposed entry title (for submit, on Joni's Setuju)

Friday 4 December 2026: 32 sourced stories, 8 regions, Musk's SpaceX
shares for every US child
