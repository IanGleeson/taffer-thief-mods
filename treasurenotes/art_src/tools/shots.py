"""Take the in-game reference shots for Treasure Notes pictures.
python shots.py 6 9 ...   (mission file numbers)  -> cam/shots/mN_<k>.png + mN_log.txt
Writes the SHOTS table into the dev probe, builds res\\ (dev), launches the mission through New Game
(developer mode), and screenshots each view.  Target = [name, x, y, z, dist, dz(, heading)]."""
import os, sys, re, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
GAME = r'D:/SteamLibrary/steamapps/common/Thief The Dark Project Remastered/'
NUT = GAME + 'mods-src/_mapprobe/sq_scripts/tp_mapprobe.nut'
TG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tg.ps1')
PY = r'C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe'
OUT = os.path.join(HERE, 'shots'); os.makedirs(OUT, exist_ok=True)

# New Game list position (campaign order) of each mission file
IDX = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 15: 5, 6: 6, 7: 7, 16: 8, 9: 9, 17: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15}

DELAY = {12: 9.0}      # missions whose start runs its own camera for a while

T = {
    2: [['banner', 35.0, 29.9, 29.0, 9, -1, 270], ['banner', 35.0, 29.9, 29.0, 14, 1]],
    3: [['ledge', 251.7, 95.0, -124.0, 20, -4, 194], ['ledge', 251.7, 95.0, -124.0, 26, -10, 250], ['cave', 245.0, 85.0, -140.0, 26, 14]],
    4: [['skull', 14.4, -223.8, 0.4, 3.5, 1.5], ['tomb', 12.0, -226.0, -2.0, 16, 5],
        ['face', -184.2, 28.0, 49.5, 16, 0, 0], ['face', -184.2, 28.0, 49.5, 12, 2]],
    6: [['face', 54.5, 45.8, -66.1, 10, 1, 315], ['face', 54.5, 45.8, -65.5, 7, 0.5, 315], ['face', 54.5, 45.8, -65.5, 7, 0.5, 300],
        ['bar', 233.0, 41.0, -68.0, 12, 4], ['barpanel', 233.0, 40.0, -71.0, 4, 1.5, 270],
        ['hearth', 286.0, 85.0, -51.0, 12, 0]],
    7: [['grave', 104.0, -190.0, -34.0, 27, 7, 294], ['grave', 104.0, -190.0, -34.0, 20, 5, 330],
        ['jump', 120.0, -218.0, -15.0, 20, -17, 300]],
    9: [['gate', -201.0, 36.0, 178.0, 25, 0, 90], ['gate', -201.0, 36.0, 178.0, 30, 4],
        ['roof', 205.0, -195.0, -3.0, 35, -9, 135], ['roof', 205.0, -195.0, -3.0, 30, -6, 110], ['mask', 289.4, -154.8, 4.2, 3, 1]],
    10: [['hammer', -79.0, 0.0, -29.0, 16, 2, 0], ['hammer', -79.0, 0.0, -29.0, 14, 3]],
    11: [['hearth', -96.0, -121.0, 2.0, 9, 3, 90], ['rafter', -96.8, -112.1, 13.2, 10, -6],
         ['nave', 40.0, 0.0, 12.0, 42, 14, 180], ['beam', 22.4, 18.0, 24.0, 20, 4]],
    12: [['alcove', 78.0, 221.0, -94.0, 28, 4, 240], ['ceiling', 197.5, 206.0, -100.0, 8, -8]],
    13: [['purse', -119.1, 43.7, -46.8, 6, 3]],
    15: [['wheel', -54.1, -56.6, -7.2, 5, 2.5], ['tapestry', 84.9, -80.0, -10.0, 10, 0, 180],
         ['firepit', -362.3, -27.0, -17.0, 8, 4]],
    16: [['study', 47.0, -26.0, -27.0, 10, 1], ['rafter', 16.1, 3.6, 0.7, 6, -5.5, 270], ['rafter', 16.1, 3.6, 0.7, 8, -7, 240], ['dungeon', 46.5, 42.0, -70.0, 10, 1]],
    17: [['statue', 14.0, -6.0, 37.0, 16, -9, 0], ['statue', 14.0, -6.0, 37.0, 18, -8, 20], ['statue', 14.0, -6.0, 37.0, 14, -4, 340]],
}


def nviews(n):
    return sum(1 if len(t) > 6 else 2 for t in T[n])


def write_table():
    s = open(NUT, encoding='utf-8').read()
    import re as _re
    s = _re.sub(r'DELAY = \{[^}]*\}', 'DELAY = {%s}' % ', '.join('miss%d = %.1f' % kv for kv in DELAY.items()), s)
    a = s.index('//@@SHOTS') + len('//@@SHOTS\n'); b = s.index('//@@END')
    rows = []
    for n, ts in sorted(T.items()):
        items = ', '.join('["%s", %s]' % (t[0], ', '.join('%.1f' % v for v in t[1:])) for t in ts)
        rows.append('        miss%d = [%s]\n' % (n, items))
    open(NUT, 'w', encoding='utf-8').write(s[:a] + ''.join(rows) + s[b:])


def ps(*a, timeout=200):
    r = subprocess.run(['powershell', '-NoProfile', '-File', TG] + [str(x) for x in a], capture_output=True, text=True, timeout=timeout)
    out = (r.stdout + r.stderr).strip(); print('  tg', a[0], '->', out[-300:]); return out


def run(n):
    ps('quit')
    ps('start')
    out = ps('mission', IDX[n], os.path.join(OUT, 'm%d_title.png' % n))
    if 'playing' not in out: print('FAILED to start miss%d' % n); return
    k = nviews(n)
    ps('shots', k, os.path.join(OUT, 'm%d_' % n), 3.2 + DELAY.get(n, 2.0) - 2.0, 2.5)
    log = ps('run', 0.3, 'CAM')
    open(os.path.join(OUT, 'm%d_log.txt' % n), 'w').write(log)


if __name__ == '__main__':
    write_table()
    subprocess.run([PY, '-I', GAME + 'mods-src/build.py', 'dev', '_mapprobe'], capture_output=True)
    for a in sys.argv[1:]:
        print('== miss' + a); run(int(a))
