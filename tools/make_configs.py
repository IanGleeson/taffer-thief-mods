"""Writes the first default settings file config/<name>.json for a NEW item/economy mod
(the Music Boxes file comes from tools/make_musicbox_config.py).

usage: python -I mods-src/tools/make_configs.py [--force] [package ...]

The shipped config files are edited by hand once they exist: they are the defaults, and the
READMEs take prices from them. So this only writes a file that isn't there yet; --force
overwrites one. Add the new mod's entry to CONFIGS, run it once, then edit the JSON itself.

The values must match the defaults in the mod's script (its SETTINGS table lists the names it
accepts; build.py check compares "price" with the script's PRICE). A file of the same name in
Saved Games/Nightdive Studios/Thief Remastered is laid over the mod's file key by key, so
players only write what they change.
"""
import json
import os
import sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ABOUT = ("To change these settings, put a file with this name in "
         "Saved Games/Nightdive Studios/Thief Remastered containing only what you want to change, "
         "e.g. { \"settings\": { \"price\": 50 } }. You can also copy this whole file there and edit it. "
         "Mistakes are reported in darkscript.log in that folder and skipped. Settings take effect "
         "when a mission (or saved game) is loaded.")

MISSIONS = ("Missions can be given by name or campaign position: 1 Training, 2 Bafford, 3 Cragscleft, "
            "4 Bonehoard, 5 Assassins, 6 Thieves' Guild, 7 Sword, 8 Haunted Cathedral, 9 Mage Towers, "
            "10 Lost City, 11 Song of the Caverns, 12 Undercover, 13 Return to the Cathedral, 14 Escape, "
            "15 Strange Bedfellows, 16 Maw of Chaos.")

# (package folder, file name): [(setting, default, help text), ...]  e.g.
#   ('sleepdarts', 'tp_sleepdarts.json'): [
#       ('enabled', True, "false switches this part off without removing the mod."),
#       ('price', 150, "Price of one dart."),
#       ('shopFrom', 3, "First mission whose shop sells them. " + MISSIONS),
#   ],
CONFIGS = {
}


def dump(v):
    return json.dumps(v, ensure_ascii=False)


def main():
    args = sys.argv[1:]
    force = '--force' in args
    only = [a for a in args if a != '--force']
    for (pkg, name), items in CONFIGS.items():
        if only and pkg not in only:
            continue
        out = os.path.join(SRC, pkg, 'config', name)
        if os.path.exists(out) and not force:
            print('kept', os.path.relpath(out, SRC), '(exists; edit it by hand, or --force)')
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
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
        json.load(open(out, encoding='utf-8'))
        print('wrote', os.path.relpath(out, SRC))


if __name__ == '__main__':
    main()
