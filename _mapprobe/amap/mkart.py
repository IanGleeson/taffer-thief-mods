import sys, io, zipfile, struct
sys.path.insert(0, sys.argv[2] + '/mods-src/mapfragments/art_src')
import mapfiles as M
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1] + '/stage/intrface/miss2/english/'
z = zipfile.ZipFile(sys.argv[2] + '/mods/tfmaps.kpf')
name = [n for n in z.namelist() if n.lower().endswith('miss2/english/page000.dds')][0]
pg = Image.open(io.BytesIO(z.read(name))).convert('RGB')
print('page', pg.size)
d = ImageDraw.Draw(pg)
f = ImageFont.load_default(size=90)
d.text((60, 1280), 'RES TEST PAGE', fill=(200, 0, 0), font=f)
M.dds_mipped(pg, out + 'PAGE000.dds', 'DXT1')
M.pcx(pg, out + 'PAGE000.PCX')
l, t, r, b = 180, 110, 380, 250
open(out + 'P000RA.BIN', 'wb').write(struct.pack('<4H', l, t, r, b))
crop = pg.crop((l * 4, t * 4, r * 4, b * 4))
tint = Image.blend(crop, Image.new('RGB', crop.size, (90, 120, 230)), 0.55)
dd = ImageDraw.Draw(tint); dd.rectangle((0, 0, tint.size[0] - 1, tint.size[1] - 1), outline=(0, 0, 160), width=10)
dd.text((30, 20), 'R0 HERE', fill=(0, 0, 120), font=f)
M.dds_mipped(tint.convert('RGBA'), out + 'P000R000.dds', 'DXT5')
M.pcx(tint, out + 'P000R000.PCX', size=(r - l, b - t))
tint.save(sys.argv[1] + '/r0_preview.png'); pg.resize((552, 360)).save(sys.argv[1] + '/page0_preview.png')
