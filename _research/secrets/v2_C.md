# Secrets re-check v2: missions 10-13 (Undercover, Return to the Cathedral, Escape!, Strange Bedfellows)

Checked 2026-12-16. This is read-only research: no game files were changed and the game was not launched.

## Sources other than Fung

| Tag | Source | Notes |
|---|---|---|
| [T] | "Taffer" FAQ v15.2 (GameFAQs Thief Gold FAQ, 2000, played on Expert): https://coregamers.com/walkthrough/thief-the-dark-project-remastered-25 | A separate document from Fung's thief10-13 pages. I read the RttC and Escape! parts myself (offset 650000-750000). The other parts were read by a helper. |
| [KC] | Keeper's Chapel walkthroughs (Expert), Internet Archive text dump: https://archive.org/stream/walkthrough_thiefgold/Thief%20Gold%20Walkthrough_djvu.txt | |
| [PL] | gry-online.pl guide, played on Hard | https://www.gry-online.pl/poradniki/thief-the-dark-project/undercover-1/z55bf8 , .../undercover-2/z65bf9 , .../return-to-the-cathedral-1/ze5bfa , -2/zf5bfb , -3/z05bfc , .../escape-1/z15bfd , .../escape-2/z25bfe , .../strange-bedfellows-1/z35bff , -2/z85c00 |
| [ST] | Steam "Thief: The Dark Project Remastered - 100% Achievement Guide": https://steamcommunity.com/sharedfiles/filedetails/?id=3850636563 | Flagged as removed, but the text is still served |
| [TTLG] | https://www.ttlg.com/forums/showthread.php?t=120087 | Search snippet only. The page returned 403 |

These failed: thief.fandom.com (402, even through the archive), web.archive.org (the fetch tool refuses it), and strategywiki, gamefaqs, thief-thecircle.com and ttlg (all 403).

No source reports any Remastered change to these four missions. The [ST] loot totals match the original game.

## How the data was checked

- **Mission files.** Missions come from `mods/t1fixed.kpf`, through a patched copy of `mbscan_lib.chunks`. The original drops the last 24 bytes of every chunk; the patch slices `off:off+size+24` and also reloads the gamesys. Every conclusion below comes from the patched read.
- **Object ids** are concrete objects in missN.mis.
- **Difficulty** means P$DiffDestr: "not H/E" = removed on Hard and Expert.
- **Room and map page.** Room names come from ROOM_DB. Map regions come from P$Automap. I fitted object positions onto the vanilla PCX pages and checked every page for marks near the secrets. None of these four missions has a hand-drawn mark next to any secret.
- **Script logic** comes from the mission DLLs (miss11/12/13-windows-x86_64.dll), decompiled with headless Ghidra in a scratch project copy.

---

## [10] Undercover

QUEST_DB: map pages 1-4 can all be viewed.
- Goal 2 (1500 loot): Hard only.
- Goal 3 (First Hammer): Hard and Expert.
- Goal 4 (2400 loot): Expert.
- Goal 5 (no kill): Expert.

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint (quoted, placed? which diff) | Verdict | Sources (URLs) | Data evidence (object ids) |
|---|---|---|---|---|---|---|---|
| Treasury (old kitchen) | Basement, behind a locked restricted door (inverted-hammer sign) | 2 Purses (100 each), Gemstone (100), 8 gold (25), 8 silver (12) and 15 copper (5) coin stacks. Total 671 | All | 1. Book m10kitchen (obj 568, LowerKitchen, all difficulties): "We are almost done converting the old kitchens into the new treasury... some of the church valuables have been moved down." 2. The basement map page labels the room KITCHEN (room 602 is named "Treasury" and is map region 3,1). 3. Scroll m10instructions (obj 757, in footlocker 299 in the Library, all difficulties): "One is in the kitchen, by the oven." That lock-release switch is **454, inside room 602 Treasury**. | **REMOVE-HINTED + REMOVE-EASY.** The Talisman objective needs all 5 switches, so every player must enter this room | [T] [KC] [ST] [PL] | Loot 625, 626 (in footlockers 218/217), gem 737 (in 216), coins 726/727/742-771. Door 457 (SecureDoor, locked). Switch 454 |
| Crypts ("Location Unknown") | Long stairs down from the graveyard side ([T]). Fung: stairs north of the Sparring Room / East Storage | 5 Gold Vases (100). Total 500 | All | Map page 4 shows only an outline with "LOCATION UNKNOWN", and the player can view it (map_max_page 4). No book or subtitle mentions crypts, catacombs or vaults (loc grep). The graveyard conversation CryptConv (hm_c10) is about the Baron and merchants. m10instructions does **not** point here | **KEEP** (vague existence only) | [T] "D. The Crypt Level"; [PL]; [KC] "Catacombs" | Vases 772-776, room 605 "Crypts", automap (4,0), z -68 to -78 |
| Graveyard tomb vases | Lower floor Graveyard. One vase on the floor inside each of the 5 tomb niches on the south wall (Wainwright, Mason, Dale, Terrence, Theol) | 5 Gold Vases. Total 500 | All | m10instructions: "One resides with Brother Mason." The Mason lock-release switch 608 (-132,-78.6,-37.3) sits directly above vase 729 (-131.9,-78.9,-46.6) in the same tomb. The map labels GRAVEYARD. All five tombs have plaques (637-641) | **BORDERLINE, lean REMOVE-EASY.** The objective sends every player to Mason's tomb, where a vase lies under the switch, and the other four tombs look the same. **TN 10a** already covers it | [T] ("Within each rests a golden vase"), [PL], [ST]; [KC] says "4 vases (500)", a typo | Vases 723, 724, 725, 729, 736 (room 595 Graveyard). Plaques 637 M10Wain, 638 M10Mason, 639 M10Dale, 640 M10Terr, 641 M10Theo. Switch 608 |
| Gold Hammer under the Foyer hammer display | Foyer, centre of the room, on the floor under the big hammer | Gold Hammer (75) | All | None | **BORDERLINE, lean REMOVE-EASY.** The Foyer is the mandatory first room (goal 0, "Enter via the front entrance"), and the hammer is at its centre. It has a GoMissing script, so guards notice it gone. **TN 10b** already covers it | [T] ("Hammer Shrine"... golden hammer 75), [KC] ("the one in the foyer"), [PL] ("under the hammer sculpture") | 720 (-77.7,0.0,-32.9), room 575 Foyer, floor -35 |
| Hidden bridge to the Talisman cage | Step on the hammer floor sign while carrying the High Priest's Holy Symbol | Access to the Talisman (objective) | All. Normal also starts with a Rope Arrow (361, in the start inventory, removed on H/E) | m10keynote (obj 64): the High Priest "will keep in his possession the Holy Symbol of the Temple" | **REMOVE-EASY** (objective progression, not loot) | [T], [KC] | Trigger room 211 MagicTrigger (script HolySymbolTrigger). Rope Arrow 361 in 335 |
| Balcony-ledge exits | Jump from the East/West balcony to a ledge, then drop to the streets | Route only | All | None | **DROP** (no reward. No other source mentions it) | none found | none |

## [11] Return to the Cathedral

QUEST_DB has only 3 goals (Grab the Eye, Aid Murus, Leave). There is no burial objective: the burials are dialogue requests from Murus. Murus's script (cScr_Murus, miss11 DLL, function at RVA 46F70) checks the difficulty after the ritual:
- **Normal:** the script logs "You're playing on normal, so you're done now." Murus never asks for burials.
- **Hard and Expert:** he asks for Renault (MURREN), then Martello (MURMART).

The GraveEntry handler (RVA 49890) plays **$RENTHANK on the first burial of either body, with no difficulty check**. FirstBurial is set to 1 at sim start (RVA 48D20). So a Normal player who carries a body to its grave unasked should still hear the hint. This is not verified in game.

The achievement "He ain't heavy" is checked at RVA 46C30, which returns at once unless the difficulty is Hard or Expert. **So the achievement is Hard/Expert only**, contrary to [ST].

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint (quoted, placed? which diff) | Verdict | Sources (URLs) | Data evidence (object ids) |
|---|---|---|---|---|---|---|---|
| Winter Tunnels mural room | Winter Tunnels under the cloister. Hidden button at the upper right of the mural opens a wall section | Holy Water x2 (N/H) or x1 (E); Mine x2 (N) or x1 (H/E); 2 Moss Arrow stacks; footlocker with Water Arrows. No loot | All | $RENTHANK: "In the winter tunnels beneath the cloister seek thee a room with a mural on one of the walls. In the upper right-hand corner of this mural, spy out a hidden button." It plays after the first burial. Burials are requested on Hard/Expert only. On Normal it needs an unprompted burial (code allows it, not verified in game) | **BORDERLINE, lean KEEP.** It is hinted on Hard/Expert, but only late, after a side task. On Normal there is effectively no hint | [T] ("the one on the far right is a hidden button"; Renault "will also tell you about that secret area"), [KC] | 829 HolyH2O (not E), 830 HolyH2O, 832 Mine (not H/E), 833 Mine, 835/836 EarthCrystal, 834 WaterCrystal in footlocker 231. All in room 266 (Winter Tunnels), z -34 |
| Shed roof by the well | St Tennor's work yard, on top of the shed | Murus's Candle (quest item) + Purse (100) | All | $MURCAND1: "I was in the work yard, where the well is... I think the candle is back there still." $MURCAND2: "It's somewhere near the well." The candle is needed for the ritual (objective "Aid the ghost of Brother Murus"), on all difficulties | **REMOVE-HINTED** (the purse lies beside a quest item the player is sent to) | [T], [KC], [ST], [PL] | Purse 597 (-138.0,-26.9,-1.1) beside candle 350 MurusCandle (-139.3,-26.9,-1.2) |
| St Yora's kitchen hearth and rafter | Crouch into the fireplace for the goblet. Rope up to the rafter for Fire Arrows | Gold Goblet (25). Fire Arrows 3 (N) / 2 (H) / 1 (E) | All (arrow count varies) | None | **KEEP** (TN 11a) | [T] (goblet inside the fireplace), [KC] ("rafters for a fire arrow"), [ST], [PL] | Goblet 886 (-92.2,-120.6,1.2). FireCrystal 749 (all), 745 (not E), 748 (not H/E) at z 13.3. Room 262 |
| Necklace on a high ledge, 1/F East Room | Room under the bell. Stack a crate and mantle to the ledge | Necklace (100;100) = 200 | All | None. You may see it from the bell | **KEEP** | [T] (crate, mantle, jeweled necklace 200), [PL], [ST] ([ST] says "southeast") | 861 (39.6,37.3,10.0), room 922 |
| Nave roof beams | Gemstone on a beam over the nave. Gold Hammer on a window ledge near the entrance | Gemstone (100) + Gold Hammer (75) | All | None | **KEEP** (TN 11b). See corrections on the hammer's place | [T], [KC], [PL] (gem centre of the 3rd beam), [ST] ("north" beam); hammer: [T] "The ledge below the one you're looking at holds a golden hammer" | Gem 865 (22.4,18.0,24.1) room 919. Hammer 860 (80.0,-17.5,8.1) room 924, near the entrance doors at x 80 |
| Gold hammers at the cemetery graves | On the ground in front of two graves | 2 Gold Hammers (75 each) | All | None. The cemetery itself is mandatory (Murus's grave ritual) | **KEEP** (TN 11c) | [T] ("on the ground in front of it is a golden hammer"), [PL], [ST] ("northwest and southeast graves") | 900 (-174.0,70.8,-5.6) and 901 (-253.3,16.3,-5.2), room 267 Cemetery |
| Bury Martello and Renault | Carry the bodies to their graves | Achievement (Hard/Expert only, per code) + $RENTHANK | Bodies on all difficulties; request on H/E only | $MURREN "He died in the cellar of the Cathedral"; $MURMART "He died in the Cathedral attic." (H/E) | **REMOVE-HINTED** (a side task, not a secret) | [T], [ST] | Grave rooms 561 Martello_Grave, 562 Renault_Grave (script GraveReporter). Gravestones 932, 934 |
| Armoury explosive | Attic armoury; Murus gives the key | Explosive (route item) | All | m11alch (obj 605): "stored it in the armory in the cathedral attic"; $MURFIN | **REMOVE-HINTED** (required route) | [T], [KC] | 813 Explosives (-19.3,-23.2,28.4). Book 605 |
| Children's voices in the library | St Vale's library | Atmosphere | n/a | n/a | **DROP** (no reward; no other source found) | none found | not checked |

## [12] Escape!

There is no pre-mission shop. QUEST_DB:
- Goal 0 "Get your stuff back": Hard and Expert.
- Goal 1 "Find some information on what Constantine plans to do with the Eye": Expert only.

The only map page is the mansion sketch (garden, courtyard, front door, floor legend). It has nothing on the caves.

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint (quoted, placed? which diff) | Verdict | Sources (URLs) | Data evidence (object ids) |
|---|---|---|---|---|---|---|---|
| Alcove stash across from the first balcony | Rope-arrow swing into the wall alcove (the room is "CueRoom", inside the Lair). A Gas Arrow floats nearby | Gold Nugget (100) + gear. Healing Potion on Normal only. Gas Mines 2 (N) / 1 (H/E). Broadhead, Noisemaker and Mine one stack each, with a different object per difficulty. Flashbomb (all) | All | None | **KEEP** (TN 12a) | [T] ("a sizeable hole in the wall"), [PL]. No other source lists the potion because they played Hard/Expert | Nugget 71 (80.9,223.1,-94.3), room 1002 CueRoom. Potion 918 (not H/E), GasMine 917/919, Mine 18/359, Noise 23/385/386, Broadhead 147/926/927, Flashbomb 21. AirCrystal 34 floats at (87.1,215.8,-85.6) |
| Upper Tunnel gem | Rope arrow up through the ceiling hole, then follow the tunnel | Gemstone (100), plus Water/Moss Arrows on the way | All | None | **KEEP** | [T] ("At the very end you'll find a diamond"), [KC], [PL] | Gem 51 (2.7,264.4,-92.9). WaterCrystals 41, 42, 155, 156, 674 nearby |
| Silver on the spider-tunnel ceiling | Top of the slope into the octagonal tunnel; look up | 2 Silver Nuggets (50 each) | All | None | **KEEP** (TN 12b) | [T] ("Look up. Embedded in the gray rock... two silver nuggets"), [KC], [ST] | 75 (200.0,206.0,-99.8) and 77 (195.0,206.2,-101.0). No floor polygon below them, which fits a ceiling spot |
| Your stolen purse | Normal: just past the start room, behind the altar. Hard: on the fire-star altar between two Fire Arrow stacks in the Lair. Expert: mansion 1st floor, room past the bar at the foot of the stairs | Your carried-over gold (script LastMissionLoot). Normal also has your Rope Arrow, Noisemaker and Flashbomb beside it | One purse per difficulty | Goal 0 "Get your stuff back" (Hard/Expert), no location. On Normal there is no objective, but the purse is about 35 ft from the start point | **REMOVE-EASY** (objective on H/E; next to the start on Normal) | [T] (Expert), [KC] ("room just past the bar"), [TTLG] snippet ("Normal - Behind the altar in the starting room. Hard - Near the bonfires... Expert - first floor in the room leading upstairs") | 185 (48.9,156.4,-64.3) not H/E. 186 (185.7,324.6,-119.8) not N/E, between FireCrystal 44/45. 189 (248.9,-0.8,-72.8) not N/H, room 283 FirstFloor. Start marker 11 at (46,120). Gear 97, 923, 662 next to 185 |
| Tree-house hut with Constantine's ritual (m12ritl) | Rope up to the hut in the far north-west caves | Book m12ritl (completes goal 1 and unlocks "His Dark Project") + 3 Silver Nuggets (150) + gear | Book and loot on all difficulties. Goal on Expert only | Goal 1 (Expert): "Find some information on what Constantine plans..." gives no location. Nothing on Normal or Hard | **BORDERLINE, lean KEEP.** Expert players are told to search, with no place given. On Normal/Hard the achievement and 150 loot are unhinted | [T] (it calls this the "first treehouse": "It's the information you've been searching for"), [ST] (achievement on any difficulty) | Book 394 m12ritl, script RitualBook. The DLL function at RVA 39BF0 sets GOAL_STATE_1 and unlocks TTDPR_HIS_DARK_PROJECT with no difficulty check. Silver 58, 59, 60 (-55,383,-94) |
| Second hut, "dark project" book (m12dproj) | Climb to the hut ledge | Lore + gear only (Broadhead, Noisemaker, Gas Mine, Flashbomb, Mines). No loot | All | None | **DROP** (no loot, no objective, no achievement) | [T] ("just some of Constantine's rantings") | Book 672 m12dproj (no script) at (278.2,332.9,-106.8). Gear 32, 33, 326, 339, 355, 364 |
| Mansion gems behind trees / under the table | Behind potted trees (west stairs, dead-end passage), under the dining table, and on the exit stairs | 4 Gemstones (100 each). results_C listed 3 | All | None | **BORDERLINE, lean KEEP** for the two behind trees. The dining-table and exit-stairs gems are on the escape route, so REMOVE-EASY | [T] (four diamonds: dead-end passage across from the kitchen, under the dining table, top of the stairs off the west hall, steps of the final exit stairwell), [PL] | 521 (253.6,-66.2,-55.9), 663 (311.3,27.8,-72.9), 1199 (197.0,-83.4,-71.9), 1244 (240.9,-43.7,-71.9). I did not map which gem is which |
| Barracks ladder loft | Climb the ladder, look behind a plant, then the next room | Gold Nugget (100) + 2 Silver Nuggets (50 each) | All | None | **BORDERLINE, lean KEEP** (minor, low priority) | [T] ("Behind the plant... a gold nugget"), [ST] ("above the ladder in the southwest tower") | Probably nugget 1135 (312.0,-85.7,-55.8) + silver 971, 1011, room 284 SecondFloor. Gold nugget 366 (242.5,67.2,-55.8) is the other 2nd-floor nugget. Not pinned exactly |

## [13] Strange Bedfellows

QUEST_DB goals 1-7 are all script-driven. Goal 5 (Chisel) has **no min_diff** in QUEST_DB; the miss13 DLL gates it instead:
- **Hammer speech (RVA 41550):** on any difficulty other than Expert, the briefing sequence skips line 2, which is hm1m1309, the Chisel request.
- **Achievement (RVA 40C10):** "Chiseled" unlocks only when the difficulty is Expert and goal 5 is complete.

There is only one loot object in the mission.

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint (quoted, placed? which diff) | Verdict | Sources (URLs) | Data evidence (object ids) |
|---|---|---|---|---|---|---|---|
| Builder's Chisel | Spider cave under the broken altar, behind an overturned bench | Objective + achievement (Expert). No loot value | The object is on all difficulties; the objective and line are Expert only | $HM1M1309 (Expert): "Also, our enemies hold The Builder's Chisel, which thou must recover." No place given. m13chisel (obj 974) is lore only | **REMOVE-EASY on Expert** (objective). **DROP on Normal/Hard** (no reward) | [T] ("old bench... Look behind it on the floor"), [KC], [PL], [ST] | 95 BuilderChisel (-241.3,32.4,-59.9), room 933, map page 5. Spider 1391 is Expert only, (-104,-12,-46) |
| The only loot: a purse | Lower floor, east Priest's Quarters (locked), on the floor in front of the flower pot | Purse (100) | All | None. The map page has no mark | **KEEP** (TN 13a) | [T] ("on the floor in front of it... a purse (100)"), [KC] ("the only loot"), [PL] | 608 (-119.1,43.7,-46.8), room 905, map page 2 region 5 (RIGHT "PRIEST'S QUARTERS") |
| Rooftop excursion | West Balcony up to the roof | Scenery | n/a | n/a | **DROP** | none found | none |
| Compendium Vol. 39 joke | Library, in plain sight | Joke text | All | n/a | **DROP** (no reward) | fandom snippet only | 582 m10vo39 (-146.4,-32.6,-33.8), Library room 899 |

The TakeOutGuy scroll (954, script MapSupplement) adds map page 6, a sketch of the hostage area and docks. It has no chisel mark.

---

## New secrets found

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint | Verdict | Sources (URLs) | Data evidence (object ids) |
|---|---|---|---|---|---|---|---|
| RttC: rubble-trap hole in the Cathedral basement | Lean over the rubble-trap pressure plate to a small hole in the wall | Gold Candlestick (50) (+2 doorknobs, junk) | All | None | **KEEP candidate** (needs an in-game look) | [T] ("There is a small hole in the wall in front of you, which holds (among other things) another golden candlestick"; "Stepping on it will cause rubble to fall") | Candlestick 1107 (39.6,26.4,-6.8), room 257, about 5 ft from deadfall trap 1102 CollBrij6x6 (TrapDeadfall) at (39.1,21.4,-3.2). Doorknobs 1108, 1109 |
| RttC: St Yora's rubble-blocked room chest | The doorway is blocked by rubble. Lean in from outside and open the chest | Purse (100) | All | None. Murus's rosary is in another footlocker on the same floor (MURROS1 points there), which leads players into the area | **BORDERLINE, lean KEEP** (needs an in-game look) | [T] ("It should be blocked off by rubble... In the room you're looking into is a chest... Inside is a purse (100)") | Probably purse 887 in footlocker 94 (-71.7,-65.2,13.8), the only purse in St Yora's. Rosary 696 is in footlocker 83 (-38.9,-65.4,13.8). Deadfall 1106 at (-49.6,-70.0,22.2) |
| Escape!: 4th mansion gem | Exit stairwell steps | Gemstone (100) | All | None | Part of the mansion-gems row; REMOVE-EASY (on the exit route) | [T], [PL] ("gatehouse") | One of 521/663/1199/1244 |

No other unlisted loot stashes turned up. Loot totals from data:
- **Undercover:** every loot object is accounted for by the rows above or by plain rooms.
- **Escape!:** 1980 + purse, which matches [ST].
- **Strange Bedfellows:** a single purse.

## Corrections to results_C

1. **The data-tool bug did not change the m12dproj fact.** Object 672 = m12dproj and object 394 = m12ritl are both placed in t1fixed's miss12.mis. (The unpatched read shows only "m12ri" and loses 672.)
2. **Escape! book question answered:** m12ritl (394, script RitualBook) completes goal 1 and unlocks "His Dark Project" on any difficulty. m12dproj has no script and gives no loot.
3. **RttC on Normal:** Murus never asks for burials on Normal ("You're playing on normal, so you're done now."). $RENTHANK still fires on the first burial on any difficulty if the player buries a body unprompted (code; not verified in game). "He ain't heavy" is **Hard/Expert only** in code; [ST]'s "any difficulty" is wrong.
4. **RttC mural room contents:** Holy Water is x2 on Normal *and Hard* (x1 Expert). Mines are x2 Normal, x1 Hard/Expert. Water Arrows are in footlocker 231.
5. **Undercover m10instructions does not hint the crypts.** It does send every player into the Treasury (the "kitchen, by the oven" switch 454 is inside room 602 Treasury) and to Mason's tomb (switch 608 above vase 729). So the Treasury is REMOVE-HINTED + EASY, and the graveyard vases lean REMOVE-EASY.
6. **Foyer gold hammer:** it sits at the centre of the mandatory entry room, so it leans REMOVE-EASY, not "NONE/secret". The user decides, since TN 10b exists.
7. **Escape! Expert purse:** it is indoors on the mansion 1st floor (room 283 "FirstFloor"; [T]/[KC]: room past the bar at the foot of the stairs), not the Courtyard. Normal purse: just past the start room behind the altar (confirmed by data and [TTLG]).
8. **Escape! alcove potion is Normal only** (918). Gas Mines are 2 on Normal, 1 on Hard/Expert.
9. **Escape! mansion gems:** there are 4, not 3.
10. **The Chisel objective is not in QUEST_DB min_diff.** Expert gating is in the miss13 script: the hm1m1309 line is skipped below Expert, and the achievement needs Expert. The chisel object exists on all difficulties.
11. **The RttC beam Gold Hammer** (860) is at x 80 (entrance end, south side, z 8). [T] puts it on a window ledge of the first room left of the entrance. No source ties it to the South Beam, so describe it as "window ledge near the entrance, reached from above".
12. **Tree-house numbering differs by source.** Fung's "Third Tree House" (m12ritl) is [T]'s "first treehouse". Use coordinates or the nearby cave, not ordinals.
13. **Graveyard tombs:** all five plaques are placed (M10Dale is obj 639; [KC]'s "4 vases" is a typo).

## Could not verify

- Whether a Normal player who buries Renault unasked actually hears $RENTHANK (needs an in-game test).
- The exact chest and object for the St Yora's rubble purse, and the exact objects for the barracks ladder loft.
- Which mansion gem id is which spot.
- The children's-voices easter egg and the balcony/rooftop routes (no second source; no reward anyway).
- thief.fandom and Keeper's Chapel originals (blocked). The KC text came from the archive.org dump.
