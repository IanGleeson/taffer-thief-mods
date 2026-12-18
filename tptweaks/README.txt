TAFFER'S TWEAKS  0.1.0
======================

  Small changes to how the game works and looks. Each is switched on or
  off in Extras > Taffer's Engine > Mods (see SETTINGS).
    Mission Stats    - the mission's numbers so far, in the pause menu
    Shop Rows        - shorter shop rows, so more fit on the screen
    Shop Sorting     - the shop's lists sorted by type, then by price

--------------------------------------------------------------------------
MISSION STATS
--------------------------------------------------------------------------
  WHAT IT DOES
    The pause menu's Objectives page lists the mission's numbers so far
    under the objectives, the rows the debrief shows when the mission ends:
    time, whether you've been detected, loot collected (of all the loot in
    the mission), pockets picked, locks picked, backstabs, knockouts,
    aerials, damage dealt and taken, healing, kills, innocent kills and
    bodies discovered.

    - "Detected?" is the game's own record, the one the Ghost achievement
      goes by.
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

SETTINGS
  Extras > Taffer's Engine, on the Mods tab: each tweak has its own row,
  with a line saying what it does. Changes show the next time the page or
  the mission is opened.

NEEDS
  Taffer's Engine (dxgi.dll in the game folder, with TFENGINE enabled in
  Extras > Mods). Taffer's Co-op's download includes it.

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
- lines from this mod start with [MissionStats].
For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.

by Taffer - version 0.1.0
