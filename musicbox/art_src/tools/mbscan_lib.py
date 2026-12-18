import struct, zipfile, sys
import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..')).replace('\\', '/') + '/'  # this checkout's mods-src
sys.path.insert(0, MODS + r'tools')
import darkbin
GAME = r'd:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/'
def chunks(data):
    inv = struct.unpack_from('<I', data, 0)[0]; n = struct.unpack_from('<I', data, inv)[0]; out = {}
    for i in range(n):
        name, off, size = struct.unpack_from('<12sII', data, inv + 4 + i * 20)
        out[name.split(b'\0')[0].decode('latin1')] = data[off:off + 24 + size]   # the TOC size leaves out the 24-byte chunk header
    return out
def recs(blob):
    p=24; r={}
    while p+8<=len(blob):
        oid,sz=struct.unpack_from('<iI',blob,p); p+=8; r[oid]=blob[p:p+sz]; p+=sz
    return r
def links(blob):
    p=24; out=[]
    while p+14<=len(blob):
        lid,src,dst,fl=struct.unpack_from('<IiiH',blob,p); p+=14; out.append((src,dst))
    return out
KPF = zipfile.ZipFile(GAME + 'thief.kpf')
MISKPF = zipfile.ZipFile(GAME + 'mods/t1fixed.kpf')   # the game loads t1fixed's rebuilt missions
G = chunks(MISKPF.read('t1fdark.gam'))   # t1fixed's gamesys (what the game loads)
def names_of(c): return {k: v[4:].split(b'\0')[0].decode('latin1') for k, v in recs(c['P$SymName']).items()} if 'P$SymName' in c else {}
def models_of(c): return {k: v.split(b'\0')[0].decode('latin1') for k, v in recs(c['P$ModelName']).items()} if 'P$ModelName' in c else {}
GN = names_of(G); GM = models_of(G)
GPAR = {}
for s, d in links(G['L$MetaProp']):
    if s < 0 and d < 0 and s not in GPAR: GPAR[s] = d
_bbox = {}
OBJ = {n.lower(): n for n in KPF.namelist() if n.lower().startswith('obj/') and n.lower().endswith('.bin')}
def model_bbox(model):
    k = model.lower()
    if k in _bbox: return _bbox[k]
    n = OBJ.get('obj/' + k + '.bin')
    r = None
    if n:
        d = KPF.read(n); h = darkbin.HDR.unpack_from(d, 0)
        r = (h[8:11], h[5:8])    # bmin, bmax  (HDR: id ver name radius maxpr bmax3 bmin3 pcen3 ...)
        r = (tuple(h[8:11]), tuple(h[5:8]))
    _bbox[k] = r
    return r
def mission(n):
    c = chunks(MISKPF.read('miss%d.mis' % n))
    names = dict(GN); names.update(names_of(c))
    models = dict(GM); models.update(models_of(c))
    par = dict(GPAR)
    for s, d in links(c['L$MetaProp']):
        if s not in par or s > 0: par.setdefault(s, d)
    pos = {}
    for k, v in recs(c['P$Position']).items():
        x, y, z = struct.unpack_from('<3f', v, 0)
        bh = struct.unpack_from('<3H', v, 16) if len(v) >= 22 else (0, 0, 0)
        pos[k] = (x, y, z, bh)
    scale = {k: struct.unpack_from('<3f', v, 0) for k, v in recs(c['P$Scale']).items() if len(v) >= 12} if 'P$Scale' in c else {}
    return c, names, models, par, pos, scale
def chain(par, names, o):
    out = []
    seen = set()
    while o in par and o not in seen:
        seen.add(o); o = par[o]; out.append(names.get(o, str(o)))
    return out
def model_of(models, par, o):
    seen = set()
    while o not in models and o in par and o not in seen:
        seen.add(o); o = par[o]
    return models.get(o)
