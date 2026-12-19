"""Build every Treasure Note (or the ids given): book art folder + .str text into the package,
previews into out/notes/.  python build_notes.py [id ...] [--preview-only]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)
import compose as C, design as D
from PIL import Image

import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..')).replace('\\', '/') + '/'  # this checkout's mods-src
PKG = MODS + r'treasurenotes/'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
only_preview = '--preview-only' in sys.argv
os.makedirs('out/notes', exist_ok=True)


def str_file(note):
    # the words are drawn into the art (compose.bake_text); the engine gets a blank page
    return b'\r\nPage_0: " "\r\n'


import shutil
if not only_preview and not args: shutil.rmtree(PKG + 'books', ignore_errors=True)
done, skipped, over = [], [], []
for note in D.NOTES:
    if args and note['id'] not in args: continue
    lay = D.L[note['layout']]
    note = dict(note, paper=lay['paper'], textr=lay['textr'])
    missing = [p[2] for p in note['pieces'] if p[0] == 'pic' and not os.path.exists(p[2])]
    if missing: skipped.append(note['id']); continue
    outdir = None if only_preview else PKG + 'books/tpn' + note['id']
    img = C.build(note, outdir)
    if C.show(img, note, 'out/notes/%s.png' % note['id']): over.append(note['id'])
    if not only_preview:
        os.makedirs(PKG + 'books/english', exist_ok=True)
        open(PKG + 'books/english/tpn%s.str' % note['id'], 'wb').write(str_file(note))
    done.append(note['id'])
print('built', done); print('skipped (no picture yet)', skipped); print('TEXT TOO LONG', over)
