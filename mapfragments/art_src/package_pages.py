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
      "A novice's sketch on the back of a lesson sheet: the sparring yard, the porch, and the rooms behind the portcullis that novices aren't allowed into.", '[-124.0, 197.8, 10.58, 57]', False),
 2:  ('m2_frag', 'The Street and the Drains', "A rat-catcher's plan of the street round Lord Bafford's manor and the drains under it.",
      "J. Pell the rat-catcher marked this in grease pencil over one of his own handbills, the woodcut rat still showing through: the street round Lord Bafford's manor, the drains under it with their iron lids, and the well that goes down to the water under the house.", '[-88.1, -59.9, 9.08, 0]'),
 3:  ('m3_frag', 'The Cragscleft Mines', "The mine under Cragscleft, as the foreman of the last crew to work it knew it.",
      "The foreman of the hired crew that dug here until the dead got up set this down in carpenter's pencil on an ore tally from the mine office: the old quarry and the mine levels below the works.", '[318.7, 155.4, -149.0, 0, "floor"]'),
 4:  ('m4_frag', 'The Upper Vaults', "The Hammer masons' survey of the gate and the upper vaults of the Halls of Echoing Repose.",
      "A copy of the Hammer masons' own survey, made when the halls were built: the gate on the hill, the stair down and the upper vaults, north and south, with every tomb drawn in.", '[286.15, 79.5, 46.0, 0, "floor"]'),
 5:  ('m5_frag', "The Night Watch's Beat", "A night watchman's beat plan of the streets from New Market up to Hightowne.",
      "A City Watch beat plan, filled in by the watchman who walked it: the streets from New Market up through the Old Quarter and Riverside to Hightowne, and every lamp post on the way. The big house at the end he only knew from the street.", '[208.7, -24.5, -24.34, 0]'),
 6:  ('m6_frag', "Constantine's Ground Floor", "A thief's plan of Constantine's ground floor and the gardens round it.",
      "The ground floor of Constantine's house and its gardens in brown ink on blue paper, by a thief who got lost in there.", '[289.0, 73.5, -69.42, 0]'),
 7:  ('m7_frag', 'De Perrin Street', "A copy of the Census Bureau's plan of the houses round De Perrin Street, with a thief's warnings written on it.",
      "The Census Bureau's plan of the houses round De Perrin Street, copied out inside and out. A thief has written warnings over it.", '[371.8, -458.8, -55.71, 0]'),
 9:  ('m9_frag', 'Under the Old Quarter', "A scavenger's map of the ruined city under the Old Quarter, up to the market.",
      "A Watch notice torn off a wall in the Old Quarter, with a map scrawled over it in grease crayon: the ruins where you go down, the caves, the library, the houses and the market. Whoever made it went no further than the market.", '[-193.8, 30.2, 175.64, 0]'),
 10: ('m10_frag', 'The Temple Gate and Yards', "A glazier's sketch of the streets round the Hammer temple, its gate and the two walled yards behind it.",
      "The glazier who did the temple's windows sketched this in lead pencil over one of his window patterns: the streets round the Hammer temple, the gate with a stone brother either side, and the graveyard and garden the brothers walked him through to with his ladder. The temple itself he only shaded in.", '[-71.4, -54.5, -32.42, 0]'),
 11: ('m11_frag', 'The Cathedral Grounds', 'The cathedral yard, the cemetery and the lane behind the cloister, from the memory of the woman who kept the candle stall at the gate.',
      "On candle paper, in the hand of the woman who sold candles at the cathedral gate until the Quarter was walled up: the yard and the great doors, the brothers' garden seen over the wall, and the cemetery she visited once a year by the cloister gate. A pilgrims' print of the cathedral front is pasted on.", '[18.5, -38.5, 0.0, 0, "floor"]'),
 12: ('m12_frag', 'Under the Mansion', "The caves under Constantine's mansion, where the beasts live.",
      "Scrawled on a page torn from one of the beasts' books: the caves under the mansion.", '[78.5, 219.5, -92.5, 0, "floor"]', False),
 13: ('m13_frag', 'The West Streets', "A novice's plan of the west way into the Hammer temple, made after the beasts took it.",
      "A Hammerite novice who got out when the beasts took the temple traced this from memory: the west way in, the graveyard and the streets beside it. There is blood on one corner.", '[-188.45, -66.47, -42.04, 90]'),
 14: ('m14_frag', 'Down from the Door', "The first leaf of a scholar's journal: the way down through the Maw from the door to the ice.",
      "The first leaf of a scholar's journal, damp from the caves: the door, the stair and the ice slides, place by place. He sent it back up with the man who carried his bags.", '[-265.2, 137.3, 152.0, 0]'),
 15: ('m15_frag', "Reuben's House", "Reuben's house, ground floor, upstairs and cellar, seen through the windows.",
      "Reuben's house in pencil on cheap paper: the ground floor, a guess at the upstairs, and the cellar, worked out from what could be seen through the windows. Some of it is guesswork.", '[16.4, -17.7, 14.58, 0]'),
 16: ('m16_frag', 'The Gardens', "The gardens between the towers, by the man who laid them out.",
      "A garden designer's plan of the grounds between the towers, with the towers sketched at the side as they were built.", '[-11.8, -58.45, -40.42, 90]'),
 17: ('m17_frag', "The Caves to Giry's", "A cave surveyor's sheet: from the street past Giry's to the deep water.",
      "Sheet two of a cave survey by one of Captain Colliard's men: from the street down past Giry's, the swim, and the deep water where the craymen are.", '[-492.5, -297.5, 15.5, 0, "floor"]'),
}

# page B, n: (page png, title, shop description, scrap note, spot)
FB = {
 9:  ('m9b_frag', 'The Old City, Past the Market', "Sangar's map of the civic halls, the palace, the tower and the lava caves.",
      "An explorer's map of the city past the market, brushed in black ink on the back of a glyph map: the civic halls, the palace, the tower, the idol and the lava caves, and what lives where. It is signed S., for Lord Gervaisius.", '[189.0, 22.0, -0.5, 0, "floor"]'),
 10: ('m10b_frag', 'The Temple Crypts', "A former novice's crib of the crypts under the temple.",
      "A crib written out by a novice who left the order: the crypts beneath the temple, and how to walk them without being stopped. Across the top it says to burn it.", '[-156.7, -37.2, -32.42, 0]'),
 11: ('m11b_frag', 'The Winter Passages', 'The passages under the cloister that the brothers used when the snow was deep.',
      "A brother's plan of the winter passages under the cloister, made before the cathedral was shut.", '[-75.8, 39.3, -9.42, 0]'),
 12: ('m12b_frag', 'The House Since the Trees Came', "The cook's plan of Constantine's ground floor and yard, and what she knows of upstairs.",
      "A leaf torn from the cook's day-book. She mapped the house so she could find her way about it again, with the trees where they now stand indoors.", '[192.5, -32.0, -69.0, 0]'),
 13: ('m13b_frag', 'The Great Chapel', "A novice's pencil plan of the great chapel and the way down under its altar, to the first cave.",
      "The novice who was keeping the vigil when the beasts came out of the altar set this down under the brothers' names on a leaf of the great chapel's vigil roll: the hall, the chapel, the ladder down and the first cave below.", '[-167.9, -40.4, -44.42, 0]'),
 14: ('m14b_frag', 'Further Down', "A later leaf from the scholar's journal: the cocoon caves, the great tree and the pit.",
      "A later leaf of the journal, burnt along its edges: the cocoon caves, the great tree and the pit, as far as he got. The writing gets worse toward the bottom.", '[-137.0, -80.0, -133.3, 90, "floor"]'),
 16: ('m16b_frag', 'The Bridges', "The cistern keeper's rounds: the bridges between the towers, the middle tower as far as he may go, and the Water Tower cut through.",
      'J. Weller, keeper of the cisterns, put his rounds down on an oiled sheet for his cistern book: the four bridges and the ring round the middle tower, with both towers cut through beside them at one scale. Of the top of the middle tower he gives only the outside.', '[-132.4, 170.7, 9.03, 0]'),
 2:  ('m2b_frag', "Bafford's Cellars", "A plan of the cellars under Lord Bafford's manor, from a servant who left his service.",
      "Hettie, a kitchen girl who left Bafford's service last winter, made this. It shows the cellars, the flooded parts and the stairs. She signed it with an H, in one corner. Someone left it by the well.", '[103.1, 67.3, 13.0, 0]'),
 4:  ('m4b_frag', 'The Burrick Tunnels', "The grave robber Adolpho's sketch of the burrick tunnels under the Halls of Echoing Repose.",
      "A sketch by Adolpho, a grave robber, of the tunnels under the vaults and where they come up, with the dates of his visits in the margin.", '[94.5, 42.5, 34.0, 0, "floor"]'),
 6:  ('m6b_frag', "Constantine's Upper Floors", "Another sheet from that thief: the upper floors of Constantine's house.",
      "Brown ink on blue paper again, numbered 2 in the corner: the upstairs and the top floor, drawn, crossed out and drawn again.", '[210.3, -16.5, -69.0, 90, "floor"]'),
 7:  ('m7b_frag', 'The Canal Side', "The Census Bureau's next sheet: the canal and the houses east of Rubin Street, toward the market.",
      "Sheet 15 of the ward plan, folded in four like the thief's copy of sheet 14.", '[219.0, -487.0, -77.0, 0, "floor"]'),
 1:  ('m1b_frag', 'The First Halls', "A novice's next drill-book leaf: the library, the sight and hearing halls, and the lock lesson.",
      "A second leaf from the novice's drill book: the halls from the library to the hearing room, and the lock of the iron door copied out twice.", '[27.9, -10.95, 2.5, 302]'),
 15: ('m15b_frag', "Donal's House", "Donal's house, seen from the street by the thief who watched Reuben's.",
      "Another sheet in that hand: Donal's house, the ground floor, a guess at the upstairs, and a cellar he never saw into. The door word of the Downwinders is written at the bottom.", '[-106.4, -318.9, -9.04, 0]'),
 17: ('m17b_frag', 'The Caves from the Opera', "Sheet one of Colliard's cave survey: the street outside the opera, its cellar door and the caves to the old shrine.",
      "The survey's first sheet: the street outside the opera run in pencil from the steps to a manhole, and under it the sewer from the opera's cellar door, past the hermit's hut, to a shrine the surveyor would not enter.", '[-213.0, -275.0, -3.0, 0, "floor"]'),
 3:  ('m3b_frag', 'The Barracks', "The barracks, chapel and officers' quarters above the prison, as a former prisoner remembered them.",
      "Scratched on a scrap of wrapping paper with a burnt stick: the barracks, the mess, the chapel and the officers' rooms above the cell blocks. Dikket the heretic made it after they let him go, for someone who meant to get in through the mines.", '[29.5, 2.5, -16.0, 0, "floor"]'),
 5:  ('m5b_frag', 'A Grand House, Inside', "The builder's plans of a grand house, with a thief's notes in red.",
      "The builder's drawings of a grand house: both floors, the cellars, a section and the front. A thief paid a servant a week's take for them and wrote his own notes on them in red.", '[7.1, -278.6, 43.16, 0]'),
}
# a page's place in the map's order with Taffer's Engine (the game's pages are 100, 200, ...): n: (A key, B key);
# missing = A first (50), B after the game's pages
KEYS = {
 9:  (150, 160),
 10: (50, 450),     # the gate first; the crypts after the game's 'location unknown' page
 11: (50, 250),
 12: (50, 150),
 13: (50, 350),     # the chapel's way down before the game's held-back cave pages
 14: (50, 150),
 16: (150, 350),    # the gardens after the game's grounds page; the Water Tower before the towers page
 2:  (40, 60),      # the street and drains, then the cellars, before the manor's floors
 4:  (50, 150),
 6:  (50, 150),
 7:  (150, 160),    # Census sheets 14 and 15 after the game's street map
 1:  (150, 40),     # the First Halls (page B, where he starts) come first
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
