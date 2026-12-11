MAPS AND NOTES  1.1.0
=====================

  Two kinds of help for the original missions, found in the levels or
  bought from your fence before a job. Each part can be switched off on its
  own (see SETTINGS).
    Map Fragments    - a hand-drawn map page for an area the mission's own
                       map leaves out
    Treasure Notes   - notes that point at hidden loot and secret ways

--------------------------------------------------------------------------
MAP FRAGMENTS
--------------------------------------------------------------------------
  WHAT IT DOES
    The maps you get before a job often leave whole areas out: "INSIDE ?",
    "LOCATION UNKNOWN", or a basement drawn as an empty box. This mod adds one
    extra map page to every mission of the campaign for such an area, drawn
    by hand in the style of that mission's own map, with notes, circled
    question marks and warnings in the margins.

      A Keeper's Training         the sparring yard and the rooms past the gate
      Lord Bafford's Manor        the cellars and the water under them
      Break from Cragscleft       the barracks and the officers' quarters
      Down in the Bonehoard       the burrick tunnels under the vaults
      Assassins                   Ramirez's mansion from the inside
      The Thieves' Guild          Reuben's and Donal's houses from the inside
      The Sword                   Constantine's mansion from the inside
      The Haunted Cathedral       the cathedral and its grounds
      The Mage Towers             the gardens, and the Water Tower
      The Lost City               the way down, and the library at the bottom
      Song of the Caverns         the caves on the way to Giry's
      Undercover                  the crypts under the temple
      Return to the Cathedral     the winter tunnels under the cloister
      Escape!                     the caves under the mansion
      Strange Bedfellows          the streets west of the temple
      Into the Maw of Chaos       sketches of the places down there

    Two ways to get one:
    - Buy it from your fence: each mission's shop sells "Map Fragment: ..."
      before you go in.
    - Find it: a scrap of map lies somewhere in the level (on a table, a
      sarcophagus, near where you start...). Pick it up.
    Either way the page is added to your map at once (a message says so),
    and the scrap stays in your inventory; use it to read the note on it.
    Missions without a shop (Training, Escape!) only have the scrap.

    The pages are traced from the missions' own floor plans, so they're
    accurate. They don't mark where the loot is.

  KNOWN LIMITATIONS
    - The scrap is placed when a mission starts; a saved game from before you
      added the mod gets it when loaded (it may then be somewhere you've
      already been).
    - Made for the remaster's standard missions (with the bundled "T1 Fixed"
      mod, on by default). With other versions of a mission the page can be
      off, and a scrap whose spot is outside the level is left out.

--------------------------------------------------------------------------
TREASURE NOTES
--------------------------------------------------------------------------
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

--------------------------------------------------------------------------

SETTINGS
  Each part has its own settings file inside the mod (config/), every
  setting explained:
    tp_mapfragments.json - the price, whether the fragment is sold in the shop and whether the
      scrap is put in the level
    tp_treasurenotes.json - whether notes are sold in the shop and put in the levels, and the
      shop prices
  To change any, create a text file with that name in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "enabled": false } }
  switches that part off (its items are no longer sold or offered). Or open
  the .kpf with a zip tool and copy the whole file there to edit. Changes
  apply the next time a mission or saved game is loaded; mistakes are
  reported in darkscript.log and skipped.

INSTALLING
  1. Copy tfmaps.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFMAPS under Available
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
- lines from this mod start with [MapFragments], [TreasureNotes].

by Taffer - version 1.1.0
