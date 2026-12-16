# Secrets list, curated (2026-12-16)

This replaces results_A..D.md (2026-12-06) as the working list. The full evidence is in v2_A..D.md (missions 1-4 / 5-9 / 10-13 / 14-17): every row has quotes, sources and object ids.

How it was checked:
- **Web:** every secret was checked against at least one source besides the Fung walkthrough that results_A..D relied on. Sources: Keepers' Chapel (original pages and the fandom/archive copies), thief.fandom, Thumper's guide, the Taffer FAQ, ludo.guide, gry-online, GameBoomers, and the Remastered Steam guides 3850636563 / 3850360940 / 3850268933. The full source list is in v2_A..D.
- **Game data:** t1fixed.kpf missN.mis, which is what the game loads, read with a fixed chunk reader. Each secret's objects, its difficulties and the placement of every claimed hint readable were checked. The vanilla map pages were fitted to world coordinates so their marks could be matched to objects.

## Rules used

- **KEEP:** the secret is hidden, and the base game gives no usable pointer, or at most says it exists without saying where.
- **REMOVED, hinted:** a placed readable, map mark, dialogue line that is actually played, or objective tells the player that it exists AND roughly where.
- **REMOVED, easy:** in plain sight, on the main route, required by an objective, or something the player is sent to anyway.
- **REMOVED, no reward:** no loot, gear or useful route.
- Achievement texts do not count as hints. Hints that exist only on some difficulties are noted.
- **Difficulty:** N/H/E = present on Normal/Hard/Expert. "All" = every difficulty.
- **TN xx:** our own treasure note already hints it. Per the earlier user rule, the map fragments must not hint the same secrets as the notes.

## Data-tool bug (affects old results)

`mods-src/musicbox/art_src/tools/mbscan_lib.py` `chunks()` reads every chunk 24 bytes short, because the TOC size excludes the 24-byte header. As a result the last record or link of every P$/L$/QUEST_DB chunk is lost. All of results_A..D's "NOT PLACED" claims came from this: m7torc, m15bann, m14tip2, m2ledge, m6flwr and m9book are all placed. The fix is `data[off:off+24+size]`, which is what `mapfragments/art_src/rooms.py chunks_full` already does. mbscan_lib itself is not fixed yet. Anything else built on it (music box spots, treasure-note specs) may have missed the last object of a chunk.

---

## KEEP list (the list to build on)

| # | Mission | Secret | How to get in / where | Reward | Diff | TN | Key object ids |
|---|---|---|---|---|---|---|---|
| 1 | 1 Training | Basketball court | Follow the Sparring Partner through his gate before it drops; locked door (key from the match or sword) | Basketball, quotes scroll; achievement | E only (slab blocks N/H) | - | Door3 190, slab 215 |
| 2 | 2 Bafford | Spider cave | Round dripping chamber under the well house, underwater tunnel | Gem Ring 100 | All (2/3/4 spiders) | - | FootLocker 606, GemRing 607 |
| 3 | 2 Bafford | Banner passage to the throne-room rafters | Slash the east banner on the south roof-garden gallery | Route to the Sceptre | All | 2a | BaffBanner 742 |
| 4 | 2 Bafford | Hidden ledger / counting room | Seen through a slit from the basement; the entrance is upstairs past the small-pool room | Fine Wine 50, key, ledger | All | - | FootLocker 257, FineWine 236 |
| 5 | 2 Bafford | Sewer switch room | Flooded room behind the sewer's wooden door | Necklace 200 | All | 2b | Necklace 600, switch 791 |
| 6 | 3 Cragscleft | Elevator-shaft moss arrows (minor) | Bottom of the mine elevator shaft | 2 Moss Arrows | All | - | EarthCrystal 1002 |
| 7 | 4 Bonehoard | Golden Bones into their sarcophagus | 5 bones around the Halls of Echoing Repose and the Golden Bone Room | 8 Water + 4 Fire Arrows, Holy Water; achievement | All | 4a | Bones 901/904/907/908/909, trigger 1015 |
| 8 | 4 Bonehoard | Face Room | Rope Arrow down from the 3 Pillar Room | 2 eye gems 200; 4 Rope Arrows | All | 4b | Gems 305/308, chest 315 |
| 9 | 4 Bonehoard | Adolpho's trap room ("lowest oubliette") | Hole off the burrick tunnels, swim SW, floor-trap room | 6 Fire Arrows, purse 100, tiara 125 (N) | All (tiara N) | - | FireCrystal 170-175, Purse 340, Tiara 843 |
| 10 | 4 Bonehoard | Ring stash (minor) | On the big stone ring above the torch room; rope up a wooden pillar | 4/3/2 Water Arrows (N/H/E) | All (torch room may be locked on N) | - | WaterCrystal 1051/1058/1054 |
| 11 | 4 Bonehoard | Wall-niche chest above the first zombie (minor) | Ledge over the first room, crouch, hole in the wall | 8 Water Arrows | All | - | Chest 512 |
| 12 | 5 Assassins | Fireplace crawlway, master bedroom | Douse the fire, crawl in, switch on the left (or cut the nearby banner) | Silver Fire-Poker 200, gem 100, purse 100 | All (the poker is named by a H/E objective, with no place) | - | Poker 983, door 1041, switches 1009/1010 |
| 13 | 5 Assassins | Library book passage | Lit book right of the library fireplace; the case on the left opens; ladder down | Storage room 150 + 25 (that room also has a locked door) | All | - | Coin stacks 51/506/511/514/516/520 |
| 14 | 6 Sword | Little Big World + huge coins | Pull the stone face's tongue in the garden; swim north | 2 huge coins 20 (achievement), candlestick 50, potions, arrows | All | 6a | GiantCoin 993/1070, poster 981 |
| 15 | 6 Sword | Panel under the bar (L1) | Crouch behind the bar | 3 gold goblets 75 | All | 6b | Door 196, goblets 192/193/236 |
| 16 | 6 Sword | Ledge in the L2 East fireplace | Keep to the left wall, mantle left | Gold nugget 100 | All | 6c | GoldNugget 161 |
| 17 | 6 Sword | Camouflaged ceiling room (L2), **new** | Rope arrow to a hidden ceiling door; mine on the floor | Ring 100 + gem 100 | All | - | GemRing 503 (chest 502), Gemstone 501 (chest 917) |
| 18 | 7 Haunted Cathedral | Sewer light cubby | Rope down into the hole behind the wall in the cove; second torch cubby | Gold plate 50 | All | - | GoldPlate **324** (266.9, -237.3, -55.0), MarketSewerChamber, 3 ft from wall light 722 (2026-12-16 recheck: 239 is the plate under the fallen tower at the start) |
| 19 | 7 Haunted Cathedral | Drowned man's purse | Flooded tunnels from the pub, far south grate | Purse 100 | All | 7c | Purse 806 |
| 20 | 7 Haunted Cathedral | Cubby above a bridge, **new** | Rope arrow up into a cubby over a bridge | Necklace 200 | All | - | Necklace 1235 |
| 21 | 9 Lost City | Precursor masks (the 3rd is the hidden one) | 2 on the theatre stage; 3rd upstairs in the arena/palace building "between the fires" | 3 x 120 (only with the shop papyrus) | All | 9c | LC_Mask1/2 928/929, LC_Mask3 1013 |
| 22 | 9 Lost City | "Dark gate" stash before the city | Rope arrow over the red roof, drop behind the doors | Gold plate 50, goblet 25, arrows | All | 9a | 1412, 1413 |
| 23 | 9 Lost City | Statue Area rooftops | Rope through the ceiling hole of the house by the big statue | Gem 50 + 2 fire arrows; 2 silver nuggets 100 | All | 9b | 1658, 1177/1178 |
| 24 | 9 Lost City | Hidden chamber in the arena/palace building, **new** | Crouch through a cubby in the SE corner, ladder down | Tapestry 150, 3 shards 60, ring 50 (and m9money) | All | - | LC_Tapestry 1385, jars 1168/1169/1171, GoldRing 1164 |
| 25 | 10 Undercover | Crypts | Long stairs down from the graveyard side / north of the Sparring Room | 5 gold vases 500 | All | - (our miss10 map page draws them) | Vases 772-776, room 605 |
| 26 | 11 Return to the Cathedral | St Yora's kitchen hearth + rafter | Crouch into the fireplace; rope up to the rafter | Goblet 25; Fire Arrows 3/2/1 | All | 11a | Goblet 886, FireCrystal 745/748/749 |
| 27 | 11 Return to the Cathedral | High-ledge necklace, 1/F East Room | Stack a crate, mantle | Necklace 200 | All | - | 861 |
| 28 | 11 Return to the Cathedral | Nave roof beams | Gem on a beam; gold hammer on a window ledge near the entrance | Gem 100 + hammer 75 | All | 11b | 865, 860 |
| 29 | 11 Return to the Cathedral | Gold hammers at two cemetery graves | Look down in front of the NW and SE graves | 2 x 75 | All | 11c | 900, 901 |
| 30 | 12 Escape! | Alcove across from the first balcony | Rope-arrow swing into the wall alcove | Gold nugget 100 + gear (potion N) | All | 12a | Nugget 71 |
| 31 | 12 Escape! | Upper Tunnel | Rope up through the ceiling hole in the dark cave north of the balcony ramps | Gem 100, arrows | All | - | Gem 51 |
| 32 | 12 Escape! | Silver on the spider-tunnel ceiling | Turn round and look up | 2 silver nuggets 100 | All | 12b | 75, 77 |
| 33 | 13 Strange Bedfellows | The only loot: purse in the locked east Priest Quarters | Floor in front of the flower pot | Purse 100 | All | 13a | Purse 608 |
| 34 | 15 Thieves' Guild | East-side fireplace goblet | South Basement east, fireplace back opens | Gold goblet 50 | All (a guard stares at the fire on H only) | - | Door 1268, goblet 297 |
| 35 | 15 Thieves' Guild | Red-carpet hall tapestry | Slash the south-wall banner | Gem 25 + healing potion | All | 15b | 1264, 1266, 778 |
| 36 | 15 Thieves' Guild | Reuben's bedroom wall panel | Panel left of the bed | Nuggets 60 + 25 (E: also Donal's safe key, hinted there by m15sdoor) | Keep for N/H | - | Door 1521, 644/645 |
| 37 | 15 Thieves' Guild | Reuben's 1/F fireplace panel (route) | Douse the twin fire; door at the back | Route: cells to the sitting room | All | - | Door 93 |
| 38 | 15 Thieves' Guild | Reuben's bookcase stair (route) | Highlighted book in the bunk room | Route to 2/F; crates with flash bomb, potion | All | - | CamoButton-Book 1929 |
| 39 | 16 Mage Towers | Library secret study | West end at the top of the 2/F library stairs; book on the diagonal case | Reading glasses 200, goblet 25 | All. Unhinted on N; on H/E the objective names the library | 16a | Door 401, book 513, glasses 654 |
| 40 | 16 Mage Towers | Dungeon stash room + SE courtyard trapdoor (one secret, two ends) | Odd-textured wall in the dungeon ring corridor; or the stone slab in the SE (Water Tower) courtyard | Silver 2x12, nugget 50, gem 100, arrow | All | 16b | Door 623, slab 702, ladder 77 |
| 41 | 16 Mage Towers | Attic rafter nugget | Rope arrow to the beam over the SE room door | Gold nugget 100 | All | 16c | GoldNugget 48 |
| 42 | 17 Song of the Caverns | Statue nugget, 2/F SE | Rope arrow from halfway down the east ramp | Gold nugget 100 | All | 17a | GoldNugget 548 |

No KEEP entries: 14 Maw (no loot or secrets at all).

## BORDERLINE (user's call; the agents' lean is given)

| Mission | Secret | Why it's borderline | Lean | TN |
|---|---|---|---|---|
| 3 Cragscleft | Officers' Quarters wine stash, 150 (E only) | Cutty: "Upstairs... Officer's Quarters... hidden passage". That names the area but suggests an exit, and no text mentions a stash | Remove if hints count by area; keep if only loot hints count | - |
| 3 Cragscleft | Nammon's hideout, 78 + arrows | N/H: the scroll says only "to the west". E: Felix's notes (the objective) move here | Keep N/H, remove E | 3a |
| 3 Cragscleft | Broken-bridge nugget (gold N / silver H/E) | Unhinted and a risky jump, but visible from the ledge path | Keep | 3b (note says "gold"; it is silver on H/E) |
| 4 Bonehoard | Hidden pool room, speed potion + 6 fire arrows | Unhinted and sealed; guides treat it as one dive off the route | Keep | 4c |
| 4 Bonehoard | False statue room up a rope in the burrick caves, **new** (N: purse 100 + gem 100; H: gem 100; all: 6 water arrows) | N/H no pointer; E hinted by the Felix X marks + Sutter's diary | Keep N/H | - |
| 5 Assassins | Ramirez's Signet on the bedroom floor, 100 | Tiny and easy to miss, but in a room everyone searches | Keep | 5a |
| 6 Sword | Safe at the bottom of a column (gold plate 50 + potion) / rope-arrow room goblet 50 / chest on the ceiling, gem 100, **new** | Hidden-ish, low value, objects not all pinned | Keep the first two, undecided on the third | - |
| 6 Sword | Greenhouse utility room (2 gold vases 200) / garden shrine (4 goblets 100) | Ordinary locked rooms, not concealed | Remove | - |
| 7 Haunted Cathedral | Tiara in the leaf piles, 125 | Crouch to see it. **Our miss7 map page already marks it** ("glint ?") | Keep (covered by our map) | map |
| 7 Haunted Cathedral | Gold hammer among bones in the waterway, 75, **new** / locked-niche gem 100, **new** | Low value; the niche is locked, not hidden | Keep the hammer, undecided on the niche | - |
| 7 Haunted Cathedral | Watchman's Grave (N/H necklace 200) | The map's headstone icon marks it on every difficulty, it is visible through the Market St gate, and it is an E objective. Only the way in is hidden | Remove | 7b |
| 7 Haunted Cathedral | Burrick cave corners (purse, vase, cups) | Ordinary searching in an optional area | Remove | - |
| 9 Lost City | Va-Taraq's true burial chamber | m9tomb warns of traps; m9money points at the tomb | Remove | - |
| 9 Lost City | Silver nugget on a ledge near the obelisk, 50 | On the route ("on the ledge to your right") | Remove | - |
| 10 Undercover | Graveyard tomb vases, 500 | The objective sends everyone into Mason's tomb, where a vase sits under the switch, and the other tombs look the same | Remove (easy) | 10a |
| 10 Undercover | Gold hammer under the Foyer hammer, 75 | Centre of the required first room | Remove (easy) | 10b |
| 11 Return to the Cathedral | Winter Tunnels mural room (gear, no loot) | Renault's ghost tells you the exact button on H/E after a burial. On N he never asks for burials (code says the line still plays if you bury unasked; not tested in game) | Keep (track it on N at least) | - |
| 11 Return to the Cathedral | Hole by the Cathedral-basement rubble trap, gold candlestick 50, **new** | Only in the Taffer FAQ; needs an in-game look | Keep if confirmed | - |
| 11 Return to the Cathedral | St Yora's rubble-blocked room, chest purse 100, **new** | Only in the Taffer FAQ; lean in past the rubble | Keep if confirmed | - |
| 12 Escape! | Tree hut with m12ritl (3 silver nuggets 150, "His Dark Project" achievement on any difficulty) | The E objective says "find information" with no place; nothing on N/H | Keep | - |
| 12 Escape! | Mansion gems behind two potted trees, 2 x 100 | Unhinted; low-key spots. The other 2 gems (dining table, exit stairs) are easy | Keep the two tree gems | - |
| 12 Escape! | Barracks ladder loft (nugget 100 + 2 silver) | Minor; objects not pinned | Keep (low priority) | - |
| 15 Thieves' Guild | Roulette wheel secret door (route) | Map page 1 writes "SECRET DOOR???" over the area; only the wheel trigger is unhinted | Remove | 15a |
| 15 Thieves' Guild | Banner-room goblet, 200 | m15bann (placed) points to the banner room; found while slashing for the vase | Remove | - |
| 15 Thieves' Guild | North Basement waist-high door (shortcut), **new** / knee-high niche coins 10, **new** | No unique reward / trivial value | Remove | - |
| 15 Thieves' Guild | Secret door 63, south basement fire room, **new** | No walkthrough mentions it; purpose unknown | Look in game first | - |
| 16 Mage Towers | Earth Tower box stack onto the walls, **new** | Route only | Remove | - |
| 17 Song of the Caverns | Four hidden fine wines, 4 x 50 | The map labels "WINE"; two bottles need looking high or low | Keep | 17b |

Unverified (no second source and nothing found in the data): Cragscleft's second holy-water font is now SETTLED (2026-12-16): font 1157 sits in a closed nook whose only opening is filled on H/E by secret door 1191 (no control link), so Normal only; gry-online's "mysterious location" upstream of the Cragscleft Expert escape water; the Haunted Cathedral spider-cavern "fake wall" (dropped).

## REMOVED (short reasons; details in v2_A..D)

| Mission | Secret | Reason |
|---|---|---|
| 2 | Street arrow cache | Hinted: the map says "ARROW CACHE - PICK UP EN ROUTE" |
| 3 | Deserted mine chapel | Hinted: shop tip M3HolyWaterTip (100 gold). It is also an open side room |
| 3 | Flooded-entrance gem | Easy: on the compulsory opening swim |
| 3 | Barracks escape passage behind the banner (N/H, new) | Hinted by Cutty; route only |
| 4 | Mystic's Soul, Mystic's Heart | Objectives (Soul H/E, Heart E) |
| 4 | Marad tomb | Hinted: map "MARAD FAMILY" + floor plaque |
| 4 | Upper Vaults holy-water font | On the route + map arrow. The Golden Bone Room font is folded into the bones secret |
| 4 | Gem chest by the zombie (new) | On the main route |
| 5 | Counting room + Ramirez's purse | Hinted (m5serv, m5walls) and an objective |
| 5 | Bedroom peephole, "starry hideaway" | No reward |
| 6 | Outerspace walkway gem (+ nugget) | On the main route to the sword, in view |
| 6 | Picture-sill face trap nuggets | Visible |
| 6 | Garden minor gear, L2 floor trap | No loot / hazard |
| 7 | Serpentyle Torc house | Hinted: m7torc IS placed (obj 760, all diffs): "barren sidestreet west of the Cathedral Street drawbridge". Only the doormat key is unhinted |
| 7 | Thief's cache house | Hinted: map star-and-crescent + m7torc page 2. Our miss7 map page also marks it |
| 7 | Keepers' grotto door, power-grid cells | Hinted (the Eye's speech; m7key/m7light + gear icons) |
| 7 | Ruin loot (fallen lamp, fallen building, drawbridge ledge) | Easy |
| 9 | Coliseum key, Fire Talisman ledge | Hinted + progression |
| 9 | Palace upper-floor tiara, theatre foyer wall gems (new) | In plain sight |
| 9 | Rocky-wall opening | No reward |
| 9 | Water Talisman | Sealed in the Remastered (door 1564 has no control). m9book still points to it: a stale hint |
| 10 | Treasury | Hinted (m10kitchen, map KITCHEN), and switch 454 for the objective is inside it |
| 10 | Talisman bridge, balcony exits | Progression / no reward |
| 11 | Shed-roof purse | Beside Murus's candle, which his line sends you to |
| 11 | Burials, armoury explosive, library voices | Side task / required route / no reward |
| 12 | Stolen purse | H/E objective; on N it is about 35 ft from the start |
| 12 | m12dproj tree hut | Gear only |
| 12 | Dining-table and exit-stairs gems | On the escape route |
| 13 | Builder's Chisel, rooftop, Vol. 39 joke | E objective (no reward on N/H) / scenery / joke |
| 15 | Thom's fire-pit panel (bracelet) | Hinted: Nightdive's m16ttdprbracelet + "Thom's Quarters" plaques + m15reubh name the room; H/E objective |
| 15 | Donal's Master Safe (vase) | Objective; m15bann (placed) names the banner room |
| 15 | Back door "47" | Hinted (m15magrin, painted numbers) |
| 16 | Real Earth Talisman, sewer exit, Medallion | Hinted (m16reward placed twice; objective + m16b08exit; E objective + ledger in plain view) |
| 16 | Elemental statue room | Open room, easter egg |
| 17 | Sewer entry, Raoul's room, dining-hall chimney, rotunda passage, 3/F tapestry duct | Hinted: each matches one of Raoul's red X's (mapping in v2_D) + the hermit's song / m17sunrm |
| 17 | Fountain-room statue tiara (new) | In plain sight |

## For the Maps and Notes work (nothing changed yet)

- **Secrets on the KEEP list that no treasure note covers** (free for map marks): 1 basketball court; 2 spider cave, ledger room; 3 elevator moss; 4 Adolpho's trap room, ring stash, wall-niche chest (+ false statue room if kept); 5 fireplace crawlway, library passage; 6 ceiling room; 7 sewer light cubby, bridge cubby necklace; 9 hidden chamber; 10 crypts (already the whole miss10 page); 11 East Room necklace (+ the mural room and the two rubble finds if kept); 12 Upper Tunnel; 15 east fireplace goblet, Reuben's bedroom panel and the two Reuben routes. The current map pages may already show some of these areas; check each page.
- **Treasure notes now pointing at secrets the base game already hints or that are easy:** 7a Torc (m7torc is placed), 7b Watchman's Grave (map headstone icon), 10a graveyard vases and 10b Foyer hammer (easy), 15a roulette door (map "SECRET DOOR???"), 15c Thom's fire pit (Nightdive note + plaques). 3a points at what is the objective item's spot on Expert. These could be retargeted at uncovered KEEP secrets.
- **Text fix:** note 3b says "gold nugget", but on Hard and Expert the object is a silver nugget (1084). treasurenotes spec_A also swaps Nammon's arrows (it is 3 water + 4 moss); the note text doesn't give counts, so nothing in game is wrong.
- **Stale vanilla hint:** m9book ("burning water", placed at Va-Taraq's tomb) points at the sealed Water Talisman.

## 2026-12-16 data sweep for missions with few notes (Expert, bigger finds only)

Full loot listing per mission from t1fixed.kpf (chunks_full, and for objects with positive ids only the mission's own L$MetaProp links, because t1fdark.gam carries stale links that make fake loot). The Expert totals match Keepers' Chapel for 7/10/13/17.
- **Good candidates:** 5 dockside footlocker with 5 Rope Arrows (2039/2040, Warfs, (207,-34,-27); t1fixed addition, no guide or readable mentions it); 7 gold vase 267 (100) in a rope-up wall cubby off a small upper room on De Perrin St (199.6,-519.0,-35.6); 7 gemstone 346 (100) on top of a beam in the roofless Rubin St building with the floor hole (290.5,-440.7,-55.9), goblet 344 (25) on its window sill; 7 indigo vase 1300 (100) on an outdoor ledge 20 ft above Market St (158,-252,-15.5), second-best.
- **Weak:** 3 raised side cave up the lit ladder 1031 on mine level 1, gold 1079 + silver 1080 (150 on E).
- **Dropped:** 7 locked-niche gem 274 (locked, not hidden), 7 gold hammer 1315 (on route), 7 vase 783 (plank loft, easy).
- **Nothing to add:** 1 Training, 2 Bafford, 10 Undercover, 13 Strange Bedfellows, 17 Song of the Caverns.
