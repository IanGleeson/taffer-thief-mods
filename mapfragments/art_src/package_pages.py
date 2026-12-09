"""Write every fragment page + scrap note into mods-src/mapfragments, and print the FRAGMENTS table."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapfiles as MF
from PIL import Image

PKG = r'D:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/mods-src/mapfragments/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')

F = {  # n: (page png, title, shop description, scrap note, spot)
 1:  ('m1_frag', 'The Sparring Yard', "A novice's sketch of the sparring yard and the rooms past the portcullis.",
      "A novice's sketch on the back of a lesson sheet: the sparring yard, the porch, and the rooms behind the portcullis that novices aren't allowed into.", '[-122.2, 197.6, 10.58, 0]'),
 2:  ('m2_frag', "Bafford's Cellars", "A plan of the cellars under Lord Bafford's manor, drawn by a former servant.",
      "Drawn by a kitchen girl who left Bafford's service last winter. It shows the cellars, the flooded parts and the stairs. She wouldn't go back down there for any money.", '[54.9, 41.6, 2.58, 0]'),
 3:  ('m3_frag', 'The Barracks', "The barracks, chapel and officers' quarters above the prison, drawn by a former prisoner.",
      "Scratched on prison paper with a burnt stick: the barracks, the mess, the chapel and the officers' rooms above the cell blocks. The man who drew it was held there for two years.", '[72.2, -32.1, -14.50, 90]'),
 4:  ('m4_frag', 'The Burrick Tunnels', "A grave robber's sketch of the burrick tunnels under the Halls of Echoing Repose.",
      "A grave robber's sketch of the tunnels under the vaults and where they come up. The paper smells of burrick.", '[110.4, 44.6, 35.52, 0]'),
 5:  ('m5_frag', "Ramirez's Mansion", "A servant's plan of Ramirez's mansion from the inside: both floors, the basement and a few remarks.",
      "A page torn from a notebook: Ramirez's mansion from the inside, both floors and the basement, drawn by one of his servants, who left his name off it.", '[105.0, -307.2, 56.58, 92]'),
 6:  ('m6_frag', "Constantine's Mansion", "A rough plan of Constantine's house from the inside, as far as anyone could follow it.",
      "Three floors of Constantine's house, drawn, rubbed out and drawn again. Several of the rooms don't line up with the floor below.", '[309.8, -85.8, -69.42, 0]'),
 7:  ('m7_frag_A', 'The Cathedral', "A copy of the builders' plan of the cathedral, with notes added by a frightened thief.",
      "A careful copy of an old builders' plan of the cathedral. Someone has written notes over it in a shaky hand.", '[316.6, -69.8, -43.99, 180]'),
 9:  ('m9_frag', 'The Way Down', "The way down from the ruins to the old library, sketched on the back of an old glyph map.",
      "Sketched in charcoal on the back of an old glyph map: the way down from the ruins, through the flooded passages, to the library at the bottom.", '[-156.5, 129.0, 172.5, 0, "floor"]'),
 10: ('m10_frag', 'The Temple Crypts', "The missing page of the temple map: the crypts below, drawn by the same hand as the rest.",
      "A loose page, drawn in the same neat hand as the temple maps: the crypts beneath the temple, with the stairs that lead down to them.", '[-150.6, -36.2, -32.42, 0]'),
 11:  ('m11_frag', 'The Winter Tunnels', 'The tunnels under the cloister that the brothers used when the snow was deep.',
      "A brother's plan of the winter tunnels under the cloister, drawn before the cathedral was abandoned.", '[-75.4, 40.2, -9.42, 90]'),
 12:  ('m12_frag', 'Under the Mansion', "The caves under Constantine's mansion, where the beasts live.",
      "Scrawled on a page torn from one of the beasts' books: the caves under the mansion. Whoever drew it seems to have got out.", '[49.0, 121.0, -62.0, 0, "floor"]'),
 13: ('m13_frag', 'The West Streets', "The streets west of the temple and the brothers' graveyard, in the same neat hand as the temple maps.",
      "Another page in the neat hand that drew the temple: the streets to the west and the brothers' graveyard. Someone has added a note in red.", '[-137.5, -33.2, -32.43, 0]'),
 14:  ('m14_frag', 'The Maw', 'A few sketches of places in the Maw, from someone who came back.',
      'A handful of sketches of the places down there. The hand gets shakier from page to page.', '[-397.0, 154.0, 171.0, 0, "floor"]'),
 15:  ('m15_frag', "Reuben's and Donal's", "The insides of Reuben's and Donal's houses, as far as anyone in the Guild has seen them.",
      "Two houses, Reuben's and Donal's, drawn from what could be seen through the windows. Some of it is guesswork.", '[9.6, 8.6, -8.03, 0]'),
 16: ('m16_frag', 'The Gardens and the Water Tower', "The gardens between the towers, and the Water Tower that the other maps leave out.",
      "A gardener's plan of the grounds between the towers, with the Water Tower drawn floor by floor - the one the other maps leave out.", '[84.8, 0.6, -46.97, 90]'),
 17:  ('m17_frag', 'The Caves', "The caves between the Opera House and Giry's home.",
      "The caves between the Opera House and the hermit's home, drawn by someone who went through them. It's clearer than the hermit's own drawing.", '[47.1, -46.2, -5.75, 0]'),
}

os.makedirs(PKG + 'books/english', exist_ok=True)
lines = []
for n, (png, title, desc, note, spot) in sorted(F.items()):
    img = Image.open(os.path.join(OUT, png + '.png'))
    MF.write_page(img, PKG + 'intrface/miss%d/english' % n, 0)
    s = note + "\n\n(The plan has been added to your map.)"
    open(PKG + 'books/english/tpmf%d.str' % n, 'wb').write(('\r\nPage_0: "' + s.replace('"', "'") + '"\r\n').replace('\n', '\r\n').replace('\r\r\n', '\r\n').encode('latin1'))
    t = title.replace('"', '\\"'); dsc = desc.replace('"', '\\"')
    lines.append('        miss%-2d = { title = "%s", spot = %s,\n                  desc = "%s" }' % (n, t, spot, dsc))
    print('page', n, title)
open(os.path.join(OUT, 'fragments_table.txt'), 'w').write('\n'.join(lines))
print('table written')
