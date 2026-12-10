---
version: 1
slug: "index-html"
primary_target: "index.html"
related_targets: []
---

## Scope

`index.html`: the single Stack Up screen. Mode: Operate. Build: code-led. The chosen decision comp `.impeccable/mocks/decision/model-pick.png` is the critique reference, not a pixel contract. It renders near-square; the build is portrait 390x844 first.

Audience: three players reading a phone that lies flat mid-table from about 1 m, mostly by voice. Task: see who leads, see the live stack, record wins, takes and undo. Constraints: everything in PRODUCT.md, plus the UNO-4 plan (ids, classes and accessible names unchanged; light and dark themes; reduced motion).

## Direction contract

THESIS: Each player is a thick card in their own colour with a giant win numeral, and the live stack is a fan of +2/+4 cards on the table between them. It refuses the category default of bordered list rows with one accent colour.

OWN-WORLD:
- Dark theme:
  - ground: deep plum #2a1037
  - raised surfaces: plum #3d1c4e
  - player cards: tangerine #ff5a1f (Aqib), mint #2ee6a8 (Ammad), warm yellow #ffd23f (Tahir), with a 5px bone #f6f1e8 border, 18px radius and plum ink numerals
  - fourth effects colour: lilac #b48cff
- Light theme: bone ground, plum ink, the same cards.
- Type: Bricolage Grotesque 800/700/500, self-hosted.
- Pills: bone fill with plum text.
- Forbidden: red/yellow/green/blue together, any oval mark.

STORY: At a glance the players see who leads (that card is raised, with a LEADS tag), their own wins and cards drawn, and whether a stack is live and how big it is. They say "plus two", "Tahir takes", "undo" or a name, or tap a card. After play, they open Past days to see each day’s win totals and who won the day.

FIRST VIEWPORT (390x844):
1. Header: "Stack Up" on the left.
2. Three player cards in one row, about 40% of the height. The leader's card is raised 12px with a LEADS tag; each card is a 44px+ tap target.
3. Centre "table" region:
   - stack live: a fan of the played cards (+2/+4 art by kind), the total in large yellow, and the hint "Say '<name> takes'"
   - stack empty: a quiet empty table with a one-line voice hint
4. A Past days strip with the latest three dates (8 Dec · 7 Dec · 6 Dec) that links to the full list of daily win totals below the fold.
5. Bottom row of 56px controls:
   - Mic: bone fill when on, with a live dot
   - Undo, New game

SIGNATURE: Each stack contribution flies in and lands on the fan. When someone takes the stack, the fan cards fly into that player's card and their drawn count rolls up. This is the existing fx.stack and fx.take, re-skinned. Reduced motion uses a fade.

FORM: IMPECCABLE'S PICK, position 1 of the grounded list (an original deck drawn from the game's own cards). The roll assigned position 3 (Hand-hung Scoreboard); Aqib chose the pick after seeing the image comps. seed:9d191928946cda24

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Unresolved

- Whether the deck's fourth colour (lilac) also appears outside effects. The build decides; it must never form the forbidden quartet.
