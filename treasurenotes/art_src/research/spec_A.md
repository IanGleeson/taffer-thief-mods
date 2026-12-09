# Treasure Notes: level-data spec, batch A (missions 2-6)

Data source: `mods/t1fixed.kpf` missN.mis (via mbscan_lib / floors / frag). Orientation: page right = +y (east), page down = +x (south).
Floor-poly counts come from `frag.Mission(n).select(bbox=..., z=..., medium=M)`. `medium=1` is the default; where the spot involves water, the count is for `medium=None` (pass medium=None, or water floors are dropped).
Heading = world yaw in degrees (P$Position convention: 0 = +x/south, 90 = +y/east).
Difficulty: `P$DiffDestr` (DiffDestroy) is a bitmask of the difficulties on which the object is removed: 1 = Normal, 2 = Hard, 4 = Expert. I inferred the bit order from cases that match the walkthroughs (m3 nuggets; m4sutexp = 3, Expert-only). No Diff record means the object is present on all difficulties.
Helper scripts: `scratchpad/notes/agA/` (ha.py, fd.py, nr.py, box.py, fl.py, sel.py, plot2.py). Debug plots: m3b2.png, m4a.png, m4c2.png, m5.png, m6a.png, m6b.png.

---

## 2a Bafford: banner passage to the throne-room rafters (FOUND)

**Verified in data**
- Secret banner: **742 BaffBanner** (< Banner) at (35.0, 29.9, 29.5), yaw 0, room 2South Hall. Like every BaffBanner it carries a SlashStim receptron. No Diff record (present on all difficulties, which matches the wiki's "not removed on Expert" for the Remastered). There are no DiffDestroy objects anywhere along the passage.
- Sound markers confirm the spot: `amb ctyd secret door` 1181 at (34.7, 25.4, 27.8) and `amb rafters` 724 at (34.7, 35.4, 28.3).
- "South Garden" is room **2South Hall**, a second-storey roof garden.
  - Floor z 13.0 over x 29..62, y -42..30, with an open-sky strip at x 41..51 and a row of Tree01 at x 42.
  - An upper gallery (the "balcony") at z 25.5 runs along x 29..41 from y -50 to y 30.
  - Stairs up to the gallery at x 46..51, y -24..-42 (z 14.5 → 25).
  - The banner hangs on the east wall at the gallery's east end (y 30).
- Passage behind the banner (room 2Back), z 25.5 → 28:
  - north-south at x 33..43, from y 30 to y 95;
  - then a beam into **2Throne Room** at y 95..99 (x 19..37, z 28);
  - this joins the throne-room rafters at z 27.5 (long beams x ±10..12, y 79..123; cross beams at y 98..100 and y 117..119).
- Throne room floor is about z 9..12. Sergeant **1024** (BaffSergeant) stands at (0.0, 119.9, 12.4) below the rafters. The Sceptre (VictoryLoot 74 < BaffordScepter) is at (-12.3, 124.6, 14.4) in RoomWThrone.
- Reward: none (it is a route). Taken from the walkthrough, and consistent with the data.

**Sketch framing**
- bbox (x0,x1,y0,y1) = (-22, 62, 5, 125), z = (8, 30). medium=1 gives 448 polys (2Back 249, 2Throne Room 152, 2South Hall 27, ...).
- The layering is vertical: garden z 13, gallery and passage z 25.5-28, throne floor about z 10. A tighter z = (12, 30) gives 280 polys.
- Marks
  - "?" at the banner (35.0, 29.9), z 29.5.
  - Dashed passage line: (35, 31) → (38, 60) → (35, 95) → (20, 97) → (11, 100) (rafter).
  - Labels:
    - "Garden balcony": (35, 15)
    - "Stairs": (48, -30); this is outside the bbox, so either extend y0 to -45 or draw an arrow at the left edge.
    - "Throne room": (5, 110)
  - Warnings:
    - Sergeant in the throne room at (0, 120), z 12.4.
    - Patrolling sergeant 568 at (43.3, 74.8), z 16.4, in the 2Back rooms below the passage. Key3 638 is next to him.
    - Guard 477 at (57.1, 23.1), z 16.3, in the garden; DiffDestroy=1, so Hard/Expert only.

**Placement (FOUND)**: [88.0, -13.7, 9.08, 315]
- Top of **table 824** (archetype table) in the **SE Tower ground-floor sitting room** (pews 822/823, gold chairs 825/826).
- Top z: pos z 7.8 + model "table" bmax z 1.29 × scale 1 = 9.08. The tower floor is z 6.5.
- Nothing rests on the table.
- The SE Tower opens off the South Hall and its stair leads up to 2SE Tower, which enters the roof garden at x 62..64, y -18..-10. So it is on the way up to the garden and is not part of the secret.

**In-fiction**
- Writer: a Bafford house guard, grumbling that the sergeant "appears in the throne room without using the door".
- Lore from vanilla readables and the level:
  - The steward is **Cedric** (m2memo, PostedNote 104 in the South Hall: "To all staff... The house guard is not to find this an opportunity to shirk... Cedric").
  - Bafford is "the Sir"; also "Cook" and "Housekeep".
  - m2tip2: "The guards Lord Bafford hires are slow and not very competent, but there's at least fifteen of them."

---

## 2b Bafford: sewer switch room (BOUGHT)

**Verified in data**
- Reward: **600 Necklace** (< Jewelry < Swag), loot (100, 100, 0), at (114.9, 14.5, -17.0). It lies on the water floor of a flooded room, with burnt_wood debris 602/603/1082 beside it. No Diff record.
- Wall switch: **791 Up/Down Switch** (< Levers) at (119.9, 16.6, -10.7), yaw 270. Its ControlDevice link goes to **911 Port4Vert5Horz** (Portcullis) at (102.0, 19.0, -12.0), yaw 270.
- Wooden door: **626 Door1** (D3.5x7Wood) at (110.5, 11.0, -13.5).
- Layout (all floors are water, medium 2, floor z -17; data rooms "South Street" and "Well Shack"):
  - Street manhole **969** (OblongManhole) at (128.8, -12.5, 5.1), with ladder 440 down.
  - The channel runs west along y -14..-11, then north along x 100..104.
  - The flooded switch room is east of the channel, through door 626: x 108..120, y 2..19.
  - Portcullis 911 closes the channel at y 18..20. North of it the channel continues to the water under the Well Shack (x 87..98, y 30..66).
  - The Well Shack has a second manhole, **1001**, at (89.0, 56.2, 12.1) with ladder 1157. Guard **508** (BaffGuard) stands at (101.7, 46.1, 15.8) in OneGuardVO/Well Shack.
- So in data terms the switch opens the sewer gate that links the switch room to the well-house manhole. This is the walkthrough's "gate behind the well-house guard". The walkthrough's "past the metal gate" ordering does not quite fit: coming from manhole 969 you reach door 626 before gate 911.

**Sketch framing**
- bbox (85, 140, -20, 70), z (-20, -5), **medium=None**: 28 polys (South Street water 24, Well Shack water 3, 1 air). The sewer is a plain channel, so the count is low but the plan reads well.
- With medium=1 the plan is nearly empty, so medium=None is required.
- Marks
  - "?" at (114.9, 14.5), z -17 (floor of the flooded room).
  - Switch 791 at (119.9, 16.6).
  - Labels:
    - "Manhole" (128.8, -12.5): street level z 5, ladder down.
    - "Wooden door" (110.5, 11.0)
    - "Gate" (102, 19)
    - "Well-house manhole" (89, 56)
  - Warnings:
    - Water: the whole sewer.
    - Well-house guard 508 at (101.7, 46.1), z 15.8, above.
    - Sword Guard 902 at (89.9, 33.7), z 14.2, on the street above.
    - No creatures were found inside the sewer itself. The spiders 642/757/913/914 are in the separate spider cave ("ActuallyBasement", about z -54).

**In-fiction**
- Seller: a fence or ex-servant who knew the old guard captain.
- Vanilla hook, `m2tip1` (unplaced loading tip): "Bafford's previous master of guards reportedly spent a lot of time worrying about the sewers, but the current chief is more lax."

---

## 3a Cragscleft: Nammon's hideout (FOUND)

**Verified in data** (room names: GuardStations, Tunnel, Sewer)
- Rewards, all in the hideout around (108, -67, -53.7) in data room "Sewer". None has a Diff record.

  | Object | Archetype | Contents / loot | Position |
  |---|---|---|---|
  | 948 | GoldCoinStack | (25, 0, 0) | |
  | 1010, 1022, 1023, 1024 | SilverCoinStack | 12 each | |
  | 1025 | CopperCoinStack | 5 | |
  | 1026 | WaterCrystal (water arrows) | stack 4 | (108.6, -67.9, -53.1) |
  | 937 | EarthCrystal (moss arrows) | stack 3 | (108.6, -68.5, -53.1) |
  | 1235 | Key1 | KeySrc set; FlowContact link to the corpse | (108.0, -70.4, -53.9) |

  - Coins total 78. The research's "3 water / 4 moss" is the other way round in data: 4 water, 3 moss.
- **Nammon's corpse**: 923 MaleServ1, model `exppris3` (prisoner), CretPose "crumple, die", at (105.9, -70.0, -53.3).
- Expert Felix map: **TeleportTrap 1030** at (106.5, -66.7, -53.8) has a ControlDevice link to **570 VictoryScroll (M3Felix)**, which normally sits in the Officers' Quarters at (36.0, 77.0, 13.2).
  - This fits the walkthrough's "on Expert the Felix map is here".
  - I found no Diff* record or incoming link that fires 1030, so the Expert-only condition is **UNVERIFIED**.
- West guard post: guard **484 "PostGuardWest"** at (56.5, -49.0, -39.6).
  - Post floor z -43, x 53..72, y -59..-39.
  - Lockboxes 230/231 on the wall at y -58.9; alarm lights 461/462/1117.
  - **SecCamera2 942** at (65.9, -49.2, -34.3) watches the post.
- Crawl route (room "Tunnel"):
  - The opening is at the post's north-west corner, about **(56.5, -40.5), z -43** (floor x 54..59, y -42..-38).
  - It runs west to x 50..54, y -42..-34 (z -44 → -45).
  - Then east, descending along y -38..-34 to x 62..66 (z -52).
  - Then south into the "Sewer" pocket at x 62..84, y -48..-38 (z -55).
  - Then a shallow flooded channel (water floor z -56, surface z -55.2, about 1 ft deep) east along x 62..103, y -78..-50.
  - It ends at the dry hideout ledge, x 103..109, y -78..-66, z -54.
  - The hideout lies about 50 ft east of and 11 ft below the post, under FactoryTunnelNorth/ControlRoom.

**Sketch framing**
- bbox (45, 112, -82, -30), z (-57, -38), **medium=None**: 114 polys (GuardStations 30, Sewer 27 + 15 water, FactoryTunnelNorth 22, Tunnel 14, ...).
- Marks
  - "?" at (108, -67), z -53.7.
  - Hole at (56.5, -40.5), z -43.
  - Labels:
    - "West guard post" (62, -50)
    - "Crawlway" (58, -36)
    - "Sewer channel" (85, -60)
  - Warnings:
    - Guard at the post (56.5, -49).
    - Camera 942 at (65.9, -49.2).
    - Shallow water (62..103, -78..-50).

**Placement (FOUND)**: [148.3, -38.6, -49.24, 90]
- Top of **FootLocker 767** in the **PowerStation** (factory level).
- Top z: pos z -51.0 + footlock bmax z 1.76 = -49.24.
- A Warhammer 492 lies on the floor beside it at (148.5, -35.8, -51.2). It is outside the locker footprint and below the lid, so nothing covers the top.
- Normal route: quarry start (505, 151) → mines → factory → guard stations → cell blocks. The PowerStation (x 136..155, y -44..2) comes before the guard posts.
- No furniture exists at the guard posts themselves (wall lockboxes only). Floor alternative: (80.0, -38.0, -46.0) at the south guard post, room GuardStations.

**In-fiction**
- Writer: a Hammer factory hand or guard ("Brother Keybond's search came up empty...").
  - Alternatively a fellow prisoner: Nammon is a "jackblade" who "slipped his bonds".
- m3nammon (HammerScroll 946, Officers' Quarters): "Brother Keybond - I charge thee to organize a search detail for that jackblade, Nammon. Somehow he hath slipped his bonds whilst Brother Inquistor didst turn for but a moment. Now he hath scaped with half the contents of the evidence box! Brother Carpenter hath reported a commotion to the west whilst he was repairing the stocks - start thou there. ... I wouldst rather find him in a search now than by the reek later."
- Cell ledgers name the prisoners:
  - m3b3: Dikket, Latton "Falsetale", Basso, Deirne, Tarquis.
  - m3b4: Possum, Misa, Wills, Cutty "Thiefs-pawn", Tybal.
- M3CellBlockTip mentions Dikket, a released "heretic" informer.

---

## 3b Cragscleft: broken-bridge ledge nugget in the mines (BOUGHT)

**Verified in data**
- Reward pair at **(251.7, 95.0, -123.8)**, room MineLev2:
  - **1083 GoldNugget**, loot (100, 0, 0), DiffDestroy=6, so **Normal only**.
  - **1084 SilverNugget**, DiffDestroy=1, so **Hard/Expert only**.
  - This matches the walkthrough's gold on Normal, silver on Hard/Expert.
- Twin-tower machine cave (MineLev3):
  - Floor z -148 over about x 233..262, y 60..100.
  - **Coil 1148** at (241.1, 82.8, -143.6) and **Coil 1149** at (240.8, 91.6, -143.6), with BigZapArc sparks 477/556. These are the twin towers.
  - **Zombie 775** at (252.8, 87.1, -147.3) on the cave floor, directly under the nugget.
- A ring of broken ledges at **z -124** runs round the cave walls (diamond shape, gaps between segments):
  - west segment x 233..262, y 74..80
  - north tip x 233..238, y 84..87
  - east segment x 238..258, y 92..96, where the nugget is
  - south tip at about (262, 86)
- The nugget is about 24 ft above the cave floor.
- North of the cave the MineLev2 floor is at z -131 (x 208..234, y 66..100), with a strip at x 230..234, y 84..100. It holds:
  - posed HammerCorpse 841 at (220.0, 73.2, -130.3)
  - two "possum" zombies, 839 at (212.2, 73.9) and 840 at (212.4, 81.0), both z -130.3, which play dead
- The "broken bridge" itself is not an object. Its location is **UNVERIFIED**. The likely candidate is the z -131 strip at x 230..234 on the cave's north rim, from which the ledges lead east and south.

**Sketch framing**
- bbox (205, 270, 50, 110), z (-150, -115), medium=1: 162 polys (MineLev3 89, MineLev2 73).
- Draw the z -124 ledges heavier than the z -148 cave floor.
- Marks
  - "?" at (251.7, 95.0), z -123.8, on the high ledge.
  - Labels:
    - "Twin towers" (241, 87), cave floor
    - "Ledges" (245, 77)
    - "Corpses" (216, 77), z -131
  - Warnings:
    - Zombie 775 at (252.8, 87.1), z -147, below.
    - Possum zombies at (212, 74) and (212, 81), z -130.
    - Zombie 850 at (270.5, 66.7), z -147; DiffDestroy=1, so Hard/Expert.
- Vertical: say "high ledge" on the sketch.

**In-fiction**
- Seller: a former Hammer miner or a convict from factory work (m3b3/m3b4: "Factory Work" sentences).
- m3nammon: "...who knows what may become of his mortal frame should he reach the haunted mines...".

---

## 4a Bonehoard: the 5 golden bones and their tomb (FOUND)

**Verified in data**
- Five collectable bones (all < GoldBone < QuestItems, script **MagicBones**, owned by BoundsTrigger 1015). None has a Diff record.

  | # | Object | Position | Room | Walkthrough location |
  |---|---|---|---|---|
  | 1 | 908 GoldArmLeft | (-43.8, -13.3, 0.2) | Octagon6 | "Cave Hall... near the entrance" (mapping UNVERIFIED) |
  | 2 | 907 GoldLegLeft | (21.2, -51.8, 0.4) | Octagon9 | "Stairs Hall floor" (mapping UNVERIFIED) |
  | 3 | 909 GoldArmRight | (10.9, -140.4, -48.3) | Octagons | under Octagon7 (the ladder-bridge hall); verified as submerged, water up to z -40 |
  | 4 | 904 GoldLegRight | (19.9, -221.4, -3.6) | HammerGraves | Golden Bone Room |
  | 5 | **901 GoldSkull** | (14.4, -223.8, 0.4) | HammerGraves | Golden Bone Room |

- The tomb is not an object. It is a brush coffin at about **(12.0, -223.0), z -3.5**, defined by:
  - BoundsTrigger 1015
  - spine-pelvis 1085 already inside
  - FrobInert "placed" copies 525, 961, 1086, 959, 1083, which appear when bones are added
- 1015 controls TeleportTraps 919-924 (the reward teleport, to markers 906/910/911/912 at z 6.3) and SoundTrap 905.
- Reward contents: 8 water + 4 fire arrows + holy water. Walkthrough only; not traced.
- Golden Bone Room (HammerGraves):
  - Octagonal room, floor z -4, x -12..36, y -252..-210; raised dais at z 0.
  - **Font 791** (holy water) at (12.0, -248.0, -2.3).
  - Ladders 317 at (6.0, -245.9) and 320 at (18.0, -245.9), z 9.3, up to the Hammer Graves floor at z 16-17.
  - Above, on that z 16.5 floor, is a **pressure-plate trap**: Pllate4x4 645-655 over x 8..16, y -239..-215.

**Sketch framing**
- Main plan: bbox (-15, 40, -255, -205), z (-6, 3), medium=1: 57 polys (HammerGraves).
- Marks
  - "?" at the tomb (12, -223).
  - Skull at (14.4, -223.8), leg at (19.9, -221.4).
  - Labels:
    - "Font" (12, -248)
    - "Ladders up" (12, -246)
  - Warning: "plates above" (12, -227), z 16.5.
- Bones 1-3 are 80-200 ft away and do not fit a 120 ft plan. Put them in the note text, or as an optional second strip, bbox (-50, 30, -150, -5), z (-50, 3). That strip is about 145 ft long, longer than the 120 ft guideline; its poly count was not checked.

**Placement (FOUND)**: [-86.0, -15.5, 0.0, 0], **floor**
- Felix's camp in **Octagon3**, floor z 0.0, beside Felix's corpse.
- Nearby objects:
  - corpse 850 (Thief, M-PosedCorpse) at (-83.4, -11.5, 0.6)
  - his book 858 M4Felix at (-88.2, -7.4)
  - bedroll 853, campfire 857, bread, bottles
- The spot is 4-5 ft clear of all of these. Octagon3 is next to Octagon6, where bone #1 is.

**In-fiction**
- Writer: Felix (a loose page) or his crewmate.
- m4felix: "That coward Sutter, he left me an hour ago, after Cather blundered into a trap... My only trouble now be my dwindling supply of holy water. I thought there would be a font in this area, but I'm blasted if I can find it. And the dead seem to be getting restless about something."
  - A font really does stand in the Golden Bone Room: a nice tie-in.
- m4sutnor (Sutter) names Dranko (killed by burricks) and Cather ("filled with arrows from a clever trap in one of those great octagonal vaults").
- m4quint: "There come groans from the Thieves Reward, and the unrepentant oft do not lie easy."

---

## 4b Bonehoard: the Face Room (BOUGHT)

**Verified in data**
- Rewards:
  - **305 Gemstone** at (-184.2, 29.0, 49.4) and **308 Gemstone** at (-184.2, 27.0, 49.5), loot (0, 100, 0) each. These are the eye sockets in the north wall (x -184).
  - **Chest 315** at (-159.2, 28.0, 46.4) contains **316 RopeArrow ×4**.
  - No Diff records.
- The Face fires: EmitterTraps 309/310/311 at (-182.9, 27.5..28.5, 48.0), yaw 0 (shooting south, +x), with RelayTrap 1135, DestroyTrap 282 and SoundTrap 925 nearby. Torch 314 is in room "Face".
- Many skulls and bones lie on the floor (z 45.3), victims of the trap.
- Face room floor z 45, x -184..-158, y 16..40. There are 3 pillar footprints: (-172, 18), (-172, 38) and (-162, 28). The chest is just south of the -162 pillar.
- The 3-Pillar Room above has floor z 65, x -179..-130, y 12..44, and the same pillars. Its floor has an **opening at about x -179..-167, y 21..35** over the Face room: drop or rope 20 ft down.

**Sketch framing**
- bbox (-195, -125, 5, 50), z (40, 70), medium=1: 88 polys (Octagons 79, Octagon4 9).
- Face room only, z (40, 50): 33 polys. A good option is to draw the Face room solid and the upper room plus hole as dashed.
- Marks
  - "?" at the eyes (-184.2, 28), z 49.5.
  - Labels:
    - "Rope down" (-173, 28), z 65 → 45
    - "3-pillar room (above)" (-145, 28)
    - "Chest" (-159.2, 28)
  - Warning: "the face shoots" (-182, 28), firing south down the room's axis.

**In-fiction**
- Seller: a grave-robber fence. m4quint gives Hammer-builder flavour ("An expensive construction, but well planned").
- The research hint text fits ("Bring a rope, and don't meet its stare").

---

## 4c Bonehoard: hidden pool room, Upper Vaults North (FOUND)

**Verified in data** (room North / Upper)
- Rewards:
  - **Chest 43** at (93.0, 53.2, 37.4), yaw 0, contains **1644 SpeedPotion**.
  - **Chest 84** at (93.0, 34.5, 37.4), yaw 180, contains **347 FireArr ×6**.
  - No Diff records.
- Each chest sits on a pedestal (z 36) in an alcove of a sealed cross-shaped room: floor z 32, x 84..102, y 30..58.
- Dart traps:
  - **EmitMouthMetLg 47** at (93.0, 36.1, 34.9), yaw 0, and **48** at (93.0, 51.9, 34.9), yaw 180.
  - With them, **EmitterTraps 50/46**.
  - These fire along the y axis between the chests. A skeleton (341/343/344/345) lies at (92..96, 38..41), z 32.2.
- Water network (surface z 32; tunnels z 20..28):
  - pool A, x 72..83, y 40..48: inside the chest room, at its north end
  - pool B, x 116..134, y 41..47: in the vault south of it (sarcophagus 356 at (110.1, 44.0, 33.7))
  - pool C, x 134..142, y 72..80
  - tunnels: under the chest room (x 75..102, y 40..48); a channel along x 102..110, y 40..72; and a channel along x 102..142, y 72..80
- Route consistent with the walkthrough: dive pool C → swim north along y 76 → west along the x 102..110 channel → at the T (about (106, 44)) turn right (north) under the chest room → surface in pool A. Underwater distance is about 90 ft.
- Which pool counts as "second" is my reading; the alternative is pool B.

**Sketch framing**
- bbox (64, 146, 26, 84), z (18, 42), **medium=None**: 76 polys (North 37 air + 39 water). medium=1 drops the pools (37), so medium=None is needed.
- Marks
  - "?" between the chests (93, 44), z 32.
  - Chests at (93, 34.5) and (93, 53.2).
  - Labels:
    - "Dive here" at pool C (138, 76)
    - "Surface" at pool A (78, 44)
    - "Sarcophagus" (110, 44)
  - Warnings:
    - "Darts" between the chests (93, 44).
    - "Long swim" (106, 60).

**Placement (FOUND)**: [259.0, 48.0, 70.0, 270], **floor**
- Sutter's camp, room South / Upper, floor z 70.0. The level starts at (356.6, 133.9, 107), so the South vault comes before the North vault.
- Nearby objects:
  - Sutter's corpse 349 (Thief, M-PosedCorpse) at (255.2, 53.2, 70.6), 6.4 ft away
  - red books 479/897/898 (M4Sutn, M4Suthar, m4sutexp) at about (255, 44.4)
  - bedroll 348 at (252.4, 44.4)
  - campfire 351 at (253.4, 46.9)
  - Purse 392 at (253.0, 49.9), DiffDestroy=4, so absent on Expert
- The spot is clear of all of them.

**In-fiction**
- Writer: Sutter, or Cather before the trap. The North vault's dart-trapped chests fit Cather "filled with arrows from a clever trap in one of those great octagonal vaults".
- m4sutnor: "He seemed sure that the Horn of Quintus was somewhere north of the Vaults... I'm almost out, but I need to sleep. I think the place I've found is out of the way enough that the zombies won't find me."
- The same camp holds the Hard-only (M4Suthar) and Expert-only (m4sutexp) versions of the book.

---

## 5a Assassins: Ramirez's Signet (FOUND)

**Verified in data**
- Reward: **977 RamirezSignet** (< Rings < Swag; mission archetype -1967) at **(-40.8, -375.4, 58.1)**, room L2 (NW), on the floor (floor z about 58).
  - No Diff record. Loot value not found in P$Loot: the research's 100 is UNVERIFIED.
- **FootLocker 598** at (-44.0, -375.0, 59.8), yaw 90. Footprint x -45.0..-43.0, y -377.0..-373.0. It contains Key3 457, whose stored position (-38.9, -374.9, 58.2) is nominal.
- The ring lies about 2 ft south of the locker's face, between the locker and **FancyBed 588** at (-39.7, -384.0, 63.0).
- Master bedroom = room L2 (NW), approx x -46..4, y -404..-366. It holds the bed, chairs 459/647/424/347, the fireplace crawlway and m5navan.
  - **Fireplace** at (1.3, -390.0, 58.7): FX 1519-1521, doused_campfire 510, Gemstone 964 at (0.5, -394.5).
  - Inside the crawlway: switch 1009 at (0.2, -385.5, 64.0) and secret door 1041 at (4.5, -386.5).
  - **m5navan** Papyrus 460 at (-14.0, -394.9, 59.2).
- **Alarm**: **RamirezButton 844** at (-43.4, -393.0, 63.0) and **RamirezAlarm 841** at the bed head.
- Below the bedroom (L1 NW) are the kitchen, with servant **Joe 475** at (-38.4, -389.9, 43.2), and the servants' bunk room.
- Guards 805/806 are in Yard (NW) outside, at (-52.8, -423) and (-35, -422).

**Sketch framing**
- bbox (-50, 8, -410, -362), z (55, 62), medium=1: 74 polys (L2 (NW) 67, L2 (SW) 7).
- Marks
  - "?" at (-40.8, -375.4), z 58 (floor).
  - Labels:
    - "Foot locker" (-44, -375)
    - "Bed" (-39.7, -384)
    - "Fireplace" (1, -390)
  - Warning: "Alarm bell-pull" (-43.4, -393).

**Placement (FOUND)**: [-8.0, -401.9, 42.58, 0]
- Top of **table 365** in the **servants' bunk room**, L1 (NW), JoeTrigger1 zone. Bunkbeds 246/248/279/280 are nearby.
- Top z: pos z 41.3 + table bmax z 1.29 = 42.58.
- Key1 463 lies on the other end of the same table at (-6.4, -401.4). The note spot is 1.6 ft away. The table spans x -8.9..-4.1 at yaw 0.
- Ground floor, directly below the bedroom, so it is reached before the 2nd floor.

**In-fiction**
- Writer: a maid ("Mina" or "Lisse"), complaining that the Sir lost his signet and nobody dares search his room.
- m5serv (Papyrus 1729 in the Garden): "Mina, dear, It's not as bad as it seems. The Sir isn't so harsh if you learn his habits. When he's upstairs like the library, cosset him with tea and cakes... When he's in the cellar with his gold, though, don't dare bother him 'less he rings for you... - Lisse"
- m5burr (kitchen poster): "Lazy slobs - If I visit with my babies and again find that they have not been fed properly, I shall take the horsewhip to the lot of you!"
- The servant Joe is the kitchen hand.

---

## 6a The Sword: stone-face tongue lever and river grate (BOUGHT)

**Verified in data**
- The "tongue" is **935 ElevatorButton** (< Buttons < Switches), squashed by P$Scale (0.10, 0.49, 1.78), at **(54.5, 45.8, -66.1)**, yaw 180 (facing north). Its only ControlDevice link goes to **233 Port4Vert5Horz** (Portcullis) at (45.0, 51.0, -74.0), which closes the stream just north of the room.
- **Only one grate is linked.** Portcullis 112 at (153.0, 116.0, -80.0) is also in the waterway but has no ControlDevice link.
- The room is a cave-garden chamber, x 47..73, y 39..73, floor about z -66 to -70:
  - A stream runs north-south through it at y 48..55 (water, z down to -90).
  - Two pillar footprints west of the stream at x 52..56 and x 62..66 (both y 44..47). The tongue sits on the north face of the northern pillar.
  - A long narrow corridor (the walkthrough's Garden West corridor) runs west at x 56..100, y 23..30.
  - Stairs climb east at y 60..80.
- Beyond the grate the waterway runs north to about (20, 25), then north-east to the Lilliput structures (x -150..-30, y 85..170, brown/water). It then runs down the long channel at y -120 to Brobdingnag (room "LittleBig").
- Reward: **GiantCoin 993** at (-57.5, -272.9, -109.2) and **GiantCoin 1070** at (-57.2, -264.3, -110.1), loot (10, 0, 0) each, no Diff records. They are about 330 ft from the lever, so put them in the note text, not the sketch.
- Inside LittleBig: secret door 966 (3x6secret-door) at (102.2, -49.5, -53.0), controlled by Button 956 at (109.9, -49.3, -53.2); and poster M6littlebig 981 at (149.9, -376.1, -71.5).

**Sketch framing**
- bbox (5, 95, 10, 85), z (-90, -55), **medium=None**: 73 polys (FirstFloor 42, Garden water 11, LittleBig water 20). medium=1 gives 42 and loses the stream.
- Marks
  - "?" at the tongue (54.5, 45.8), z -66.
  - Labels:
    - "Grate" (45, 51)
    - "Stone faces" (54, 45.5) and (64, 45.5)
    - "Swim north" arrow at (20, 25)
  - Warnings:
    - Con Guard 763 patrols at (60.0, 42.0), z -68.7, beside the pillars.
    - Water: the stream.

**In-fiction**
- Seller: a gardener or a guard's cousin.
- m6littlebig (Constantine's poster inside the area): "I've told the poor lads over and over, come NOT into my private retreat. Do they listen? Do they hear? If they fall victim to my sanctum, so be it."
- m6point: "Master - The one who trespassed your Greenhouse is chastised."
- Constantine's guards are archetype "Con Guard".

---

## 6b The Sword: hidden panel behind the bar (FOUND)

**Verified in data**
- Panel: **196 3.5x4secret-door** (< slidy_door) at **(233.0, 40.0, -70.0)**, yaw 90, room FirstFloor.
- Rewards behind it, none with a Diff record:
  - **GoldGoblet 236** at (231.5, 40.7, -71.7)
  - **GoldGoblet 192** at (232.7, 40.7, -71.7)
  - **GoldGoblet 193** at (234.1, 40.8, -71.7)
  - loot (25, 0, 0) each, 75 in total
- Bar layout:
  - The bar-staff floor is x 223..244, y 34..40, z -72.
  - The counter is about y 40..42. Bottles 404-411, FineWine 390/391 and Candlesticks 198/199 stand on it at z -67.
  - Room side: y 42..54, with Ornate/Gold chairs 179/180/181 and doors 354 at (218.8, 48.8) and 353 at (246.0, 55.0).
  - Crouch behind the counter at about (233, 38) facing +y. The panel is on the inner face of the counter.
- No guard stands in the bar room in data. The guard line "stuck down here guarding the ale" is from the walkthrough.

**Sketch framing**
- bbox (210, 262, 20, 65), z (-74, -64), medium=1: 120 polys (FirstFloor 99, FrontRooms 21).
- Marks
  - "?" at (233, 40.5), z -71.7.
  - Labels:
    - "Bar" (236, 41)
    - "Behind the bar" (233, 37)
    - "Door" (218.8, 48.8)
  - Warnings: none in the room. Guard 730 (Con Guard) is at (280.1, 60.1), outside the bbox to the south.

**Placement (FOUND)**: [289.3, 72.0, -69.42, 90]
- Top of **table 929** (paired with table 930) in **FrontRooms**, just inside the front of the house. Guard 730 is posted nearby at (280.1, 60.1), and stools 931/932 stand at the ends.
- Top z: pos z -70.7 + table bmax z 1.29 = -69.42.
- TrVaseIndigo 101 stands at (287.5, 73.6). The note spot is about 2.4 ft away from it, on 929's half (footprint x 287.7..290.3, y 71.1..75.9).
- The start is at (331, -94) outside; the FrontRooms are crossed before the bar on a normal entry.

**In-fiction**
- Writer: a Con Guard on bar duty, or a servant.
- Vanilla guard line SG2M0201: "stuck down here guarding the ale". Flavour only; where it plays is UNVERIFIED.

---

## 6c The Sword: hidden ledge in the Level 2 East fireplace (FOUND)

**Verified in data**
- Reward: **592 GoldNugget**, loot (100, 0, 0), at **(278.2, 85.6, -46.8)**, room SecondFloor, no Diff record.
- Fireplace (burning) at **(288.4, 80.9, -54.8)**: FireplaceYellow 1157, Flame 332, burnt_wood3 168.
  - Room floor z -56, x 268..298, y 66..82.
  - The hearth floor is z -55, a deep recess at x 283..293, y 78..90.
  - Ledges are on the hearth's north side (x small): z -49 at x 279..283, y 84..90, and **z -47 at x 275..279, y 84..90**, where the nugget is.
  - This matches the walkthrough's "keep to the left wall, turn left and mantle up": entering eastwards, left is north.
  - The nugget is 9 ft above the hearth floor.
- Same room: table 262 at (277.9, 74.6, -54.7) and GoldChair 261.
- **Trapped chest 248** at (296.4, 67.3, -54.6) contains GoldNugget 909. Its ControlDevice links fire **EmitterTraps 905** at (273.5, 69.2, -51.2) and **907** at (296.5, 81.5, -51.2).

**Sketch framing**
- bbox (262, 302, 60, 102), z (-58, -44), medium=1: 88 polys (SecondFloor).
- Marks
  - "?" at (278.2, 85.6), z -46.8, on the ledge above the hearth.
  - Labels:
    - "Fireplace" (288, 84)
    - "Ledge" (279, 87)
    - "Door" (266.0, 76.5); Door10 is 124.
  - Warnings:
    - Fire (288.4, 80.9).
    - Trapped chest (296.4, 67.3), whose emitters cover the room.

**Placement (FOUND)**: [301.6, -23.7, -53.42, 119]
- Top of **table 17** in the **2nd-floor guard barracks**: bunkbeds 12/13/860-863, FootLockers 15/16, OldChair 18 at (303.3, -22.4) beside it.
- Top z: pos z -54.7 + 1.29 = -53.41.
- The spot is offset about 1 ft from the table centre, away from the chair.
- Whether the barracks comes before Level 2 East on a normal route is **UNVERIFIED**. Both are on the 2nd floor; the barracks is the west wing (y -90..-5), the hearth room the east (y 66..100).
- Alternative inside the hearth room, outside the secret ledge itself: table 262, [277.9, 74.6, -53.42, 90], clear top.

**In-fiction**
- Writer: a Con Guard or a chimney-sweep / servant who knows the east hearth "burns all night".
- Constantine flavour: m6point (to the "Master"). Note that m6rakel/m6inc1 sit in the garden.

---

## Summary of data problems / unverified items
- 2b: the walkthrough's "metal gate before the wooden door" ordering does not match the data. Coming from the street manhole, the door is reached first; the gate (911) is beyond it, towards the well-house manhole.
- 3a: the arrow counts in data are 4 water + 3 moss, not 3 + 4. The Expert Felix-map teleport (TeleportTrap 1030 → scroll 570) exists, but what fires it was not found.
- 3b: "broken bridge" is not identifiable as an object (candidate rim strip given).
- 4a: bones 1-2 are matched to the walkthrough's hall names by position only. The tomb is brush plus a trigger, not a sarcophagus object.
- 4c: which pool counts as "second" is inferred from geometry.
- 5a: the signet's loot value is not found in P$Loot.
- 6a: only one grate (233) is wired to the tongue; the walkthrough says "grates".
- 6c: the order of barracks vs. east hearth on a normal route is unverified; an in-room table is given as the alternative.
