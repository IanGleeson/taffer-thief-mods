import sys, re, math, json, collections; sys.path.insert(0, '.')
from mbscan_lib import *
spots = json.load(open('mbspots.json'))
GOOD = re.compile(r'(?i)fancy|gold|ornate|painting|portrait|sofa|harp|bed-|fanbed|banner|chandel|statue|vase|trophy|plaque|rug|carpet|treasure|loot|gem|jewel|goblet|candel|bust|fireplace|piano|bookshel|sculpt|sconce')
BAD = re.compile(r'(?i)kitchen|pan$|pail|food|bunk|crate|barrel|cutting|knife|jar|rolling|torture|crude|stocks|pew|sarcoph|crypt|machine|pipe|sewer|cell')
MISS = {2: 'Bafford', 5: 'Assassins', 6: 'Sword', 7: 'Haunted Cathedral', 15: 'Thieves Guild', 16: 'Mage Towers', 17: 'Song of Caverns'}
pick = {}
for n, title in MISS.items():
    c, names, models, par, pos, scale = mission(int(n))
    objs = [(o, p) for o, p in pos.items() if o > 0]
    cand = []
    for s in spots[str(n)]:
        if not s['ok']: continue
        x, y, z = s['pos']
        good = bad = 0; seen = []
        for o, (X, Y, Z, _) in objs:
            d = math.sqrt((X - x) ** 2 + (Y - y) ** 2 + ((Z - z) * 2.5) ** 2)    # vertical distance counts more (other floors)
            if d > 14: continue
            ch = ' '.join(chain(par, names, o)[:4])
            if GOOD.search(ch): good += 1; seen.append(chain(par, names, o)[0])
            if BAD.search(ch): bad += 1
        s['score'] = good - 2 * bad
        s['near'] = collections.Counter(seen).most_common(5)
        cand.append(s)
    cand.sort(key=lambda s: -s['score'])
    chosen = []
    for s in cand:
        if all(math.dist(s["pos"], t["pos"]) > 15 for t in chosen):
            chosen.append(s)
        if len(chosen) >= 8: break
    pick[n] = chosen
    print('==', n, title)
    for s in chosen:
        print('  obj %5d %-12s score %3d pos %s hdg %5.1f clear %.2f size %s near %s' % (s['obj'], s['arch'], s['score'], s['pos'], s['heading'], s['clear'], s['size'], s['near'][:4]))
json.dump(pick, open('mbpick.json', 'w'), indent=1)
