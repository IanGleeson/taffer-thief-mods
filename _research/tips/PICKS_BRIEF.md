# Picks check: brief for the verification workers (2026-12-18)

We are adding PLAY TIPS, LANDMARK ICONS, a MINI BESTIARY and a little LORE to the Maps and Notes mod (Thief Gold Remastered): 16 hand-drawn map pages ("map fragments", one per mission, each drawn by an in-world maker) and 34 "treasure notes" (found or bought readables, each pointing at one loot secret). Work in the git worktree `D:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/mods-src-tips` (branch maps-notes-tips-lore). READ-ONLY apart from your own output file. Do not touch `D:/.../mods-src` (the user's checkout).

## The user's rules
- Map tips: vague but useful, in the page maker's own voice, matching the game's phrasing (vanilla map scribbles like "ARROW CACHE - PICK UP EN ROUTE", "SECRET DOOR???"; Hammerites thee/thou; thieves "sez/reckon/ain't"). Not too clear or easy, never useless.
- Notes: may be direct.
- Skip any tip the game already hints (briefing, objectives, a readable, a shop tip, the vanilla map). Research files mark these [game].
- Landmark icons go mostly on the BIG, confusing levels. They are drawn icons (from the level's own object models or hand-drawn shapes), never in-game screenshots.
- A landmark next to a treasure note's loot is drawn only "sometimes" (only when it's a turning point, not the loot spot itself). Map pages must never hint the same secret a note hints.
- Some lore may go on maps; most goes in notes. Lore must not contradict canon or the official Remastered campaign The Tarnished Mirror (set after T1: Truart is "newly appointed Sheriff", Mechanist pamphlets, "thy prophet Karras"). In T1 missions: nothing Mechanist, Truart never sheriff, Constantine no twist before Escape!.

## Inputs
- Tips research: `_research/tips/tips_A.md` (missions 1-7, 9), `_research/tips/tips_B.md` (10-17, full Undercover disguise rules). Lore: `_research/lore/lore_links.md`. Secrets: `_research/secrets/SECRETS_LIST.md` (which loot each treasure note covers: column TN).
- Object tables (every placed object: oid, name, archetype chain, model, x y z, on_page = inside the map page's drawn area): `_research/tips/objs/miss<N>.tsv`. Query tool: `python _research/tips/objscan.py <N> <regex> [regex...]` prints matching rows (regex over name + archetypes + model, case-insensitive). Note: one object can be several difficulties' worth; difficulty-only objects aren't flagged.
- What each page draws (room names in the 'you are here' table; the rest of the level is NOT on the page):
  - 1 Training: Combat, Porch, ShootingArea, PartnerRooms, Hearing, TableArea, SparringArea, Movement, PortArea
  - 2 Bafford: basement, cellars, South Street, Well Shack (servant Hettie's plan)
  - 3 Cragscleft: Upper, Barracks, Quarters, Messhall, Foyer, Entrance, Shrine/HolyPlace, UpperQuarry, SecretGrotto. NO mines, NO cell blocks/yard (prisoner Dikket's charcoal, misspelt capitals)
  - 4 Bonehoard: Octagon10, BurrickTunnels, North (grave robber Adolpho)
  - 5 Assassins: the Ramirez estate, yards, house floors, Counting Room, Burrick Pit, Hightowne (builder's plan + a thief's red pencil)
  - 6 Sword: Constantine's house floors, garden, outside (brown ink on blue paper)
  - 7 Haunted Cathedral: De Perrin St quarter: TorcResidence, MagicArea, SewerCanal, MarketArea, ResidentialArea, MarketSewerChamber (Census Bureau printed plan + a thief's warnings)
  - 9 Lost City: central city: UpperCity, Caverns, Library, Resident, Marketplace + more (explorer, brush ink on a glyph map)
  - 10 Undercover: SparringRoom, Crypts, StorageRight, Inquisitor (crib by an ex-novice)
  - 11 Return: Cloister, St_Tenors, Tunnels, St_Vales, St_Jenels, Bathhouse (a Hammer brother's plan of the winter passages)
  - 12 Escape!: Lair (caves) + FirstFloor (scrawled on a beast's book page)
  - 13 Bedfellows: the whole temple + EastStreets, CentralStreets, WestStreets, Graveyard (a Hammer novice)
  - 14 Maw: Stairway, BottomOfSlope, IceSlides, ByTheTree, ByBridge, TreeLand, RitualPit (scholar's damp journal)
  - 15 Guild: ReubenStreets, RBasement, R1stFlr, R2ndFloor, Donal floors, DonalStreets, DonalBasement, NMSmRoom, NMLgRoom, SMSewer (two houses seen through windows; some guesswork)
  - 16 Mage Towers: all grounds, the towers, Great Hall, library (garden designer's plan)
  - 17 Song: caves round Giry's home: CavernsOutside, GiryCavern, LakeCavern, CraymanCavern, GiryHome, HermitCavern, HermitHome, TalismanCavern, Sewer, OHBasementEntrance (one of Captain Colliard's men)
- The page scripts (what's already written/drawn on each page): `mapfragments/art_src/m<N>_*.py` (labels and notes are string literals). Existing notes' texts: `treasurenotes/art_src/tools/design.py` (NOTES list; ids like '2a').
- Game text (all readables, briefings, voice lines): `base.kpf` -> localization/loc_english.txt (zip). Python: `zipfile.ZipFile(GAME+'base.kpf')`, find the name ending loc_english.txt.

## The draft picks to check (from the plan agreed with the user)

### Mini bestiary (one small panel per page: creature drawing + 2-3 lines in the maker's voice)
4 Bonehoard burrick; 7 De Perrin haunt; 9 Lost City fire elemental; 11 Return Hammer haunt; 12 Escape frogbeast; 13 Bedfellows bugbeast; 17 Song crayman (+ "spiders can't swim"). Check: the creature is on that page's drawn area (on_page), its model name, and each claimed behaviour/weakness (tips files + wiki). Suggest a better creature for a page if one fits better.

### Map tips (draft wording, rewrite in the maker's voice if needed)
- 2 Bafford: basement guards attack on sight ("Below stairs they'll not ask your business"); throne sergeant's gong ("Sarge has a gong. Mind it.") - is the throne room even on the page? If not, drop.
- 3 Cragscleft: periscope eyes alarm only in their light (2 SecCamera2 on page). Yard/mines tips are OFF the page: replace with barracks/quarry/shrine-area tips if any.
- 4 Bonehoard: darker/hollow floor tiles = traps; "Hammer-built" (9 HammerStatue on page).
- 5 Assassins: metal ramp/bridges loud, moss it; gravel carries (are ramp/gravel on the page?).
- 6 Sword: wall glyphs wake the stone heads; grass tunnels quiet.
- 7 De Perrin: power boxes light streets and sewers too (less dark).
- 9 Lost City: rooms light up when entered and show burricks; behind the dark gate there's no way back.
- 10 Undercover crib: real rules: barracks warning once ("Novices not suffered in the barracks. They tell thee once."), never past the red inverted hammer, hands at thy sides where seen. Replace the invented line "a novice with a broom is never asked why he came".
- 11 Return: "The dead climb no ladder."
- 13 Bedfellows: Hammers are allies tonight; walk on the fallen banner (main hall tile loud).
- 15 Guild: numbered sewer doors 66 / 38 / 47 (are these doors on the page? find door objects/numbers).
- 16 Mage Towers: hedges carry your weight.
- 14 Maw: blue crystals - game already says it -> skip.

### Landmarks (big levels first; give oid, archetype, model, position, on_page; prefer distinctive things)
12 Escape: red four-way junction, skeleton in the grey tunnel, big-tree cave, treehouse, spider pit (Keepers' Chapel "easy path" route). 15 Guild: numbered sewer doors, roulette wheel (Wheel 52 on page), door signs. 9 Lost City: Keeper campsite, obelisk, rock pillars (page already has idol, lava, tent, beast, spider, flame icons). 4 Bonehoard: octagonal tower, Guardian statues, Three Pillar Room. 13 Bedfellows: Element Pit stairs, raft dock, overturned pew. 17 Song: bone pile by the pool, the hermit's shack, the Keeper shrine. 11 Return: St Tennor's forge, the Lunar Pool (St Jenel's), the Fountain Room. 16 Mage Towers: a mark per tower, hedge mazes. 3 Cragscleft: shrine font? (mines are off page). 7 De Perrin: street signs, broken wagon, leaning tower near the start. Small levels (1, 2, 5, 6, 10): at most 1-2 (Undercover gate stone brothers = HammerStatue; Bafford gongs; Assassins ramp).
For each landmark also note whether a treasure note's loot sits AT it (then mark "note loot here").

### Lore
Maps: 7 "to Shalebridge" off the north edge; 9 title block "drawn for Lord Gervaisius"; 10 Markander succession margin naming Karras; 13 "the Truart bell" on the bell tower (is there a bell/bell tower on the page?); 4 "Hammer-built"; 3 Dikket heretic line on Karras (optional, medium risk).
Notes: 2a + Karras paid Bafford (unused line TH106810 "Some Hammerite named Karras offered Bafford something in exchange for him"); 5a + young Truart at dinner; 9c + Gervaisius pays for masks; 13a + Truart bell P.S.; 15b + Basso's out; NEW 3d Basso's sister (Jenivere + direct tip); NEW 10a novice letter (rules + Markander succession gossip); Song Expert tower-guard warning (new 17c or into 17b).
Check each against canon/game text and the existing note's writer (does it fit who wrote it and when?).

## Your output
One markdown file (path given in your task). For each mission: a table of verified picks (kind, item, final draft wording in the maker's voice, object ids/positions/model, on_page, sources, status OK / CHANGED / DROP with reason), then any better replacements you found (especially landmarks on big levels and creature choices). Keep wording free of AI-isms: no quip endings, no dash asides, no rule-of-three, plain in-world voices. Final message: the 5-10 most important changes vs the draft and the file path.
