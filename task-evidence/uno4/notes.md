# UNO-4 builder handoff

Stack Up now uses the approved Our Own Deck design. The first screen contains the three raised score cards, the themed live stack, a strip with the latest three archived dates, and the voice, Undo and New game controls. Past days lists up to 30 dates with ranked win totals and an outcome for each day.

New game saves the archive and an empty current game together in `uno.v2` before changing the screen. A failed write preserves the current scores and stack expiry. A stale window reloads and asks the player to repeat the action. If a storage event replaces unsaved local changes, the UI says they were dropped. Ordinary writes preserve malformed history byte for byte. New game replaces it only after a successful backup and reports that the old past days were backed up. The read/compare/write guard has the cross-window race limit stated in the plan.

## Local review

| Version | URL | Source |
| --- | --- | --- |
| Base | http://127.0.0.1:8003/ | Detached worktree at `762974311daed37c1132587459cb875baeff0c7c` |
| Head | http://127.0.0.1:8002/ | Local checkout of `feat/uno4-stack-up` |

Both review servers are bound to loopback. Their index, manifest and four JavaScript files were compared byte for byte with the corresponding checkout. Port 8003 previously served an older UNO Tracker revision and now serves the exact detached base.

To repeat the capture, run `python -B task-evidence/uno4/review.py` from the head checkout using Python Playwright and Edge. It sets the same synthetic [fixture.js](fixture.js) in isolated browser contexts on both URLs. For manual review, open each URL in a fresh private session, run the contents of the fixture in DevTools on that tab, and refresh. The fixture replaces only this origin’s `uno.v2` with synthetic data, so use the dedicated private session.

The desktop and mobile finish captures are in [the Impeccable review folder](../../.impeccable/review/). Amendment A refreshed the desktop and mobile captures, both rest pairs, [Past days](screens/06-past-days-after.png), [corrupt history](screens/07-corrupt-past-after.png) and the five layout widths. The other [state screenshots](screens/) document the earlier finish run.

## Implementation decisions and scope updates

- The approved raster update replaces SVG card faces with six OpenAI ImageGen WebPs. The +2, +4 and back retain the generated rounded alpha. The player-face retries were uneven or transparent inside, so the final flat faces were generated against opaque gray and then cropped, resized and given an antialiased corner mask in ImageMagick. Labels and scores remain live text. The wild wheel and take mark remain original SVG effect shapes.
- Impeccable’s embed command wrote WebP prompt sidecars. The same exact prompts were also written into each WebP’s XMP metadata. [Card evidence](card-assets.txt) records all six files, sizes, alpha checks and a clean provenance scan. All cards were inspected on gray, bone and plum backgrounds.
- Amendment A replaces numbered games with 30 daily win summaries in `uno.v2`. Reset adds wins by each event’s local date, including on both sides of midnight. Draw-only and empty games add no history. Existing branch-local per-game archives are converted on first load after the original raw record is backed up. A blocked backup keeps the original record and shows the history warning.
- Native dialog, lists, keyboard focus, live status, 44 px targets, color contrast and reduced motion follow the applicable GoogleChrome Modern Web Guidance guides `html`, `dialog`, `accessibility` and `motion`. The separate UI/UX Pro Max checks are in [uiux-checklist.txt](uiux-checklist.txt). The approved Our Own Deck direction supplied the palette and typography.
- The single requested Impeccable detector run reported a colored box-shadow glow. [detect.json](detect.json) preserves the detector’s output. The follow-up changed the elevation shadows to neutral black and removed the blurred effect rim, keeping the solid border. Final screenshots and browser verification use those edits.

## Impeccable finish review, round 1

- The fan shows the five most recent draw cards. Its centres advance by 60% of the rendered card width, and the width contracts as needed to keep the spread inside the table. The +2 and +4 indices were composited from the original numerals in ImageMagick. Both WebPs retain their original alpha and in-file XMP, and their Impeccable prompt sidecars were refreshed.
- Standard and reduced motion show the same +2 and +4 faces. Reduced motion retains the 250 ms opacity cue. Take flyers still use the card back.
- The mic state and Past days preview render at 14 px on mobile, with a 16 px, weight 800 Live stack label and 16 px body copy. Only the raised leader card reserves extra room for its tag, and all three cards remain the same height.
- The [Edge review log](review-run.txt) checks that every corner index is exposed with two, three and five cards at 320, 390 and 1440 px, under both motion preferences. It also checks the mobile label sizes, equal card heights and keyboard navigation to Past days. [Card evidence](card-assets.txt) records the updated WebPs and a clean Impeccable prompt scan.

## Code review, round 2

- Past days places every outcome on its own line, including ties. The date strip retains spaces around its separators, and the history live region only updates when its message changes.
- An archive range error leaves the saved scores available and reports that in the reset status. A failed storage write retains the separate save-error message.
- The regression checks cover first-load backup ordering, a blocked migration, the newest-three date strip, a sole leader with two players tied for second, draw-only reset recovery with malformed history, and a win older than the 30-day archive cut-off.
- The [New game dialog](screens/05-dialog-open-after.png), [Past days list](screens/06-past-days-after.png), subpath smoke and accessibility evidence were refreshed for the final review.

## Verification

- [Node tests](node-test.txt)
- [Edge smoke and legacy archive migration timing](browser-smoke.txt)
- [Amendment A browser review](amendment-a-review.txt)
- [GitHub Pages subpath smoke](subpath-smoke.txt)
- [Accessibility and contrast](a11y.txt)
- [UI/UX acceptance checklist](uiux-checklist.txt)

Real phone microphone recognition, iOS Safari, Firefox, hardware accessibility mode, assistive technology and home-screen installation were outside the available local coverage. Voice was exercised using the browser’s deterministic test doubles. The cross-provider re-check of Amendment A is the orchestrator’s handoff.
