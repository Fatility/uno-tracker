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
