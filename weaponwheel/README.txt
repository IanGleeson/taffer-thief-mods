WEAPON WHEEL+  1.0.8
====================

WHAT IT DOES
  Replaces the remaster's three action wheels with look-alikes that can also
  show items added by mods:
    Z  weapons - Taffer's Tools' Sleep Darts, Flare Arrows and Marking Darts
                 join at the bottom, Vine Arrows beside the Rope Arrow
    X  tools   - its Smoke Bombs, Decoy Bells and Flares sit beside the
                 Flash Bomb, Flash Mines beside the Mine, the Glass Eye
                 and Scouting Orb beside the Compass, and
                 the Slow-Fall and Invisibility Potions beside the Speed
                 Potion
    V  items   - keys, scrolls, loot and everything else you carry

  Same layout and behaviour as the original: hold the key, point the cursor
  at an item and release the key to select it; Esc cancels. Items you don't
  carry are dimmed and the highlighted one slowly revolves, with its
  description underneath. The wheels open on the keys the Action Wheels
  have in the game's Controls; the keys setting can set others.

KNOWN LIMITATIONS
  - The mouse cursor stays visible while a wheel is open.
  - Keyboard and mouse only; gamepads keep the original wheels.
  - Items unique to one mission show their name only on the items wheel if
    they have no picture yet.
  - Not caused by this mod: on the first mission you load after starting
    the game, scrolling the mouse wheel switches to items (the same happens
    without mods).

FOR MOD AUTHORS
  Other mods can add their own entries - see the registry notes at the end
  of sq_scripts/tp_weaponwheel.nut.

SETTINGS
  config/tp_weaponwheel.json inside the mod holds the settings, each one explained:
  the keys, how you pick items (cursor or mouse-look), the dead zone,
  spin speed and colours.
  To change any, create a text file called tp_weaponwheel.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "selectWith": "look" } }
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

THE FAMILY OF MODS
  Seven mods that work alone or together:
    Taffer's Tools     - new tools for a thief: Sleep Darts, Vine Arrows,
                         Smoke Bombs, Flare Arrows, the Decoy Bell, Marking
                         Darts, the Glass Eye, the Slow-Fall Potion,
                         Flares, Flash Mines, the Invisibility Potion and
                         the Scouting Orb
    Taffer's Economy   - Persistent Purse, Persistent Equipment and the
                         Black Market
    Weapon Wheel+      - the action wheels, able to show the new items
    Music Boxes        - antique music boxes in the grand houses
    Maps and Notes     - Map Fragments: hand-drawn map pages for the areas
                         the maps leave out; Treasure Notes: notes, found
                         or bought, that point at hidden loot
    Climbing Routes    - new rope and ladder routes up to loot caches
    Taffer's Visuals   - a night sky with moon, clouds and stars over the
                         missions that have open sky
  Together: the Black Market can offer the new tools early, and Weapon
  Wheel+ gives them all proper wheel slots.
  (The tools and shop changes come as packs, not one mod per item,
  because the remaster only keeps the first 255 characters of its list of
  enabled mods. With a mod per item the list overflows and missions fail
  to load.)

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [WeaponWheel].

by Taffer - version 1.0.8
