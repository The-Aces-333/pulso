---
name: Pulso
description: The last 24 hours in tech as a pure black-and-white data front page.
colors:
  ink-black: "#000000"
  paper-white: "#ffffff"
typography:
  display:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "clamp(34px, 4.3vw, 66px)"
    fontWeight: 800
    lineHeight: 0.98
    letterSpacing: "-0.015em"
    fontVariation: "'wdth' 72"
  headline:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "30px"
    fontWeight: 800
    lineHeight: 1
    fontVariation: "'wdth' 75"
  title:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "21px"
    fontWeight: 650
    lineHeight: 1.22
  title-small:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "17px"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
  body-lead:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.45
  wordmark:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "19px"
    fontWeight: 800
    fontVariation: "'wdth' 112"
  numeral:
    fontFamily: "Martian Mono, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "30px"
    fontWeight: 300
    lineHeight: 1
    letterSpacing: "-0.03em"
    fontFeature: "'tnum'"
    fontVariation: "'wdth' 87.5"
  label:
    fontFamily: "Martian Mono, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "12px"
    fontWeight: 400
    fontFeature: "'tnum'"
    fontVariation: "'wdth' 87.5"
  label-small:
    fontFamily: "Martian Mono, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "11px"
    fontWeight: 400
    fontVariation: "'wdth' 87.5"
rounded:
  none: "0px"
spacing:
  gutter: "clamp(16px, 3vw, 40px)"
  row: "12px"
  cell: "16px"
  block: "30px"
  section: "56px"
components:
  toggle:
    backgroundColor: "{colors.paper-white}"
    textColor: "{colors.ink-black}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "7px 8px"
  toggle-active:
    backgroundColor: "{colors.ink-black}"
    textColor: "{colors.paper-white}"
  toggle-band:
    backgroundColor: "{colors.ink-black}"
    textColor: "{colors.paper-white}"
    typography: "{typography.label}"
    padding: "7px 0"
  toggle-band-active:
    backgroundColor: "{colors.paper-white}"
    textColor: "{colors.ink-black}"
  search-input:
    backgroundColor: "{colors.ink-black}"
    textColor: "{colors.paper-white}"
    rounded: "{rounded.none}"
    height: "30px"
    width: "260px"
    padding: "0 10px"
  search-input-focus:
    backgroundColor: "{colors.paper-white}"
    textColor: "{colors.ink-black}"
  rank-chip:
    backgroundColor: "{colors.paper-white}"
    textColor: "{colors.ink-black}"
    rounded: "{rounded.none}"
    width: "44px"
    padding: "3px 0"
  ticker-label:
    backgroundColor: "{colors.paper-white}"
    textColor: "{colors.ink-black}"
    typography: "{typography.label}"
    padding: "12px 18px"
  button-more:
    backgroundColor: "{colors.paper-white}"
    textColor: "{colors.ink-black}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "14px"
  button-more-hover:
    backgroundColor: "{colors.ink-black}"
    textColor: "{colors.paper-white}"
---

# Design System: Pulso

## Overview

**Creative North Star: "The Data Front Page"**

Pulso prints the last 24 hours of tech as a newspaper front page set in a datamatics field: pure black and pure white, nothing between. The story most outlets carry leads at poster scale in a condensed grotesque; everything else is ranked, counted or timed in a narrow monospace. Every figure on the page is a real count from the data.

The page has two grounds. A black band (masthead strip, running ticker, front page, numbers column) sits above a white reading column (filters, ranked list, hourly timeline). The two grounds are the same two values swapped, so the colour of a surface tells you where you are, never what matters. Emphasis comes from scale, weight, width and inversion.

Structure is drawn, not stacked: 1px hairline rules and grids divide everything, corners are square, nothing floats. Density is high but legible; motion is limited to the ticker belt and one blinking square.

**Key Characteristics:**
- Two values only: #000 and #FFF. No greys, no opacity tints, no accent colour.
- Archivo with its width axis for words; Martian Mono for numbers, times and labels.
- 1px hairline rules and grids; square corners; no shadows.
- Selection and pressed state are always a full inversion of the local ground.
- A running ticker of the latest headlines under the masthead.

## Colors

A strict two-value palette; the grounds swap, the values never change.

### Neutral
- **Ink Black**: ground of the band (masthead, ticker, front page, numbers column), the since-last-visit bar, the "you stopped here" marker and the footer; text and rules on the white reading column.
- **Paper White**: ground of the reading column; text, rules, bars and the rank chip on the black band.

### Named Rules
**The Two Values Rule.** Only #000 and #FFF exist. No grey text, no translucent fill, no tinted surface, no accent hue. The user declined an accent colour; a de-emphasised item drops weight (read rows fall to weight 420), it does not turn grey.

**The Inversion Rule.** Pressed, selected, hovered controls and focused inputs swap ground and figure: on black they turn white with black text, on white they turn black with white text. Text selection inverts the same way on each ground. Links are the exception: they answer hover with an underline.

## Typography

**Display Font:** Archivo (with Helvetica Neue, Arial, sans-serif), variable width 62-125, weight 100-900
**Body Font:** Archivo, normal width
**Label/Mono Font:** Martian Mono (with ui-monospace, SF Mono, Menlo, Consolas, monospace), set at width 87.5 with tabular numerals

**Character:** A condensed heavy grotesque shouting the lead against a narrow, quiet monospace that does the counting. The width axis carries hierarchy: condensed for display, normal for reading, extended only for the wordmark.

### Hierarchy
- **Display** (800, clamp 34-66px, line-height 0.98, width 72, balanced wrap): the lead headline only, one per page.
- **Headline** (800, 30px / 24px under 820px, width 75, uppercase, line-height 1): section heads in the reading column ("Top stories", "Timeline"), ruled underneath at 2px.
- **Title** (650, 21px / 18px under 820px, line-height 1.22): ranked headlines; runners-up use 19px (17px on phone). Timeline rows use 600 at 17px, line-height 1.3.
- **Body** (400, 16px, line-height 1.5, max 68ch): summaries; the lead summary is 18px / 1.45 at 62ch; timeline summaries are 15px clamped to two lines.
- **Numeral** (Martian Mono 300, 30px / 26px on phone, letter-spacing -0.03em): the totals grid only.
- **Label** (Martian Mono, 12px; 11px for item meta and small notes): ranks, times, counts, source names, filter labels, masthead meta. Sentence case; weight 600-700 marks the key figure in a label.
- **Wordmark** (Archivo 800, 19px, width 112): "Pulso" beside its barcode mark.

### Named Rules
**The Words Versus Figures Rule.** Archivo sets words a person reads; Martian Mono sets anything counted, timed or ranked. A figure the page computes (rank, count, time, edition) never appears in Archivo; numbers inside headlines stay in the headline face.

**The Width Carries Rank Rule.** The narrower the Archivo, the louder the line: 72 for the lead, 75 for section heads, normal width for reading.

## Layout

The black band runs full width. Its front page is a two-column grid: stories on the left, a 360px numbers column on the right, split by a 1px white rule. The lead sits in a 44px rank column plus text (max 1000px); six runners-up follow in a 3x2 hairline grid. The reading column below is a 220px sticky filter rail plus a reading measure up to 760px, 56px apart, max 1180px.

Horizontal padding is the fluid gutter (clamp 16-40px). Vertical rhythm: about 30-34px around blocks, 56px between reading sections, 12-20px inside list rows. Ranked lists hang their numbers in a 44px column (32px on phone); timeline rows hang the time in a 52px column (44px on phone). Hour headings stick to the top while their hour scrolls.

Responsive: under 1100px the numbers column drops below the stories and reflows into two columns, with totals in a 4-up row. Under 820px the strip wraps, runners-up stack, the filter rail becomes a horizontal scrolling strip of hairline cells, and the reading column goes single.

## Elevation & Depth

None. The system is flat: no shadows, no layering, no translucency. Depth is replaced by ground: black band above, white column below, and inversion for anything active. The only layering is functional stickiness (filter rail, hour headings), which carries a solid ground and a hairline, never a shadow.

### Named Rules
**The Drawn Not Lifted Rule.** Separation is a 1px rule in the opposite value. Section heads take a 2px rule; nothing else is heavier.

## Shapes

Every corner is square (0px), including inputs, which reset the browser radius explicitly. Form is built from hairline grids: cells share borders, the outer edge of a grid is either ruled or left open into the gutter. Solid rectangles are reserved for meaning: the inverted rank chip, the LATEST label, section bars, the blinking 7px square. Bar tracks carry a 1px dotted midline so an empty bar still reads as a scale. The wordmark is a ten-stroke barcode glyph at 22x16px.

## Components

### Buttons and toggles
Flat cells that invert.
- **Shape:** square, full-width cell, label left and count right.
- **Filter toggle (white ground):** black label on white, 7px 8px padding, 1px black rule below; hover or pressed inverts to white on black.
- **Band toggle (black ground):** bars and trends; hover or pressed inverts to black on white. Section bars extend the inverted area with a 4px white outline; trend rows gain 8px side padding when inverted.
- **Segmented control:** kind (2x2, 4-up on phone) and window (3-up) as hairline grids of centred cells, same inversion.
- **Show more:** full-width 1px black outlined cell, 14px padding, mono 12px; hover inverts.
- **Focus:** 1px solid outline in the current text colour, offset 2-3px.

### Inputs / Fields
- **Style:** search field 260px x 30px (160px on phone), black ground, white 1px border, white text and placeholder at full strength, square.
- **Focus:** inverts to white ground, black text and caret; no outline.

### Navigation
The masthead strip (min 52px): wordmark, then mono meta ("Edition No. MMDD-HH", "Updated", "Next run") with the figure in 600, then search pushed right. The filter rail in the reading column lists sections with live counts, then kind and window controls, then the RSS link.

### Ticker (signature)
A row under the strip. Left, the LATEST label inverted (white ground, black 700 mono) with a 7px black square blinking in hard steps (1.6s, steps(1)). Right, a belt of the 18 newest headlines, each a mono time in 600 plus the headline in Archivo 550 at 14px, cells divided by 1px white rules. The belt scrolls linearly at 7s per headline and pauses on hover or focus; a hovered or focused item inverts. Under reduced motion the belt stops and the row scrolls by hand.

### Front page
Rank chip "01" (white ground, black mono 13px 700, 44px wide) beside the display headline, its summary and meta. Runners-up 02-07 in a hairline grid, mono rank above a 19px title. The numbers column: a 2x2 totals grid (mono 300 numerals over 11px labels), horizontal bars by section with counts, then trending names with rise in 700 and count. Every bar and trend filters the list below and scrolls to it.

### Reading list
Ranked rows (rank, title, summary, meta) and hourly timeline rows (time, title, summary, meta), each ruled below in 1px black. Meta is mono 11px: kind in 700, section buttons, first source, outlet count, age, discussion link. The since-last-visit bar and the "You stopped here" marker are black strips on the white column; rows already seen drop to weight 420.

## Do's and Don'ts

### Do:
- **Do** use only #000 and #FFF; express emphasis through size, weight, Archivo width and inversion.
- **Do** invert ground and figure for every pressed, selected or hovered control and every focused input.
- **Do** divide with 1px rules in the opposite value; reserve 2px for section heads in the reading column.
- **Do** set numbers, times, ranks and labels in Martian Mono at width 87.5 with tabular numerals.
- **Do** set the lead in Archivo 800 at width 72, clamp 34-66px, line-height 0.98.
- **Do** keep motion to the ticker belt and the hard-step blink, and stop both under reduced motion.
- **Do** back every figure on the page with a real count from the data.

### Don't:
- **Don't** introduce greys, opacity tints, gradients or an accent colour; the user declined an accent.
- **Don't** round corners or add shadows.
- **Don't** fade a de-emphasised item; drop its weight instead.
- **Don't** set computed figures (ranks, counts, times) in Archivo or reading text in Martian Mono.
- **Don't** bring back the scrubbable per-minute barcode band; the user rejected it on 2026-11-30 as unintuitive and asked for the headline ticker instead.
- **Don't** add labels above headlines (kickers or eyebrows); the rank number and meta line carry context.
