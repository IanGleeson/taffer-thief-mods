# Picks check A: missions 1-6 (2026-12-18)

Checked against the object tables (`objs/miss<N>.tsv`, objscan.py), the page scripts (`mapfragments/art_src/m1..m6_*.py`), the notes (`treasurenotes/art_src/tools/design.py`), the game text (`base.kpf` loc_english.txt), tips_A.md, lore_links.md and SECRETS_LIST.md. Two claims were settled from the level's own floor textures: the TXLIST chunk of t1fixed missN.mis, mapped through the t1fdark.gam texture archetypes (GravelTex, VegetationTex, TileTex). The scripts for that are in the session scratchpad (`tx/tex.py`, `tx/texpage.py`).

## Drawn-area check (what the page really draws, not only on_page)

objscan's on_page means "inside a 'you are here' box". Those boxes can cover more than the page draws: the Sword's boxes include the garden, but m6 draws indoor floors only, and Bafford's include South Street and the Well Shack, but m2 draws the cellars and the waterway only. So I re-ran each page's own selection (the `M.select(...)` calls and `frag.Panel` rects from m2/m3/m4/m6, with a cv2 stub) and tested every pick:
- point-in-polygon against the page's drawn floor polygons, within 12 ft of height;
- the page pixel from the page's own Panel;
- for the key spots, a look at `mapfragments/art_src/pages/m<N>_frag.png` at that pixel.

m5 uses `helpers_b.panel_at`, so for m5 only the polygon test was run, not the pixel.

| Mission | Pick | Drawn? | Page px | Note |
|---|---|---|---|---|
| 2 | BasementConv spot (17.6, -13.4, -39.2) | yes | 708, 641 | |
| 2 | Skull casks (2.9, -58, -39.9) | yes | 471, 563 | Seen on the page: the room left of "crates", just up from "the old drain" |
| 2 | Turbine (63.5, 14.2, -39.4) | yes | 854, 884 | |
| 2 | Spiders 913 / 914 | yes | 661, 1247 / 731, 1173 | |
| 3 | SecCamera2 942 / 1086 | **no** | (127, 780 / 553, 781 if projected) | 30 ft below the drawn barracks |
| 3 | Shrine hammer | yes | 512, 497 | |
| 3 | m3nammon scroll 946 (3d spot) | yes (officers' panel) | 1867, 486 | |
| 3 | E wine table 893 | no | - | not used |
| 4 | Statue ring (-13, 440, 7) | yes | 1929, 442 | Seen on the page: the small cross-shaped room just under the horn sketch, above the skull at 813. Little room, so a small icon. |
| 4 | Plates / shelf (Adolpho's room) | yes | 870, 1222 / 870, 1172 | right by the existing shelf sketch and text |
| 4 | Burricks 393, 403, 404, 405, 412, 413, 441, 813, 831 | all yes | - | 9 live on the drawing |
| 5 | Gravel strip (91..94, -340..-281, 40) | yes (yard) | - | |
| 5 | Alarm pulls 344 / 842 / 843 (and 844) | yes | - | 344 is 9 ft off the nearest floor polygon centre but inside one |
| 6 | Glyph 301 (191, -82.9, -56) | yes (upstairs plan P2) | 1325, 355 | Seen on the page: just right of the pinned faces card "2", which suits the tip |
| 6 | Glyph 298 | yes (P2) | 1384, 673 | not used (near 6c) |
| 6 | Glyph 962 | P3 only (9 ft off), not on P2 | - | not used |

The two other big warnings:
- **Adolpho's page predates Felix's crew** (M4FELIX: "The infamous Adolpho was down here ... It looks like he failed"). His map can't show Felix's painted arrows (Felix_-> x11 in the area), the Expert X marks, or Felix's dead men (Marcus's body and pick in the big pool cave, 845-848).
- User note (relayed): landmark pictures come from in-game shots if needed, and the user must be asked before any are taken. All the icons below can come from object models or a few hand-drawn strokes.

Status key: OK = verified as drafted. CHANGED = verified, but the wording, place or content changed. DROP = not drawn on the page, hinted by the game, or wrong. NEW = not in the draft.

---

## 1. A Keeper's Training (small level)

The brief has no draft picks for this page. The page already hints the one real secret (the Expert basketball court): "my partner waits here. he keeps a key on his belt", "portcullis / it drops fast", and the hoop and ball "through the bars". The instructor speaks every other lesson **[game]**.

| Kind | Item | Status |
|---|---|---|
| tip / landmark / lore | none | No additions. A Keeper lore line (lore_links spare hook "Artemus says watch, don't count") is DROPPED: Keepers never sign or name themselves openly, and T1 text never shows Artemus's name. |

---

## 2. Lord Bafford's Manor (small level). Page: the cellars + the waterway under the well house (Hettie, neat brown ink, numbered Remarks)

| Kind | Item | Final wording (Hettie's voice) | Objects / position / model | Drawn | Sources | Status |
|---|---|---|---|---|---|---|
| tip | Below stairs, guards attack on sight | Remark **5**, its number set at the spot where the two basement guards talk: "In the street the house guard lets a body pass. Below stairs they will not stop to ask your business." | BasementConv marker 1243 (17.6, -13.4, -39.2); guard actors CleverGuard 302 / StupidGuard 303 | yes, px 708, 641 | W walkthrough: "From this point the engagement rules change. Guards will attack you on sight"; tips_A #1 (high) | OK, reworded to fit her Remarks |
| tip | Spiders jump over you | Add to Remark 3: "Something lives down here with too many legs. Cook would not come down after dark. **The groom says it jumps clean over your head and bites from behind.**" | SewerSpider 913, 914 (all), 642 (H/E), 757 (E); model spidalb | yes | W, CG-2 (tips_A #6, high) | **NEW**. Better than a separate bestiary panel: the page already draws the spider and Remark 3 already points at the cave. Its gem ring is KEEP #2 with no note, so the map may point there. |
| tip | Throne sergeant's gong | - | Gongs 75/76 (+/-17.6, 108.2, 11.8) | **no** (top floor) | Garrett already says "I better not let anyone bang that gong" (GARM0305) | **DROP**: off the page and **[game]** |
| landmark | Bafford gongs | - | as above | no | - | **DROP** |
| landmark | Skull casks: the first room in from the crack | Small neat drawing from model barrel1, labelled "casks marked with a skull" | Skull Barrel 212-215, model barrel1, (2.7..3.2, -64..-52, -39.9) | yes, px 471, 563 | W walkthrough: "When you enter the crack ... a small room with big barrels with skulls on them" | **NEW** (replaces the gongs). Note loot here: no. 2b's necklace 600 is in the sewer at z -17 and isn't drawn; 2a's banner 742 is on the roof. |
| landmark (optional) | Engine room | "the master's engine room, always humming" | Turbine 1070 (63.5, 14.2, -39.4), Transformer01 1074, Transformer02 1081, Coils 1088/1089 | yes, px 854, 884 | object table | NEW, optional; drop it if the page is full |
| lore (note 2a) | Karras and Bafford | See below | - | - | TH106810, M2DOM, M3B3 | **CHANGED** |

**2a lore, why it changed.** TH106810 ("Some Hammerite named Karras offered Bafford something in exchange for him") is about Gibson, who tried for the sceptre after Garrett took it. Gibson is in none of Cragscleft's four cell lists in mission 3, so his job came later, and a note found during Bafford can't mention him. The same pattern (Karras dealing with Bafford over a man the Hammers hold) fits a canon prisoner instead. M2DOM: the Hammers "Tooks they your dealer Tarquis". M3B3: "10: Tarquis, Goldlender. Nose cropped, Factory Work." The P.S. stays in Hobbs's voice ("sez/aint", no apostrophes):

> PS that Hammer brother come again about the Sirs dealer Tarquis, the one with the box of little gears. Karras his name is. Sarge had me stand on the door the whole time.

Risk: low. Karras is a Hammer brother good with machines; nothing Mechanist. Layout: parch_top text box at text_size 38, and the text is already about 370 characters. Check that it fits.

---

## 3. Break from Cragscleft Prison. Page: the barracks, mess, shrine, upper quarry, officers' quarters (prisoner Dikket, burnt-stick misspelt capitals)

Dikket is canon: M3B3 "2: Dikket, Heretic. Sour Mash. Released upon Recantation and Informing", and the 300-gold shop tip M3CellBlockTip reads "According to Dikket, a 'heretic' who was recently let out of Cragscleft, Cutty's being held in cell block four." The lines below keep his spelling (GARDS, LADER, QUARY, NITE, BETWEN).

| Kind | Item | Final wording | Objects / position / model | Drawn | Sources | Status |
|---|---|---|---|---|---|---|
| tip | Periscope eyes | A margin line beside his "FROM THE CELLS" label: "EYES ON POLES AT THE GARD POSTS BELOW. KEEP OUT OF THERE LITE" | SecCamera2 942 (65.9, -49.2, -34.3), 1086 (66.1, 18.4, -34.0), model camera2, at PostGuardWest 484 (56.5, -49, -39.6) and PostGuardEast 483 (56.2, 18.1, -37) | **no**: the brief's "2 SecCamera2 on page" is wrong. They are 30 ft under the barracks floor, at the guard posts between the cells and the stair up. | W, CG-3, TF (tips_A #7, high); no game text mentions them | **CHANGED**: a margin remark tied to the cells stair, not drawn on the plan. The page already carries off-page remarks, e.g. "LITENING POSTS IN THE MINE". |
| tip | Yard skips the checkpoints; mine tips | - | yard, cell blocks, mines | no | - | **DROP**. No strong on-page replacement ("GARDS EAT AT NITE GO THEN" is already there). The Expert key-from-the-priest tip wasn't used: which priest and which difficulties couldn't be confirmed from the data. |
| landmark | Shrine font | - | Font 950 (deserted mine chapel), Font 1157 (Normal only) | **no** (mines) | M3HolyWaterTip **[game: shop tip]** | **DROP**. The tallow-stuck scrap already draws "OLD CHAPEL IN THE MINE". The page draws bunks, mess table, shrine hammer and officers' banners too, so no new landmark is needed. |
| lore (map) | Why Dikket was a heretic | Under the tally: "HERETIC THEY SED. I ONLY SED THE BUILDER DONT NEED OUR GOLD" | (TithesVO room trigger is on this page) | - | Canon decline (HM1C1403 "Youths in this time seek to learn about gold and politics"); Tarnished Mirror: the Order "preoccupied with tithe-collecting" | **CHANGED**: proposed in place of the Karras line, zero risk |
| lore (map, optional) | Karras | If wanted, after the periscope line: "BRUTHER KARRAS MADE THEM EYES. HE COMES TO OIL EM" | - | - | lore_links hook 3 (Periscope Eye as forerunner of the Watcher) | optional, **medium** risk: it invents that Karras built the periscopes. Never "Father Karras" (Mechanist). |
| note | **NEW 3d** Basso's sister | below | spot beside m3nammon 946 (Keybond's scroll, Officers' Quarters), about (45.0, 92.0, 14.7) | yes, px 1867, 486 (officers' panel) | miss3 goal 2; M3B3; Jenivere (T2); GARM0330; W | **NEW** |

**3d: "Withheld Letter"** (found). This is a letter from Basso's sister that the Hammers held back, so it lies in the barracks, not in his cell. Basso himself is "JackTheBoxman" 875, knocked out at (36, -28.4, -28.1). The id 3d is free: 3a/3b were removed in 38cd338 and design.py now has only 3c.

Hand 1, the sister, plain:
> Basso,
> They wont let me in to see you so I gave this to the carter who takes the bread up. Mam is keeping well. Jenivere from the Rumford house asks after you every market day. I told her you had gone upriver for work.
> Dikket that they let out is so thin now, he says one knock on the head would kill a man in there. So keep your head down and give them no cause. And stay out of the water. You never could swim.
> Your loving sister

Hand 2, across the top:
> Withheld from the prisoner, as the Rule requireth. Br. Keybond

- Direct tips. "One knock on the head would kill a man": on Hard/Expert a blackjack can kill a prisoner and fail the mission (W). "You never could swim": on Expert, Basso drowns quickly when carried, so leave by land (W, CG-3, TF). The game's own line (GARM0330) says only that he must be carried.
- Lore: the sister (unnamed in canon, so no name), Jenivere as a Rumford maid (OK at T1; no engagement, that's T2), Dikket released (shop tip), Brother Keybond (canon, M3NAMMON).
- **No loot.** This breaks the "one note, one loot secret" pattern. The only remaining candidates are the Expert-only, borderline wine stash, which she couldn't know about, and the trivial moss arrows in the lift shaft. Accept 3d as a lore and tip note, or drop it.

---

## 4. Down in the Bonehoard (big level). Page: the burrick tunnels under the Halls (grave robber Adolpho, scratchy quill)

| Kind | Item | Final wording (Adolpho) | Objects / position / model | Drawn | Sources | Status |
|---|---|---|---|---|---|---|
| bestiary | Burrick | Panel title "The burrick". Text: "Slow on its feet but keen of eye, and hard to come at from behind. Its belch is a cloud of poison. Keep to its flank and never stand before the mouth." | Live 393, 403, 404, 405, 412, 413, 441, 813, 831; dead 832, 833, 899; models burrick, burdead1/2. 16 burricks on every difficulty (W). | yes, all 9 live | W Burrick page (speed "Very Slow", high visual acuity, "a bit difficult to stalk and backstab", gas breath, circle it); tips_A #4 | **OK**. Put it in place of the red "burricks nest where I drew the skulls and they hear every step", or cut that line, so the hearing claim isn't said twice. Leave out the Horn **[game]**. |
| tip | Low floor stones are traps | Next to "fire arrows on the shelf. I left two": "the floor in there is laid like a draughtboard. the low stones loose arrows" | Pllate4x4 138-149 in a checkerboard (x 240/248 at y 82/90/98; x 244/252 at y 78/86/94; z -82.6), plus 164 (228, 88) right before the shelf; EmitMouth 133-136, 150, 151, 158, 163 in the walls | yes, px 870, 1222 | W, CG-4, GRY (tips_A #1); layout from the data | **CHANGED**: the only plates in the drawn area are in this room, so the tip is placed here, not given as a general rule. It's KEEP #9 (no note), and the page already points at this room. M4ADOLPHO's "lowest oubliette" is **[game]**; the floor isn't. |
| landmark + lore | Ring of Hammer statues ("Hammer-built") | A small ring of statues (model hamstat) with: "nine Hammer saints in a ring, up a rope. The Hammers built these tombs." | HammerStatue 117, 118, 120, 121, 122, 124, 125, 127, 128 around (-13, 440, 7); torches 119, 815-818; PlacedRope 116 up from the "pyramid rm" (amb 1535) | yes, px 1929, 442: a small cross-shaped room under the horn sketch | Objects; M4QUINT reads as the builders' log ("they will pay our price", "novices"); wiki (MED) | **CHANGED**: the brief's "Hammer-built" lore and the 9 statues, set where they stand, at the far north end of the tunnels. Note loot: **no**. It's the borderline false-statue room (purse 370 N, gem 394 N/H, water arrows 1038), with no note. On Expert, M4HEART lies here ("though there are statues here ... this is not that place"), and the line doesn't contradict it. The room is small, so keep the icon small and the text outside the room. |
| landmark | Octagonal tower | - | Octagon10 exit, "up to the octagons" | yes | - | Already drawn (the label and the pinned plate "The Octagon Halls, looking down."). No change. |
| landmark | Guardian statues | - | Guardian hall | **no** | M4STATUE **[game]** | **DROP** |
| landmark | Three Pillar Room | - | above the Face Room (4b loot 305/308/315) | **no** | - | **DROP**: not drawn, and it's the turning point into **4b's** secret |

---

## 5. Assassins (small level). Page: builder's drawings of the Ramirez house, with a thief's red pencil (lower case, terse)

| Kind | Item | Final wording (red pencil) | Objects / position / model | Drawn | Sources | Status |
|---|---|---|---|---|---|---|
| tip | Metal ramp / bridges, moss it | - | Street metal floors (Mech/RUSTSL2, RUSTSGR) at y -80..172 | **no** (the estate is y -460..-180) | CG-5, TF, GB | **DROP** from the map |
| landmark | The ramp | - | as above | no | - | **DROP** |
| tip | Gravel carries | A red wavy line along the strip: "gravel along the east wall. the bowmen up top hear it" | Floor texture basement/drkdrt (GravelTex) at x 91-94, y -340..-281, z 40; RamirezBowMan 478 (87, -370, 55.3) and 808 (88, -270, 56.2) on that wall | yes (yard) | GRY, GB (tips_A #8); texture check | **CHANGED**: the yard is mostly grass (rescore/plant03, VegetationTex, quiet). The gravel is only the strip under the east wall, right below the two archers. |
| tip | Alarm pulls | Small red crosses on three ground-floor pulls, one callout: "alarm pulls. one guard at one of these and the streets fill up" | RamirezButton (model rbuzzer) 344 (0.1, -377.2, 45), 842 (14, -215, 44), 843 (64, -289.6, 45); RingTheAlarm on 6 guards | yes | W (tips_A #13/#14: extra guards fill the streets; on Hard the walk home turns hostile after an alarm) | **NEW**. Don't mark 844 (-43.4, -393, 63): it's by the bed, next to **5a's** signet, and 5a already warns about it. Don't mark 226 either: it's in the counting room, which the page keeps "NOT SHOWN". |
| landmark | - | - | - | - | - | None needed |
| lore (note 5a) | Truart at dinner | After "black mood over it." add: "**He wants it back on his hand before Master Truart comes to dine Thursday.**" | - | - | lore_links (noble, Hammer-pious family; never sheriff) | **CHANGED**: "Master Truart", not "young". He isn't young in T2. Mina to Lisse matches M5SERV (Lisse to Mina). |

---

## 6. The Sword (small level). Page: Constantine's house, indoor floors only (a thief who got lost twice, brown ink, lower case)

| Kind | Item | Final wording | Objects / position / model | Drawn | Sources | Status |
|---|---|---|---|---|---|---|
| tip | Glyphs set off the stone heads | Upstairs plan, at the glyph, the sign drawn small (model triglyf): "if a carved sign lights up as you pass, move. the faces behind you spit" | TriggerGlyph 301 (191.0, -82.9, -56.0); EmitterTrap 461, 462, 470, 484, 485, 486, 319 above it (z -41.4); RelayTrap 24 | yes, P2 px 1325, 355, just right of the pinned faces card "2" | W ("If Garrett come close to a glyph, it flashes and triggers a trap (the spitting stone heads on the wall behind him)"); tips_A #4 | **CHANGED**: the place is set. Not 298, which is near **6c's** room (nugget 161 at (265.3, -26.8, -55.8), dart trap 245/246). "Wall glyph" wasn't confirmed (TriggerGlyph derives from carpet/TerrainLike), so the wording doesn't say where the sign sits. |
| tip | Grass passages quiet; tile carries through floors | Top-floor plan, by the grassy passages: "walk the grass up here. on the tiles they hear you a floor down" | ruined/RPLAN07 (VegetationTex) at x 42..253, y -94..173, z -47..17; tile floors (core/FTILE4/5, TileTex) all through the house | yes (upper floors) | W ("A good way to sneak around the mansion are the grass tunnels"); tips_A #3 | **OK**, merged with the floors fact |
| landmark | - | - | - | - | - | None needed (tree, faces card, checked-hall card; the glyph drawing marks a spot too). The garden isn't drawn. |

---

## Better replacements found

- **Bafford:** skull casks (212-215) replace the off-page gongs. The spider behaviour goes into Remark 3, no panel. The engine room is optional.
- **Bonehoard:** the Hammer statue ring is the best new landmark and carries the "Hammer-built" lore. The trap tip goes on Adolpho's own draughtboard room.
- **Cragscleft:** nothing new on the page. A zombie bestiary would fit the page's mine scraps, but no zombie is in its drawn area (729, 775, 807 are all in the mines). Leave zombies to De Perrin or Return.
- **Assassins:** the alarm pulls replace the ramp; the gravel tip shrinks to the east-wall strip.
- **Burrick** stays the right creature for the Bonehoard page.
