# Two map pages per mission? Read-only pass (2026-12-18)

Idea (user): one page bought in the shop that shows an early area, one found in an early area that shows a later area.
Framing used here: the fence sells what outsiders know (the approach, the grounds, the first part); a page found
inside was drawn by someone who lived or worked there (the deep part). Most current pages are already insider
drawings of deep areas, so they become the FOUND page, and the new work is mostly new SHOP pages.

Sources: vanilla map pages from thief.kpf intrface/miss<N>/page00N.pcx (contact sheets were made in the session
scratchpad, vmaps/m<N>.png), our pages (mapfragments/art_src/pages), room-volume coverage (_research/secrets/cov2.py:
only Lost City 20%, Maw 25%, Mage Towers 7% of room volume point at no vanilla page; but room objects are large, so
"covered" often means a page location exists, not that the page draws it).

## What the vanilla maps draw, and where a second page would help

| Mission | Vanilla pages | What they show | Ours now | Second page? |
|---|---|---|---|---|
| 1 Training | 1 | the whole compound, schematic | sparring yard + partner's rooms | No (no shop before it; tutorial) |
| 2 Bafford | 2 | manor floors 1-2 with approach notes, a box for the basement | cellars (insider) | Weak: the approach is on vanilla p1 |
| 3 Cragscleft | 3 | p1 a mine-levels cartoon, p2 factory, p3 cell blocks | barracks (prisoner) | **Yes**: shop = the mines in detail (vanilla only a cartoon; you start there), ours = found |
| 4 Bonehoard | 1 | one schematic of halls/vaults/crypts | burrick tunnels (Adolpho) | **Yes**: shop = entrance and upper vaults (a grave robbers' sketch), ours = found in the upper vaults |
| 5 Assassins | 2 | street route + mansion outline | mansion plan | Weak: streets are on vanilla p1 |
| 6 Sword | 1 | outer wall, "GARDEN?", "INSIDE?" | the whole house, 3 floors | **Yes**: shop = grounds and gardens (vanilla just says "GARDEN?"; the stone-face pillars are there), ours = found in the gardens |
| 7 De Perrin / Haunted Cathedral | 1 | street map with shop icons | streets + houses (Census plan) | **Maybe**: ours fits the SHOP (a bought Census sheet); found = the cathedral grounds / the Keepers' way in (spoiler-sensitive, check what the mission reveals and when) |
| 9 Lost City | 1 | a pictorial glyph page, no real plan | the whole city (Sangar's) | **Yes**: shop = the way down (Caverns, 16% of room volume on no page), ours = found at the porters' camp |
| 10 Undercover | 4 | temple floors (the RS map) + "location unknown" | crypts (crib) | No |
| 11 Return | 2 | cathedral + outer buildings | winter passages | No |
| 12 Escape! | 1 | the SAME page as The Sword (Constantine exterior) | the beast caves | **Yes, but both found** (starts in a cell, no shop): caves = found in the cell area, a second found page = the changed house, found late in the caves |
| 13 Bedfellows | 7 (p0 = "location unknown") | temple floors, caves | west way into the temple | No. Note: our page 0 replaces vanilla p0 here, which is only a "location unknown" placeholder |
| 14 Maw | 1 | a picture page, no plan | the journal | No |
| 15 Guild | 8 (p0 = copy of p2) | sewers, restaurant, both mansions | the two houses at the windows | No. Our page 0 replaces vanilla p0, a duplicate of p2 |
| 16 Mage Towers | 4 | grounds, keep floors, Fire/Air/Earth towers (no Water Tower) | gardens + Water Tower section | **Maybe**: ours fits the SHOP (garden designer); found = the Water Tower floors or the keep interior |
| 17 Song | 5 | caves pictorial, opera floors 1-3 + basement | caves survey | No |

## Short list
Strong: 3 Cragscleft, 4 Bonehoard, 6 Sword, 9 Lost City, 12 Escape! (two found). Possible: 7 De Perrin, 16 Mage Towers.
Everything else keeps one page as now (bought or found per the settings).

## What it needs (not started)
- A second page index per mission past the vanilla pages (script raises map_max_page); herezones/HERE table/region
  files for two pages; the scrap/shop logic split into one sold page and one placed page; ways-to-play texts.
- New art for 5-7 pages; found-scrap spots for each found page (in-game check).
