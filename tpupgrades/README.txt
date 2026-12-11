TAFFER'S UPGRADES  1.0.2
========================

  Permanent upgrades: bought once in the shop and kept for the rest of
  the campaign.
    Longer Ropes     - rope arrows drop 45 ft of rope instead of 30
  Can be switched off (see SETTINGS).

--------------------------------------------------------------------------
LONGER ROPES
--------------------------------------------------------------------------
  WHAT IT DOES
    A one-time upgrade for your rope arrows, bought in the shop and kept for
    the rest of the campaign:

      Longer Ropes    600 gold, from Down in the Bonehoard
                      Rope arrows drop 45 ft of rope instead of 30.

    - The upgrade takes effect when the mission starts (a message confirms it).
    - It lengthens the vines Vine Arrows drop too (Taffer's Tools).
    - With Black Market: it can turn up there a couple of missions early.

--------------------------------------------------------------------------

SETTINGS
  Each part has its own settings file inside the mod (config/), every
  setting explained:
    tp_ropeupgrades.json - rope length, and the upgrade's price and first shop
  To change any, create a text file with that name in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "enabled": false } }
  switches that part off (its items are no longer sold or offered). Or open
  the .kpf with a zip tool and copy the whole file there to edit. Changes
  apply the next time a mission or saved game is loaded; mistakes are
  reported in darkscript.log and skipped.

INSTALLING
  1. Copy tfupgr.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFUPGR under Available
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
- lines from this mod start with [RopeUpgrades].

by Taffer - version 1.0.2
