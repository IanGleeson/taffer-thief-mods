"""Draw the HUD pictures for the Invisibility Potion and the Scouting Orb.

usage: python mods-src/tools/make_t2_overlays.py   (needs numpy + Pillow: run WITHOUT -I)
writes
  invisibility/intrface/TPiv_eye.png   128 x 128: a pale eye, fading out to the right, with a soft
                                       dark edge so it reads on light and dark scenes
  scoutorb/intrface/TPorb_lens.png     1280 x 720: the view through the orb's glass (clear in the
                                       middle, frosted and violet-tinted towards a brass rim)
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(TOOLS)


def eye_icon():
    SIZE, SS = 128, 4
    N = SIZE * SS
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, rx, ry = N * 0.5, N * 0.5, N * 0.40, N * 0.22
    # the lids: two arcs meeting at the corners
    pts_top = [(cx + rx * math.cos(a), cy - ry * math.sin(a) * 1.25) for a in np.linspace(0, math.pi, 80)]
    pts_bot = [(cx + rx * math.cos(a), cy + ry * math.sin(a) * 0.95) for a in np.linspace(0, math.pi, 80)]
    w = int(SS * 3.2)
    d.line(pts_top, fill=(226, 232, 244, 255), width=w, joint='curve')
    d.line(pts_bot, fill=(226, 232, 244, 255), width=w, joint='curve')
    # the iris and pupil
    r = N * 0.12
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(226, 232, 244, 255), width=int(SS * 3))
    r2 = N * 0.05
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(226, 232, 244, 255))
    # fade out to the right, as if it were going transparent
    a = np.asarray(img.split()[3], np.float32)
    xx = np.mgrid[0:N, 0:N][1] / N
    fade = np.clip(1.15 - xx * 1.1, 0.12, 1.0)
    a *= fade
    img.putalpha(Image.fromarray(a.astype(np.uint8)))
    halo = img.split()[3].filter(ImageFilter.MaxFilter(SS * 2 + 1)).filter(ImageFilter.GaussianBlur(SS * 1.5))
    back = Image.new('RGBA', (N, N), (12, 12, 18, 0))
    back.putalpha(halo.point(lambda v: int(v * 0.75)))
    out = Image.alpha_composite(back, img).resize((SIZE, SIZE), Image.LANCZOS)
    path = os.path.join(SRC, 'invisibility', 'intrface', 'TPiv_eye.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path, optimize=True)
    print('wrote', path)


def lens():
    W, H = 1280, 720
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # distance from the centre, in units of the lens radius (a wide oval: only the corners are cut off)
    d = np.sqrt(((xx - W / 2) / (W * 0.56)) ** 2 + ((yy - H / 2) / (H * 0.64)) ** 2)
    rng = np.random.default_rng(3)
    grain = np.asarray(Image.fromarray((rng.random((H // 4, W // 4)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    # frost: none in the middle, thickening towards the rim
    frost = np.clip((d - 0.62) / 0.38, 0, 1) ** 1.6
    alpha = frost * (0.55 + 0.25 * grain)
    col = np.zeros((H, W, 3), np.float32)
    col[:] = (60, 50, 86)                                     # violet smoke
    col += (grain[..., None] - 0.5) * 30
    # outside the glass: the dark brass casing; a thin bright rim between
    outside = d > 1.0
    alpha[outside] = 1.0
    col[outside] = (26, 20, 14)
    rim = np.exp(-((d - 1.0) / 0.012) ** 2)
    col = col * (1 - rim[..., None]) + np.array([200, 156, 80], np.float32) * rim[..., None]
    alpha = np.maximum(alpha, rim * 0.95)
    # a faint reflection arc at the top left
    ang = np.arctan2(yy - H / 2, xx - W / 2)
    refl = np.exp(-((d - 0.88) / 0.03) ** 2) * np.clip(np.cos(ang + 2.3), 0, 1) ** 3 * 0.35
    col = col * (1 - refl[..., None]) + np.array([230, 226, 255], np.float32) * refl[..., None]
    alpha = np.maximum(alpha, refl)
    rgba = np.dstack([np.clip(col, 0, 255), np.clip(alpha * 255, 0, 255)]).astype(np.uint8)
    path = os.path.join(SRC, 'scoutorb', 'intrface', 'TPorb_lens.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(rgba, 'RGBA').save(path, optimize=True)
    print('wrote', path)


if __name__ == '__main__':
    eye_icon()
    lens()
