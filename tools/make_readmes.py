"""Write <package>/README.txt for every package (text lives here; versions come from modinfo.json).

usage: python -I mods-src/tools/make_readmes.py
"""
import json, os, re, sys, textwrap
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SRC)
import build  # noqa: E402  (mods-src/build.py: the mission names the scripts accept, retired packages)
INSTALL = """INSTALLING
  1. Copy {pkg}.kpf into the game's "mods" folder, e.g.
     ...\\steamapps\\common\\Thief The Dark Project Remastered\\mods\\
  2. Start the game and open Extras > Mods. Select {upper} under Available
     Mods, click Add (it's enabled straight away), then Apply.
  To turn it off, select it there and click Disable (or Remove), then Apply.

  Best added at the start of a campaign or between missions. If you turn it
  off in the middle of a campaign, anything it added may vanish from your
  inventory."""

DEBUG_TEXT = """For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.
"""

TWEAKS_SETTINGS = """SETTINGS
  Extras > Taffer's Engine, on the Mods tab: each tweak has its own row,
  with a line saying what it does. Changes show the next time the page or
  the mission is opened.

NEEDS
  Taffer's Engine 1.10.0 or later (dxgi.dll in the game folder, with
  TFENGINE enabled in Extras > Mods). Taffer's Co-op's download includes it.
  The light gem, ladders, Walk by default, the start-up movies, the main
  menu sound and the subtitle settings need tftweaks.dll, Taffer's Tweaks'
  plugin for the engine, in the game folder's tfengine\plugins folder (the
  download has it there). Without it their rows aren't on the Mods tab and
  the other tweaks work as usual."""

FAMILY = """MORE MODS
  One of a set of mods by Taffer. Each works on its own."""

FOOT = """For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\\Saved Games\\Nightdive Studios\\Thief Remastered\\darkscript.log
- lines from this mod start with [{tag}].
For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.

by Taffer - version {version}"""

SETTINGS = """SETTINGS
  config/{cfg} inside the mod holds the settings, each one explained:
  {what}.
  To change any, create a text file called {cfg} in
    %USERPROFILE%\\Saved Games\\Nightdive Studios\\Thief Remastered\\
  holding only what you want to change, for example
    {{ "settings": {{ {example} }} }}
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped."""

BUNDLE_SETTINGS = """SETTINGS
  Each part has its own settings file inside the mod (config/), every
  setting explained:
{files}
  To change any, create a text file with that name in
    %USERPROFILE%\\Saved Games\\Nightdive Studios\\Thief Remastered\\
  holding only what you want to change, for example
    {{ "settings": {{ "enabled": false }} }}
  switches that part off (its items are no longer sold or offered). Or open
  the .kpf with a zip tool and copy the whole file there to edit. Changes
  apply the next time a mission or saved game is loaded; mistakes are
  reported in darkscript.log and skipped."""

BUNDLE_INTRO = {
    'tptools': """  Sixteen new tools for a thief, each sold in the shop with its own model:
    Sleep Darts         - knock out guards who haven't noticed anything
    Smoke Bombs         - a thrown cloud guards can't see through
    Flare Arrows        - light up the dark and burn the undead
    Decoy Bell          - rolls away unheard by guards, rings when you choose
    Marking Darts       - tag a guard and see where he is, through walls
    Glass Eye           - throw it, then look through it (guards may take it)
  and six from Thief II:
    Vine Arrows         - a rope arrow that catches on stone, tile and metal
    Slow-Fall Potion    - fall slowly (and walk slowly) for 5 s
    Flares              - light one to see by, then throw it
    Flash Mines         - a mine that goes off as a Flash Bomb
    Invisibility Potion - no one can see you for 10 s
    Scouting Orb        - throw it and see from where it lands
  and four for the dead and the beasts:
    Grave Dust          - the undead take you for one of their own for a minute
    Blessed Oil         - a blessed blade for 30 s; zombies cut down stay down
    Votive Candle       - a lit candle the undead keep away from
    Meat Bait           - burricks, spiders and beasts go to it and eat
  A couple of them turn up in each mission, in a chest or footlocker or on
  the floor beside some loot (Found in the Levels).
  Each is bought in the shop, like the game's own equipment, and can be
  switched off on its own (see SETTINGS). With Taffer's Economy, the ones
  you don't use carry over to the next mission.""",
    'tpupgrades': """  Permanent upgrades: bought once in the shop and kept for the rest of
  the campaign.
    Longer Ropes     - rope arrows drop 45 ft of rope instead of 30
  Can be switched off (see SETTINGS).""",
    'tptweaks': """  Small changes to how the game works and looks. Each is switched on or
  off in Extras > Taffer's Engine > Mods (see SETTINGS).
    Mission Stats    - the mission's numbers so far, on a pause menu tab
    Shop Rows        - shorter shop rows, so more fit on the screen
    Shop Sorting     - the shop's lists sorted by type, then by price
    Light Gem        - the light gem in 32 steps instead of 16
    Doors Carry On   - a door that stopped against you finishes opening
    Ladders          - climb up without looking up
    Walk by Default  - creep unless the Creep key is held
    Start-up Movies  - no company logos when the game starts, and a
                       quiet main menu if you like
    Subtitles        - speaker names, loudness marks and sound captions
                       on or off, the subtitles' size and background
    Difficulty Notes - which difficulties an objective belongs to""",
    'tpvisuals': """  Changes to how the original missions look. Each part can be switched
  off on its own (see SETTINGS).
    Night Skies      - a night sky for each mission: moon, clouds and stars
    Smoke and Mist   - smoke from the torches, mist over the water
    Item Looks       - the Rope Arrow with a coil of rope round its shaft""",
    'tpmapsnotes': """  Two kinds of help for the original missions, found in the levels or
  bought from your fence before a job. Each part can be switched off on its
  own (see SETTINGS).
    Map Fragments    - two hand-drawn map pages per mission for areas the
                       mission's own map leaves out
    Treasure Notes   - notes that point at hidden loot and secret ways""",
    'tpeconomy': """  Four changes to the shop between missions:
    Persistent Purse     - unspent gold carries over to the next mission
    Persistent Equipment - unused arrows, potions and tools carry over too
    Black Market         - extra, randomly rolled offers each mission
    Shop Goods           - prices, stock and names of the game's own goods
  Each can be switched off on its own (see SETTINGS).
  With Taffer's Engine 1.7.0 or later, the saved gold and the fence's cuts
  sit in boxes beside the shop's Cash instead of as lines in your starting
  gear, and Black Market offers carry a purple ribbon. Both can be switched
  off in Extras > Taffer's Engine > Mods.""",
}

CONFIG = {
    'thiefpurse':   ('tp_purse.json', "how much unspent gold is carried over and the fence's cut of your loot", '"fenceCut": 25'),
    'persistentequip': ('tp_equipment.json', "how much of each item is kept, which items carry over, the optional limit for each, whether the\n  mission's own gear is kept, and the missions that hold or skip them", '"capItems": true'),
    'blackmarket':  ('tp_blackmarket.json', "the number of offers, price range, deal chance and when each tier\n  can be offered", '"maxOffers": 6'),
    'shopgoods':    ('tp_shop.json', "for each of the game's own goods: its price, how many each shop has,\n  the first mission whose shop sells it, its name and description, the\n  Black Market's offer, and for some what they do (damage, gas reach,\n  healing, rope length, the potions)", '"items": { "RopeArrow": { "shopFrom": "Bafford" } }'),
    'sleepdarts':   ('tp_sleepdarts.json', "price, when the shop starts selling them, stock, which guards they\n  work on, knockout strength and the Black Market offer", '"price": 60'),
    'ropeupgrades': ('tp_ropeupgrades.json', "rope length, and the upgrade's price and first shop", '"ropeLength": 60'),
    'smokebombs':   ('tp_smokebombs.json', "price, stock, when they're sold, the cloud's size and duration, the\n  burst sound and the smoke's look", '"seconds": 15'),
    'flarearrows':  ('tp_flarearrows.json', "price, stock, when they're sold, how long and how bright a flare\n  burns, how it treats the undead, its sparks and sounds", '"seconds": 15'),
    'decoybell':    ('tp_decoybell.json', "price, stock, when they're sold, how far and fast it rolls, how long\n  it rings, how far guards hear it, the sound they're told about and its\n  own sounds", '"rollDistance": 60'),
    'markingdarts': ('tp_markingdarts.json', "price, stock, when they're sold, how long a mark lasts, the sting,\n  and the markers: size, how solid, the fade, the pulse, edge arrows,\n  distances and a range limit", '"showDistance": true'),
    'glasseye':     ('tp_glasseye.json', "price, when it's sold, the view's height, how much you can move,\n  whether guards take it and how much light they need to see it", '"guardsTakeIt": false'),
    'vinearrows':   ('tp_vinearrows.json', "price, stock, when they're sold, which surfaces a vine catches on,\n  and the vine look", '"price": 250'),
    'levelfinds':   ('tp_levelfinds.json', "how many finds a mission has, from which mission, and how often\n  each tool is the one found", '"perMission": 0.5'),
    'slowfall':     ('tp_slowfall.json', "price, stock, when it's sold, how long it lasts, the gravity, how\n  much a fall is checked, walking speed, a fall speed limit and the HUD\n  feather", '"moveSpeed": 1'),
    'flares':       ('tp_flares.json', "price, stock, when they're sold, how long they burn, how bright they\n  are in your hand and thrown, the light's colour, the sparks and sounds", '"seconds": 30'),
    'flashmines':   ('tp_flashmines.json', "price, stock, when they're sold, how long they take to arm, how close\n  someone must come, and whether they go off for you", '"triggersOnYou": false'),
    'invisibility': ('tp_invisibility.json', "price, stock, when it's sold, how long it lasts and the HUD eye", '"seconds": 15'),
    'scoutorb':     ('tp_scoutorb.json', "price, stock, when they're sold, how hard you throw it, the view's\n  height and the frosted lens", '"lens": false'),
    'gravedust':    ('tp_gravedust.json', "price, stock, when it's sold, how long it lasts, whether hurting one\n  ends it for that one, and the HUD skull", '"seconds": 90'),
    'blessedoil':   ('tp_blessedoil.json', "price, stock, when it's sold, how long a coat lasts (or a coat of so\n  many blows instead), how hard a blessed blow wounds a zombie, how strong\n  the holy touch on haunts is, its sounds and the HUD flask", '"coatSeconds": 45'),
    'votive':       ('tp_votive.json', "price, stock, when it's sold, how long it burns, the ward's size, how\n  fast the undead burn, whether they turn back, and the light", '"light": 0'),
    'bait':         ('tp_bait.json', "price, stock, when it's sold, how far the smell reaches, how long\n  they eat, which creatures come, whether they look up while eating,\n  how long an untouched bait keeps calling, whether they walk back\n  afterwards, and how long they stay heads-down after it's gone", '"smellRadius": 60'),
    'treasurenotes': ('tp_treasurenotes.json', "whether notes are sold in the shop and put in the levels, and the\n  shop prices", '"priceScale": 50'),
    'mapfragments': ('tp_mapfragments.json', "for each of a mission's two pages: the price, whether it is sold in\n  the shop and whether its scrap is put in the level", '"shopPagePrice": 150'),
    'routes':       ('tp_routes.json', "whether the floor-level crawlspaces can be opened and whether the\n  caches get the extra gold and tools", '"floorShortcuts": false'),
    'nightsky':     ('tp_nightsky.json', "which sky each mission gets, the skies themselves (colours,\n  moon, clouds, stars, how they change, lightning), and each of those\n  on or off", '"clouds": false'),
    'ambientfx':    ('tp_ambientfx.json', "the smoke, the sparks and the mist each on or off, how thick the\n  smoke and the mist are, and which missions get mist", '"sparks": false'),
    'itemlooks':    ('tp_itemlooks.json', "whether the Rope Arrow has its coil of rope", '"ropeArrow": false'),
    'weaponwheel':  ('tp_weaponwheel.json', "whether it's on (off: the game's own wheels), the keys, how you pick\n  items (cursor or mouse-look), the dead zone, spin speed, colours, the\n  smaller text and the 'works on' icons", '"worksOnIcons": false'),
}

BODY = {
'shoprows': ("", """WHAT IT DOES
  The shop's rows are shorter, so more of the wares and of your gear fit
  on the screen at once: Normal (the game's), Compact (the default, about
  11 rows) or Dense (about 13 rows, in a smaller size)."""),
'shopsort': ("", """WHAT IT DOES
  The shop's lists are sorted by type: arrows, bombs and thrown tools,
  potions, tools, maps and notes, everything else. Within a type, by price
  (cheapest first) or in the order the campaign first offers each item. A
  Black Market offer stays next to the item it copies.

  - The types' order can be changed on the settings page: each type has a
    row, and Left or Right moves it up or down.
  - Other mods' items (Taffer's Tools, Maps and Notes) take the places
    their mods give them.
  - Off: the shop keeps the game's own order.
  - Items that should come first in their type can be named in
    tfengine.txt in the Saved Games folder, e.g.
    tftweaks.shopFirst=GasArrow,FireArr"""),
'lightgem': ("", """WHAT IT DOES
  The light gem has 32 steps instead of 16, so it moves more smoothly and
  shows smaller changes in how visible you are. More of the new steps
  sit where guards' sight changes: in the game the gem's middle steps are
  fine, but the brightest few cover a wide range. Each step is as bright
  as the game's gem at the same light level, so it reads as it always has.
  The frames are made from the remaster's own gem, with its red, yellow
  and dark side light kept to the same levels as before: the plugin makes
  them on your PC the first time the game starts (and again if the
  remaster's gem changes), into tftweaks.kpf.

  - Below the game's "low light" level the gem stays at its darkest, as
    before: guards farther than a few feet away can't see you there.
  - The Smoke Bomb and anything else that changes the gem still works.
  - Needs the remaster's own look (THIEFEE in Extras > Mods, on unless you
    switched it off); without it the game's classic gem is kept."""),
'doorresume': ("DoorsCarryOn", """WHAT IT DOES
  A door that bumps into you stops where it is, and in the game it stays
  there until someone uses it again. With this tweak it opens the rest of
  the way once you've stepped clear.

  - Closing doors can carry on too (off by default: a door shutting behind
    you can give you away).
  - A door that stopped against a guard or a body is left alone.
  - In a co-op game the host's doors decide, and everyone sees them move."""),
'ladders': ("", """WHAT IT DOES
  On a ladder or rope the game moves you the way you look, so you climb
  only as fast as you look up, and not at all while looking straight
  ahead. With this tweak, forward climbs up unless you look clearly down.

  - Looking clearly down, forward climbs down as before; back always
    climbs down.
  - Looking up further than the tweak's own angle (60 degrees) climbs a
    little faster, as in the game."""),
'walkrun': ("WalkByDefault", """WHAT IT DOES
  In the game you run when you hold a movement key, and creep while the
  Creep key is held. With Walk by default on, it's the other way round:
  you creep (the game's quiet walk, at half speed) and holding Creep runs.

  - Options > Controls > Keyboard Bindings has a "Run / walk (toggle)" row
    at the end, under Taffer's Tweaks. Bind a key there to switch between
    walking and running without holding anything. It works with Walk by
    default off too, as a creep toggle.
  - Off by default."""),
'startmovies': ("", """WHAT IT DOES
  The game shows three company logos every time it starts. This skips
  them, and can skip the intro movie before the main menu too: the same as
  starting the game with -skipmovies.

  - Skip the logos (the default), Skip logos and intro, or Play them all.
  - Takes effect the next time the game starts.
  - Main menu sound (on by default): off keeps the main menu and Extras
    quiet."""),
'subtitles': ("", """WHAT IT DOES
  The game puts two things in front of a spoken line: the speaker's name
  (GUARD:, HAMMERITE:) and one to three marks showing how loud the speaker
  is (three when close, one when far off). Each can be switched off here,
  and so can the sounds written into the lines.
  The Subtitle size row makes the lines smaller or bigger, from 50% to
  150%, in missions and in cutscenes.

  - Sound captions: the original missions write sounds into the spoken
    lines, such as (Coughing) or (Humming), so the game's own "Enable
    Closed Captions" switch (Options > Audio) never hides them. With this
    row off, a line that is only a sound isn't shown and the others keep
    their words: "(Muttering) Ahh, it's wet..." becomes "Ahh, it's
    wet...". A whispered line in brackets stays.
  - Background strip: the dark band behind mission subtitles, Off, Faint,
    Normal (the game's) or Solid.
  - Speaker names off also takes the name off cutscene captions
    ("Garrett: I have a simple job..."); a narrator's "And he said:"
    stays.
  - The size in missions needs the remaster's own look (THIEFEE in Extras
    > Mods). With the classic look the subtitles keep the game's size;
    cutscenes still change."""),
'goalnotes': ("", """WHAT IT DOES
  Some objectives only exist on harder difficulties (or only on Normal).
  With this tweak, such an objective says which difficulties it belongs
  to, in the game's own words: "(Hard, Expert)". It shows at the briefing,
  where you can still change the difficulty, and on the pause menu's
  Objectives page.

  - Objectives every difficulty has get no note.
  - On by default."""),
'missionstats': ("MissionStats", """WHAT IT DOES
  The pause menu gets a Stats tab beside Objectives and Map, with the
  mission's numbers so far, the rows the debrief shows when the mission
  ends: time, whether you've been detected, loot collected (of all the
  loot in the mission), pockets picked, locks picked, backstabs,
  knockouts, aerials, damage dealt and taken, healing, kills, innocent
  kills and bodies discovered. PgUp / PgDn and the gamepad's bumpers go
  through the tabs.

  - The Mission stats setting puts the rows on their own tab (the
    default), under the objectives instead, or nowhere.

  - "Detected?" is the game's own record, the one the Ghost achievement
    goes by. Once it says Yes, it usually also says who detected you and
    when: "Yes (guard, 0:04:12)".
  - Loot collected counts what you carry; the second number is all the
    loot in the mission when you started it."""),
'thiefpurse': ("PersistentPurse", """WHAT IT DOES
  In the original game, gold you don't spend in the shop before a mission is
  lost. With this mod it's kept: whatever you leave unspent is put aside
  and added to the money you have in the next mission's shop.

  - Before each shop the fence takes a cut of the loot you brought out of
    the last mission, for turning it into coin: 40% by default (fenceCut
    in the settings, 0 turns it off). Saved gold is coin already, so it's
    never cut. The shop's starting gear has a "Fence's cut" line.
  - The shop's starting gear has a "Saved gold" line showing how much of
    your cash it is.
  - Missions without a shop keep it safe for the next one that has one.
    Before Escape! the shop screen has nothing for sale, so the loot you
    brought out of Return to the Cathedral, less the fence's cut, is added
    to your saved gold there and turns up in the next shop.
  - Works with an existing campaign: saving starts from your next shop."""),
'persistentequip': ("PersistentEquipment", """WHAT IT DOES
  In the original game, the arrows, potions and tools you didn't use in a
  mission are lost. With this mod they're in the next mission's starting
  gear, less the fence's cut, instead of the arrows, potions and tools the
  mission gives you, so you start with what you carried and what you buy.

  - The fence holds your gear between jobs and keeps 40% of it: 36
    broadheads become 22, 3 become 2, and a single item always comes back.
    The shop's starting gear has a "Fence's cut of gear" line. The share is
    fenceCut in the settings (0 keeps everything).
  - Things you picked up during the mission count too.
  - Keys, quest items and loot are never carried over.
  - Escape! starts you with nothing, so your items wait for the mission
    after it, together with whatever you finish Escape! with. Training's
    practice kit isn't carried into Lord Bafford's Manor.
  - With Taffer's Tools: the shop doesn't sell a Glass Eye while you have
    one. If you leave a mission without your eye (a guard took it, or it's
    lying somewhere), it's gone and the shop sells you a new one.
  - You can set a limit on how many of each item carry over (capItems in
    the settings). It's off unless you switch it on.
  - The first mission you play with this mod keeps its own gear, and so
    does the mission after one whose leftovers aren't carried (Lord
    Bafford's Manor, after Training).
  - To keep each mission's own gear as well, with your carried items added
    to it, switch on missionGear in the settings.
  - Restarting a mission gives you back what you started it with.
  - Works with an existing campaign: items carry from the next mission you
    finish with it switched on."""),

'routes': ("ClimbingRoutes", """WHAT IT DOES
  Adds new ways up and across in the missions of the campaign.

  A short wooden beam now sticks out under the edge of some roofs and high
  ledges. Shoot a rope arrow into its underside, climb up, and pull yourself
  onto the beam and over the edge (vine arrows work too). Some ladders lead
  up from alleys, yards and halls and need no tools. Some places a rope
  arrow could always reach, such as wooden rafters, now have something at
  the top.

  Version 1.1 adds high routes. In most missions a rope or ladder now takes
  you up onto rafters, wall tops or a high ledge, and from there you can
  move along at height and come down somewhere else in the level. In
  Assassins one of them runs through a short crawlway in the wall.

  There are also crawlspaces at floor level, behind sliding grates. Each
  links two rooms through a wall, and some lead round a locked door. They
  can be switched off in the settings, which keeps the grates locked.

  Every climb ends at a cache of coins, purses, gold nuggets or the odd gem.
  Since 1.1 the caches from 1.0 also hold 100 to 200 more gold and an
  arrow, potion or other tool (Training's get gold only). Training has no
  rope arrows to find, so every climb there is a ladder.

                                     loot     high     floor
                                     climbs   routes   crawlspaces
    A Keeper's Training                4        1        -
    Lord Bafford's Manor               8        1        1
    Break from Cragscleft Prison       1        1        2
    Down in the Bonehoard              5        1        -
    Assassins                          6        2        1
    Thieves' Guild                     2        -        -
    The Sword                          5        2        -
    The Haunted Cathedral              6        1        2
    The Mage Towers                    7        1        -
    The Lost City                      6        1        -
    Song of the Caverns                6        2        -
    Undercover                         4        1        -
    Return to the Cathedral            5        2        1
    Escape!                            4        -        -
    Strange Bedfellows                 5        1        -
    Into The Maw of Chaos              2        -        -

SPOILER GUIDE
  The mission maps with every route marked on them, and a picture of each
  spot, are in the folder "Climbing Routes guide" in the game folder (the
  one that holds the mods folder), and in the .kpf under guide/. It shows
  where everything is, so leave it until you want it.

HOW IT WAS MADE
  The missions were rebuilt with DromEd from the remaster's own "T1 Fixed"
  versions: the new beams and crawlways are real level geometry, the
  ladders, grates and loot are placed objects, and lighting and AI
  pathfinding were recomputed. Nothing else in the missions was changed.

KNOWN LIMITATIONS
  - The new routes appear when a mission is started. A saved game from
    before you added the mod, or from version 1.0, keeps the mission as it
    was.
  - Switching the extra cache loot off only applies to missions started
    after the change.
  - The mod replaces whole mission files. It must be above "T1 Fixed" in
    the mod list, and it doesn't combine with other mods that replace the
    same missions. If Nightdive update T1 Fixed's missions, this mod's
    copies stay as they were until it is rebuilt.
  - A rope needs room to hang: on the tallest climbs the end of the rope
    hangs a few feet above the floor, so jump to catch it."""),
'itemlooks': ("ItemLooks", """WHAT IT DOES
  In the game the Rope Arrow is the same arrow as a broadhead. With this
  part it carries a coil of rope round its shaft, as Weapon Wheel+ draws
  it: in your hand, in the shop and in flight.

  - It uses the remaster's own arrow model, so it needs the remaster's
    models, which are on unless you have switched them off. Without them
    the Rope Arrow keeps the game's plain arrow.
  - Once it has stuck, the coil stays on the shaft while the rope hangs
    below it.
  - Fan missions keep their own Rope Arrow.
  - A game saved with the coil keeps asking for its model. Before you take
    Taffer's Visuals out, set "ropeArrow": false, then load and save each
    game you want to go on with; in the others the Rope Arrow would have no
    model."""),
'blackmarket': ("BlackMarket", """WHAT IT DOES
  Before each mission a fence slips a few extra items into the shop: 3
  Black Market offers, marked "(Black Market)" with their price compared to
  the normal one. Prices swing from 20% below to 40% above normal, and now
  and then one offer is a half-price "Black Market Deal". The minOffers and
  maxOffers settings change how many (a range, or always the same number).

  - Anything can be offered from the first shop on, and every item is as
    likely as any other: a gas arrow can turn up in Lord Bafford's Manor,
    at a price you may not be able to pay yet.
  - The items come in three tiers: water and moss arrows, breath and
    healing potions, noisemakers and rope arrows (tier 1); flash bombs,
    holy water, fire arrows and mines (tier 2); gas arrows, speed potions
    and gas mines (tier 3). The tierFrom and tierWeights settings can hold
    the better tiers back to later missions or make them rarer, and
    tp_shop.json (Shop Goods) moves an item to another tier.
  - Something the regular shop already sells can be offered too, but only
    cheaper: 50% to 90% of its normal price, in a "(Black Market)" row of
    its own beside the shop's. What you buy there is in your pack as the
    ordinary item once the mission starts. Things you can only have one
    of, like the Glass Eye, are left out. (The discountRegular setting
    switches this off.)
  - Offers are rolled once per campaign and mission: reloading or
    restarting the mission doesn't reroll them. (One exception: if you
    skipped Training, restarting Lord Bafford's Manor rolls new offers
    there.)
  - With Taffer's Tools: offers the new tools (Sleep Darts, Smoke Bombs,
    Vine Arrows and the rest) before they reach the regular shop, and
    cheaper once the shop sells them."""),
'shopgoods': ("ShopGoods", """WHAT IT DOES
  The game's own arrows, potions, bombs and mines get the settings the
  new tools have, in tp_shop.json. For each one you can set:
    price        - the shop price (its description shows the new one)
    priceScale   - a percentage of the price, e.g. 150 for half as much
                   again
    shopStack    - how many each shop has
    shopFrom     - the first mission whose shop sells it; shops before
                   it don't, and every shop from it on does
    name         - shown in the shop, on the HUD and on Weapon Wheel+
    description  - the shop's description
    blackMarket  - its Black Market tier and how many come in an offer
    enabled      - false: never sold, offered or found

  - Anything you don't set is as in the original game: each mission's
    shop keeps its own stock. Lord Bafford's sells only water arrows,
    broadheads and healing potions, for instance.
  - shopStack without shopFrom changes only the shops that already sell
    the item (0 takes it off their shelves). With shopFrom, a shop that
    has none of it gets shopStack of them, or a usual stock.
  - allItems sets enabled, shopFrom, shopStack and priceScale for every
    item at once. An item's own settings win over it.
  - Loading a saved game or starting a mission puts the settings into
    effect. Take a setting out and the item is back to the original.
  - Only the shop's stock changes: the missions' own gear and what you
    carry keep their numbers. A new name shows on them too.

  WHAT THE ITEMS DO
  Some of the game's goods also take settings for what they do. The file
  shows each at the game's own value:
    Fire Arrow, Mine    damage (percent of the game's)
    Sword               damage (percent of the game's)
    Mine, Gas Mine      triggerSize: the area that sets an armed mine off
    Gas Arrow, Gas Mine gasRadius: how far the gas reaches
    Flash Bomb          undeadDamage: how hard the flash burns the undead;
                        screenFlash: how long it whites out your screen
    Healing Potion      heal: hit points per potion
    Moss Arrow          seconds a moss patch lasts (up to 32)
    Noisemaker          reach: how far its racket carries
    Rope Arrow          ropeLength
    Speed Potion        speed, turnSpeed and seconds
    Holy Water          seconds the water arrows stay holy (not in co-op)
    Breath Potion       air: share of a full breath

  - lockpickSpeed sets how fast you pick locks (each pin takes 2 seconds
    in the game). Locks that need their key still need it.
  - While a Speed Potion or Holy Water works, an icon shows in the row
    right of the light gem, beside Taffer's Tools' icons, and flickers
    out over its last seconds (showIcons in the settings).

  - The game's own data is changed only while a setting differs from the
    game's value, and is put back the next time a game is loaded.
  - The gas, Speed Potion, Holy Water and Breath Potion settings work
    through copies of the game's own scripts, made to behave the same.
    Those copies are only used while such a setting is changed.
  - Before taking Taffer's Economy out in the middle of a campaign, set
    these back (or switch this part off) and load your game once."""),

'sleepdarts': ("SleepDarts", """WHAT IT DOES
  A new arrow: a needle dart with a small vial of sleeping draught. Shoot an
  unsuspecting guard and he drops silently, as if blackjacked.

  - It only works on someone who hasn't noticed anything is wrong (at most
    heard a noise). On a guard who is searching or hunting you, the dart
    glances off his armour and breaks; he flinches, but stays awake.
  - It never wounds or kills. Undead and most beasts are immune, just as
    they are to the blackjack.
  - Sold in the regular shop from Break from Cragscleft Prison: 4 per
    mission, {price} gold each. With Black Market they can turn up a mission
    earlier, at Lord Bafford's Manor.

SELECTING IT
  - With Weapon Wheel+: hold Z. Sleep Darts have the bottom slot.
  - Without it: the remaster's own weapon wheel only lists the original
    arrows, so use the next/previous weapon keys to cycle to the darts."""),

'nightsky': ("NightSkies", """WHAT IT DOES
  Most of the original missions show a flat painted sky, and several show
  plain black. Night Skies gives each mission with open sky a night sky of
  its own: a dark gradient, a moon, a layer of cloud drifting past, and stars.

    Bafford                     a full moon; the glow of the city's lamps on
                                the horizon fades through the night
    Cragscleft                  a low moon, sea haze, clouds that gather
    Bonehoard                   a thin crescent fading into a grey-green haze
    Assassins, Thieves' Guild   a waning moon low over the rooftops, heavy
                                cloud that slowly clears
    The Sword                   a clear night, a half moon high up
    Haunted Cathedral, Return   a sickly green-grey overcast, the moon dim
                                behind it, and lightning with distant thunder
    Mage Towers                 a violet night and a pale, cold moon
    Undercover, Bedfellows      a warm glow from the forges on the horizon,
                                growing stronger
    Escape!                     a darker sky, a crescent moon
    Maw of Chaos                a blood-red horizon that burns brighter and a
                                swollen green orb

  The changes happen slowly, over the first hour or so of a mission. The
  lightning lights only the sky, not the streets, so it doesn't make you
  easier to see, and guards don't react to the thunder.

  - It uses the engine's own sky renderer, the one Thief 2 used, which the
    remaster still has but the original missions never switched on.
  - The Lost City and Song of the Caverns keep their own sky.
  - Which mission gets which sky, every sky's colours, moon and clouds, how
    it changes and its lightning can all be changed in the settings.
  - New settings apply to saved games as well, the next time one is loaded.
    Switching it off brings back each mission's own sky.
  - Fan missions are left alone."""),

'ambientfx': ("SmokeAndMist", """WHAT IT DOES
  Every torch and brazier in the original missions trails a thin column of
  smoke, and a few sparks rise out of the flame. A low mist lies over the
  water: the canals, the flooded caves and the sewers.

  - The smoke and sparks go out when you douse a torch.
  - With the game's Remastered Graphics on, the torches already throw
    embers, so the sparks are left out and only the smoke is added.
  - The mist was placed from the missions' own water. In the settings each
    mission can have mist over all its water, only over water under the
    open sky, or none.
  - None of it is light. It doesn't change how well you're hidden, and
    guards don't notice it.
  - How thick the smoke and the mist are can be changed in the settings.
  - New settings apply to saved games as well, the next time one is loaded.
    Switching it off takes the smoke and mist away again.
  - Fan missions are left alone."""),

'ropeupgrades': ("RopeUpgrades", """WHAT IT DOES
  A one-time upgrade for your rope arrows, bought in the shop and kept for
  the rest of the campaign:

    Longer Ropes    600 gold, from Down in the Bonehoard
                    Rope arrows drop 45 ft of rope instead of 30.

  - The upgrade takes effect when the mission starts (a message confirms it).
  - It lengthens the vines Vine Arrows drop too (Taffer's Tools).
  - With Black Market: it can turn up there a couple of missions early."""),

'vinearrows': ("VineArrows", """WHAT IT DOES
  A rope arrow with a coil of tough green vine behind an iron hook. A rope
  arrow only catches in wood and earth; a Vine Arrow also catches in stone,
  tile and metal (walls, floors, beams, gates and grates), and drops a vine
  you climb just like a rope.

  - Shoot it at a stone ceiling, a metal grate or a tiled roof and climb.
    Walk up to the arrow and pick it up to get it back, as with a rope arrow.
  - Ordinary rope arrows are unchanged: they still only catch in wood.
  - A grate or beam over a gap can carry a vine where nothing could hold a
    rope before.
  - Sold in the regular shop from The Lost City: 3 per mission, {price}
    gold each, as late in the campaign as Thief II first sells them. With
    the Black Market mod they can be offered earlier.

SELECTING IT
  - With Weapon Wheel+: hold Z. Vine Arrows sit beside the Rope Arrow.
  - Without it: the remaster's own weapon wheel only lists the original
    arrows, so use the next/previous weapon keys to cycle to them."""),

'smokebombs': ("SmokeBombs", """WHAT IT DOES
  A clay pot you throw like a flash bomb. It rolls to a stop and bursts into
  a thick cloud of smoke, about 8 ft across and 7 ft high, for 10 seconds.

  - Guards can't see into, out of, or through the cloud.
  - Inside it you're as hidden as in a dark corner (watch the light gem),
    but a guard right next to you can still notice you, and all of them can
    still hear you. It doesn't knock anyone out or blind them.
  - Sold in the regular shop from Down in the Bonehoard: 2 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold X. Smoke Bombs sit beside the Flash Bomb.
  - Without it: the remaster's own wheels don't list Smoke Bombs, so cycle
    to them with the next/previous item keys (Tab, [ or the mouse wheel by
    default). The HUD shows the clay pot when it's selected."""),

'weaponwheel': ("WeaponWheel", """WHAT IT DOES
  Replaces the remaster's three action wheels with look-alikes that can also
  show items added by mods:
    Z  weapons - Taffer's Tools' Sleep Darts, Flare Arrows and Marking Darts
                 join at the bottom, Vine Arrows beside the Rope Arrow
    X  tools   - its Smoke Bombs, Decoy Bells, Meat Bait and Flares sit
                 beside the Flash Bomb, Flash Mines beside the Mine, Grave
                 Dust, Blessed Oil and the Votive Candle beside the Holy
                 Water, the Glass Eye and Scouting Orb beside the Compass,
                 and the Slow-Fall and Invisibility Potions beside the
                 Speed Potion
    V  items   - keys, scrolls, loot and everything else you carry

  Same layout and behaviour as the original: hold the key, point the cursor
  at an item and release the key to select it; Esc cancels. Items you don't
  carry are dimmed and the highlighted one slowly revolves, with its
  description underneath. The wheels open on the keys the Action Wheels
  have in the game's Controls; the keys setting can set others.

  The names, counts and descriptions are a quarter smaller than the game's
  overlay text, and sharp at any resolution. Small icons at the top left of
  a weapon or tool show what it works on: a figure for people, a paw for
  creatures (burricks, spiders, craymen, the Trickster's beasts), a skull
  for the undead. A bright icon means it works on them, a dim one that it
  works on only some of them (the blackjack knocks out burricks but not
  spiders); no icon, not at all. Both can be switched off (see SETTINGS).

KNOWN LIMITATIONS
  - The mouse cursor stays visible while a wheel is open.
  - Keyboard and mouse only; gamepads keep the original wheels.
  - Items unique to one mission show their name only on the items wheel if
    they have no picture yet.
  - The items wheel's names, and every name and description once you change
    the text colours, are drawn at the game's usual text size.
  - Not caused by this mod: on the first mission you load after starting
    the game, scrolling the mouse wheel switches to items (the same happens
    without mods).

FOR MOD AUTHORS
  Other mods can add their own entries. The registry notes at the end of
  sq_scripts/tp_weaponwheel.nut explain how."""),
'treasurenotes': ("TreasureNotes", """WHAT IT DOES
  Adds 37 notes to the campaign. Most point at hidden loot and secret ways:
  guards' complaints, servants' letters, a grave robber's notebook, fences'
  tips. Three point at no loot and give advice instead: a letter the
  Hammerites kept back from a prisoner, a novice's letter home with the
  temple's rules, and a note from Giry. Each is written on its writer's own paper, in pencil, charcoal or
  ink: wrapping paper, a ledger page, the back of a handbill, a scrap from
  a cell. Most also carry a small drawing of the spot or a hand-drawn plan
  of the room, made from the levels themselves, so they show the real
  place. Some notes say plainly where to look; others only hint.

  - About two thirds of the notes are in the missions, on tables, beside
    dead men's camps or pinned to walls. You usually find one before you
    reach the place it describes. They come as folded letters, a sealed
    letter, crumpled paper, scrolls, a pocket notebook, a Keeper's journal
    and the back of an opera playbill.
  - The rest are sold in the shop before the mission ("Tip: ...", 30 to 60
    gold).
  - None of them hints at a secret that Map Fragments already covers.
  - A Keeper's Training and Into the Maw of Chaos have no notes.

KNOWN LIMITATIONS
  - The notes are put in place when a mission starts; a saved game from
    before you added the mod gets them when loaded (one may then lie
    somewhere you've already been).
  - Some treasures only exist on some difficulties (a few rewards change
    with the difficulty, as in the original game); the notes don't say so.
  - Made for the remaster's standard missions (with the bundled "T1 Fixed"
    mod, on by default). With other versions of a mission a note may lie in
    the wrong place, and one whose spot is outside the level is left out."""),
'mapfragments': ("MapFragments", """WHAT IT DOES
  The maps you get before a job often leave whole areas out: "INSIDE ?",
  "LOCATION UNKNOWN", or a basement drawn as an empty box. This mod adds two
  extra map pages to every mission of the campaign, each drawn by someone
  who was there: a rat-catcher, a kitchen girl, a mine foreman, a prisoner,
  a grave robber, a watchman, a glazier, a cook, a scholar, a surveyor. Each
  is on its maker's own paper and in their own hand, with notes, sketches
  and warnings in the margins.

                                first page          second page
    A Keeper's Training         the sparring yard   the first halls
    Lord Bafford's Manor        the street, drains  the cellars
    Break from Cragscleft       the mines           the barracks
    Down in the Bonehoard       the upper vaults    the burrick tunnels
    Assassins                   the streets         the house, inside
    The Thieves' Guild          Reuben's house      Donal's house
    The Sword                   the ground floor    the upper floors
    The Haunted Cathedral       De Perrin Street    the canal side
    The Mage Towers             the gardens         the Water Tower
    The Lost City               up to the market    past the market
    Song of the Caverns         the caves to Giry's the caves from the opera
    Undercover                  the temple gate     the crypts
    Return to the Cathedral     the cathedral yard  the winter passages
    Escape!                     the caves           the house since the trees came
    Strange Bedfellows          the west way in     the great chapel
    Into the Maw of Chaos       down from the door  further down

  Each mission has two pages:
  - The first shows the early part, as an outsider knows it. Your fence
    sells it before the mission ("Map: ...", 200 gold).
  - The second shows a later part, drawn by someone from inside. Its scrap
    lies somewhere in the early part of the level (on a table, a sarcophagus,
    near where you start...). Pick it up.
  Either way the page is added to your map at once (a message says so),
  and the scrap stays in your inventory; use it to read the note on it.
  Training and Escape! have no shop, so both their pages lie in the level.
  With Taffer's Engine 1.8.0 each page goes in at its place among the
  mission's own map pages; without it the first page comes before them and
  the second after.

  The pages are traced from the missions' own floor plans, so they're
  accurate. They don't mark where the loot is, though some of their makers
  noticed things worth a second look.

  Once you own the page, opening the map while you stand somewhere it draws
  shows that page with the part you're in lit up, as the mission's own maps
  do. Anywhere else, the mission's own map opens as usual.

KNOWN LIMITATIONS
  - The scrap is placed when a mission starts; a saved game from before you
    added the mod gets it when loaded (it may then be somewhere you've
    already been).
  - Made for the remaster's standard missions (with the bundled "T1 Fixed"
    mod, on by default). With other versions of a mission the page can be
    off, and a scrap whose spot is outside the level is left out."""),
'musicbox': ("MusicBoxes", """WHAT IT DOES
  Eleven antique music boxes now stand in the grand houses of the city:
  Lord Bafford's manor, Ramirez's house, Constantine's mansion, the Thieves'
  Guild, the Mage Towers, the opera house, and one abandoned house in the
  Old Quarter. They stand well apart, so you hear one at a time. Use one (frob it): the lid swings open, the pinned cylinder
  turns and it plays its tune, slowing as the spring runs down, then the lid
  closes again. Use it again while it plays to stop it. Some of the boxes
  are already playing when you arrive.

  - Every box has its own tune: old public-domain pieces (Brahms, Beethoven,
    Bach, Satie, Pachelbel, Bizet, Offenbach and traditional songs),
    arranged for a worn old comb that is a little out of tune.
  - They're only for atmosphere: guards don't react to the music, and the
    boxes can't be picked up.
  - The boxes are put in place when a mission starts, so start (or restart)
    a mission to see them. A saved game keeps whatever it already had.

SETTINGS
  config/tp_musicbox.json inside the mod lists every box (mission, spot,
  tune, already playing or not) and the lid and cylinder speeds. To change
  them, open the .kpf with a zip tool (7-Zip etc.), copy that file to
    %USERPROFILE%\\Saved Games\\Nightdive Studios\\Thief Remastered\\
  and edit the copy. For example, "enabled": false removes a box, "tune" picks
  another of the tunes listed in the file, and a copy holding only
    { "settings": { "enabled": false } }
  places no boxes at all. A copy that only has a "settings" or "tunes"
  part changes just those; a "boxes" list replaces the mod's whole list. A box with nothing under it, or closer than
  "minSpacing" feet to a box placed before it, is left out. Mistakes are
  reported in darkscript.log and skipped.

KNOWN LIMITATIONS
  - The spots are for the remaster's standard missions (with the bundled
    "T1 Fixed" mod, which is on by default). With other versions of a
    mission a box can end up out of place; one whose spot is outside the
    level is left out.
  - A box keeps playing while you're far away, like any other sound in the
    world; you just can't hear it from there."""),
'flarearrows': ("FlareArrows", """WHAT IT DOES
  A new arrow tipped with a magnesium flare. It ignites where it lands and
  burns bright white for ten seconds, lighting up the area around it,
  including you if you stand in its light (watch the light gem). Then it
  goes out.

  - Hit a creature and the flare sticks in it and burns there, so a guard
    carrying one stays lit up wherever he goes.
  - The undead burn in its light. Any zombie, haunt or apparition that stays
    in the light for the whole ten seconds is destroyed when the flare goes
    out, and zombies killed this way don't get back up.
  - Sold in the regular shop from Down in the Bonehoard: 3 per mission, {price}
    gold each. With the Black Market mod it can be offered earlier.

SELECTING IT
  - With Weapon Wheel+: hold Z. The weapons wheel makes room for it at the
    bottom, next to the Sleep Dart if you have that mod too.
  - Without it: the remaster's own wheel only lists the original arrows, so
    cycle to it with the next/previous weapon keys."""),
'decoybell': ("DecoyBell", """WHAT IT DOES
  A palm-sized brass ball, like a sleigh bell, with a little clockwork
  striker inside. Throw it like a flash bomb and it rolls a long way (about
  40 ft on a flat floor) without a sound a guard would notice. When it lands,
  "Decoy Bell: Ring" goes into your hand. Once the bell has come to rest, use
  that and the clockwork rings it for a few seconds, and guards who hear it
  come to investigate the spot, just as they do for a Noisemaker arrow.

  - Roll it down a corridor or across a courtyard, then wait for the moment
    you want the guards to move. Use the Ring while it still rolls and it
    rings as soon as it stops.
  - Guards hear it about 40 ft away and more down an open street; walls and
    doors cut that down (lureReach in the settings).
  - You hear it land with a thud, rumble and rattle as it rolls, and knock
    when it hits something. The guards hear none of that, only the ring.
  - Single use: once it has rung it's spent, and can't be picked up again.
    Until then you can pick it up and throw it again. With several bells
    out, the Ring rings the one you threw last.
  - One ring per bell by default (rings in the settings). ringOnStop makes
    it ring by itself as soon as it stops, as it used to.
  - Sold in the regular shop from Cragscleft Prison: 3 per mission, {price} gold
    each. With the Black Market mod it can be offered earlier.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Flash Bomb and Smoke Bomb.
  - Without it: the remaster's own wheels don't list it, so cycle to it with
    the next/previous item keys (Tab, [ or the mouse wheel by default)."""),
'markingdarts': ("MarkingDarts", """WHAT IT DOES
  A blunt dart tipped with a ball of purple phosphor wax. Hit a guard (or
  any creature) and for three minutes a glowing ring shows where he is,
  even through walls, coloured by how alert he is: pale blue calm, yellow
  uneasy, orange searching, red hunting, grey once he's down.

  - The ring is solid while you have a clear view of him and dashed when
    something is in between, so you know when he could see you too.
  - It's bigger and brighter when he's near, smaller and fainter far off.
  - It pulses once when he grows more alert.
  - Over its last 30 seconds the mark slowly fades, so you can see it
    running out.
  - When he's out of view, an arrow at the edge of the screen points his
    way (arrows for guards in the same direction stack up).
  - Optional (settings file): his distance in feet under the marker, and a
    range beyond which marks fade out.

  - He feels the sting and becomes briefly suspicious: he looks round, but
    doesn't search.
  - The dart itself lands without a sound guards would notice.
  - Marks are kept in your saved games.
  - Sold in the regular shop from Lord Bafford's Manor: 5 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold Z. It sits at the bottom of the weapons wheel.
  - Without it: cycle to it with the next/previous weapon keys."""),
'glasseye': ("GlassEye", """WHAT IT DOES
  A copper-cased scrying eye with a glass lens. Throw it (like a flash bomb)
  round a corner or into a room. It lands without a sound guards notice.
  While it's out, "Glass Eye: Look" is in your inventory: use it to see what
  the eye sees. Use it again, or move, and your view comes back. Walk over
  and pick the eye up when you're done.

  - Guards can find it. They notice it with their own eyes, the way they
    notice you: a guard who sees it lying in some light walks over, picks it
    up and hangs it on his belt. Left in shadow, it goes unseen. He gives
    a puzzled "Huh?" when he spots it. Drunk guards never notice it.
  - Look still works while he has it: you see what's in front of him as he
    walks his rounds. Pick his pocket, or knock him out and take it, to get
    it back. If he's knocked out or killed, the eye stays on his belt and
    Look shows the view from beside him.
  - If he already carries a key or purse, the eye hangs on his belt beside
    it; each is picked separately.
  - Sold in the regular shop from Down in the Bonehoard: {price} gold. With
    Taffer's Economy an eye you still have at the end of a mission is kept
    for the next one, and the shop doesn't sell another while you have it.

SELECTING IT
  - With Weapon Wheel+: hold X. The eye and its Look sit beside the
    Compass.
  - Without it: cycle to it with the next/previous item keys."""),
'levelfinds': ("FoundInTheLevels", """WHAT IT DOES
  Some of the tools turn up in the missions: a few Sleep Darts in a
  footlocker, a Slow-Fall Potion on the floor beside a candlestick. Two
  finds per mission on average (one to three, now and then none), from
  Lord Bafford's Manor on.

  - Only tools that are switched on are found.
  - Finds go into chests, footlockers, cabinets and money boxes, mostly
    ones that already hold something, or lie on the floor beside loot
    that's lying about (about 4 in 10; the looseShare setting changes
    that). The two missions without chests have all theirs beside loot.
  - A find lying on the floor stays put until you pick it up: a smoke
    bomb won't burst and a bell won't ring just from being left there.
  - They're chosen when a mission starts. Loading a saved game keeps them;
    restarting the mission chooses again.
  - The game's own arrows, potions, bombs and mines can be found too, if
    you give them a weight in the settings (they have none to start
    with). They only go in chests.
  - Each item can have a first mission of its own ("from" in its
    settings), so a tool the shop sells late can be kept out of the early
    missions' finds as well."""),
'slowfall': ("SlowFall", """WHAT IT DOES
  A flask of pale, cloudy draught with a grey feather tied at the neck. It
  works as Thief II's does. Drink it (use it from your inventory) and for 5
  seconds gravity is halved and you walk and run at half speed. Drunk in
  mid-fall, it halves the speed you're already falling at. A long drop
  can still hurt, only less.

  - A small feather beside the light gem shows while it works. Over the
    last 2 seconds it flickers and fades.
  - Drinking another while one is working starts the 5 seconds again.
  - Everything about it is in its settings file: how long it lasts, the
    gravity, how much a fall is checked, your walking speed, and a limit
    on how fast you can fall (with "seconds": 30, "moveSpeed": 1 and
    "maxFallSpeed": 8 you float for half a minute and no fall hurts).
  - Sold in the regular shop from Lord Bafford's Manor: 2 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Speed Potion.
  - Without it: cycle to it with the next/previous item keys."""),
'flares': ("Flares", """WHAT IT DOES
  A short red flare, as in Thief II. Use one from your inventory and it
  lights in your hand: the room round you is lit red-orange, and so are
  you, so the light gem shows it. Use the burning flare and you throw it; it lights
  wherever it lands, with sparks and a hiss, until it burns out.

  - A flare burns for 20 seconds from when you light it, in your hand or
    thrown. It dims over its last moments and goes out.
  - A thrown flare can be picked up again while it burns.
  - Guards see you by its light just as they would by a torch's.
  - Sold in the regular shop from Lord Bafford's Manor: 4 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Flash Bomb. While you
    hold a burning one, that slot picks it, ready to throw.
  - Without it: cycle to it with the next/previous item keys."""),
'flashmines': ("FlashMines", """WHAT IT DOES
  A squat brass mine with a frosted glass dome over a charge of flash
  powder, as in Thief II. Throw it like the game's own mine. Once it has
  come to rest it ticks while it arms (2 seconds); after that, anyone who
  comes within about 4 feet of it sets it off. It goes up as a Flash Bomb,
  blinding everyone looking at it.

  - It goes off for you too, the same as the game's mines, but only once
    you've stepped clear of it after it armed. A mine that lands at your
    feet waits for you to walk away.
  - Once armed it can't be picked up again.
  - Guards, beasts and the undead all set it off.
  - Sold in the regular shop from Undercover: 2 per mission, {price} gold
    each. Thief II never sells them (you only find them in its last
    missions), so they come late here too. With the Black Market mod they
    can be offered earlier.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Mine.
  - Without it: cycle to it with the next/previous item keys."""),
'invisibility': ("Invisibility", """WHAT IT DOES
  A slim vial of a draught so clear you can hardly see it, as in Thief II.
  Drink it (use it from your inventory) and for 10 seconds no one can see
  you, however bright the light. The light gem goes dark.

  - They can still hear you, and a guard who walks into you knows you're
    there. A guard who is already hunting you keeps searching.
  - A small eye beside the light gem shows while it works. Over the last
    3 seconds it flickers and fades.
  - Drinking another while one is working starts the 10 seconds again.
  - Sold in the regular shop from Lord Bafford's Manor: 1 per mission,
    {price} gold.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Slow-Fall Potion.
  - Without it: cycle to it with the next/previous item keys."""),
'scoutorb': ("ScoutingOrb", """WHAT IT DOES
  A ball of smoky violet glass in a brass cage, as in Thief II. Use it and
  you throw it, and your view goes with it: you see from the orb as it
  flies and rolls, and from just above it once it stops. The view is
  framed by the orb's frosted glass.

  - Move, or press use again, and your view comes back.
  - The orb stays where it landed. Walk over and pick it up to use it
    again.
  - Guards pay it no mind, and it lands without a sound they notice.
  - Sold in the regular shop from Cragscleft Prison: 2 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Glass Eye.
  - Without it: cycle to it with the next/previous item keys."""),
'gravedust': ("GraveDust", """WHAT IT DOES
  Dust swept from a crypt floor, in a small leather pouch. Use it and for
  a minute the undead take you for one of their own: zombies, haunts and
  the rest walk past you, and one already fighting you stops.

  - Hurt one while it works and that one knows you again. The others
    don't.
  - Undead that rise or wake while it works are covered too.
  - A small skull by the light gem shows while it works and fades over
    its last seconds. Using another starts the minute again.
  - It does nothing to people or beasts.
  - Sold in the regular shop from Cragscleft Prison: 2 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Holy Water.
  - Without it: cycle to it with the next/previous item keys."""),
'blessedoil': ("BlessedOil", """WHAT IT DOES
  A flask of oil blessed by the Hammerites, for a blade. Use it to coat
  your sword, and for thirty seconds every blow it lands on the undead is
  blessed. A zombie struck by a blessed blow can't rise again: it still
  has to be cut down with the sword, but then it falls and stays down.
  Haunts take the holy touch and go down quicker.

  - A small flask by the light gem counts the seconds left.
  - Another flask adds thirty seconds, up to a minute. A flask is refused
    when the coat already holds a minute, and when you have no sword.
  - The settings file can make it a coat of five blows instead.
  - Sold in the regular shop from Cragscleft Prison: 3 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Holy Water.
  - Without it: cycle to it with the next/previous item keys."""),
'votive': ("VotiveCandle", """WHAT IT DOES
  A short church candle in a brass cup, blessed for a vigil. Use it to set
  it down lit on the floor in front of you. For a minute the undead keep
  away from it: one that comes within about 8 feet burns, as in a flare's
  light, and turns and walks off until it's clear of the candle.

  - It holds a doorway or a corridor. An undead that keeps coming back
    keeps burning, and in the end burns away for good.
  - Its small warm light shows you, and the light gem, to anyone nearby.
  - Once lit it can't be picked up again. It goes out after a minute.
  - Sold in the regular shop from Cragscleft Prison: 2 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Holy Water.
  - Without it: cycle to it with the next/previous item keys."""),
'bait': ("MeatBait", """WHAT IT DOES
  A haunch of venison gone high. Throw it. Once it lies still, burricks,
  spiders and the Trickster's beasts within about 40 feet that aren't
  already searching for you go to it and eat. While they eat they don't
  look up, though they can still hear you. After a while it's gone. They
  forget whatever they heard while eating and walk back to where they
  were when they caught the smell, and they don't look up for the first
  few seconds of the walk.

  - People and the undead pay it no mind. Craymen don't come to it.
  - It lands without a sound.
  - You can pick it up again until something starts eating it.
  - Sold in the regular shop from Down in the Bonehoard: 3 per mission,
    {price} gold each.

SELECTING IT
  - With Weapon Wheel+: hold X. It sits beside the Decoy Bell.
  - Without it: cycle to it with the next/previous item keys."""),
}



# Ways to play: named sets of settings, shown in the pack's README before SETTINGS. Each is
# (name, description, {settings file: its "settings"}). Every setting is checked against the
# mod's own settings file when the READMEs are made, so a playthrough can't name one that isn't
# there.
WAYS = {
    'tpeconomy': [
        ("The fence's way (the default: nothing to change)",
         "Unspent gold carries over in full. The fence keeps 40% of the loot you "
         "bring out and of each item you have left. Each mission's own arrows, potions and tools are "
         "taken out, so you start with what you kept and what you buy (the first "
         "mission you play with the mod, and the one after Training, keep theirs).",
         {}),
        ("Easy pickings",
         "The fence takes nothing, and the mission's own gear is added to what you "
         "carry.",
         {'tp_purse.json': {"fenceCut": 0},
          'tp_equipment.json': {"fenceCut": 0, "missionGear": True}}),
        ("Lean years",
         "The fence keeps half. Only a few of each item carry over (the itemCaps "
         "list). The Black Market's better tiers come later, and tier 3 is six "
         "times rarer than tier 1.",
         {'tp_purse.json': {"fenceCut": 50},
          'tp_equipment.json': {"fenceCut": 50, "capItems": True},
          'tp_blackmarket.json': {"tierFrom": ["Bafford", "Bonehoard", "Thieves' Guild"],
                                  "tierWeights": [6, 3, 1]}}),
        ("The old rules, with a black market",
         "Unspent gold and leftover gear are lost after each mission, as in the "
         "original game, and the fence takes no cut. The Black Market still turns up.",
         {'tp_purse.json': {"enabled": False},
          'tp_equipment.json': {"enabled": False}}),
        ("The smuggler's market",
         "The regular shop sells none of the game's own goods. The Black Market "
         "comes every mission with five to seven offers, at anywhere from 70% to "
         "160% of the usual price, and broadheads are among what it can offer.",
         {'tp_shop.json': {"allItems": {"shopFrom": 99},
                           "items": {"Broadhead": {"blackMarket": {"tier": 1, "min": 5, "max": 10}}}},
          'tp_blackmarket.json': {"minOffers": 5, "maxOffers": 7,
                                  "priceMinPercent": 70, "priceMaxPercent": 160}}),
        ("Living off the land",
         "None of the game's own goods are sold, and the Black Market never comes. "
         "Each mission starts with its own arrows and potions plus everything you "
         "brought out of the last one, and the fence keeps none of it. With "
         "Taffer's Tools the tools are still sold.",
         {'tp_shop.json': {"allItems": {"shopFrom": 99}},
          'tp_blackmarket.json': {"enabled": False},
          'tp_equipment.json': {"fenceCut": 0, "missionGear": True}}),
        ("Hard steel",
         "Fire arrows and mines do two thirds of their damage, gas clouds reach "
         "half as far, healing potions give back 3 hit points instead of 4, and "
         "the game's own goods cost a quarter more.",
         {'tp_shop.json': {"allItems": {"priceScale": 125},
                           "items": {"FireArr": {"damage": 67}, "Mine": {"damage": 67},
                                     "GasArrow": {"gasRadius": 3.25}, "GasMine": {"gasRadius": 3.25},
                                     "HealingPotion": {"heal": 3}}}}),
        ("The master's arsenal",
         "Fire arrows and mines do half as much damage again, gas clouds reach 10 "
         "feet, healing potions give back 6 hit points, speed potions last 15 "
         "seconds and holy water a minute (in co-op it keeps the game's 30 "
         "seconds), locks pick twice as fast, and the game's own goods cost a "
         "quarter less.",
         {'tp_shop.json': {"allItems": {"priceScale": 75}, "lockpickSpeed": 200,
                           "items": {"FireArr": {"damage": 150}, "Mine": {"damage": 150},
                                     "GasArrow": {"gasRadius": 10}, "GasMine": {"gasRadius": 10},
                                     "HealingPotion": {"heal": 6}, "SpeedPotion": {"seconds": 15},
                                     "HolyH2O": {"seconds": 60}}}}),
        ("A gentleman's trade",
         "Broadheads, fire arrows and mines are never sold, and the sword does half "
         "its damage. Gas arrows cost 350 and moss arrows 75. Any the missions "
         "leave lying about can still be picked up.",
         {'tp_shop.json': {"items": {"Broadhead": {"enabled": False}, "FireArr": {"enabled": False},
                                     "Mine": {"enabled": False}, "Sword": {"damage": 50},
                                     "GasArrow": {"price": 350}, "EarthArrow": {"price": 75}}}}),
        ("Clean hands",
         "Priced for Expert, where you may not kill people. Anything that knocks "
         "a guard out or destroys the undead costs far more and is scarce; the "
         "rest keeps its usual price. Gas arrows cost 800 and gas mines 700. "
         "Flashbombs cost 450 and flash mines 400, since a blinded guard is easy "
         "to blackjack, and sleep darts 400. Fire arrows cost 600, mines 500 and "
         "broadheads 50. Holy water costs 450, and flare arrows and blessed oil "
         "400 each. The Votive Candle comes down to 150, the noisemaker to 175 "
         "and moss arrows to 100. A shop that sells them has one of each at "
         "most, except two sleep darts, holy waters, flare arrows and flasks of "
         "oil, and eight broadheads. The Black Market offers them less often. "
         "The tools' prices need Taffer's Tools.",
         {'tp_shop.json': {"items": {
              "Broadhead": {"price": 50, "shopStack": 8},
              "FireArr": {"price": 600, "shopStack": 1, "blackMarket": {"tier": 3, "min": 1, "max": 1}},
              "Mine": {"price": 500, "shopStack": 1, "blackMarket": {"tier": 3, "min": 1, "max": 1}},
              "GasArrow": {"price": 800, "shopStack": 1, "blackMarket": {"tier": 3, "min": 1, "max": 1}},
              "GasMine": {"price": 700, "shopStack": 1, "blackMarket": {"tier": 3, "min": 1, "max": 1}},
              "Flashbomb": {"price": 450, "shopStack": 1, "blackMarket": {"tier": 3, "min": 1, "max": 1}},
              "HolyH2O": {"price": 450, "shopStack": 2, "blackMarket": {"tier": 2, "min": 1, "max": 1}},
              "Noise": {"price": 175},
              "EarthArrow": {"price": 100}}},
          'tp_tools.json': {"tools": {
              "TP_SleepDart": {"price": 400, "shopStack": 2, "blackMarket": {"tier": 2, "min": 1, "max": 2}},
              "TP_FlashMine": {"price": 400, "shopStack": 1, "blackMarket": {"tier": 3, "min": 1, "max": 1}},
              "TP_FlareArrow": {"price": 400, "shopStack": 2, "blackMarket": {"tier": 2, "min": 1, "max": 1}},
              "TP_BlessedOil": {"price": 400, "shopStack": 2, "blackMarket": {"tier": 2, "min": 1, "max": 1}},
              "TP_Votive": {"price": 150}}},
          'tp_blackmarket.json': {"tierWeights": [6, 3, 1]}}),
        ("Rope from the start",
         "Every shop sells rope arrows from Lord Bafford's Manor on, four at a "
         "time. Lord Bafford's and Cragscleft's shops sell none in the original game.",
         {'tp_shop.json': {"items": {"RopeArrow": {"shopFrom": "Bafford", "shopStack": 4}}}}),
    ],
    'tptools': [
        ("Every tool (the default: nothing to change)",
         "Each tool reaches the regular shop at its own point in the campaign, and "
         "a couple turn up in each mission.",
         {}),
        ("Thief II's tools",
         "Only the six tools that come from Thief II: Vine Arrows, Slow-Fall "
         "Potion, Flares, Flash Mines, Invisibility Potion and Scouting Orb.",
         {'tp_tools.json': {"allTools": {"enabled": False},
                            "tools": {"TP_VineArrow": {"enabled": True}, "TP_SlowFall": {"enabled": True},
                                      "TP_Flare": {"enabled": True}, "TP_FlashMine": {"enabled": True},
                                      "TP_InvisPotion": {"enabled": True}, "TP_ScoutOrb": {"enabled": True}}}}),
        ("The ghost's kit",
         "Only the tools that keep you out of sight or show you where the guards "
         "are: Sleep Darts, Smoke Bombs, the Decoy Bell, Flash Mines, the "
         "Invisibility Potion, Marking Darts, the Glass Eye and the Scouting Orb.",
         {'tp_tools.json': {"allTools": {"enabled": False},
                            "tools": {"TP_SleepDart": {"enabled": True}, "TP_SmokeBomb": {"enabled": True},
                                      "TP_DecoyBell": {"enabled": True}, "TP_FlashMine": {"enabled": True},
                                      "TP_InvisPotion": {"enabled": True}, "TP_MarkDart": {"enabled": True},
                                      "TP_GlassEye": {"enabled": True}, "TP_ScoutOrb": {"enabled": True}}}}),
        ("Beasts and the dead",
         "Only the tools for what isn't human: Grave Dust, Blessed Oil, the Votive "
         "Candle and Flare Arrows against the undead, and Meat Bait for burricks "
         "and spiders.",
         {'tp_tools.json': {"allTools": {"enabled": False},
                            "tools": {"TP_GraveDust": {"enabled": True}, "TP_BlessedOil": {"enabled": True},
                                      "TP_Votive": {"enabled": True}, "TP_FlareArrow": {"enabled": True},
                                      "TP_Bait": {"enabled": True}}}}),
        ("Scavenger",
         "No tool is sold in the regular shop. You find them in the missions, about "
         "twice as often as usual (the Glass Eye only while you don't have one). "
         "With Taffer's Economy the Black Market can still offer them, at its own "
         "prices.",
         {'tp_tools.json': {"allTools": {"shopFrom": 99}},
          'tp_levelfinds.json': {"perMission": 4, "maxPerMission": 5}}),
        ("Everything at once",
         "Every tool is in the regular shop from Lord Bafford's Manor on.",
         {'tp_tools.json': {"allTools": {"shopFrom": "Bafford"}}}),
        ("Dear and scarce",
         "Every tool costs half as much again, each shop has only two of each, "
         "and the Black Market never offers them.",
         {'tp_tools.json': {"allTools": {"priceScale": 150, "shopStack": 2, "blackMarket": {"tier": 0}}}}),
        ("Master-made",
         "The tools work for longer. The Invisibility Potion and Smoke Bombs last "
         "20 seconds, Grave Dust two minutes and Flares 40 seconds, and a marking "
         "dart's mark stays for six minutes. Sleep Darts also knock out guards who "
         "are searching for you. The shop descriptions change to match.",
         {'tp_invisibility.json': {"seconds": 20}, 'tp_smokebombs.json': {"seconds": 20},
          'tp_gravedust.json': {"seconds": 120}, 'tp_flares.json': {"seconds": 40},
          'tp_markingdarts.json': {"markSeconds": 360}, 'tp_sleepdarts.json': {"worksUpToAlert": 2}}),
        ("Rough-made",
         "The tools give out sooner. The Invisibility Potion and Smoke Bombs last "
         "5 seconds, Grave Dust 30 seconds and Flares 10 seconds, and a mark fades "
         "after a minute and a half. Sleep Darts work only on guards who are "
         "completely calm.",
         {'tp_invisibility.json': {"seconds": 5}, 'tp_smokebombs.json': {"seconds": 5},
          'tp_gravedust.json': {"seconds": 30}, 'tp_flares.json': {"seconds": 10},
          'tp_markingdarts.json': {"markSeconds": 90}, 'tp_sleepdarts.json': {"worksUpToAlert": 0}}),
    ],
    'tpmapsnotes': [
        ("Bought or found (the default: nothing to change)",
         "Each mission's first map page is sold in the shop and its second lies in the "
         "level. Of the 37 notes, 11 are sold in the shop and 26 lie in the levels.",
         {}),
        ("Find them yourself",
         "Nothing is sold. Both map pages of each mission are in the level, along with "
         "26 of the notes; the 11 the shop would sell aren't anywhere.",
         {'tp_mapfragments.json': {"shopPageInShop": False, "shopPageInLevel": True},
          'tp_treasurenotes.json': {"sellInShop": False}}),
        ("Shop only",
         "Nothing is left in the levels. Both map pages of each mission can be bought, "
         "along with 11 of the notes; the 26 that lie in the levels aren't anywhere.",
         {'tp_mapfragments.json': {"foundPageInLevel": False, "foundPageInShop": True},
          'tp_treasurenotes.json': {"placeInLevel": False}}),
    ],
}

WAYS_HEAD = """WAYS TO PLAY
  The settings can make quite different campaigns. For one of these, put
  what's shown into text files with those names in
    %USERPROFILE%\\Saved Games\\Nightdive Studios\\Thief Remastered\\
  (see SETTINGS)."""

TOOLS_SETTINGS = ('enabled', 'shopFrom', 'shopStack', 'price', 'priceScale', 'blackMarket')   # what tp_tools.json takes (tp_common.nut TOOLS_FILE_SETTINGS)


def config_path(pkg, name):
    """The mod's own copy of a settings file of this pack (a part's, or the bundle's own)."""
    bundle = modinfo(pkg, 'bundle.json')
    for d in ([pkg] + (bundle['parts'] if bundle else [])):
        f = os.path.join(SRC, d, 'config', name)
        if os.path.exists(f):
            return f
    raise SystemExit(pkg + ': no settings file called ' + name)


def tool_archs():
    out = set()
    for part in modinfo('tptools', 'bundle.json')['parts']:
        d = os.path.join(SRC, part, 'sq_scripts')
        for f in os.listdir(d) if os.path.isdir(d) else []:
            m = re.search(r'^\s*ARCH\s*=\s*"(\w+)"', open(os.path.join(d, f), encoding='utf-8').read(), re.M)
            if m:
                out.add(m.group(1))
    return out


def check_mission(where, v):
    ok = (isinstance(v, int) and v > 0) or (isinstance(v, str) and build.mission_pos(v) > 0)   # as TPConfig.Mission reads it
    assert ok, where + ': ' + repr(v) + ' is not a mission'


def check_value(where, v, default):
    if isinstance(default, bool) or isinstance(v, bool):
        assert isinstance(v, bool) and isinstance(default, bool), where + ': needs true/false'
    elif isinstance(default, (int, float)):
        assert isinstance(v, (int, float)), where + ': needs a number'
    elif isinstance(default, list):
        assert isinstance(v, list), where + ': needs a list'
    elif isinstance(default, dict):
        assert isinstance(v, dict), where + ': needs a table'
    if isinstance(default, str) and 'From' in where.rsplit(' ', 1)[-1]:
        check_mission(where, v)
    elif isinstance(default, str):
        assert isinstance(v, (str, int)), where + ': needs text'


def check_ways(pkg):
    archs = None
    for name, _, files in WAYS[pkg]:
        for fname, settings in files.items():
            where = pkg + ' "' + name + '" ' + fname
            if fname == 'tp_tools.json':                # Taffer's Tools' file (other packs' ways may use it too)
                archs = archs or tool_archs()
                for k, v in settings.get('allTools', {}).items():
                    assert k in TOOLS_SETTINGS, where + ': allTools has no ' + k
                for arch, t in settings.get('tools', {}).items():
                    assert arch in archs, where + ': no tool ' + arch
                    for k in t:
                        assert k in TOOLS_SETTINGS, where + ': ' + arch + ' has no ' + k
                for t in [settings.get('allTools', {})] + list(settings.get('tools', {}).values()):
                    if 'shopFrom' in t:
                        check_mission(where + ' shopFrom', t['shopFrom'])
                    if 'enabled' in t:
                        assert isinstance(t['enabled'], bool), where + ': enabled needs true/false'
                assert set(settings) <= {'allTools', 'tools'}, where
                continue
            mine = json.load(open(config_path(pkg, fname), encoding='utf-8'))['settings']
            for k, v in settings.items():
                assert k in mine, where + ': no setting ' + k
                check_value(where + ' ' + k, v, mine[k])
                if k == 'tierFrom':
                    for m in v:
                        check_mission(where + ' tierFrom', m)


def fmt_json(v, ind, width=74):
    """JSON as the READMEs write it ({ "settings": { "enabled": false } }), split over lines,
    two spaces deeper each level, when it doesn't fit."""
    def one(x):
        if isinstance(x, dict):
            return "{ " + ", ".join(json.dumps(k) + ": " + one(y) for k, y in x.items()) + " }" if x else "{}"
        return json.dumps(x, ensure_ascii=False)
    if len(one(v)) + ind <= width or not isinstance(v, dict):
        return one(v)
    pad = " " * (ind + 2)
    items = [pad + json.dumps(k) + ": " + fmt_json(x, ind + 2, width) for k, x in v.items()]
    return "{\n" + ",\n".join(items) + "\n" + " " * ind + "}"


def ways_text(pkg):
    check_ways(pkg)
    out = [WAYS_HEAD]
    for name, desc, files in WAYS[pkg]:
        out += ["", "  " + name]
        out += textwrap.wrap(desc, 74, initial_indent="    ", subsequent_indent="    ")
        for fname, settings in files.items():
            out += ["      " + fname, "        " + fmt_json({"settings": settings}, 8)]
    return "\n".join(out)


KPF_NAMES = json.load(open(os.path.join(SRC, 'kpf_names.json'), encoding='utf-8'))['names']


def modinfo(folder, name='modinfo.json'):
    f = os.path.join(SRC, folder, name)
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None


def fill(part, body):
    """Put the part's settings (e.g. {price}) into its README text, so the two can't drift."""
    if '{' not in body or part not in CONFIG:
        return body
    cfg = os.path.join(SRC, part, 'config', CONFIG[part][0])
    settings = json.load(open(cfg, encoding='utf-8'))['settings']
    for k, v in settings.items():
        body = body.replace('{' + k + '}', str(v))
    assert '{price}' not in body, part + ': {price} not in its settings'
    return body


def must_replace(text, old, new, count=-1):
    """text (or each text of a list) with old replaced by new (the first count times); old must be
    there, or the wording this change was written for has changed."""
    if isinstance(text, list):
        assert any(old in x for x in text), 'README text to replace not found: ' + old[:60]
        return [x.replace(old, new, count) for x in text]
    assert old in text, 'README text to replace not found: ' + old[:60]
    return text.replace(old, new, count)


def indent(text, n=2):
    return "\n".join((" " * n + l) if l.strip() else l for l in text.split("\n"))


for pkg in sorted(os.listdir(SRC)):
    info = modinfo(pkg)
    if info is None or pkg.startswith('_'):
        continue
    if not build.released(pkg):
        print(pkg, 'skipped (retired: "release": false)')
        continue
    bundle = modinfo(pkg, 'bundle.json')
    if not bundle and pkg not in BODY:
        print(pkg, 'skipped (its README is written by hand)')
        continue
    title = info['title']
    head = title.upper() + "  " + info['version'] + "\n" + "=" * (len(title) + 2 + len(info['version']))
    parts = [head, ""]
    if bundle:
        tags = []
        parts += [BUNDLE_INTRO[pkg], ""]
        files = []
        for part in bundle['parts']:
            ptitle = modinfo(part, 'part.json')['title']
            tag, body = BODY[part]
            body = fill(part, body)
            if tag: tags.append("[" + tag + "]")   # (a part without a script has no log tag)
            parts += ["-" * 74, ptitle.upper(), "-" * 74, indent(body, 2), ""]
            if part in CONFIG:
                cfg, what, example = CONFIG[part]
                files.append("    " + cfg + " - " + what.replace("\n  ", "\n      "))
        if pkg == 'tptools':
            files.insert(0, "    tp_tools.json - settings for every tool at once, or one by one: whether\n"
                            "      it's switched on, when the shop starts selling it and how many,\n"
                            "      the price (or a percentage of it) and the Black Market's offer\n"
                            "      (these win over the tools' own files)")
        parts += ["-" * 74, ""]
        if pkg in WAYS:
            parts += [ways_text(pkg), ""]
        if pkg == 'tptweaks':                 # its settings are on Taffer's Engine's settings page, not in files
            parts += [TWEAKS_SETTINGS, ""]
        else:
            parts += [BUNDLE_SETTINGS.format(files="\n".join(files)), ""]
        tagtext = ", ".join(tags)
    else:
        tag, body = BODY[pkg]
        body = fill(pkg, body)
        parts += [body, ""]
        tag = tag or ""
        if pkg in CONFIG:
            cfg, what, example = CONFIG[pkg]
            parts += [SETTINGS.format(what=what, cfg=cfg, example=example), ""]
        tagtext = "[" + tag + "]"
    kpf = KPF_NAMES.get(pkg, pkg)
    install = INSTALL.format(pkg=kpf, title=title, upper=kpf.upper())
    foot = must_replace(FOOT, "lines from this mod start with [{tag}].", "lines from this mod start with " + tagtext + ".")
    if pkg == 'tpeconomy':                    # its parts' "off" isn't "not sold" (Shop Goods off = the original goods)
        parts = must_replace(parts, "switches that part off (its items are no longer sold or offered). Or open\n"
                                    "  the .kpf with a zip tool and copy the whole file there to edit.",
                                    "switches that part off (Shop Goods off: the game's own goods are as in\n"
                                    "  the original game). Or open the .kpf with a zip tool and copy the\n"
                                    "  whole file there to edit.")
    if pkg == 'tptweaks':                     # nothing added to the inventory: any time is fine
        assert "\n\n  Best added" in install, 'README text to cut not found'
        install = install.split("\n\n  Best added")[0]
    if pkg == 'tpvisuals':                    # nothing added to the inventory: any time is fine
        assert "\n\n  Best added" in install, 'README text to cut not found'
        install = install.split("\n\n  Best added")[0]
        parts = must_replace(parts, "switches that part off (its items are no longer sold or offered). Or open\n"
                                    "  the .kpf with a zip tool and copy the whole file there to edit. Changes\n"
                                    "  apply the next time a mission or saved game is loaded; mistakes are\n"
                                    "  reported in darkscript.log and skipped.",
                                    "switches that part off. Or open the .kpf with a zip tool and copy the\n"
                                    "  whole file there to edit. Changes apply the next time a mission or saved\n"
                                    "  game is loaded; mistakes are reported in darkscript.log and skipped.")
        foot = must_replace(foot, "campaign. Fan missions should work but haven't been tested.",
                                  "campaign. Fan missions are left as they are.")
    if pkg == 'routes':                       # replaces mission files: campaign only, above T1 Fixed
        install = must_replace(install, "then Apply.\n", "then Apply.\n  It has to be above T1 Fixed in the list of enabled mods.\n", 1)
        assert "\n\n  Best added" in install, 'README text to cut not found'
        install = install.split("\n\n  Best added")[0]
        foot = ("For Thief: The Dark Project Remastered (Nightdive Studios), original\n"
                "campaign. It changes only the campaign's own missions.\n"
                "Problems? The game's script log is\n"
                "  %USERPROFILE%\\Saved Games\\Nightdive Studios\\Thief Remastered\\darkscript.log\n"
                "- lines from this mod start with " + tagtext + ".\n" + DEBUG_TEXT + "\nby Taffer - version {version}")
    parts += [install, "", FAMILY, "", "-" * 74, foot.format(tag=tagtext, version=info['version'])]
    text = "\n".join(parts) + "\n"
    open(os.path.join(SRC, pkg, 'README.txt'), 'w', encoding='utf-8', newline='\r\n').write(text)
    print(pkg, len(text.splitlines()), 'lines')
