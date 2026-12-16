> SUPERSEDED 2026-12-16 by SECRETS_LIST.md (re-checked list) and v2_*.md (evidence). Several "NOT PLACED" claims here are wrong (mbscan_lib chunk bug).

# Secrets & hint audit: missions 10-13 (Undercover, Return to the Cathedral, Escape!, Strange Bedfellows)

Sources used throughout:
- [AF10] Alex Fung, complete-loot walkthrough for Undercover: https://coregamers.com/walkthrough/thief-the-dark-project-remastered-13 (mirror of https://the-spoiler.com/ACTION/Looking.glass/thief.3/thief10.htm)
- [AF11] Return to the Cathedral: https://coregamers.com/walkthrough/thief-the-dark-project-remastered-14 (thief11.htm)
- [AF12] Escape!: https://coregamers.com/walkthrough/thief-the-dark-project-remastered-15 (thief12.htm)
- [AF13] Strange Bedfellows: https://coregamers.com/walkthrough/thief-the-dark-project-remastered-16 (thief13.htm)
- [TW] Thief Wiki mission pages (read through the Wayback Machine because fandom blocks direct fetches), e.g. https://web.archive.org/web/2025/https://thief.fandom.com/wiki/Return_to_the_Cathedral , .../wiki/Escape! , .../wiki/Strange_Bedfellows , .../wiki/Undercover (Undercover's "Secrets" section is empty)
- [KC] Keeper's Chapel guides on the Thief Wiki: https://thief.fandom.com/wiki/Guide:Keepers_Chapel/Thief_-_The_Dark_Project/Strange_Bedfellows_FAQ and https://thief.fandom.com/wiki/Guide:Keepers_Chapel/Thief_-_The_Dark_Project/Escape!_Walkthrough

Loot values are written gold;gems;goods as Alex Fung records them. I grepped the subtitles in loc_english.txt for every secret below. The only subtitle hints I found are the ones quoted.

Packet correction: miss12/notes.txt marks book "m12dproj" (Constantine's "dark project" text) as NOT PLACED. That is wrong. miss12.mis (in thief.kpf) has a P$Book entry giving object 672 the value "m12dproj", and object 394 has "m12ritl". AF12 puts this book by the chair in the Second Tree House hut. Its exact position is UNVERIFIED because the packet has none.

---

## [10] Undercover

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Treasury ("old kitchen") | Basement, north corridor. Restricted door with an inverted-hammer sign. Open with the Master Key or a lockpick. Lock-release switch no. 4 is above the shelves | 2 Purses (100 each), Gemstone (0;100;0), 8 gold (25), 8 silver (12) and 15 copper (5) coin stacks. Total 671 | **HINTED.** Book m10kitchen (obj 568, ground-floor kitchen): "converting the old kitchens into the new treasury... some of the church valuables have been moved down." The basement map page labels a room KITCHEN. m10instructions says "One is in the kitchen, by the oven." | AF10 |
| Crypts ("Location Unknown") | Stairs on the north side of the Sparring Room lead down. You can also take a side tunnel off the Inquisitor-to-Talisman passage, or the stairs from the East Storage Room. It is the only unmapped area | 5 Gold Vases (100 each) on the coffers. Total 500 | **VAGUE.** One map page shows only an outline labelled "LOCATION UNKNOWN". No note or dialogue mentions crypts or catacombs (grep found nothing) | AF10 |
| Gold vases in the graveyard tombs | Lower floor, Graveyard. One vase inside each of the 5 roofed tombs (Dale, Mason, Terrence, Theol, Wainwright) | 5 Gold Vases (100 each). Total 500 | **VAGUE.** The tomb plaques name the occupants. m10instructions says "One resides with Brother Mason" (that is the switch, not the loot). Nothing mentions grave goods | AF10 |
| Gold Hammer under the giant hammer in the Foyer | Foyer, just inside the front gate, under the big hammer display | Gold Hammer (75;0;0) | **NONE** | AF10 |
| Hidden bridge to the Talisman cage | Talisman Hall ledge. Step on the hammer sign on the floor while carrying the High Priest's Holy Symbol and a bridge extends. Alternatives: a Rope Arrow on Normal, or stacking crates | Access to the Talisman (objective) | **VAGUE.** m10keynote: the High Priest "will keep in his possession the Holy Symbol of the Temple". Nothing ties the symbol to a bridge | AF10 |
| Balcony-ledge exits | From the East or West balcony, jump to a stone ledge to the south and drop to the city streets. This avoids the alerted barracks guards | Escape route only | **NONE** (minor, no reward) | AF10 |

Achievement "Furta Sacra" (steal the Holy Hammer undetected) needs no hint. The First Hammer is an objective, and the plaque m10oldham marks it in the Reliquary.

**Suggested fence's tips**
- Crypts: "The Hammers lay their dead saints in vaults under the temple, below where the novices spar. Their own maps leave that place blank, but there's gold on those coffins."
- Graveyard tombs: "Hammers bury their brothers rich. Every roofed tomb in the temple graveyard holds a gold vase for the dead. The dead don't count their vases."
- Foyer hammer: "Right inside the temple gate stands their great iron hammer. Pilgrims tuck little offerings under it. I hear there's a gold one there nobody has dared to move."
- Talisman bridge: "That talisman cage hangs over a pit, yet the High Priest walks right across. The floor knows his holy hammer. Carry it and the temple builds the road for you."

---

## [11] Return to the Cathedral

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Secret room in the Winter Tunnels | St Jenel's basement: a ladder opposite the gold sarcophagus leads down to the Winter Tunnels. Go to the room with the mural. A well-hidden button in the upper-right corner of the mural slides back a section of stone wall | Holy Water (2 on Normal), Land Mine (2 on Normal), 2 Moss Arrows, 4 Water Arrows (no loot) | **HINTED on Hard/Expert only.** After you bury Renault, his ghost says (subtitle $RENTHANK): "In the winter tunnels beneath the cloister seek thee a room with a mural on one of the walls. In the upper right-hand corner of this mural, spy out a hidden button." The burials are a Hard/Expert-only task [TW], so on **Normal there is NO hint**. Whether a Normal player can still bury Renault and hear the line is UNVERIFIED | AF11, TW |
| Shed roof in St Tennor's backyard | Climb onto the shed roof by the well, with a Rope Arrow or a running jump | Murus's Candle (quest item) + Purse (100;0;0) | **HINTED** (through the candle quest). $MURCAND1: "I was in the work yard, where the well is. My personal possessions were hidden but I think the candle is back there still." | AF11 |
| St Yora's kitchen: fireplace and rafters | In St Yora's Kitchen, crouch and look into the fireplace to the left. Then rope up to the rafter | Gold Goblet (25;0;0) in the hearth. Fire Arrows on the rafter (3 on Normal, 2 on Hard, 1 on Expert) | **NONE.** AF11 calls the goblet "hideously hidden". TW notes the Fire Arrows are "hidden on a ceiling beam" | AF11, TW |
| Necklace on the high ledge of the 1/F East Room | 1/F East Room (locked). The necklace sits on a thin perimeter ledge high up near the NE corner. Stack a crate and jump, or mantle up. You can see it from the bell tower | Necklace (100;100;0) = 200 | **NONE** in text. The only cue is visual: you may spot it from the bell | AF11 |
| Roof beams over the nave | 3/F: walk the East Beam to find a Gemstone halfway along. Drop from the South Beam to the South Ledge, then look at the window for a Gold Hammer | Gemstone (0;100;0) + Gold Hammer (75;0;0) | **NONE** | AF11 |
| Gold hammers at the graves | Cemetery, Murus Quarter NW grave and Renault Quarter SE grave. Stand in front of each grave and look down | 2 Gold Hammers (75;0;0 each) | **NONE.** AF11: "difficult-to-see" | AF11 |
| Bury Martello and Renault (achievement "He ain't heavy") | Carry Renault from the cellar and Martello from the 3/F NE attic to their prepared graves | Achievement, plus the secret-room tip | **HINTED** (Hard/Expert). $MURREN: "Brother Renault. He died in the cellar of the Cathedral." $MURMART: "He died in the Cathedral attic." | AF11, TW |
| Armoury explosive | Attic armoury. Murus gives you its key at the end | Explosive device that opens the cloister gate | **HINTED.** m11alch: "I have stored it in the armory in the cathedral attic". $MURFIN | AF11 |
| Easter egg: children's voices in the library | St Vale's library: disembodied children beg for food, with no visible source | Atmosphere only | **NONE** (needs no hint) | TW |

**Suggested fence's tips**
- Secret room (for Normal, or anyone who skips the burials): "A brother hid a cache in the winter tunnels under the cloister. Find the painted wall down there. The upper corner hides a button for clever fingers."
- St Yora's kitchen: "The cooks at St. Yora's hid their best cup in the cold hearth and stored fire crystals up in the rafters. Crouch to look in, then look up."
- East Room necklace: "Someone left a gold-and-gem necklace on a high sill in the cathedral's east room. The bell-ringers could see it but never reach it. Bring a crate."
- Roof beams: "The beams over the nave aren't only for pigeons. Walk them carefully. A gem was dropped up there, and a gold hammer sits on a high window ledge."
- Grave hammers: "Mourners in the cloister cemetery left small gold hammers at the foot of the newer graves. They're dark and easy to step over, so look down."

---

## [12] Escape!

Escape! has **no pre-mission shop**: Garrett starts with nothing [AF12]. A "fence's tip" can't be sold before this mission. Deliver its hints as map marks, an in-level note, or a tip sold in the Return to the Cathedral shop.

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Alcove stash across from the Balcony | From the first Balcony over the Lair, shoot a Rope Arrow into the ceiling or the wood above the opposite window, swing, and jump into the alcove. A Gas Arrow floats just outside it | Gold Nugget (100;0;0), Broadhead and Noisemaker Arrows, 2-3 Gas Mines, and a Healing Potion on Normal | **NONE.** The only cue is visual, the floating Gas Arrow | AF12, KC |
| Upper Tunnel | Dark cave north of the Balcony ramps. Rope Arrow up through the ceiling hole onto a stone beam, then follow the tunnel | Gemstone (0;100;0) at the end, plus Moss and Water Arrows | **NONE** | AF12 |
| Silver on a spider-tunnel ceiling | Enter the South Spider Tunnels from the north end, turn round and look up at the grey ceiling | 2 Silver Nuggets (50;0;0) | **NONE** | AF12 |
| Your stolen purse | Location depends on difficulty. Normal: behind the shrine sarcophagus at the start. Hard: at the Lair altar, between the two Fire Arrows on the fire-star. Expert: in the mansion Courtyard, at the feet of an Insect Beast | Your own carried-over gold (2126 in AF's run) | **VAGUE.** Objective "Get your stuff back" (Hard/Expert only) gives no place. The Normal location is inferred from AF12's notes | AF12, TW |
| Third Tree House hut: Constantine's ritual | Rope Arrow up to the tree-house ledge | Book m12ritl (completes the plans objective, Expert only; likely the "His Dark Project" trigger, UNVERIFIED), 3 Silver Nuggets (150), plus gear | **VAGUE.** Objective: "Find some information on what Constantine plans to do with the Eye." It says nothing about where | AF12, TW |
| Second Tree House hut: "dark project" book | Climb to the hut ledge. The book is by the chair | Book m12dproj (Constantine's manifesto) + gear | **VAGUE** (same objective). Which of the two books fires the achievement is UNVERIFIED | AF12 |
| Gemstones behind the mansion's trees | 1/F West Stairwell, upstairs behind the tree by the blocked door. Also the dead-end side branch off the West Corridor, behind a tree | 2 Gemstones (0;100;0 each). A third is under the dining-room table | **NONE** | AF12 |
| Barracks ladder loft | Barracks: climb the ladder, then look behind a plant. More loot in the next room | Gold Nugget (100) + 2 Silver Nuggets (50 each) | **NONE** (minor) | AF12 |

**Suggested hint lines** (map marks or an RttC-shop tip, since Escape! has no shop)
- Alcove: "The beasts keep a stash in a nook high in the cavern wall, across from the stone balcony. Rope to the ceiling and swing over, but mind the green thing below."
- Upper Tunnel: "A tunnel runs above those caves. In the dark hollow under the balcony, set a rope on the stone beam overhead. A gem waits at the far end."
- Spider ceiling: "Spiders hoard shiny things on the ceilings of their red tunnels. Once you're inside, turn round and look up. Silver catches the light."
- Purse: "Those beasts fought over your purse. Depending on who won, it's by the shrine, on the fire-star altar in the caves, or out in the mansion courtyard."
- Tree-house books: "Somebody writes in those tree huts: scrawled books about Constantine's rites and his 'dark project'. Climb to every hut. The answers are up in the trees."
- Mansion gems: "Constantine's potted trees hide more than roots. Look behind the one on the west stairs and the one at the end of the little passage off the west corridor."

---

## [13] Strange Bedfellows

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Builder's Chisel (achievement "Chiseled", objective on Expert only) | Go down the open altar passage in the Main Church into the Trickster Temple's upper rooms. Pass the North Cave and the sarcophagus cave to the Spider Cave. Lean behind the overturned bench or pew against the far wall | Builder's Chisel (objective, no loot value) | **VAGUE.** $HM1M1309: "Also, our enemies hold The Builder's Chisel, which thou must recover." Book m13chisel (obj 974) is lore only. The map gives no location | AF13, KC, TW |
| The mission's only loot: a purse | Lower floor, Priest Quarters E3 (locked; the first door on the East Corridor from the south). It lies on the dark purple carpet in front of the flower pot | Purse (100;0;0) | **NONE.** AF13: "Took me a long time to find that dark purple purse on the dark purple carpet." KC lists it in its FAQ as "Is there any loot in this level at all?" | AF13, KC |
| Rooftop excursion | West Balcony: walk up the broken door, mantle onto the roof, then running-jump to the tall wall to the south | Scenery only ("There isn't anything secret here") | **NONE** (no reward, so no hint needed) | AF13 |
| Easter egg: Compendium Vol. 39 | Library (book m10vo39, obj 582 @ -146.4,-32.6,-33.8): "Hadst I a hammer, wouldst I hammer in the morning..." | Joke text | It sits in plain sight, so no hint is needed. My own observation; I found no web source | packet |

**Suggested fence's tips**
- Chisel: "The beasts dragged the Hammers' Chisel down under their altar into the old temple. Spiders nest at the north end. Look behind the toppled pew."
- Purse: "One Hammer priest downstairs kept his purse on the floor by his flowerpot, purple on purple carpet. It's the only coin left in that temple. Look low."
