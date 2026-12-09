SMOKE BOMBS  1.0.0
==================

WHAT IT DOES
  A clay pot you throw like a flash bomb. It rolls to a stop and bursts into
  a thick cloud of smoke, about 8 ft across and 7 ft high, for 10 seconds.

  - Guards can't see into, out of, or through the cloud.
  - Inside it you're as hidden as in a dark corner (watch the light gem) -
    a guard right next to you can still notice you, and they can all still
    hear you. It hides you; it doesn't disable anyone.
  - Sold in the regular shop from Down in the Bonehoard: 2 per mission,
    175 gold each.

SELECTING IT
  - With Weapon Wheel+: hold X - Smoke Bombs sit beside the Flash Bomb.
  - Without it: the remaster's own wheels don't list Smoke Bombs, so cycle
    to them with the next/previous item keys (Tab, [ or the mouse wheel by
    default) - the HUD shows the clay pot when it's selected.

SETTINGS
  config/tp_smokebombs.json inside the mod holds the settings, each one explained:
  price, stock, when they're sold, the cloud's size and duration, the
  burst sound and the smoke's look.
  To change any, create a text file called tp_smokebombs.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "seconds": 15 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy smokebombs.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select SMOKEBOMBS under Available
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
- lines from this mod start with [SmokeBombs].

by Taffer - version 1.0.0
