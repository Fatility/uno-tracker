# Task log

| Task | Tier | Planner | Plan reviewer | Builder | Code reviewer | Wall time | Aqib hands-on | Plan-review findings | Code-review rounds | Confirmed defects caught by review | Same-provider |
|---|---|---|---|---|---|---|---|---|---|---|---|
| UNO-1 | M | Claude Opus 5.5 (main thread) | Codex gpt-6.2-sol (T3 verified) | Codex gpt-6.2-sol (T3 verified) | Claude Opus 5.5, fresh child each round (self-reported, unverified) | not measured | not measured | 1 round: 5 blockers, 3 notes, all accepted | 4 (round 4 = cap exception approved by Aqib for one blocker) | 7: restart loop, bad-data overwrite, speech queue, hung session, "<name> wild draw four" parse, backup spam, failure streak not reset on no-speech | no |
| UNO-2 | M | Claude Opus 5.5 (main thread) | Codex gpt-6.2-sol (T3 verified) | Codex gpt-6.2-sol (T3 verified) | Claude Opus 5.5, fresh child each round (self-reported, unverified) | not measured | not measured | 1 round: 4 blockers, 3 notes, all accepted | 2 | 3: take count dipped 14→6→14 at impact, test mode enabled by URL, "cancel" with empty stack cut off running take | no |
| UNO-3 | M | Claude Opus 5.5 (main thread) | Codex gpt-6.2-astra, low (T3 listed; executed-model field empty, unverified) | Codex gpt-6.2-sol (T3 listed; executed-model field empty, unverified) | Claude Opus 5.5, fresh child (self-reported, unverified) | not measured | not measured | 2 rounds: round 1 2 blockers, 2 notes, all accepted; round 2 none | 1 | 0 (3 notes, none blocking) | no |
| UNO-4 | M | Claude Opus 5.5 (main thread) | Codex gpt-6.2-sol, high (T3 verified, executedModel gpt-6.2-sol) | Codex gpt-6.2-sol, high (T3 verified, executedModel gpt-6.2-sol; mockup and card images also gpt-6.2-sol, verified) | Rounds 1–2: Claude Opus 5.5, fresh child each round (T3 verified, executedModel claude-opus-5-5). Round 3: Gemini 4 Hydrogen (T3 verified, executedModel gemini-4-hydrogen-high; substituted because of the Claude weekly limit). An earlier round-3 Opus full-access run (verified claude-opus-5-5) also returned pass with 4 notes before failing on the limit: uneven separator spacing in the date strip on desktop, a rare wrong RangeError message after an earlier failed save, conversion of old history only on first load (by design), and a stray space text node. None were fixed | not measured | not measured | 1 round: 5 blockers, 3 notes, all accepted | 3: round 1 no blockers + 7 notes; round 2 (after the Past days amendment) no blockers + 6 notes; round 3 pass with 1 note (stale design.json strings, fixed by the orchestrator after review, docs only, unreviewed). Reviewed head c7cb5c9. Round 4 (cap exception approved by Aqib, "fix these"): Codex gpt-6.2-sol (T3 verified) fixed 3 notes from the round-3 Opus run in 8ed97ff; Gemini 4 Hydrogen (T3 verified, executedModel gemini-4-hydrogen-high) reviewed it: pass, no findings. Final reviewed head 8ed97ff | 0 blockers; 13 notes fixed across rounds 1–2, among them a silent loss of unsaved wins when another window saves (new loss path) and old per-game history migrated without a backup | no |
| UNO-5 | M | Claude Opus 5.5 (main thread) | Codex gpt-6.2-sol (T3 listed) | Codex gpt-6.2-sol (T3 listed, executed model unavailable) | Claude Opus 5.5, fresh child (self-reported, unverified) | Builder about 9 min | not measured | 1 round: 5 blockers, 1 note, all accepted (fuzzy matching cut; en-IN default kept per Aqib with auto-fallback to en-US) | 2 | 0 blockers; round 1: 6 notes (3,4,5 fixed in round 2); round 2: 2 notes (atomic status re-reads settings note; heard text read twice in browse mode) | no |
| UNO-6 | M | Claude Opus 5.5 (main thread) | Codex gpt-6.2-sol, medium (T3 listed; executed-model field empty, unverified) | Codex gpt-6.2-sol (T3 listed; executed-model field empty, unverified) | Claude Opus 5.5, high, fresh child (self-reported, unverified) | not measured | not measured | 2 rounds: round 1 1 blocker (smoke.py still asserted old message), 4 notes, accepted; round 2 (beep scope) 4 blockers: continuous mode ineffective on Chrome Android, beep scope dropped by Aqib | 1: pass, 0 blockers, 4 notes. Reviewed head 52d1ef9. Merge with main (b523406) reviewed by a fresh Claude Opus 5.5 child (self-reported, unverified): 1 round, pass, 0 blockers, 4 notes | 0 | no |

## UNO-6 notes
- Merge review notes, not fixed: uno5/smoke.py overwrites uno5 screenshots unless run with --no-screenshots and its layout check still targets port 8001; Mic label wraps at 360 px (from main).
- Renamed from UNO-5 at merge; misses keep the Heard correction panel per Aqib.
- Trigger: Aqib reported the app repeatedly saying "Didn't catch that" during table chatter with the mic on.
- Wake word ("Hey Uno") planned, then deferred by Aqib in favour of silent misses first; first plan review cancelled.
- Beep: added then dropped. The start cue is the Android platform sound; continuous mode is ignored by Chrome for Android, so a page cannot remove it.
- Runtime: the plan-review children and the first build run used T3 `full-access`, not Supervised. The builder stopped before committing; the commit run and code review ran Supervised (approval-required).
- Open notes, not fixed: smoke.txt has cp1252 mojibake (counts correct); after the merge a miss is announced only through the Heard panel live region (#heard-status), never spoken; a bare player name in chatter still records a win.
- Not tested: real phone mic/speech, audible playback, screen readers, non-Edge browsers.

## UNO-4 notes
- Scope: full redesign through the impeccable skill. Renamed to "Stack Up" (Mattel trademark), Our Own Deck direction picked by Aqib from Codex image comps, raster card art generated by Codex, ui-ux-pro-max checklist, Past games.
- Scope change after code review round 1 (Aqib): Past games became Past days, one wins line per day for the last 30 days.
- Impeccable finish review: 1 fix round, then ship (2 material fixes: fan legibility, reduced-motion card backs). Documenter wrote DESIGN.md; the LEADS tag was raised to 14 px after that.
- Interruptions: Codex usage limit stopped the build midway (WIP 980989a; resumed after the reset). The round-3 Claude reviewer hit the weekly limit, and Aqib asked not to stop, so round 3 moved to Gemini 4 Hydrogen, which is still cross-provider against the Codex builder.
- Runtime: the early children ran Supervised (approval-required). The round-3 reviewers ran `full-access` at Aqib's explicit request, an exception to the CLAUDE.md Supervised rule.
- Decision-round HTML sketches carry design-system detector ignores (file-scoped, .impeccable/config.json).
- Open, not fixed: the covered +2 fan card shows a cut centre numeral; the fan corner index is about 10px on phones; player-face rasters are nearly flat fills.
- Not tested: real phone mic/speech, iOS Safari, Firefox, screen readers, home-screen install refresh of name and icon, mobile CPU speed for Past days rendering.

## UNO-3 notes
- Trigger: Aqib's voice note of real use; names misheard (Ammad as Ahmed/Emad/Amid, Aqib as Akip), repeated names rejected.
- Plan reviewer was Astra on low at Aqib's request; builder Sol per default rule.
- Builder run used T3 runtime `full-access`, not Supervised. Flagged to Aqib.
- Open notes, not fixed: "Ammad, Ammad." with inner comma returns null (pre-existing, only trailing punctuation stripped); lower-ranked alternative can award a win when top guess is unparsed (by design, watch in real use); no test for "Ammad Ammad takes" / "Ammad Ammad plus two" returning null.
- Not tested: real microphone; whether the phone's browser returns more than one alternative.

## UNO-2 notes
- Builder runs used T3 runtime `full-access`, not Supervised. Flagged to Aqib.
- Perf at 4x CPU throttle: p95 frame 16.8-16.9 ms vs idle 16.6-16.7 ms, no long tasks; particles kept.
- Open notes, not fixed: redundant node removal in reduced-motion path (harmless); +4 settle colour reads faint.
- Not tested: real phone, screen readers, non-Chromium browsers.

## UNO-1 notes
- Scope grew mid-task with Aqib's approval: +2/+4 stacking and draw counts (round 2).
- Round 3 ended with 1 blocker (failure streak); escalated to Aqib, who approved one extra round. Round 4 passed.
- Builder runs used T3 runtime `full-access`, not Supervised as required. Flagged to Aqib.
- Open notes, not fixed: an onstart-then-hang recognizer loops with mic "On" (pre-existing); quick-error test covers `aborted` only, not `no-speech`.
- Not tested: real phone mic/speech, iOS Safari, home-screen install, screen readers.
