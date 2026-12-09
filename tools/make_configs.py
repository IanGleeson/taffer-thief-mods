"""Writes the default settings files config/<name>.json for the item/economy mods
(the Music Boxes file comes from tools/make_musicbox_config.py).

usage: python -I mods-src/tools/make_configs.py [package ...]

The values here must match the defaults in each mod's script (its SETTINGS table lists the
names it accepts). A file of the same name in Saved Games/Nightdive Studios/Thief Remastered
is laid over the mod's file key by key, so players only write what they change.
"""
import json
import os

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ABOUT = ("To change these settings, put a file with this name in "
         "Saved Games/Nightdive Studios/Thief Remastered containing only what you want to change, "
         "e.g. { \"settings\": { \"price\": 50 } } - or copy this whole file there and edit it. "
         "Mistakes are reported in darkscript.log in that folder and skipped. Settings take effect "
         "when a mission (or saved game) is loaded.")

MISSIONS = ("Missions can be given by name or campaign position: 1 Training, 2 Bafford, 3 Cragscleft, "
            "4 Bonehoard, 5 Assassins, 6 Thieves' Guild, 7 Sword, 8 Haunted Cathedral, 9 Mage Towers, "
            "10 Lost City, 11 Song of the Caverns, 12 Undercover, 13 Return to the Cathedral, 14 Escape, "
            "15 Strange Bedfellows, 16 Maw of Chaos.")

CONFIGS = {
    ('thiefpurse', 'tp_purse.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('carryPercent', 100, "How much of your unspent shop gold is carried to the next shop, in percent (0-1000)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('blackmarket', 'tp_blackmarket.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('chancePercent', 100, "Chance that the Black Market turns up in a mission, in percent."),
        ('minOffers', 2, "Fewest offers."),
        ('maxOffers', 4, "Most offers."),
        ('priceMinPercent', 80, "Cheapest an offer can be, as a percentage of the item's normal price."),
        ('priceMaxPercent', 140, "Dearest an offer can be."),
        ('luckyDealPercent', 10, "Chance that one offer is a half-price deal."),
        ('label', "Black Market", "Tag added to the offers' names."),
        ('dealLabel', "Black Market Deal", "Tag on a half-price deal."),
        ('tierFrom', ["Bafford", "Bonehoard", "Thieves' Guild"], "Missions from which tier 1, 2 and 3 items can be offered. " + MISSIONS),
        ('tierWeights', [6, 3, 1], "How likely tier 1, 2 and 3 items are, relative to each other."),
        ('items', [
            {"item": "Water", "tier": 1, "min": 2, "max": 4, "price": 50, "name": "Water Arrow", "desc": "Douses torches and washes away blood."},
            {"item": "EarthArrow", "tier": 1, "min": 1, "max": 2, "price": 125, "name": "Moss Arrow", "desc": "Grows a patch of moss on impact that muffles your footsteps."},
            {"item": "AirPotion", "tier": 1, "min": 1, "max": 1, "price": 125, "name": "Breath Potion", "desc": "Gives you an extra few seconds of air underwater."},
            {"item": "Noise", "tier": 1, "min": 1, "max": 2, "price": 250, "name": "Noisemaker Arrow", "desc": "Makes a racket on impact, drawing guards away."},
            {"item": "HealingPotion", "tier": 1, "min": 1, "max": 1, "price": 250, "name": "Healing Potion", "desc": "Restores lost health."},
            {"item": "RopeArrow", "tier": 1, "min": 1, "max": 2, "price": 200, "name": "Rope Arrow", "desc": "Fires a climbable rope into wood or other soft surfaces."},
            {"item": "Flashbomb", "tier": 2, "min": 1, "max": 2, "price": 200, "name": "Flash Bomb", "desc": "Blinds enemies who are looking at the flash."},
            {"item": "HolyH2O", "tier": 2, "min": 1, "max": 1, "price": 200, "name": "Holy Water", "desc": "Blessed water, deadly to the undead."},
            {"item": "FireArr", "tier": 2, "min": 1, "max": 2, "price": 300, "name": "Fire Arrow", "desc": "Explodes on impact, damaging its target and lighting torches."},
            {"item": "Mine", "tier": 2, "min": 1, "max": 1, "price": 350, "name": "Mine", "desc": "Explodes when something walks over it."},
            {"item": "GasArrow", "tier": 3, "min": 1, "max": 1, "price": 500, "name": "Gas Arrow", "desc": "Bursts into a cloud of knockout gas on impact."},
            {"item": "SpeedPotion", "tier": 3, "min": 1, "max": 1, "price": 500, "name": "Speed Potion", "desc": "Lets you move much faster for a short time."},
            {"item": "GasMine", "tier": 3, "min": 1, "max": 1, "price": 650, "name": "Gas Mine", "desc": "Releases knockout gas when something walks over it."},
        ], "The game's own items the Black Market can offer: item = the game's archetype name; tier; min/max = how many per offer; "
           "price = normal price (offers swing around it); name/desc are used if the game's own text can't be read. "
           "Items from the other mods (Sleep Darts, Smoke Bombs, Rope Upgrades) are added by those mods."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('sleepdarts', 'tp_sleepdarts.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('price', 90, "Price per dart."),
        ('shopFrom', "Cragscleft", "First mission whose regular shop sells them. " + MISSIONS),
        ('shopStack', 4, "Darts for sale in each shop."),
        ('worksUpToAlert', 1, "Highest alert level a guard can be at and still be knocked out: 0 = only completely calm, "
                              "1 = has heard something (default), 2 = searching, 3 = even in combat."),
        ('knockoutPower', 6.0, "Strength of the knockout (the blackjack's is 6)."),
        ('name', "Sleep Dart", "Name shown in the shop and on the HUD."),
        ('description', "A needle dart carrying a vial of sleeping draught. Silently knocks out anyone who hasn't noticed "
                        "something is wrong - but does nothing to a guard who is searching or alert.", "Shop description."),
        ('blackMarket', {"tier": 1, "min": 2, "max": 3}, "With the Black Market mod: tier and darts per offer (offered only before the regular shop sells them)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('ropeupgrades', 'tp_ropeupgrades.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('ropeLength', 45.0, "Rope length with Longer Ropes, in feet (the game's own is 30)."),
        ('longerRopes', {"price": 600, "shopFrom": "Bonehoard", "blackMarketTier": 1}, "Longer Ropes: price, first mission whose shop sells it, Black Market tier. " + MISSIONS),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('smokebombs', 'tp_smokebombs.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('price', 225, "Price per bomb."),
        ('shopFrom', "Bonehoard", "First mission whose regular shop sells them. " + MISSIONS),
        ('shopStack', 2, "Bombs for sale in each shop."),
        ('seconds', 10.0, "How long the cloud lasts."),
        ('radius', 4.0, "Cloud radius in feet (the smoke you see grows or shrinks with it)."),
        ('height', 7.0, "Cloud height in feet."),
        ('blindsFrom', 5.0, "A guard closer than this many feet to you isn't blinded by the smoke between you."),
        ('rollTimeout', 4.0, "Seconds after landing before the bomb bursts even if it's still rolling."),
        ('burstSound', "steam_puff", "Sound played when it bursts (a game sound name, or \"\" for none)."),
        ('particles', 180, "Smoke particles per emitter (5 emitters) - fewer is lighter on slow PCs."),
        ('particleSize', 2.2, "Size of each smoke puff, in feet."),
        ('particleAlpha', 110, "How opaque each puff is, 0-255."),
        ('particlesLit', False, "true = the smoke takes the level's lighting (darker in dark places)."),
        ('name', "Smoke Bomb", "Name shown in the shop and on the HUD."),
        ('description', "Bursts into a thick cloud of smoke. For ten seconds guards can't see into, out of or through it, "
                        "and inside it you're as hidden as in a dark corner - but they can still hear you, and spot you up close.",
         "Shop description."),
        ('blackMarket', {"tier": 1, "min": 1, "max": 2}, "With the Black Market mod: tier and bombs per offer (offered only before the regular shop sells them)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('flarearrows', 'tp_flarearrows.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('price', 150, "Price per arrow."),
        ('shopFrom', "Bonehoard", "First mission whose regular shop sells them. " + MISSIONS),
        ('shopStack', 3, "Arrows for sale in each shop."),
        ('seconds', 10.0, "How long a flare burns."),
        ('brightness', 800, "How bright it burns (a fire arrow's glow is 40; 1500 is blinding)."),
        ('lightRadius', 40.0, "How far its light reaches, in feet."),
        ('flicker', 0.12, "How much the light wavers (0 = steady)."),
        ('burnUndead', True, "Undead in its light burn."),
        ('burnRange', 25.0, "Undead within this many feet, with nothing solid in between, burn."),
        ('burnSeconds', 10.0, "Seconds in the light that kill any undead, whatever its health."),
        ('sparks', "SparkShower", "The game's effect used for the sparks (\"\" for none)."),
        ('sound', "torch_flame", "Sound while it burns (a game sound name, or \"\" for none)."),
        ('igniteSound', "garfire_sm", "Sound when it ignites."),
        ('name', "Flare Arrow", "Name shown in the shop and on the HUD."),
        ('description', "Tipped with a magnesium flare that ignites where it lands and burns blinding white for ten seconds, "
                        "lighting up everything around it - you included. The undead caught in its light burn away.", "Shop description."),
        ('blackMarket', {"tier": 1, "min": 1, "max": 2}, "With the Black Market mod: tier and arrows per offer (offered only before the regular shop sells them)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('decoybell', 'tp_decoybell.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('price', 100, "Price per bell."),
        ('shopFrom', "Cragscleft", "First mission whose regular shop sells them. " + MISSIONS),
        ('shopStack', 3, "Bells for sale in each shop."),
        ('rollDistance', 40.0, "How far it is kept rolling after it lands, in feet (it then slows to a stop). 0 = only as far as it goes by itself."),
        ('rollSpeed', 14.0, "How fast it rolls, in feet per second."),
        ('ringSeconds', 4.0, "How long it rings once it stops (the bell sound itself lasts about 5 seconds)."),
        ('lureEvery', 2.0, "While it rings, guards in earshot are called this often (seconds)."),
        ('lureSchema', "noisemaker", "The game sound the guards are told about (the Noisemaker arrow's). It's started and silenced at once: "
                                     "you only hear the bell. Another game sound that guards react to can be named instead."),
        ('ringSound', "tpbell_ring", "What you hear when it rings (snd/SFX/<name>.ogg; \"\" for none)."),
        ('bumpSound', "tpbell_bump", "Soft knock when it lands or hits something - only you hear it (\"\" for none)."),
        ('name', "Decoy Bell", "Name shown in the shop and on the HUD."),
        ('description', "A brass bell-ball with a clockwork striker. Throw it and it rolls a long way without a sound; once it stops "
                        "it rings for a few seconds, and guards who hear it come to investigate. Single use.", "Shop description."),
        ('blackMarket', {"tier": 1, "min": 1, "max": 2}, "With the Black Market mod: tier and bells per offer (offered only before the regular shop sells them)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('markingdarts', 'tp_markingdarts.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('price', 40, "Price per dart."),
        ('shopFrom', "Bafford", "First mission whose regular shop sells them. " + MISSIONS),
        ('shopStack', 5, "Darts for sale in each shop."),
        ('markSeconds', 180.0, "How long a marked creature shows, in seconds."),
        ('sting', True, "The hit makes the guard briefly suspicious (he looks round but doesn't search)."),
        ('stingSound', "arrow_body", "The game sound he reacts to (a \"minor anomaly\" one keeps it to suspicion)."),
        ('stingAudible', True, "You hear the sting too (false: only he does)."),
        ('name', "Marking Dart", "Name shown in the shop and on the HUD."),
        ('description', "A pen-nib dart dipped in purple phosphor paste. Hit a guard and for three minutes you can see where he is, "
                        "even through walls - but he feels the sting.", "Shop description."),
        ('blackMarket', {"tier": 1, "min": 2, "max": 4}, "With the Black Market mod: tier and darts per offer (offered only before the regular shop sells them)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('listeningcone', 'tp_listeningcone.json'): [
        ('enabled', False, "Off by default, because the cone lets you hear guards through walls. Set it to true to have the cone sold in the shop."),
        ('price', 300, "Price (sold for each mission, like other equipment)."),
        ('shopFrom', "Cragscleft", "First mission whose regular shop sells it. " + MISSIONS),
        ('reach', 3.0, "How close (feet) a wall or door must be in front of you to listen through it."),
        ('hearing', 45.0, "How far (feet) you can hear creatures."),
        ('settle', 0.8, "Seconds of listening before you can tell where they are."),
        ('linger', 3.0, "Seconds the markers stay after you stop listening."),
        ('moveLimit', 0.4, "Feet you can drift before listening stops."),
        ('name', "Listening Cone", "Name shown in the shop and on the HUD."),
        ('description', "A brass ear-trumpet. Put it to a wall or door and hold the item key to hear who's beyond - and where. "
                        "Keep still while you listen.", "Shop description."),
        ('blackMarket', {"tier": 1, "min": 1, "max": 1}, "With the Black Market mod: tier and count per offer (offered only before the regular shop sells it)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('glasseye', 'tp_glasseye.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('price', 350, "Price (sold for each mission, like other equipment)."),
        ('shopFrom', "Bonehoard", "First mission whose regular shop sells it. " + MISSIONS),
        ('eyeHeight', 0.6, "Feet above where the eye rests that its view is taken from."),
        ('moveLimit', 0.3, "Feet you can drift before the view comes back to you."),
        ('guardsTakeIt', True, "A guard who sees the eye lying about walks over and puts it on his belt (false: guards ignore it)."),
        ('spotDistance', 25.0, "Guards further away than this (feet) ignore it; 0 = no limit. Guards notice it with their own eyes, like the player in light."),
        ('spotLight', 0.15, "How lit the eye must be for a guard to notice it, from 0 (pitch dark) to 1 (bright). Around 0.15 is a dim corner; 0 lets them see it in darkness."),
        ('guardSpeaks', True, "He says one of his own \"What's this?\" lines when he notices it. Drunk guards never notice it."),
        ('name', "Glass Eye", "Name shown in the shop and on the HUD."),
        ('description', "A copper-cased scrying eye. Throw it, then use 'Glass Eye: Look' to see what it sees; moving brings "
                        "your view back. Pick it up again when you're done. A guard who spots it will take it, so you may have to pick his pocket.", "Shop description."),
        ('blackMarket', {"tier": 2, "min": 1, "max": 1}, "With the Black Market mod: tier and count per offer (offered only before the regular shop sells it)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('slowfall', 'tp_slowfall.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('price', 150, "Price per potion."),
        ('shopFrom', "Cragscleft", "First mission whose regular shop sells it. " + MISSIONS),
        ('shopStack', 2, "Potions for sale in each shop."),
        ('seconds', 30.0, "How long one potion lasts, in seconds. Drinking another while one works starts the time again."),
        ('gravity', 0.5, "Gravity while it works (1 = normal). Lower means higher jumps and slower falls."),
        ('maxFallSpeed', 8.0, "You can't fall faster than this, in feet per second (falls start to hurt at about 30). 0 = no limit."),
        ('warnSeconds', 5.0, "For this many seconds before it wears off, the HUD feather flickers and fades."),
        ('drinkSound', "potion_air", "Game sound played when you drink it (\"\" for none)."),
        ('iconX', 52.0, "HUD feather position: right of the screen's centre, in HUD units (the HUD is 480 units tall)."),
        ('iconY', 16.0, "HUD feather position: up from the bottom of the screen."),
        ('iconSize', 26.0, "HUD feather size."),
        ('name', "Slow-Fall Potion", "Name shown in the shop and on the HUD."),
        ('description', "A pale, cloudy draught with a feather tied at the neck. For thirty seconds after you drink it you fall "
                        "slowly, land without harm and jump higher. The feather by the light gem fades as it wears off.", "Shop description."),
        ('blackMarket', {"tier": 1, "min": 1, "max": 2}, "With the Black Market mod: tier and potions per offer (offered only before the regular shop sells them)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('vinearrows', 'tp_vinearrows.json'): [
        ('enabled', True, "false switches this part off (its items aren't sold or offered) without removing the mod."),
        ('price', 300, "Price per arrow."),
        ('shopFrom', "Bonehoard", "First mission whose regular shop sells them. " + MISSIONS),
        ('shopStack', 3, "Arrows for sale in each shop."),
        ('surfaces', ["MatStone", "MatTile", "MatMetal"], "Surfaces a vine catches on, besides the wood and earth any rope arrow catches on "
                                                         "(the game's material names: MatStone, MatTile, MatMetal, MatGlass, MatCeramic)."),
        ('vineLook', True, "The rope it drops looks like a vine (false: an ordinary rope)."),
        ('name', "Vine Arrow", "Name shown in the shop and on the HUD."),
        ('description', "A rope arrow with a coil of tough vine behind an iron hook. It catches in stone, tile and metal as well as "
                        "wood, and drops a vine you can climb.", "Shop description."),
        ('blackMarket', {"tier": 1, "min": 1, "max": 2}, "With the Black Market mod: tier and arrows per offer (offered only before the regular shop sells them)."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('levelfinds', 'tp_levelfinds.json'): [
        ('enabled', True, "false: none of the tools turn up in the missions."),
        ('perMission', 1.0, "How many finds a mission has on average (each one a few of a single tool)."),
        ('maxPerMission', 2, "The most finds in one mission."),
        ('fromMission', "Bafford", "First mission with finds. " + MISSIONS),
        ('items', {"TP_SleepDart": {"weight": 3, "min": 2, "max": 3}, "TP_MarkDart": {"weight": 2, "min": 2, "max": 3},
                   "TP_FlareArrow": {"weight": 2, "min": 1, "max": 2}, "TP_VineArrow": {"weight": 2, "min": 1, "max": 2},
                   "TP_SmokeBomb": {"weight": 2, "min": 1, "max": 1}, "TP_DecoyBell": {"weight": 2, "min": 1, "max": 1},
                   "TP_SlowFall": {"weight": 2, "min": 1, "max": 1}, "TP_GlassEye": {"weight": 1, "min": 1, "max": 1},
                   "TP_ListenCone": {"weight": 1, "min": 1, "max": 1}},
         "Per tool: weight = how often it's the one found, compared with the others (0 = never); min/max = how many. Only tools that are switched on are ever found."),
        ('debug', False, "Log details to darkscript.log."),
    ],
    ('weaponwheel', 'tp_weaponwheel.json'): [
        ('selectWith', "cursor", "\"cursor\": point the mouse cursor at an item (default). \"look\": the view stays in mouse-look "
                                 "and you lean the mouse towards an item (the view's tilt may shift slightly)."),
        ('cursorDeadZone', 40, "\"cursor\": nothing is picked while the cursor is this close to the centre (wheel units; the ring is 162 out)."),
        ('snapDegrees', 30, "\"look\": pick the nearest item within this many degrees."),
        ('lookGain', 0.3, "\"look\": how far a degree of mouse movement leans the pointer."),
        ('lookDeadZone', 0.35, "\"look\": how far you must lean (0-1) before anything is picked."),
        ('spinMsPerFrame', 42, "Speed of the highlighted item's revolve: milliseconds per frame (48 frames per turn)."),
        ('dimAlpha', 70, "How visible items you don't carry are, 0-255."),
        ('namesUpTo', 12, "With more items than this on a wheel, only the highlighted item's name is shown."),
        ('showPointer', False, "Show the gold arrowhead in the middle (the cursor already does its job)."),
        ('labelColour', [214, 208, 196], "Item names [red, green, blue]."),
        ('highlightColour', [255, 255, 255], "The highlighted item's name."),
        ('dimColour', [96, 96, 96], "Names of items you don't carry."),
        ('descriptionColour', [232, 228, 220], "The description line."),
        ('debug', False, "Log details to darkscript.log."),
    ],
}


def dump(v):
    return json.dumps(v, ensure_ascii=False)


def main():
    import sys
    only = sys.argv[1:]                 # package names: write only these (the rest may have been edited by hand)
    for (pkg, name), items in CONFIGS.items():
        if only and pkg not in only:
            continue
        lines = ['{', '  "_about": %s,' % dump(ABOUT), '  "_help": {']
        lines.append(',\n'.join('    %s: %s' % (dump(k), dump(h)) for k, v, h in items))
        lines += ['  },', '  "settings": {']
        body = []
        for k, v, h in items:
            if isinstance(v, list) and v and isinstance(v[0], dict):
                inner = ',\n'.join('      ' + dump(x) for x in v)
                body.append('    %s: [\n%s\n    ]' % (dump(k), inner))
            else:
                body.append('    %s: %s' % (dump(k), dump(v)))
        lines.append(',\n'.join(body))
        lines += ['  }', '}']
        out = os.path.join(SRC, pkg, 'config', name)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
        json.load(open(out, encoding='utf-8'))
        print('wrote', os.path.relpath(out, SRC))


if __name__ == '__main__':
    main()
