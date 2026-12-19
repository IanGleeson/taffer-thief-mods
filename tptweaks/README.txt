TAFFER'S TWEAKS  0.5.0
======================

  Small changes to how the game works and looks. Each is switched on or
  off in Extras > Taffer's Engine > Mods (see SETTINGS).
    Mission Stats    - the mission's numbers so far, on a pause menu tab
    Shop Rows        - shorter shop rows, so more fit on the screen
    Shop Sorting     - the shop's lists sorted by type, then by price
    Light Gem        - the light gem in 32 steps instead of 16
    Doors Carry On   - a door that stopped against you finishes opening
    Ladders          - climb up without looking up
    Walk by Default  - creep unless the Creep key is held
    Start-up Movies  - no company logos when the game starts, and a
                       quiet main menu if you like
    Subtitles        - speaker names, loudness marks and sound captions
                       on or off, the subtitles' size and background
    Difficulty Notes - which difficulties an objective belongs to

--------------------------------------------------------------------------
MISSION STATS
--------------------------------------------------------------------------
  WHAT IT DOES
    The pause menu gets a Stats tab beside Objectives and Map, with the
    mission's numbers so far, the rows the debrief shows when the mission
    ends: time, whether you've been detected, loot collected (of all the
    loot in the mission), pockets picked, locks picked, backstabs,
    knockouts, aerials, damage dealt and taken, healing, kills, innocent
    kills and bodies discovered. PgUp / PgDn and the gamepad's bumpers go
    through the tabs.

    - The Mission stats setting puts the rows on their own tab (the
      default), under the objectives instead, or nowhere.

    - "Detected?" is the game's own record, the one the Ghost achievement
      goes by. Once it says Yes, it usually also says who detected you and
      when: "Yes (guard, 0:04:12)".
    - Loot collected counts what you carry; the second number is all the
      loot in the mission when you started it.

--------------------------------------------------------------------------
SHOP ROWS
--------------------------------------------------------------------------
  WHAT IT DOES
    The shop's rows are shorter, so more of the wares and of your gear fit
    on the screen at once: Normal (the game's), Compact (the default, about
    11 rows) or Dense (about 13 rows, in a smaller size).

--------------------------------------------------------------------------
SHOP SORTING
--------------------------------------------------------------------------
  WHAT IT DOES
    The shop's lists are sorted by type: arrows, bombs and thrown tools,
    potions, tools, maps and notes, everything else. Within a type, by price
    (cheapest first) or in the order the campaign first offers each item. A
    Black Market offer stays next to the item it copies.

    - The types' order can be changed on the settings page: each type has a
      row, and Left or Right moves it up or down.
    - Other mods' items (Taffer's Tools, Maps and Notes) take the places
      their mods give them.
    - Off: the shop keeps the game's own order.
    - Items that should come first in their type can be named in
      tfengine.txt in the Saved Games folder, e.g.
      tftweaks.shopFirst=GasArrow,FireArr

--------------------------------------------------------------------------
SMOOTHER LIGHT GEM
--------------------------------------------------------------------------
  WHAT IT DOES
    The light gem has 32 steps instead of 16, so it moves more smoothly and
    shows smaller changes in how visible you are. More of the new steps
    sit where guards' sight changes: in the game the gem's middle steps are
    fine, but the brightest few cover a wide range. Each step is as bright
    as the game's gem at the same light level, so it reads as it always has.
    The frames are made from the remaster's own gem, with its red, yellow
    and dark side light kept to the same levels as before: the plugin makes
    them on your PC the first time the game starts (and again if the
    remaster's gem changes), into tftweaks.kpf.

    - Below the game's "low light" level the gem stays at its darkest, as
      before: guards farther than a few feet away can't see you there.
    - The Smoke Bomb and anything else that changes the gem still works.
    - Needs the remaster's own look (THIEFEE in Extras > Mods, on unless you
      switched it off); without it the game's classic gem is kept.

--------------------------------------------------------------------------
DOORS CARRY ON
--------------------------------------------------------------------------
  WHAT IT DOES
    A door that bumps into you stops where it is, and in the game it stays
    there until someone uses it again. With this tweak it opens the rest of
    the way once you've stepped clear.

    - Closing doors can carry on too (off by default: a door shutting behind
      you can give you away).
    - A door that stopped against a guard or a body is left alone.
    - In a co-op game the host's doors decide, and everyone sees them move.

--------------------------------------------------------------------------
LADDERS AND ROPES
--------------------------------------------------------------------------
  WHAT IT DOES
    On a ladder or rope the game moves you the way you look, so you climb
    only as fast as you look up, and not at all while looking straight
    ahead. With this tweak, forward climbs up unless you look clearly down.

    - Looking clearly down, forward climbs down as before; back always
      climbs down.
    - Looking up further than the tweak's own angle (60 degrees) climbs a
      little faster, as in the game.

--------------------------------------------------------------------------
WALK BY DEFAULT
--------------------------------------------------------------------------
  WHAT IT DOES
    In the game you run when you hold a movement key, and creep while the
    Creep key is held. With Walk by default on, it's the other way round:
    you creep (the game's quiet walk, at half speed) and holding Creep runs.

    - Options > Controls > Keyboard Bindings has a "Run / walk (toggle)" row
      at the end, under Taffer's Tweaks. Bind a key there to switch between
      walking and running without holding anything. It works with Walk by
      default off too, as a creep toggle.
    - Off by default.

--------------------------------------------------------------------------
START-UP MOVIES
--------------------------------------------------------------------------
  WHAT IT DOES
    The game shows three company logos every time it starts. This skips
    them, and can skip the intro movie before the main menu too: the same as
    starting the game with -skipmovies.

    - Skip the logos (the default), Skip logos and intro, or Play them all.
    - Takes effect the next time the game starts.
    - Main menu sound (on by default): off keeps the main menu and Extras
      quiet.

--------------------------------------------------------------------------
SUBTITLES
--------------------------------------------------------------------------
  WHAT IT DOES
    The game puts two things in front of a spoken line: the speaker's name
    (GUARD:, HAMMERITE:) and one to three marks showing how loud the speaker
    is (three when close, one when far off). Each can be switched off here,
    and so can the sounds written into the lines.
    The Subtitle size row makes the lines smaller or bigger, from 50% to
    150%, in missions and in cutscenes.

    - Sound captions: the original missions write sounds into the spoken
      lines, such as (Coughing) or (Humming), so the game's own "Enable
      Closed Captions" switch (Options > Audio) never hides them. With this
      row off, a line that is only a sound isn't shown and the others keep
      their words: "(Muttering) Ahh, it's wet..." becomes "Ahh, it's
      wet...". A whispered line in brackets stays.
    - Background strip: the dark band behind mission subtitles, Off, Faint,
      Normal (the game's) or Solid.
    - Speaker names off also takes the name off cutscene captions
      ("Garrett: I have a simple job..."); a narrator's "And he said:"
      stays.
    - The size in missions needs the remaster's own look (THIEFEE in Extras
      > Mods). With the classic look the subtitles keep the game's size;
      cutscenes still change.

--------------------------------------------------------------------------
DIFFICULTY NOTES
--------------------------------------------------------------------------
  WHAT IT DOES
    Some objectives only exist on harder difficulties (or only on Normal).
    With this tweak, such an objective says which difficulties it belongs
    to, in the game's own words: "(Hard, Expert)". It shows at the briefing,
    where you can still change the difficulty, and on the pause menu's
    Objectives page.

    - Objectives every difficulty has get no note.
    - On by default.

--------------------------------------------------------------------------

SETTINGS
  Extras > Taffer's Engine, on the Mods tab: each tweak has its own row,
  with a line saying what it does. Changes show the next time the page or
  the mission is opened.

NEEDS
  Taffer's Engine 1.10.0 or later (dxgi.dll in the game folder, with
  TFENGINE enabled in Extras > Mods). Taffer's Co-op's download includes it.
  The light gem, ladders, Walk by default, the start-up movies, the main
  menu sound and the subtitle settings need tftweaks.dll, Taffer's Tweaks'
  plugin for the engine, in the game folder's tfengine\plugins folder (the
  download has it there). Without it their rows aren't on the Mods tab and
  the other tweaks work as usual.

INSTALLING
  1. Copy tftweaks.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFTWEAKS under Available
     Mods, click Add (it's enabled straight away), then Apply.
  To turn it off, select it there and click Disable (or Remove), then Apply.

MORE MODS
  One of a set of mods by Taffer. Each works on its own.

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [MissionStats], [DoorsCarryOn], [WalkByDefault].
For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.

by Taffer - version 0.5.0
