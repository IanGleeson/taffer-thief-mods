"""NewDark WREXT (world rep) parser: cells -> vertices, polygons (vertex lists + plane), planes, medium.
Layout found empirically on T1 Remastered/t1fixed missions (2026-12-06):
  chunk header 24 B; u32 x5 (20,5,lightmap fmt 2,1,2), u32 data size, u32 cell count
  cell: u8 nVerts,nPolys,nRender,nPortal,nPlanes,medium,flags; i32 portalVertList; u16 nIndices; u8 nAnimLights; u8 flowGroup;
        f32 sphere center[3], radius                                   (31 B)
        verts 12*nVerts; polys 8*nPolys (u8 flags,nv,plane,clut; u16 dest; u8 motion,pad)
        render polys 52*nRender; u32 nIndices; u8 indices[nIndices]; planes 16*nPlanes
        u16 animLights[nAnimLights]; light info 20*nRender (i16 u,v; u16 stride; u8 h,w; u32,u32; u32 animflags)
        lightmaps sum(stride*h*(1+popcount(animflags))*4); u32 nLightIdx; u16 lightIdx[nLightIdx]
  The last nPortal polygons of a cell are portals (openings to other cells)."""
import struct


def parse(d):
    p = 24
    hdr = struct.unpack_from('<7I', d, p); p += 28
    ncell = hdr[6]
    cells = []
    for ci in range(ncell):
        nv, npl, nr, npo, npn, med, fl = d[p:p + 7]
        nidx, nanim = struct.unpack_from('<HH', d, p + 11); nanim &= 0xFF   # high byte = flow group
        cen = struct.unpack_from('<4f', d, p + 15)
        q = p + 31
        verts = [struct.unpack_from('<3f', d, q + 12 * i) for i in range(nv)]; q += 12 * nv
        polys = [d[q + 8 * i:q + 8 * i + 8] for i in range(npl)]; q += 8 * npl
        tids = [struct.unpack_from('<H', d, q + 52 * i + 32)[0] for i in range(nr)]   # render poly texture id (249 = sky)
        q += 52 * nr
        n2 = struct.unpack_from('<I', d, q)[0]; q += 4
        idx = d[q:q + n2]; q += n2
        planes = [struct.unpack_from('<4f', d, q + 16 * i) for i in range(npn)]; q += 16 * npn
        q += 2 * nanim
        lm = 0
        for i in range(nr):
            stride, h, w, af = struct.unpack_from('<4xHBB8xI', d, q + 20 * i)
            lm += stride * h * (1 + bin(af).count('1')) * 4
        q += 20 * nr + lm
        nli = struct.unpack_from('<I', d, q)[0]; q += 4 + 2 * nli
        plist = []
        k = 0
        for i, pr in enumerate(polys):
            n = pr[1]
            plist.append(dict(verts=[verts[j] for j in idx[k:k + n]], plane=planes[pr[2]] if pr[2] < len(planes) else None,
                              portal=i >= npl - npo, dest=struct.unpack_from('<H', pr, 4)[0],
                              tex=tids[i] if i < nr else None))
            k += n
        cells.append(dict(medium=med, flags=fl, center=cen[:3], radius=cen[3], polys=plist, sky=249 in tids))
        p = q
    return cells, p, len(d)


if __name__ == '__main__':
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import rooms as R, mbscan_lib as L
    from collections import Counter
    for n in [int(a) for a in sys.argv[1:]] or [7]:
        c = R.chunks_full(L.MISKPF.read('miss%d.mis' % n))
        cells, end, size = parse(c['WREXT'])
        print('miss%d cells %d end %d of %d; media %s' % (n, len(cells), end, size, Counter(x['medium'] for x in cells)))
