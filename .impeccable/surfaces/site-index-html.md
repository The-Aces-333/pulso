---
version: 1
slug: "site-index-html"
primary_target: "site/index.html"
related_targets: []
---

# Surface: site/index.html (Pulso home)

Mode: Read. Visitor: a CS student or developer catching up between tasks, several times a day, desktop and phone. Job: know in two minutes what launched, shipped, got published and is being talked about; open the originals. Proof/content: live data.json (~280 items/24 h, 9 sections, 4 kinds, trends, sources). Constraints: static page, English UI, headlines in source language, no fabricated metrics.

Memorable moment: a black front page whose lead is the story most outlets are carrying right now, under a running ticker of the latest headlines.

History: the first build put a scrubbable per-minute barcode in the band. The user rejected it on 2026-11-30 as unintuitive and asked for a breaking-news ticker; they kept pure black and white and declined an accent colour. The world below is the revised contract.

## Direction contract

THESIS: Tech news as a pure black-and-white data front page: the story most outlets carry leads at poster scale, everything else is ranked or timed, and every figure is a real count. It refuses the card dashboard and the dark panel with a neon accent.

OWN-WORLD: Pure #000 and #FFF only; no greys, no opacity tints, no colour, no shadows, no radii. 1px hairline rules and grids. Black band (masthead, ticker, front page, numbers) above a white reading column. Archivo with its width axis for headlines and body (condensed at display sizes); Martian Mono for data, times, counts and labels. Active state is always an inversion.

STORY: The reader scans the ticker, reads the lead and six runners-up, sees which sections are busy and which names are rising, then continues with ranks 8 onward and the hourly timeline, which marks where they stopped last visit.

FIRST VIEWPORT: Strip (wordmark, edition No., updated, next run, search). Ticker row: inverted LATEST label plus the 18 newest headlines with times, running, pausing on hover or focus. Front: left, rank 01 with outlet count, lead headline at 34-66px condensed, its summary and meta, then six runners-up in a 3x2 hairline grid; right column 360px: last-24-hours totals grid, horizontal bars by section (click filters), trending names with rise and count.

FORM: Ryoji Ikeda datamatics field (dealt challenger leading the bolder re-roll, chosen by the user), revised after user feedback from barcode to data front page; raises kept: edition numbers from the ice press, fixed single roles for inversion. seed:2510601bfd7a6e41

SIGNATURE INTERACTION: the ticker runs the latest headlines and stops under the pointer; every bar, trend and section in the band filters the reading list below and scrolls to it. Motion is limited to the ticker belt and the LATEST square blinking in hard steps; reduced motion makes the ticker a static scroller.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
