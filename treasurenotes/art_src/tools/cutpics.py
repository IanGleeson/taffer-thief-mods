"""Note pictures as cut-outs (2026-12-16): one thing from a screenshot, drawn alone on blank paper in the
note writer's own hand by Qwen-Image-Edit (local ComfyUI, mapfragments/art_src/comfy_edit.py), kept as
pics/<id>_cut.png. compose's 'pic' piece with fade='cut' then lays only the strokes on the note.
    python cutpics.py <id> ...      (makes the ones missing; delete a file to make it again)"""
import os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..')).replace('\\', '/') + '/'  # this checkout's mods-src
sys.path.insert(0, MODS + r'mapfragments/art_src')
SHOTS = os.path.join(HERE, '..', 'shots')
PICS = os.path.join(HERE, '..', 'pics')

# id: (shot, crop (x0, y0, x1, y1) in 2560x1440 px, the thing, the writer's hand, seed)
CUTS = {
    '17a': ('m17_02.png', (1000, 300, 1620, 1000), 'statue of the Muse, a robed woman, standing in her alcove on a ledge',
            "a theatre usher's light, elegant sketch in blue-black ink: fine sloping lines, a little cross-hatching, "
            "drawn quickly but with some skill", 1701),
    '9b': ('m9_03.png', (100, 560, 1900, 1440), 'two small square stone houses side by side with perfectly FLAT roofs (no pitched roof, no gable, no tiles: the tops are flat stone)',
           "an explorer's quick field sketch in brown ink in his journal: sure, economical lines, a little hatching on the shaded walls", 913),
    '4b': ('m4_05.png', (880, 80, 1720, 1250), 'carved stone demon face set in a square stone panel, with two gem eyes',
           "a thief's rough charcoal sketch: smudged, heavy dark strokes, done in a hurry", 405),
    '9a': ('m9_00.png', (950, 450, 1760, 1250), 'arched wooden double gate set in a stone wall',
           "a careful scholar's pen drawing in black ink: ruled straight lines, the stones drawn one by one, fine hatching", 900),
    '11a': ('m11_00.png', (300, 150, 2300, 1400), 'brick fireplace with its empty dark hearth',
            "a cook's plain, clumsy graphite pencil sketch: heavy outlines, the bricks roughly counted in, nothing careful", 1100),
    '11b': ('m11_03.png', (850, 80, 1750, 950), 'round rose window high between two tall columns (drawn on plain unruled white paper, no lines on the paper)',
            "a roofer's rough working sketch in carpenter's pencil: thick flat strokes, measured but quick", 1113),
    '6b': ('m6_04.png', (200, 430, 2450, 1260), 'long bar counter with a few cups and bottles on it',
           "a guard's crude scribble in pencil: wobbly lines, no shading, drawn by someone who cannot draw", 604),
    '6c': ('m6_06.png', (400, 300, 2560, 1440), 'fireplace with a small fire burning in it and the chimney going up',
           "a servant's careful plain pencil drawing: neat outlines, a little soft shading", 606),
    '16a': ('m16_00.png', (0, 0, 900, 1440), 'tall bookcase full of books',
            "a mage's fine scratchy quill drawing in violet-black ink: precise thin lines, close cross-hatching", 1600),
    '16c': ('m16_03.png', (0, 0, 2560, 1440), 'empty wooden door frame with a heavy wooden beam above it (no people, no figures, nobody in the doorway)',
            "a young maid's quick naive pencil doodle: simple lines, a few scribbles for shading", 1613),
}


def make(nid):
    shot, crop, subject, hand, seed = CUTS[nid]
    out = os.path.join(PICS, '%s_cut.png' % nid)
    if os.path.exists(out): return out
    im = cv2.imread(os.path.join(SHOTS, shot))
    H0, W0 = im.shape[:2]; sx, sy = W0 / 2560, H0 / 1440
    x0, y0, x1, y1 = crop
    im = im[int(y0 * sy):int(y1 * sy), int(x0 * sx):int(x1 * sx)]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)                     # the game is dark: lift it first
    lab[..., 0] = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(6, 6)).apply(lab[..., 0])
    im = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    k = (1.0e6 / (im.shape[0] * im.shape[1])) ** 0.5
    if k > 1: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    src = os.path.join(PICS, 'src_%s_cut.png' % nid); cv2.imwrite(src, im)
    prompt = ('Draw only the %s from image 1, alone in the middle of a sheet of plain white paper, as %s. '
              'Leave out everything else: no walls, no floor, no background, no text, no frame, no box around it. '
              'The white paper fills the whole image to every edge: no notebook, no spiral binding, no table. '
              'Keep its shape and details as in image 1.' % (subject, hand))
    import comfy_edit
    comfy_edit.run(src, src, out, prompt, seed=seed, steps=4, mp=1.0)
    return out


if __name__ == '__main__':
    for a in sys.argv[1:]: print(make(a))
