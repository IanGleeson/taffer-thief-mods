TAFFER'S VISUALS  1.1.0
=======================

  Changes to how the original missions look. Each part can be switched
  off on its own (see SETTINGS).
    Night Skies      - a night sky for each mission: moon, clouds and stars
    Smoke and Mist   - smoke from the torches, mist over the water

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

SETTINGS
  Each part has its own settings file inside the mod (config/), every
  setting explained:
    tp_nightsky.json - which sky each mission gets, the skies themselves (colours,
      moon, clouds, stars, how they change, lightning), and each of those
      on or off
    tp_ambientfx.json - the smoke, the sparks and the mist each on or off, how thick the
      smoke and the mist are, and which missions get mist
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
campaign. Fan missions are left as they are.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [NightSkies], [SmokeMist].

by Taffer - version 1.1.0
