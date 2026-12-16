# Secrets re-check, missions 1-4 (secrets_v2_A)

Written 2026-12-16. This re-checks `mods-src/_research/secrets/results_A.md` against two things:
- web sources other than Fung;
- the shipped mission data, `mods/t1fixed.kpf` missN.mis.

**Data notes**
- Difficulty letters say where an object EXISTS: N = Normal, H = Hard, E = Expert. They come from P$DiffDestr. No record means all three difficulties.
- Goals come from QUEST_DB: min_diff/max_diff 0 = Normal, 1 = Hard, 2 = Expert.
- Coordinates are world (x, y, z) in feet.
- **Library bug.** `mbscan_lib.chunks()` cuts the last 24 bytes off every chunk. The inventory size does not include the 24-byte chunk header, but the code slices `data[off:off+size]`. This drops the last record of many P$/L$ chunks, which is why the earlier packet called m2ledge and Quotes "not placed". All numbers below use a patched copy, `data[off:off+24+size]`; `mapfragments/art_src/rooms.py chunks_full` already does this. `mbscan_lib.py` itself was not edited (read-only task).

**Web sources (short names)**
- **KC**: Keepers' Chapel.
  - Secrets pages: http://www.thief-thecircle.com/guides/keeperchapel/Baffords/secrets.asp , `.../Cragscleft/secrets.asp` , `.../Bonehoard/secrets.asp`
  - Walkthroughs: `.../Training/default.asp` , `.../Baffords/default.asp` , `.../Cragscleft/default.asp` , `.../Bonehoard/default.asp`
- **FW**: thief.fandom.com, read through the API.
  - Mission pages: https://thief.fandom.com/wiki/A_Keeper%27s_Training , https://thief.fandom.com/wiki/Lord_Bafford%27s_Manor_(mission) and its `/Walkthrough` , https://thief.fandom.com/wiki/Break_from_Cragscleft_Prison , https://thief.fandom.com/wiki/Down_in_the_Bonehoard
  - Other pages: https://thief.fandom.com/wiki/Golden_Bones_Set , https://thief.fandom.com/wiki/Holy_Water_Font , https://thief.fandom.com/wiki/Basketball
- **Thumper**: https://thief.fandom.com/wiki/Thumper%27s_Guide_to_Thief:_The_Dark_Project_-_Strange_and_Unusual
- **ludo**: https://www.ludo.guide/guide/thief-the-dark-project/5-7-notes-regarding-this-mission , `5-8-walkthrough` , `6-8-walkthrough` , `7-8-walkthrough`
- **Steam**: guides for the Remastered (app 4200960).
  - **ST1**, 100% guide: https://steamcommunity.com/sharedfiles/filedetails/?id=3850636563
  - **ST2**, achievements guide: https://steamcommunity.com/sharedfiles/filedetails/?id=3850360940
  - **ST3**, French loot guide with a list of Remastered changes: https://steamcommunity.com/sharedfiles/filedetails/?id=3850268933
- **gry**: gry-online.pl, Polish walkthrough: https://www.gry-online.pl/poradniki/thief-the-dark-project/
- **Sites that failed:** StrategyWiki, GameFAQs, TCRF and Exophase (all Cloudflare 403), and archive.org (blocked to the fetch tool).

**TN**: one of our own Treasure Notes already hints this secret. This is not a base-game hint.

---
## Mission 1: A Keeper's Training

The map (intrface/miss1 PAGE001) labels only Courtyard, Training Halls, Library and Obstacle Course. The only P$Book in miss1 is the Quotes bedroll.

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Basketball court ("Shoot Some Hoops") | After the sparring match, take the key and follow the Sparring Partner through his gate before the portcullis drops. Open the locked wooden door with the key or bash it with the sword. | Basketball, plus a "bedroll" that is a scroll of Dark Team quotes. No loot. | **Expert only.** CrushingWall 215, the stone slab at (-148, 285, 4.5), exists on N and H and is removed on E. The room contents are on all difficulties. | None. The map has no mark. No readable is placed outside the room. No instructor line points to it. | **KEEP** | FW A_Keeper's_Training (Expert only; slab on N/H), FW Basketball, Thumper, KC Training/default.asp, ST2 (achievement) | Door3 190 (-157.5, 297, 3.5). Basketball 162. Bedroll 182 (P$Book `Quotes`). Key3 132 starts in SparringPartner 119's inventory (L$Contains); guides say it is on the table after the match. PartnerPortcullis 120. |

---
## Mission 2: Lord Bafford's Manor

**Placed readables (P$Book)**
- M2Memo 104 and M2Cook 105: staff notes.
- m2ants 107: Grimworth antiques letter.
- m2ledge 434: **inside** the ledger room.
- M2dom 727.
- M2TAX 1018: **inside** the ledger room.

m2tip1 and m2tip2 exist only in loc_english. They are not in any .mis or .gam and not in Store 1012.

**Conversations in miss2**
- ServConv 841 uses `sv_c02` (the "river is low" chat).
- BasementConv 1243 uses `sg_c19`.
- ConvBears 258 is the front-gate chat.
- `sg_c01` is also referenced.
- No conversation, VO trap or link references `sv2c0104`, `sv2c1902` or `sv2m0501`/`sv2m0503`. `sv2m0502` has no schema at all.

**Map** (page 1)
- "ARROW CACHE - PICK UP EN ROUTE"
- "WELL LEADS TO BASEMENT VIA WATERWAY"
- "ONE GUARD"
- "THRONE ROOM (SCEPTRE?)"

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Spider cave | Flooded passage under the well house, in the round dripping chamber. An underwater tunnel (FW: at its SE end) leads to a cave shore. | Gem Ring, 100, in a foot locker. Guides call it a chest or "Gold Ring". | All. Spiders: 913 and 914 on all difficulties, 642 on H/E, 757 on E only, so 2 / 3 / 4. | None placed. The map gives only the route ("well leads to basement via waterway"). SV2C1902 ("tore off his arm") is **not used in miss2**. | **KEEP** | KC Baffords secrets ("look down and to the left... large round room with the water leaks"), FW mission + walkthrough, ludo 5-8 | FootLocker 606 (131.5, -6.0, -52.2) holds GemRing 607. Ambients "amb spider pool" 893 and drips 933/985. |
| Banner passage to the throne-room rafters (**TN 2a**) | Gallery of the south roof garden, east end. Slash the Bafford banner; the passage leads onto the rafters above the Sergeant. | None (a route to the Sceptre). | **All difficulties.** No Diff record on the banner or anywhere along the passage. FW: "In the remastered version, the secret corridor is not removed on expert". No other source says the original removed it. | None. The map has only "THRONE ROOM (SCEPTRE?)". | **KEEP** | KC secrets, FW mission ("behind a Bafford banner on the south east side"), ludo 5-7 (slash the far banner, not the first), Thumper | BaffBanner 742 (35.0, 29.9, 29.5). "amb ctyd secret door" 1181 (34.7, 25.4, 27.8). "amb rafters" 724. A twin banner 744 hangs on the west side at (-34.4, 29.9, 29.5). |
| Hidden ledger / counting room | Seen through a slit from the basement. The entrance is upstairs: through the small-pool room across from the throne room, then long stairs down. | Fine Wine, 50, in a foot locker. Spare key. Bafford's ledger and the tax letter. | All | **None placed.** The servant lines SV2C0104 ("counting his loot") and SV2M0501-03 are in the speech database but not wired into miss2. m2ledge and M2TAX are inside the room. | **KEEP** | KC secrets ("secret counting room I saw from the basement... room with the small pool (across from the throne room)"), FW walkthrough (Fine Wine +50, spare key), FW in-game text (m2ledge "remote chamber... basement (access through second floor)"), ST3 | FootLocker 257 (-6.6, 27.3, -46.7) holds FineWine 236. Key3 532 (-7.8, 26.7, -42.7). handwritledger 434 (m2ledge). PosterScroll 1018 (M2TAX). |
| Street arrow cache | Street niche on the left, past the ticking machine, under a stone arch. | 12 Broadheads and 4 Water Arrows | All | **Yes, placed on all difficulties.** Map page 1, lower left: "ARROW CACHE - PICK UP EN ROUTE", with an arrow. It is also on the street route. | **REMOVE-HINTED** | FW walkthrough + tips ("marked on the map"), KC, ludo 5-8, ST1 ("the stash in this arch") | Broadhead 443 (stack 12) and WaterCrystal 1015 (stack 4) at (105, -150.6, -3) |
| Sewer switch room (**TN 2b**) | Manhole into the sewer. Behind the wooden door is a flooded room; the necklace is on its floor. A wall switch opens the gate toward the well house. | Necklace, 200 (100 gold + 100 gems). KC calls it a bracelet, ST1 a brooch; all agree on 200. | All | None. `m2tip1` ("previous master of guards... worrying about the sewers") is **not placed anywhere**: not in the level, not in the shop. | **KEEP** | KC secrets (switch opens the gate "behind the wellhouse guard"), FW walkthrough (Necklace +200), ST1, ST3 ("Collier (200)") | Necklace 600 (114.9, 14.5, -17.0). Switch 791 controls portcullis 911. Door1 626. Manholes 969 and 1001. |

**Not counted (no loot, or not secret)**
- Thumper: through a gap in the ceiling inside the banner passage you can peek into a large room; it is nearly unreachable.
- Thumper: nooks above the foyer archer posts, reached by stacking boxes.
- Front-gate levers 1240 and 1241. These are a Remastered addition (FW: "switches have been added to the portcullises outside the mansion"); not a secret.
- m2ants describes a box with a false bottom. No such box exists in the data, so it is a red herring.

---
## Mission 3: Break from Cragscleft Prison

**Placed readables (P$Book)**
- m3b1-m3b4: cell ledgers.
- M3Felix 570: Felix's notes, in the evidence locker.
- m3nammon 946.
- m3pray 415.

M3CellBlockTip 879 and M3HolyWaterTip 964 are **shop items**: they are in Store 688 (P$ItemStore), priced 300 and 100 (P$SalePrice). They are not lying in the level.

The maps (3 pages) carry no secret marks: barracks/factory/mines, factory plan, cell-block plan.

**Goals**
- 4 "Find the evidence locker and retrieve Felix's map": all difficulties, but initially invisible.
- 2 Basso: Expert.
- 3 Issyt: Hard and Expert.

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Wine stash ("Fruits of the Builder") | Officers' Quarters at the top of the barracks. Hack the Hammer banner; a secret door leads to a small room with a table. | 3 Fine Wine, 150. Two iron goblets. | **Expert only.** The secret door, stone block, table, wine and goblets all exist on E only. On N/H the same spot opens into the escape passage (see New). | Cutty, when found: "Loot collection more like. Upstairs... Officer's Quarters..." / "Once you're up there... hidden passage." This names the area and says something hidden is there, but describes an exit, which is true only on N/H. Nothing on the map. | **BORDERLINE.** Lean REMOVE-HINTED for Expert by the strict rule (area plus "hidden passage"). Lean KEEP if hints about loot are what count: no text says there is a stash, and Cutty's line suggests a way out. | FW mission (behind the banner, "gone on Normal and Hard"), KC Cragscleft secrets ("exit only in normal and hard... In expert it is a small room with some treasure"), ST1 (room next to the evidence room, 150), ST3, ST2 | 3.5x4secret-door 890 (87.8, 98, 15) E. MatStone 889 E. Table 893 E. FineWine 896, 897, 955 E. IronGoblet 1032 and 1033 E. HammBanner 256 (80.8, 95, 13) on all difficulties. Room archetype **SecretGrotto** 254 runs from (81, 93) to (121, 114), z -9..50, with an underwater part 255. |
| Nammon's hideout (**TN 3a**) | Low crawl-hole at the West Guard Post (block 3/4). A shallow water channel leads to a dry ledge with Nammon's body. | Coins 78 (25 + 4x12 + 5). 3 Water and 4 Moss Arrows. A key. **On Expert, Felix's notes** (the objective map). | Loot on all difficulties. The notes teleport there **on Expert only**. | m3nammon (placed in the Officers' Quarters, all difficulties): "hath scaped with half the contents of the evidence box! Brother Carpenter hath reported a commotion to the west... start thou there." This gives a direction only. On Expert the evidence locker is empty and the objective sends you looking, so the scroll becomes the pointer. | **N/H: BORDERLINE, lean KEEP** ("to the west" covers half the prison; the hole is easy to miss). **E: REMOVE-EASY** (the objective item is here, and the scroll says where the evidence went). | FW mission (Secrets: "low passage that leads to Nammon's body and some coin stacks"), FW in-game text (Felix's notes with Nammon on Expert), KC secrets (78 total), ST1 (silver key, 78). No outside source lists the arrows. | GoldCoinStack 948. SilverCoinStack 1010, 1022, 1023, 1024. CopperCoinStack 1025. WaterCrystal 1026 (stack 3). EarthCrystal 937 (stack 4). Key1 1235. Corpse 923 (MaleServ1, model exppris3). **TeleportTrap 1030 has P$DiffTurnOn = 4 (Expert)** and controls VictoryScroll 570 (Name_FelixNotes / M3Felix). |
| Deserted chapel (top mine level) | Side branch off the South Tunnel. | Gold Hammer 75. Gold Candlestick 50. Healing Potion. 2 Holy Water (3 on Normal). Water Arrows. Holy water font. | All, except HolyH2O 707 (Normal only) | **Yes, but you have to buy it.** Shop tip M3HolyWaterTip, 100 gold: "Word on the street is that the Hammers are eager to take back the top level of the haunted mines, because there's a specially-blessed holy water font there." It is also an ordinary side room, not a hidden one. | **REMOVE-HINTED** (also borders on REMOVE-EASY) | KC Cragscleft walkthrough (potion, 2 holy waters, water arrows, candlestick 50, hammer 75, font), ST1, FW (extra vial on Normal) | Font 950 (289.5, 128, -88.3). Altar 819. GoldHammer 708. GoldCStick 1057. HealingPotion 1058. HolyH2O 706, 732 (and 707 on N). WaterCrystal 252. Store 688 holds Papyrus 964 at 100. |
| Broken-bridge ledge nugget (**TN 3b**) | Broken ledges ringing the twin-tower machine cave. Run-jump across the gap. | Gold Nugget 100 on Normal; Silver Nugget 50 on H/E. | GoldNugget 1083 on N only. SilverNugget 1084 on H and E. | None | **BORDERLINE, lean KEEP.** It is unhinted and needs a risky jump, but ludo says it can be seen across the hole once you are on the ledge path, and guides list it as ordinary loot. | KC ("jump across for a silver nugget (50)"), ludo 6-8 ("Across a large hole, you will see a silver nugget... Leap across"), ST3 (gold on Normal) | 1083 and 1084 at (251.7, 95, -123.8), about 24 ft above the cave floor |
| Moss arrows at the bottom of the elevator shaft | Take the track left of the corpse, turn toward the elevator shaft, and follow the downward tunnel to the bottom. | **2 Moss Arrows** | All | None | **KEEP (minor; low value)** | KC secrets ("a few moss arrows at the bottom of the mine elevator shaft"), ludo 6-8 ("2 Moss Arrows") | EarthCrystal 1002 (stack 2) at (295.4, 16.6, -186.5) |
| Flooded-entrance gem | Floor of the water you swim through at the very start. | Gemstone 35 | All | None | **REMOVE-EASY.** It is on the compulsory opening swim, about 30 ft from the start point; ludo's step 1 is "Submerge and move towards the floor to find a diamond (35)". | ludo 6-8, KC, ST1 | Gemstone 837 (402.4, 138.9, -163.9). Starting Point 593 is at about (375, 137, -137.6). |

**Not counted**
- Cutty (an objective; also the 300-gold shop tip M3CellBlockTip).
- Basso (m3b3 ledger).
- Issyt's hand of glory (m3b1).
- Evidence-box key. It moves by difficulty: Key1 1158 on Normal at (35, 97.8), Key1 640 on Hard at (45.8, 96.5), none on Expert. Copies are carried by guards and by Nammon.

---
## Mission 4: Down in the Bonehoard

**Placed readables (P$Book)**

| Readable | Object | Where | Difficulty |
|---|---|---|---|
| M4Statue | FloorPlaque 27 | | All |
| M4Heart | Papyrus 366 | (-21.3, 447.5) | E |
| M4Sutnor | 479 | | N |
| M4Suthar | 897 | | H |
| m4sutexp | 898 | | E |
| M4Adolpho | Papyrus 844 | **inside** Adolpho's trap room | H/E |
| M4Marcus | grey book 848 | Marcus's camp, chasm bottom | H/E |
| M4Felix | grey book 858 | Felix's camp | All |
| Name plaques | M4Alarus 955, M4Marad 956, M4Qtus 973 | | All |

m4quint ("Thieves Reward") and m4edine are not placed.

**Map** (one page)
- "MARAD FAMILY", with an arrow
- "QUINTUS FAMILY??"
- "HAMMERITE CRYPTS"
- "HOLY WATER?" with an arrow to the west side of Upper Vaults (North)
- "EDINE WING... PROBABLY INACCESSIBLE"
- "ALARUS EXTENTION"

**Goals**
- 1: loot 1000, Hard only.
- 2: Mystic's Soul, Hard and Expert.
- 3: loot 2000, Expert.
- 4: Mystic's Heart, Expert.

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Golden Bones x5 into the sarcophagus ("Body Builder") (**TN 4a**) | Bones in the Halls of Echoing Repose: one in a room with 4 bodies, one at the stair doorway, one floating in the submerged room. The skull and a leg are in the Golden Bone Room below the Hammer shrine. Throw all five into its coffin. | 8 Water Arrows, 4 Fire Arrows, 1 Holy Water. Achievement. | All | None. Golden bones appear only in the achievement text (loc_english `ttdpr_body_builder_desc`, which doesn't count). | **KEEP** | FW Golden_Bones_Set, FW mission (Secrets), KC Bonehoard walkthrough (rewards listed), ST2 ("Difficulty: Any") | Bones 908, 907, 909, 904, 901. BoundsTrigger 1015 fires TeleportTraps 919-924, which bring FireCrystal 913-916, HolyH2O 917 and WaterCrystal 1047 (stack 8). |
| Mystic's Soul | Light the 5 torches in the round hatch room with fire arrows, drop through the hatch, cross the trapped room, take the gem. | Gem 500 | **H/E only.** On Normal the gem is absent and a locked metal door (Normal only) closes the wing. | It is an objective (H/E). m4adolpho also names it, but that note is in a different room. | **REMOVE-EASY** (objective) | KC walkthrough, FW mission (metal doors on Normal) | Gemstone 113 (186.5, -139.9, 28.8) H/E. RequireAllTrap 194 with torches 185, 188, 191, 192, 193. MetalDoor21 1651 at (38, -138, 20): N only, Locked, FrobInert. |
| Adolpho's trap room ("lowest oubliette"), split out from results_A's Soul row | A hole off the burrick tunnels drops you into water. Swim SW to stairs, then cross a floor-trap room. | 6 Fire Arrows. Adolpho's Purse 100. Tiara 125 (75 gold + 50 gems) on Normal. | All. Tiara 843 on N only. | **N: none** (both notes are H/E only). **H/E:** m4marcus says "Adolpho was convinced something useful was deep down below the Burrick tunnels". That is a vague area, on an optional side path. m4adolpho is inside the room itself. | **N: KEEP. H/E: BORDERLINE, lean KEEP.** | KC Bonehoard walkthrough ("Drop through the hole... swim Southwest to the set of stairs... floor traps... six fire arrows and the purse (100)"), gry ("sekretny pokój") | FireCrystal 170-175 (225, 87, -78). Purse 340 (229.8, 96.4, -81.8). Tiara 843 N. Papyrus 844 H/E. |
| Mystic's Heart route | Ladder at the top of the main ramp, then the burrick room, the beam/energy-bolt drop, the Guardian statue room, and the Haunt hall. | Gem 1000, in a chest. Teleport out. | **Expert only.** On N/H, metal door 1648 blocks the way. | It is an objective (Expert). M4Statue: "He upon whom the gaze of the Guardians falls, he shall be destroyed." M4Heart (E): "a room of statues, whose gaze is death". | **REMOVE-EASY** (objective) | KC walkthrough, FW mission | Gemstone 693 (0, 1000, 0) E in Chest 699 (-91.9, -333, 9.4). MetalDoor21 1648 (-214.3, -251.5, 69) N/H. |
| Ring stash | On top of the big stone ring above the torch room (the Soul antechamber). Rope Arrow into a wooden pillar, then mantle (Fung only). | Water Arrows: **4 on Normal, 3 on Hard, 2 on Expert.** A skeleton. | All three variants are present. On Normal the torch room seems to lie behind locked door 1651, so in practice H/E. | None | **KEEP (minor)** | FW Down_in_the_Bonehoard (Secrets: "suspended above the floor atop the large stone ring... 2 water crystals beside a pile of bones"). No second source for the rope method. | WaterCrystal 1051 N (stack 4), 1058 H (stack 3), 1054 E (stack 2), all at z 33.2 around (96-102, -127..-132). Skull 1057. spine-pelvis 1055. The torch-room floor is at about z 16-19. |
| Marad family tomb | From the ledge by the bone-pile intersection, run-jump (or Rope Arrow into the wooden ledge) into the doorway. You may need a second rope to get out. | Purple Goblet 15. Holy Water on N/H. | Goblet on all difficulties. HolyH2O 1040 on N/H. | **Yes, location hinted on all difficulties.** The map labels "MARAD FAMILY" with an arrow, and floor plaque "MARAD" 956 marks the doorway. Only the jump is unhinted. | **REMOVE-HINTED** | KC walkthrough ("This is the Marad tomb. There is a chalice... (15)"), ST1, FW (holy water on N/H) | TrGobPurp 971 (-170.4, -34.9, 32.9). FloorPlaque 956 (-139, -28, 36). |
| Hidden pool room, Upper Vaults North (**TN 4c**) | In the pool room after the rope room, dive and swim north underwater, surface in a sealed room, then turn 180. Open the two trapped chests from the side. | Speed Potion. 6 Fire Arrows. | All | None. Sutter (all versions) mentions Cather "filled with arrows from a clever trap in one of those great octagonal vaults", and a skeleton lies between these dart traps. That gives no location. | **BORDERLINE, lean KEEP.** It is unhinted and sealed, but KC and ludo route through it as a single dive off the main path. | KC walkthrough ("jump in the water... headed North... room hearing windchimes... left box speed potion, right box six fire arrows"), ludo 7-8 ("Dive in and swim forward. Surface, turn 180") | Chest 43 holds SpeedPotion 1644. Chest 84 holds FireArr 347 (stack 6). EmitMouthMetLg 47/48. Skeleton 341-345. |
| Face Room (**TN 4b**) | From the bone-pile intersection, take the ramps up to the top room (3 Pillar Room) and Rope Arrow down through the floor opening. | 2 eye gems (200). Chest with 4 Rope Arrows. | All | None | **KEEP** | KC walkthrough ("Shoot a rope arrow and climb down... two eyes/gems (100 each) and four rope arrows in the blue box behind the back column"), ST1, ST3 (a second exit "près du tonneau") | Gemstone 305 and 308 (-184.2, 27-29, 49.5). Chest 315 holds RopeArrow 316 (stack 4). Room archetype "Face" 943. EmitterTraps 309-311. |
| Wall-niche chest above the first zombie | From the entry area, take the passage up to a ledge overlooking the first room, crouch, and find a hole in the wall. | 8 Water Arrows | All | None | **KEEP (minor)** | ludo 7-8 ("follow the passage up to a ledge overlooking the first room... crouch... hole in the wall containing a chest with 8 Water Arrows") | Chest 512 (314.8, 79.9, 68.4) holds WaterCrystal 1031 (stack 8). Torch 483. |
| Holy water fonts. results_A merged two fonts into one row. | (a) Font 849, the Upper Vaults chapel. (b) Font 791, the Golden Bone Room at the bottom of the Hammer Graves ladders. | Unlimited holy water | Both on all difficulties | (a) The map's "HOLY WATER?" arrow points at the west side of Upper Vaults (North), and the chapel is on the main route (KC: "pass a chapel on your left (which contains a holy water fountain)"). (b) m4felix, placed at Felix's camp: "I thought there would be a font in this area, but I'm blasted if I can find it." That gives existence and "this area" only. | **(a) REMOVE-EASY / HINTED.** **(b) Fold into the golden bones (TN 4a).** It is in the same room, so no separate secret is needed. | FW Holy_Water_Font ("one in the upper vaults and one in the Hammerite Crypt"), KC walkthrough | Font 849 (222, 24, 53.7), with "amb holywater rm1" 1501. Font 791 (12, -248, -2.3). |

---
## New secrets found

| Secret | Where/how | Reward | Difficulty (from data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| M3: barracks escape passage behind the banner (the "SecretGrotto") | The same Officers' Quarters banner. On N/H it opens a passage and a water tunnel down to the top mine level. On Expert that spot is the wine room, and Thumper says the tunnel is entered further down instead, behind the guard post by blocks 3/4. | None (an escape route) | Room on all difficulties. On Expert it is sealed at the top by secret door 890 and MatStone 889. | Cutty: "Upstairs... Officer's Quarters... Once you're up there... hidden passage." | **REMOVE-HINTED** (a route, not loot) | FW mission ("The secret passage in the barracks... is not there on Expert"), KC secrets, Thumper ("water tunnel ride from the offices down to the top level of the mines") | Room archetypes SecretGrotto 254 and GrottoUnderwate 255, from (81, 93) to (121, 114), z -9..50 |
| M4: false statue room up a rope in the burrick caves | In the burrick caves, run past the burrick and climb the dangling rope into a dead-end room with statues. | **N:** Purse 100 + Gem 100. **H:** Gem 100. **All:** 6 Water Arrows. **E:** the M4Heart note. | Purse 370 N. Gemstone 394 N/H. WaterCrystal 1038 (stack 6) all. Papyrus 366 E. | **N/H: none**, and the map does not cover the burrick caves (KC: "No help from the map on this one"). **E:** m4sutexp, "those strange X-shaped marks off that branch of the burrick tunnels were worth investigating". Felix_X graffiti 137, 364 and 365 are placed on Expert only. | **N/H: BORDERLINE, lean KEEP** (off-route dead end with no pointer; but the rope is visible in the cave). **E: REMOVE-HINTED.** | KC Bonehoard walkthrough ("Run past the burrick in this cave and grab the rope. In this room is some info on the Mystic's Heart and 6 water arrows") | Room around (-21, 447, 4). Felix_X 137 (42, 312, -9), 364 (10.8, 360.2, -1.2) and 365 (127, 263.4, -3), all E. |
| M4: chest by the zombie, Upper Vaults North | After the rope down, a hole in the wall beside the zombie | Gem 100 | All | None needed | **REMOVE-EASY.** It is on the main route; KC and ludo list it as ordinary loot. Listed only because ST1 says "behind a busted wall". | KC walkthrough ("open the blue box by the body for a gem (100)"), ludo 7-8, ST1 | Chest 56 (196.1, 66.8, 33.4) holds Gemstone 58 |
| M3: second holy water font, near the mine entrance | Unclear. FW says the second font exists on Normal only. | Holy water | Font 1157 is on all difficulties, but MatStone 1191 (H/E only) at (271, 125, -148) probably walls it off on H/E. | None | **UNVERIFIED** (no source gives the spot). Probably minor. | FW Break_from_Cragscleft_Prison | Font 1157 (259, 125, -150.3). "amb holywater2" 440. |
| M3: "mysterious location" upstream of the Expert escape water | gry-online says that by swimming upstream with a Speed Potion you reach a developer bonus spot like the Training basketball court. | ? | ? | None | **UNVERIFIED.** No second source. No odd object or room names in miss3 apart from SecretGrotto. | gry, https://www.gry-online.pl/poradniki/thief-the-dark-project/brake-from-cragscleft-prison-4/zd5bea | none found |

**Red herrings and non-secrets**
- **M4, Marcus's loot.** m4suthar/m4sutexp (H/E) say Marcus "was carrying some loot from a poorly-guarded tomb". His corpse 845 at (20.8, 198.9, -85.5) has no Contains links, and there is no loot within 60 ft at that depth. Like m2ants, don't use it.
- **M4, Alarus tomb.** Plaque 955 "ALARUS" and the map label "ALARUS EXTENTION". Thumper: "What lies hidden within your depths? Nothing but a little dust." Empty.
- **M4, "Thieves Reward" (m4quint).** Not placed.

---
## Corrections to results_A

1. **Packet "not placed" errors came from the library bug** (see the top). m2ledge (434), Quotes (182), m3pray (415) and M4Alarus (955) are all placed. The same bug can drop the last P$DiffDestr, P$StackCount or link record of any chunk.
2. **M2 ledger room and spider cave hints are NONE, not VAGUE.** SV2C0104, SV2M0501-03 and SV2C1902 are not used by any conversation, VO trap or link in miss2; its conversations use only sv_c02, sg_c19, sg_c01 and ConvBears. results_A's "UNVERIFIED trigger" resolves as "not in this mission".
3. **M2 banner passage** is present on all difficulties in the data. Nothing supports the claim that the original removed it on Expert.
4. **M3 wine stash location.** It is not the m3nammon room. HammerScroll 946 is at (45.8, 93.3); the banner and wine are at (81-88, 95-101), about 37 ft away, next to LockerDoor 940 and Lockbox 941. The secret door, table, wine and goblets are Expert only. ST1 describes it as the room next to the evidence room.
5. **M3 chapel hint.** M3HolyWaterTip is a **shop purchase** (Store 688, 100 gold), not a papyrus at the start area. The same goes for M3CellBlockTip (300). Players who don't buy it get no hint.
6. **M3 Nammon.**
   - Arrows: 3 Water + 4 Moss is right. treasurenotes spec_A's "4 water, 3 moss" is wrong: WaterCrystal 1026 has stack 3 and EarthCrystal 937 has stack 4.
   - The Expert Felix-notes move is verified: TeleportTrap 1030 has P$DiffTurnOn = 4. spec_A left this UNVERIFIED.
   - The key is archetype Key1 (1235); its colour was not checked.
   - On Expert this hideout holds the objective item, so it is not optional there.
7. **M3 moss arrows**: the count is 2 (it was UNVERIFIED).
8. **M4 Soul row**, three fixes:
   - The Normal-only Tiara (843) is in Adolpho's trap room, not at the Soul.
   - The Soul gem is H/E only, and a locked metal door (1651, Normal only) closes the wing on Normal.
   - m4adolpho lies inside the fire-crystal room, so it cannot lead the player there.
   The trap room is now its own row.
9. **M4 Heart.** m4sutexp's "X-shaped marks" match Expert-only Felix_X graffiti 137/364/365. They point to the false statue room (with the M4Heart note), not to the Heart itself. The Heart route's door 1648 exists on N/H only, which matches results_A.
10. **M4 ring stash**: Water Arrows are 4 N / 3 H / 2 E. Fung said 2, or 3 on Hard; FW says 2.
11. **M4 holy water font row** merged two fonts: 849 (Upper Vaults chapel, on route, map arrow) and 791 (Golden Bone Room, m4felix). The map's "HOLY WATER?" arrow does not point to the Hammerite crypts font.
12. **M4 pool room route.** KC and ludo describe one dive north from the pool room, then surfacing and turning 180. "Second pool, T-junction, third pool" has no support outside Fung.
13. **M1 key**: Key3 132 starts in the Sparring Partner's inventory. The guides' "key on the table" is the state after the match.
14. **M2 spider cave container**: the data says FootLocker 606, which matches results_A; the web guides say "chest".

**Remastered changes relevant to these secrets** (sources: FW, ST3, PC Gamer https://www.pcgamer.com/games/sim/thief-remastered-made-surgical-qol-changes-to-its-most-controversial-levels-but-the-devs-thought-layout-changes-would-have-crossed-the-line/)
- The missions are based on AntiMatter_16's Fixed Missions; Nightdive changed no layouts except Thieves' Guild.
- Bafford: the banner passage is kept on Expert, and front-gate levers were added.
- Bonehoard: a formerly unused Garrett line now plays after the golden bones are placed (ST3).
- Training: the quotes scroll is translated (ST3).
