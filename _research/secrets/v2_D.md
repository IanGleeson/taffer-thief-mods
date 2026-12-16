# Secrets re-check v2, missions 14-17 (secrets_v2_D)

Date 2026-12-16. Read-only. Data from `mods/t1fixed.kpf` (missions), `base.kpf` (loc_english.txt), `thief.kpf` (vanilla map pages).

## Read this first: tool bug that changed results

`mbscan_lib.chunks()` cuts every chunk 24 bytes short. The TOC size of a Dark tag-file chunk does not include the 24-byte chunk header, but the function slices `data[off:off+size]` and then skips 24 bytes of header. The last record (or last 1-2 links) of every chunk is lost. Checked on miss15: every chunk has exactly 24 bytes between `off+size` and the next chunk.

Because of this, results_D (and anything else built on mbscan_lib) missed placed objects. For this report I used a patched copy (`scratchpad/sec/mfix.py`: `data[off:off+24+size]`). The library itself is unchanged (read-only task). Things it changed here:
- `m15bann` IS placed (obj 938, all difficulties, Donal's kitchen).
- `m14tip2` IS placed (obj 1072, Normal/Hard, in the Hammerite supply pile at the start).
- `m16reward` is placed twice (obj 1239 by the Central Tower stair, plus red book 1234 in the library at (83.4, -10.0, -46.9)).
- QUEST_DB values at the end of the chunk were also dropped (e.g. miss16 goal 5 loot 400).

Spec_C coordinates I re-checked with the fixed parser all still match.

## Sources key
- **[F]** Fung/Worley walkthrough (coregamers): https://coregamers.com/walkthrough/thief-the-dark-project-remastered-17 (Maw), -18 (Guild), -19 (Mage Towers), -20 (Song)
- **[KCw] [KCq] [KCl]** Keeper's Chapel walkthrough / FAQ ("Secrets page") / loot map, fandom copies via web.archive.org:
  - https://web.archive.org/web/2025/https://thief.fandom.com/wiki/Guide:Keepers_Chapel/Thief_-_The_Dark_Project/Thieves%27_Guild_Walkthrough (also `_FAQ`, `_Loot_Map`)
  - https://web.archive.org/web/2025/https://thief.fandom.com/wiki/Guide:Keepers_Chapel/Thief_-_The_Dark_Project/Song_Of_The_Caverns_Walkthrough (also `_Loot_Map`)
- **[KCo]** original Keeper's Chapel on thief-thecircle.com (archive). The Mage Towers pages are only here:
  - https://web.archive.org/web/20011107163508/http://www.thief-thecircle.com:80/guides/keeperchapel/Mage/
  - https://web.archive.org/web/20010503114749/http://www.thief-thecircle.com:80/guides/keeperchapel/Mage/lootmap.asp
  - https://web.archive.org/web/20010503115215/http://www.thief-thecircle.com:80/guides/keeperchapel/Mage/secrets.asp
  - https://web.archive.org/web/20010503121856/http://www.thief-thecircle.com:80/guides/keeperchapel/Guild/secrets.asp
  - https://web.archive.org/web/20011107165314/http://www.thief-thecircle.com:80/guides/keeperchapel/Caverns/secrets.asp
  - https://web.archive.org/web/20011107160603/http://www.thief-thecircle.com:80/guides/keeperchapel/Maw/
- **[FW]** fandom mission pages (archived 2025):
  - https://web.archive.org/web/2025/https://thief.fandom.com/wiki/Thieves%27_Guild
  - https://web.archive.org/web/2025/https://thief.fandom.com/wiki/The_Mage_Towers
  - https://web.archive.org/web/2025/https://thief.fandom.com/wiki/Song_of_the_Caverns
  - https://web.archive.org/web/2025/https://thief.fandom.com/wiki/Into_the_Maw_of_Chaos

Not found: no Steam community secrets guide for these missions in the Remastered, and nothing remaster-specific beyond the m16ttdpr readables. GameFAQs, StrategyWiki and ludo.guide were not reached. The older thief-thecircle and fandom KC pages were enough for a second source on every row.

Difficulty notation: N/H/E = object present on Normal/Hard/Expert (from P$DiffDestr).

---

## [14] Into the Maw of Chaos

Confirmed: no secrets.
- miss14 has no IsLoot/Swag objects, no secret doors, no CamoButtons, no floor panels.
- The only pickups are route caches: crystals, healing fruit (216/222/244/245, 594/597/601), the Hammerite start pile (container marker 1266).
- [KCo] Maw, [FW] Maw ("Secrets" section empty) and [F] agree: "Loot Available: None".

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| (none) | n/a | n/a | n/a | n/a | nothing to track | [F] -17; [KCo] Maw; [FW] Maw | Only crystals and fruit. Start pile 1266 holds per-difficulty supplies (rope arrow, potion, flash bomb, mines: N 1077-1081, H 1088-1096, E 1101) |

Readables:
- `m14tip2` (crystal warning) IS placed: obj 1072, N/H, in the start pile.
- `m14hint` is obj 1265, E only.

---

## [15] The Thieves' Guild

Map evidence: only page001 (Restaurant/Basement) has marks: "SECRET DOOR???" written over the north wall above the north GUARDS room, and an X at "GUARDED DOOR TO GUILD". Pages 2-7 are plain plans with labels.

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint (quoted, placed? diff) | Verdict | Sources | Data evidence (object ids) |
|---|---|---|---|---|---|---|---|
| Roulette secret door (TN 15a) | Overlord's Fancy, NW corner of the gambling hall. Spin roulette wheel 840 to open the stone door. | Route into the Guild (silver stack 12 on the table) | NHE | Map page001: "SECRET DOOR???" on the north side of the basement plan (all diffs). Gives existence + rough area; nothing names the wheel. Password talk TH107101-108 / SG107100 is about the guarded door, not this one. | BORDERLINE, lean REMOVE-HINTED. Area marked on the map and it is the intended way in. Only the trigger is hidden. | [KCq] "Spin the roulette wheel on the nearby table to open the secret passage"; [KCw] | Wheel 840 -> Flat Switch 1911 -> SecretDoor4x8 56 (-52.0,-68.5,-7.0). Decoy wheel 809 has no links. |
| Lord Randall's bracelet, Thom's fire pit (TN 15c) | Thom's room, North Maintenance. Floor panel in the raised hearth, under the bracelet pocket. | Bracelet (50;0;25) | Bracelet 1191 NHE; objective goal 5 H/E only | 1) `m16ttdprbracelet` (obj 2129, NHE): "I hear Thom has Lord Randall's bracelet tucked in his quarters". 2) "Thom's Quarters" plaques 1273/1396 (NHE). 3) `m15reubh` (1135, NHE): "Pay tributes at Thom's quarters, in the northside maintenance rooms." Room-level only; the pit is not mentioned. | REMOVE-HINTED (room named, plus H/E objective). The pit itself is a fair "warmer" hint if wanted. | [KCq] "In the safe under Thom's fire pit"; [KCl] "in the safe under the fire pit"; [KCw] "behind a secret door on the back side of the fireplace" | FloorPanel 1473 (-362.3,-25.8,-17.7) over bracelet 1191 (-362.3,-26.4,-18.1). Panel is on the hearth's +y side; [F] says "west". |
| Reuben's bedroom wall panel | Reuben 2/F bedroom, slide panel beside the bed | Gold nugget 60 + silver nugget 25 (all diffs). On Expert also Donal's Master Safe key. | Door 1521, nuggets 644/645 NHE. Key5 103 + note m15key 1725 **E only** inside. On N/H the safe key is Key5 1723 in MoneyBox 889 on table 1498 outside the panel, with note m15key 1724 (NH). | `m15sdoor` (obj 732, **Expert only**): "Hide key to Donal's Master Safe behind the secret panel in my room". On N/H there is no pointer. | Normal/Hard: KEEP (optional 85 gold, unhinted). Expert: REMOVE-HINTED (note + needed for the objective). | [KCq] "Open the safe behind the fake wall panel"; [KCw] "highlighted wall panel to the left of the bed"; [KCl] | 1521 (-447.8,82.0,20.0); 644 (-446.9,80.5); 645 (-446.0,80.4); 103/1723 as noted |
| Reuben 1/F fireplace panel | Sitting room with sofas: secret door at the back of the twin fireplace. Douse the fire to pass. | Route (basement cells <-> 1/F sitting room) | NHE | None | KEEP (route only, low value) | [KCw] "douse the fire, open the secret door (fig. 14), and climb thru"; [F] | Door 93 (-428.0,-11.0,2.5) between fires 786/846 |
| Reuben bookcase stair | Bunk room next to the kitchen: highlighted book opens a secret stairwell to 2/F | Route to 2/F (also reachable by normal stairs). Crates at top: flash bomb, potion. | NHE | None | KEEP (route only, low value) | [KCw] "Look for the highlighted book on the left to open a secret stairwell"; [F] | CamoButton-Book 1929 (-461.4,17.8,3.6) -> switch 873 -> 806 |
| Donal's Master Safe behind the banner (vase) | Donal 2/F banner room, middle of 3 banners on the south wall. Slash it; locked floor-panel safe. | Sapphire vase (200;300;0), main objective | NHE. Safe FloorPanel 1173 locked. | 1) **`m15bann` IS placed** (obj 938, NHE, Donal's kitchen (-143.1,-302.0,7.5)): "tell the maid to stay out of the banner room... My collection is too precious". 2) GARM15X "Donal has the vase, but Reuben has the key". 3) SG306401 "locked up in Lord Donal's lair". | REMOVE (objective-required, and m15bann names the banner room). Still known as cryptic ([FW] Reception). | [KCq] "safe behind the middle tapestry"; [KCw]; [FW] | Banner 956 (-118.1,-404.0,21.2), FloorPanel 1173, vase 950 (-116.2,-404.0,19.1) |
| Banner-room goblet | Same room, banner right of the safe banner | Gold goblet (200) | NHE. Normal only: flash bomb 885 behind AstroChart2 981. | `m15bann` (placed, all diffs) points to the banner room and its "collection". Players slashing for the vase find it next door. | BORDERLINE, lean REMOVE-HINTED (area hinted; found as a side effect of the objective search) | [KCw] "The right one hides a gold cup (200 gold)"; [KCl] "200 gold (gold cup) - in niche behind banner" | HammBanner 942 (-118.1,-412.0,21.2), GoldGoblet 1223 (-116.7,-412.0,19.1) |
| East-side fireplace goblet | South Basement east side, room with two pillars before a fireplace (next to Magrin's room). Secret door in the fireplace back. | Gold goblet (50) | NHE. ThiefGuard 1830 staring at the fire is **Hard only**. | None in text. [F] wonders if the Hard-only guard staring at the fire is "meant to be a hint". | KEEP | [KCw] "Douse the fire and open the secret door for a gold cup (50 gold)"; [KCl] "in secret niche behind fireplace"; [F] says dousing is not needed | Door 1268 (64.0,-10.6,-11.8), goblet 297 (64.0,-9.7,-12.9), fire 895/890 |
| Red-carpet hall tapestry (TN 15b) | South wall of the red-carpet hall; slash the banner | Gemstone (0;25;0) + healing potion | NHE | None | KEEP | [KCw] "Slash the banner to the right and grab the gem (25 gems) and the healing potion"; [KCl] | FlutterBan2_0 1264 (84.9,-80.0,-10.0), gem 1266, potion 778 |
| Donal's back door "47" | Lower Sewer: flip the 47/48 switches, swim the pipes, gate into Donal's prison | Route into Donal's | NHE | `m15magrin` (obj 1133, NHE): "Use the back door -47- if you must visit." 47/48 numbers painted. | REMOVE-HINTED (also the practical route to the objective) | [KCq] "How do I get to Donal's?"; [KCw] | HorzPortcullis 58 <- Flat Switch 281; numbers 302/303, 394/395 |

### New secrets found (15)

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| North Basement waist-high secret door | North end of the North Basement hallway: low wall section slides open to a bowman's area | Route. The rooms behind (woman with purse 30, chests with potion and flash bomb) are also reachable through the Creed room's north door. | NHE | None | BORDERLINE, lean REMOVE (no unique reward; a shortcut) | [F] "a waist high section of the wall is actually a secret door"; [KCw] "secret half door on the North end of the hall w/ an archer" | 3.5x4secret-door 706 (-226.0,-69.0,-17.0); bowman 1028 behind |
| Knee-high niche coins | South Basement, tunnel wall just before the sleeping servant's room | 2 copper stacks (10) | NHE | None | BORDERLINE, lean REMOVE (trivial value) | [F] "two Stacks of Copper Coins (5;0;0) in a small niche (at your height of your knee)"; [KCl] "in a niche near the floor" | CopperCoinStack 1289/1290 (82.5..83.0,-107.5,-13.7) |
| Unidentified secret door 63 | South Basement, female thief's fire room (fire 1297, bedroll 1148) | Unknown | NHE | None | UNVERIFIED. No walkthrough mentions it. Could be a fireplace back passage or a pressure door. Check in game before use. | none | 3.5x4secret-door 63 (86.0,-124.5,-16.0), h90 |

Not secrets:
- 45 (-207,-47,-25.2) is sewer gate #66 (numbers 531/532/536/537).
- 62 (56.2,-126.8,-26.2) is pressure door ##38 (numbers 310/311).
- 57 (46,-178,-19) is a Lower Sewer pressure door.

---

## [16] The Mage Towers

Maps: pages 1-4 are plain plans with no marks. The dungeon page does not draw the stash room. Nightdive readables: none placed here.

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Central Library 2/F secret study (TN 16a) | Blank wall at the top of the 2/F library stairs (west end). Book on the diagonal bookcase opens it; lever inside closes it. | Jeweled reading glasses (0;0;200), gold goblet 25, water arrow | All NHE. Objective goal 3 = Hard/Expert. | H/E objective: "The Central Library... contains a pair of jeweled reading glasses... You'll need to discover where the mages have tucked it away". **MG210605 ("secret study") is never played**: miss16 conversations are only mg_104, sg_101, sg_102. Normal: no pointer at all. | Normal: KEEP. Hard/Expert: REMOVE-HINTED at area level (objective names the library). Lean: keep it on the list, tracked on Normal. | [KCq] "In the library, on the 2nd floor, there is a secret room on the west end. Find the highlighted book"; [KCo] walkthrough | LibrarySecretDoor 401 (44.0,-29.5,-30.0) <- CamoButton-Book 513, Up/Down 1175. Glasses 654, goblet 1328, crystal 561 |
| Real Earth Talisman ("count seven") | Talisman chamber, top of the Central Tower. 7th pedestal counting left from the door (west); fakes punch. | Main objective | NHE | `m16reward` (obj 1239 at the Central Tower stair, plus red book 1234 in the library, both NHE): "turn away from the hand with the sword / count seven and find your reward". Mages meditate in front of it. | REMOVE-HINTED (+ objective) | [KCq] "notice that the mages pause in front of the westernmost pedestal"; [KCo] walkthrough | EarthTalisman 516 (1.0,-37.8,82.6); fakes 1131-1140, 1227 |
| Dungeon secret room (TN 16b) | Dungeon ring corridor: odd-textured wall in the south (+x) wall past the torch, then a passage east. Not on the map. | Silver stacks 2x12, silver nugget 50, gemstone (0;100;0), water arrow | NHE | None (m16b08exit is about the sewer exit, not this room) | KEEP. Both walkthroughs say the door is visually obvious ([F] "secret (and very obvious) door"; [KCo] "Note the odd texture"), so it is not hard, but it is unhinted and off-map. | [KCo] "Note the odd texture on the left past the torch... a gem (100 gems)... silver nugget (50 gold)"; [KCo] loot map items 13-16 | SecretDoor4x8 623 (46.5,42.0,-70.0); 291, 569, 1318, 1317, 111 |
| SE-grounds trapdoor into the stash room | Ladder in the stash room up to a sliding stone slab in the SE (Water Tower) courtyard | Route; the other end of the stash room | NHE | None | KEEP (merge with the stash room as one secret) | [KCo] "The ladder across from the boxes leads up to a secret passage to the Water Tower courtyard"; [F] says a metal trapdoor in the SE hedge maze | ladder15 77 (45.0,71.9,-65.5); MatStone 702 TransDoor (41.0,76.0,-50.8) (stone in data, not metal); amb "amb sec door" 1263 |
| Attic rafter nugget (TN 16c) | Attic central corridor, on the beam ending at the SE room door frame. Rope arrow. | Gold nugget 100 | NHE | None | KEEP | [KCo] "a gold nugget (100 gold) on the first wooden beam"; [KCo] loot map #15 "on beam" | GoldNugget 48 (16.1,3.6,0.7), beam top 0.5, floor -10 |
| Sewer secret exit | Second torture chamber, secret door by the torch (west wall). Needs the dungeon guard's blue key. | Mission exit | NHE | Objective 10: "Underneath the Mage Towers there is a hidden entrance to the sewers." `m16b08exit` (659, NHE): "There is still the one secret entrance...". | REMOVE-HINTED (objective) | [KCq] "There is a hidden door between the two torture devices"; [KCo] walkthrough | SecretDoor4x8 463 (-32.0,73.5,-79.0) |
| Medallion of St. Burringden | Captain Regalio's quarters (pink metal door, attic corridor), on the desk by his ledger | Medallion (0;0;150); same room gem 200 in a chest, nugget 100 | Medallion 653 NHE; objective goal 4 Expert only | Expert objective names the captain's quarters. Ledger `m16b09medal` (658) beside it (NHE). | REMOVE-EASY (in plain view; Expert objective) | [KCo] "the Medallion (150 goods) on the desk (fig.17), and a gem (200 gems) in the chest" | MageMedal2 653 (58.7,0.7,-6.9) |

### New secrets found (16)

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Earth Tower box stack to the wall tops/trusses | Earth Tower box room: carry two boxes through a crawlspace, stack them, mantle onto the outer wall. From there, most of the complex. | Route, no loot | n/a | None | BORDERLINE, lean REMOVE (no reward; tower doors open only from inside) | [KCq] "Is there a way to get to the trusess overhead? Yes..."; [KCo] walkthrough (credits Lytha.com) | not checked in data |
| Elemental statue room (4 talking statues) | Room across from the Central Library entrance; frob statues for prophecies | Easter egg, no loot | NHE | n/a | REMOVE-EASY (open room, not hidden) | [F] -19; [FW] Mage Towers "Elemental Statues" | MageStatue 178/180/182/183 (57..71, 23..37, -43.6), each with a CD link to a speech trap |

---

## [17] Song of the Caverns

Raoul's map X's. I fitted each page to world coordinates: basement page about 2.3 px/ft, up = -x (north), right = +y (east). Each X matches one object:

| Page | X position | Object it marks |
|---|---|---|
| Basement | north, top centre | sewer entry into the scenery store, about (-63,-6): chairs, "amb bs tr sewers" 1422, VOTrap 1644 |
| Basement | middle, left of BATH | boiler room, ladders 8/253 at (0,-21.5/-26.5) up to Raoul's room |
| Basement | south, above FOOD | dining-room chimney, ladder 1118 at (68.1,70) |
| 1st floor | SW | cloakroom panel 4 (74.8,-106) / purse 1008 |
| 1st floor | SE | dressing-room panel 157 (77,82.5) |
| 2nd floor | west, left of the ramps | Raoul's room and its ballroom door 1735 (0,-62.5) |
| 2nd floor | south rotunda | panel 249 (104,12.5,35) |
| 3rd floor | SW corner | tapestry 346 (69.8,-63.8,56) |
| 3rd floor | south rotunda, "V!" | office door 250 (109.5,20,54) |

"CRIBS!" (2/F NE) marks Cribs' office/wall safe, which is FloorPanel 1715 + flute 877; it is not a secret. Not marked: the statue nugget, the wines, the fountain statue tiara.

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Sewer to Opera basement entry | Left branch at the sewer, crawlspace into the scenery store | Route in | NHE | Hermit HMT12205/HMT12102: "'A left at the sewer, though the right might look newer.' That's the secret of the way in." Basement N X. Objective 5 "choose the wisest way in". | REMOVE-HINTED | [KCw] "Go thru the crawl space at the end into a prop room"; [FW] Song Secrets "He also informs Garrett of the hidden sewer entrance" | Area (-63,-6,-5); ladders 683/1481 (-107,-91) |
| Raoul's secret room | Boiler room: ladder up the shaft behind the fire, cut the tapestry at the vent. From the Starburst Ballroom: **SunButton in the middle of the star on the ballroom's west wall** opens it (verified). | Lost City tapestry (0;0;150), 2 gold candlesticks (2x50), Raoul's journal | NHE | Basement X (boiler) + 2/F west X. `m17sunrm` (153): "all knowledge of the secret passages and rooms left with us". | REMOVE-HINTED | [KCw] "go up the ladder in the furnace and slash the banner... push the switch in the middle of the sun in the adjacent room"; [FW] (calls it "third floor"; data says 2/F, z 35-38) | Ladders 8, 253; LC_Tapestry 154 (-5.4,-35.7,35.3); journal 153 (-4.5,-41.5,38.2); SecretDoor4x8 1735 (0,-62.5,37) <- SunButton 1201 (0,-98.5,40) and inside Button 1199 |
| Dining-hall chimney to the dressing room | Basement south middle room: ladder up the fireplace to a passage and a secret panel into the 1/F east dressing room | Tiara (75;50;0), healing potion | NHE | Basement S X + 1/F SE X | REMOVE-HINTED | [KCw] "up the ladder in the fireplace to the 1st floor... open the hidden door"; [FW] "a ladder hidden in the kitchen's fireplace" | ladder24 1118 (68.1,70.0,11.5); SecretDoor4x8 157 (77.0,82.5,21.0); Tiara 1006 (61.6,98.8,20.2) |
| South rotunda passage to Valerius's office | 2/F south rotunda: panel at the foot of the central column (west side), spiral stair, Raoul's grey key on the lock at the top | Office: talisman, gem ring 100, Cribs' safe key note | NHE | `m17sunrm`: "the secret passageway that leads there from the 2nd floor rotunda... the key that works the lock". 2/F and 3/F rotunda X's, "V!". | REMOVE-HINTED | [KCw] "go thru the secret door on the bottom West of the column. Use Raoul's key"; [KCq] "or from the secret door on the 1st floor" (KC counts floors differently); [FW] | 3.5x4secret-door 249 (104.0,12.5,35.0), 250 (109.5,20.0,54.0); talisman 233, ring 230, Hermit's Key 949 |
| 3/F SW tapestry duct to the cloakroom | Slash the SW-corner tapestry, crawl the duct, ladders down to a panel in the cloakroom. The NW tapestry is a decoy. | Purse 100 (cloakroom) | NHE | 3/F SW X + 1/F SW X | REMOVE-HINTED | [KCw] "Slash the banner here (fig. 26) and follow the passage down the ladders to the coat check thru the secret door"; [FW] | AstroChart2 346 (69.8,-63.8,56) (decoy 348 at -70); ladders 345/1304/1323; door 4 (74.8,-106,19); purse 1008 |
| 2/F SE statue nugget (TN 17a) | Female muse statue in a niche over the east ramp. Rope arrow from halfway down the ramp. | Gold nugget 100 | NHE | None. (`m17gift` "Lord B." gift note is about Bafford's necklace, not this.) | KEEP | [KCw] "The overhead statue on the right has a gold nugget (100 gold) at his feet (use a rope arrow)"; [KCl]; [F] needs "BowZoom Vision" to spot it | GoldNugget 548 (14.5,-3.7,35.2) at MuseStatue 137 |
| Four hidden fine wines (TN 17b) | Wine cellar: top rack (jump/crate), bottom rack cubby, floor of the low passage, by a crate on the upper ledge | 4x Fine Wine (0;0;50) | All NHE | Map labels the room "WINE" only | BORDERLINE, lean KEEP (separate small finds, two need looking up or down) | [KCw] lists all four "gold bottle (50 goods)" spots; [KCl] | FineWine 19, 20, 62, 132 (spec_C 17b) |

### New secrets found (17)

| Secret | Where/how | Reward | Difficulty (data) | Base-game hint | Verdict | Sources | Data evidence |
|---|---|---|---|---|---|---|---|
| Fountain-room statue tiara | 1/F fountain room, statue in the west niche wears a tiara | Tiara (75;50;0) | NHE | None needed | REMOVE-EASY (in plain sight; the area is guarded and noisy, but nothing is concealed) | [KCw] "The statue on the left has a tiarra (75 gold/ 50 gems) on his head"; [KCl] "on head of statue" | Tiara 72 (-0.1,-95.0,22.8) on MuseStatue 46 (0,-95,19.4) |

Not secrets: FloorPanels 660/1536 are the ticket-office safes (cash box 992); FloorPanel 1715 is Cribs' wall safe.

---

## Corrections to results_D

1. **m15bann IS placed**: obj 938 PosterScroll, all diffs, Donal's kitchen (-143.1,-302.0,7.5), by the sink goblets 1595/1596. It hints the banner room (vase safe and 200 goblet). results_D missed it because of the mbscan_lib chunk bug above. It is also placed in thief.kpf's miss15.
2. **m14tip2 IS placed**: obj 1072, Normal/Hard, in the start pile. Resolves results_D's UNVERIFIED item.
3. **m15sdoor is Expert only** (obj 732). Donal's safe key is behind Reuben's panel only on Expert (Key5 103). On N/H it is on a table outside (Key5 1723 in MoneyBox 889, note m15key 1724). So the panel is unhinted and optional (85 gold) on N/H.
4. **MG210605 ("secret study") is never played.** No conversation in miss16 uses concept mg_106; only mg_104 (talisman chamber), sg_101, sg_102. The "VAGUE" hint for the study does not exist in game. On H/E the objective text is the only pointer.
5. Bracelet objective is Hard+Expert (goal 5 min 1, max 2), not Expert only. The panel is a floor panel in the hearth ([KCq] "under Thom's fire pit"), not "west side".
6. `m16reward` is placed twice: 1239 (Central Tower stair) and red book 1234 in the library (83.4,-10.0,-46.9).
7. Banner room layout: south wall, right = goblet 200 (942/1223), middle = vase safe (956/1173, locked floor panel), left = empty (960). The Normal-only flash bomb 885 is behind AstroChart2 981 in the SW corner. BaffBanner 979 exists on H/E only.
8. East fireplace goblet: on Hard only, a guard (1830) stands staring at that fire. [F] and [KCw] disagree on dousing (no need / douse).
9. Starburst Ballroom trigger verified: SunButton 1201 in the middle of the star on the ballroom's west wall -> SecretDoor4x8 1735. Inside button 1199 also opens it.
10. Raoul's map X's: full mapping in the Song section. The 2/F west X is Raoul's room and its ballroom door. The 1/F SW X is the cloakroom end of the 3/F duct, so the duct is marked twice.
11. Dungeon trapdoor: in data it is a sliding stone slab (MatStone 702) at the top of ladder 77, not metal. [KCo] says it opens into the Water Tower courtyard; [F] says the SE hedge maze. Same SE area.
12. [FW] Song says Raoul's room is on the third floor. Data puts it at z 35-38, the 2nd-floor level, matching [F].
13. Confirmed still unplaced: `m15taffer`, `m16b13open`. No Nightdive readables in miss16.

## Could not verify
- What door 63 in the Guild south basement does.
- Whether door 56 (roulette) or 401 (library) can be frobbed open directly. They are probably locked via the archetype (gamesys); not checked.
- Exact goal max_diff for some miss17 goals (QUEST_DB parse is heuristic).
- GameFAQs, StrategyWiki, ludo.guide and Steam guides were not reached. Every row has a Keeper's Chapel source besides Fung.
