TAFFER'S ECONOMY  1.1.6
=======================

  Three changes to the shop between missions:
    Persistent Purse     - unspent gold carries over to the next mission
    Persistent Equipment - unused arrows, potions and tools carry over too
    Black Market         - extra, randomly rolled offers each mission
  Each can be switched off on its own (see SETTINGS).

--------------------------------------------------------------------------
PERSISTENT PURSE
--------------------------------------------------------------------------
  WHAT IT DOES
    In the original game, gold you don't spend in the shop before a mission is
    lost. With this mod it's kept: whatever you leave unspent is put aside
    and added to the money you have in the next mission's shop.

    - The shop's starting gear has a "Saved gold" line showing how much of
      your cash it is.
    - Missions without a shop keep it safe for the next one that has one.
    - Works with an existing campaign: saving starts from your next shop.

--------------------------------------------------------------------------
PERSISTENT EQUIPMENT
--------------------------------------------------------------------------
  WHAT IT DOES
    In the original game, the arrows, potions and tools you didn't use in a
    mission are lost. With this mod they're in the next mission's starting
    gear instead of the arrows, potions and tools the mission gives you, so
    you start with what you carried and what you buy.

    - Things you picked up during the mission count too.
    - Keys, quest items and loot are never carried over.
    - Escape! starts you with nothing, so your items wait for the mission
      after it, together with whatever you finish Escape! with. Training's
      practice kit isn't carried into Lord Bafford's Manor.
    - With Taffer's Tools: the shop doesn't sell a Glass Eye while you have
      one. If you leave a mission without your eye (a guard took it, or it's
      lying somewhere), it's gone and the shop sells you a new one.
    - You can set a limit on how many of each item carry over (capItems in
      the settings). It's off unless you switch it on.
    - The first mission you play with this mod keeps its own gear, and so
      does the mission after one whose leftovers aren't carried (Lord
      Bafford's Manor, after Training).
    - To keep each mission's own gear as well, with your carried items added
      to it, switch on missionGear in the settings.
    - Restarting a mission gives you back what you started it with.
    - Works with an existing campaign: items carry from the next mission you
      finish with it switched on.

--------------------------------------------------------------------------
BLACK MARKET
--------------------------------------------------------------------------
  WHAT IT DOES
    Before each mission a fence slips a few extra items into the shop: 3
    Black Market offers, marked "(Black Market)" with their price compared to
    the normal one. Prices swing from 20% below to 40% above normal, and now
    and then one offer is a half-price "Black Market Deal". The minOffers and
    maxOffers settings change how many (a range, or always the same number).

    - Anything can be offered from the first shop on, and every item is as
      likely as any other: a gas arrow can turn up in Lord Bafford's Manor,
      at a price you may not be able to pay yet.
    - The items come in three tiers: water and moss arrows, breath and
      healing potions, noisemakers and rope arrows (tier 1); flash bombs,
      holy water, fire arrows and mines (tier 2); gas arrows, speed potions
      and gas mines (tier 3). The tierFrom and tierWeights settings can hold
      the better tiers back to later missions or make them rarer.
    - Something the regular shop already sells can be offered too, but only
      cheaper: 50% to 90% of its normal price, in a "(Black Market)" row of
      its own beside the shop's. What you buy there is in your pack as the
      ordinary item once the mission starts. Things you can only have one
      of, like the Glass Eye, are left out. (The discountRegular setting
      switches this off.)
    - Offers are rolled once per campaign and mission: reloading or
      restarting the mission doesn't reroll them. (One exception: if you
      skipped Training, restarting Lord Bafford's Manor rolls new offers
      there.)
    - With Taffer's Tools: offers the new tools (Sleep Darts, Smoke Bombs,
      Vine Arrows and the rest) before they reach the regular shop, and
      cheaper once the shop sells them.

--------------------------------------------------------------------------

SETTINGS
  Each part has its own settings file inside the mod (config/), every
  setting explained:
    tp_purse.json - how much unspent gold is carried over
    tp_equipment.json - which items carry over, the optional limit for each, whether the
      mission's own gear is kept, and the missions that hold or skip them
    tp_blackmarket.json - the number of offers, price range, deal chance, tiers and the items
      on offer
  To change any, create a text file with that name in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "enabled": false } }
  switches that part off (its items are no longer sold or offered). Or open
  the .kpf with a zip tool and copy the whole file there to edit. Changes
  apply the next time a mission or saved game is loaded; mistakes are
  reported in darkscript.log and skipped.

INSTALLING
  1. Copy tfecon.kpf into the game's "mods" folder, e.g.
     ...\steamapps\common\Thief The Dark Project Remastered\mods\
  2. Start the game and open Extras > Mods. Select TFECON under Available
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
- lines from this mod start with [ThiefPurse], [PersistEquip], [BlackMarket].

by Taffer - version 1.1.6
