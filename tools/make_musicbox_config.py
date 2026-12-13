"""Writes the Music Boxes default settings: musicbox/config/tp_musicbox.json.

usage: python -I mods-src/tools/make_musicbox_config.py

Spots come from musicbox/art_src/spot_candidates.json (scanned from the missions the game
loads - mods/t1fixed.kpf - by art_src/tools/mbspots.py + mbrank.py; their "heading" is the
table's long axis, the box's own heading is that - 90). Tunes come from
musicbox/art_src/tunes.json (written by tools/make_music.py).
Bump VERSION whenever the defaults change: players' edited copies are then replaced (and kept
as tp_musicbox.json.old-v<N>).
"""
import json
import os

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(SRC, 'musicbox', 'art_src')
VERSION = 2

# code, mission number, table object, already playing, tune, description
# Dropped 2026-12-13 (user: boxes too close together): A1 (it also floated: the spot is off the
# table's collision shape), S2 and S3 (11-33 ft from S1).
BOXES = [
    ('B1', 2, 92, True, 'lullaby', "Lord Bafford's Manor: the study with the blue banner"),
    ('B2', 2, 62, False, 'elise', "Lord Bafford's Manor: bedroom with paintings"),
    ('A3', 5, 451, True, 'minuet', "Assassins (Ramirez's house): his desk, by the gold"),
    ('S1', 6, 262, True, 'toccata', "The Sword (Constantine's house): leaf wallpaper, carved skull"),
    ('G2', 15, 14, True, 'greensleeves', "Thieves' Guild: cabinet under a lamp"),
    ('G3', 15, 1613, False, 'scarborough', "Thieves' Guild: carved panels by a window"),
    ('G4', 15, 1256, False, 'auldlangsyne', "Thieves' Guild: study with bookshelves"),
    ('H1', 7, 1409, True, 'gymnopedie', "The Haunted Cathedral: abandoned house, painting"),
    ('M1', 16, 1745, False, 'canon', "The Mage Towers: chest of drawers under a lamp"),
    ('C1', 17, 150, True, 'habanera', "Song of the Caverns: opera balcony box"),
    ('C2', 17, 793, False, 'cancan', "Song of the Caverns: musician's room"),
]

HELP = ("Music Boxes settings. To customise, copy this file to Saved Games/Nightdive Studios/Thief Remastered and edit the copy, then restart the mission (boxes are placed when a mission starts; "
        "a saved game keeps the boxes it already has). Box 'pos' is the top of the surface it stands on "
        "(x, y, z in Dark units, feet); 'heading' is the direction of its long side in degrees "
        "(it turns to face the more open side by itself); 'playing': true = already playing when you "
        "arrive; 'tune': one of the names under 'tunes'; 'enabled': false removes a box. 'map' is the "
        "mission file: miss2 Bafford, miss5 Assassins, miss6 Sword, miss7 Haunted Cathedral, miss15 "
        "Thieves' Guild, miss16 Mage Towers, miss17 Song of the Caverns, etc. Tunes are sounds in "
        "snd/SFX: <file>_p (once, winds down; 'seconds' long) and <file>_l; the game only finds sounds whose "
        "name is at most 15 characters long, so 'file' can be at most 13. A box with no table or shelf "
        "right under it is left out, and so is a box closer than minSpacing feet to one placed before it. "
        "Settings: lidSpeed and cylinderSpeed in degrees per second, tuneStartsAt = how far open the lid is (0-1) when the tune "
        "starts, debug = log details to darkscript.log.")


def main():
    spots = json.load(open(os.path.join(ART, 'spot_candidates.json')))
    tunes = json.load(open(os.path.join(ART, 'tunes.json')))
    first = next(iter(tunes))
    lines = ['{', '  "version": %d,' % VERSION, '  "_help": %s,' % json.dumps(HELP),
             '  "settings": { "lidSpeed": 300, "cylinderSpeed": 30, "tuneStartsAt": 0.7, "minSpacing": 65, "debug": false },',
             '  "tunes": {']
    tl = []
    for tid, t in tunes.items():
        tl.append('    %s: { "title": %s, "file": %s, "seconds": %.1f }' % (json.dumps(tid), json.dumps(t['title']), json.dumps(t['file']), t['seconds']))
    lines.append(',\n'.join(tl))
    lines += ['  },', '  "boxes": [']
    bl = []
    for code, miss, obj, playing, tune, desc in BOXES:
        s = next(s for s in spots[str(miss)] if s['obj'] == obj)
        x, y, z = s['pos']
        h = (s['heading'] - 90) % 360
        if tune not in tunes:
            tune = first
        bl.append('    { "where": %s, "map": "miss%d", "pos": [%.2f, %.2f, %.3f], "heading": %.1f, "playing": %s, "tune": %s }'
                  % (json.dumps(code + ' ' + desc), miss, x, y, z, h, 'true' if playing else 'false', json.dumps(tune)))
    lines.append(',\n'.join(bl))
    lines += ['  ]', '}']
    out = os.path.join(SRC, 'musicbox', 'config', 'tp_musicbox.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    json.load(open(out, encoding='utf-8'))          # valid JSON
    print('wrote', out, len(BOXES), 'boxes', len(tunes), 'tunes')


if __name__ == '__main__':
    main()
