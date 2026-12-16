# Secrets re-check v2: missions 5, 6, 7, 9 (results_B)

Date: 2026-12-16. Read-only check. Game data comes from `mods/t1fixed.kpf` (missN.mis), `thief.kpf` (map pages) and `base.kpf` (loc_english.txt).

## How this was checked

**Data tool bug.** `mbscan_lib.chunks()` cuts every chunk 24 bytes short, because the TOC size does not include the chunk header. This drops the last record of every P$ / L$ / QUEST_DB chunk. I re-ran everything with a patched slice (`data[off:off+size+24]`) in `scratchpad/ml.py`. This bug is why results_B wrongly called `m7torc` unplaced.

**Difficulty.** "Diff" below comes from P$DiffDestr: N = Normal, H = Hard, E = Expert, "all" = no record. Objective difficulty comes from QUEST_DB `goal_min_diff_N` / `goal_max_diff_N` (0 = N, 1 = H, 2 = E).

**Map pages.** I read the vanilla map PCX pages and matched icons to world positions using:
- the drawbridge (583)
- the cathedral doors (827/830)
- the weaponsmith (244)

**TN** = already covered by one of our treasure notes.

**Source keys:**
- **KC**: Keeper's Chapel (thief-thecircle.com)
  - walkthrough: `https://www.thief-thecircle.com/guides/keeperchapel/<Assassins|Sword|THC|LostCity>/`
  - loot map: `.../lootmap.asp`
  - FAQ: `.../secrets.asp`
- **FW**: thief.fandom.com, read via https://web.archive.org/web/2025/https://thief.fandom.com/wiki/...
  - Assassins_(mission), The_Sword, The_Haunted_Cathedral_(mission), The_Lost_City_(mission), Little_Big_World, Silver_Fire-Poker, Serpentyle_Torc, Ramirez_Signet_Ring, Precursor_Mask, King's_Tomb
  - `<Mission>:_In-game_text` pages, read via api.php
- **TH**: Thumper's Guide, "Strange and Unusual" (fandom)
- **SEN**: https://steamcommunity.com/sharedfiles/filedetails/?id=3850636563 (Remastered 100% achievement guide)
- **SFR**: https://steamcommunity.com/sharedfiles/filedetails/?id=3850268933 (Remastered loot guide in French; includes a list of remaster changes)
- **GB**: https://gameboomers.com/wtcheats/pcTt/ThiefWT.htm
- **GRY**: gry-online.pl Haunted Cathedral walkthrough, parts 1 and 2
- **F**: the Fung / coregamers walkthrough (results_B's source; not counted as independent)

**Not reachable:** StrategyWiki (Cloudflare, no archive), GameFAQs, gamerevolution.

---

## [5] Assassins

**Objectives (QUEST_DB):**
- Goal 3, Ramirez's purse: all difficulties.
- Goal 7, "Locate his prized silver fire-poker": Hard/Expert only (min_diff 1).

**Readables placed (all difficulties):** m5dossier, m5lokpik, m5navan, m5oldcty, m5baff, m5todo, m5burr, m5legbrk, m5walls (23,-366,61), m5serv (1729).

**Map:** PAGE002 shows bare floor outlines (First Floor, Second Floor, Basement). There are no marks inside the house.

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Fireplace crawlway, master bedroom (2/F) | Douse the fire with a water arrow and crouch in. The switch on the left opens the hidden door. A second way in: cut the Hammerite banner in the nearby room and climb through. | Silver Fire-Poker 100 gold + 100 goods (200), gem 100 just inside, purse 100 in the box at the far end. About 400 in total. | All. The objective exists only on H/E. | **Vague (H/E only):** objective "Locate his prized silver fire-poker. It's worth quite a bit." with fiction "Ramirez won't be poking any more fires, soon enough....". It names the item and puns on fire, but gives no place. Nothing on Normal. | **KEEP** (strong; not TN) | KC walk + FAQ ("douse the fire... switch to the left that opens a secret door"), FW Silver_Fire-Poker, FW Assassins (banner), TH | Poker 983 (13,-389,63); gem 964; fire 591 (1,-390,60); secret door 1041; flat switches 1009/1010; banners 601/445; purse 543 in chest 540 |
| Library book switch to the hidden passage | In the 2/F library, frob the lit book to the right of the fireplace. The bookcase/door to the left of the fireplace opens. A ladder leads down to the ground-floor storage room, and a red button there reopens it. | The passage itself. The storage room it leads to holds 6 gold stacks on the desk (150) and 25 in a box. That room also has a normal locked door (F: a guard there carries its key). | All | **None.** m5serv ("When he's upstairs like the library...") mentions the library only as Ramirez's habit. | **KEEP** (the passage is the secret; the loot can also be reached by the door) | KC FAQ ("frobbing the book to the right of the fireplace"), FW Assassins, GB ("loose book in the dark corner"), TH, SFR | Coin stacks 51, 506, 511, 514, 516, 520 at (30,-219,43), with note m5legbrk 1450 on the same spot. Library ledgers 472/473 at z 73. |
| Peephole into the bedroom (results_B: "one-way picture") | Seen from inside the crawlway | None | All | None | **REMOVE** (no reward; you find it with the crawlway) | FW Assassins ("small window overlooking a bedroom"), TH ("peeping Tom peep hole"). No source mentions a see-through picture. | Painting 587 (25,-358,64) is nearby. I could not verify that it is see-through. |
| Ramirez's Signet on the bedroom floor | Floor beside Ramirez's bed, in front of the foot locker that holds the basement key; crouch to see it. | 100 | All | None | **BORDERLINE**, lean KEEP. It is tiny and easy to miss, but it lies in a room every player searches. | KC FAQ "HINTS" section, FW Ramirez_Signet_Ring, SEN | 977 RamirezSignet (-41,-375,58) |
| Counting room and Ramirez's purse (basement) | Basement key, past the burrick pits | Purse 250 (objective; "You've been warned" achievement on H/E), coin stacks | All | **Strong.** m5serv: "When he's in the cellar with his gold"; m5walls: "reinforced walls and steel door... about your counting room"; SV2C0104: "Down in the cellar again, counting his loot." The purse is also the main objective. | **REMOVE-HINTED** (and required) | KC, SEN, FW | 648 RamirezPurse in Ramirez 292 (-21,-289,21); stacks 1535/1631; chest 34 |

### New secrets found (Assassins)

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| "Starry hideaway" | Platform behind the west turret; stack boxes to reach it | None (curiosity) | n/a | None | **REMOVE** (no reward) | TH | not checked |

---

## [6] The Sword

**Objectives:**
- Goal 4, "Find some incriminating information on Constantine": **Expert only** (min_diff 2).
- Loot goals vary by difficulty.

**Readables placed (all difficulties):**
- m6point (183)
- m6rakel (238)
- m6inc1 "Evidence" (951)
- M6littlebig.str (981, inside Little Big World)
- m6clip (1153)
- **m6flwr (133), which results_B called unplaced**

**Map:** "GARDEN?", "INSIDE?", 3 floors. There are no marks.

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Little Big World and the 2 huge coins (Gold content) | Go north up the garden waterway to the locked gate. Pull the stone face's "tongue" on the column, then follow the water. The coins are behind the sofa cushions in Brobdingnag. | 2 huge coins 10+10 (hidden achievement "Under the sofa cushions"). Also a candlestick 50 in the sideways room, a breath potion, a speed potion, rope/water/fire arrows and noisemakers. On Expert, the poster note also satisfies the Expert-only "incriminating info" goal (SFR). | All | **None before you get there.** m6littlebig is inside the area. | **KEEP** (TN 6a) | KC FAQ ("pull the 'tounge' on the column"), FW Little_Big_World, SEN, SFR | GiantCoin 993 (-57,-273,-109) and 1070 (-57,-264,-110); poster 981 |
| Secret compartment under the bar (Level 1) | Behind/under the bar, a sliding secret panel | 3 gold goblets 75 | All | **None.** SG2M0201 ("stuck down here guarding the ale") is flavour only. | **KEEP** (TN 6b) | KC loot map ("75 gold (3 gold cups) - in secret compartment under bar"), SFR | Goblets 192/193/236 (233,41,-72); secret door 196 "3.5x4secret-door" |
| Hidden ledge in the Level 2 East fireplace | Douse the fire or keep to the left wall, step in and mantle left | Gold nugget 100 | All | None | **KEEP** (TN 6c) | KC walk + loot map ("in secret niche in fire place"), SFR | 161 GoldNugget (265,-27,-56), 7 units from fireplace FX 1230/1231 |
| Gem at the end of the Outerspace walkway | In the "space room" on the 3rd-floor route to the sword. The gem sits on the last step of one landing; a gold nugget is on the other. | Gem 100 (plus nugget 100) | All | None | **REMOVE-EASY.** It is on KC's main route to the sword, and both items sit at the walkway ends in view. | KC walk ("a gold nugget (100 gold) and a gemstone (100 gems) on the last step of each landing"), SFR | 912 Gemstone (250,164,-40); 914 GoldNugget (221,166,-47) |
| Greenhouse cellar / utility room | Locked tool room by the greenhouse (lockpick or grey key) | 2 gold vases 200 | All | **Vague.** m6point: "The one who trespassed your Greenhouse is chastised." | **BORDERLINE**, lean REMOVE-EASY. It is an ordinary locked room, not a concealed one. | KC loot map ("in utility room"), SEN ("a shed with 2 gold vases"), SFR | 275/276 TrVaseGold (183,135-137,-72) |
| Garden shrine | Altar room "under the stained glass", beyond the tongue-switch gate (lockpick or black key) | 4 gold goblets 100 (F adds a fire arrow behind the table) | All | None | **BORDERLINE**, lean REMOVE-EASY (an ordinary locked room). Lean KEEP if you want garden coverage. | KC walk ("four gold cups... on the altar"), SFR | Goblets 148, 253, 288, 346 at (43-49,154,-62) |
| Minor: underwater opening, tree hole, moss arrow under a plant | Garden | Equipment only. The tree hole is a "secret shortcut into the upper levels" (TH, SFR). | All | None | **REMOVE** (no loot; route only) | TH, SFR | not pinned |
| Floor trap in the L2 west corridor | Floor tile by the gap; a face shoots fire | Hazard | n/a | None | **REMOVE** (hazard). Note KC's "gold nugget under triangular trap" and "silver nugget on top of energy trap". | KC walk | not pinned |

### New secrets found (Sword)

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Camouflaged ceiling room on L2 | Rope arrow up to a hidden ceiling door; two chests inside, with a mine on the floor | Ring 100 + gem 100 (200) | All | None | **KEEP** (genuinely hidden, good value) | KC loot map ("in chest in secret room in ceiling" x2), SEN ("200 loot"), SFR | 503 GemRing in chest 502 (238,-48,-33); 501 Gemstone in chest 917 (250,-48,-33) |
| Safe in a column, L1 | Lockpickable safe at the bottom of a column | Gold plate 50 + healing potion | All | None | **BORDERLINE**, lean KEEP (low value) | KC loot map ("in safe at bottom of column"), SEN, SFR | probably 522 GoldPlate (284,-21,-72) (not pinned) |
| Chest on the ceiling | Open the crate, then look on the floor | Gem 100 | All | None | **BORDERLINE** (odd placement rather than hidden) | KC loot map L2 #3 | not pinned |
| Rope-arrow room above the nursery (water ceiling) | Rope arrow into the ledge with the triangular cut | Goblet 50 | All | None | **BORDERLINE**, lean KEEP (low value) | KC FAQ, KC loot map | not pinned |
| Picture-sill trap in Constantine's bedroom | The face trap by the bed | 2 silver nuggets 100 | All | None | **REMOVE-EASY** (visible; KC uses it to identify the room) | KC FAQ | 131/364 SilverNugget (250,33-35,-54) |

Remaster change (SFR): a new grate inside the big first-floor fireplace links to the isolated greenhouse section. This is a route, not loot.

---

## [7] The Haunted Cathedral

**Objectives:**
- Goal 6, Torc: Hard/Expert (min_diff 1).
- Goal 7, Watchman's Grave: **Expert only** (min_diff 2).
- The LuckyCoins item 1214 exists on Expert only.

**Readables placed (all difficulties):**
- M7maprm (45)
- M7Keep1/2
- M7wall
- m7key (726)
- m7light (887)
- m7grave (1256)
- m7evil
- m7tip2 (1817, shop)
- **m7torc (760) at (224,-236,-19)**. results_B said it was not placed. FW: "In a roofed stone bridge, over the streets."

**Map (PAGE001), icons resolved against world positions:**

| Icon | What it marks | Evidence |
|---|---|---|
| Star and crescent | Thief's house near De Perrin St | Live mine 1124 (234,-558) |
| Headstone, north-east of Market St | **Watchman's Grave** | Plaque 1256 (104,-190) |
| Keyhole, on Cathedral St by the canal | **Keepers' grotto entrance** area | TorchPuzzleCoordinator 127 (327,-160); holy-water chest 1242 |
| Crossed swords, south-west | **Weaponsmith shop near the start** | "weapsmith" 244 (353,-453); footlockers 242/243 with mine and flashbomb. This is not the building next to the grave. |
| Two gears | Light-relay control panels 10 ("Magic", 167,-443) and 455 ("CathSt", 222,-289) | |
| Bridge | Drawbridge | 583 (84,-330) |

Other icons (mug, bottle and pot, barber pole) are shops or pubs. The Torc house (doormat 1510 at (81,-484)) sits west of the drawbridge with **no icon**.

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Serpentyle Torc house | Mantle onto the drawbridge wall and walk to a well-kept house west of the drawbridge. The key is under the doormat. Haunts wait in the foyer. The Torc is in the chest by the bed upstairs. | Torc 100 gold, 50 gems, 200 goods = 350 (hidden achievement "He was all Torc", H/E). Green vase 50, holy water. | Torc on all difficulties; objective H/E. Haunt 747 is there on all; haunt 883 is H/E only. | **Yes, all difficulties.** m7torc (placed): "lives on a barren sidestreet west of the Cathedral Street drawbridge". The map draws the drawbridge. The doormat key is not hinted. | **REMOVE-HINTED.** The note gives the area. Only the doormat key is unhinted. | KC FAQ ("Mantle to the top of the drawbridge wall... key is under the doormat"), FW Serpentyle_Torc + In-game text, SEN | Torc 171 in chest 229 (77,-458,-37); key 1425 under DoorMat 1510; haunts 747/883; note 760 |
| Watchman's Grave | Seen through a gate on Market St, at the back of a green stone building. Rope arrow to the beam or jump from the neighbouring building, then go to the door. | Expert: drop the coins (objective). N/H: necklace 100 gold + 100 gems = 200 in a footlocker in the grave hall, above the spiders. | Necklace and footlocker N/H only (DiffDestr 4); coins E only | **Map:** headstone icon at its location, all difficulties. **Expert:** objective "There used to be a monument in this part of town called the Watchman's Grave...". The grave is also visible through the street gate (KC). | **BORDERLINE**, lean REMOVE-HINTED. The location is marked on every difficulty and visible from Market St; only the access trick is hidden. On N/H nothing says there is loot. (TN 7b) | KC FAQ ("look through the gate into the grave... wooden beam... jump across to the door"), FW Watchman's_Grave, SFR ("collier (200) dans un coffre au-dessus des araignées vertes") | Plaque 1256 (104,-190,-35); necklace 1253 in footlocker 1251 (84,-190,-24); AppearCoins marker 308; collection plates 307/1182 |
| Thief's house (equipment cache) | Close to De Perrin St. A live mine lies just inside the door. | Mines, flashbombs, noisemaker, rope arrows; F adds fire arrows and a breath potion | All | **Yes.** Map star-and-crescent icon on De Perrin St, plus m7torc page 2: "a thief one can hire who lives nearby, close to de Perrin street." | **REMOVE-HINTED.** Our tfmaps miss7 page also marks it. | KC walk + loot map ("LIVE MINE!!"), GRY | Mine 1124 (234,-558,-46); door 661; footlockers 1099 (mine), 1100 (rope arrow); flashbomb 319; noisemaker 1102 |
| Tiara in the leaf piles (near the thief's house) | Crouch between the two leaf piles | 75 gold + 50 gems | All | None. The star icon marks the house, not the leaves. | **BORDERLINE**, lean KEEP (crouch-to-see; our map page marks it) | KC loot map ("hidden in the leaves between the hills (crouch to see)"), SEN | 263 Tiara (165,-596,-40) |
| Keepers' grotto secret door | Stand on the pedestal and light the torches by the statue with fire arrows | Progression (library, portal key) | All | **Yes.** EYE01: "Cross you the bridge to the grotto of the Keepers' Sentinel. Stand you on the pedestal, and illuminate the statue with fire." The keyhole icon marks the area. | **REMOVE-HINTED** (required) | KC FAQ, FW | TorchPuzzleCoordinator 127 |
| Power-grid maintenance cell | At the waterway dead end, onto the machine, then the switch | 2 fire, 2 water arrows, breath potion | All | **Yes.** m7key ("maintainance cell for the Market Street power grid"); m7light (gear icons). Two cells have gears on the map. | **REMOVE-HINTED** | KC walk, GRY | Panels 10, 47, 455, 494, 575 (LightRelay*) |
| Fake wall in the spider cavern | (results_B) | ? | ? | None | **UNVERIFIED.** No other source mentions it; KC/SEN list only the goblet, jewelled cup and potion in the spider cave. Drop unless seen in game. | none | not found |
| Sewer light cubby | Jump to see a niche in the waterway | Gold plate 50 | All | None | **KEEP**, low value | KC loot map ("in light cubby (jump to see it)"), SEN ("unlit lamp niche") | probably 239 GoldPlate (368,-503,-68) (not pinned) |
| Drowned man's purse, flooded tunnels from the pub/brewery | Swim through to the far south grate; purse among the bones | Purse 100 | All | Indirect only. m7key sends you to the pub for the cell key, which lies on the ledge at that pool; nothing mentions the purse. | **KEEP** (TN 7c) | KC walk + loot map ("in water near grate among bones"), SEN | 806 Purse (128,-334,-88) |
| Burrick cave corners | Big burrick cave; loot in dark corners | Purse 100, gold vase 100, gold cup 25, jewelled cup 15 (plus a gold key) | All. Burricks 1466/1469 are H/E; 1472 is E. | None | **BORDERLINE**, lean REMOVE-EASY (ordinary searching in an optional area) | KC loot map, SEN, SFR | 315 Purse (289,-551,-95); 322 TrVaseGold; 885 GoldGoblet; 886 TrGobPurp |
| Out-of-the-way ruin loot | Fallen lamp, fallen building, ledge by the drawbridge | Gems 100, vase 50 | All | None | **REMOVE-EASY** | KC loot map | 274, 303, 310 Gemstone etc. (not pinned) |

### New secrets found (Cathedral)

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Cubby above the bridge (the "spider" stash) | Rope arrow up into a cubby above a bridge. Remaster: "more accessible" (SFR). | Necklace 100 gold + 100 gems = 200 (KC calls it a tiara) | All | None | **KEEP** (good value) | KC loot map East #11 ("above bridge"), SEN, SFR | 1235 Necklace (236,-162,-26) |
| Gold hammer among bones, waterway | Waterway / burrick tunnels | 75 | All | None | **BORDERLINE**, lean KEEP (low value) | KC loot map Burrick #7 | 1315 GoldHammer (219,-479,-79) |
| Gem in a niche through a locked door | Old Quarter West | 100 gems | All | None | **BORDERLINE** (a locked niche rather than a hidden one) | KC loot map West #24 | not pinned |

---

## [9] The Lost City

**Objectives:**
- Goal 3, Keeper medallions: H/E.
- Goal 5, Water Talisman: visible 0 on all difficulties (Gold).
- Masks are not an objective.

**Readables placed (all difficulties):**
- MaskTip m9tip2 (1126, the shop papyrus)
- m9book2, m9rain, m9mailu, m9water, m9vatorn, m9ruitan, m9tomb, m9scholr, m9beniir, m9money
- **m9book (800), which results_B called unplaced.** It lies at the King's Tomb approach next to Keeper medal 1286 and m9tomb, and says "burning water".

**Map:** pictographic. I found no mark for any secret.

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| 3 Precursor masks | Two on the theatre stage. The third is on the upper floor of the big building with the colosseum bridge machine, "around to the left between the fires". F calls this building the Palace; KC and SEN call it the "arena building". | 120 goods each, only if the papyrus was bought (hidden achievement "Side Quest"). Max loot 3205 with the papyrus, 2845 without. | All | **Vague.** m9tip2 says only that Bram wants "ritual headresses and masks... dating back to the Precursors". No location. | **KEEP** (TN 9c). The two stage masks are in plain sight once in the theatre; the third is the hidden one. | KC walk + loot map, SEN ("large eastern room"), FW Precursor_Mask (says "in the arena", wrong), KC FAQ ("one in the area, two upstairs", wrong) | 928/929 LC_Mask1/2 (289,-155,4); 1013 LC_Mask3 (320,-245,42) |
| Stash before the Lost City ("dark gate") | From the start, rope arrow over the red roof, then drop inside behind the double doors. You can't return once you go on. | Gold plate 50, gold cup 25, 2 broadheads, rope arrow | All | None | **KEEP** (TN 9a). SFR: "the starting loot is easy to miss". Remaster: the roof is no longer slippery. | KC walk, SEN, SFR | 1412 GoldPlate + 1413 GoldGoblet (-192,30,171) |
| Coliseum key (lever) in Va-Taraq's tomb | Burial chamber; use the lever in the machine downstairs in the arena/palace building | Access to the colosseum | Lever 452 on all. Dummy LC_Lever 1561 is DiffDestr 7, never present. | **Yes.** m9money: "To inter the key with Va-Taraq is genius" (but it lies inside the hidden chamber below); m9vatorn: "Let the gates be locked"; m9mailu: "extend the bridge from below the royal balcony". | **REMOVE-HINTED** (and progression, optional in Gold) | KC FAQ, FW King's_Tomb | Lever 452 (783,164,-90) |
| Tomb traps / true burial chamber | Second passage from the anteroom corner; a decoy coffin sits in the false chamber | Canopic jar 100, tapestry 150, jars 20+20 | All. Fire/Air mages 1361/1471 are H/E. | **Partial.** m9tomb warns of traps "from below, from above and from that which is directly before their eyes". m9money points to the tomb. | **BORDERLINE**, lean REMOVE-HINTED | FW King's_Tomb | 1035 LC_Tapestry (802,96,-96); 1039 canopic jar; 1042/1046 jars |
| Fire Talisman ledge | Rope arrow to the beam above the tower window | Objective, plus tapestry 150 and goblet 25 on L3 | All | **Yes.** Objective, and m9book2 "the ledge circling the tower". | **REMOVE-HINTED** (required) | KC FAQ | 542 FireTalisman (90,-200,39); 1363; 1163 |
| Silver nugget near the obelisk | On a ledge near the obelisk at the tomb approach, by the first Keeper skeleton. It is not on top of the obelisk. | 50 | All | None | **BORDERLINE**, lean REMOVE-EASY (KC: "On the ledge to your right", right on the route; low value) | KC walk, SEN ("accessed via a fallen pillar"), SFR | 1434 SilverNugget (398,60,-7) |
| Statue Area rooftops | Rope arrow through a ceiling hole to the top floor/roof of the house by the big statue. Two nuggets are in the house facing the statue. Remaster: lava is less of a problem here. | Gem 50 + 2 fire arrows; 2 silver nuggets 100 | All | None | **KEEP** (TN 9b) | KC walk, SEN, SFR | 1658 Gemstone (208,-196,-3); 1177/1178 SilverNugget (208,-180,-19) |
| Rocky-wall opening / N side area | Route back from the colosseum | None | n/a | None | **REMOVE** (no reward) | F only | none |
| Tiara, upper floor of the arena/palace building | By the doorway of the end room, on the way to mask 3 | 75 gold + 50 gems | All | None | **REMOVE-EASY** (agree with results_B) | KC loot map, SEN ("by the door"), SFR | 508 Tiara (364,-264,41) |
| Water Talisman ("burning water") | Original Thief only | none | Object 1562 still exists behind a 7x6 secret door 1564, which has no ControlDevice link and fixed physics, so it is sealed. Goal 5 is invisible. | m9book (placed) still says "burning water", a stale pointer to sealed content. | **n/a** (do not track). Consider hiding m9book or noting it in our hints. | KC, FW | 1562 H2OTalisman (863,111,-116); door 1564; book 800 |

### New secrets found (Lost City)

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| **Hidden chamber in the arena/palace building** | Crouch through a cubby in the SE corner and go down a ladder | Tapestry ("papyrus") 150, 3 shards 20 each (60), gold ring 50 in a chest = 260. The m9money scroll is here too. | All | None outside the room | **KEEP** (strong; not TN) | KC walk ("secret room"), SEN ("a hidden chamber with 3 Lost City shards worth 60, a Lost City papyrus worth 150, and a ring worth 50"), GB ("secret treasure area"), FW in-game text (m9money "on the floor in a secret room") | 1385 LC_Tapestry (375,-240,14); 1168/1169/1171 LC_Jar3; 1164 GoldRing in LC_Chest 1386; m9money 1384 (377,-250,14) |
| Theatre foyer wall gems | 23 small gems set in the foyer wall | 345 gems (15 each) | All | None | **REMOVE-EASY** (in plain sight) | KC walk, KC loot map | LC_Gem 667-691 (280-322,-120..-80,3) |

---

## Corrections to results_B

1. **m7torc is placed.** It is object 760, a handwritten ledger at (224,-236,-19), on all difficulties, in the roofed stone bridge over the streets. The Torc house (west of the drawbridge) and the thief's house (De Perrin St) are therefore both hinted in the base game.
   - Root cause: `mbscan_lib.chunks()` drops the last 24 bytes of each chunk, so the last record is lost.
   - The same bug hid m5serv/m5burr, m6clip/m6flwr, m7torc/m7grave and m9scholr/m9book from the P$Book list.
2. **m6flwr (133) and m9book (800) are placed**, not unused. m9book sits at Va-Taraq's tomb approach beside Keeper medal 1286 and m9tomb, and points at the sealed Water Talisman.
3. **Cathedral map icons:**
   - The keyhole marks the Keepers' grotto entrance, not the Torc.
   - The crossed swords mark the weaponsmith near the start, not the grave's neighbouring building.
   - A headstone icon NE of Market St marks the Watchman's Grave. results_B said "no grave mark".
   - The gears mark 2 of the 5 light-relay panels.
4. **Objective difficulty:**
   - Watchman's Grave: Expert only (min_diff 2).
   - Torc: H/E.
   - Fire-poker: H/E.
   - Sword "incriminating information": Expert only, so the Little Big World poster only matters on Expert.
5. **Watchman's Grave necklace:** 100 gold + 100 gems = 200, N/H only (objects 1251/1253, DiffDestr 4). It sits in a footlocker in the grave hall, above the spiders. "Second floor" was the wiki's access note ("access through second floor of adjacent building"), not in-game text.
6. **Fire-poker value:** 100 gold + 100 goods = 200. F and LUDO agree once summed.
7. **Assassins library passage:** the book is right of the library fireplace and the door opens to its left. The passage leads down to a ground-floor storage room (z 43; the basement is at z ~21) with 6 coin stacks (150) and note m5legbrk. That room also has a normal locked door.
8. **"One-way picture":** no source and no data confirm it. Sources describe a small window / peephole.
9. **"Star-and-crescent flag" on the thief's house:** no source mentions one and no flag object is near the house. The star-and-crescent is a map icon only.
10. **"Fake wall in the spider cavern":** not found in any other source. Unverified.
11. **Lost City:**
    - The silver nugget is on a ledge near the obelisk (tomb approach), not on top of it.
    - Mask 3 and the tiara are on the upper floor of the building KC calls the "arena building". This is the same building F calls the Palace.
    - m9money is found inside the hidden chamber of that building, so the coliseum-key hint is itself behind a secret.
12. **Torc house haunts:** 1 on Normal (747), 2 on H/E (883 is H/E only).
13. **Achievements confirmed in loc_english:** `ttdpr_sofa_cushions` (huge coins), `ttdpr_all_torc` (H/E), `ttdpr_side_quest` (masks with the scroll). None exist for the fire-poker, signet or grave.

## Not verified

- The exact objects for the Sword column safe, the ceiling-chest gem and the shrine fire arrow.
- The Cathedral sewer plate: probably 239, not pinned.
- The Cathedral locked-niche gem.
- Whether painting 587 in Assassins is see-through.
- The spider-cavern fake wall.
- Map icon placement is approximate: the vanilla Cathedral map is hand-drawn and not to scale. Every icon named above matched a single landmark within roughly 30-40 map pixels.
