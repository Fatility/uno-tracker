# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS/JS, no framework or build step, served from GitHub Pages under `/uno-tracker/`. Installable through `manifest.json`. A framework was offered; Aqib allowed one but did not require it, and the plan kept static files (UNO-4 decision).

## Users

Three friends — Aqib, Ammad and Tahir — playing a colour-and-number shedding card game together. One phone lies flat in the middle of the table; all three read it from where they sit, about 1 m away, often in a dim room. They drive it mostly by voice while holding cards, and tap as a fallback.

## Product Purpose

Stack Up keeps score so nobody has to. It records who won each round, tracks the +2/+4 draw stack as it builds, records who had to take it, and keeps daily win totals so the group can look back at who won each day. Success: during play nobody picks up the phone, and after play the standings and history are there.

## Positioning

A scorekeeper built around the stack: the running +2/+4 total is the game's tension, and Stack Up makes it the centre of the screen, announced by voice and dramatised when someone takes it.

## Operating Context

- Phone flat on the table, upright for one side; read at a glance by all three.
- Voice commands: player names for wins, "plus two"/"plus four" (optionally with a name) to stack, "<name> takes" to record the draw, "stop", "undo", "score", "new game".
- Speech feedback is spoken; the mic pauses while speaking, while the reset dialog is open, and when the page is hidden.
- A stack expires after two minutes without a contribution.

## Capabilities and Constraints

- Three fixed players: Aqib, Ammad, Tahir.
- Local storage only (`uno.v2`, with `uno.v1` migration and `.bad.` backups). No accounts, no server.
- Past days shows one line of win totals per day for the 30 most recent days with archived wins (UNO-4).
- All current behaviour (voice, stacking, take, undo, stack expiry, reset dialog) must keep working.
- Internal identifiers keep the `uno` prefix; they are not user-facing.

## Brand Commitments

- Name: **Stack Up** (renamed from "UNO Tracker").
- Not affiliated with Mattel or UNO. No UNO name, oval logo, official card faces, or red/yellow/green/blue card scheme anywhere in the UI or assets.
- Imagery follows the game's own mechanics (colour cards, +2/+4, wilds, taking the stack), never poker or casino imagery (felt, chips, French-suited decks).
- Assets are original or carry a CC0/MIT licence recorded in `assets/CREDITS.md`.

## Evidence on Hand

Real usage only from the three players; no testimonials, stats or claims exist and none may be invented.

## Product Principles

1. Readable from across the table beats dense.
2. Voice first, touch always works.
3. Never lose a score: every write is safe to fail and retry.
4. The stack is the drama; everything else stays calm.

## Accessibility & Inclusion

WCAG AA contrast in light and dark themes, 44 px minimum targets, visible focus, live-region announcements, and a reduced-motion path that replaces effects with a brief fade.
