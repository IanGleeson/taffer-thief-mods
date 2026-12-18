# Picks check B: missions 7, 9, 10, 11, 12 (2026-12-18)

Checked against tips_A.md / tips_B.md, lore_links.md, SECRETS_LIST.md, the object tables (objs/miss<N>.tsv), the page scripts (m7/m9/m10/m11/m12), design.py (notes 7a-d, 9a-c, 11a-d, 12a-c), and the game text in base.kpf loc_english.txt.

**Page-position check (after the coordinator's caveat).** The tsv on_page flag only means "inside a you-are-here box". So every creature and landmark below was also placed with the page's own `frag.Panel` and then looked at on `pages/m<N>_frag.png`. I used each script's own rect, pad, world and rot, with cv2 stubbed out. "Drawn" in the tables means the spot falls on the drawn plan. Page px are on the 2208x1440 sheet.

**Difficulty flags.** Read from the mission files (t1fixed miss<N>.mis, P$DiffDestr, read-only via mbscan_lib). "destroy N" means the object is removed on Normal. The bit order checks out against the wiki:
- m7 Torc-house haunts: 747 (all) plus 883 (destroy N) gives 1 on Normal and 2 on H/E, as the wiki says.
- m11 "HardZombie2" 1043 is destroy N+E, so it exists on Hard only.

**One web check:** Fung's Escape! page (coregamers -15) for frogbeasts and landmarks:
- Shoot a frogbeast "before the Frog Beast sees you". The blackjack works but is risky.
- When two stand side by side, "usually shooting one explodes the other as well".
- It also mentions a "Third Tree House cave", "stop at the skeletons", and "From among the skulls, pick up the Gold Nugget".

The fandom API still returns 402.

Status: **OK** = keep as drafted (wording may be tuned), **CHANGED** = keep with a real change, **DROP** = remove, **NEW** = my addition.

---

## 7 The Haunted Cathedral (De Perrin Street page: Census Bureau plan + a thief's red/brown warnings)

**What the page draws:** MagicArea|TorcResidence in world x 36..302, y -606..-282. The start (StartingPoint 56 at 347,-510) and the map's own spot (355,-480) are just east of the drawn area.

**Already on the page:**
- the TRAPPED! mine (ActiveMine 1124 at 234,-558, all difficulties)
- "ZOMBIES! cut one down and it gets up again. holy water puts them down for good"
- the glint in the leaves, the fortune-teller's star and moon, the house with the columns, and the cathedral plate

**Creatures on the drawn area:**
- 6 zombies (expZOM): 168, 231, 232 and 233 on all difficulties; 220 on H/E; 1462 on E only
- 2 haunts (exphamz4) in the Torc house: 747 all, 883 H/E
- 2 apparitions: 561 all, 765 H/E
- 2 burricks: 169, 1352

| Kind | Item | Final wording (thief's hand) | Objects / position / drawn | Sources | Status |
|---|---|---|---|---|---|
| Bestiary | **Zombie instead of haunt.** The user's complaint was about the zombie line ("cut them down, they get up": vague, not useless). This is the zombies' street: 6 drawn here, 4 on every difficulty. The haunt only appears inside the Torc house (1 on Normal), and it is also the 11 bestiary. The panel replaces the "ZOMBIES! / cut one down..." scrawl and keeps the skull and arrow to Rubin St. | **THE DEAD** / Slow, and they hear you long before they see you. Lose one round a corner and it soon forgets you. / A blade only lays it down. Walk past it close and up it gets. / Holy water or a fire arrow, and it stays down. | Model expZOM. Checked on the sheet: 168 (231,-393) at page px 1648,997 by the Rubin St skull; 231 (198,-530) at 1051,851 on De Perrin St; 233 (74,-357) at 1805,310 in house 1. All drawn | W Zombie page: dormant state, rises "as soon as Garrett walks near it", forgets "behind the first corner", holy water 2 / fire arrow 1 / mine 1. tips_A 7 #5 | CHANGED (creature) |
| Bestiary alt. | Only if the user keeps the haunt | **HAMMER GHOSTS** / Quicker than you, so don't bother running. / Knife one in the back before it turns and it's done. Face on, it takes two fire arrows. | 747 (92,-483) at page px 1254,391 in house 2, drawn; 883 H/E | W Haunt | alternative |
| Map tip | Light boxes, written beside control panel 10, which is on the page | Pull a light box and every lamp comes on, down the sewers too. You'll see your way, and so will everything else. | ControlPanel 10 (166.8,-443.0,-53.9) = LightRelayMagic 398, all difficulties; page px 1429,715 inside house 8, drawn | tips_A 7 #3 (W, CG-7, LG, TF). m7light only says where the boxes are | OK (reworded) |
| Map lore (new, small) | The Bureau's own **gear sign** printed at panel 10, plus "Public Works station" added to the cartouche legend. Canon says the Bureau marks every station with a gear (M7LIGHT), and the vanilla map's gear icons already show this box. | (printed) gear sign; legend line "Public Works station" | ControlPanel 10, drawn | m7light | NEW (optional) |
| Map lore | "to Shalebridge": keep, but print it at the end of a street that runs off the sheet. Drop "north": no canon gives a direction. The sheet is a pre-Wall Bureau plate, so a road label fits. Leave out the Cradle cross. | (printed small caps at a street end) TO SHALEBRIDGE | - | lore_links §2 | CHANGED (no compass point) |
| Landmark | Street signs: the plan already prints the street names | - | stsign 620/623/625/630/632 | tips_A 7 #8 | DROP (redundant) |
| Landmark | Leaning tower near the start: level brushwork, not an object, and the start (x 347) is off the drawn area | - | - | - | DROP (off page) |
| Landmark | **Broken wagon** on De Perrin St. It is note 7b's turning point ("just past the broken wagon"), not the loot spot, so the "sometimes" rule allows it | small drawn cart, no words | Cart 25, model cart (229.0,-491.7,-55.5), all difficulties; page px 1217,986 on the street, drawn. **7b turning point** | note 7b | OK, optional (pick this or the pole) |
| Landmark | **Barber's pole** on Rubin St: a distinctive shop sign, nowhere near any note's loot | small drawn pole, "barber's" | barberpole 340, model barpole (260.0,-323.4,-46.0), all difficulties; page px 1950,1121 by house 12, drawn | object table | NEW |

**Not added:**
- "Burricks fight the dead" is [game] (shop tip m7tip2).
- The pub crayman and the fireplace shortcut are off the drawn area.
- The level is big, but this page shows one quarter, so 1-2 landmarks is enough.

---

## 9 The Lost City (explorer, brush ink on a glyph map; rot 270)

**Already on the page:**
- a sign at every fire elemental, burrick, spider and lava pocket
- the one drawn camp: bedroll 1338, the second Keeper camp, with medallion 1339
- WAY IN / WAY OUT, the quarter names, three sketches, and the hidden-chamber ladder (#24)

**Left off the page:** Burial Grounds (so the KeeperCamp room too), King's Tomb, C2B and EndMission.

| Kind | Item | Final wording (explorer, capitals) | Objects / drawn | Sources | Status |
|---|---|---|---|---|---|
| Bestiary | Fire elemental: 10 on the page, all difficulties. The second 10 wait in a pen off the page | **FIRE THAT WALKS** / ONE WATER ARROW PUTS IT OUT. FIRE AND BLASTING POWDER DO NOTHING TO IT. / IT FACES THE WAY IT DRIFTS. GO BY WHEN ITS SMOKE TRAILS BACK TOWARD YOU. | Model fire1. Checked on the sheet, each next to its own flame sign: 1040 (285,-90) at page px 1149,785; 1674 (150,-102) at 915,806; 1692 (202,50.5) at 1005,541. All drawn | W Fire Elemental: water 1, immune to explosives and fire, faces its direction of travel, smoke trail behind. tips_A 9 #1-2 | OK |
| Map tip | Rooms light up | THE OLD LAMPS WAKE FOR ANY FOOT, MINE OR A BURRICK'S. A ROOM LIT AHEAD OF YOU IS NOT EMPTY. | rooms; burricks drawn | tips_A 9 #3 (W "automatic lighting"; CG-9 and GRY for the burricks) | OK (reworded) |
| Map tip | "Behind the dark gate there's no way back." Note 9a (B.G.) is about that same stash and already says "Do it before you take the sealed door under the water, for I am told the way back up is closed". The gate is also outside the drawn city | - | 1412/1413, off page | SECRETS_LIST #22 (TN 9a) | DROP (note 9a covers it) |
| Map tip (new, optional) | The Hand mages camp in the palace. Nothing on the page warns about men. On Expert this is the one mission where killing them is allowed | ROBED MEN CAMP IN THE PALACE AND THROW SPELLS. THE ONES WHO THROW WIND SHRUG OFF GAS. | All difficulties: FireMage 1525 (323,-273), AirMage 1533 (302.5,-262.5), EarthMage 1542 (325,-278), FireMage 1546 (378,-282). Page px 1180-1310, 1084-1119, at the foot of the PALACE leader, drawn | W mission page (Gold mages); tips_A 9 #15 (CG-9, medium) | NEW (medium confidence) |
| Landmark | Keeper campsite: already drawn (tent sign at 1338). The first camp is in KeeperCamp, off the page | - | - | - | DROP (already there) |
| Landmark | Obelisk: at the tomb approach (silver 1434 at 398,60), in Burial Grounds, off the page | - | - | v2_B | DROP (off page) |
| Landmark | Rock pillars: brushwork on the exit route, no object to pin | - | - | CG-9 | DROP |
| Lore | Title block "drawn for Lord Gervaisius". In M9TIP2, Gervaisius writes to Sangar about "your, ah, explorations". Our 9a (B.G.) and 9c ("S." to the porters) already put Sangar's party in the city. So the explorer can be Sangar himself. Gervaisius collecting Precursor masks and headdresses fits T2 and The Tarnished Mirror, where he still wants a "ritual headdress" | FOR LORD GERVAISIUS. S. (under UNDER THE RUINS) | - | loc books/m9tip2; TTM achievement "ritual headdress ... to give to Gervaisius" | OK (signed S.) |
| Note 9c | "Gervaisius pays for masks": the note already says he pays only for masks in his letter. Add the price and a line on his collection that is safe for T2. No Karras | ...so keep the letter with you. **He gives a hundred and twenty a mask, and he keeps every one he buys.** | Masks 928/929, 1013: 3 x 120, only with the bought papyrus (MaskTip 1126, at the start) | SECRETS_LIST #21; m9tip2 | CHANGED (one line added) |

---

## 10 Undercover (ex-novice's crib of the crypts)

**What the page draws:** only the Crypts. The two brothers are drawn by the script itself: 557 stands at (-188,-14), page px 1019,491; 558 walks at (-187,5), page px 1150,499. Both are on every difficulty. The advice text is the `ADV` list.

| Kind | Item | Final wording (ex-novice, plain; the brothers quoted in their own words) | Objects | Sources | Status |
|---|---|---|---|---|---|
| Map tip | "Novices sweep down here, so a novice with a broom is never asked why he came." The broom is invented, and nothing in the data or the guides says novices may be in the crypt | (remove) | - | - | DROP |
| Map tip | "They know every face. Keep your hood up." Invented and misleading: the cover breaks on what you do, never on looks. Put a crypt rule in its place. All 5 crypt vases carry SuspiciousToTake, and 772/773/774/776 also carry GoMissing. The crypt loot is this page's own secret, so no note clashes | Lift nothing while either of them is looking. They know what lies on every coffin, and they notice when it's gone. | Vases 772-776, room 605 (P$Scripts from miss10) | tips_B Undercover #5 | CHANGED |
| Map tip | "Hands at thy sides" becomes the real trigger | Carry a blade if you must. Raise it, or put an arrow to the string, where a brother can see, and the robe is no use to you. | - | tips_B Undercover #4 (FW, AF). M10TIP1 is unused, and simply drawing a weapon is fine | OK (reworded) |
| Map tip | Barracks warning: **moved to note 10a**, so the map and the note don't repeat each other. If the user wants it on the map, use the game's words | (map version) Upstairs, a brother in the barracks will tell you "Be off." Go the first time. He won't tell you twice. | barracks 576/577, off page | voice lines HM2M1003 "Novices are not permitted here, Brother. Best that thou depart before the Master Forgers take note."; FW-S "...Be off."; AF | CHANGED (moved) |
| Map tip | Never past the red inverted hammer: [game] (M10HallPass, M10Keynote) | - | - | - | DROP ([game]) |
| Map text | "the gate. bow to the stone brothers": bowing isn't a mechanic, and players may hunt for one | the gate, a stone brother either side | HammerStatue 30/31/46/47 | - | minor CHANGE |
| Map lore | **Not** the Markander succession: that goes in 10a, and once is enough. Instead, a margin note by the title that makes the maker Dolan's scalded apprentice from the canon conversation. It also hints at Karras's later defectors | The burn on my hand is from Dolan's steam gyr. Brother Karras offered me a place at his bench after, and I left the Order instead. | - | HM2C1501 "Dolan hath told me that his new apprentice had released the cap upon the steam gyr and scalded himself"; HM2C1503 "...may leave The Order"; lore hook 19 | CHANGED (different lore) |

(The script's docstring has him copying pictures in the scriptorium. He can have done that before he was sent to Dolan. Drop the margin note if the user prefers.)

### NEW note 10a: a novice's letter (rules + succession gossip)

**No loot pointer.** Undercover has no free loot left: the crypts belong to the map page, and the old 10a/10b targets were easy. So this is the one note without a secret, as agreed in the plan.

- **Voice:** a novice a few months in, writing to his cousin who is to follow him. Light Hammer speech.
- **Spot:** lower-floor novices' quarters, west side, on the floor by the bunks. Bunkbed 80/137/138 sit at x -194.6, y -58.6/-48.0/-37.3, object z -44.4; check the floor z, about -47.
- **Model:** hamscrol or tpfold.

> Cousin Wat,
> Since thou art to follow me here at midsummer, learn these things now, for no brother will tell thee until thou hast erred.
> Keep out of the barracks. If a brother there bids thee be off, go at once and he will think no more of it. Tarry, and he will look at thee closer.
> Lay no hand on the red buttons nor on the gate lever. Every one of them calls the guard.
> Touch nothing of the Temple's. They know the moment a thing is gone, and the newest novice is the first they ask.
> All the talk this month is of who shall follow the High Priest, for he is very old and the Master Forgers jostle for his chair. The young brothers whisper for Brother Karras, who is cleverer with gears than any of them and lets no one forget it.
> Thy cousin in the Hammer,
> Petrus

**Checks on each line:**
- Barracks: AF and the voice lines; not [game].
- Buttons and the gate control blow the cover: FW, AF.
- Missing items: the GoMissing scripts. The briefing's "first person they suspect" is only echoed.
- Succession: canon lines HM1C0801/0803, "Hast thought upon who is likely to succeed our master? / Art thou blind? He is old... and the Master Forgers do jostle each other for precedence." Markander is named in M10HallPass.
- Karras is a clever, proud Hammer brother (lore: SAFE). No Mechanist words, no rank given to him ("Master Forger" for Karras is fan text), no women, no Truart.

---

## 11 Return to the Cathedral (a Hammer brother's plan of the winter passages)

**What the page draws:** black walls for Tunnels (every level overlaid), plus red-dashed ground footprints for St Jenel's, St Tennor's, St Vale's and the Bathhouse.

**Creatures checked on the sheet:**

| Creature | Position | Page px | Where it lands |
|---|---|---|---|
| Haunt 743, all difficulties | (-101.3,-25.2,-32.6) | 836,736 | inside the "still room" outline, drawn. This is the alchemist-cellar haunt the guides list |
| Zombie 623 | (-73,49) | 1310,917 | drawn |
| Zombie 997 | (-102,23) | 1145,730 | drawn |
| Zombie 624 | (-92,67) | 1425,794 | St Jenel's dashed footprint, not in the tunnels |
| ExpertHaunt2 1056 | (-35.4,7.9) | 1047,1156 | Bathhouse dashed footprint, not in the tunnels |
| **Fire Shadow 1331, all difficulties** | (-140.4,27.7,-35.7) | 1174,486 | inside the tunnel walls under the ST. VALE'S label, on the low level (same room as the mural room). The wiki lists Return as a Fire Shadow appearance new in the Remaster. tips_B missed it |

| Kind | Item | Final wording (Hammer brother, book hand) | Objects / drawn | Sources | Status |
|---|---|---|---|---|---|
| Bestiary | Hammer haunt. Keep it: it is Return's creature (9 haunts, an Expert objective), and the still-room haunt is drawn on every difficulty. Written in the brother's last days, in the tone of m11bckgd ("Our own fallen brethren rise from death") | **OUR FALLEN BRETHREN** / They rise with sword in hand and are swifter than any living man. Flee not, for thou canst not outrun them. / Smite one from behind ere it turneth and one blow sufficeth. Else fire, or the blessed water in plenty. | Model exphamz4; 743, drawn (still room) | W Haunt: backstab kills, can't be outrun, fire 2, holy water about 3. tips_B Return #5 | OK |
| Map tip | "The dead climb no ladder." True for every T1 creature, since Dark AIs don't use ladders. Write it by the drawn "Ladder up to St. Jenel's" | The risen dead climb no ladder. | ladder at (-77,34), page px 1214,891, drawn | tips_B Return #12 (AF, medium); engine | OK |
| Map tip (NEW) | **Fire Shadow** on the low passage. The cloister-gate bomb needs fire (m11explo: "Trigger the device with fire"). The shade drops a fire crystal each time water drives it off, and comes back about 20 s later, so it is a fire supply that never runs out. It gives nothing away about the mural button | A burning shade walketh the lowest passage. Water driveth it off, and it leaveth a coal of fire where it fled. It returneth ere long. | FireShadow 1331, model expwra2, all difficulties, drawn | W Fire Shadow ("Thief: The Dark Project Remastered: Return to the Cathedral"; water 2-3, leaves a fire crystal, returns after about 20 s); m11explo | NEW |
| Landmark | St Tennor's forge. The casting molds fall **inside the dashed St Tennor's footprint** (the building's ground floor), not in the tunnels. Murus already says "the Tennor factory" (MURSYM1), and the page already names ST. TENNOR'S | the casting floor (small mold mark inside the dashed footprint) | MultiMold 115/116/793-797 (-81,-34.6..-40.7,-11..-8), page px about 758,865; cauldron FX 183 (-93.8,-46.1), page px 703,784 | MURSYM1, m11multm | OK, low priority |
| Landmark | Lunar Pool: at the top of St Jenel's tower (telescope 740 at -46.6,66.3,17.4), off the page. Also [game] (m11hsymb, m11obsrv) | - | off page | - | DROP |
| Landmark | Fountain Room: in the cathedral, off the page. Also shop tip m11tip2 | - | off page | - | DROP |

No map lore is drafted for 11, and none is needed.

---

## 12 Escape! (a runner's scrawl on a printed book page, CAPS)

**What the page draws:** Lair|CueRoom only. FirstFloor, the mansion, is not drawn.

**Already on the page:**
- 16 apes, a spider at every spider, the fire ring, and the bird idol with its fires
- two huts: TricksterBook 394 = m12dproj, "SOMEBODY WRITES THINGS UP THERE"; 672 = m12ritl, "ANOTHER HUT"
- the Upper Tunnel hole
- "SPIDERS EVERYWHERE. KEEP TO THE DARK" (tip 6, already done)

| Kind | Item | Final wording (runner, caps) | Objects / drawn | Sources | Status |
|---|---|---|---|---|---|
| Bestiary | Frogbeast: a good pick. Both of the page's frogs sit in the m12dproj tree-hut cave. Apes are already drawn everywhere. The bugbeast is the 13 pick, and note 12a already calls bugbeast 412 "the big green beast" | **FROG THINGS** / THEY RUN AT YOU AND BURST. / SHOOT ONE BEFORE IT SEES YOU. A CLUB WORKS IF YOU NEVER MISS. | Model expfrog, all difficulties: 166 (-67.4,349.6) at page px 1416,237 and 172 (-46.9,353.3) at 1425,289, both drawn in the hut cave | FW-C/AF (tips_B Escape #5); Fung -15 | OK |
| Bestiary extra (optional) | The front-gate pair is off the page, but it is the way out | TWO MORE AT THE FRONT GATE, SIDE BY SIDE. ONE ARROW CAN TAKE BOTH. | FrogBeast 475/476 (299.7,0-2), off page (text only) | Fung "usually shooting one explodes the other as well" | OK |
| Map tip (NEW) | Tree-hut cave: put out the torches and slip up unseen. Write it beside "SOMEBODY WRITES THINGS UP THERE". Not [game]: the Expert objective only says "find information" | PUT THE TORCHES OUT AND THEY NEVER SEE YOU GO UP | frogs 166/172; bugbeasts 165 (all) and 180 (H/E) in the same cave, drawn | tips_B Escape #3 (KC, AF) | NEW |
| Landmark | **Skull barrels by the way up.** A runner most needs to find the exit | two small skull barrels, no words | SmalSkulBarel 689/690, model barrel1a, (225.3,56.2/60.3,-86.3), page px 669,987, at the lower-left "UP TO THE HOUSE"; door 802 (233,75). Drawn | object table | NEW |
| Landmark | **Skeleton in the tunnel** (KC: "right at the skeleton in the grey tunnel"; Fung: "stop at the skeletons"). **Not** the bones at 24-26 (80.8,220.4,-94), page px 1085,616: those are the dead man in note 12a's nook, its loot spot | drawn bones, or "BONES" | spine-pelvis 63 (90,330.8,-116.6), leg 64, skull 65 (91.5,324.4); page px 1366,641, drawn. No note loot | KC easy path; Fung -15 | OK |
| Landmark | **Skull and bone pile** (Fung: "From among the skulls, pick up the Gold Nugget"; nugget 52 is ordinary loot, not on the secrets list). Spiders 1040 (H/E) and 182 (E) sit on it | drawn skull heap | PileOBones 723/724, Skull 720-722 (37-43,259-273,-105.6); page px 1199,512, drawn. No note loot | Fung -15 | NEW |
| Landmark | **The third tree** (Fung's "Third Tree House cave", probably KC's "big-tree cave"). The page draws only two huts. This one has a table, a chair and a gargoyle at its foot, and bugbeast 630 nearby. Draw it from model tree02 | a tree, or "A THIRD ONE" | Tree02 164 (136.0,270.4,-103.4), table 94, OldChair 100, SmGarg 102; page px 1213,758, drawn | Fung -15; KC | NEW (pins down the "big-tree cave") |
| Landmark | Treehouse: already drawn (both huts) | - | 394, 672 | - | OK (exists) |
| Landmark | Red four-way junction: wall texture, no object. Fung's "4-way junction" can't be placed from the data. Only mark it if a four-way crossing on the plan obviously fits the route | - | - | KC, Fung | DROP (can't place) |
| Landmark | Spider pit. The likely cluster is spiders 468/1001/1042 (190-205,131-182), page px about 930,914. It sits right by note 12b's red tunnel (silver 75/77 at 197.5,206.1), so it is a turning point for 12b, and spider signs are already drawn there | - | - | note 12b | DROP (12b, and already drawn) |
| Landmark (optional) | Powder kegs at the ape tunnel. Fung only mentions "a big barrel" (barrel 242). Kegs going off with fire is standard Dark behaviour, but untested here | POWDER. KEEP FIRE AWAY | Powderkeg 731/732/777, model barrelex (279-290,182-194,-101.7); page px about 1002,1137, drawn; ape 778 beside them | object table | NEW, medium. The tip version ("ONE FIRE ARROW AND THE APES GO WITH IT") only after an in-game check (ask before using the PC) |

---

## Cross-check: map vs notes

- **7:** the wagon is only a turning point for 7b. Nothing marks 7b's vase or 7d's gem.
- **9:** the dark-gate tip is dropped (9a covers it), and the masks get no mark.
- **10:** no note covers the crypt loot.
- **11:** no note is in the tunnels.
- **12:** 12a's bones and nook are left out, and the 12b spider pit is dropped.
