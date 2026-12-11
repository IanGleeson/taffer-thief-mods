"""Decoy Bell sounds: a small brass alarm bell rung by a clockwork striker.

usage: python mods-src/tools/make_bell_sound.py        (needs numpy + ffmpeg; run WITHOUT -I)

Writes decoybell/snd/SFX/tpbell_ring.ogg (the ring once it stops), tpbell_bump.ogg (knocks),
tpbell_land.ogg (the thud as it lands) and tpbell_roll.ogg (a short stretch of rolling, played again and
again while it rolls). Only the player hears them: the game's guards never hear raw sound files.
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


def land():
    """The landing: a heavier, duller thud of the brass ball on the floor, a short ring of the shell
    and the pellet bouncing about inside."""
    n = int(SR * 0.7)
    t = np.arange(n) / SR
    body = np.zeros(n)
    for f, a, d in [(180, 1.0, 0.05), (410, 0.7, 0.04), (880, 0.45, 0.03), (1620, 0.3, 0.05), (2950, 0.12, 0.08)]:
        body += a * np.exp(-t / d) * np.sin(2 * np.pi * f * t)
    body += np.convolve(rng.normal(0, 1, n), np.ones(4) / 4, 'same') * np.exp(-t / 0.012) * 0.9
    for k, at in enumerate([0.05, 0.11, 0.17, 0.22, 0.27, 0.31, 0.35]):
        i = int(at * SR)
        s = strike(3100 * rng.uniform(0.9, 1.12), 0.25, 0.22 * (0.8 ** k), bright=0.6)
        body[i:i + len(s)] += s[:n - i]
    body /= np.max(np.abs(body)) * 1.15
    return body


def roll(seconds=0.5):
    """Rolling on stone: a low grinding rumble with the pellet ticking round inside. Played back to
    back while the bell rolls, so both ends fade softly."""
    n = int(SR * seconds)
    t = np.arange(n) / SR
    grit = rng.normal(0, 1, n)
    rumble = np.convolve(grit, np.ones(40) / 40, 'same') * 2.2              # low, gravelly
    rumble += np.convolve(grit, np.ones(8) / 8, 'same') * 0.35
    rumble *= 0.75 + 0.25 * np.sin(2 * np.pi * 9.0 * t + rng.uniform(0, 6))   # the ball turning over
    for at in np.arange(0.03, seconds - 0.05, 0.085):
        i = int((at + rng.uniform(-0.01, 0.01)) * SR)
        s = strike(3300 * rng.uniform(0.85, 1.15), 0.12, rng.uniform(0.06, 0.12), bright=0.55)
        rumble[i:i + len(s)] += s[:n - i]
    edge = int(SR * 0.04)
    rumble[:edge] *= np.linspace(0, 1, edge)
    rumble[-edge:] *= np.linspace(1, 0, edge)
    rumble /= np.max(np.abs(rumble)) * 3.0                                  # quiet
    return rumble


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
    write('tpbell_land', land())
    write('tpbell_roll', roll())
