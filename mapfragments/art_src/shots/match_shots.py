"""Match the Steam screenshots of the 2026-12-16 fly-through to where they were taken: the poslogs\ copies
of darkscript.log hold '[SHOTPOS]' lines (local clock time, camera position and facing, once a second)
and the '[Taffer] ---- missN.mis loaded' line saying which mission. Screenshot names are the local time
they were taken (YYYYMMDDhhmmss_n.jpg). Copies each shot to shots/m<N>/ and writes shots/index.json."""
import os, re, glob, json, shutil, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
STEAM = glob.glob(r'C:/Program Files (x86)/Steam/userdata/*/760/remote/4200960/screenshots')[0]
recs = []                                   # (datetime, miss, pos, fac)
for f in sorted(glob.glob(os.path.join(HERE, 'poslogs', 'darkscript_*.log'))):
    day = re.search(r'darkscript_(\d{8})_', f).group(1)
    miss = None
    for ln in open(f, encoding='utf-8', errors='replace'):
        m = re.search(r'---- miss(\d+)\.mis loaded', ln)
        if m: miss = int(m.group(1))
        m = re.match(r'(\d\d):(\d\d):(\d\d).*\[SHOTPOS\] wall=\d+ sim=[\d.]+ pos=([-\d.]+),([-\d.]+),([-\d.]+) fac=([-\d.]+),([-\d.]+),([-\d.]+)', ln)
        if m and miss is not None:
            t = datetime.datetime.strptime(day + m.group(1) + m.group(2) + m.group(3), '%Y%m%d%H%M%S')
            recs.append((t, miss, [float(m.group(i)) for i in (4, 5, 6)], [float(m.group(i)) for i in (7, 8, 9)]))
out = []
for s in sorted(glob.glob(os.path.join(STEAM, '*.jpg'))):
    name = os.path.basename(s)
    t = datetime.datetime.strptime(name[:14], '%Y%m%d%H%M%S')
    best = min(recs, key=lambda r: abs((r[0] - t).total_seconds())) if recs else None
    gap = abs((best[0] - t).total_seconds()) if best else 1e9
    e = dict(file=name, time=t.strftime('%H:%M:%S'))
    if gap <= 2:
        e.update(miss=best[1], pos=best[2], fac=best[3], gap=gap)
    else:
        e.update(miss=None, note='taken before the position log started (place by eye)')
    d = os.path.join(HERE, 'm%s' % (e['miss'] if e['miss'] is not None else 'unplaced'))
    os.makedirs(d, exist_ok=True); shutil.copy2(s, os.path.join(d, name))
    out.append(e)
json.dump(out, open(os.path.join(HERE, 'index.json'), 'w'), indent=1)
from collections import Counter
print(len(out), 'shots;', dict(Counter(e['miss'] for e in out)))
