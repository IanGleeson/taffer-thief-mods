TAFFER'S ECONOMY  1.6.5
=======================

  Four changes to the shop between missions:
    Persistent Purse     - unspent gold carries over to the next mission
    Persistent Equipment - unused arrows, potions and tools carry over too
    Black Market         - extra, randomly rolled offers each mission
    Shop Goods           - prices, stock and names of the game's own goods
  Each can be switched off on its own (see SETTINGS).
  With Taffer's Engine 1.7.0 or later, the saved gold and the fence's cuts
  sit in boxes beside the shop's Cash instead of as lines in your starting
  gear, and Black Market offers carry a purple ribbon. Both can be switched
  off in Extras > Taffer's Engine > Mods.

--------------------------------------------------------------------------
PERSISTENT PURSE
--------------------------------------------------------------------------
  WHAT IT DOES
    In the original game, gold you don't spend in the shop before a mission is
    lost. With this mod it's kept: whatever you leave unspent is put aside
    and added to the money you have in the next mission's shop.

    - Before each shop the fence takes a cut of the loot you brought out of
      the last mission, for turning it into coin: 40% by default (fenceCut
      in the settings, 0 turns it off). Saved gold is coin already, so it's
      never cut. The shop's starting gear has a "Fence's cut" line.
    - The shop's starting gear has a "Saved gold" line showing how much of
      your cash it is.
    - Missions without a shop keep it safe for the next one that has one.
      Before Escape! the shop screen has nothing for sale, so the loot you
      brought out of Return to the Cathedral, less the fence's cut, is added
      to your saved gold there and turns up in the next shop.
    - Works with an existing campaign: saving starts from your next shop.

--------------------------------------------------------------------------
PERSISTENT EQUIPMENT
--------------------------------------------------------------------------
  WHAT IT DOES
    In the original game, the arrows, potions and tools you didn't use in a
    mission are lost. With this mod they're in the next mission's starting
    gear, less the fence's cut, instead of the arrows, potions and tools the
    mission gives you, so you start with what you carried and what you buy.

    - The fence holds your gear between jobs and keeps 40% of it: 36
      broadheads become 22, 3 become 2, and a single item always comes back.
      The shop's starting gear has a "Fence's cut of gear" line. The share is
      fenceCut in the settings (0 keeps everything).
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
      the better tiers back to later missions or make them rarer, and
      tp_shop.json (Shop Goods) moves an item to another tier.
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
SHOP GOODS
--------------------------------------------------------------------------
  WHAT IT DOES
    The game's own arrows, potions, bombs and mines get the settings the
    new tools have, in tp_shop.json. For each one you can set:
      price        - the shop price (its description shows the new one)
      priceScale   - a percentage of the price, e.g. 150 for half as much
                     again
      shopStack    - how many each shop has
      shopFrom     - the first mission whose shop sells it; shops before
                     it don't, and every shop from it on does
      name         - shown in the shop, on the HUD and on Weapon Wheel+
      description  - the shop's description
      blackMarket  - its Black Market tier and how many come in an offer
      enabled      - false: never sold, offered or found

    - Anything you don't set is as in the original game: each mission's
      shop keeps its own stock. Lord Bafford's sells only water arrows,
      broadheads and healing potions, for instance.
    - shopStack without shopFrom changes only the shops that already sell
      the item (0 takes it off their shelves). With shopFrom, a shop that
      has none of it gets shopStack of them, or a usual stock.
    - allItems sets enabled, shopFrom, shopStack and priceScale for every
      item at once. An item's own settings win over it.
    - Loading a saved game or starting a mission puts the settings into
      effect. Take a setting out and the item is back to the original.
    - Only the shop's stock changes: the missions' own gear and what you
      carry keep their numbers. A new name shows on them too.

    WHAT THE ITEMS DO
    Some of the game's goods also take settings for what they do. The file
    shows each at the game's own value:
      Fire Arrow, Mine    damage (percent of the game's)
      Sword               damage (percent of the game's)
      Mine, Gas Mine      triggerSize: the area that sets an armed mine off
      Gas Arrow, Gas Mine gasRadius: how far the gas reaches
      Flash Bomb          undeadDamage: how hard the flash burns the undead;
                          screenFlash: how long it whites out your screen
      Healing Potion      heal: hit points per potion
      Moss Arrow          seconds a moss patch lasts (up to 32)
      Noisemaker          reach: how far its racket carries
      Rope Arrow          ropeLength
      Speed Potion        speed, turnSpeed and seconds
      Holy Water          seconds the water arrows stay holy (not in co-op)
      Breath Potion       air: share of a full breath

    - lockpickSpeed sets how fast you pick locks (each pin takes 2 seconds
      in the game). Locks that need their key still need it.
    - While a Speed Potion or Holy Water works, an icon shows in the row
      right of the light gem, beside Taffer's Tools' icons, and flickers
      out over its last seconds (showIcons in the settings).

    - The game's own data is changed only while a setting differs from the
      game's value, and is put back the next time a game is loaded.
    - The gas, Speed Potion, Holy Water and Breath Potion settings work
      through copies of the game's own scripts, made to behave the same.
      Those copies are only used while such a setting is changed.
    - Before taking Taffer's Economy out in the middle of a campaign, set
      these back (or switch this part off) and load your game once.

--------------------------------------------------------------------------

WAYS TO PLAY
  The settings can make quite different campaigns. For one of these, put
  what's shown into text files with those names in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  (see SETTINGS).

  The fence's way (the default: nothing to change)
    Unspent gold carries over in full. The fence keeps 40% of the loot you
    bring out and of each item you have left. Each mission's own arrows,
    potions and tools are taken out, so you start with what you kept and
    what you buy (the first mission you play with the mod, and the one
    after Training, keep theirs).

  Easy pickings
    The fence takes nothing, and the mission's own gear is added to what
    you carry.
      tp_purse.json
        { "settings": { "fenceCut": 0 } }
      tp_equipment.json
        { "settings": { "fenceCut": 0, "missionGear": true } }

  Lean years
    The fence keeps half. Only a few of each item carry over (the itemCaps
    list). The Black Market's better tiers come later, and tier 3 is six
    times rarer than tier 1.
      tp_purse.json
        { "settings": { "fenceCut": 50 } }
      tp_equipment.json
        { "settings": { "fenceCut": 50, "capItems": true } }
      tp_blackmarket.json
        {
          "settings": {
            "tierFrom": ["Bafford", "Bonehoard", "Thieves' Guild"],
            "tierWeights": [6, 3, 1]
          }
        }

  The old rules, with a black market
    Unspent gold and leftover gear are lost after each mission, as in the
    original game, and the fence takes no cut. The Black Market still
    turns up.
      tp_purse.json
        { "settings": { "enabled": false } }
      tp_equipment.json
        { "settings": { "enabled": false } }

  The smuggler's market
    The regular shop sells none of the game's own goods. The Black Market
    comes every mission with five to seven offers, at anywhere from 70% to
    160% of the usual price, and broadheads are among what it can offer.
      tp_shop.json
        {
          "settings": {
            "allItems": { "shopFrom": 99 },
            "items": {
              "Broadhead": { "blackMarket": { "tier": 1, "min": 5, "max": 10 } }
            }
          }
        }
      tp_blackmarket.json
        {
          "settings": {
            "minOffers": 5,
            "maxOffers": 7,
            "priceMinPercent": 70,
            "priceMaxPercent": 160
          }
        }

  Living off the land
    None of the game's own goods are sold, and the Black Market never
    comes. Each mission starts with its own arrows and potions plus
    everything you brought out of the last one, and the fence keeps none
    of it. With Taffer's Tools the tools are still sold.
      tp_shop.json
        { "settings": { "allItems": { "shopFrom": 99 } } }
      tp_blackmarket.json
        { "settings": { "enabled": false } }
      tp_equipment.json
        { "settings": { "fenceCut": 0, "missionGear": true } }

  Hard steel
    Fire arrows and mines do two thirds of their damage, gas clouds reach
    half as far, healing potions give back 3 hit points instead of 4, and
    the game's own goods cost a quarter more.
      tp_shop.json
        {
          "settings": {
            "allItems": { "priceScale": 125 },
            "items": {
              "FireArr": { "damage": 67 },
              "Mine": { "damage": 67 },
              "GasArrow": { "gasRadius": 3.25 },
              "GasMine": { "gasRadius": 3.25 },
              "HealingPotion": { "heal": 3 }
            }
          }
        }

  The master's arsenal
    Fire arrows and mines do half as much damage again, gas clouds reach
    10 feet, healing potions give back 6 hit points, speed potions last 15
    seconds and holy water a minute (in co-op it keeps the game's 30
    seconds), locks pick twice as fast, and the game's own goods cost a
    quarter less.
      tp_shop.json
        {
          "settings": {
            "allItems": { "priceScale": 75 },
            "lockpickSpeed": 200,
            "items": {
              "FireArr": { "damage": 150 },
              "Mine": { "damage": 150 },
              "GasArrow": { "gasRadius": 10 },
              "GasMine": { "gasRadius": 10 },
              "HealingPotion": { "heal": 6 },
              "SpeedPotion": { "seconds": 15 },
              "HolyH2O": { "seconds": 60 }
            }
          }
        }

  A gentleman's trade
    Broadheads, fire arrows and mines are never sold, and the sword does
    half its damage. Gas arrows cost 350 and moss arrows 75. Any the
    missions leave lying about can still be picked up.
      tp_shop.json
        {
          "settings": {
            "items": {
              "Broadhead": { "enabled": false },
              "FireArr": { "enabled": false },
              "Mine": { "enabled": false },
              "Sword": { "damage": 50 },
              "GasArrow": { "price": 350 },
              "EarthArrow": { "price": 75 }
            }
          }
        }

  Clean hands
    Priced for Expert, where you may not kill people. Anything that knocks
    a guard out or destroys the undead costs far more and is scarce; the
    rest keeps its usual price. Gas arrows cost 800 and gas mines 700.
    Flashbombs cost 450 and flash mines 400, since a blinded guard is easy
    to blackjack, and sleep darts 400. Fire arrows cost 600, mines 500 and
    broadheads 50. Holy water costs 450, and flare arrows and blessed oil
    400 each. The Votive Candle comes down to 150, the noisemaker to 175
    and moss arrows to 100. A shop that sells them has one of each at
    most, except two sleep darts, holy waters, flare arrows and flasks of
    oil, and eight broadheads. The Black Market offers them less often.
    The tools' prices need Taffer's Tools.
      tp_shop.json
        {
          "settings": {
            "items": {
              "Broadhead": { "price": 50, "shopStack": 8 },
              "FireArr": {
                "price": 600,
                "shopStack": 1,
                "blackMarket": { "tier": 3, "min": 1, "max": 1 }
              },
              "Mine": {
                "price": 500,
                "shopStack": 1,
                "blackMarket": { "tier": 3, "min": 1, "max": 1 }
              },
              "GasArrow": {
                "price": 800,
                "shopStack": 1,
                "blackMarket": { "tier": 3, "min": 1, "max": 1 }
              },
              "GasMine": {
                "price": 700,
                "shopStack": 1,
                "blackMarket": { "tier": 3, "min": 1, "max": 1 }
              },
              "Flashbomb": {
                "price": 450,
                "shopStack": 1,
                "blackMarket": { "tier": 3, "min": 1, "max": 1 }
              },
              "HolyH2O": {
                "price": 450,
                "shopStack": 2,
                "blackMarket": { "tier": 2, "min": 1, "max": 1 }
              },
              "Noise": { "price": 175 },
              "EarthArrow": { "price": 100 }
            }
          }
        }
      tp_tools.json
        {
          "settings": {
            "tools": {
              "TP_SleepDart": {
                "price": 400,
                "shopStack": 2,
                "blackMarket": { "tier": 2, "min": 1, "max": 2 }
              },
              "TP_FlashMine": {
                "price": 400,
                "shopStack": 1,
                "blackMarket": { "tier": 3, "min": 1, "max": 1 }
              },
              "TP_FlareArrow": {
                "price": 400,
                "shopStack": 2,
                "blackMarket": { "tier": 2, "min": 1, "max": 1 }
              },
              "TP_BlessedOil": {
                "price": 400,
                "shopStack": 2,
                "blackMarket": { "tier": 2, "min": 1, "max": 1 }
              },
              "TP_Votive": { "price": 150 }
            }
          }
        }
      tp_blackmarket.json
        { "settings": { "tierWeights": [6, 3, 1] } }

  Rope from the start
    Every shop sells rope arrows from Lord Bafford's Manor on, four at a
    time. Lord Bafford's and Cragscleft's shops sell none in the original
    game.
      tp_shop.json
        {
          "settings": {
            "items": { "RopeArrow": { "shopFrom": "Bafford", "shopStack": 4 } }
          }
        }

SETTINGS
  Each part has its own settings file inside the mod (config/), every
  setting explained:
    tp_purse.json - how much unspent gold is carried over and the fence's cut of your loot
    tp_equipment.json - how much of each item is kept, which items carry over, the optional limit for each, whether the
      mission's own gear is kept, and the missions that hold or skip them
    tp_blackmarket.json - the number of offers, price range, deal chance and when each tier
      can be offered
    tp_shop.json - for each of the game's own goods: its price, how many each shop has,
      the first mission whose shop sells it, its name and description, the
      Black Market's offer, and for some what they do (damage, gas reach,
      healing, rope length, the potions)
  To change any, create a text file with that name in
    %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\
  holding only what you want to change, for example
    { "settings": { "enabled": false } }
  switches that part off (Shop Goods off: the game's own goods are as in
  the original game). Or open the .kpf with a zip tool and copy the
  whole file there to edit. Changes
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

MORE MODS
  One of a set of mods by Taffer. Each works on its own.

--------------------------------------------------------------------------
For Thief: The Dark Project Remastered (Nightdive Studios), original
campaign. Fan missions should work but haven't been tested.
Problems? The game's script log is
  %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
- lines from this mod start with [PersistentPurse], [PersistentEquipment], [BlackMarket], [ShopGoods].
For more detail, put a file called tp_debug.txt (it can be empty) in
that same folder and load a mission or saved game: every one of
Taffer's mods then writes what it is doing. Delete the file when done.

by Taffer - version 1.6.5
