"""Specimen: every landmark icon in each style (out/icon_sheet.png), a few kinds per style row."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as S, icons as I
pen = S.Pen2('scratch', col=(34, 26, 20))
kinds = list(I.SHAPES)
for row, style in enumerate(I.STYLES):
    y = 200 + row * 112
    pen.n.text((210, y), style, 'hand', 34, (34, 26, 20))
    for i, k in enumerate(kinds):
        I.icon(pen, k, (330 + i * 78, y), 30, (34, 26, 20), style, seed=i + row * 50, tint=(90, 140, 170) if row % 2 else (170, 120, 60))
for i, k in enumerate(kinds):
    pen.n.text((330 + i * 78, 1330), k, 'hand', 18, (120, 100, 80), angle=60)
S.finish(pen, S.laid(seed=3)).save(os.path.join(S.ART, 'out', 'icon_sheet.png')); print('ok')
