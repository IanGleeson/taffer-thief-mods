TREASURE NOTES  1.0.1
=====================

WHAT IT DOES
  Adds 33 notes that point at hidden loot and secret ways in the campaign:
  guards' complaints, servants' letters, a grave robber's notebook, fences'
  tips. Each is drawn on one of the game's own papers. Most also carry a
  small picture of the spot or a hand-drawn plan of the room. The pictures
  were made from the levels themselves, so they show the real place. Some
  notes say plainly where to look; others only hint.

  - About two thirds of the notes are in the missions, on tables, beside
    dead men's camps or pinned to walls. You usually find one before you
    reach the place it describes. They come as folded letters, a sealed
    letter, crumpled paper, scrolls, a pocket notebook, a Keeper's journal
    and the back of an opera playbill.
  - The rest are sold in the shop before the mission ("Tip: ...", 25 to 60
    gold).
  - None of them hints at a secret that Map Fragments already covers.
  - A Keeper's Training and Into the Maw of Chaos have no notes.

KNOWN LIMITATIONS
  - The notes are put in place when a mission starts; a saved game from
    before you added the mod gets them when loaded (one may then lie
    somewhere you've already been).
  - Some treasures only exist on some difficulties (a few rewards change
    with the difficulty, as in the original game); the notes don't say so.
  - Made for the remaster's standard missions (with the bundled "T1 Fixed"
    mod, on by default). With other versions of a mission a note may lie in
    the wrong place, and one whose spot is outside the level is left out.

SETTINGS
  config/tp_treasurenotes.json inside the mod holds the settings, each one explained:
  whether notes are sold in the shop and put in the levels, and the
  shop prices.
  To change any, create a text file called tp_treasurenotes.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "priceScale": 50 } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy tfnotes.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFNOTES under Available
     Mods, click Add (it's enabled straight away), then Apply.
  To turn it off, select it there and click Disable (or Remove), then Apply.

  Best added at the start of a campaign or between missions. If you turn it
  off in the middle of a campaign, anything it added may vanish from your
  inventory.

THE FAMILY OF MODS
  Nine mods that work alone or together:
    Taffer's Tools     - new tools for a thief: Sleep Darts, Vine Arrows,
                         Smoke Bombs, Flare Arrows, the Decoy Bell, Marking
                         Darts, the Listening Cone, the Glass Eye and the
                         Slow-Fall Potion
    Taffer's Upgrades  - permanent upgrades, bought once: Longer Ropes
    Taffer's Economy   - Persistent Purse, Persistent Equipment and the
                         Black Market
    Weapon Wheel+      - the action wheels, able to show the new items
    Music Boxes        - antique music boxes in the grand houses
    Map Fragments      - hand-drawn map pages for the areas the maps leave out
    Treasure Notes     - notes, found or bought, that point at hidden loot
    Climbing Routes    - new rope and ladder routes up to loot caches
    Taffer's Visuals   - a night sky with moon, clouds and stars over the
                         missions that have open sky
  Together: the Black Market can offer the new tools early, and Weapon
  Wheel+ gives them all proper wheel slots.
  (The tools, upgrades and shop changes come as packs, not one mod per item,
  because the remaster only keeps the first 255 characters of its list of
  enabled mods. With a mod per item the list overflows and missions fail
  to load.)

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [TreasureNotes].

by Taffer - version 1.0.1
