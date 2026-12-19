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

## Decision 2026-12-18 (user): two pages on EVERY mission
Split our own page where it shows too much; new area where it doesn't; thinner second pages for Training,
Undercover, Return, Bedfellows (review those after). Training and Escape: both pages found (no shop before them).

## Plan
Phase 0, code + pilot (me, sequential): FRAGMENTS -> two entries per mission (A = shop/early, B = found/later), own
title/desc/book/spot/quest var; a second scrap archetype in the DML; page A = page 0, page B = the page after the
vanilla ones (map_max_page); herezones + HERE table + region files per page; HereTick picks the page from the box;
package_pages table; write_page for any page index; settings and ways-to-play texts; check tfengine shop.json and
co-op (TPNet pickups). CATCH: vanilla MapSupplement raises map_max_page for pages found in play (miss13 scroll,
miss17 Hermit's map; check every QUEST_DB's min/max): putting page B after them would show them early -> choose
B's index per mission (or ship renumbered copies). Pilot = Assassins (split) + Cragscleft (new area), in game.
Phase 1, split specs (me): per mission, which floors/areas go on A and B, the maker of each, a found-spot area for B.
Phase 2, art (4 workers in parallel, same rules as the tips pass): A = 2,3,4,5; B = 6,7,9,12; C = 14,15,16,17;
D = the thin four 1,10,11,13. Move each tip/landmark/bestiary/lore item to the page that draws its place.
Phase 3, integrate (me): zones for both pages, write pages, tables, texts, README, before/after sheets.
Phase 4, in game (ask first): both pages show in order, both light, shop sells A, B's scrap lies where planned.
Phase 5: review the thin four.

## Page order: Taffer's Engine 1.8.0 (v70, engine commit 58e2787, not released yet)
Mission quest values `tfe_map_order_<page> = key` (game pages have key page x 100; 150 = between 1 and 2; a page outside
the game's range shows too) and `tfe_map_hide_<page> = 1`. So: A = page 0 file, B = file after the last vanilla page, NO
renumbering; each listed at its logical key once owned; unowned ones not listed / hidden. The game's held-back pages
(miss5 p2, miss13 p4-6, miss16 p4, miss17 p2-5) stay hidden by tfe_map_hide until the game raises map_max_page (track the
game's own max: a change we didn't write = the game's). Fallback without the engine (docs: do both): min 0 for A, max raised
for B (then the held-back pages show early in those four missions). Bedfellows bug: vanilla min is 0, so our page 0 shows
unbought: set min 1 / hide 0 until owned.
Settings (user): configurable per page type; shop page price 200 (user).
