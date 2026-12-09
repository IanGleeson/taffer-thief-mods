# Treasure Notes: level-data spec B (miss7, miss9, miss10, miss11)

Conventions: world coordinates are in feet (x, y, z). Our maps use page right = +y and page down = +x. "N/H/E" means Normal/Hard/Expert.
- Difficulty flags come from `P$DiffDestr`. It is a bitmask: 1 = Normal, 2 = Hard, 4 = Expert, and the object is destroyed on the difficulties whose bits are set. For example, 04 means the object is absent on Expert, and 06 means it is absent on Hard and Expert.
- Objective difficulty comes from QUEST_DB `goal_min_diff_N`, where 0 = Normal, 1 = Hard, 2 = Expert.
- Mission data is read from `mods/t1fixed.kpf`, which holds the missions the game loads.
- Poly counts are from `frag.Mission(n).select(bbox, z)`. The default is medium=1. "all" means medium=None (water included).
- Tools I wrote, all in the scratchpad `notes/` folder: `info.py`, `near.py` (objects in a box, with model top z and diff flags), `rend.py` and `rendrooms.py` (top-down renders), `floorat.py` (floor heights under a point), `water.py`, `crit.py`, `quest.py`, `pts.py` (plots points on the vanilla map page), `books.py` (P$Book links).
- Top z for furniture is pos.z + model bbox max z × scale z. No object used for placement below has a P$Scale.

---------------------------------------------------------------------------------------------------
## 7a: Serpentyle Torc house (FOUND), miss7 Haunted Cathedral

**1. Verified facts (data)**
- Torc: obj 171 `SerpentileTorc < Jewelry < Swag`. It is held in Chest 229 (`Chest < Container`) at (77.2, -458.3, -36.6), heading 90. The chest is in the upstairs bedroom (upper floor z -38) beside FancyBed 275 at (86, -461, -34). Room: TorcResidence (child of MagicArea), bounds x 38..114, y -532..-404, z -56..-4.
- Torc difficulty: neither the Torc nor its chest has a diff flag, so it is present on all difficulties. The objective is goal 6 (`text_6` "Locate and steal the Serpentyle Torc"), with goal_min_diff_6 = 1, so it appears on Hard/Expert only. This matches the achievement text "Found the Serpentyle Torc ... on Hard or Expert".
- Key: obj 1425 `Key1` at (81.0, -484.0, -54.08), directly under DoorMat 1510 (`DoorMat < manhole < slidy_door`) at (81.0, -484.0, -54.0). The mat lies on the covered porch (floor -54.25) just outside the front door.
- Front door: 1421 `Door3` at (84, -484, -50.5), heading 90, on the house's north (-x) face. Inner foyer door: 1422 at (93, -477, -50.5).
- Haunts in the foyer: 747 at (92.3, -483.2) on all difficulties, and 883 at (90.1, -483.5) with DiffDestr=01. So Normal has 1 haunt and Hard/Expert have 2.
- Other loot in the house:
  - TrVaseGreen 1398 on table 1397 at (104.4, -466, -52.7).
  - HolyH2O 283 in chest 282 upstairs at (94.8, -508.5, -35.6).
  - EarthCrystal 1420 in chest 1419 at (100.8, -474.7, -52.6).
- Layout:
  - Ground floor -54: x 76..114, with the porch at x 76..82.
  - Stairs at about (107, -512), rising south (+x).
  - Upper floor -38: x 76..96, y -520..-457, with the bedroom at the east (+y) end.
- The street is the "barren side street": outdoor floor at -56, x 42..75, y -525..-405. Trees 1301/1317/1336/1342 line it at x 56.5/64.5, y -461 and -507, and streetlamps 1423/1431 stand at (61, -500) and (61, -468).
- Drawbridge: 583 `Drawbridge < trapdoor` at (84, -330, -47), on the north-south street that the vanilla map continues into CATHEDRAL ST. The house is about 150 ft west (-y) of it, which matches the m7torc text.
- Vanilla map (page 1, axis fit): the Torc house plots beside the canal, west of the drawbridge icon. Nothing on the map marks the house itself.
- From the walkthrough only: the key is "under the doormat (crouch)", which the data confirms by position. "Haunts in the foyer" is also confirmed by the data.

**2. Sketch framing**
- bbox x 35..120, y -530..-440 (85 × 90 ft), z band -56..-30 (ground plus upper floor). 204 floor polys, 65 of them outdoor street.
- Marks:
  - "?" at Torc chest (77.2, -458.3). **Vertical:** it is upstairs, z -36.6, on a floor of -38. Draw it as an upstairs inset or label it "upstairs".
  - Key "under the mat" at (81, -484).
  - Front door at (84, -484).
  - Stairs at (107, -512).
  - Label "barren side street" at (55, -485).
  - Label "drawbridge →" at the right (+y) edge, around (84, -442).
- Warning "HAUNTS" at (91, -483.5): 1 on Normal, 2 on Hard/Expert.

**3. Placement (FOUND)**
- Proposed location: the hireable thief's house that m7torc page 1 points to (vanilla map star-and-crescent icon, near De Perrin St). The house lies between the start (347, -510) and the Torc house. Door 661 is at (224.5, -558); it is an optional but hinted stop.
- **[247.1, -560.8, -44.48, 270]**, on Bunk 1070 (`Bunk < Bedparts`) at (247.1, -560.8, -45.2), heading 270.
  - Model bunk bbox z ±0.8, so top = -45.2 + 0.8 = -44.48. The floor is -46.
  - The bunk spans about x 244.4..249.8 and y -564.8..-556.8. Its top is clear: the noise arrow 1102 and flashbomb 319 lie on the floor beside it.
  - Caveat: the bunk is a cot model, and the mattress may sit slightly below bbox max. Check in game.
- Alternative: BrokenTable 1098 at (241.7, -549.0, -44.7), top -43.41. It is the `tabledes` model, so the top may be tilted. Not preferred.
- WARNING: ActiveMine 1124 at (234.0, -558.0, -45.9) sits just inside door 661. The thief's stash is in footlockers 1099/1100.

**4. In-fiction**
- Writer: the would-be buyer of the Torc. The note can literally be vanilla `m7torc`, which is unused: no P$Book in miss7 links it. Found in the hired thief's house, it reads as the client's brief to the thief.
- Vanilla m7torc text:
  - page_0: "The foolish old man who currently owns the Serpentyle Torc lives on a barren sidestreet west of the Cathedral Street drawbridge. I visited his small but wealthy residence last week in order to purchase the Torc from him, but he obstinately deflected my arguments and offers. He says it is a custom of his people to present a gift of such beauty to their brides-to-be before marriage. At seventy years of age, I don't know what sort of maiden he thinks will be tempted to wed him."
  - page_1: "I'm not sure if I should now proceed to use force, or perhaps find a way to pilfer the Torc from him. I understand that there is a thief one can hire who lives nearby, close to de Perrin street."
- Objective fiction_6: "A valuable item called the Serpentyle Torc is reputed to be somewhere in these ruins. Find it."
- Missing hint: the doormat key. A new page or line could add it, for example "the old man keeps his key where he wipes his feet".

---------------------------------------------------------------------------------------------------
## 7b: Watchman's Grave (BOUGHT), miss7

**1. Verified facts (data)**
- Grave monument:
  - GoldPlaque 1256 at (104.0, -190.0, -35.2). It has no P$Book link in miss7; the loc text `m7grave` = "The Watchman's Grave".
  - CollectionPlates 307 at (102.8, -185.9, -33.9) and 1182 at (104.0, -188.1, -33.9), where the coins are left.
  - The monument stands in a walled yard (MarketArea): floor -36/-34, x 89..119, y -232..-181. The yard has streetlamps at its corners (95|113, -188|-224), an upper walkway at z -19 along y -229..-214, and roof or canopy polys at +4.
- Reward: Necklace 1253 in FootLocker 1251 at (83.5, -190.5, -23.7), heading 90. Both have DiffDestr=04, so they are present on Normal/Hard and **absent on Expert**. The locker sits on the upper floor (-25.5) of the annex on the yard's north (-x) side, annex x 82..89, y -222..-186.
- Objective goal 7 ("Leave some coins on the Watchman's Grave for good luck") has goal_min_diff_7 = 2, so it is **Expert only**. Fiction_7: "There used to be a monument in this part of town called the Watchman's Grave that thieves would leave coins on for good luck."
- Spiders: HugeSpider 276 at (85.3, -204.2, -34.4) and 863 at (85.2, -212.4, -34.9), both in the annex ground floor (-36), no diff flags.
- Ledge door: Door1 706 at (120.0, -218.0, -15.0), heading 90, on the yard's east (+x) wall. Its sill is z -18.5, and a small outside ledge is at x 121..123, y -220..-216, z -18.5.
- Armory:
  - "armorer" sign 286 at (135.5, -253.2, -24.0).
  - The upper storey (floor -16/-11) spans x 120..165, y -265..-225.
  - ReinfWood4x8 door 777 at (139.1, -228.1, -14.5), heading 225, sill -18.5, faces the grave-yard ledge.
  - Jump gap from the 777 sill to the 706 ledge is about 20 ft, over the street at -36.
- Ground gate into the yard: portcullis 1283/1284 at (120, -206, -32 / -24.2).
- Vanilla map page 1 does have a **tombstone icon** next to the "MARKET ST." label, and the necklace plots right on it. This corrects results_B.md, which said "the map has no grave mark". The gauntlet/armour icon below it is probably the armory (UNVERIFIED).
- From the walkthrough only: the street name "Market Street South", and that the route is a "running jump from the armory's upper floor". The data supports the geometry: same sill height, about 20 ft gap.

**2. Sketch framing**
- bbox x 75..165, y -270..-175 (90 × 95 ft), z band -37..-10. 262 floor polys, 93 of them outdoor.
- Marks:
  - "?" at the footlocker (83.5, -190.5). **Vertical:** upstairs, z -23.7, floor -25.5.
  - Grave/plates at (104, -188), label "the Watchman's Grave".
  - Armory at (135.5, -253), label "armory".
  - Jump arrow from (139, -228) to (122, -218), labelled "jump from top floor", both ends at z -18.5.
  - Street label "Market St." at about (130, -240).
- Warning "spiders" at (85.3, -208).

**3. Placement:** n/a (bought).

**4. In-fiction**
- Seller: an old fence or retired second-storey man ("our lot used to leap the gap from the armory's top floor"). Use the vanilla custom of thieves leaving coins on the grave for luck (fiction_7). Plaque text: "The Watchman's Grave".
- Nearby readable: `m7key` (Papyrus 726 at (208.4, -396.7)) mentions "Constable Tule" and the Market Street power grid, which gives street flavour.
- Since the necklace is absent on Expert, the note text should promise "a keepsake upstairs" only loosely, or say "and leave a coin".

---------------------------------------------------------------------------------------------------
## 7c: Drowned man's purse, pub tunnels (FOUND), miss7

**1. Verified facts (data)**
- Reward: Purse 806 (`Purse < Lucre`) at (127.75, -334.25, -88.13), room SewerCanal (child of MagicArea), no diff flag. It lies alone at the **north dead end** of a fully flooded tunnel; the water floor there is -89.
- Tunnel: runs along y about -333, from x 215 north to x 126.
  - Floor slopes from -76 at the south to -89 at the purse end. The ceiling is about -66..-72, so it is submerged all the way.
  - Branch at x about 140 runs west along y -333..-380.
- Bones along the tunnel: spine-pelvis 526 at (173.3, -333.8, -72.9), Skull 525 at (185.5, -331.4, -71.1), arm+hand 808 at (211.3, -332.9, -67.4), plus EarthCrystal 311 at (169.5, -334.4, -74.2). **The data has no skeleton at the purse.** The walkthrough's "skeleton at the far end" is not supported; the bones are mid-tunnel, about 45..85 ft before the purse.
- Entry: the ring-shaped outdoor pool in the ruined lot east of the pub.
  - Water cells x 186..214, y -323..-295, floor -76, surface -60; the lot floor is -56.
  - The pool joins the tunnel at about (203, -330).
  - Swim from the pool to the purse is about 100 ft. No air pocket was found along the way (UNVERIFIED).
- Pub:
  - "pub" sign 285 at (135.2, -308.0, -27.5).
  - Door 776 at (139, -310.5, -32.5).
  - Interior x 127..157, y -330..-290, floor -36. It has no furniture.
  - The purse lies under the pub's west edge.
- Ruined lot (x 160..215, y -325..-290, floor -56, open sky):
  - Contents: table 7, BrokenTable 848, BrokenChair 829, rotten barrels 860/861/862 (old pub cellar stock), bones 522/523/524/1436, Key2 530 at (200.9, -295.5, -55.8).
  - Pump 14 at (224, -309).
  - Metal ladder 95 at (219.1, -296.1), from -70 up to -52.
- Creatures:
  - Crayman 1450 at (180.7, -299.5, -52.7) in the lot, DiffDestr=01, so Hard/Expert only.
  - Zombie 1459 at (136.0, -291.5) by the pub, DiffDestr=01.
  - Burrick 1352 at (226.9, -318.8, -67) in the sewer side.

**2. Sketch framing**
- bbox x 115..225, y -350..-285 (110 × 65 ft), z band -90..-50.
  - medium=1: 190 polys (133 outdoor).
  - medium=None: 237, including 47 water floors. Draw water from the medium=2 polys.
- Marks:
  - "?" at the purse (127.75, -334.25). **Vertical:** underwater, z -88, about 32 ft below the lot.
  - Pub sign/door at (137, -309), label "the pub".
  - Pool at (200, -307), label "dive here".
  - Tunnel dashed line from (203, -330) to (128, -333).
  - Optional label "drawbridge ↑" at the top-left edge; the drawbridge is at (84, -330), off-frame.
- Warnings:
  - "long swim, about 100 ft, hold your breath" along the tunnel at (165, -333).
  - "bones" at (179, -333).
  - "crayman" at (181, -300) (Hard/Expert).

**3. Placement (FOUND)**
- **[179.6, -304.5, -53.42, 334]**, on table 7 (`table < Tables`) at (179.6, -304.5, -54.7), heading 334, in the ruined lot behind the pub.
  - Top = -54.7 + 1.29 = -53.42 (model table bbox z ±1.29). Floor -56 is confirmed.
  - Nothing sits on the table.
  - The spot is next to the dive pool but outside the tunnel.
  - Players reach it for Key2 530.
  - The Crayman stands 5 ft away on Hard/Expert.
- No pub-interior option exists (no furniture).

**4. In-fiction**
- Writer: a pub regular or the barkeep ("Old Harl" or similar, name ours) writing about a drinking companion who tried to swim the flooded cellar run with his purse and never came up.
- No vanilla readable touches this. `m7key` mentions "Constable Tule... haul his ass out of the pub", so the pub is canon; the note could name the Constable as a fellow drinker. `GAR036` "I can't stay underwater too long, or I'll drown!" could be echoed.

---------------------------------------------------------------------------------------------------
## 9a: "Dark gate" stash, Upper City (BOUGHT), miss9 Lost City

**1. Verified facts (data)**
- Loot, room UpperCity, x -255..-142, y 10..150, z 152..208:
  - GoldPlate 1412 at (-192.4, 31.2, 171.0) and GoldGoblet 1413 at (-192.4, 30.4, 171.3). They sit on the floor beside stacked WoodCrateSealed 1402/1403/1409/1410/1411 at (about -194, 27..31, 172..174.5).
  - Four IronGoblets 1414..1417 are decoys.
- Arrows at about (-204.5, 15.4..17.7, 171.2) beside Cart 1401 at (-203, 22.7):
  - Broadheads 1418 (DiffDestr=06), 1419, 1420 (=04), 1422.
  - Rope arrows 1423 (=04) and 1425.
  - Normal gets 4 broadheads and 2 rope arrows. Hard gets 3 broadheads and 2 rope arrows. Expert gets 2 broadheads and 1 rope arrow.
- Plate and goblet have no diff flag.
- Enclosure:
  - Open-sky courtyard, floor 171, x -208..-192, y 14..34.
  - Walls topped at about 188..198 on the W/S/E sides.
  - Those wall tops are capped by **invisible** collision blockers (Pipe01 1544/1553/1554, RenderType 1, scaled about 9×49×3) at z about 188..228. The only way in is over the gate.
- Gate: frame at x -208..-194, y 33..39, top about 184..185. The +y side opens onto the river.
- River:
  - Water x -212..-195, y 39..102, floor 154, surface 168.
  - A walkway/platform at 171 runs over it at x -213..-194, y 39..58.
  - Ladder 1160 at (-210, 39.1, 158..176) goes down to the underwater Keeper door: 7x6secret-door 1324 at (-213, 46.5, 161) with LC_KeeperLock 1023 at (-212, 54, 161).
  - That door is the route into the Lost City, so the stash sits right beside the mandatory route.
- Start:
  - StartingPoint 438 is at (-159, 129, 172.5).
  - The shop MaskTip papyrus 1126 starts in Store 1109 at (-154.5, 111, 175).
- No creatures were found in UpperCity.
- From the walkthrough only: "rope arrow into the wooden parts of the wall", "visible from the river", "can't come back". Which surface is wood is UNVERIFIED. The capped walls support "drop in from the gate top".

**2. Sketch framing**
- bbox x -240..-150, y 0..135 (90 × 135 ft), z band 165..200. 330 floor polys (235 outdoor; 6 water floors with medium=None). This frame includes the start, so the route reads.
- Marks:
  - "?" at the stash (-198, 24), z 171.
  - Gate at (-201, 36): **vertical**, top about 185, label "over the gate, drop in".
  - River label at (-204, 75).
  - "Keeper door (under water)" at (-213, 47).
  - "start" at (-159, 129).
- Warning: "no way back once you're down there" at the Keeper door.

**3. Placement:** n/a (bought).

**4. In-fiction**
- Seller: Bram Gervaisius, the antiquities dealer who wrote m9tip2 and whose papyrus is already sold in this mission's shop. He would know what scavengers cached at the mouth of the old city.
- m9tip2: "Let me know if you ever come across any good antiquities in your, ah, explorations. I'd be particularly interested in any ritual headresses and masks... -- Bram Gervaisius".
- The Keeper lock next door supports a "Keepers' gate" angle.

---------------------------------------------------------------------------------------------------
## 9b: Statue Area rooftops (FOUND), miss9

**1. Verified facts (data)**
- Square: room NearStatue (child of A2T), x 154..212, y -189..-155.
  - Plaza floor about -22/-23.
  - LC_Cthulhu statue 679 at (179.5, -168.5, -17.8), scale 2, stands in a shallow pool (water floor -26, about 2 ft deep). A second LC_Cthulhu, 1601, is at (178.2, -169.5).
- Roof (first house in the walkthrough):
  - Gemstone 1658 at (207.8, -196.4, -2.9), room A2T.
  - FireCrystals 1660 at (208.4, -195.9, -2.9) and 1661 at (208.9, -196.9, -2.9), which are the "fire arrows".
  - They lie on a flat roof at z -3. The house footprint is about x 198..212, y -204..-185.
  - No diff flags.
- Inside (second house in the walkthrough):
  - SilverNuggets 1177 at (208.0, -179.4, -19.0) and 1178 at (209.3, -181.3, -18.3), room NearStatue.
  - House interior floor -21, x 197..211, y -183..-170, roof -10.
  - The nuggets are about 2 ft above the floor (a shelf or ledge). No diff flags.
- The data does not record wall colours, so "greenish" (roof gem) and "bluish" (nuggets) are walkthrough terms (UNVERIFIED).
- Topology:
  - The square links east via M2T (x 117..198, y -152..-115) to the Marketplace.
  - It links north to the Tower (the Fire Talisman tower; x 40..154, y -236..-130).
  - It links south-west via A2T to a dead Keeper troupe camp at (142..163, -281..-293, -6), which holds book `m9book2`, KeeperMedal 1339, bones and bedrolls.
- No creatures in the box.

**2. Sketch framing**
- bbox x 150..225, y -215..-150 (75 × 65 ft), z band -27..0. 96 floor polys (all indoor/cavern; 112 with water, 16 water floors).
- Marks:
  - "?" on the roof at (207.8, -196.4). **Vertical:** roof z -3, about 19 ft above the plaza.
  - Second "?" inside the next house at (208.6, -180.3), z -19.
  - Statue at (179.5, -168.5), label "the great idol" (or "squid statue").
  - Label "to the Tower ↑" at the top edge, about (152, -190).
  - Label "from the Market →" at the right edge, about (180, -152).
- Warnings: none in the data (no creatures). Optional: "mantle up" at the house edge, about (198, -195).

**3. Placement (FOUND)**
- Location: the second dead-Keeper camp in the Marketplace, which is on the Marketplace → M2T → statue route.
- **[180.2, -78.2, -3.99, 0]**, on top of rubble block LC_BlockLg 1367 (`Blox < rubble`) at (180.2, -78.2, -5.0), heading 0.
  - Model lcstone1 bbox z ±1.01, so top = -3.99. The block is 4 × 2 ft; floor -6.
  - The block is next to doused_campfire 1366 at (179.8, -82.8) and KeeperJournal 1371 at (183.3, -78.7, -6.0), which links to book `m9water`.
  - The block is clear; the journal lies on the floor 3 ft away.
- Alternative: the A2T Keeper camp, but it is reached after the statue area if you come from the Market.

**4. In-fiction**
- Writer: a member of the Keeper troupe that carried the Fire Talisman to the Tower, perhaps Aeric (named in m9book2) or an unnamed porter, noting where the "old city" kept small valuables.
- Readables:
  - m9water (same camp): "We must soon find a supply of water here in the city. The heat from the magma is dehydrating us too quickly. Our water crystals have been saved for emergencies... Hopefully the Tower is not much farther."
  - m9book2 (A2T camp): "We had just come upon a tall and sturdy tower... Aeric had pointed out the ledge circling the tower..."
- Note: `m9book` (Hodge, Yannis, Abner deaths) has no P$Book link in miss9 (unplaced). Those names are free to reuse.

---------------------------------------------------------------------------------------------------
## 9c: Precursor masks (FOUND), miss9

**1. Verified facts (data)**
- LC_Mask1 928 at (289.23, -154.02, 4.20), heading 326, and LC_Mask2 929 at (289.60, -155.65, 4.20), heading 281.
  - Room "Civic L02" (theatre): x 283..316, y -164..-151.
  - They sit on the stage apron (floor about 3.6). The stage is the pentagonal platform at about x 286..300, y -165..-152; seating tiers rise toward +x (x 298..326).
- LC_Mask3 1013 at (320.46, -244.95, 42.21), heading 45, room "Arena L01".
  - That room is the palace upper storey; the palace rooms are named Arena*/ArenaIndoor in the data. Floor 42, x 305..345, y -247..-223.
  - The mask sits between braziers LC_BrazierUsed 1106 at (317.5, -244, 42.9) and 1104 at (332.5, -244, 42.9).
  - South of it, a z-41 gallery rings an opening (about x 319..331, y -275..-257) over the 1/F brazier hall (floor 16, LC_BrazierUsed 1043 at (324, -264.5, 16.9)).
  - Intermediate platforms at z 28..33 (x 317..350, y -257..-231) are the likely "beam/balcony" route (UNVERIFIED in detail).
- Masks have no diff flags. Each has script `LootMask` (from the LC_Masks archetype in dark.gam), which matches "counts as loot only if the shop papyrus was bought". The exact condition is UNVERIFIED.
- **Design caveat:** a found note that leads players to the masks without the papyrus may give worthless pickups. Either gate the note on the papyrus or word it as a collector's errand.
- Hazards:
  - AirMage 1533 at (302.5, -262.5, 19.2) on the palace 1/F.
  - FireElements 1040 at (285, -90, 0) and 1266 at (283, -117, 1) in Civic, on the way to the theatre.
  - Remains with FireCrystal 1198, AirCrystal 1514 and HealingPotion 1520 at (315, -252, 16) on the palace 1/F.
- From the walkthrough only: "enter from the Theatre Corridor"; "rope arrow to beam, up to balcony, along corridor".

**2. Sketch framing (two panels; the sites are about 95 ft apart in y and 38 ft apart in z)**
- Panel A, theatre: bbox x 262..335, y -180..-120 (73 × 60 ft), z -10..10. 104 polys.
  - "?" at (289.4, -154.8), z 4.2. Label "stage" at (293, -158) and "seats" at (312, -150).
  - Warning "fire elementals" at the top-right edge, about (284, -120).
- Panel B, palace: bbox x 295..365, y -280..-215 (70 × 65 ft), z 14..45. 193 polys.
  - "?" at (320.5, -244.9). **Vertical:** 2/F, z 42.
  - "brazier" marks at (317.5, -244) and (332.5, -244).
  - Label "hall below (braziers)" at (324, -264).
  - Label "rope up here?" at (325, -250), marked as walkthrough.
  - Warning "air mage" at (302.5, -262.5).
- A single combined frame (x 260..365, y -280..-120, 105 × 160 ft) slightly exceeds the 150 ft guideline. Use two panels.

**3. Placement (FOUND)**
- **[274.5, -71.0, -6.0, 0], floor.**
  - Civic entrance, where M2C (Marketplace to Civic) meets Civic. Floor -6.0 is confirmed; a z 8 surface is overhead.
  - Next to dead-adventurer remains: arm+hand 1381 at (276.6, -72.9, -6.0), FireCrystals 1379/1380 at (273, -75, -5.9), Torch 1378 at (275, -62.7).
  - The remains are about 2 ft away, and the spot is not covered by objects.
  - It is reached before both the theatre and the palace.
  - The Civic has no furniture.

**4. In-fiction**
- Writer: Sangar, the explorer Bram's letter (m9tip2) is addressed to. These would be his own notes ("two on the stage where the players left them, the third between the braziers upstairs in the palace"), and the remains at the Civic gate are his. This dovetails with the shop papyrus: m9tip2 "Sangar -- ... I'd be particularly interested in any ritual headresses and masks... if you ever found something dating back to the Precursors, I'd make you a rich man. -- Bram Gervaisius".
- Civic readables for colour: m9vatorn (LC_Scroll 1372 at (315.1, -49.6, 10.1), Civic L08) "the coliseum he built for his people will be closed for a year and a day"; m9ruitan (1376, Civic L04) "The tower must not fall."

---------------------------------------------------------------------------------------------------
## 10a: Graveyard tomb vases (FOUND), miss10 Undercover

**1. Verified facts (data)**
- Room Graveyard (child of LowerFloor): x -180..-113, y -84..-32. Open-sky courtyard, floor -47.
- Five TrVaseGold (`TrVase < IsLoot`), all at z -46.61, each inside a small roofed tomb (interior about 4 × 4 ft at y -82..-78, tomb roof -35):
  - 736 at (-119.92, -78.91)
  - 729 at (-131.92, -78.91)
  - 725 at (-146.96, -78.70)
  - 724 at (-159.96, -78.70)
  - 723 at (-174.96, -78.70)
- Vases have no diff flags.
- Tomb plaques (GoldPlaque, z -39.2, heading 180, on each tomb front at y -76.2):
  - 637 at x -120: no P$Book link. Wainwright by elimination, text `m10wain` (UNVERIFIED link).
  - 638 at x -132: M10Mason.
  - 639 at x -147: M10Dale.
  - 640 at x -160: M10Terr.
  - 641 at x -175: M10Theo.
- Flat Switch 608 at (-132.0, -78.6, -37.3) is inside Mason's tomb. It is lock-release #1 ("One resides with Brother Mason").
- Other features:
  - HammerStatue 488 at (-147, -52, -42) in the courtyard centre.
  - Gravestones 629/632/634/635/636.
  - Ham Guard 554 at (-143.3, -59.3, -43.3), with alarm-sounder behaviour 671 nearby.
- Access: the graveyard opens at its north (-x) end into NovicesLeft (x -197..-180) and the SparringRoom. The Left Priests' Quarters (x -171..-100, y -49..-27) border it but have no door into it; their doors face the corridor at y -24.5.

**2. Sketch framing**
- bbox x -186..-110, y -90..-25 (76 × 65 ft), z band -48..-44. 192 floor polys, 122 of them open-sky.
- Marks:
  - Five "?" at the vases (positions above), each labelled with the tomb name: Wainwright, Mason, Dale, Terrence, Theol (in x order -120 → -175).
  - Hammer statue at (-147, -52).
  - Label "novices' dorm →" at the top edge, about (-183, -45).
- Warning "guard" at (-143.3, -59.3).

**3. Placement (FOUND)**
- **[-169.3, -40.4, -44.42, 0]**, on table 283 (`table < Tables`) at (-167.9, -40.4, -45.7), heading 0, in a Left Priests' Quarters cell (door 326 at (-160, -24.5)).
  - Top = -45.7 + 1.29 = -44.42; floor -47 is confirmed.
  - The table already holds BreadLoaf 288 at (-167.8, -40.4), Salt Jar 289 at (-166.4, -39.9) and bottle 290 at (-166.9, -40.6). The proposed spot is 1.5 ft toward the table's -x end, clear of the bread (which spans x -168.2..-167.4) and still inside the table edge at x -170.3.
- Alternative (open floor): NovicesLeft has only footlockers and bunkbeds; nothing better.

**4. In-fiction**
- Writer: a disgruntled novice or a gravedigger brother grumbling that each brother goes into his tomb with a gold vase. Or a fence's note, "Hammers bury their brothers rich".
- Plaques to quote:
  - Mason: "Here lies Brother Mason, truest of scholars."
  - Dale: "Here lies the unhappy Brother Dale: buried here as a symbol of lessons not learned."
  - Terrence: "Here lies Brother Terrence: he fought the unrighteous to his last breath."
  - Theol: "Here lies Father Theol: a teacher without peer, yet ever a student of discipline."
  - Wainwright: "Here lies Brother Wainwright: May his wheels turn forever in the Hereafter."
- Also m10instructions: "One resides with Brother Mason."

---------------------------------------------------------------------------------------------------
## 10b: Gold Hammer under the Foyer hammer display (BOUGHT), miss10

**1. Verified facts (data)**
- Reward: GoldHammer 720 (`Hammers < Weapon`) at (-77.74, 0.01, -32.89), heading 270, room Foyer (x -96..-60, y -25..25). No diff flag.
- The display:
  - It is a raised plinth: x -83..-76, y -4..4, top -33, with steps at -34. The Foyer floor is -35.
  - SmallHammerIco 15 (scale 0.5) stands at (-80, 0, -30.2) on the plinth.
  - The giant hammer head is architecture above it: brush top surfaces at z -23.3..-21.3 over x -84..-76, y -4..4.
  - The gold hammer lies on the plinth's +x (gate-side) edge, under the hammer head.
- Entry:
  - Front gate portcullis 606 at (-62.8, 0, -31.0) from CentralStreets.
  - Flat Switch 607 at (-64.2, 5.4).
  - PassRuined/EntranceFail buttons at (-59, -9.1).
  - The display is about 15 ft inside the gate, dead centre.
- Readables and objects:
  - PosterScroll 188 at (-75.4, -23.8, -30.0), book M10notic.
  - Doors 125/472 at y ±24.5 lead to BarracksLeft/Right. Door 473 at (-96.5, 0) leads on to the Center.
- From the walkthrough only: "under the giant hammer display". This is consistent with the data.

**2. Sketch framing**
- bbox x -100..-50, y -30..30 (50 × 60 ft), z band -36..-30. 70 polys.
- Marks:
  - "?" at (-77.7, 0.0) on the plinth.
  - Label "great hammer" at (-80, 0).
  - Label "front gate" at (-62.8, 0).
  - Label "barracks" at (-79, ±24).
  - Label "notice" at (-75.4, -23.8).
- Warnings: Hammerite guards and the gate alarm. GateCaller/AlarmSounder behaviours 521/201 are near the gate at (-57.4, -2.6) and (-66.9, 8.7). Guards' exact patrols were not checked.

**3. Placement:** n/a (bought).

**4. In-fiction**
- Seller: a pilgrim or ex-novice: "pilgrims tuck little offerings under it".
- Lore:
  - M10notic: "In light of the recent break-in at Cragscleft, all Temple patrols will be doubled until further notice."
  - The m10hallpass names "his Eminence, the High Priest Markander" and "Brother Sachelman". It is the player's disguise papers, Name_HallPass 650 at (28.1, -103.1) by the start.

---------------------------------------------------------------------------------------------------
## 11a: St Yora's kitchen: hearth goblet + rafter fire arrows (FOUND), miss11 Return to the Cathedral

**1. Verified facts (data)**
- Kitchen: room St_Yoras, floor 0, x -106..-84, y -123..-98.
- Hearth goblet:
  - GoldGoblet 886 at (-92.16, -120.61, 1.16), heading 57.
  - It sits on the raised hearth floor (z 1.0, x -100.5..-91.5, y -122.5..-119.5) at the hearth's +x end. The hood/mantel is at z 6.
  - Facing the hearth (toward -y), +x is on the player's left, which matches "crouch, look left".
- Rafter fire arrows: FireCrystals at z 13.3 on the rafter at z 13.2 (beam y -112.8..-111.2, segment x -98.2..-93.8):
  - 749 at (-96.8, -112.1): all difficulties.
  - 745 at (-96.0, -112.0): DiffDestr=04.
  - 748 at (-97.8, -112.2): DiffDestr=06.
  - Normal 3, Hard 2, Expert 1, which matches the walkthrough.
- Kitchen rafters: two beams along x at y -112..-111 and y -117..-116 (z 13.2), crossed by beams at z 14.2.
- Other kitchen items: GoldPlate 885 at (-96.2, -102.5, 0.0) in plain view; pans, pail, knife.
- Refectory: next room south (+x), x -84..-58, y -110..-85. It holds tables 49/51/54, pew 52, and the ledger handwritledger 605 at (-66.4, -104.0, 2.8), book m11alch, on table 49 with HealingPotion 812.
- Nearby undead: Zombie 413 at (-63.1, -98.9, 15.3) upstairs; zombies 510 at (-49.8, -89.5) and 461 at (-49.6, -119.0) on St Yora's ground floor; FredTheHaunt 412 at (-33.2, -90.5).

**2. Sketch framing**
- bbox x -110..-55, y -126..-85 (55 × 41 ft), z band -1..15. 128 polys. It covers the kitchen and refectory, which is the approach.
- Marks:
  - "?" at the hearth (-92.2, -120.6), label "crouch, look left" (z 1).
  - "?" at the rafter (-96.8, -112.1). **Vertical:** z 13.2, label "rope arrow up".
  - Label "kitchen" at (-95, -108).
  - Label "refectory" at (-70, -98).
- Warning "zombies" at (-50, -100) at the right/bottom edge.

**3. Placement (FOUND)**
- **[-74.9, -93.9, 2.58, 62]**, on table 51 (`table < Tables`) at (-74.9, -93.9, 1.3), heading 62, in the refectory next to the kitchen.
  - Top = 1.3 + 1.29 = 2.58; floor 0 is confirmed.
  - The table is clear.
  - Table 49 in the same room holds the vanilla m11alch ledger.

**4. In-fiction**
- Writer: St Yora's cook or a kitchen novice. Example: "I hid Brother Prior's good cup in the cold hearth... and the fire crystals for the ovens are up on the beam where the novices can't reach".
- Lore:
  - Plaque m11yora: "St. Yora's".
  - m11alch (same room): "The priests shall no longer doubt their decision to give me allowance to convert the unused storage room in the winter tunnels into an alchemy laboratory..."
  - m11bckgd (1241, Entrance): "Our own fallen brethren rise from death and turn on us, cold light aflame in their eyes."

---------------------------------------------------------------------------------------------------
## 11b: Nave roof beams: gem + gold hammer (BOUGHT), miss11

**1. Verified facts (data)**
- Gemstone 865 at (22.41, 17.95, 24.10), room Transepts.
  - It is on the **East Beam**, a 1 ft wide floor at z 24.0, x 11..35, y 17.5..18.5. The mirror West Beam is at y -18.5..-17.5.
  - It sits at the beam's midpoint (x 23), which matches "halfway along".
  - Both beams join the attics: NE at x -5..9, y 16..34, z 24, and NW at x -9..7, y -40..-16, z 24. The nave floor is 0.
- GoldHammer 860 at (80.00, -17.55, 8.11), room SWWing.
  - It is in a window recess (floor 8.0, x 79..80.5, y -21..-17) at the west end of the **South Ledge**: z 8.5 across the inner entrance wall at x 67..79, y -17..12.
  - Above it, the **South Beam** is a 1 ft wide floor at z 20.0, x 73.2..74.2, y -12..12, room Entrance. The drop from the beam to the ledge is about 11.5 ft.
  - "South" is the entrance end (+x).
- Neither item has a diff flag.
- Nearby, not part of this secret: GoldGoblet 863 in FootLocker 222 at (69.2, -20.5, 21.8), SWWing upper floor 20.
- Undead below in the nave:
  - Haunts 409 at (59.5, -9.3), 414 at (54.6, -0.6) and 817 at (19.2, 4.8).
  - Zombies 545 at (35.1, -3.9), 548 at (20.5, 26.6) and 549 at (-2.3, 4.0).
  - No diff flags on these.

**2. Sketch framing**
- bbox x -10..85, y -40..40 (95 × 80 ft), z band 7..25. 190 polys (30 outdoor). Draw the nave outline plus the beams.
- Marks:
  - "?" at the gem (22.4, 18.0). **Vertical:** z 24, label "East Beam, halfway".
  - "?" at the hammer (80.0, -17.5). **Vertical:** z 8, label "South Ledge window".
  - Line for the South Beam (73.7, -12 → 12) at z 20, with "drop" arrow.
  - Label "altar" at (3, 0).
  - Label "main doors" at (78, 0).
  - Label "nave" at (40, 0).
- Warning "haunts below" at (55, -5).

**3. Placement:** n/a (bought).

**4. In-fiction**
- Seller: a roofer or steeplejack who repaired the leads before the fall, or a thief who saw a novice hide a gem up there.
- Lore:
  - The m7 plaque reused in m11 (GoldPlaque 824 at (81, 0, 8) by the doors), m7evil: "Warning: Great evil resides in this place... The doors are sealed..."
  - m11bckgd: "Our mighty doors availed us naught, for the assault was from within."

---------------------------------------------------------------------------------------------------
## 11c: Gold hammers at the cemetery graves (FOUND), miss11

**1. Verified facts (data)**
- Room Cemetery (child of Grounds): x -263..-171, y -14..86, open sky, floor about -6..-5.
  - The cemetery is divided into walled blocks with gateways.
  - Cemetery_Gate is at (-170, 12) on the cloister side.
- GoldHammer 900 at (-174.03, 70.76, -5.60), heading 102.
  - It lies at the foot of gravestone3 772 at (-173.0, 71.1, -3.2).
  - Location: the +x/+y block, the **south-east** of the cemetery in page terms. Renault's tombstone 932 (book `m11rgrv.str`) at (-209.2, 71.8) and the Renault_Grave room (x -208..-200, y 70..74) are in the same block.
- GoldHammer 901 at (-253.29, 16.27, -5.18), heading 266.
  - It lies at the foot of gravestone3 599 at (-254.8, 16.4, -2.8).
  - Location: the -x block, the **north-west**.
  - Murus's tombstone 775 (`m11mugrv.str`) is at (-208.4, 40.7) in the centre block. Martello's tombstone 934 (`m11magrv.str`) is at (-248.9, -3.2), with Martello_Grave (x -247..-239, y -5..-1) in the far-left block.
- Neither hammer has a diff flag.
- The labels "Murus Quarter" and "Renault Quarter" come from the AF11 walkthrough. Their block mapping is UNVERIFIED; NW and SE are consistent with the data.
- Undead: zombies 538 at (-191.7, 5.9) and 539 at (-249.0, 46.5) inside the cemetery. Murus's ghost appears at the grave during the quest (scripted).

**2. Sketch framing**
- bbox x -265..-160, y -20..90 (105 × 110 ft), z band -8..0. 130 polys, 119 open-sky.
- Marks:
  - "?" at (-253.3, 16.3), labelled "look down".
  - "?" at (-174.0, 70.8), labelled "look down".
  - Murus grave at (-208.4, 40.7).
  - Renault grave at (-204, 72).
  - Martello grave at (-243, -3).
  - Gate at (-170, 12), label "from the cloister".
- Warning "zombies" at (-192, 6) and (-249, 46.5).

**3. Placement (FOUND)**
- **[-136.4, 21.4, -11.51, 315]**, on table 133 (`table < Tables`) at (-136.4, 21.4, -12.8), heading 315, in St Vale's.
  - Top = -12.8 + 1.29 = -11.51; floor -14 is confirmed.
  - The table is clear.
  - St Vale's adjoins the cloister about 35 ft from the cemetery gate, and players come here for the vanilla Prayer of Consecration (MurusBook 579 at (-118.2, 29.4, -2.8), m11prayr) before the cemetery.
- Alternative: the gravediggers' corner of the cloister yard (Cart 123 at (-156.6, -29, -10.1); Shovel 238, Pick 535 and Pail 537 at about (-141, -27, -10)). It is thematically perfect for a gravedigger's note, but has no good flat top. Floor option: [-145.0, -27.5, -11.45, 0]. Floor -11.45 (Cloister, open sky) is confirmed by floorat. The spot is between Bush04 245 at (-147.3, -28.8) and Shovel 238 at (-141.9, -27.0), so check that the bush does not hide the note.

**4. In-fiction**
- Writer: a Hammer gravedigger or novice: "mourners leave small gold hammers at the feet of the newer stones". This ties in with the shovel and cart in the cloister.
- Lore:
  - Tombstones: "Here Lies Brother Murus", "Here Lies Brother Renault", "Here Lies Brother Martello".
  - m11murs1: "A novice passing the cemetery yestereve said he saw a strange glowing figure walking therein..."
  - m11prayr: "The Prayer of Consecration. O Master Builder! We ask Thee to bless our brother who hath died in Thy service."
