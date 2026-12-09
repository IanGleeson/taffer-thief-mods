BLACK MARKET  1.1.0
===================

WHAT IT DOES
  Before each mission a fence slips a few extra items into the shop: 2 to 4
  Black Market offers, marked "(Black Market)" with their price compared to
  the normal one. Prices swing from 20% below to 40% above normal, and now
  and then one offer is a half-price "Black Market Deal".

  - Better gear unlocks as the campaign goes on: water and moss arrows,
    breath and healing potions, noisemakers and rope arrows from Lord
    Bafford's Manor; flash bombs, holy water, fire arrows and mines from
    Down in the Bonehoard; gas arrows, speed potions and gas mines from
    Thieves' Guild.
  - Only items the regular shop isn't already selling are offered.
  - Offers are rolled once per campaign and mission: reloading or
    restarting the mission doesn't reroll them. (One exception: if you
    skipped Training, restarting Lord Bafford's Manor rolls new offers
    there.)
  - With the other mods: offers Sleep Darts, Smoke Bombs and the Rope
    Upgrades a few missions before they reach the regular shop. One-time
    upgrades are never offered once you own them, and never in both shops.

SETTINGS
  config/tp_blackmarket.json inside the mod holds the settings, each one explained:
  the number of offers, price range, deal chance, tiers and the items
  on offer.
  To change any, create a text file called tp_blackmarket.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "maxOffers": 6 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy blackmarket.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select BLACKMARKET under Available
     Mods, click Add (it's enabled straight away), then Apply.
  To turn it off, select it there and click Disable (or Remove), then Apply.

  Best added at the start of a campaign or between missions. If you turn it
  off in the middle of a campaign, anything it added may vanish from your
  inventory.

THE FAMILY OF MODS
  Twelve small mods that work alone or together:
    Persistent Purse   - unspent shop gold carries over to the next mission
    Black Market       - extra, randomly rolled shop offers each mission
    Sleep Darts        - a knockout dart for unsuspecting guards
    Rope Upgrades      - longer ropes, and rope arrows that bite into stone
    Smoke Bombs        - a thrown smoke screen
    Weapon Wheel+      - the action wheels, able to show the new items
    Music Boxes        - antique music boxes in the grand houses
    Flare Arrows       - arrows that light up the dark and burn the undead
    Decoy Bell         - a rolling bell that calls guards to where it stops
    Marking Darts      - tag a guard and see where he is, through walls
    Listening Cone     - put it to a wall and hear who's beyond, and where
    Glass Eye          - throw it, then look through it
  Together: the Black Market can offer the new items early, and Weapon
  Wheel+ gives all the new items proper wheel slots.

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [BlackMarket].

by Taffer - version 1.1.0
