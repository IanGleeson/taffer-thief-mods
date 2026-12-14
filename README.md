# Taffer's mods for Thief: The Dark Project Remastered

Source for a set of script mods for the Nightdive remaster of Thief: The Dark
Project (Steam). Each pack works on its own. The co-op mod has its own
repository: [taffer-thief-coop](https://github.com/IanGleeson/taffer-thief-coop).

| Pack | File | What it adds |
|---|---|---|
| Taffer's Tools | `tftools.kpf` | Sixteen new tools sold in the shop: Sleep Darts, Smoke Bombs, Flare Arrows, Decoy Bell, Marking Darts, Glass Eye, Grave Dust, Blessed Oil, Votive Candle, Meat Bait, and from Thief II Vine Arrows, Slow-Fall Potion, Flares, Flash Mines, Invisibility Potion and Scouting Orb |
| Taffer's Economy | `tfecon.kpf` | Persistent Purse, Persistent Equipment and the Black Market |
| Music Boxes | `tfmusic.kpf` | Eleven music boxes in the grand houses, each with its own tune |
| Maps and Notes | `tfmaps.kpf` | A map fragment per mission and 33 treasure notes |
| Weapon Wheel+ | `tfwheel.kpf` | Replacement action wheels that also show items added by mods, with small icons for what each one works on (people, creatures, the undead) |
| Taffer's Visuals | `tfvis.kpf` | Night skies, torch smoke and mist over water, and a Rope Arrow with a coil of rope |

## Ways to play

Some packs' settings change how a whole campaign plays. Each pack's README.txt
has the settings for its playthroughs:

- **Taffer's Economy:** The fence's way (default), Easy pickings, Lean years, The old rules with a black market, The smuggler's market, Living off the land, Hard steel, The master's arsenal, A gentleman's trade, Rope from the start
- **Taffer's Tools:** Every tool (default), Thief II's tools, The ghost's kit, Beasts and the dead, Scavenger, Everything at once, Dear and scarce, Master-made, Rough-made
- **Maps and Notes:** Bought or found (default), Find them yourself, Shop only

They can be combined: Lean years, Scavenger and Find them yourself make a hard campaign.

## Installing

Download a `.kpf` from [Releases](https://github.com/IanGleeson/taffer-thief-mods/releases).

1. Copy it into the game's `mods` folder, e.g.
   `...\steamapps\common\Thief The Dark Project Remastered\mods\`
2. Start the game and open Extras > Mods. Select it under Available Mods,
   click Add, then Apply.

Each pack has a README.txt inside with its settings.

## Building

The source sits in a folder inside the game folder
(`Thief The Dark Project Remastered\mods-src`). Python 3:

```
python -I mods-src/build.py check          # syntax-check every script (needs Squirrel 3.1 sq.exe)
python -I mods-src/build.py dist [pack]    # build mods/<file>.kpf
python -I mods-src/build.py dev [pack]     # copy into res/ for testing without a .kpf
python -I mods-src/build.py clean          # remove res/
```

A pack folder (e.g. `tptools`) lists its parts in `bundle.json`. Each part
folder (e.g. `sleepdarts`) holds `sq_scripts`, `dbmods`, `obj`, `snd`,
`intrface` and the rest, as the game expects them. `kpf_names.json` maps
pack folders to release file names. Folders starting with `_` are for
development only and are never packaged. The art for models, pictures and
notes is made by the scripts in `tools/` and each part's `art_src/`.

`routes` (Climbing Routes) and `tpupgrades` are switched off until they are
reworked.
