# Task log

| Task | Tier | Planner | Plan reviewer | Builder | Code reviewer | Wall time | Aqib hands-on | Plan-review findings | Code-review rounds | Confirmed defects caught by review | Same-provider |
|---|---|---|---|---|---|---|---|---|---|---|---|
| UNO-1 | M | Claude Opus 5.5 (main thread) | Codex gpt-6.2-sol (T3 verified) | Codex gpt-6.2-sol (T3 verified) | Claude Opus 5.5, fresh child each round (self-reported, unverified) | not measured | not measured | 1 round: 5 blockers, 3 notes, all accepted | 4 (round 4 = cap exception approved by Aqib for one blocker) | 7: restart loop, bad-data overwrite, speech queue, hung session, "<name> wild draw four" parse, backup spam, failure streak not reset on no-speech | no |

## UNO-1 notes
- Scope grew mid-task with Aqib's approval: +2/+4 stacking and draw counts (round 2).
- Round 3 ended with 1 blocker (failure streak); escalated to Aqib, who approved one extra round. Round 4 passed.
- Builder runs used T3 runtime `full-access`, not Supervised as required. Flagged to Aqib.
- Open notes, not fixed: an onstart-then-hang recognizer loops with mic "On" (pre-existing); quick-error test covers `aborted` only, not `no-speech`.
- Not tested: real phone mic/speech, iOS Safari, home-screen install, screen readers.
