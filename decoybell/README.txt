DECOY BELL  1.0.0
=================

WHAT IT DOES
  A palm-sized brass ball, like a sleigh bell, with a little clockwork
  striker inside. Throw it like a flash bomb and it rolls a long way - about
  40 ft on a flat floor - without a sound a guard would notice. Once it comes
  to rest, the clockwork rings it for a few seconds, and guards who hear it
  come to investigate the spot, just as they do for a Noisemaker arrow.

  - Roll it down a corridor or across a courtyard to draw guards away from
    where you want to go.
  - You hear a soft knock when it lands or hits something; the guards don't.
  - Single use: once it has rung it's spent, and can't be picked up again.
    (Pick it up before it stops and you can throw it again.)
  - Sold in the regular shop from Cragscleft Prison: 3 per mission, 175 gold
    each. With the Black Market mod it can be offered earlier.

SELECTING IT
  - With Weapon Wheel+: hold X - it sits beside the Flash Bomb and Smoke Bomb.
  - Without it: the remaster's own wheels don't list it, so cycle to it with
    the next/previous item keys (Tab, [ or the mouse wheel by default).

SETTINGS
  config/tp_decoybell.json inside the mod holds the settings, each one explained:
  price, stock, when they're sold, how far and fast it rolls, how long
  it rings, the sound guards are told about and its own sounds.
  To change any, create a text file called tp_decoybell.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "rollDistance": 60 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy decoybell.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select DECOYBELL under Available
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
- lines from this mod start with [DecoyBell].

by Taffer - version 1.0.0
