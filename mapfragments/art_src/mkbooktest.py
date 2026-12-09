"""Dev probe assets: custom book art 'tptest' (sketch left, text right) + two test texts."""
import os, sys, struct, zipfile, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import inkmap as K, mapfiles as M

G = r'D:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/'
P = G + 'mods-src/_mapprobe/'
B = P + 'books/tptest/'
os.makedirs(B, exist_ok=True); os.makedirs(P + 'books/english', exist_ok=True); os.makedirs(P + 'localization', exist_ok=True)

W, H = 1280, 960
scrap = K.torn_polygon(W, H, 26, seed=5, rough=9)
img = K.parchment(W, H, seed=33, scrap=scrap)
cv = K.Canvas(W, H)
# sketch area: left half
cv.stroke([(90, 180), (560, 180), (560, 760), (90, 760)], 9, K.INK, amp=2, seed=1, gloss=True)
cv.dots([(150, 470), (500, 470)], spacing=14, r=3.4, col=K.BROWN, seed=2, closed=False)
cv.circle((330, 330), 70, K.RED, 6, seed=3)
cv.text((330, 330), '?', 'brush', 90, K.RED)
cv.text((330, 640), 'SKETCH TEST', 'caps', 44, K.INK, stroke=1.2)
cv.text((330, 700), 'mind the dogs!', 'hand', 44, K.BROWN, angle=-3)
out = cv.composite(img)
M.dds_mipped(out, B + 'BOOK.dds')
out.convert('RGB').resize((640, 480), Image.LANCZOS).quantize(256).save(B + 'BOOK.PCX')
open(B + 'BOOK.mtl', 'w').write('ui_scale 640 480\n')
open(B + 'TEXTR.BIN', 'wb').write(struct.pack('<4H', 330, 60, 600, 420))
z = zipfile.ZipFile(G + 'thief.kpf'); ee = zipfile.ZipFile(G + 'mods/thiefee.kpf')
for n in ['BOOKR.BIN', 'BOOKR000.PCX', 'BOOKR001.PCX', 'BOOKR002.PCX', 'BOOKR003.PCX', 'TEXTFONT.FON', 'TEXTFONT.PCX']:
    open(B + n, 'wb').write(z.read('books/parch/' + n))
for n in ['BOOKR000', 'BOOKR001', 'BOOKR002', 'BOOKR003']:
    open(B + n + '.dds', 'wb').write(ee.read('books/parch/' + n + '.dds'))
    open(B + n + '.mtl', 'wb').write(ee.read('books/parch/' + n + '.mtl'))
open(P + 'books/english/tptest1.str', 'wb').write(b'\r\nPage_0: "TEST ONE. This text comes from books/english/tptest1.str in a mod folder."\r\n')
open(P + 'localization/loc_english_tpmaps.txt', 'w', encoding='utf-8').write(
    '[books/tptest2]\n$page_0 = "TEST TWO. This text comes from localization/loc_english_tpmaps.txt."\n')
print('ok')
