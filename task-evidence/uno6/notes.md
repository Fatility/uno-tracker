# UNO-6 (was UNO-5 on branch) — Silence unrecognized voice input

Unmatched speech and conflicting recognition alternatives leave the standard status, spoken feedback, scores, and history unchanged. After the merge, a nonempty transcript still appears in the Heard correction panel and its live-region text. The microphone remains active, and a subsequent “Tahir wins” records one win and speaks its confirmation.

## Files

- `index.html` removes the fallback feedback in `applyTranscript`.
- `task-evidence/smoke.py` checks silence, preserved state, and the next valid win for both unmatched and conflicting speech.
- `task-evidence/uno6/` contains the saved test logs and these notes.

## Pre-merge test evidence

- `node --test` — 54/54 passed, 0 failed, 0 skipped. See [node-test.txt](node-test.txt).
- `$env:UNO_TEST_URL = 'http://localhost:8004/'; python task-evidence/smoke.py` — 41/41 smoke checks passed in Edge 158.0.4370.61 with simulated speech recognition and synthesis. See [smoke.txt](smoke.txt).

Physical microphone input, audible playback, screen readers, and browsers other than Edge were not verified.

## Pre-merge local review

Both servers returned HTTP 200. Use fresh browser contexts for identical empty demo data. No login is needed.

- Base at `d8c2c40` — http://localhost:8003. Start with `python -m http.server 8003 --bind 127.0.0.1 --directory "$env:TEMP\uno-tracker-UNO-5-base"`.
- Head — http://localhost:8004. From the repository root, run `python -m http.server 8004 --bind 127.0.0.1`.

## Out of scope

Android controls the platform microphone beep. A bare player name in conversation still records a win.
