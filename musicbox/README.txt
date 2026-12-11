MUSIC BOXES  1.0.2
==================

WHAT IT DOES
  Fourteen antique music boxes now stand in the grand houses of the city:
  Lord Bafford's manor, Ramirez's house, Constantine's mansion, the Thieves'
  Guild, the Mage Towers, the opera house, and one abandoned house in the
  Old Quarter. Use one (frob it): the lid swings open, the pinned cylinder
  turns and it plays its tune, slowing as the spring runs down, then the lid
  closes again. Use it again while it plays to stop it. Some of the boxes
  are already playing when you arrive.

  - Every box has its own tune: old public-domain pieces (Brahms, Beethoven,
    Bach, Satie, Grieg, Chopin, Pachelbel, Bizet, Offenbach and traditional
    songs), arranged for a worn old comb that is a little out of tune.
  - They're only for atmosphere: guards don't react to the music, and the
    boxes can't be picked up.
  - The boxes are put in place when a mission starts, so start (or restart)
    a mission to see them. A saved game keeps whatever it already had.

SETTINGS
  config/tp_musicbox.json inside the mod lists every box (mission, spot,
  tune, already playing or not) and the lid and cylinder speeds. To change
  them, open the .kpf with a zip tool (7-Zip etc.), copy that file to
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  and edit the copy. For example, "enabled": false removes a box, "tune" picks
  another of the tunes listed in the file. A copy that only has a
  "settings" or "tunes" part changes just those; a "boxes" list replaces
  the mod's whole list. Mistakes are reported in darkscript.log and
  skipped.

KNOWN LIMITATIONS
  - The spots are for the remaster's standard missions (with the bundled
    "T1 Fixed" mod, which is on by default). With other versions of a
    mission a box can end up out of place; one whose spot is outside the
    level is left out.
  - A box keeps playing while you're far away, like any other sound in the
    world; you just can't hear it from there.

INSTALLING
  1. Copy tfmusic.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFMUSIC under Available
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
- lines from this mod start with [MBOX].

by Taffer - version 1.0.2
