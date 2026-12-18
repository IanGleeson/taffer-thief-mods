# Two map pages per mission: split specs for the rollout (2026-12-18)

Read first: `_research/tips/TWO_MAPS.md` (the plan) and the two finished pilots: mission 3 (`m3_mines.py` A, `m3b_barracks.py` B)
and mission 5 (`m5_streets.py` A, `m5b_assassins.py` B) in `mapfragments/art_src/`.

## Rules for every mission
- Page A = the early part, an outsider's view, map page 0, SOLD by the fence (Training and Escape! have no shop: both found).
  Script `m<N>_<name>.py`, saves `out/m<N>_frag.png`. Page B = a later part, an insider's plan, FOUND as a scrap in the
  early part of the level. Script `m<N>b_<name>.py`, saves `out/m<N>b_frag.png`. Exactly one file must match each of the
  globs `m<N>_*.py` and `m<N>b_*.py` (use `git mv` to rename; don't leave the old file).
- Where our current page already shows the area of one page, it becomes that page (rename with `git mv`); split it where
  it shows too much. Keep the user-approved content (tips, landmarks, bestiary entries, lore lines, doodles); move each
  item to the page that draws its place. Don't drop approved content; if something truly fits neither page, report it.
- PICTURES (user): every picture goes on the page that shows the place it was taken, or at least the appropriate page.
  Redraw a picture in the new maker's hand/ink if it moves to a page by another maker (see how m3_mines.py redraws the
  old chapel from `shots/styled/48_font_prisoner.png` with `shotart.cut_image(..., ink, ...)`).
- A new page has its own maker (who drew it, why, on what paper, in what hand), unlike the other page of the mission and
  unlike the vanilla map. Read the docstrings of the existing page scripts first; the kit is `styles/kit.py` (papers,
  pens, marks, Layout), `styles/icons.py`, helpers in `styles/helpers_*.py` and `styles/tips_*.py` (use them, don't edit).
- Use the level data the way the other pages do (`frag.Mission(n)`, `M.select(rooms=..., z=..., medium=...)`,
  `frag.Panel`, `P.mask`, `pen.walls`, `S.levels`, `S.Layout`). IMPORTANT: herezones.py finds the drawn floor only through
  `Panel.mask` calls. If you build a drawing another way (like m5_streets.py's lowest-floor masks), also call
  `P.mask(those_polys)` once (result unused) so the 'you are here' zones see it.
- Don't mark the loot or secret that a treasure note owns (`treasurenotes/art_src/tools/design.py`, notes `<N>a..d`).
- Map tips stay a bit vague, in the maker's voice. No AI-isms: no quip endings, no dash asides, no rule-of-three lists, no
  marketing tone.
- Shared code stays untouched (kit.py, icons.py, helpers_*.py, bestiary.py, tips_a..f.py, frag.py, herezones.py,
  package_pages.py, mapfiles.py). New helpers go in YOUR new file `styles/tips_<letter>.py` (letter given in your brief).
  Prefer the existing fonts; if you need a new one, take an OFL/Apache font from Google Fonts into `fonts/` and add a line
  to `fonts/FONT_SOURCES.txt`.
- Preserve each file's line endings (read with newline='' and write back the same); check with `git ls-files --eol`.
- Run each page with `C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe <script>` from `mapfragments/art_src`.
  Look at every output whole and in full-size crops (your own scratch folder). Don't run herezones.py or
  package_pages.py; don't write into pages/ or intrface/; don't commit; don't use the game or the PC's screen/input;
  don't start ComfyUI.
- REPORT per mission: what each page draws and who drew it; what moved; the page B scrap spot (in the early area:
  [x, y, z (surface top = object z + model max z via `styles/vignette.py` model_polys), heading] or
  [x, y, z, heading, "floor"]; objects in `_research/tips/objs/miss<N>.tsv`); a page A spot too if the current one doesn't
  suit page A (the current spots are in package_pages.py F); titles, shop descriptions and scrap notes for both pages
  (style of package_pages.py); the map-order keys (the game's pages are key page x 100; vanilla page lists below).

## Vanilla pages (thief.kpf intrface/missN/pageNNN; contact sheets in the session scratchpad vmaps/m<N>.png)
1: p1 compound. 2: p1 manor 1st floor + approach, p2 2nd floor. 4: p1 halls/vaults schematic. 6: p1 outer wall + "GARDEN?".
7: p1 street map with shop icons. 9: p1 pictorial glyph page. 10: p1 upper floor, p2 lower floor, p3 basement, p4 "location
unknown". 11: p1 cathedral, p2 outer buildings. 12: p1 = the Sword's exterior page reused. 13: p0 "location unknown"
(ours replaces it), p1-p3 temple floors, p4-p6 caves (held back until found). 14: p1 picture page. 15: p0 copy of p2, p1
restaurant/basement, p2 middle sewer, p3 lower sewer, p4 north basement/upper sewer, p5 upper sewer, p6 Reuben's, p7
Donal's. 16: p1 grounds, p2 keep 1st floor + lower library + dungeon, p3 keep 2nd/3rd floors, p4 Fire/Air/Earth towers
(held back). 17: p1 caves pictorial, p2-p5 opera basement/1st/2nd/3rd (held back).

## Per mission
| n | Page A (sold, early) | Page B (found, later) | Suggested keys (A, B) |
|---|---|---|---|
| 1 Training (no shop: both found) | the sparring yard and the hall past the portcullis (our page's plan, partner's rooms left out as now) | THIN: the novice's next drill-book leaf: the first halls / lesson 2 (the lock lesson drawings move here) and the obstacle course or library as he'd note them | 50, 150 |
| 2 Bafford | NEW: the street, the sewer and the well into the cellars (the way in), an outsider's drawing | our page: Hettie's cellars (found in the sewer/well area) | 40, 60 |
| 4 Bonehoard | NEW: the entrance and the upper vaults/halls (e.g. an old Hammer builders' survey or a sexton's plan; not Felix's crew, who write note 4a) | our page: Adolpho's burrick tunnels (found in the upper vaults) | 50, 150 |
| 6 Sword | split ours: the grounds and gardens (vanilla only says "GARDEN?") and the ground floor | split ours: upstairs and the top floor (the same thief's other sheet, found on the ground floor) | 50, 150 |
| 7 De Perrin | split ours: the west part (De Perrin St, Rubin St) as Census sheet 14 | split ours: the east part (canal, market side) as Census sheet 15, found in the west part | 150, 160 |
| 9 Lost City | split ours: the upper city (way in, houses, market, library) | split ours: palace, civic halls, tower, the idol, lava caves (Sangar's own sheet, FOR LORD GERVAISIUS, found at the porters' camp / early) | 150, 160 |
| 10 Undercover | THIN NEW: the temple's front as an outsider sees it (the street, the front gate, the foyer, the gate's stone brothers) | our page: the ex-novice's crib of the crypts | 50, 450 |
| 11 Return | THIN NEW: the way in from the street to the cathedral grounds | our page: the winter passages | 50, 250 |
| 12 Escape! (no shop: both found) | our page: the caves under the house (found near the cell) | NEW: the changed house above, as someone inside it saw it (found late in the caves) | 50, 150 |
| 13 Bedfellows | our page: the west way into the temple | THIN NEW: where the beasts took the brothers (toward the caves), as far as a novice knows; placed before the game's held-back cave pages | 50, 350 |
| 14 Maw | split ours: the scholar's first leaf (the door, the stair, ice and fire) | split ours: his later leaf (cocoon caves, the great tree, the pit), found partway down | 50, 150 |
| 15 Guild | split ours: Reuben's house | split ours: Donal's house (found in the early part) | 650, 750 |
| 16 Mage Towers | split ours: the gardens (the garden designer) | split ours: the Water Tower floor by floor (its section becomes a full page; HERE_EXTRA moves with it), found in the gardens | 150, 350 |
| 17 Song | split ours: his first field-book leaf (cellar door to the shrine, stations 1-4) | split ours: the second leaf (deep water to Giry's, stations 5-8), found along the first leaf's route | 150, 160 |
