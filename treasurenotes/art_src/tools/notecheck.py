"""Start each mission, let the probe look down at every placed treasure note, screenshot."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import design
HERE = os.path.dirname(os.path.abspath(__file__))
TG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tg.ps1')
OUT = os.path.join(HERE, 'placed'); os.makedirs(OUT, exist_ok=True)
IDX = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 15: 5, 6: 6, 7: 7, 16: 8, 9: 9, 17: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15}
def ps(*a):
    r = subprocess.run(['powershell', '-NoProfile', '-File', TG] + [str(x) for x in a], capture_output=True, text=True, timeout=300)
    o = (r.stdout + r.stderr).strip(); print('  tg', a[0], '->', o[-400:]); return o
for m in [int(x) for x in sys.argv[1:]]:
    k = sum((4 if len(n['spot']) > 4 and n['spot'][4] == 'wall' else 1) for n in design.NOTES if n['n'] == m and n['how'] == 'found')
    ps('quit'); ps('start')
    if 'playing' not in ps('mission', IDX[m]): continue
    ps('shots', k, os.path.join(OUT, 'm%d_' % m), 3.6 + (7.0 if m == 12 else 0), 4.5)
    open(os.path.join(OUT, 'm%d_log.txt' % m), 'w').write(ps('run', 0.3, 'CAM|Treasure|rror'))
