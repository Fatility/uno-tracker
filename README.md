<img src="assets/icon.svg" width="64" height="64" alt="">

# Stack Up

Stack Up keeps score for Aqib, Ammad and Tahir. Tap a player to record the winner of a round. The scoreboard shows each player’s wins and total cards drawn. **Undo** clears an active stack first. With an empty stack, it removes the latest win or draw. **New game** archives the current scores and clears the scoreboard and active stack after you confirm.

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

## Past games

The Past games strip shows the latest three results. Open it to see up to 50 finished games, each with the winner by total wins, all three tallies and the full event log. Tied games show **Tie**. An empty current game does not add a history entry.

## Local scores

Wins, draws and past games share the browser’s `uno.v2` local storage record, with `players`, `events` and `past`. Each past game contains `endedAt` and `events`. New game clears the table only after the archive and the empty current game save together. If only a valid `uno.v1` record exists, the app copies its wins to `uno.v2` and keeps the original. If a stored record is invalid, the app warns you, attempts to back up the raw record under a timestamped `.bad.` key, and starts at zero. Subsequent loads reuse a backup of the same raw value. If a score write fails, **Not saved** appears and the changes remain available in the current page. If an archive cannot be read, score changes preserve its original value, and New game needs a successful backup before replacing it. If another window changes scores first, Stack Up reloads those scores and asks you to repeat your action.

## Local development

Run `node --test` for the parser, game, storage, voice, and animation helper tests. To open the app, run `python -m http.server 8002 --bind 127.0.0.1` from the repository root and visit <http://localhost:8002/>.

Run `python -B task-evidence/smoke.py` against the local server with Python Playwright and Microsoft Edge installed. See the [UNO-2 builder evidence](task-evidence/notes.md#uno-2-builder-evidence) for the comparison servers, capture points, and benchmark commands.

## GitHub Pages

1. Publish the approved commit to the branch you want to serve.
2. In the GitHub repository, open **Settings → Pages**. Set **Source** to **Deploy from a branch**, select that branch and **/(root)**, and save.
3. Once Pages finishes, open the site at `https://<owner>.github.io/<repo>/`. Check the score buttons and microphone on the HTTPS site. Use your browser’s install or Add to Home Screen command if it offers one.

The app uses a manifest for installation and requires a connection to load. [GitHub Pages publishing instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

Created in [T3 Code](https://t3.codes).
