MAPS AND NOTES  2.0.0
=====================

  Two kinds of help for the original missions, found in the levels or
  bought from your fence before a job. Each part can be switched off on its
  own (see SETTINGS).
    Map Fragments    - two hand-drawn map pages per mission for areas the
                       mission's own map leaves out
    Treasure Notes   - notes that point at hidden loot and secret ways

--------------------------------------------------------------------------
MAP FRAGMENTS
--------------------------------------------------------------------------
  WHAT IT DOES
    The maps you get before a job often leave whole areas out: "INSIDE ?",
    "LOCATION UNKNOWN", or a basement drawn as an empty box. This mod adds two
    extra map pages to every mission of the campaign, each drawn by someone
    who was there: a rat-catcher, a kitchen girl, a mine foreman, a prisoner,
    a grave robber, a watchman, a glazier, a cook, a scholar, a surveyor. Each
    is on its maker's own paper and in their own hand, with notes, sketches
    and warnings in the margins.

                                  first page          second page
      A Keeper's Training         the sparring yard   the first halls
      Lord Bafford's Manor        the street, drains  the cellars
      Break from Cragscleft       the mines           the barracks
      Down in the Bonehoard       the upper vaults    the burrick tunnels
      Assassins                   the streets         the house, inside
      The Thieves' Guild          Reuben's house      Donal's house
      The Sword                   the ground floor    the upper floors
      The Haunted Cathedral       De Perrin Street    the canal side
      The Mage Towers             the gardens         the Water Tower
      The Lost City               up to the market    past the market
      Song of the Caverns         the caves to Giry's the caves from the opera
      Undercover                  the temple gate     the crypts
      Return to the Cathedral     the cathedral yard  the winter passages
      Escape!                     the caves           the house since the trees came
      Strange Bedfellows          the west way in     the great chapel
      Into the Maw of Chaos       down from the door  further down

    Each mission has two pages:
    - The first shows the early part, as an outsider knows it. Your fence
      sells it before the mission ("Map: ...", 200 gold).
    - The second shows a later part, drawn by someone from inside. Its scrap
      lies somewhere in the early part of the level (on a table, a sarcophagus,
      near where you start...). Pick it up.
    Either way the page is added to your map at once (a message says so),
    and the scrap stays in your inventory; use it to read the note on it.
    Training and Escape! have no shop, so both their pages lie in the level.
    With Taffer's Engine 1.8.0 each page goes in at its place among the
    mission's own map pages; without it the first page comes before them and
    the second after.

    The pages are traced from the missions' own floor plans, so they're
    accurate. They don't mark where the loot is, though some of their makers
    noticed things worth a second look.

    Once you own the page, opening the map while you stand somewhere it draws
    shows that page with the part you're in lit up, as the mission's own maps
    do. Anywhere else, the mission's own map opens as usual.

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
    Adds 37 notes to the campaign. Most point at hidden loot and secret ways:
    guards' complaints, servants' letters, a grave robber's notebook, fences'
    tips. Three point at no loot and give advice instead: a letter the
    Hammerites kept back from a prisoner, a novice's letter home with the
    temple's rules, and a note from Giry. Each is written on its writer's own paper, in pencil, charcoal or
    ink: wrapping paper, a ledger page, the back of a handbill, a scrap from
    a cell. Most also carry a small drawing of the spot or a hand-drawn plan
    of the room, made from the levels themselves, so they show the real
    place. Some notes say plainly where to look; others only hint.

    - About two thirds of the notes are in the missions, on tables, beside
      dead men's camps or pinned to walls. You usually find one before you
      reach the place it describes. They come as folded letters, a sealed
      letter, crumpled paper, scrolls, a pocket notebook, a Keeper's journal
      and the back of an opera playbill.
    - The rest are sold in the shop before the mission ("Tip: ...", 30 to 60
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

WAYS TO PLAY
  The settings can make quite different campaigns. For one of these, put
  what's shown into text files with those names in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  (see SETTINGS).

  Bought or found (the default: nothing to change)
    Each mission's first map page is sold in the shop and its second lies
    in the level. Of the 37 notes, 11 are sold in the shop and 26 lie in
    the levels.

  Find them yourself
    Nothing is sold. Both map pages of each mission are in the level,
    along with 26 of the notes; the 11 the shop would sell aren't
    anywhere.
      tp_mapfragments.json
        {
          "settings": { "shopPageInShop": false, "shopPageInLevel": true }
        }
      tp_treasurenotes.json
        { "settings": { "sellInShop": false } }

  Shop only
    Nothing is left in the levels. Both map pages of each mission can be
    bought, along with 11 of the notes; the 26 that lie in the levels
    aren't anywhere.
      tp_mapfragments.json
        {
          "settings": { "foundPageInLevel": false, "foundPageInShop": true }
        }
      tp_treasurenotes.json
        { "settings": { "placeInLevel": false } }

SETTINGS
  Each part has its own settings file inside the mod (config/), every
  setting explained:
    tp_mapfragments.json - for each of a mission's two pages: the price, whether it is sold in
      the shop and whether its scrap is put in the level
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

MORE MODS
  One of a set of mods by Taffer. Each works on its own.

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [MapFragments], [TreasureNotes].
For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.

by Taffer - version 2.0.0
