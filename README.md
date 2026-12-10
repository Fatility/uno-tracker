<img src="assets/icon.svg" width="64" height="64" alt="">

# Stack Up

Stack Up keeps score for Aqib, Ammad and Tahir. Tap a player to record the winner of a round. The scoreboard shows each player’s wins and total cards drawn. **Undo** clears an active stack first. With an empty stack, it removes the latest win or draw. **New game** adds the current wins to Past days and clears the scoreboard and active stack after you confirm.

Stack Up is not affiliated with Mattel or UNO.

## Voice

Tap **Mic** and allow microphone access when prompted.

A name repeated within one phrase counts once.

| Say | Action |
| --- | --- |
| “Ammad one,” “Tahir wins,” or a player’s name | Record a win. **1** and **won** also work after a name. |
| “Plus two,” “plus 2,” “+2,” “+ 2,” or “draw two” | Add two cards to the stack. |
| “Plus four,” “plus 4,” “+4,” “+ 4,” “draw four,” or “wild draw four” | Add four cards to the stack. |
| “Tahir plus two” or “Ammad wild draw four” | Add to the stack and highlight the named player. A name can precede any stack phrase. |
| “Aqib takes,” “Aqib draws,” or “Aqib picks up” | Record the entire stack as cards drawn by that player and clear the stack. |
| “Stop” or “cancel” | Clear the stack or show “No stack to clear.” |
| “Undo” | Clear an active stack, or remove the latest win or draw if the stack is empty. |
| “Score” or “total” | Read each player’s wins and cards drawn. |
| “New game” | Open the reset dialog. Cancel or confirm with the dialog buttons. |

The stack clears when a win is recorded, after two minutes without a stack contribution, or when you reload. The badge shows the current stack. When a player takes it, the app immediately saves the draw, updates the scoreboard, and announces the result in the page’s live status. The card and draw effects are silent, so the microphone keeps listening. The device’s Reduce Motion setting replaces the effects with a brief fade.

The mic remains on between phrases until you turn it off. It pauses while feedback is spoken, while the reset dialog is open, or while the page is hidden. If the browser lacks speech recognition, use the score buttons. If you blocked microphone access, allow it in your browser’s site settings and tap **Mic** again.

### Correct a misheard name

When a phrase misses, **Heard** shows the top phrase the browser returned. For an eligible win phrase such as “a keeb one,” tap **That was Aqib** to record one win and learn “a keeb.” You can then say “a keeb one,” “a keeb wins,” or “a keeb won.” Learned names require **one**, **1**, **wins**, or **won** after the name. Ordinary card taps record a win without teaching a name. **Forget learned names** clears the saved names on this browser without changing scores.

### Accent

Choose **English (India)**, **English (UK)**, or **English (US)** using the **Accent** picker near the scoring controls. English (India) is the default. Your choice is saved in this browser and applies to the next listening session and spoken reply. If the phone reports that an accent is unsupported, Stack Up switches to English (US) and turns the mic off. Tap **Mic** to try again.

## Past days

The Past days strip shows the three latest dates. Follow it to see the 30 most recent days with archived wins, with each day’s players ranked by wins. A single leader is marked **won the day**, and a shared lead is marked **Tie**. Wins go to their local calendar date, so a game that crosses midnight contributes to both days. Draws stay in the current game.

## Local scores

Wins, draws and past days share the browser’s `uno.v2` local storage record, with `players`, `events` and `past`. Each past entry contains a `day` key (`YYYY-MM-DD`) and `wins` for Aqib, Ammad and Tahir. The app converts earlier per-game history when it loads. New game clears the table only after the archive and the empty current game save together. If only a valid `uno.v1` record exists, the app copies its wins to `uno.v2` and keeps the original. If a stored record is invalid, the app warns you, attempts to back up the raw record under a timestamped `.bad.` key, and starts at zero. Subsequent loads reuse a backup of the same raw value. If a score write fails, **Not saved** appears and the changes remain available in the current page. If an archive cannot be read, score changes preserve its original value, and New game needs a successful backup before replacing it. If another window changes scores first, Stack Up reloads the saved scores. It reports if that replaces unsaved local changes.

## Local development

Run `node --test` for the parser, game, storage, voice, and animation helper tests. To open the app, run `python -m http.server 8002 --bind 127.0.0.1` from the repository root and visit <http://localhost:8002/>.

Run `python -B task-evidence/smoke.py` against the local server with Python Playwright and Microsoft Edge installed. See the [UNO-2 builder evidence](task-evidence/notes.md#uno-2-builder-evidence) for the comparison servers, capture points, and benchmark commands.

## GitHub Pages

1. Publish the approved commit to the branch you want to serve.
2. In the GitHub repository, open **Settings → Pages**. Set **Source** to **Deploy from a branch**, select that branch and **/(root)**, and save.
3. Once Pages finishes, close old Stack Up tabs and open the site afresh at `https://<owner>.github.io/<repo>/`. Check the score buttons and microphone on the HTTPS site. Use your browser’s install or Add to Home Screen command if it offers one.
4. Keep the current version once you have archived days. To roll back, first back up the browser’s `uno.v2` value. An older build can overwrite the new history format.

The app uses a manifest for installation and requires a connection to load. [GitHub Pages publishing instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

Created in [T3 Code](https://t3.codes).
