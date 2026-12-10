---
name: Stack Up
description: A table-read scorekeeper built from its own deck of thick flat-colour cards on a plum table.
colors:
  bone: "#f6f1e8"
  plum: "#2a1037"
  table: "#3d1c4e"
  tangerine: "#ff5a1f"
  mint: "#2ee6a8"
  yellow: "#ffd23f"
  lilac: "#b48cff"
  surface: "#ede3e9"
  muted: "#624b69"
  muted-dark: "#d6c1dc"
  line: "#806687"
  line-dark: "#a883b2"
  focus: "#651a84"
  warning: "#7b3156"
  warning-dark: "#ffca99"
  fx-1: "#cc410b"
  fx-2: "#147451"
  fx-3: "#946100"
  fx-4: "#8152ce"
typography:
  display:
    fontFamily: "Bricolage Grotesque, system-ui, sans-serif"
    fontSize: "clamp(3.75rem, 23vw, 9.25rem)"
    fontWeight: 800
    lineHeight: 0.95
    letterSpacing: "-0.04em"
    fontFeature: '"tnum", "lnum"'
  headline:
    fontFamily: "Bricolage Grotesque, system-ui, sans-serif"
    fontSize: "clamp(2.5rem, 10.8vw, 4.25rem)"
    fontWeight: 800
    lineHeight: 1.08
    letterSpacing: "-0.04em"
  stack-total:
    fontFamily: "Bricolage Grotesque, system-ui, sans-serif"
    fontSize: "clamp(2.45rem, 12vw, 4.6rem)"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "-0.035em"
    fontFeature: '"tnum", "lnum"'
  title:
    fontFamily: "Bricolage Grotesque, system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 800
    lineHeight: 1.08
  body:
    fontFamily: "Bricolage Grotesque, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 500
    lineHeight: 1.4
  label:
    fontFamily: "Bricolage Grotesque, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 700
    lineHeight: 1.4
rounded:
  marker: "0.3rem"
  fan-card: "0.5rem"
  sm: "0.55rem"
  md: "0.8rem"
  lg: "18px"
spacing:
  tight: "0.5rem"
  gutter: "1rem"
  section: "1.65rem"
  card-gap: "clamp(0.5rem, 2.2vw, 1.25rem)"
components:
  player-card-aqib:
    backgroundColor: "{colors.tangerine}"
    textColor: "{colors.plum}"
    rounded: "{rounded.lg}"
    padding: "clamp(1.35rem, 6vw, 2.25rem) 0.2rem 1.25rem"
    height: "18.75rem"
  player-card-ammad:
    backgroundColor: "{colors.mint}"
    textColor: "{colors.plum}"
    rounded: "{rounded.lg}"
  player-card-tahir:
    backgroundColor: "{colors.yellow}"
    textColor: "{colors.plum}"
    rounded: "{rounded.lg}"
  pill:
    backgroundColor: "{colors.bone}"
    textColor: "{colors.plum}"
    rounded: "{rounded.sm}"
    padding: "0.3rem 0.55rem"
  button:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.plum}"
    rounded: "{rounded.md}"
    padding: "0.45rem 0.65rem"
    height: "44px"
  button-dark:
    backgroundColor: "{colors.table}"
    textColor: "{colors.bone}"
    rounded: "{rounded.md}"
  button-toolbar:
    rounded: "{rounded.md}"
    height: "56px"
  button-action:
    backgroundColor: "{colors.yellow}"
    textColor: "{colors.plum}"
    rounded: "{rounded.md}"
  button-mic-on:
    backgroundColor: "{colors.bone}"
    textColor: "{colors.plum}"
    rounded: "{rounded.md}"
    height: "56px"
  table:
    backgroundColor: "{colors.table}"
    textColor: "{colors.bone}"
    rounded: "{rounded.lg}"
    padding: "0.8rem 0.7rem"
  stack-card-plus2:
    backgroundColor: "{colors.bone}"
    textColor: "{colors.plum}"
    rounded: "{rounded.fan-card}"
  stack-card-plus4:
    backgroundColor: "{colors.yellow}"
    textColor: "{colors.plum}"
    rounded: "{rounded.fan-card}"
  past-strip:
    textColor: "{colors.plum}"
    rounded: "{rounded.md}"
    padding: "0.5rem 0.65rem"
    height: "54px"
  dialog:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.plum}"
    rounded: "{rounded.lg}"
    padding: "1.2rem"
---

# Design System: Stack Up

## Overview

**Creative North Star: "Our Own Deck"**

Stack Up is drawn from an original deck of thick, flat-colour cards laid on a plum table. Each player is one card in their own colour, edged in bone, carrying a giant plum win numeral. The live +2/+4 stack is a small fan of cards on the table between them. The whole surface is read from about 1 m away on a phone lying flat, so the numerals are huge, the colour fields are flat and the chrome is minimal.

The calm parts stay calm: bone or plum ground, a single heavy grotesque, pills and buttons with thin tinted lines. The drama is kept for the stack. Cards fly onto the fan, and when someone takes the stack the fan flies into that player's card. A four-colour wheel, the one place in the interface where the deck's fourth colour (lilac) appears, plays when a stack lands. Reduced motion replaces all of this with a short fade.

The deck refuses the familiar four-colour card scheme and any oval logo. Its colours are tangerine, mint, warm yellow and lilac. Its imagery comes from the game's own mechanics (colour cards, +2, +4, taking the stack), never from poker or casino imagery.

**Key Characteristics:**
- Three thick player cards (5px bone edge, 18px corners) in one row, each a full tap target.
- Giant plum tabular numerals sized to be read across a table.
- The plum table is the stage for the stack fan and the yellow stack total.
- Light and dark themes share the same deck: only the ground, the surfaces and the text change.
- One self-hosted variable face, Bricolage Grotesque, from 500 to 800.

## Colors

The deck is three warm, saturated card colours plus an effects-only lilac, set on deep plum and bone.

### Primary
- **Tangerine** (#ff5a1f): Aqib's card field. In dark theme also effects colour 1.
- **Sea Mint** (#2ee6a8): Ammad's card field. In dark theme also effects colour 2.
- **Warm Yellow** (#ffd23f): Tahir's card field, the +4 card, the live stack total, the New game and Confirm actions, and the dark-theme focus ring. It is the colour of action and of the stack.

### Tertiary
- **Lilac** (#b48cff): the deck's fourth colour. Its only interface use is in effects (the fourth wheel segment in dark theme); it also tints text selection.

### Neutral
- **Deep Plum** (#2a1037): the dark-theme ground and, in every theme, the ink on cards, pills, the mic-on button and the yellow actions.
- **Bone** (#f6f1e8): the light-theme ground, the dark-theme text, card edges, pills and the +2 card face.
- **Table Plum** (#3d1c4e): the stack table in both themes, and the button and dialog surface in dark theme.
- **Blush Paper** (#ede3e9): the button and dialog surface in light theme.
- **Dusk Muted** (#624b69 light / #d6c1dc dark): instructions, empty states, the past-games preview and timestamps.
- **Heather Line** (#806687 light / #a883b2 dark): 1px borders on buttons, pills, the past strip and list dividers.
- **Violet Focus** (#651a84): the light-theme focus ring. Dark theme uses yellow instead.
- **Warning Wine / Warning Peach** (#7b3156 light / #ffca99 dark): storage and history failure notes.
- **Light-theme effects** (#cc410b, #147451, #946100, #8152ce): darker tangerine, green, ochre and violet that replace the deck colours on bone ground in effects.

### Named Rules
**The Same Deck Rule.** Player card fields, their plum ink and the bone edges are identical in light and dark themes. Only the ground, surfaces, lines and text swap.

**The Plum Table Rule.** The stack table is table plum with bone text in both themes. On a bone page it reads as a dark table set on light paper.

**The Fourth Seat Rule.** When four deck colours appear together, the fourth is lilac or violet, never blue, and tangerine stays orange, never pure red. Lilac is reserved for effects and selection.

## Typography

**Display Font:** Bricolage Grotesque (self-hosted variable woff2, weights 500 to 800, with system-ui, sans-serif)
**Body Font:** Bricolage Grotesque
**Label/Mono Font:** none distinct

**Character:** A single heavy, slightly quirky grotesque does everything. Weight carries the hierarchy: 800 for numerals, headings and controls, 700 for secondary figures and 500 for running text.

### Hierarchy
- **Display** (800, clamp(3.75rem, 23vw, 9.25rem), 0.95): the win numeral on each player card. It steps down at 2, 3 and 4 digits so it never overflows.
- **Headline** (800, clamp(2.5rem, 10.8vw, 4.25rem), 1.08): the "Stack Up" wordmark in the header.
- **Stack total** (800, clamp(2.45rem, 12vw, 4.6rem), 1): the live stack number, set in yellow on the table.
- **Title** (800, 1.5rem, 1.08): section headings (Past games, Recent activity, the dialog). The table's "Live stack" heading uses the same weight at 1rem.
- **Body** (500, 1rem, 1.4): hints, status and history text. Reading text stays at 16px on mobile.
- **Label** (700, 0.875rem, 1.4): the past-games preview and the mic On/Off state. The "drew N" line on cards uses 700 at clamp(0.85rem, 4.1vw, 1.375rem).

### Named Rules
**The Counted Numbers Rule.** Every figure that counts (win numerals, drawn counts, the stack total and game number) uses tabular, lining figures so that roll-up effects and changing values never shift sideways.

## Layout

The page is a single column with a maximum width of 53rem and 1rem side gutters that respect safe-area insets. It is designed portrait-first at 390x844. From top to bottom:
1. the header (wordmark left, Game N pill right, 1.65rem below)
2. a three-column card row (equal columns, card gap clamp(0.5rem, 2.2vw, 1.25rem), cards at least 18.75rem tall)
3. the standing line
4. the two-column table (fan, then readout split by a 1px line)
5. the past-games strip
6. a toolbar of 56px controls laid out as an auto-fit grid of tracks at least 80px wide with 0.5rem gaps
7. history below the fold

At 44rem and wider, cards grow to 19.5rem and the table gets wider side padding. Below 22rem, toolbar buttons tighten. There is no horizontal scroll from 320px to 1440px. Layers are fixed at three levels: base 0, effects 10, dialog 20.

## Elevation & Depth

Depth is physical and soft, like cards sitting on a table. Player cards cast a soft blurred drop shadow. The table is sunk with an inset shadow. Fan cards and flying cards cast their own soft shadows. The leading player's card is raised 12px. Controls stay flat and signal state with inset rings, not lift.

### Shadow Vocabulary
- **Card rest** (`box-shadow: 0 .38rem .75rem var(--shadow)`): player cards.
- **Table well** (`box-shadow: inset 0 2px .5rem var(--shadow)`): the stack table.
- **Fan card** (`box-shadow: 0 .3rem .65rem #0008`): cards in the stack fan.
- **Flying card** (`box-shadow: 0 .5rem 1.5rem var(--shadow)`): the effect card that lands on the fan.
- **Hover ring** (`box-shadow: inset 0 0 0 1px currentColor`): controls on hover.
- **Pressed ring** (`box-shadow: inset 0 0 0 2px currentColor`): controls while pressed.

The shadow tint is `#0004` in light theme and `#0007` in dark theme.

### Named Rules
**The Leader Lifts Rule.** At rest, only the leading card rises (12px, with a LEADS pill). No other element uses lift to show state; effects may move cards while they play.

## Shapes

All shapes are rounded rectangles in a 5:7 playing-card ratio or soft-cornered panels:
- 18px corners on player cards, the table and the dialog
- 0.8rem corners on buttons and the past strip
- 0.55rem corners on pills
- 0.5rem corners on fan cards
- 0.3rem corners on the past-games marker

Card edges are thick and bone (5px on player cards, 2px on fan and effect cards). Everything else uses 1px heather lines. Chevrons are drawn as two-sided bordered squares rotated 45 degrees. Circles appear only where they are functional: the effects wheel and the live mic dot.

## Components

### Buttons
Heavy, plain and tactile.
- **Shape:** gently rounded (0.8rem) with a 1px line border. Every button is at least 44px; toolbar buttons are 56px.
- **Default:** a surface fill with text-colour ink and an 800-weight label. A Phosphor icon (18px, as a mask in currentColor) sits before the label.
- **Action:** yellow fill with plum ink. Used for New game and Confirm.
- **Mic on:** bone fill with plum ink, a filled microphone icon, and "On" preceded by a small green live dot. The off state uses the slashed microphone icon and the default fill.
- **Hover / Focus / Pressed:** a 1px inset currentColor ring on hover and a 2px ring when pressed, both easing in over 180ms. Focus is a 3px outline offset by 3px, violet in light theme and yellow in dark. Transitions are suspended while an effect runs.

### Pills
- **Style:** bone fill, plum 800-weight text, 1px line border, 0.55rem corners. Used for the Game N counter and the LEADS state tag.

### Player Card (signature)
A thick card in the player's colour.
- **Structure:** bone 5px edge and 18px corners. The generated face art (`assets/cards/face-*.webp`) bleeds 6% past the edges. The name sits at the top, then the giant numeral, then "drew N".
- **Interaction:** the whole card is a button that adds a win. On hover the edge turns plum; when pressed the edge turns plum and the card dims slightly (brightness 0.92).
- **Leader:** raised 12px with a LEADS pill at the top.
- **Forced colors:** the art is hidden and system colours draw the border.

### Stack Table and Fan (signature)
- **Table:** table-plum panel with bone text, an inset well shadow and 18px corners. Fan on the left, readout on the right, divided by a 1px heather line.
- **Fan:** 5:7 cards with 2px bone edges, each rotated and offset. The +2 card is bone and the +4 card is yellow, both using the generated art. An empty table shows a single dashed, tilted card outline.
- **Readout:** the "Live stack" heading, the yellow stack total and a voice hint.

### Past Games Strip
A 54px row with a 1px line and 0.8rem corners. It shows the bold "Past games" label, a muted 700-weight preview of the latest games and a chevron, and links to the full history list below. In that list, each game is a details row with a small plum marker whose chevron rotates from 45 to 135 degrees when the row opens.

### Dialog
Surface fill, 1px line, 18px corners and 1.2rem padding, at most 25rem wide, over a plum-tinted backdrop. Cancel and the yellow Confirm button sit side by side.

### Effects
The stack lands as a flying card with a four-colour wheel (730ms, cubic-bezier(.17,.7,.24,1)). When the stack is taken, small card backs fly into the taker's card (360ms ease-in-out, staggered 40ms), the taker's card shakes, a rim pulses, and the drawn count rolls up. The landing card flips in with a slight perspective turn and scales with the stack size. With reduced motion, each cue becomes an opacity fade of about 250ms.

## Do's and Don'ts

### Do:
- **Do** give each player a full card in their own deck colour (tangerine, mint, yellow) with plum ink and a 5px bone edge, in both themes.
- **Do** keep the stack on the table-plum panel and set its total in yellow.
- **Do** use yellow for the one forward action on a surface (New game, Confirm).
- **Do** use tabular lining figures for every count.
- **Do** keep controls at 44px or larger (56px in the toolbar), with 3px focus outlines and inset hover and pressed rings.
- **Do** draw imagery from the game's own mechanics: colour cards, +2, +4, card backs and taking the stack.
- **Do** give every effect a reduced-motion fade.

### Don't:
- **Don't** put red, yellow, green and blue together; the fourth deck colour is lilac or violet.
- **Don't** use an oval logo, an oval badge or any UNO name or mark on cards or branding.
- **Don't** use poker or casino imagery: felt green, chips or French-suited decks.
- **Don't** use lilac outside effects and selection.
- **Don't** raise any element at rest except the leading card; controls show state with rings and fills, not lift.
- **Don't** introduce a second typeface.
