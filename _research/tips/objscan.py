"""Dump every placed object of a mission with its archetype chain, model and position, and whether the
spot is on that mission's map fragment (inside one of the 'you are here' boxes in tp_mapfragments.nut).

usage: python _research/tips/objscan.py <mission> [regex ...]
  no regex: write _research/tips/objs/miss<N>.tsv (all objects)
  regex:    print matching rows (matched against name + archetype chain + model, case-insensitive)
"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
MODS = os.path.normpath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(MODS, 'musicbox/art_src/tools'))
import mbscan_lib as M


def boxes(n):
    s = open(os.path.join(MODS, 'mapfragments/sq_scripts/tp_mapfragments.nut'), encoding='utf-8', errors='replace').read()
    m = re.search(r'\bmiss%d\s*=\s*\{\s*rooms\s*=.*?boxes\s*=\s*"([^"]*)"' % n, s, re.S)
    out = []
    if m:
        for b in m.group(1).split(';'):
            f = b.split()
            if len(f) >= 6: out.append(tuple(float(v) for v in f[:6]))
    return out


def on_page(bx, p, margin=2.0):
    x, y, z = p
    for x0, x1, y0, y1, zl, zh in bx:
        if x0 - margin <= x <= x1 + margin and y0 - margin <= y <= y1 + margin and zl - 4 <= z <= zh + 8:
            return True
    return False


def rows(n):
    c, names, models, par, pos, scale = M.mission(n)
    bx = boxes(n)
    for o, (x, y, z, bh) in sorted(pos.items()):
        if o <= 0: continue
        ch = M.chain(par, names, o)
        rows_name = names.get(o, '')
        mdl = M.model_of(models, par, o) or ''
        yield o, rows_name, ' < '.join(ch[:4]), mdl, (round(x, 1), round(y, 1), round(z, 1)), on_page(bx, (x, y, z)) if bx else None


if __name__ == '__main__':
    n = int(sys.argv[1]); pats = [re.compile(p, re.I) for p in sys.argv[2:]]
    if not pats:
        os.makedirs(os.path.join(HERE, 'objs'), exist_ok=True)
        with open(os.path.join(HERE, 'objs', 'miss%d.tsv' % n), 'w', encoding='utf-8') as f:
            f.write('oid\tname\tarchetypes\tmodel\tx\ty\tz\ton_page\n')
            for o, nm, ch, mdl, p, pg in rows(n):
                f.write('%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' % (o, nm, ch, mdl, p[0], p[1], p[2], pg))
        print('wrote objs/miss%d.tsv' % n)
    else:
        for o, nm, ch, mdl, p, pg in rows(n):
            t = ' '.join((nm, ch, mdl))
            if all(p_.search(t) for p_ in pats):
                print(o, nm or '-', '|', ch, '|', mdl, '|', p, '| page' if pg else '| off' if pg is False else '')
