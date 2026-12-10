CLIMBING ROUTES  1.1.0
======================

WHAT IT DOES
  Adds new ways up and across in the missions of the campaign.

  A short wooden beam now sticks out under the edge of some roofs and high
  ledges. Shoot a rope arrow into its underside, climb up, and pull yourself
  onto the beam and over the edge (vine arrows work too). Some ladders lead
  up from alleys, yards and halls and need no tools. A few places a rope
  arrow could always reach, such as wooden rafters, had nothing up there;
  now they do.

  Version 1.1 adds high routes. In most missions a rope or ladder now takes
  you up onto rafters, wall tops or a high ledge, and from there you can
  move along at height and come down somewhere else in the level. In
  Assassins one of them runs through a short crawlway in the wall.

  There are also crawlspaces at floor level, behind sliding grates. Each
  links two rooms through a wall, and some lead round a locked door. They
  can be switched off in the settings, which keeps the grates locked.

  Every climb ends at a cache of coins, purses, gold nuggets or the odd gem.
  Since 1.1 the caches from 1.0 also hold 100 to 200 more gold and an
  arrow, potion or other tool (Training's get gold only). Training has no
  rope arrows to find, so every climb there is a ladder.

                                     loot     high     floor
                                     climbs   routes   crawlspaces
    A Keeper's Training                4        1        -
    Lord Bafford's Manor               8        1        1
    Break from Cragscleft Prison       1        1        2
    Down in the Bonehoard              5        1        -
    Assassins                          6        2        1
    Thieves' Guild                     2        -        -
    The Sword                          5        2        -
    The Haunted Cathedral              6        1        2
    The Mage Towers                    7        1        -
    The Lost City                      6        1        -
    Song of the Caverns                6        2        -
    Undercover                         4        1        -
    Return to the Cathedral            5        2        1
    Escape!                            4        -        -
    Strange Bedfellows                 5        1        -
    Into The Maw of Chaos              2        -        -

SPOILER GUIDE
  The mission maps with every route marked on them, and a picture of each
  spot, are in the folder "Climbing Routes guide" in the game folder (the
  one that holds the mods folder), and in the .kpf under guide/. It shows
  where everything is, so leave it until you want it.

HOW IT WAS MADE
  The missions were rebuilt with DromEd from the remaster's own "T1 Fixed"
  versions: the new beams and crawlways are real level geometry, the
  ladders, grates and loot are placed objects, and lighting and AI
  pathfinding were recomputed. Nothing else in the missions was changed.

KNOWN LIMITATIONS
  - The new routes appear when a mission is started. A saved game from
    before you added the mod, or from version 1.0, keeps the mission as it
    was.
  - Switching the extra cache loot off only applies to missions started
    after the change.
  - The mod replaces whole mission files. It must be above "T1 Fixed" in
    the mod list, and it doesn't combine with other mods that replace the
    same missions. If Nightdive update T1 Fixed's missions, this mod's
    copies stay as they were until it is rebuilt.
  - A rope needs room to hang: on the tallest climbs the end of a vanilla
    rope hangs a few feet above the floor, so jump to catch it. With the
    Longer Ropes upgrade it reaches the ground.

SETTINGS
  config/tp_routes.json inside the mod holds the settings, each one explained:
  whether the floor-level crawlspaces can be opened and whether the
  caches get the extra gold and tools.
  To change any, create a text file called tp_routes.json in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "floorShortcuts": false } }
  (or open the .kpf with a zip tool and copy the whole file there to edit).
  Changes apply the next time a mission or saved game is loaded; mistakes
  are reported in darkscript.log and skipped.

INSTALLING
  1. Copy tfroutes.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFROUTES under Available
     Mods, click Add (it's enabled straight away), then Apply.
  It has to be above T1 Fixed in the list of enabled mods.
  To turn it off, select it there and click Disable (or Remove), then Apply.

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
campaign. It changes only the campaign's own missions.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [ClimbingRoutes].

by Taffer - version 1.1.0
