# Treasure Notes spec C: missions 12, 13, 15, 16, 17

Data source: the rebuilt missions in `mods/t1fixed.kpf` (what the game loads), read through mbscan_lib / floors / frag. My helper scripts are in `scratchpad/notes/agC/` (`ch.py`, `crun.py`, `crend.py`, and preview PNGs `f12b.png`, `f13a.png`, `s15*.png`, `s16*.png`, `s17*.png`).

## Conventions

- **Directions.** "N" means -x (page up) and "E" means +y (page right). This matches the vanilla maps. It also agrees with the walkthrough's "East Corridor" (m13), "south wall" (m15b), "south end" (m16b), "SE room" (m16c) and "SE statue" (m17a). It disagrees in two places: the m15c fire-pit panel and the m17 wine-cellar labels (details below).
- **Difficulty bits.** `P$DiffDestr` is a bitmask of the difficulties on which the object is **removed**: 1 = Normal, 2 = Hard, 4 = Expert. I verified this against the m12 stolen purse, which the research places per difficulty: obj 185 has value 6 and appears only on Normal (shrine), 186 has 5 and appears only on Hard (Lair altar), 189 has 3 and appears only on Expert (mansion). `{}` means the object is present on all difficulties.
- **Objective difficulty** comes from QUEST_DB `goal_min_diff_N` / `goal_max_diff_N` (0 = Normal, 1 = Hard, 2 = Expert).
- **No secret flags.** No mission here has any `P$DarkStat` (secret flag) records, so the data does not tag secrets. Each secret was identified from its reward contents and the switch/door links.
- **Poly counts** come from `frag.Mission(n).select(bbox, z)`, which counts only polys with every vertex inside the bbox.
- **Note footprint** assumes the Papyrus `scroll` model, about 0.56 x 2.1 ft. At heading 0 the long axis runs along y. Heading is in P$Position degrees (h*360/65536). `ztop` is the top of the supporting surface, computed as pos.z + model bbox max z * scale z.

---

## 12a: Escape! alcove stash across from the first Balcony (FOUND)

**Verified in data**
- **Stash** is in room CueRoom (Lair-EAX=Room). The alcove floor is z -94.5 and its ceiling is -85.5. Its footprint is roughly x 68..83, y 216..226.
- **Alcove contents:**
  - GoldNugget 71 at (80.9, 223.1, -94.3), all difficulties.
  - Broadhead: one per difficulty. 927 at (75.0, 223.9) Normal only, 926 Hard only, 147 Expert only.
  - Noisemaker ("Noise" archetype): one per difficulty. 23 Normal, 386 Hard, 385 Expert, all around (72.5, 220.4).
  - GasMine 917 at (75.0, 220.9) on all difficulties, plus GasMine 919 on Normal only.
  - Explosive Mine: 18 on Normal/Hard, 359 on Expert only.
  - Flashbomb 21 at (71.2, 218.7), all difficulties.
  - HealingPotion 918 at (71.6, 222.2), Normal only.
  - A skeleton lies in the alcove: 24 spine+skull, 25 arm+hand and 26 ribcage, at about (80, 222).
  - The trigger marker is named "votrap hard to reach ;P" (1013, at (77.3, 221.1, -89.9)).
- **The "floating gas arrow" is AirCrystal 34** at (87.1, 215.8, -85.6). T1 air crystals give gas arrows. It is about 9 ft above alcove level, just south of the alcove mouth. All difficulties.
- **Balcony** is not named in the data (the whole cave is room "Lair"). Geometrically it is the platform at x 43..100, y 183..202, floor z -91.0. Two staircases (x about 54 and about 87) descend to it from the start shrine. It overlooks the Lair floor (z -106) to the east.
- **Gap.** The alcove is about 15 ft east of the balcony edge (y about 201 to 216), 3.5 ft below balcony level and 11.5 ft above the Lair floor.
- **Start.** StartingPoint 11 is at (46.5, 119.7, -63). The shrine hall spans x 31..60, y 99..155, floor -66, with a raised back at -64.5. Garrett's gear lies at the back (y 152..158): Purse 185 (Normal only), Blackjack 654, RopeArrow 97, Noise 923 and Flashbomb 662.

**From the walkthrough:** the rope-arrow-and-swing method, and the name "first Balcony".

**Sketch** (bbox x 30..115, y 140..245, z -110..-60): **210 polys**, no water.
- "?" at (78, 221). The alcove is at z -94.5, roughly balcony level and not a ceiling secret.
- **Landmarks:**
  - "BALCONY" at (70, 192)
  - "stairs from the shrine" at (72, 160)
  - "floating gas crystal" at (87, 216)
- **Warning:** BugBeast 412 at (62.9, 206.8, -102.3) on the Lair floor directly below, all difficulties. Gas cloud FX 13 is at (87, 216).

**Placement:** floor of the balcony, [62.0, 193.0, -91.0, 90]. It faces +y, towards the alcove. Every route out of the shrine passes here, before the swing. Nearby objects: HealingFruit 205 at (68.2, 183.6) and WaterCrystal 934 at (72, 201.5); neither covers the spot. There is no furniture in the caves.
- Alternative: shrine floor near Garrett's gear, [52.0, 145.0, -66.0, 0], also floor.

**In-fiction:** an earlier captive of the beasts (thief or servant) who saw a man climb into the nook and never come down. Native detail: the bones lie in the stash itself. The level has no readable nearby. The only placed readable is `m12ritl` (the beasts' ritual book, in a tree hut). Its idiom could be borrowed: "Weights the Center with the Eye, fed mansblood…"

---

## 12b: Escape! silver on the South Spider Tunnel ceiling (FOUND)

**Verified in data**
- **Nuggets:** SilverNugget 75 at (200.0, 206.0, -99.8) and SilverNugget 77 at (195.0, 206.25, -101.0). Room "Lair". All difficulties.
- **They sit against the tunnel ceiling:**
  - At (198, 206) the floor is -113 and the ceiling -99, so the nuggets are about 12 ft overhead.
  - The tunnel runs E-W along x ≈ 197. It is low here (floor -111, ceiling -101 at y ≤ 203) and opens into a tall junction at (197, 219): floor -118, ceiling -94.
- **North approach:** a passage runs along y ≈ 219 from x 130 (floor -106.25) and ramps down to the junction (floor -118 from x ≈ 175).
- **Spiders** (HugeSpider, all present on all difficulties):
  - 1042 at (197.2, 181.9, -110.2), in this tunnel 24 ft west of the nuggets.
  - 1001 at (190.6, 151.0) in the hexagonal "spider pit" (ambient object 574 is named "amb spider pit").
  - 468 at (205.4, 131.0).
  - 1029 at (216.0, 237.4), SE of the junction.
- **In the data, the nuggets are the only silver pair at a ceiling.** The other silver nuggets are 58/59/60 in a tree hut, 73 at the altar, and 98.

**From the walkthrough:** "enter from the north end, turn round, look up". This matches arriving down the y ≈ 219 passage into the junction: the nuggets are overhead about 13 ft west, behind and above anyone who walks on.

**Sketch** (bbox x 120..215, y 140..245, z -125..-95): **129 polys**, no water.
- "?" at (197.5, 206), marked vertical: "look UP". Nuggets at z -100/-101, floor -112.
- **Landmarks:**
  - "from the north" with an arrow along (135→190, 219)
  - "spider pit" at (190, 151)
- **Warning:** "SPIDERS!" at (197, 182). Optionally also mark spider 1029 at (216, 237).

**Placement:** floor of the north approach passage, [142.0, 218.0, -106.25, 0]. It is about 8 ft north of AirCrystal 72 at (150.1, 221.1), lies on the way in, and is off the ramp. Floor spot.

**In-fiction:** the same captive as in 12a (a second scrap), or a Hammerite/thief prisoner who watched the spiders drag shiny things up the walls. No vanilla readables nearby.

---

## 13a: Strange Bedfellows purse in Priest Quarters E3 (FOUND)

**Verified in data**
- **Purse 608** at (-119.1, 43.7, -46.8). Room RightPriestQtrs / LowerFloor, all difficulties. It is the only Treasure-derived loot in the mission besides the quest item BuilderChisel 95.
- **Floor** z -47. The floor texture is not checked; the purple carpet comes from the walkthrough.
- **Flower pot:** Potted1 226 at (-118.0, 46.0, -44.0), 2.5 ft from the purse.
- **Room E3** spans x -122..-100, y 24.5..48.
- **Door:** door_ham_insign 329 at (-112.0, 24.5, -43.5), `P$Locked` = 1, so locked (verified).
- **East Corridor** runs along y ≈ 19..24 from x -170 to -100. Going north to south it has three doors:
  - 327 (E1): lying flat and broken, pitch 90°.
  - 328 (E2): locked.
  - 329 (E3): locked, the southernmost.
- So "first door from the south" = 329 (verified).
- **South end of the corridor:** LowerDiningRoom. It has gold chairs and plates strewn about; its table is sloped/broken brush.
- **Other furniture in E3:** FootLocker 77, Armiore 220, bunks 76/219, table 222 with Apple 224 and bottle 225 at (-103.1, 41.0), chair 223. There is an InvertedHammerGraf (graffiti) 520 on the wall at (-115.2, 24.0).

**Sketch** (bbox x -175..-78, y -2..58, z -49..-40; lower floor only): **172 polys**. A wider z band picks up the upper floor (Chapel) over the same footprint.
- "?" at (-119.1, 43.7).
- **Landmarks:**
  - "East Corridor" at (-140, 21)
  - "locked door" at (-112, 24.5)
  - "flower pot" at (-118, 46)
  - optional "broken door" at (-163.6, 31.5)
- **Warnings:**
  - HugeSpider 536 at (-129.0, 11.3, -45.9) in the HighPriest room next door (all difficulties)
  - ApeBeast 182 at (-150.8, 63.0) in the Garden

**Placement:**
- **Primary:** Library table 297 (upper floor, west wing) at (-147.8, -43.4, -33.71), heading 90.
  - Top = -33.712 + 1.288 * 1 = **-32.42**. The floor below is -35.0, so the table checks out at 2.6 ft.
  - Red book 303 lies at the table centre (footprint x -147.7..-147.5, y -44.0..-42.6).
  - Spot: **[-147.8, -41.6, -32.42, 90]**. With the long axis along x it sits clear of the book and inside the table (x -149.1..-146.5, y -45.8..-41.0).
  - Caveat: the library is on the upper floor, near Center/Main Church. The data does not prove the player passes it before the lower floor.
- **Alternative** on the same corridor: FootLocker 75 in E1 (broken door, open) at (-151.7, 44.3). Top = -45.237 + 1.763 = **-43.47**. Spot [-151.7, 44.3, -43.47, 270].
  - Caveat: arriving from the south, E1 comes after E3.

**In-fiction:** a Hammerite brother's private complaint (or the library keeper's) about the brother in the end cell who hides coin despite the vows. Usable vanilla lines placed in this level:
- Compendium Vol. 199, m10vo199 (obj 579, library): "A flaw in a man's righteousness encompasses his death."
- Vol. 141, m10vo141 (obj 577): "a mistake may be mastered, but a lie lasteth forever on the tongue."
- Vol. 53, m10vo53 (obj 625): "To use thy chisel is to blunt its edge 'gainst the stone."
- Grave plaques (m10dale and others): "Brother Dale… Brother Mason… Father Theol…" These are usable brother names.

---

## 15a: Thieves' Guild roulette secret door (BOUGHT)

**Verified in data**
- **Link chain:** Wheel 840 at (-54.1, -56.6, -7.2) → `L$ControlDevice` → Flat Switch 1911 at (-49.0, -69.2, -5.4) → `L$ControlDevice` → SecretDoor4x8 56 at (-52.0, -68.5, -7.0), heading 270 (stone). The wheel sits on RTable 829, the roulette table, at (-54.0, -53.7, -9.5), top -8.03.
- **"Table with silver coins":** SilverCoinStack 1199 at (-54.0, -52.9, -7.7) is on that same roulette table.
- **Rooms:** GamblingDen; the door is at the west edge of room EnterGuild (x -52..24, y -74..-54). Den floor is z -11.
- **Behind the door,** a passage runs west along x ≈ -52, descending from y -70 (z -11) to y -120 (z -29). It reaches WQtrDon&Reub / WMCorridor (Middle Sewer); ambient object 1009 there is named "amb secret door to guild" (-51.6, -120.1, -24).
- **The other roulette wheel,** 809 at (-57.3, 6.3), has no links and is a decoy.
- **Guard post:** ThiefBowMan 695 at (-56.5, -34.0, -7.6), removed on Normal (Hard/Expert only). Table 905 at (-49.7, -40.4). ThiefGuard 1299 at (-56.5, -10.1) is present on all difficulties.
- All of these are present on all difficulties unless stated.

**From the walkthrough/map:** the name "Overlord's Fancy", and the vanilla map's "SECRET DOOR???" note.

**Sketch** (bbox x -75..-15, y -130..-25, z -31..-9): **61 polys**.
- "?" at (-52, -68.5).
- **Landmarks:**
  - "roulette wheel" at (-54, -56)
  - "to the Middle Sewer" at (-51, -120), with an arrow along the passage
  - "guard post" at (-56.5, -34)
- **Warnings:**
  - bowman at (-56.5, -34), Hard/Expert only
  - guard 1299 just outside the frame at (-56.5, -10)

**In-fiction:** sold by a Downwinder fence or a den croupier. Lore:
- Poster m15rest at (-44.2, 9.0): "Deliveries to the back door only."
- m16ttdprdonal poster: "Donal's turf - stay out!"

---

## 15b: Thieves' Guild tapestry with a gem and a potion (FOUND)

**Verified in data**
- **Tapestry:** FlutterBan2_0 1264 at (84.9, -80.0, -10.0), heading 270. It is a vertical plane at x ≈ 84.9 spanning y -83.7..-76.3, so it hangs on the +x (south) wall (consistent with the walkthrough). It has a SlashStim receptron, so it can be cut.
- **Behind it,** in a wall niche (room "?"), about 4.5 ft above the hall floor (-14):
  - Gemstone 1266 at (85.2, -79.0, -9.7)
  - HealingPotion 778 at (85.2, -80.5, -9.4)
  - All three objects are present on all difficulties.
- **Hall:** room USouthRoom / UpperFloorSouth, x 44..84, y -100..-78, floor -14. The floor texture `Sewer2/rug5` covers x 58..74, y -100..-80. That is the "carpet", but its red colour is UNVERIFIED.
- **Next door** (x 84..100, y -112..-88): table 1291 with a vase, sleeping servant 926 at (96.3, -110.0).

**Sketch** (bbox x 15..95, y -150..-45, z -16..-8): **116 polys**. It covers Davey's armoury room and the rug hall.
- "?" at (85, -80), on the wall line.
- **Landmarks:**
  - "rug hall" at (66, -90)
  - "arms table" at (28, -136)
- **Warning:** UnarmedMaleThief 858 at (48.6, -68.1), knockout-able. Sleeping servant 926 at (96, -110) is optional.

**Placement:** the brush work-table in the armoury room, beside the vanilla note m15fight ("Davey") at (26.6, -136.8, -9.4).
- The table top is world geometry, not an object: z **-9.5** over x 26..29.5, y -143..-130. The room floor is -13.
- Arrows, crystals, the Davey scroll and goblet 1263 all sit along x ≈ 26.5, plus the goblet at (29.5, -141.2).
- Free spot: **[29.0, -135.0, -9.5, 0]**.
- This room is the west (sewer-side) end of the south quarter, so it is plausibly reached before the rug hall. Route order is UNVERIFIED.
- Alternative: table 1291 at (87.6, -92.9, -14.21), heading 90, top -12.92. Vase 1292 sits on the centre, so the free spot is [87.6, -91.1, -12.92, 90]. It is just through the wall from the niche.

**In-fiction:** a Downwinder (Donal's man) who stashed a stone behind the hanging. Lore:
- m15fight: "Davey / Till Donal and Reuben quit their bitchin, best we just stick to our own turf. I'm too much Donal's man to risk it northside."
- Magrin's quarters (plaque 1399 at (77.0, -26.7)) are in the same quarter.
- m15magrin: "Use the back door -47-".

---

## 15c: Thieves' Guild Thom's fire-pit panel (FOUND)

**Verified in data**
- **Bracelet 1191** (IsLoot) at (-362.3, -26.4, -18.1). Room NMSmRoom / NorthMaint.
- **The bracelet is placed on all difficulties.** The goal "Retrieve Lord Randall's bracelet" (goal 5) has goal_min_diff_5 = 1 and goal_max_diff_5 = 2, so the **objective appears on Hard and Expert**, not on Expert only. On Normal the bracelet is plain loot.
- **Fire pit:** doused_campfire 1353 with Flame 1360 and fire FX at (-362.3, -28.4), on a raised octagonal hearth (top -16.6). The room floor is -18.5.
- **Panel:** FloorPanel 1473 (slidy_door) at (-362.3, -25.8, -17.7). It is banked flat, 2x2 ft, with no links, so it is presumably frobbed directly (UNVERIFIED in game). The bracelet sits in the pocket under it (pocket floor -20.25).
- **Direction discrepancy:** the panel is on the **+y side** of the fire, which is "east" by our map convention, but the walkthrough says west.
- **Room** spans x -372..-348, y -38..-14.
- **Thom's Quarters plaques** (m16ttdprthom): 1273 at (-346.0, -19.6) and 1396 at (-349.0, -12.0).
- **Doors:** 1062 at (-347, -23) and 1078 at (-352.5, -13).
- **Table 1352** at (-354.2, -30.7) holds Reuben's letter m15rbkey (559), MoneyBox 1397, Key4 158 and GoldCoinStack 1376. Bunk 1350 and Pew 1351 are also in the room.
- **Merchant 1027** (Bystander) at (-361.2, -17.5) is in the room. That it is Thom is UNVERIFIED.

**Sketch** (bbox x -392..-335, y -62..8, z -24..-8): **64 polys**.
- "?" at (-362.3, -26), touching the hearth.
- **Landmarks:**
  - "fire pit" at (-362.3, -28.4)
  - "Thom's Quarters" at (-347, -20)
  - "bunk" at (-367.7, -17.5)
- **Warnings:**
  - ThiefGuard 1488 at (-346.2, -8.1), all difficulties
  - ThiefGuard 1843 at (-342.9, -24.4), Hard/Expert only
  - the occupant 1027 at (-361.2, -17.5)

**Placement:** table 2187 in the North Quarter (NQSmRoom) at (-179.5, -78.7, -17.71), heading 91.5.
- Top = -17.712 + 1.288 = **-16.42**. Floor -19.
- Candle 2189 at (-179.3, -77.5) and chair 2188 are beside it.
- Spot: **[-179.5, -79.8, -16.42, 0]**, clear of the candle.
- It is on the way from the guild sewers to the North Maintenance rooms. Route order is UNVERIFIED.
- Not table 1288: that one already carries Nightdive's bracelet rumour 2129 at (-104.3, -102.5).

**In-fiction:** one of Reuben's men or a servant who has seen Thom kneel at the hearth. It complements Nightdive's line rather than repeating it.
- m16ttdprbracelet: "The Randall job went smoothly, but why is it always the bosses who reap everything? I hear Thom has Lord Randall's bracelet tucked in his quarters, the bastard."
- m15rbkey: "Thom, You are my number one man… I've also trusted you with the only key to my mansion…" (signed "Reuben").
- m15reubh: "Pay tributes at Thom's quarters, in the northside maintenance rooms."

---

## 16a: Mage Towers secret study in the Central Library (BOUGHT)

**Verified in data**
- **Rewards:**
  - MageGlasses 654 at (44.5, -42.5, -30.9) on desk 639 ("RamirezDesk" archetype; top -30.97)
  - GoldGoblet 1328 at (46.0, -42.9, -30.6)
  - WaterCrystal 561 at (43.1, -42.9)
  - All are in room Library / Mage Keep on all difficulties.
- **Objective** goal 3 (reading glasses) has min_diff 1 and max_diff 2, so it applies on Hard/Expert.
- **Door:** LibrarySecretDoor 401 (SecretDoor4x8) at (44.0, -29.5, -30.0), heading 90. Its wall plane is at y ≈ -29.5 and the study lies on the -y side (x 38..50, y -45..-30, floor -34).
- **Openers:**
  - Outside: CamoButton-Book 513 at (51.2, -22.5, -26.3), heading 225, scale 2.5. It is a book on the diagonal bookcase wall next to the door.
  - Inside: Up/Down Switch 1175 at (40.5, -31.3, -29.0).
  - Both are linked by `L$ControlDevice` to 401.
- **2/F library floor** is -34. The lower library (-50) lies under the open well.
- **Mages:**
  - FireMage 901 at (77.0, -8.0, -30.8) on 2/F, by desks 897/709
  - EarthMage 175 at (66.0, 29.8, -46.8) and AirMage 41 on the lower levels

**Sketch** (bbox x 25..80, y -50..10, z -36..-26): **43 polys**. Large polys crossing the frame edge are dropped; widen the frame if the draw looks sparse.
- "?" at (44, -38) (the study).
- **Landmarks:**
  - "the book" at (51.2, -22.5)
  - "blank wall" at (44, -29.5)
  - "2/F stairs" at (38, -10)
  - "reading desks" at (70.5, 0)
- **Warning:** "fire mage" at (77, -8).

**In-fiction:** sold by someone who overheard the librarian. Native lines:
- $MG210605 (Verlin): "…report that Verlin the Librarian has progressed excellently with the project in the secret study. Tell them also that Verlin has most-skillfully filed the Ritual of Opening in its proper location…"
- m16b01azr is addressed "Mage Verlin".
- The unplaced m16b13open ("The Ritual of Opening…") is the "filed" book.

---

## 16b: Mage Towers dungeon secret room (FOUND)

**Verified in data**
- **Stash room:** room Dungeon / Underground, floor -74, about x 46..55, y 62..80. All items on all difficulties.
- **Contents:**
  - SilverCoinStack 291 at (54.9, 76.1, -69.6) and 569 at (55.0, 70.8, -69.6), on shelf surfaces at about -69.9 / -68.4
  - SilverNugget 1318 at (54.8, 68.5, -66.6)
  - Gemstone 1317 at (48.6, 80.7, -72.2), by FootLockers 1322 and 119
  - WaterCrystal 111 at (51.7, 80.6)
  - bottle 609
  - OldCrateSealed 76/110/120 at about (43, 63.5)
- **Ladder** ladder15 77 at (45.0, 71.9) rises 15 ft. Ambient object 1263 at (41.4, 76.3, -56.8) is named "amb sec door"; this is the route from the maze trapdoor (walkthrough).
- **Entrance:** SecretDoor4x8 623 at (46.5, 42.0, -70.0), heading 180, with no links (frobbed directly). It is in the **south (+x) wall** of the octagonal ring corridor (ring floor -74, x -35..44, y -10..75). A passage leads from it east along x ≈ 47..53 to the stash room.

**Sketch** (bbox x 0..65, y 10..90, z -76..-62): **71 polys**.
- "?" at (51, 74).
- **Landmarks:**
  - "secret door" at (46.5, 42)
  - "ladder up (maze trapdoor)" at (45, 72)
  - "dungeon ring" at (38, 25)
- **Warnings:**
  - MageBowMan 906 at (-28.9, 31.4, -70.6) on the N side of the ring, outside the frame; use an edge arrow pointing -x
  - MageGuard 887 at (-34.0, 78.0, -79.2) in the lower dungeon

**Placement:** jailers' table 1520 in the dungeon guard room by the keep entrance (MetalDoor 297 at (28.0, -11.5)) at (10.8, -27.8, -72.71), heading 344.
- Top = -72.712 + 1.288 = **-71.42**. Floor -74.
- The table is empty; chairs 1523/1525 stand beside it.
- Spot: **[10.8, -27.8, -71.42, 344]**.

**In-fiction:** a dungeon guard's or jailer's note about a private stash past the ring, and the door that "isn't on any plan". Lore:
- m16b08exit (Lab Journal, obj 659, in the dungeon): "There is still the one secret entrance that we can use to traverse the sewers. The guards that patrol it will deal with anything unfortunate enough to struggle out of that muck. - Adept Haseki Beyzar"
- m16b10shp is addressed "Cellarer Abrucha" and mentions "young Lucca".

---

## 16c: Mage Towers attic rafter nugget (FOUND)

**Verified in data**
- **GoldNugget 48** at (16.1, 3.6, **0.7**). Room Attic / Mage Keep, all difficulties.
- **Beam:** it lies on a brush beam whose top is z **0.5** (underside -1.0). The beam spans x ≈ 14..17 across the whole central attic corridor (y -10..+11). The attic floor is **-10**, so the nugget is about 10.7 ft up.
- **The beam ends at the doorframe** of Wood4x8 door 232 at (16.0, 11.5, -6.0). That door leads into the room x 0..22, y 12..25, which is "SE" by our convention: bunks 1197/1200, footlockers 1198/1199, sleeping servants 1925 at (5.2, 20.5) and 854 at (-3.2, 20.5). This matches "rafter above the SE room's doorframe".
- The walkthrough's "west section" does not fit: the beam is in the central corridor.
- **Attic stairs** (from 2/F, -29.5) arrive at about x 8..22, y -24..-17, so the nugget beam is right by the stair head.
- **Captain Regalio's quarters** are through MetalDoor 1129 at (35, 0). His GoldNugget 1326 at (59.2, 4.6) is a different nugget.

**Sketch** (bbox x -25..40, y -28..30, z -12..2): **112 polys**.
- "?" at (16.1, 3.6), marked vertical: on the rafter, z 0.7, about 11 ft up, "rope arrow".
- **Landmarks:**
  - "SE room door" at (16, 11.5)
  - "stairs" at (15, -20)
  - "Captain's door" at (35, 0)
- **Warnings:** "guards" at MageGuard 737 (28.6, 0.5) and MageGuard 711 (27.6, -15.3), both patrolling the corridor on all difficulties.

**Placement:** servants' table 59 in the NW attic room (off the same corridor, 20 ft from the stair head) at (-3.0, -17.8, -8.71), heading 0.
- Top = -8.712 + 1.288 = **-7.42**. Floor -10.
- IronGoblets 1934 at (-3.7, -18.5) and 1935 at (-1.9, -17.2) are on it.
- Spot: **[-4.9, -17.8, -7.42, 0]**. With the long axis along y, it fits the table (x -5.4..-0.6, y -19.1..-16.5) and clears the goblets.
- Servant FemServ2 467 is at (-20.3, -18.7) in the same room.

**In-fiction:** a servant ("A servant swears he saw gold glinting atop a rafter") writing to another servant. Use servant names from m16b10shp: "young Lucca", "Cellarer Abrucha". m16b11tower: "Notice to all servants and guards… the four towers of Mage Keep are sacrosanct and thus off limits to the Commons."

---

## 17a: Song of the Caverns statue nugget, 2/F SE (FOUND)

**Verified in data**
- **GoldNugget 548** at (14.5, -3.7, **35.2**), all difficulties. It lies at the feet of MuseStatue 137 at (14.0, -6.0, 38.4); the statue base is at about 35.0.
- **Niche:** the statue stands on a ledge whose floor is **35.0** and ceiling 45.
- **East ramp:** the ledge overhangs the east (+y) of the two ramp pairs, which spans y -15..0. The ramp climbs south: z 17 at x 10, 19.75 at x 14, 24.25 at x 20, 27.75 at x 25 and 31.5 at x 30, up to the 2/F landing (33).
- Under the statue the ramp floor is 19.75, so the nugget is about 15 ft above it.
- "Halfway down the East ramp" is about (22, -4, z ≈ 25.5) (walkthrough method).
- **Twin statue:** Statue3 135 at (-14, -6, 38.3) is the N twin over the descending half; it has no nugget.
- **West pair:** MuseStatue 1082 and Statue3 48 at (∓15, -42) stand over the west ramp pair.
- **Auditorium door** Door10 38 is at (0, 21.5).

**Sketch** (bbox x -5..50, y -30..15, z 15..37): **70 polys**.
- "?" at (14.5, -4.5), marked vertical: statue ledge, z 35, about 15 ft above the ramp.
- **Landmarks:**
  - "East ramp" at (20, -8)
  - "rope from here" at (22, -4)
  - "2/F landing" at (38, 0)
  - optional "statue (no gold)" for 135, which sits outside the frame at x -14
- **Warnings:** no AI within 30 ft. The nearest guards are OperaGuard 1389 at (-41.7, -50.7, 36.4) and 996 at (-37.2, -39.8) on 2/F to the NW.

**Placement:** CabinetTable 1319 in the 1/F lobby just south of the ramps (floor 17) at (41.5, -7.5, 19.365), heading 90.
- Top = 19.365 + 2.365 = **21.73**.
- Its neighbours 1347 (with potted plant 1345) and 1346 are at y -15.5 and -23.5.
- 1319 is empty: spot **[41.5, -7.5, 21.73, 0]**. The table footprint after rotation is x 40.3..42.7, y -9.8..-5.2.

**In-fiction:** an usher, stagehand or jealous rival who saw "Lord B." leave a gift at a statue. Native lines:
- m17gift (obj 160): "I write in hopes that you will consent to a stroll this evening on the 2nd floor promenade. I promise I will not arrive empty handed… I have for you a most special gift - one fit for a queen… Your most ardent admirer, Lord B."
- Also usable: "Carmella", "Mr. Cribs, Director of Music", "Lady Valerius".

---

## 17b: Song of the Caverns four hidden fine wines (BOUGHT)

**Verified in data.** All four FineWine are in room OHBasement / OperaHouse, inside the WINE cellar. There are no other FineWine in the mission, and all four are present on all difficulties.

**Cellar layout**
- **Main floor** -8, x 34..68, y -135..-44.
- **North corridor** x 34..42. It is entered from the main basement at about (31, -89).
- **Three bays** at x 46..68:
  - W bay: y -132..-106
  - centre bay: y -104..-80, with a sunken floor at -10 and a crate platform above at z 4.0
  - E bay: y -70..-44
- **Rack rows** stand at the bays' south ends (x ≈ 64..70). The rack slots are -5.75..-2.25 (bottom) and 0.27..3.73 (top).
- **Two-level strip** at x 70..80 along the whole south side: a low passage (floor -10, ceiling 0) under an upper level at z 4.

**Matching the four wines.** The matches below are by feature. The walkthrough's N/S labels look inverted here: its "NW/NE" racks are at our south (+x) side, while its E/W labels match ours.

| Wine | Position | Surface | Data feature | Walkthrough item |
|---|---|---|---|---|
| 62 | (67.0, -57.3, -5.6) | bottom rack slot -5.75 | Lying in the E bay rack's bottom row. Two plain bottle2 (67/68) sit in the slot above it | "NE storage, bottom row centre" |
| 19 | (66.5, -119.0, 0.9) | top rack slot 0.27, about 8 ft above the -8 floor | W bay top rack | "NW top rack, needs a crate" |
| 20 | (75.6, -63.8, -9.4) | floor -10 of the low south passage, ceiling 0 | On the floor at the passage's east part | "floor at the end of the North Central corridor" |
| 132 | (60.6, -81.6, 4.6) | upper platform at 4.0 in the centre bay | Right beside WoodCrateSealed 1083 at (60.0, -83.0, 5.1) | "southern alcove beside a crate" |

**Sketch** (bbox x 28..84, y -150..-40, z -12..6): **131 polys**.
- Four "?" marks:
  - 19 (66.5, -119): "top rack"
  - 62 (67, -57): "bottom row"
  - 20 (75.6, -64): "on the floor, low passage"
  - 132 (60.6, -82): "by the crate, upper ledge"
- **Landmarks:**
  - "WINE" at (55, -95)
  - "in from the basement" at (31, -89)
- **Warning:** MaleServ1 14 at (38.3, -102.3, -3.7), a servant in the cellar corridor on all difficulties. Opera guards 424 at (-44.6, -94.6) and 891 at (-39.4, -93.2) are in the basement further north, outside the frame.

**In-fiction:** sold by one of Raoul's dismissed staff, an old cellarman who hid the best bottles before Lady Valerius took over. Native lines:
- m17sunrm (Raoul, obj 153): "When she took over here and dismissed my whole staff, all knowledge of the secret passages and rooms left with us. I return here now and then to obtain provisions…"
- m17cook (obj 1127, in the basement): "Cook- Remember to serve the ballerinas only a light supper… -Mr. Cribs, Director of Music"

---

## Status

| Note | Verdict | Caveats |
|---|---|---|
| 12a | Solid | Placement is a floor spot. "Balcony" is the walkthrough's name; the data locates the platform. |
| 12b | Solid | Nuggets are on the ceiling. Placement is a floor spot. |
| 13a | Data solid | Placement is weak: there is no upright free table on the lower floor before E3. Library table 297 (upper floor) is primary; E1 footlocker 75 is the alternative. |
| 15a | Solid | Verified link chain from the wheel through the switch to the door. |
| 15b | Data solid | Hall colour is unchecked (rug5 texture). Davey-table placement order is unverified. |
| 15c | Data solid | Panel side conflicts with the walkthrough (+y/east here vs "west"). The objective is Hard+Expert, not Expert only. |
| 16a | Solid | Verified link chain. Objective is Hard/Expert. |
| 16b | Solid | |
| 16c | Solid | Data says central corridor beam by the SE room door, not "west section". |
| 17a | Solid | |
| 17b | Solid positions | The mapping to the walkthrough's four descriptions is by feature; its N/S labels look inverted. |
