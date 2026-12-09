"""Decoy Bell sounds: a small brass alarm bell rung by a clockwork striker.

usage: python mods-src/tools/make_bell_sound.py        (needs numpy + ffmpeg; run WITHOUT -I)

Writes decoybell/snd/SFX/tpbell_ring.ogg (the ring once it stops) and tpbell_bump.ogg (knocks).
"""
import os, subprocess, wave
import numpy as np

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(SRC, 'decoybell', 'snd', 'SFX')
SR = 22050
rng = np.random.default_rng(7)

# inharmonic partials of a small cast bell (ratio to the strike note, level, decay s)
PARTIALS = [(0.50, 0.35, 1.6), (1.00, 1.00, 1.1), (1.19, 0.55, 0.9), (1.56, 0.40, 0.7),
            (2.00, 0.45, 0.6), (2.66, 0.30, 0.45), (3.01, 0.22, 0.35), (4.07, 0.15, 0.25)]


def strike(f0, length, level=1.0, bright=1.0):
    t = np.arange(int(SR * length)) / SR
    out = np.zeros_like(t)
    for r, a, d in PARTIALS:
        f = f0 * r * (1 + rng.normal(0, 0.002))
        ph = rng.uniform(0, 2 * np.pi)
        out += a * (bright ** (r - 1)) * np.exp(-t / d) * np.sin(2 * np.pi * f * t + ph)
    click = rng.normal(0, 1, len(t)) * np.exp(-t / 0.004) * 0.35      # the hammer's tick
    return level * (out + click)


def ring(seconds=4.0, rate=11.0, f0=1650.0):
    """A clockwork alarm: rapid alternating strikes on two bells that wind down at the end."""
    n = int(SR * (seconds + 1.5))
    buf = np.zeros(n)
    t, k = 0.06, 0
    while t < seconds:
        frac = t / seconds
        slow = 1.0 + 1.6 * max(0.0, frac - 0.7) ** 2 * 4      # the spring runs down
        lvl = min(1.0, t / 0.08) * (1.0 - 0.45 * max(0.0, frac - 0.6) / 0.4) * rng.uniform(0.82, 1.0)
        s = strike(f0 * (1.0 if k % 2 == 0 else 1.122), 1.4, lvl, bright=0.9)
        i = int(t * SR)
        buf[i:i + len(s)] += s[:n - i]
        t += (1.0 / rate) * slow * rng.uniform(0.94, 1.06)
        k += 1
    # a little brass rattle of the case under the striker
    env = np.clip(np.arange(n) / SR / 0.1, 0, 1) * (np.arange(n) / SR < seconds)
    hiss = np.convolve(rng.normal(0, 1, n), np.ones(6) / 6, 'same') * 0.04 * env
    buf += hiss
    buf /= np.max(np.abs(buf)) * 1.12
    fade = int(SR * 0.05)
    buf[-fade:] *= np.linspace(1, 0, fade)
    return buf


def bump():
    """A soft knock of the hollow brass ball, with the pellet rattling inside it."""
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    body = np.zeros(n)
    for f, a, d in [(620, 1.0, 0.035), (1310, 0.5, 0.025), (2240, 0.3, 0.018), (3900, 0.15, 0.01)]:
        body += a * np.exp(-t / d) * np.sin(2 * np.pi * f * t)
    body += rng.normal(0, 1, n) * np.exp(-t / 0.006) * 0.5
    # the pellet: a few tiny ticks after the knock
    for k, at in enumerate([0.045, 0.085, 0.13, 0.16, 0.21]):
        i = int(at * SR)
        s = strike(3300 * rng.uniform(0.9, 1.1), 0.2, 0.18 * (0.75 ** k), bright=0.6)
        body[i:i + len(s)] += s[:n - i]
    body /= np.max(np.abs(body)) * 1.6           # it's a soft sound
    return body


def write(name, data, ogg=True):
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, name + '.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(data, -1, 1) * 32000).astype('<i2').tobytes())
    if ogg:
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', wav,
                        '-c:a', 'libvorbis', '-q:a', '4', os.path.join(OUT, name + '.ogg')], check=True)
        os.remove(wav)
    print('wrote', name)


if __name__ == '__main__':
    write('tpbell_ring', ring())
    write('tpbell_bump', bump())
