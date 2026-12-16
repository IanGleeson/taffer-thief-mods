> SUPERSEDED 2026-12-16 by SECRETS_LIST.md (re-checked list) and v2_*.md (evidence). Several "NOT PLACED" claims here are wrong (mbscan_lib chunk bug).

# Secrets & existing hints: Missions 1-4 (results_A)

Main sources, cited by short name in the tables:
- **Fung** = Alex Fung's all-difficulty complete-loot walkthrough. It used to be on the-spoiler.com and now redirects to coregamers. Pages: M1 https://coregamers.com/walkthrough/thief-the-dark-project-remastered-5 , M2 `-6`, M3 `-7`, M4 `-8`
- **KC** = Keepers' Chapel secrets FAQs: http://www.thief-thecircle.com/guides/keeperchapel/Baffords/secrets.asp , `.../Cragscleft/secrets.asp` , `.../Bonehoard/secrets.asp`
- **Wiki** = thief.fandom.com mission pages, read through the wikitext API: https://thief.fandom.com/wiki/A_Keeper%27s_Training , https://thief.fandom.com/wiki/Lord_Bafford%27s_Manor_(mission) , https://thief.fandom.com/wiki/Break_from_Cragscleft_Prison , https://thief.fandom.com/wiki/Down_in_the_Bonehoard
- **Ach** = https://thief.wiki/achievements/ (achievement texts only)

Loot values are written (gold;gems;goods).

Packet corrections:
- `m2ledge` is marked "NOT PLACED", but miss2.mis does reference it. Fung reads the ledger inside the hidden Ledger Room.
- `books/quotes` (the bedroll scroll of developer quotes) is referenced in miss1.mis.
- The speech-ID grep is inconclusive. Every .mis carries the whole speech database, so it can't tell which mission a conversation plays in.

---
## Mission 1: A Keeper's Training

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Basketball court ("Shoot Some Hoops" achievement, Expert only) | After the sword sparring match, take the key from the table (apple, potion, key). Follow the Sparring Partner into his corridor quickly, before the portcullis drops. Go past him to the right, to a locked metal door: unlock it with the key or bash it with the sword. On other difficulties a stone slab blocks the corridor. | No loot. A basketball (you can bank shots into the hoops) and a "bedroll" that is really a scroll of developer quotes (`books/quotes`). Plus the achievement. | **NONE.** The map has no mark for it (only Courtyard, Training Halls, Library, Obstacle Course). No readable mentions it, and no instructor line (KE1M01xx) hints at it. | Wiki (Easter Eggs section), Fung M1 |

Suggested hint (it can't be a pre-mission shop tip, because Training comes before the first shop, so put it on the map or a scroll):
- *"Novices say the brothers keep a room past the sparring hall for their own idle games. Follow your sparring partner out, and be quicker than the gate."*

---
## Mission 2: Lord Bafford's Manor

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Spider cave | In the flooded passage under the well house, in the large round chamber where water drips through the ceiling, look down and to the left for an underwater tunnel. Swim through it to a cave shore. | Gem Ring (100;0;0) in a foot locker. Guarded by 2 spiders (Normal), 3 (Hard) or 4 (Expert). | **VAGUE.** The map says "WELL LEADS TO BASEMENT VIA WATERWAY", which gives the route but not the cave. A servant conversation, SV2C1902, says "One of the bosses beasties caught him in the cellar, tore off his arm!" (spiders aren't named, and which mission plays it is UNVERIFIED). | KC Bafford, Fung M2, Wiki |
| Banner secret passage to the throne room | Upper level (balcony) of the South Garden / Southern Courtyard, on the east side. Slash the Bafford "B" banner with the sword. The passage comes out on the throne-room rafters above the Sergeant. | No loot. A stealthy way to the Sceptre. Wiki: in the Remastered "the secret corridor is not removed on expert". | **NONE.** The map only says "THRONE ROOM (SCEPTRE?)". | KC Bafford, Fung M2, Wiki |
| Hidden Ledger / counting room | You can glimpse it through a slit in the wall of the basement west corridor. The way in is upstairs: in the 2nd-floor back hallway, go through the room with the small pool (across from the throne room) and take the doorway west of the bathroom, then the long stairs down to the bottom. | Key on the wall. Bottle of Fine Wine (0;0;50) in a foot locker. Bafford's ledger (`m2ledge`). | **VAGUE.** A servant conversation, SV2C0104: "Down in the cellar again, counting his loot. I hope he stays down there all night." A servant monologue, SV2M0501-03: "'More wine', he says... Just sits down there and counts his money, he does... He should be here. That's strange." These say the room exists but not that it is entered from upstairs. They are Bafford-household lines (SV2C0401 mentions Cook, matching `m2cook`), but where they trigger is UNVERIFIED. | KC Bafford, Fung M2 |
| Street arrow cache | On the street, look left as you pass under a stone arch. | 12 Broadhead and 4 Water Arrows. | **HINTED.** Map page 1, lower left: "ARROW CACHE - PICK UP EN ROUTE", with an arrow pointing to it. | Fung M2, Wiki ("marked on the map") |
| Sewer switch room (minor) | Climb down the manhole into the sewers. Behind the wooden door past the metal gate is a flooded room. Search its floor; the wall switch opens the gate behind the well-house guard. | Necklace (100;100;0). | **VAGUE.** Unplaced tip `m2tip1` (probably a loading tip): "Bafford's previous master of guards reportedly spent a lot of time worrying about the sewers, but the current chief is more lax." | KC Bafford, Fung M2 |

Red herring: `m2ants` (grey book, obj 107) describes a treasure box with a "lockable two-inch false bottom". No such box exists in the level (Fung: "Lord Bafford has not yet bought the box"). Don't use it as a hint source.

Suggested hints:
- Spider cave: *"Bafford's well drains to a round cistern, and something down there keeps the rats honest. A drowned servant's ring lies past it, if you can hold your breath."*
- Banner passage: *"Bafford likes to watch his throne room unseen. Mind the big 'B' banner on the garden balcony; a sharp blade finds the way to his rafters."*
- Ledger room: *"His Lordship counts his coin in a hole you can peek into from the cellar, but the stairs to it start upstairs, past his bath."*
- Sewer room: *"The old guard captain fretted over the sewers for good reason. There's a sunken room down there with a switch, and someone's lost a necklace."*

---
## Mission 3: Break from Cragscleft Prison

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Secret wine stash ("Fruits of the Builder" achievement, Expert only) | Officers' Quarters at the top of the barracks, in the 2nd bedroom (the one with the Hammer Scroll and the outside door; `m3nammon` HammerScroll, obj 946 @ 45.8, 93.3, 14.7). Hack the big banners with the sword. On Normal/Hard the banner hides an escape passage instead, and the wine table is absent. | 3 Bottles of Fine Wine, 3x(0;0;50) = 150. | **VAGUE.** Cutty, when you find him: "Loot collection more like. Upstairs... Officer's Quarters..." / "Once you're up there... hidden passage." That names the right area and says a hidden passage exists, but not the banner, and it suggests an exit (true only on Normal/Hard). Nothing on the map. | Wiki (Secrets + Difficulty), KC Cragscleft, Fung M3, Ach |
| Nammon's hideout | A low crawl-hole at the base of the wall, on the right side of the West Guard Post (the Block 3/4 entrance). | Gold coins (25;0;0), 4x silver coins (12;0;0), copper coins (5;0;0): 78 in all. Also 3 Water and 4 Moss Arrows, and a Silver Key (a substitute evidence-box key). **On Expert the Felix map (an objective) is here.** | **VAGUE.** The `m3nammon` scroll (obj 946) says Nammon "hath scaped with half the contents of the evidence box! Brother Carpenter hath reported a commotion to the west... start thou there." It gives a direction only, and the hole is easy to miss. | Wiki, KC Cragscleft, Fung M3 |
| Deserted Chapel (Mine Level 1, the top level) | Take the side branch on the left off the South Tunnel. | Holy water font and vial. Gold Hammer (75;0;0) and Gold Candlestick (50;0;0) beside a fallen wall slab. Healing Potion behind a pillar. | **HINTED** (the font): `m3holywatertip` papyrus at the start area (obj 964 @ 376.4, 139.9, -141.7): "the Hammers are eager to take back the top level of the haunted mines, because there's a specially-blessed holy water font there." The loot isn't mentioned, but it is next to the font. | Fung M3, Wiki |
| Broken Bridge ledge nugget | Turn your back to the broken bridge and head east, along the walls above the Twin-tower Machine cave. Running jump across the broken ledges where the gap is narrowest. | Gold Nugget (100) on Normal; Silver Nugget (50;0;0) on Hard/Expert. | **NONE.** | Fung M3 |
| Moss arrows at the bottom of the mine elevator shaft (minor) | Bottom of the mine elevator shaft. | A few Moss Arrows (count UNVERIFIED). | **NONE.** | KC Cragscleft |
| Flooded-entrance gem (minor) | Mine Level 3, at the bottom of the water in the flooded entrance. | Gemstone (0;35;0). | **NONE.** | Fung M3 |

Not counted as secrets: Cutty's cell (an objective, overheard in HM1C0601-03 plus `m3cellblocktip`), Basso (`m3b3` ledger), and Issyt's hand of glory (`m3b1` ledger).

Suggested hints:
- Wine stash: *"The Hammer officers preach temperance, yet three fine bottles hide behind a banner in their quarters. The Builder's fruit, I hear."* (Expert-only stash; on Normal/Hard the same banner hides a way out.)
- Nammon: *"A jackablade named Nammon slipped the Hammers with a fistful of their evidence. He crawled into a hole by the western guard post and never crawled out."*
- Bridge nugget: *"Past the broken bridge in the mines, something glitters on the far wall. The ledges are rotten, but a long running leap still reaches it."*
- Elevator moss: *"Miners dropped a sack of moss arrows down the lift shaft. Fetch them from the bottom before you go creeping past the tower guards."*
- Flooded gem: *"One level down in the mines the old entrance flooded, and a cut stone went down with it. Hold your breath."*

---
## Mission 4: Down in the Bonehoard

| Secret | Where / how to open | Reward | Hint status + evidence | Sources |
|---|---|---|---|---|
| Golden Bones x5 → sarcophagus ("Body Builder" achievement) | Bones: (1) Cave Hall (Halls of Echoing Repose L1), on the right near the entrance. (2) On the Stairs Hall floor. (3) Floating in the submerged room under Ladder-Bridge Hall. (4) A Golden Limb and (5) the Golden Skull, both in the Golden Bone Room at the bottom of the Hammer Graves ladder, below the Hammer shrine next to the Mystic's Soul zombie room. Throw all 5 into its sarcophagus. | 8 Water Arrows, 4 Fire Arrows and a Holy Water vial, plus the achievement. | **NONE.** No readable, map mark or dialogue mentions golden bones (they appear only in the achievement text). | KC Bonehoard, Wiki (Secrets), Fung M4, Ach |
| Mystic's Soul (Hard/Expert objective) and the fire-crystal stash | Light all 5 torches in the round room with the floor hatches using Fire Arrows. The hatch opens; drop in. The 6 Fire Arrows are in the Lowest Oubliette: drop through the hole off the grey tunnel, then swim to a flooded, trapped room SW of the Great Burrick Cave. Put a skull on the pressure plate before taking the gem. | Mystic's Soul (0;500;0). Adolpho's Purse (100;0;0). Tiara (75;50;0) on Normal only. | **HINTED.** `m4adolpho` papyrus (obj 844 @ 229.0, 94.4, -81.8): "a stash of fire crystals in the lowest oubliette... opened up by the burricks. I'll need the crystals for the torches, if I'm going to get the Mystic's Soul." `m4marcus` (obj 848): "Adolpho was convinced something useful was deep down below the Burrick tunnels." Neither text says how many torches or where the torch room is. | KC Bonehoard, Fung M4, Wiki |
| Mystic's Heart route (Expert objective) | Take the ladder at the top of the main ramp to a round Burrick room (its door exists only on Normal/Hard). Then the beam / energy-bolt drop room, then the Guardian statue room (avoid their line of sight), then the Haunt hall. | Mystic's Heart, a blue chest (0;1000;0). Teleporter out. Two Purple Vases (0;0;50) on Normal/Hard. | **HINTED.** `m4heart` papyrus (Expert only per Wiki): "in 'a room of statues, whose gaze is death'". `m4statue` FloorPlaque (obj 27 @ -214, -333, 4): "He upon whom the gaze of the Guardians falls, he shall be destroyed." `m4sutexp` (Expert Sutter diary, obj 898): "strange X-shaped marks off that branch of the burrick tunnels". | KC Bonehoard, Fung M4, Wiki |
| Ring stash (Thief Gold addition) | Five Torches room / Soul antechamber. Shoot a Rope Arrow into the top of a wooden pillar, climb it, and mantle onto the big metal ring. | Skeleton plus 2 Water Arrows (3 on Hard) per Fung; Wiki says "2 water crystals". | **NONE.** | Wiki (Secrets), Fung M4 |
| Marad family tomb | From the ledge west of the Y-bridge, run-jump and mantle up into the doorway. In Gold the ledge is wooden, so a Rope Arrow also works; KC notes you may need a 2nd rope arrow to climb back out. | Purple Goblet (0;0;15). Holy Water vial on Normal/Hard. "Nearly empty." | **HINTED** (location): the map labels "MARAD FAMILY" at the top right of the Halls of Echoing Repose, and a `m4marad` floor plaque (obj 956) marks it. The access jump is not hinted. | Fung M4, KC Bonehoard, Wiki |
| Hidden pool room (Upper Vaults, North) | Dive in the second pool, swim underwater and turn right at the T-junction, and surface in a third pool. Two chests face each other there; standing beside them avoids the dart emitters. | Speed Potion; 6 Fire Arrows. | **NONE.** | Fung M4 |
| Face Room | On Level 3 but not connected to it. Reach it only by Rope Arrow down from the 3 Pillar Room (4B6) on Level 4. | 2 Gemstones (0;100;0) in the Face's eye sockets (it fires on approach). Chest behind the opposite pillar: 4 Rope Arrows. | **NONE.** | Fung M4 |
| Wall-niche chest (minor) | Small ledge with a hole above the first Zombie, in the dark passage south of the first junction. Crouch and use it. | 8 Water Arrows. | **NONE.** | Fung M4 |
| Holy Water font | Hammerite crypts. | Unlimited holy water. | **HINTED.** The map has "HOLY WATER?" with an arrow, between the Hammerite Crypts and Upper Vaults (North). `m4felix` (obj 858): "I thought there would be a font in this area, but I'm blasted if I can find it." | Fung M4, Wiki |

Also, `m4quint` (unplaced) mentions "groans from the Thieves Reward". I found no source naming a place called "Thieves Reward" in this mission (UNVERIFIED; possibly cut content). The map's "EDINE WING ... PROBABLY INACCESSIBLE" and "ALARUS EXTENSION" are labels only; no source lists secrets there.

Suggested hints:
- Golden Bones: *"Grave-diggers tell of a Hammer saint buried in gold, his bones scattered through the Echoing Repose. Gather them to his empty coffin and the Builder pays in kind."*
- Ring stash: *"In the torch room there's a great iron ring hung high, and a dead man still lies on it. Climb a wooden pillar by rope and see what he kept."*
- Hidden pool room: *"The flooded vaults to the north go deeper than they look. Dive the second pool, keep right underwater, and two chests wait in a third."*
- Face Room: *"A carved face with jewels for eyes watches an empty chamber, reachable only from the three-pillar room above. Bring a rope, and don't meet its stare."*
- Wall-niche chest: *"Just past the first dead man walking, a chest hides in a hole up the wall. Crouch and reach; robbers left their spare water arrows there."*
- (Optional extra for Marad, whose access isn't hinted) *"Marad's family tomb sits above the Y-shaped bridge. Folk say a good running leap from the western ledge gets you in, if not back out."*
