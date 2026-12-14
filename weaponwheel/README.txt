WEAPON WHEEL+  1.2.1
====================

WHAT IT DOES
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
  sq_scripts/tp_weaponwheel.nut explain how.

SETTINGS
  config/tp_weaponwheel.json inside the mod holds the settings, each one explained:
  whether it's on (off: the game's own wheels), the keys, how you pick
  items (cursor or mouse-look), the dead zone, spin speed, colours, the
  smaller text and the 'works on' icons.
  To change any, create a text file called tp_weaponwheel.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "worksOnIcons": false } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy tfwheel.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFWHEEL under Available
     Mods, click Add (it's enabled straight away), then Apply.
  To turn it off, select it there and click Disable (or Remove), then Apply.

  Best added at the start of a campaign or between missions. If you turn it
  off in the middle of a campaign, anything it added may vanish from your
  inventory.

MORE MODS
  One of a set of mods by Taffer. Each works on its own.

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [WeaponWheel].
For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.

by Taffer - version 1.2.1
