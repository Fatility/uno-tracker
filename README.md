<img src="assets/icon.svg" width="64" height="64" alt="">

# UNO Tracker

Tap Aqib, Ammad, or Tahir to record the winner of a round. **Undo** removes the latest win. **New game** clears the scores after you confirm. The scoreboard and recent wins are saved in this browser.

## Voice

Tap **Mic** and allow microphone access when prompted. Say a player’s name on its own or followed by **one**, **1**, **wins**, or **won**. For example, say “Ammad one” or “Tahir wins.” You can also say “undo,” “score” or “total,” and “new game.” Cancel or confirm a new game with the dialog buttons.

The mic remains on between phrases until you turn it off. It pauses while feedback is spoken, while the reset dialog is open, or while the page is hidden. If the browser lacks speech recognition, use the score buttons. If you blocked microphone access, allow it in your browser’s site settings and tap **Mic** again.

## Local scores

Scores use the browser’s `uno.v1` local storage. If the stored record is invalid, the app warns you and starts at zero. It keeps the original record until you add a win or confirm a reset. If a write fails, **Not saved** appears and changes remain available in the current page.

## Local development

Run `node --test` for the parser and voice controller tests. To open the app, run `python -m http.server 8002 --bind 127.0.0.1` from the repository root and visit <http://localhost:8002/>.

## GitHub Pages

1. Publish the approved commit to the branch you want to serve.
2. In the GitHub repository, open **Settings → Pages**. Set **Source** to **Deploy from a branch**, select that branch and **/(root)**, and save.
3. Once Pages finishes, open the site at `https://<owner>.github.io/<repo>/`. Check the score buttons and microphone on the HTTPS site. Use your browser’s install or Add to Home Screen command if it offers one.

The app uses a manifest for installation and requires a connection to load. [GitHub Pages publishing instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

Created in [T3 Code](https://t3.codes).
