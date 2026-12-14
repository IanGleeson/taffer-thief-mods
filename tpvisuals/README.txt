TAFFER'S VISUALS  1.2.2
=======================

  Changes to how the original missions look. Each part can be switched
  off on its own (see SETTINGS).
    Night Skies      - a night sky for each mission: moon, clouds and stars
    Smoke and Mist   - smoke from the torches, mist over the water
    Item Looks       - the Rope Arrow with a coil of rope round its shaft

--------------------------------------------------------------------------
NIGHT SKIES
--------------------------------------------------------------------------
  WHAT IT DOES
    Most of the original missions show a flat painted sky, and several show
    plain black. Night Skies gives each mission with open sky a night sky of
    its own: a dark gradient, a moon, a layer of cloud drifting past, and stars.

      Bafford                     a full moon; the glow of the city's lamps on
                                  the horizon fades through the night
      Cragscleft                  a low moon, sea haze, clouds that gather
      Bonehoard                   a thin crescent fading into a grey-green haze
      Assassins, Thieves' Guild   a waning moon low over the rooftops, heavy
                                  cloud that slowly clears
      The Sword                   a clear night, a half moon high up
      Haunted Cathedral, Return   a sickly green-grey overcast, the moon dim
                                  behind it, and lightning with distant thunder
      Mage Towers                 a violet night and a pale, cold moon
      Undercover, Bedfellows      a warm glow from the forges on the horizon,
                                  growing stronger
      Escape!                     a darker sky, a crescent moon
      Maw of Chaos                a blood-red horizon that burns brighter and a
                                  swollen green orb

    The changes happen slowly, over the first hour or so of a mission. The
    lightning lights only the sky, not the streets, so it doesn't make you
    easier to see, and guards don't react to the thunder.

    - It uses the engine's own sky renderer, the one Thief 2 used, which the
      remaster still has but the original missions never switched on.
    - The Lost City and Song of the Caverns keep their own sky.
    - Which mission gets which sky, every sky's colours, moon and clouds, how
      it changes and its lightning can all be changed in the settings.
    - New settings apply to saved games as well, the next time one is loaded.
      Switching it off brings back each mission's own sky.
    - Fan missions are left alone.

--------------------------------------------------------------------------
SMOKE AND MIST
--------------------------------------------------------------------------
  WHAT IT DOES
    Every torch and brazier in the original missions trails a thin column of
    smoke, and a few sparks rise out of the flame. A low mist lies over the
    water: the canals, the flooded caves and the sewers.

    - The smoke and sparks go out when you douse a torch.
    - With the game's Remastered Graphics on, the torches already throw
      embers, so the sparks are left out and only the smoke is added.
    - The mist was placed from the missions' own water. In the settings each
      mission can have mist over all its water, only over water under the
      open sky, or none.
    - None of it is light. It doesn't change how well you're hidden, and
      guards don't notice it.
    - How thick the smoke and the mist are can be changed in the settings.
    - New settings apply to saved games as well, the next time one is loaded.
      Switching it off takes the smoke and mist away again.
    - Fan missions are left alone.

--------------------------------------------------------------------------
ITEM LOOKS
--------------------------------------------------------------------------
  WHAT IT DOES
    In the game the Rope Arrow is the same arrow as a broadhead. With this
    part it carries a coil of rope round its shaft, as Weapon Wheel+ draws
    it: in your hand, in the shop and in flight.

    - It uses the remaster's own arrow model, so it needs the remaster's
      models, which are on unless you have switched them off. Without them
      the Rope Arrow keeps the game's plain arrow.
    - Once it has stuck, the coil stays on the shaft while the rope hangs
      below it.
    - Fan missions keep their own Rope Arrow.
    - A game saved with the coil keeps asking for its model. Before you take
      Taffer's Visuals out, set "ropeArrow": false, then load and save each
      game you want to go on with; in the others the Rope Arrow would have no
      model.

--------------------------------------------------------------------------

SETTINGS
  Each part has its own settings file inside the mod (config/), every
  setting explained:
    tp_nightsky.json - which sky each mission gets, the skies themselves (colours,
      moon, clouds, stars, how they change, lightning), and each of those
      on or off
    tp_ambientfx.json - the smoke, the sparks and the mist each on or off, how thick the
      smoke and the mist are, and which missions get mist
    tp_itemlooks.json - whether the Rope Arrow has its coil of rope
  To change any, create a text file with that name in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "enabled": false } }
  switches that part off. Or open the .kpf with a zip tool and copy the
  whole file there to edit. Changes apply the next time a mission or saved
  game is loaded; mistakes are reported in darkscript.log and skipped.

INSTALLING
  1. Copy tfvis.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFVIS under Available
     Mods, click Add (it's enabled straight away), then Apply.
  To turn it off, select it there and click Disable (or Remove), then Apply.

MORE MODS
  One of a set of mods by Taffer. Each works on its own.

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions are left as they are.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [NightSkies], [SmokeAndMist], [ItemLooks].
For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.

by Taffer - version 1.2.2
