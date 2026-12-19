"""Write every map page (A and B) + scrap note into mods-src/mapfragments, and the FRAGMENTS table into
sq_scripts/tp_mapfragments.nut. Page A = map page 0 (sold), page B = MF.B_PAGE[n] (found)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapfiles as MF
from PIL import Image

import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../..')).replace('\\', '/') + '/'  # this checkout's mods-src
PKG = MODS + r'mapfragments/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pages')   # the finished pages (out/ copied here)

F = {  # page A, n: (page png, title, shop description, scrap note, spot[, False = not sold in the shop])
 1:  ('m1_frag', 'The Sparring Yard', "A novice's sketch of the sparring yard and the rooms past the portcullis.",
      "A novice's sketch on the back of a lesson sheet: the sparring yard, the porch, and the rooms behind the portcullis that novices aren't allowed into.", '[-122.2, 197.6, 10.58, 0]'),
 2:  ('m2_frag', 'The Street and the Drains', "A rat-catcher's plan of the street round Lord Bafford's manor and the drains under it.",
      "Drawn in grease pencil on the back of a rat-catcher's handbill: the street round Lord Bafford's manor, the drains under it and their iron lids, and the well that goes down to the water under the house.", '[-15.0, -160.0, -8.0, 0, "floor"]'),
 3:  ('m3_frag', 'The Cragscleft Mines', "The mine under Cragscleft, drawn by the foreman of the last crew that worked it.",
      "Pencilled on the back of an ore tally from the mine office: the old quarry and the mine levels below the works. The man who drew it was foreman of the hired crew that dug there until the dead got up.", '[514.1, 138.4, -143.36, 0]'),
 4:  ('m4_frag', 'The Upper Vaults', "The Hammer masons' survey of the gate and the upper vaults of the Halls of Echoing Repose.",
      "A copy of the Hammer masons' own survey, made when the halls were built: the gate on the hill, the stair down and the upper vaults, north and south, with every tomb drawn in.", '[350.0, 128.0, 104.0, 0, "floor"]'),
 5:  ('m5_frag', "The Night Watch's Beat", "A night watchman's beat plan of the streets from New Market up to Hightowne.",
      "A City Watch beat plan, filled in by the watchman who walked it: the streets from New Market up through the Old Quarter and Riverside to Hightowne, and every lamp post on the way. The big house at the end is only drawn from outside.", '[150.0, -110.0, 24.0, 0, "floor"]'),
 6:  ('m6_frag', "Constantine's Ground Floor", "A thief's plan of Constantine's ground floor and the gardens round it.",
      "The ground floor of Constantine's house and its gardens in brown ink on blue paper, by a thief who got lost in there.", '[309.8, -85.8, -69.42, 0]'),
 7:  ('m7_frag', 'De Perrin Street', "A copy of the Census Bureau's plan of the houses round De Perrin Street, with a thief's warnings written on it.",
      "A copy of the Census Bureau's plan of the houses round De Perrin Street, inside and out. A thief has written warnings over it.", '[355.0, -480.0, -60.0, 120, "floor"]'),
 9:  ('m9_frag', 'The Old City', "An explorer's map of the old city under the ruins, brushed on the back of a glyph map.",
      "An explorer's map of the old city under the ruins, brushed in black ink on the back of a glyph map: its quarters, the way in and the way out, and what lives where.", '[-156.5, 129.0, 172.5, 0, "floor"]'),
 10: ('m10_frag', 'The Temple Crypts', "A former novice's crib of the crypts under the temple.",
      "A crib written out by a novice who left the order: the crypts beneath the temple, and how to walk them without being stopped. Across the top it says to burn it.", '[-150.6, -36.2, -32.42, 0]'),
 11: ('m11_frag', 'The Winter Passages', 'The passages under the cloister that the brothers used when the snow was deep.',
      "A brother's plan of the winter passages under the cloister, drawn before the cathedral was shut.", '[-75.4, 40.2, -9.42, 90]'),
 12: ('m12_frag', 'Under the Mansion', "The caves under Constantine's mansion, where the beasts live.",
      "Scrawled on a page torn from one of the beasts' books: the caves under the mansion.", '[49.0, 121.0, -62.0, 0, "floor"]'),
 13: ('m13_frag', 'The West Streets', "A novice's plan of the west way into the Hammer temple, drawn after the beasts took it.",
      "Drawn by a Hammerite novice who got out when the beasts took the temple: the west way in, the graveyard and the streets beside it. There is blood on one corner.", '[-137.5, -33.2, -32.43, 0]'),
 14: ('m14_frag', 'The Maw', "A leaf from a scholar's journal: the way down through the Maw, as far as he got.",
      "A leaf from a scholar's journal, damp and burnt along one side: the way down from the door, place by place, as far as he got.", '[-397.0, 154.0, 171.0, 0, "floor"]'),
 15: ('m15_frag', "Reuben's House", "Reuben's house, ground floor, upstairs and cellar, as far as a thief could see through the windows.",
      "Reuben's house in pencil on cheap paper: the ground floor, a guess at the upstairs, and the cellar, drawn from what could be seen through the windows. Some of it is guesswork.", '[9.6, 8.6, -8.03, 0]'),
 16: ('m16_frag', 'The Gardens and the Water Tower', "The gardens between the towers, and the Water Tower that the other maps leave out.",
      "A garden designer's plan of the grounds between the towers, with the Water Tower drawn in section at the side, floor by floor.", '[84.8, 0.6, -46.97, 90]'),
 17: ('m17_frag', "The Caves to Giry's", "A cave surveyor's sheet: the way down from the street past Giry's to the deep water.",
      "Sheet two of a cave survey by one of Captain Colliard's men: from the street down past Giry's, the swim, and the deep water where the craymen are.", '[-388.0, -362.0, 68.0, 0, "floor"]'),
}

# page B, n: (page png, title, shop description, scrap note, spot)
FB = {
 2:  ('m2b_frag', "Bafford's Cellars", "A plan of the cellars under Lord Bafford's manor, drawn by a former servant.",
      "Drawn by Hettie, a kitchen girl who left Bafford's service last winter. It shows the cellars, the flooded parts and the stairs. She signed it with an H, in one corner. Someone left it by the well.", '[85.0, 52.0, 12.52, 30, "floor"]'),
 4:  ('m4b_frag', 'The Burrick Tunnels', "The grave robber Adolpho's sketch of the burrick tunnels under the Halls of Echoing Repose.",
      "A sketch by Adolpho, a grave robber, of the tunnels under the vaults and where they come up, with the dates of his visits in the margin.", '[110.4, 44.6, 35.52, 0]'),
 6:  ('m6b_frag', "Constantine's Upper Floors", "The same thief's second sheet: the upper floors of Constantine's house.",
      "A second sheet in the same brown ink on blue paper, numbered 2: the upstairs and the top floor, drawn, crossed out and drawn again.", '[211.2, -18.3, -69.0, 90, "floor"]'),
 7:  ('m7b_frag', 'The Canal Side', "The Census Bureau's next sheet: the canal and the houses east of Rubin Street, toward the market.",
      "Sheet 15 of the Census Bureau's plan of the ward: the canal and the houses east of Rubin Street. It has been folded in four like the thief's other sheet.", '[190.8, -527.5, -44.41, 0]'),
 1:  ('m1b_frag', 'The First Halls', "A novice's next drill-book leaf: the library, the sight and hearing halls, and the lock lesson.",
      "Another leaf from the same novice's drill book: the halls from the library to the hearing room, and the lock of the iron door copied out twice.", '[22.0, -4.0, 0.0, 90, "floor"]'),
 15: ('m15b_frag', "Donal's House", "Donal's house, drawn from the street by the same thief who watched Reuben's.",
      "A second sheet by the same hand: Donal's house, the ground floor, a guess at the upstairs, and a cellar he never saw into. The door word of the Downwinders is written at the bottom.", '[-111.3, -39.5, -16.42, 0]'),
 17: ('m17b_frag', 'The Caves from the Opera', "Sheet one of the same cave survey: from the opera's cellar door to the old shrine.",
      "Sheet one of the same survey: from the opera's cellar door through the sewer, past the hermit's hut, to a shrine the surveyor would not enter.", '[-494.0, -298.0, 13.25, 90, "floor"]'),
 3:  ('m3b_frag', 'The Barracks', "The barracks, chapel and officers' quarters above the prison, drawn by a former prisoner.",
      "Scratched on a scrap of wrapping paper with a burnt stick: the barracks, the mess, the chapel and the officers' rooms above the cell blocks. Dikket the heretic drew it after they let him go, for someone who meant to get in through the mines.", '[381.0, 141.0, -132.0, 90, "floor"]'),
 5:  ('m5b_frag', 'A Grand House, Inside', "The builder's plans of a grand house, with a thief's notes in red.",
      "The builder's drawings of a grand house: both floors, the cellars, a section and the front. A thief paid a servant a week's take for them and wrote his own notes on them in red.", '[134.3, -258.5, 42.58, 270]'),
}
# a page's place in the map's order with Taffer's Engine (the game's pages are 100, 200, ...): n: (A key, B key);
# missing = A first (50), B after the game's pages
KEYS = {
 2:  (40, 60),      # the street and drains, then the cellars, before the manor's floors
 4:  (50, 150),
 6:  (50, 150),
 7:  (150, 160),    # Census sheets 14 and 15 after the game's street map
 1:  (50, 150),
 15: (650, 750),    # each house after the game's own page of it
 17: (150, 160),    # sheet 2 (from the start) after the game's cave picture, sheet 1 just before the opera pages
 3:  (150, 350),    # the mines after the game's cartoon of the mine levels; the barracks after the cell blocks
 5:  (150, 250),    # streets after the game's street map; the house plans after its page of the house
}


def str_file(path, note):
    s = note + "\n\n(The plan has been added to your map.)"
    open(path, 'wb').write(('\r\nPage_0: "' + s.replace('"', "'") + '"\r\n').replace('\n', '\r\n').replace('\r\r\n', '\r\n').encode('latin1'))


def esc(t): return t.replace('"', '\\"')


os.makedirs(PKG + 'books/english', exist_ok=True)
lines = []
for n, row in sorted(F.items()):
    png, title, desc, note, spot = row[:5]; shop = row[5] if len(row) > 5 else True
    MF.write_page(Image.open(os.path.join(OUT, png + '.png')), PKG + 'intrface/miss%d/english' % n, 0)
    str_file(PKG + 'books/english/tpmf%d.str' % n, note)
    ka, kb = KEYS.get(n, (None, None))
    a = 'a = { title = "%s", spot = %s,%s\n                        desc = "%s" }' % (esc(title), spot, (' key = %d,' % ka) if ka else '', esc(desc))
    b = ''
    if n in FB:
        png2, title2, desc2, note2, spot2 = FB[n]
        MF.write_page(Image.open(os.path.join(OUT, png2 + '.png')), PKG + 'intrface/miss%d/english' % n, MF.B_PAGE[n])
        str_file(PKG + 'books/english/tpmf%db.str' % n, note2)
        b = ',\n                  b = { title = "%s", page = %d, spot = %s,%s\n                        desc = "%s" }' % (
            esc(title2), MF.B_PAGE[n], spot2, (' key = %d,' % kb) if kb else '', esc(desc2))
        print('page', n, 'b', title2)
    lines.append('        miss%-2d = { %s%s%s }' % (n, a, b, '' if shop else ', shop = false'))
    print('page', n, title)
NUT = PKG + 'sq_scripts/tp_mapfragments.nut'
src = open(NUT, encoding='utf-8', newline='').read()
eol = '\r\n' if '\r\n' in src else '\n'; src = src.replace('\r\n', '\n')
i = src.index('    FRAGMENTS = {\n') + len('    FRAGMENTS = {\n'); j = src.index('\n    }\n', i)
src = src[:i] + '\n'.join(lines) + src[j:]
open(NUT, 'w', encoding='utf-8', newline='').write(src.replace('\n', eol))
print('FRAGMENTS table written into', NUT)
