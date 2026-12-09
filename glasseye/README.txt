GLASS EYE  1.0.0
================

WHAT IT DOES
  A copper-cased scrying eye with a glass lens. Throw it (like a flash bomb)
  round a corner or into a room - it lands without a sound guards notice.
  While it's out, "Glass Eye: Look" is in your inventory: use it to see what
  the eye sees. Use it again, or move, and your view comes back. Walk over
  and pick the eye up when you're done. Guards pay it no attention.

  - Bought once, it's yours for the rest of the campaign: you start every
    later mission with it (even if you left it behind).
  - Sold in the regular shop from Down in the Bonehoard: 350 gold.

SELECTING IT
  - With Weapon Wheel+: hold X - the eye (and its Look) sit beside the
    Listening Cone.
  - Without it: cycle to it with the next/previous item keys.

SETTINGS
  config/tp_glasseye.json inside the mod holds the settings, each one explained:
  price, when it's sold, the view's height, how much you can move.
  To change any, create a text file called tp_glasseye.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "eyeHeight": 1.0 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy glasseye.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select GLASSEYE under Available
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
- lines from this mod start with [GlassEye].

by Taffer - version 1.0.0
