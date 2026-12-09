FLARE ARROWS  1.0.0
===================

WHAT IT DOES
  A new arrow tipped with a magnesium flare. It ignites where it lands and
  burns brilliant white for ten seconds, lighting up the whole area - and
  you too, if you stand in its light (watch the light gem). Then it gutters
  out and burns away.

  - Hit a creature and the flare sticks in it and burns there, following it
    around: a guard carrying one is lit up for all to see.
  - The undead burn in its light. Any zombie, haunt or apparition that stays
    in the light for the whole ten seconds is destroyed as the flare goes
    out - zombies finished off this way don't get back up.
  - Sold in the regular shop from Down in the Bonehoard: 3 per mission, 200
    gold each. With the Black Market mod it can be offered earlier.

SELECTING IT
  - With Weapon Wheel+: hold Z - the weapons wheel makes room for it at the
    bottom, next to the Sleep Dart if you have that mod too.
  - Without it: the remaster's own wheel only lists the original arrows, so
    cycle to it with the next/previous weapon keys.

SETTINGS
  config/tp_flarearrows.json inside the mod holds the settings, each one explained:
  price, stock, when they're sold, how long and how bright a flare
  burns, how it treats the undead, its sparks and sounds.
  To change any, create a text file called tp_flarearrows.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "seconds": 15 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy flarearrows.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select FLAREARROWS under Available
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
- lines from this mod start with [FlareArrows].

by Taffer - version 1.0.0
