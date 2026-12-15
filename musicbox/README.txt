MUSIC BOXES  1.1.8
==================

WHAT IT DOES
  Eleven antique music boxes now stand in the grand houses of the city:
  Lord Bafford's manor, Ramirez's house, Constantine's mansion, the Thieves'
  Guild, the Mage Towers, the opera house, and one abandoned house in the
  Old Quarter. They stand well apart, so you hear one at a time. Use one (frob it): the lid swings open, the pinned cylinder
  turns and it plays its tune, slowing as the spring runs down, then the lid
  closes again. Use it again while it plays to stop it. Some of the boxes
  are already playing when you arrive.

  - Every box has its own tune: old public-domain pieces (Brahms, Beethoven,
    Bach, Satie, Pachelbel, Bizet, Offenbach and traditional songs),
    arranged for a worn old comb that is a little out of tune.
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
  another of the tunes listed in the file, and a copy holding only
    { "settings": { "enabled": false } }
  places no boxes at all. A copy that only has a "settings" or "tunes"
  part changes just those; a "boxes" list replaces the mod's whole list. A box with nothing under it, or closer than
  "minSpacing" feet to a box placed before it, is left out. Mistakes are
  reported in darkscript.log and skipped.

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

MORE MODS
  One of a set of mods by Taffer. Each works on its own.

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [MusicBoxes].
For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.

by Taffer - version 1.1.8
