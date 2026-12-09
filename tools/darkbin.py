"""Read Dark Engine object models (.bin, "LGMD" v3/v4) and write Wavefront .obj.

usage: python -I darkbin.py model.bin out.obj [--info]

Layout (from LGS mds.h):
  header   id[4] "LGMD", ver u32, name[8], radius f, max_pgon_radius f,
           bmax/bmin/pcen vec3, pgons u16, verts u16, parms u16, mats u8,
           vcalls u8, vhots u8, subobjs u8, offsets u32 x10 (subobj, mat, uv,
           vhot, vert, light, norm, pgon, node, mod_size) [+ v4: mat_flags,
           auxmat_off, auxmat_size]
  material name[16], type u8 (0 texture, 1 colour), slot u8, 8 bytes data  = 26 bytes
  subobj   name[8], type u8, parm i32, min f, max f, trans (3x3 + vec3 floats),
           child i16, next i16, then u16 start/num pairs for vhots, points,
           lights, norms, nodes                                            = 93 bytes
  pgon     index u16, data u16, type u8, num u8, norm u16, d f32, verts u16[num],
           lights u16[num], uvs u16[num] if textured, + mat u8 in v4
"""
import math
import struct
import sys

HDR = struct.Struct('<4sI8sff3f3f3fHHHBBBB10I')


class Model:
    pass


def read(path):
    d = open(path, 'rb').read()
    h = HDR.unpack_from(d, 0)
    if h[0] != b'LGMD':
        raise ValueError('not an LGMD model')
    m = Model()
    m.ver = h[1]
    m.name = h[2].split(b'\0')[0].decode('latin1')
    (m.npgons, m.nverts, m.nparms, m.nmats, m.nvcalls, m.nvhots, m.nsubs) = h[14:21]
    (m.subobj_off, m.mat_off, m.uv_off, m.vhot_off, m.vert_off, m.light_off,
     m.norm_off, m.pgon_off, m.node_off, m.mod_size) = h[21:31]
    pos = HDR.size
    m.mat_flags = m.auxmat_off = m.auxmat_size = 0
    if m.ver >= 4:
        m.mat_flags, m.auxmat_off, m.auxmat_size = struct.unpack_from('<3I', d, pos)

    # materials
    m.mats = []
    for i in range(m.nmats):
        o = m.mat_off + i * 26
        name, mtype, slot = struct.unpack_from('<16sBB', d, o)
        m.mats.append({'name': name.split(b'\0')[0].decode('latin1'), 'type': mtype, 'slot': slot})

    # vertices
    m.verts = [list(struct.unpack_from('<3f', d, m.vert_off + i * 12)) for i in range(m.nverts)]

    # uvs: everything between uv_off and the next section start
    uv_end = min(o for o in (m.vhot_off, m.vert_off, m.light_off, m.norm_off, m.pgon_off, m.node_off)
                 if o > m.uv_off) if m.uv_off else m.uv_off
    m.uvs = [struct.unpack_from('<2f', d, o) for o in range(m.uv_off, uv_end - 7, 8)]

    # sub-objects (transform their own point ranges)
    m.subs = []
    for i in range(m.nsubs):
        o = m.subobj_off + i * 93
        name = d[o:o + 8].split(b'\0')[0].decode('latin1')
        stype, parm, mn, mx = struct.unpack_from('<Bi2f', d, o + 8)
        trans = struct.unpack_from('<12f', d, o + 21)
        child, nxt = struct.unpack_from('<2h', d, o + 69)
        rng = struct.unpack_from('<10H', d, o + 73)
        m.subs.append({'name': name, 'type': stype, 'trans': trans, 'child': child, 'next': nxt,
                       'pt_start': rng[2], 'pt_num': rng[3]})

    # polygons
    m.pgons = []
    o = m.pgon_off
    end = m.node_off if m.node_off > m.pgon_off else len(d)
    for _ in range(m.npgons):
        if o + 12 > end:
            break
        index, data, ptype, num, norm, dist = struct.unpack_from('<HHBBHf', d, o)
        o += 12
        verts = struct.unpack_from('<%dH' % num, d, o); o += 2 * num
        o += 2 * num                                       # light indices
        uvs = None
        if (ptype & 0x07) == 3:                            # textured
            uvs = struct.unpack_from('<%dH' % num, d, o); o += 2 * num
        mat = data
        if m.ver >= 4:
            mat = d[o]; o += 1
        m.pgons.append({'verts': verts, 'uvs': uvs, 'type': ptype, 'mat': mat, 'data': data})
    return m


def world_verts(m):
    """Apply sub-object transforms (parent chain) to each sub-object's points."""
    out = [list(v) for v in m.verts]
    if not m.subs:
        return out
    parent = {}
    for i, s in enumerate(m.subs):
        c = s['child']
        while c >= 0:
            parent[c] = i
            c = m.subs[c]['next']

    def apply(t, v):
        r = t[:9]; p = t[9:]
        # Dark stores matrices column-major (each 3 floats = one column)
        return [r[0] * v[0] + r[3] * v[1] + r[6] * v[2] + p[0],
                r[1] * v[0] + r[4] * v[1] + r[7] * v[2] + p[1],
                r[2] * v[0] + r[5] * v[1] + r[8] * v[2] + p[2]]

    for i, s in enumerate(m.subs):
        for k in range(s['pt_start'], s['pt_start'] + s['pt_num']):
            if k >= len(out):
                continue
            v = list(m.verts[k])
            j = i
            while j in parent or (j == i and i != 0):
                v = apply(m.subs[j]['trans'], v)
                if j not in parent:
                    break
                j = parent[j]
            out[k] = v
    return out


def write_obj(m, path, mtl_name=None):
    vs = world_verts(m)
    lines = ['# converted from Dark Engine model "%s" (LGMD v%d)' % (m.name, m.ver)]
    if mtl_name:
        lines.append('mtllib %s' % mtl_name)
    for v in vs:
        lines.append('v %.6f %.6f %.6f' % (v[0], v[1], v[2]))
    for u in m.uvs:
        lines.append('vt %.6f %.6f' % (u[0], 1.0 - u[1]))
    cur = None
    for p in m.pgons:
        mat = m.mats[p['mat']]['name'] if p['mat'] < len(m.mats) else 'mat%d' % p['mat']
        if mat != cur:
            lines.append('usemtl %s' % mat); cur = mat
        if p['uvs']:
            lines.append('f ' + ' '.join('%d/%d' % (a + 1, b + 1) for a, b in zip(p['verts'], p['uvs'])))
        else:
            lines.append('f ' + ' '.join(str(a + 1) for a in p['verts']))
    open(path, 'w').write('\n'.join(lines) + '\n')


def info(m):
    print('model %r v%d: %d verts, %d uvs, %d pgons (parsed %d), %d mats, %d subobjs'
          % (m.name, m.ver, m.nverts, len(m.uvs), m.npgons, len(m.pgons), m.nmats, m.nsubs))
    for mt in m.mats:
        print('   mat', mt)
    for s in m.subs:
        print('   sub %-8s type %d child %d next %d points %d+%d'
              % (s['name'], s['type'], s['child'], s['next'], s['pt_start'], s['pt_num']))
    xs = [v[0] for v in m.verts]; ys = [v[1] for v in m.verts]; zs = [v[2] for v in m.verts]
    print('   bounds x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    bad = sum(1 for p in m.pgons for i in p['verts'] if i >= m.nverts)
    badu = sum(1 for p in m.pgons if p['uvs'] for i in p['uvs'] if i >= len(m.uvs))
    print('   out-of-range vertex refs: %d, uv refs: %d, textured pgons: %d'
          % (bad, badu, sum(1 for p in m.pgons if p['uvs'])))


def pack_normal(n):
    """Unit vector -> Dark's packed vertex normal (10 bits per axis, as in ThiefEE models)."""
    def q(c):
        i = max(-16384, min(16383, int(round(c * 16384)))) & 0xFFFF
        return i & 0xFFC0
    return ((q(n[0]) << 16) | (q(n[1]) << 6) | (q(n[2]) >> 4)) & 0xFFFFFFFF


def write_bin(path, name, mesh):
    """Write an LGMD v4 model the way Nightdive's ThiefEE exporter does: a flat (unsorted)
    polygon list per sub-object - the KEX renderer uses a depth buffer.

    mesh = {'verts': [(x,y,z)], 'uvs': [(u,v)] (v=0 at the top of the texture),
            'mats': [texture names, e.g. 'TPdart.png'],
            'faces': [{'v': [vi], 't': [ti], 'n': [(nx,ny,nz) per corner], 'mat': i, 'sub': k}],
            optional 'vsub': [sub index per vertex], 'subs': [joint sub-objects, see below]}
    Faces are given counter-clockwise seen from outside (the .obj convention) and must be
    flat and convex; they are written clockwise, as Dark expects.

    Moving parts: mesh['subs'] = [{'name', 'parm' (joint number 0-5 -> JointPos "Joint parm+1"),
    'min', 'max' (radians), 'R' (3 columns: the part's local x/y/z axes in model space),
    'p' (local origin in model space)}] for sub-objects 1.. (sub-object 0 is the static body).
    A part rotates about its LOCAL X axis through its local origin; vertices are given in
    model space (rest pose = joint 0) and stored in local coordinates. All parts hang off the
    body; nodes are chained: body -> call part 1 -> call part 2 ...
    """
    V, faces = mesh['verts'], mesh['faces']
    joints = mesh.get('subs', [])
    nsub = 1 + len(joints)
    vsub = mesh.get('vsub') or [0] * len(V)
    sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    def unit(n):
        l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
        return (n[0] / l, n[1] / l, n[2] / l)

    # model space -> part-local space (R is orthonormal: local = R^T (w - p))
    def to_local(k, w, is_dir=False):
        if k == 0:
            return tuple(w)
        J = joints[k - 1]; R = J['R']
        d = w if is_dir else sub(w, J['p'])
        return tuple(R[c][0] * d[0] + R[c][1] * d[1] + R[c][2] * d[2] for c in range(3))

    # vertices grouped by sub-object (contiguous ranges), remapped
    order = sorted(range(len(V)), key=lambda i: (vsub[i], i))
    remap = {old: new for new, old in enumerate(order)}
    LV = [to_local(vsub[i], V[i]) for i in order]
    pt_rng = []
    for k in range(nsub):
        idx = [remap[i] for i in range(len(V)) if vsub[i] == k]
        pt_rng.append((min(idx), len(idx)) if idx else (0, 0))

    norms, lights, pg = [], [], []
    norm_rng, light_rng, sub_pgs = [], [], []
    for k in range(nsub):
        norm_ix, light_ix = {}, {}
        n0, l0 = len(norms), len(lights)
        mine = []
        for f in faces:
            if f.get('sub', 0) != k:
                continue
            vs = [remap[i] for i in f['v']]
            P = [LV[i] for i in vs]
            nx = ny = nz = 0.0
            for i in range(len(vs)):
                a, b = P[i], P[(i + 1) % len(vs)]
                nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
            n = unit((nx, ny, nz))
            key = tuple(round(c, 5) for c in n)
            if key not in norm_ix:
                norm_ix[key] = len(norms); norms.append(n)
            d = -(n[0] * P[0][0] + n[1] * P[0][1] + n[2] * P[0][2])
            ls = []
            for vi, cn in zip(vs, f['n']):
                lk = (f['mat'], vi, pack_normal(unit(to_local(k, unit(cn), True))))
                if lk not in light_ix:
                    light_ix[lk] = len(lights); lights.append(lk)
                ls.append(light_ix[lk])
            rev = list(range(len(vs)))[::-1]              # clockwise for Dark
            cen = [sum(p[c] for p in P) / len(P) for c in range(3)]
            prad = max(math.sqrt(sum(c * c for c in sub(p, cen))) for p in P)
            mine.append(len(pg))
            pg.append((f['mat'], norm_ix[key], d, [vs[i] for i in rev], [ls[i] for i in rev],
                       [f['t'][i] for i in rev], prad))
        norm_rng.append((n0, len(norms) - n0)); light_rng.append((l0, len(lights) - l0)); sub_pgs.append(mine)

    mats = mesh['mats']
    nm = len(mats)
    W = mesh.get('extent_verts') or V                      # header bounds (may include open poses)
    bmax = tuple(max(v[k] for v in W) for k in range(3))
    bmin = tuple(min(v[k] for v in W) for k in range(3))
    radius = math.sqrt(sum(max(abs(bmax[k]), abs(bmin[k])) ** 2 for k in range(3)))

    pg_bytes, pg_offs = bytearray(), []
    for i, (mat, ni, d, vs, ls, ts, _) in enumerate(pg):
        pg_offs.append(len(pg_bytes))
        pg_bytes += struct.pack('<HHBBHf', i, mat, 0x1B, len(vs), ni, d)
        pg_bytes += struct.pack('<%dH' % len(vs), *vs) + struct.pack('<%dH' % len(ls), *ls)
        pg_bytes += struct.pack('<%dH' % len(ts), *ts) + struct.pack('<B', mat)

    # nodes: per sub-object a sub-object node, then a call node (to the next part) or a raw node
    def sphere(k):
        a, n = pt_rng[k]
        P = LV[a:a + n] or [(0.0, 0.0, 0.0)]
        c = [(max(p[j] for p in P) + min(p[j] for p in P)) / 2 for j in range(3)]
        return c + [max(math.sqrt(sum(x * x for x in sub(p, c))) for p in P)]
    node_start, sizes = [], []
    for k in range(nsub):
        np_ = len(sub_pgs[k])
        sizes.append(3 + (23 if k < nsub - 1 else 19) + 2 * np_)
    pos = 0
    for k in range(nsub):
        node_start.append(pos); pos += sizes[k]
    nodes = bytearray()
    for k in range(nsub):
        offs = [pg_offs[i] for i in sub_pgs[k]]
        nodes += struct.pack('<BH', 4, k)                                  # sub-object node
        if k < nsub - 1:
            nodes += struct.pack('<B4fHHH', 2, *sphere(k), len(offs), node_start[k + 1], 0)   # call node
        else:
            if nsub == 1:                                                   # (as before: bbox centre, model radius)
                sph = [(bmax[j] + bmin[j]) / 2 for j in range(3)] + [radius]
            else:
                sph = sphere(k)
            nodes += struct.pack('<B4fH', 0, *sph, len(offs))              # raw node
        nodes += struct.pack('<%dH' % len(offs), *offs)

    sub_off = 132
    mat_off = sub_off + 93 * nsub
    aux_off = mat_off + 26 * nm
    uv_off = aux_off + 8 * nm
    vert_off = uv_off + 8 * len(mesh['uvs'])
    light_off = vert_off + 12 * len(LV)
    norm_off = light_off + 8 * len(lights)
    pgon_off = norm_off + 12 * len(norms)
    node_off = pgon_off + len(pg_bytes)
    size = node_off + len(nodes)

    out = bytearray(HDR.pack(b'LGMD', 4, name.encode('latin1')[:8].ljust(8, b'\0'), radius,
                             max(p[6] for p in pg), *bmax, *bmin, 0.0, 0.0, 0.0,
                             len(pg), len(LV), len(joints), nm, 0, 0, nsub,
                             sub_off, mat_off, uv_off, vert_off, vert_off, light_off, norm_off,
                             pgon_off, node_off, size))
    out += struct.pack('<3I', 3, aux_off, 8) + struct.pack('<I', size) + bytes(6)
    assert len(out) == sub_off
    for k in range(nsub):
        rng = (0, 0, pt_rng[k][0], pt_rng[k][1], light_rng[k][0], light_rng[k][1],
               norm_rng[k][0], norm_rng[k][1], node_start[k], 1)
        if k == 0:
            out += name.encode('latin1')[:8].ljust(8, b'\0') + struct.pack('<Bi2f', 0, -1, 0.0, 0.0)
            out += bytes(48) + struct.pack('<2h', 1 if nsub > 1 else -1, -1)
        else:
            J = joints[k - 1]
            out += J['name'].encode('latin1')[:8].ljust(8, b'\0') + struct.pack('<Bi2f', 1, J['parm'], J['min'], J['max'])
            out += struct.pack('<12f', *J['R'][0], *J['R'][1], *J['R'][2], *J['p'])
            out += struct.pack('<2h', -1, k + 1 if k < nsub - 1 else -1)
        out += struct.pack('<10H', *rng)
    for i, m in enumerate(mats):
        out += m.encode('latin1')[:16].ljust(16, b'\0') + struct.pack('<BB', 0, i) + bytes(8)
    for _ in mats:
        out += struct.pack('<2f', 1.0, 0.0)                                # opaque, no self-illumination
    for u, v in mesh['uvs']:
        out += struct.pack('<2f', u, v)
    for v in LV:
        out += struct.pack('<3f', *v)
    for mat, vi, pn in lights:
        out += struct.pack('<HHI', mat, vi, pn)
    for n in norms:
        out += struct.pack('<3f', *n)
    out += pg_bytes + nodes
    assert len(out) == size
    open(path, 'wb').write(out)
    return {'verts': len(LV), 'pgons': len(pg), 'lights': len(lights), 'norms': len(norms), 'subs': nsub, 'bytes': size}


if __name__ == '__main__':
    mdl = read(sys.argv[1])
    if '--info' in sys.argv or len(sys.argv) < 3:
        info(mdl)
    if len(sys.argv) >= 3 and not sys.argv[2].startswith('--'):
        write_obj(mdl, sys.argv[2])
