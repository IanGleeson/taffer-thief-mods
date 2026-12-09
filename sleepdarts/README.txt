SLEEP DARTS  1.0.0
==================

WHAT IT DOES
  A new arrow: a needle dart with a small vial of sleeping draught. Shoot an
  unsuspecting guard and he drops silently, as if blackjacked.

  - It only works on someone who hasn't noticed anything is wrong (at most
    heard a noise). A guard who is searching or hunting you shrugs it off.
  - It never wounds or kills. Undead and most beasts are immune, just as
    they are to the blackjack.
  - Sold in the regular shop from Break from Cragscleft Prison: 4 per
    mission, 150 gold each. With Black Market they can turn up a mission
    earlier, at Lord Bafford's Manor.

SELECTING IT
  - With Weapon Wheel+: hold Z - Sleep Darts have the bottom slot.
  - Without it: the remaster's own weapon wheel only lists the original
    arrows, so use the next/previous weapon keys to cycle to the darts.

SETTINGS
  config/tp_sleepdarts.json inside the mod holds the settings, each one explained:
  price, when the shop starts selling them, stock, which guards they
  work on, knockout strength and the Black Market offer.
  To change any, create a text file called tp_sleepdarts.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "price": 60 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy sleepdarts.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select SLEEPDARTS under Available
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
- lines from this mod start with [SleepDarts].

by Taffer - version 1.0.0
