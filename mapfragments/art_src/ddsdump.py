import zipfile, io, struct, sys
from PIL import Image
G = r'D:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/'
z = zipfile.ZipFile(G + 'mods/thiefee.kpf')
for n in sys.argv[1:]:
    d = z.read(n)
    w, h = struct.unpack_from('<2I', d, 16)[::-1][::-1] if False else (struct.unpack_from('<I', d, 16)[0], struct.unpack_from('<I', d, 12)[0])
    fcc = d[84:88]
    dx10 = struct.unpack_from('<I', d, 128)[0] if fcc == b'DX10' else None
    print(n, 'w', w, 'h', h, fcc, 'dxgi', dx10, 'mips', struct.unpack_from('<I', d, 28)[0], len(d))
    try:
        im = Image.open(io.BytesIO(d)); im.load()
        out = n.split('/')[-3] + '_' + n.split('/')[-1].replace('.dds', '.png')
        im.save(out); print('  saved', out, im.mode, im.size)
    except Exception as e:
        print('  PIL failed', e)
