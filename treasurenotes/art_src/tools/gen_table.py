"""Write the NOTES table (from design.py) into mods-src/treasurenotes/sq_scripts/tp_treasurenotes.nut."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import design as D
import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..')).replace('\\', '/') + '/'  # this checkout's mods-src
NUT = MODS + r'treasurenotes/sq_scripts/tp_treasurenotes.nut'


def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


by = {}
for n in D.NOTES: by.setdefault(n['n'], []).append(n)
rows = ['    NOTES = {']
for m in sorted(by):
    rows.append('        miss%d = [' % m)
    for n in by[m]:
        if n['how'] == 'found':
            sp = n['spot']
            spot = '[%s]' % ', '.join(('%.2f' % v) if not isinstance(v, str) else q(v) for v in sp)
            rows.append('            { id = %s, how = "found", model = %s, title = %s, spot = %s },' % (q(n['id']), q(n.get('model', 'scroll')), q(n['title']), spot))
        else:
            rows.append('            { id = %s, how = "bought", model = %s, title = %s, price = %d,\n              desc = %s }' % (q(n['id']), q(n.get('model', 'scroll')), q(n['title']), n['price'], q(n['desc'])) + ',')
    rows.append('        ]')
rows.append('    }')
s = open(NUT, encoding='utf-8').read()
a = s.index('//@@NOTES\n') + len('//@@NOTES\n'); b = s.index('//@@END')
open(NUT, 'w', encoding='utf-8').write(s[:a] + '\n'.join(rows) + '\n' + s[b:])
print('missions', sorted(by), 'notes', sum(len(v) for v in by.values()),
      'found', sum(1 for n in D.NOTES if n['how'] == 'found'), 'bought', sum(1 for n in D.NOTES if n['how'] == 'bought'))
