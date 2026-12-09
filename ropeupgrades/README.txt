ROPE UPGRADES  1.0.0
====================

WHAT IT DOES
  Two one-time upgrades for your rope arrows, bought in the shop and kept
  for the rest of the campaign:

    Longer Ropes    600 gold, from Down in the Bonehoard
                    Rope arrows drop 45 ft of rope instead of 30.
    Grappling Head  1200 gold, from Thieves' Guild (needs Longer Ropes)
                    Rope arrows also stick into stone and tile, not just
                    wood and earth.

  - The upgrade takes effect when the mission starts (a message confirms it).
  - Fair warning: the Grappling Head can open routes the level designers
    never intended. That's rather the point.
  - With Black Market: the upgrades can turn up there a couple of missions
    early.

SETTINGS
  config/tp_ropeupgrades.json inside the mod holds the settings, each one explained:
  rope length, the surfaces the Grappling Head grips, and each
  upgrade's price and first shop.
  To change any, create a text file called tp_ropeupgrades.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "ropeLength": 60 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy ropeupgrades.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select ROPEUPGRADES under Available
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
- lines from this mod start with [RopeUpgrades].

by Taffer - version 1.0.0
