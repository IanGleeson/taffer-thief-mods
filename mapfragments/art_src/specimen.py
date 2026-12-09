from PIL import Image, ImageDraw, ImageFont
import os
fonts = sorted(os.listdir('fonts'))
W = 1400; im = Image.new('RGB', (W, 90 * len(fonts) + 320), (236, 214, 150)); dr = ImageDraw.Draw(im)
ref = Image.open('miss7_PAGE001.png').convert('RGB')
im.paste(ref.crop((1180, 1080, 1680, 1200)), (10, 10))      # CATHEDRAL ST.
im.paste(ref.crop((120, 80, 400, 190)), (540, 10))          # WALL
im.paste(ref.crop((1620, 700, 1980, 800)), (840, 10))        # AULDALE ST.
y = 150
for f in fonts:
    try:
        ft = ImageFont.truetype(os.path.join('fonts', f), 54)
        dr.text((10, y), 'CATHEDRAL ST.  Nave  sealed doors?', font=ft, fill=(30, 20, 10))
        dr.text((1120, y + 20), f, fill=(0, 0, 0))
    except Exception as e:
        dr.text((10, y), f + ' ' + str(e), fill=(0, 0, 0))
    y += 90
im.save('specimen.png')
