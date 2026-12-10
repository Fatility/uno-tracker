# UNO-4 builder handoff

Stack Up now uses the approved Our Own Deck design. The first screen contains the three raised score cards, the themed live stack, a strip with the latest three game results, and the voice, Undo and New game controls. Past games opens a native disclosure list with dates, winners, player tallies and complete event logs.

New game saves the archive and an empty current game together in `uno.v2` before changing the screen. A failed write preserves the current scores and stack expiry. A stale window reloads and asks the player to repeat the action. When only the archive is malformed, ordinary writes preserve its original JSON value byte for byte. New game can replace it only after backing up the old record. The read/compare/write guard has the cross-window race limit stated in the plan.

## Local review

| Version | URL | Source |
| --- | --- | --- |
| Base | http://127.0.0.1:8003/ | Detached worktree at `762974311daed37c1132587459cb875baeff0c7c` |
| Head | http://127.0.0.1:8002/ | Local checkout of `feat/uno4-stack-up` |

Both review servers are bound to loopback. Their index, manifest and four JavaScript files were compared byte for byte with the corresponding checkout. Port 8003 previously served an older UNO Tracker revision and now serves the exact detached base.

To repeat the capture, run `python -B task-evidence/uno4/review.py` from the head checkout using Python Playwright and Edge. It sets the same synthetic [fixture.js](fixture.js) in isolated browser contexts on both URLs. For manual review, open each URL in a fresh private session, run the contents of the fixture in DevTools on that tab, and refresh. The fixture replaces only this origin’s `uno.v2` with synthetic data, so use the dedicated private session.

The desktop and mobile finish captures are in [the Impeccable review folder](../../.impeccable/review/). [State screenshots](screens/) include seven 390 × 844 base/head pairs, the head-only history states, forced colors, the three card backgrounds, and the five requested viewport widths.

## Implementation decisions and scope updates

- The approved raster update replaces SVG card faces with six OpenAI ImageGen WebPs. The +2, +4 and back retain the generated rounded alpha. The player-face retries were uneven or transparent inside, so the final flat faces were generated against opaque gray and then cropped, resized and given an antialiased corner mask in ImageMagick. Labels and scores remain live text. The wild wheel and take mark remain original SVG effect shapes.
- Impeccable’s embed command wrote WebP prompt sidecars. The same exact prompts were also written into each WebP’s XMP metadata. [Card evidence](card-assets.txt) records all six files, sizes, alpha checks and a clean provenance scan. All cards were inspected on gray, bone and plum backgrounds.
- The game pill numbers games by the retained archive. History is capped at 50, so enumeration is relative to that retained history once the oldest game drops out.
- Native dialog and disclosure, keyboard focus, 44 px targets, color contrast and reduced motion follow the applicable GoogleChrome Modern Web Guidance guides `html`, `dialog`, `accordion`, `accessibility` and `motion`. The separate UI/UX Pro Max checks are in [uiux-checklist.txt](uiux-checklist.txt). The approved Our Own Deck direction supplied the palette and typography.
- The single requested Impeccable detector run reported a colored box-shadow glow. [detect.json](detect.json) preserves the detector’s output. The follow-up changed the elevation shadows to neutral black and removed the blurred effect rim, keeping the solid border. Final screenshots and browser verification use those edits.

## Verification

- [Node tests](node-test.txt)
- [Edge smoke and large archive timing](browser-smoke.txt)
- [GitHub Pages subpath smoke](subpath-smoke.txt)
- [Accessibility and contrast](a11y.txt)
- [UI/UX acceptance checklist](uiux-checklist.txt)

Real phone microphone recognition, iOS Safari, Firefox, hardware accessibility mode, assistive technology and home-screen installation were outside the available local coverage. Voice was exercised using the browser’s deterministic test doubles. The separate finish and cross-provider reviews are the orchestrator’s handoff.
