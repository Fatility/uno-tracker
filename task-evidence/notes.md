# UNO-5 builder evidence

- An eligible voice miss shows the top transcript and three correction buttons. A correction uses the same win path as a card tap and saves the alias after the win is accepted. A stale score rejects both. Alias storage is separate from scores and updates across tabs.
- The accent picker defaults to English (India), applies to the next recognition session and utterance, and saves its selection. An unsupported accent switches the picker to English (US) and leaves Mic off.
- [Node](uno5/node-test.txt) recorded 64 passes. [UNO-5 browser smoke](uno5/browser-smoke.txt) recorded 12 passes. The [existing browser suite](uno5/regression-smoke.txt) recorded 41 passes. All three final runs exited successfully. They cover local Edge, injected recognition and synthesis, and isolated test data. Physical Android Chrome speech, assistive-technology announcements, and other browser engines remain unverified.
- The first desktop regression run caught a layout interaction. A new row below the toolbar let Edge scroll far enough to place the target card’s centre off-screen, where the existing animation shows a stationary cue. Settings now share the toolbar row at wide widths. The unchanged animation suite passed after this layout adjustment. The baseline’s split Mic label at 360 px is visible in both sets of captures.
- The native labelled select and correction buttons, keyboard focus handoff to the scored card, 44 px controls, and existing polite status follow applicable HTML and accessibility guidance. [Legacy scan](uno5/modern-web-guidance.txt) reported three pre-existing array-method suggestions in the Past days code. [GoogleChrome Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance), [MDN speech recognition error compatibility](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognitionErrorEvent/error)
- T3 lists the builder as Codex `gpt-6.2-sol`. Its executed-model field was empty. The delegated run was configured as `full-access` instead of Supervised.

## UNO-5 review round 2 builder evidence

- Applied approved notes 3, 4 and 5 from `f394ce8`. Settings feedback stays visible through ordinary score and mic controls. A new eligible correction clears it, and Forget and accent changes replace or clear it. The visible transcript is available when browsing, and the matching transcript is updated in the existing polite live region. The voice controller handles an unsupported accent when the caller omits the language setter. [Modern Web Guidance on accessible announcements](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/accessibility/accessible-error-announcement.md)
- [Node test output](uno5/round2-node-test.txt) and [Edge browser smoke output](uno5/round2-browser-smoke.txt) record 65 Node tests and 55 browser checks passing (14 UNO-5 and 41 existing), with zero failures or skips. They cover the missing setter, the alias save error surviving another card tap, and the pending correction transcript’s accessibility markup. Run `python -B task-evidence/uno5/smoke.py --no-screenshots` to repeat the UNO-5 browser checks without capturing images. This round skipped screenshots as requested. Live speech and actual screen-reader announcements remain unverified.
- The base and head servers remained on ports 8001 and 8002. T3 thread details show provider Codex and model `gpt-6.2-sol`. The executed-model field is empty, and T3 reports this delegated run as `full-access`.

## UNO-5 review servers and captures

[Base on port 8001](http://127.0.0.1:8001/) serves detached commit `d8c2c40de11aebd6e2b3ab5d5b82eaf1fb142b59`. [Head on port 8002](http://127.0.0.1:8002/) serves the isolated `feat/uno5-names` worktree. Both are loopback-only and require no login. From the head worktree, use separate terminals for the two services.

```powershell
$uno5Base = Join-Path $env:TEMP 'uno-tracker-UNO-5-base'
python -m http.server 8001 --bind 127.0.0.1 --directory "$uno5Base"
```

```powershell
python -m http.server 8002 --bind 127.0.0.1
```

If the detached worktree is missing, recreate it once with `git worktree add --detach "$uno5Base" d8c2c40`. Run `python -B task-evidence/uno5/smoke.py` from the head worktree to repeat the checks and capture the [12 before and after screenshots](uno5/screens/). The harness uses fresh browser contexts, the same UNO-4 fixture and fake recognizer, and a 360 × 780 viewport in each theme. For the win comparison it uses a card tap on base and the correction button on head to reach the same score.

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

## UNO-2 builder evidence

- The draw is saved and rendered before the take effect starts. For a saved draw total of six, the fixture adds +2, +2, and +4, then takes the stack. The result is one new persisted draw event of eight, “drew 14” in the scoreboard and accessible name, “Aqib draws 8!” in the live region, and zero speech synthesis calls.
- [Node tests](uno2/node-test.txt), [Edge browser smoke](uno2/browser-smoke.txt), and [subpath smoke](uno2/subpath-smoke.txt) cover the animation limits, cancellation, keyboard focus, reduced motion, and static fallback. The browser suite uses recognition and synthesis fakes. Physical microphone input, actual screen-reader announcements, and other browser engines were outside the run.
- [4× CPU performance results](uno2/perf.txt) use three fresh, unpaused Edge pages per build and workload. The draw workload uses a 12-card stack in both builds. The head also asserts 12 flyers. Head passed every gate with particles enabled. The p95 frame interval was 16.8–16.9 ms on both builds against a median idle interval of 16.6–16.7 ms. Neither build reported a long task. Head cleaned up after every workload. The baseline draw kept its inline shake style on the player card. Tap-to-score update, measured from the trusted click timestamp to the DOM mutation, was 9.8–21.2 ms on base and 30.6–39.1 ms on head.
- Consulted Modern Web Guidance for motion, physics-based easing, and interaction latency. The legacy scan returned zero findings across 38 covered guides. Effects animate transform and opacity. The real values, live status, and focus indicator remain available during cancellation and reduced-motion feedback. MDN identifies the WAAPI completion promise and conic gradient as widely available. [Motion](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/ui-behaviors/motion.md), [WAAPI completion](https://developer.mozilla.org/en-US/docs/Web/API/Animation/finished), [conic gradient](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/gradient/conic-gradient)
- T3 thread details list Codex `gpt-6.2-sol`. The inherited runtime was `full-access`. The run details have no separate executed-model value.

### UNO-2 review servers and captures

[BASE on port 8001](http://localhost:8001/) serves detached commit `41237130c48f7da1a674cc965af8fc5fd789d6ba` from a worktree outside the repository. [HEAD on port 8002](http://localhost:8002/) serves `feat/uno-animations`. Both use loopback and require no login.

Run these commands from the repository root in separate PowerShell windows to restart the servers. Create the base worktree once if it does not already exist.

```powershell
$unoBase = Join-Path $env:TEMP 'uno-tracker-UNO-2-base'
if (-not (Test-Path -LiteralPath $unoBase)) { git worktree add --detach "$unoBase" 4123713 }
python -m http.server 8001 --bind 127.0.0.1 --directory "$unoBase"
```

```powershell
python -m http.server 8002 --bind 127.0.0.1
```

The [before/after screenshot pairs](uno2/screens/) use the same 360 × 780 viewport and draw fixture in light, dark, and reduced-motion modes. Use `python -B task-evidence/uno2_browser.py capture` to regenerate all 14 pairs. Playwright sets `window.__unoFxTest = true` before the head app loads, which seeds the effects and exposes `unoFxTest.seek(ms)`. The harness seeks the stack flip to 130 ms, the take impact to 740 ms, and both reduced-motion cues to 120 ms. For base, it pauses the existing CSS animations at the corresponding stages. For settled views, it finishes the base animations and seeks the head beyond the end. The [original screenshot check](uno2/screenshot-check.txt) covers the 12 pairs from round one.

Run `python -B task-evidence/uno2_browser.py perf` for the unpaused comparison.

### UNO-2 review round 2 builder evidence

- Addressed round-one blocker 1 and notes 3 and 4 from `fa26511`. The visible count stays at six during the take flight, then rolls after impact. The accessible name reports the committed total of 14 from the start. The URL query alone leaves animations running normally. Empty-stack cancel keeps the take active and reports “No stack to clear.”
- [Node tests](uno2/round2-node-test.txt) passed 36 checks. [Edge smoke](uno2/round2-browser-smoke.txt) passed 28 checks. [Subpath smoke](uno2/round2-subpath-smoke.txt) passed one check. All three runs recorded zero failures or skips. The visible counts at 0, 300, 639, 641, 810, 980, 1030, and 2000 ms were 6, 6, 6, 6, 10, 14, 14, and 14. The smoke suite checked the accessible name at each sample and confirmed that cancel at 300 ms preserved the same animation resources.
- `python -B task-evidence/uno2_browser.py capture-take` recaptured the light and dark impact pairs at their original capture points. All four impact files matched the prior captures byte for byte. It also captured pre-impact frames in both themes at 300 ms on head and at the first take frame on base, which has no card flight. [Light pre-impact head](uno2/screens/13-light-take-pre-impact-after.png), [dark pre-impact head](uno2/screens/14-dark-take-pre-impact-after.png)
- The performance benchmark was skipped. The change starts two existing constant-opacity holds earlier. Their end time, the card flight, the count roll, and take cleanup reach the same points on the timeline. The existing reduced-motion and static fallbacks passed in Edge. [Modern Web Guidance motion](https://raw.githubusercontent.com/GoogleChrome/modern-web-guidance/main/skills/modern-web-guidance/guides/ui-behaviors/motion.md), [Web Animations browser support](https://web-platform-dx.github.io/web-features-explorer/features/web-animations/)
- T3 thread details report Codex `gpt-6.2-sol` and a `full-access` runtime. The executed-model field is empty.

## UNO-3 builder evidence

- `node --test` on Node 24.4.1 passed 40 tests with zero failures or skips. [Node test output](uno3-node-test.txt)
- `python -B task-evidence/smoke.py` on headless Edge 158.0.4370.61 passed 30 checks with zero failures or skips. “Bilal” followed by the alternative “Ahmed” recorded exactly one Ammad win with visible and spoken feedback. Conflicting “undo” and “Ahmed” alternatives preserved the scoreboard, recent wins, and saved history and produced the exact visible and spoken feedback “Didn’t catch that”. [Edge smoke output](uno3-browser-smoke.txt)
- The rejection message uses the existing polite live region. Edge smoke checked its attribute, keyboard use, and the score-button fallback when recognition is unavailable. The result read uses the Web Speech API's indexed alternatives and length. Physical microphone input, actual speech playback, screen-reader announcements, installation, and other browser engines were outside the local smoke run. [Modern Web Guidance on accessible announcements](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/accessibility/accessible-error-announcement.md), [MDN on SpeechRecognitionResult and browser support](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognitionResult)

### UNO-3 review servers

[Base on port 8003](http://localhost:8003/) serves detached commit `196a90727663541a184a720e52bb03fe9d755d90`. [Head on port 8002](http://localhost:8002/) serves `feat/uno-voice-names`. Both bind to loopback and require no login. Open both in fresh browser contexts for the same empty scoreboard. The base uses port 8003 because the prior base still occupies port 8001. The change affects voice interpretation and has no visible layout change.

From the repository root, restart each server in a separate PowerShell window if needed. Create the detached worktree only once.

```powershell
$unoBase = Join-Path $env:TEMP 'uno-tracker-UNO-3-base'
if (-not (Test-Path -LiteralPath $unoBase)) { git worktree add --detach "$unoBase" 196a907 }
python -m http.server 8003 --bind 127.0.0.1 --directory "$unoBase"
```

```powershell
python -m http.server 8002 --bind 127.0.0.1
```
