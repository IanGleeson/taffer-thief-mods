"""Build per-mission research packets: notes text, objectives, placed books, map pages as PNG."""
import sys, os, re, struct, zipfile, zlib
GAME = r'd:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/'
sys.path.insert(0, GAME + 'mods-src/musicbox/art_src/tools')
import mbscan_lib as L

OUT = os.path.dirname(os.path.abspath(__file__))
NAMES = {1: "A Keeper's Training", 2: "Lord Bafford's Manor", 3: "Break from Cragscleft Prison",
         4: "Down in the Bonehoard", 5: "Assassins", 6: "The Sword", 7: "The Haunted Cathedral",
         9: "The Lost City", 10: "Undercover", 11: "Return to the Cathedral", 12: "Escape!",
         13: "Strange Bedfellows", 14: "Into the Maw of Chaos", 15: "The Thieves' Guild",
         16: "The Mage Towers", 17: "Song of the Caverns"}

loc = open(os.path.join(OUT, 'loc_english.txt'), encoding='utf-8').read()
sections = {}
cur = None
for line in loc.splitlines():
    m = re.match(r'^\[(.+)\]\s*$', line)
    if m:
        cur = m.group(1); sections[cur] = []
    elif cur:
        sections[cur].append(line)


def unesc(s):
    return s.replace('\\n', '\n').replace('\\"', '"')


def png(path, w, h, rows):
    raw = b''.join(b'\0' + r for r in rows)
    def ck(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                           + ck(b'IDAT', zlib.compress(raw, 9)) + ck(b'IEND', b''))


def pcx2png(data, path):
    xmin, ymin, xmax, ymax = struct.unpack_from('<4H', data, 4)
    bpl = struct.unpack_from('<H', data, 66)[0]
    w, h = xmax - xmin + 1, ymax - ymin + 1
    pal = data[-768:]
    p = 128; rows = []
    for _ in range(h):
        line = bytearray()
        while len(line) < bpl:
            b = data[p]; p += 1
            if b >= 0xC0:
                n = b & 0x3F; v = data[p]; p += 1; line += bytes([v]) * n
            else:
                line.append(b)
        rows.append(b''.join(pal[i * 3:i * 3 + 3] for i in line[:w]))
    png(path, w, h, rows)
    return w, h


kpf = zipfile.ZipFile(GAME + 'thief.kpf')
for n, title in NAMES.items():
    d = os.path.join(OUT, 'miss%d' % n); os.makedirs(d, exist_ok=True)
    c, names, models, par, pos, scale = L.mission(n)
    placed = {}
    if 'P$Book' in c:
        for k, v in L.recs(c['P$Book']).items():
            b = v[4:].split(b'\0')[0].decode('latin1').lower()
            b = re.sub(r'\.st[r]?$', '', b)
            if 'books/' + b not in sections:   # some records are cut short in the .mis
                cand = [s[6:] for s in sections if s.startswith('books/' + b)]
                if len(cand) >= 1 and b: b = sorted(cand)[0] + ('?' if len(cand) > 1 else '')
                b = b.rstrip('?')
            placed.setdefault(b, []).append((k, names.get(k) or ('<' + (L.chain(par, names, k) or ['?'])[0] + '>'), pos.get(k)))
    out = ['# Mission %d: %s' % (n, title), '']
    g = sections.get('intrface/miss%d/goals' % n, [])
    out += ['## Objectives / goal text (intrface/miss%d/goals)' % n] + [unesc(x) for x in g if x.strip()] + ['']
    out += ['## Readables (books/scrolls/plaques) placed in this mission', '(object id, name or <archetype>, position x,y,z)']
    keys = set(placed) | {s.split('/', 1)[1] for s in sections if s.startswith('books/m%d' % n) and re.match(r'books/m%d[a-z]' % n, s)}
    for b in sorted(keys):
        where = placed.get(b, [])
        out.append('')
        out.append('### book "%s"  placed: %s' % (b, '; '.join('%d %s @ %s' % (o, nm, tuple(round(x, 1) for x in p[:3]) if p else '?') for o, nm, p in where) or 'NOT PLACED in miss%d' % n))
        for x in sections.get('books/' + b, ['(no text section)']):
            if x.strip(): out.append(unesc(x))
    open(os.path.join(d, 'notes.txt'), 'w', encoding='utf-8').write('\n'.join(out))
    pages = [x for x in kpf.namelist() if re.match(r'intrface/miss%d/(english/)?page\d+\.pcx$' % n, x, re.I)]
    for x in pages:
        w, h = pcx2png(kpf.read(x), os.path.join(d, 'map_' + os.path.basename(x).lower().replace('.pcx', '.png')))
    print(n, title, 'books placed', len(placed), 'sections', len(keys), 'map pages', len(pages))
