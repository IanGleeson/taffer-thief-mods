> SUPERSEDED 2026-12-16 by SECRETS_LIST.md (re-checked list) and v2_*.md (evidence). Several "NOT PLACED" claims here are wrong (mbscan_lib chunk bug).

# Secrets audit, missions 14-17 (results_D)

Main source: the Alex Fung / Michele Worley all-difficulty complete-loot walkthrough (the-spoiler.com, which now redirects to coregamers.com). Loot is given as (gold;gems;goods). thief.fandom.com returned HTTP 402 and could not be read. Hint evidence comes from the mission packets (notes.txt and the map PNGs) and from grepping the subtitles section of loc_english.txt.

**What the remaster changed:** the Nightdive "ttdpr" texts all have an `m16` prefix, but every one of them is placed in **miss15 (Thieves' Guild)**. None is placed in miss16. They are:
- the bracelet rumour (`m16ttdprbracelet`, object 2129)
- the "Thom's Quarters" and "Magrin's Quarters" plaques
- the "Donal's turf - stay out!" posters

They fix the well-known complaint that the bracelet had no readable hint (Steam thread below). The Mage Towers has no Nightdive readables.

---

## [14] Into the Maw of Chaos

Per the walkthrough, this mission has **no loot** ("Being the last mission, you do not have any loots to collect") and no secret doors, switches or rooms. The only out-of-the-way content is:
- equipment caches: gas, fire, water and moss arrows, and healing fruit
- an optional route: rope arrow above the altar to swap the Eye

The map (map_page001) is an illustrated page with no marks. `m14hint` (Expert, placed) explains how to destroy the portal anchors. `m14tip2` (the crystal warning) is **NOT PLACED** in miss14. The walkthrough says Normal and Hard get it, so in the remaster it may come from somewhere else or have been dropped (UNVERIFIED).

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| (none) | No secret areas or loot | n/a | n/a | https://coregamers.com/walkthrough/thief-the-dark-project-remastered-17 |

Nothing to hint here.

---

## [15] The Thieves' Guild

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Roulette secret door (Overlord's Fancy into the Middle Sewer, the guild entrance) | Stone wall past the guard post, next to the table with silver coins. Turning the roulette wheel opens it. | Route. Silver coins (12) on the table. | **VAGUE.** map_page001 (Restaurant/Basement) has "SECRET DOOR???" written over the north guard room, and "GUARDED DOOR TO GUILD" is marked. Nothing says the roulette is the trigger. | coregamers ...-18 |
| Lord Randall's bracelet (Expert objective) | Thom's room in Reuben's maintenance area. Secret panel on the west side of the fire pit. | Bracelet (50;0;25) | **HINTED (room only), added by Nightdive.** `m16ttdprbracelet` (obj 2129 @ -103.5,-103.8,-16.2): "I hear Thom has Lord Randall's bracelet tucked in his quarters, the bastard." Gold "Thom's Quarters" plaques (obj 1273/1396 @ ~-347,-15). The fire-pit panel itself is not hinted. Before the remaster, players said no readable pointed to it. | coregamers ...-18; https://steamcommunity.com/app/211600/discussions/0/1636418037461977677 |
| Reuben's Master Bedroom hidden wall panel | Reuben's mansion 2/F. Slide panel in the wall south of the bed. | Gold nugget (60), silver nugget (25), and on Expert the Master Safe key | **HINTED.** `m15sdoor` (obj 732 @ -378,4,18.3, Reuben's mansion upper floor): "Hide key to Donal's Master Safe behind the secret panel in my room". | coregamers ...-18 |
| Reuben 1/F fireplace panel | Secret panel in a fireplace. Douse the fire on the other side to pass into the 1/F sitting room. | Route | **NONE** | coregamers ...-18 |
| Reuben bookcase secret door | Large room with beds. Press a book to open the door to the stone stairs up to 2/F. | Route to 2/F (bedroom and panel) | **NONE** | coregamers ...-18 |
| Donal's Master Safe behind a banner (main objective) | Donal's banner room. Slash the banner on the left to reveal the safe, then use the key from Reuben's panel. | Sapphire vase (200;300;0) | **VAGUE.** Overheard `SG306401`: "That vase is just gonna stay locked up in Lord Donal's lair." `GARM15X`: "Donal has the vase, but Reuben has the key." The banner-room note `m15bann` ("tell the maid to stay out of the banner room... My collection is too precious") is **NOT PLACED** in miss15. `m15taffer` (also NOT PLACED): "you have no idea where Donal's Master Safe is." Fandom says critics disliked the vase's "cryptic hiding place". | coregamers ...-18; fandom (search snippet) |
| Banner-hidden goblet | Donal's banner room, south wall of the SW corner, behind a banner. On Normal only, there is also a flash bomb behind the west-wall banner. | Gold goblet (200) | **NONE** (same unplaced `m15bann`) | coregamers ...-18 |
| Guild east-side fireplace secret door | Fireplace room on the east side of the guild. Opens without dousing the fire. | Gold goblet (50) | **NONE** | coregamers ...-18 |
| Red-carpet hall tapestry | Tapestry on the south wall. Cut it with the sword. | Gemstone (0;25;0) and a healing potion | **NONE** | coregamers ...-18 |
| Donal's back door "47" | Lower Sewer. Flip all the 47/48 machine switches, then take the underwater route to the ramp and gate. | Route into Donal's | **HINTED.** `m15magrin` (obj 1133): "Use the back door -47- if you must visit." "47 48" is painted on the wall. | coregamers ...-18 |

Suggested fence's tips:
- **Roulette door:** "Downwinders never use the Fancy's guarded stair. They say the house wheel turns more than fortunes; give it a spin and the stone by the guard post gives way."
- **Bracelet panel** (optional, the room is already hinted): "Thom's a cold-blooded sort, always warming his hands at that fire pit of his. Odd, how he never lets anyone else stand on its west side."
- **Reuben's fireplace and bookcase:** "Reuben trusts no stair his guests can see. In his mansion, mind the hearths and the bookshelves; one of each opens rather than burns or reads."
- **Master Safe and banner goblet:** "Donal fancies himself a collector. He keeps a room hung with banners and won't let the maid near it. A man that fussy about cloth is hiding something behind it. Bring a blade."
- **East fireplace goblet:** "Some Downwinder in the Guild's east rooms keeps his best cup behind the hearth. The fire's only for show; the wall opens with the flames still going."
- **Red-carpet tapestry:** "In the Guild's red-carpet hall, one tapestry on the south wall hangs a bit too proud. A sharp blade might find a stone and a tonic tucked behind it."

---

## [16] The Mage Towers

All four map pages are plain plans and labels with no secret marks. No Nightdive readables are placed here.

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Central Library 2/F secret room (Hard/Expert objective) | Blank wall at the top of the 2/F library stairs. A book on the adjacent bookcase opens it. A lever inside closes it. | Jeweled reading glasses (0;0;200), gold goblet (25), water arrow | **VAGUE.** The objective says only "discover where the mages have tucked it away". Overheard `MG210605` (librarian Verlin): "the project in the secret study... filed the Ritual of Opening in its proper location". This says a secret study exists but not where. | coregamers ...-19 |
| The real Earth Talisman ("count seven") | Talisman chamber, top of the Central Tower. From the entrance, go left and count to the 7th (the west corner). Fakes punch you. | Main objective | **HINTED.** `m16reward` (obj 1239 @ -2,-12.4,10.2, by the Central Tower stair door): "turn away from the hand with the sword / count seven and find your reward". The mages also meditate in front of the real one. | coregamers ...-19 |
| Dungeon secret room | Dungeon floor. Follow the right-hand wall to a door at the south end. Not on the map. | Silver coins 2x12, silver nugget (50), gemstone (0;100;0), water arrow | **NONE** | coregamers ...-19 |
| SE-grounds maze trapdoor | Metal trapdoor in the southeast hedge maze. Noisy. Ladder down to the dungeons and the secret room. | Route | **NONE** | coregamers ...-19 |
| Attic rafter nugget | Attic (west section). Rope arrow into the rafter above the SE room's doorframe. | Gold nugget (100) | **NONE** | coregamers ...-19 |
| Sewer secret exit (objective) | Secret door in the wall of the second torture chamber. Needs the dungeon guard's blue key. | Mission exit | **HINTED.** Objective: "Underneath the Mage Towers there is a hidden entrance to the sewers." `m16b08exit` (Lab Journal, obj 659): "There is still the one secret entrance... The guards that patrol it". Garrett also says "This looks like the way out." | coregamers ...-19 |
| Medallion of St. Burringden (Expert; remaster achievement) | Captain Regalio's quarters, behind a metal door in the Attic corridor. On the desk, right of his ledger. | Medallion (0;0;150). Also a gemstone (0;200;0) in a chest and a nugget (100). | **HINTED.** The objective names the captain's quarters, and the ledger is beside it. Not hidden. | coregamers ...-19 |

Suggested fence's tips:
- **Library secret study:** "Old Verlin the librarian keeps a 'secret study' at the top of the upper library stair. Fussy about his books, that one; pull the right volume and the bare wall swings."
- **Dungeon secret room:** "The keep's jailers keep a private stash below. Follow the dungeon wall to its southern end. That door isn't on any mage's plan."
- **Maze trapdoor:** "The hedge maze in the southeast grounds hides an iron trapdoor. It's loud underfoot, but it drops you straight into the dungeons, past the front gate."
- **Attic rafter nugget:** "A servant swears he saw gold glinting atop a rafter in the keep's attic, over a doorway on the southeast side. You'll want a rope to fetch it down."

---

## [17] Song of the Caverns

Raoul the hermit gives you a map of the Opera House (map pages 002-005) with **red X marks on the secret passages**. "V!" marks Valerius's office.
- Basement: 3 X's
- 1st floor: 2 X's
- 2nd floor: an X in the west wing and an X on the south rotunda
- 3rd floor: SW corner and the south rotunda

Most Opera House secrets are therefore already hinted. The Keeper's cavern map (page 001) is pictographic and contains no secrets.

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Sewer to Opera basement entry | North end of the basement, reached via the left branch at the sewer | Route in | **HINTED.** Hermit's song `HMT12205`/`HMT12102`: "A left at the sewer, though the right might look newer. That's the secret of the way in." Basement X on the map. | coregamers ...-20 |
| Raoul's secret room | Boiler Room: ladder up the boiler shaft behind the fire, then cut the tapestry at the vent. The room also opens to the Starburst Ballroom; the walkthrough says "Examine the big star on the West wall" (the exact trigger is UNVERIFIED). | Lost City Tapestry (0;0;150), 2 gold candlesticks (2x50), Raoul's journal | **HINTED.** X on the basement boiler room and an X on the 2/F west wing of Raoul's map. | coregamers ...-20 |
| Dining-hall chimney into Christine's dressing room | Ladder up the Central Dining Hall chimney, then a peephole and secret panel into the 1/F east dressing room | Tiara (75;50;0), healing potion | **HINTED.** Map X ("Central Dining Hall is marked with a red X on Raoul's map"). | coregamers ...-20 |
| 2/F south rotunda passage to Valerius's office | Unlocked floor panel on the west side of the central pillar, then the spiral stair up. Raoul's grey key opens the office lock. | Talisman (via the blue key), Gem Ring (100), Flute Key (for Cribs' safe: flute 100;0;50) | **HINTED.** `m17sunrm` (Raoul's journal, obj 153): "the secret passageway that leads there from the 2nd floor rotunda... the key that works the lock". Map X and "V!". | coregamers ...-20 |
| 3/F SW tapestry duct to the Cloakroom | Cut the SW tapestry and jump into the duct. Ladders lead down to a panel into the Cloakroom. The NW tapestry is a decoy. | Purse (100) | **HINTED.** 3rd-floor SW X on the map. | coregamers ...-20 |
| 2/F SE statue nugget | Lies at a statue's feet, high up. Rope arrow from halfway down the East ramp. | Gold nugget (100) | **NONE** | coregamers ...-20 |
| Hidden fine wines | Basement wine cellar: NE storage bottom row centre, floor at the end of the North Central corridor, NW top rack (needs a crate), southern alcove beside a crate | 4x Fine Wine (0;0;50) | **NONE.** "WINE" is labelled on the map, but the bottles are tucked away. Borderline secret. | coregamers ...-20 |

Suggested fence's tips:
- **Statue nugget:** "The opera's statues get better gifts than its singers. Some admirer left a gold nugget at the feet of one on the second floor, southeast side. Too high for honest hands."
- **Fine wines:** "Valerius stocks a fine cellar under the opera, but her butler hides the best vintages in odd racks and corners. Four bottles, fifty apiece, for a thief who looks low and high."

---

## Notes / UNVERIFIED
- Every row has at least one source: the coregamers mirror of the Fung walkthrough. Thieves' Guild and Mage Towers rows have only that source, because fandom was unreachable (HTTP 402). The bracelet's hidden status is also confirmed by the Steam thread.
- **UNVERIFIED:** the exact trigger of the Starburst Ballroom concealed door (the walkthrough's answer link was not retrievable).
- **UNVERIFIED:** whether `m14tip2` (Normal/Hard crystal warning) appears anywhere in the remaster.
- `m15bann` is the obvious original hint for the Master Safe, and it is not placed in miss15. Placing it, or selling its text as a tip, would hint the vase safe and the 200 goblet using native text.
