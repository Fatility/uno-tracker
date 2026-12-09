# UNO-1 builder evidence

- Node 24.4.1 ran 13 unit tests, all passing. Headless Microsoft Edge 158.0.4370.61 passed ten browser smoke checks. A separate localhost fixture also passed scoring, manifest resolution, and icon loading under `/uno-tracker/`.
- The four builder captures are 360 × 780. The browser checks also exercised 320 px reflow, 44 px touch targets, keyboard scoring, visible focus, Cancel autofocus, Escape dismissal, and focus return after dismissing the reset dialog.
- Calculated minimum text contrast was 5.83:1 in light mode and 7.35:1 in dark mode. The minimum for tested control boundaries and focus rings was 3.20:1 in light mode and 3.84:1 in dark mode.
- Consulted GoogleChrome Modern Web Guidance for dialog, HTML, accessibility, form-factor adaptation, and dark mode. The native dialog uses `showModal()` for both the button and the voice command. The legacy scan reported zero findings across the 38 guide rules it covers and excluded docs and tests by default.
- Edge rasterized `assets/icon.svg` directly to the two PNGs using installed Python Playwright, with transparent canvas corners. No project dependencies or temporary development-tool installs were needed.
- Corrupt `uno.v1` is retained until the first scoring write or confirmed reset. Local test data lives in isolated browser contexts. Voice tests used injected recognition and synthesis fakes. Physical microphone input, device speech playback, home-screen installation, and other browser engines were outside the smoke run.
- T3 lists the builder model as `gpt-6.2-sol` and reports the delegated thread runtime as `full-access`. The thread did not expose a separate executed-model value during the run.

## Review servers

[Base on port 8001](http://localhost:8001/) serves the initial commit `f4886434acf8aa1e933713a63c933c250c66a77a`. Its root is a directory listing because that commit contains only README.md and assets/icon.svg. [Head on port 8002](http://localhost:8002/) serves the tracker. Both servers run on loopback and require no logins.

Reproduce the base from PowerShell in the repo root. Run the worktree command once if the directory does not yet exist. Use the server command to restart the base server if needed.

```powershell
$unoBase = Join-Path $env:TEMP 'uno-tracker-UNO-1-base'
git worktree add --detach "$unoBase" f488643
python -m http.server 8001 --bind 127.0.0.1 --directory "$unoBase"
```

Serve the head in a separate PowerShell window.

```powershell
Set-Location 'C:\Users\aqbkh\.t3\projects\uno-tracker'
python -m http.server 8002 --bind 127.0.0.1
```

Run the browser smoke suite with `python -u task-evidence/smoke.py` while the head server is running.

## Round 2 builder evidence

- UNO-1 review findings 1, 2, 4, and 5 were addressed from `cc96b2337b475432237aadd7ca7242882a4520ec`. Rapid ends and errors now back off by 400 ms and stop the mic after three failures. The 15 s watchdog aborts a hung recognizer, and speech retains only the newest waiting message. Finding 3, where a storage read fails and a later write succeeds, was excluded by decision.
- The stack exists in memory. Valid legacy wins migrate to `uno.v2` without modifying `uno.v1`. Invalid data is backed up under the corresponding `.bad.<timestamp>` key when storage allows the write. A failed score write leaves the in-memory score available and displays “Not saved.”
- [Node test output](round2-node-test.txt) records 24 passes, zero failures, and zero skips. The normal-duration no-speech and abort test now advances the fake clock past the rapid-failure threshold. Separate tests cover immediate ends and abort errors.
- [Edge headless smoke output](round2-browser-smoke.txt) records 15 passing checks. It covers the requested voice sequence with recognizer and synthesizer fakes, draw undo and persistence, time expiry, reset paths, migration, backup and failed saves. The five 360 × 780 captures are [stack +4](screens/round2/01-stack-plus-four.png), [badge](screens/round2/02-stack-badge.png), [take](screens/round2/03-take-hit.png), [draw totals](screens/round2/04-draw-counts.png), and [dark mode](screens/round2/05-dark-mode.png).
- The current [motion](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/ui-behaviors/motion.md), [accessibility](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/accessibility/accessible-error-announcement.md), and [dark mode](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/visual-design/dark-mode.md) guidance informed the CSS animation and live-region checks. Modern Web Guidance 1.0.4 reported zero findings across the 38 guides covered by its legacy scan. The smoke suite exercised reduced motion, keyboard use, and 320 px reflow. Physical microphone input, device playback, an actual screen reader, other browser engines, and installation were outside the run.
- The review servers were already listening on loopback, on base port 8001 and head port 8002. The round-one reviewer’s untracked screenshot folder was left outside the builder commit.
- T3 thread details identify the builder as Codex `gpt-6.2-sol` and report `full-access` for the existing delegated thread. T3 did not report a separate executed model.

## Round 3 builder evidence

- Applied the five approved round-two review fixes from `7e0866c230bd4ee56431eb9c606bc6e01d695f18`. Named wild draw four adds +4 and highlights the player. Repeated loads reuse the backup of an identical invalid record. Different invalid values receive separate backups even when the timestamp collides. Normal recognition ends without a result break the consecutive failure streak. Undo clears a pending stack before it removes any saved event. Stop and cancel on an empty stack show “No stack to clear.”
- [Node test output](round3-node-test.txt) records 28 passes, zero failures, and zero skips on Node 24.4.1. [Edge headless smoke output](round3-browser-smoke.txt) records 19 passing checks. The 360 × 780 captures show the [named wild +4 overlay](screens/round3/01-named-wild-four.png) and [Undo clearing the stack while the recorded win remains visible](screens/round3/02-undo-cleared-stack.png).
- The new messages update the existing polite live region, following the applicable announcement pattern in [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/accessibility/accessible-error-announcement.md). The smoke suite checked the live-region attribute, keyboard Undo with focus retained, and the score-button fallback when recognition is unavailable. MDN lists [Storage.key()](https://developer.mozilla.org/en-US/docs/Web/API/Storage/key) as widely available and [SpeechRecognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) as limited availability. Physical audio, actual screen-reader announcements, and other browser engines were outside the run.
- The banner overlap and rare storage-read failure were excluded from the approved fixes. The head server answered on loopback port 8002 and remained running.
- T3 reports Codex `gpt-6.2-sol` with medium reasoning effort and an inherited `full-access` runtime. The run details have no separate executed-model value.

## Round 4 builder evidence

- The three regression cases failed on `1bc6907cff1975478fe77f5a8c0bac466c865677`. Normal-length `no-speech` and `aborted` events now reset the failure streak. The 15-second listening watchdog also resets it because its timer starts only after the browser reports that recognition is listening. The separate start watchdog still counts stalled starts as failures. [SpeechRecognition start event](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/start_event)
- [Node test output](round4-node-test.txt) records 31 passes, zero failures, and zero skips, including the immediate-end and immediate-abort cases. [Edge smoke output](round4-browser-smoke.txt) records 19 passing checks. Speech recognition and synthesis used browser fakes. Physical audio was outside the run.
- The smoke runner now runs only when invoked as a script. An import probe verified that importing it does not launch Playwright. The script ran against the head server from an identical temporary copy so its existing screenshot calls left repository evidence intact. The head server remained available on port 8002.
- T3 lists the builder as Codex `gpt-6.2-sol` with `full-access` runtime. The run details have no separate executed-model value.
