MARKING DARTS  1.0.0
====================

WHAT IT DOES
  A dart with a broad pen-nib head dipped in purple phosphor paste. Hit a
  guard (or any creature) and for three minutes you can see where he is -
  a small marker shows him even through walls, coloured by how alert he is:
  pale blue calm, yellow uneasy, orange searching, red hunting. When he's
  out of view, a pointer at the edge of the screen shows which way he is.

  - He feels the sting: a moment's suspicion ("what was that?") - he looks
    round, but doesn't search.
  - The dart itself lands without a sound guards would notice.
  - Marks are kept in your saved games.
  - Sold in the regular shop from Lord Bafford's Manor: 5 per mission,
    40 gold each.

SELECTING IT
  - With Weapon Wheel+: hold Z - it sits at the bottom of the weapons wheel.
  - Without it: cycle to it with the next/previous weapon keys.

SETTINGS
  config/tp_markingdarts.json inside the mod holds the settings, each one explained:
  price, stock, when they're sold, how long a mark lasts and the sting.
  To change any, create a text file called tp_markingdarts.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "markSeconds": 300 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy markingdarts.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select MARKINGDARTS under Available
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
- lines from this mod start with [MarkingDarts].

by Taffer - version 1.0.0
