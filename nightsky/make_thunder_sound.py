"""Night Skies thunder: distant rolling thunder for the lightning in the stormy skies.

usage: python mods-src/nightsky/make_thunder_sound.py        (needs numpy + ffmpeg; run WITHOUT -I)

Writes nightsky/snd/SFX/tpsky_thunder1.ogg .. tpsky_thunder3.ogg (mono, 22050 Hz): each a crack
softened by distance, then a low rumble that rolls in a few swells and dies away. Played by file
name (Sound.PlayAmbient), so the guards don't hear it.
"""
import os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'snd', 'SFX')
SR = 22050

# (seed, seconds, crack level, swells, low-pass Hz of the rumble)
VARIANTS = [(11, 6.5, 0.55, 3, 160), (23, 8.0, 0.35, 4, 120), (37, 5.0, 0.75, 2, 200)]


def lowpass(x, hz):
    """One-pole low-pass, twice (12 dB/octave)."""
    a = np.exp(-2 * np.pi * hz / SR)
    for _ in range(2):
        y = np.empty_like(x)
        acc = 0.0
        for i, v in enumerate(x):
            acc = (1 - a) * v + a * acc
            y[i] = acc
        x = y
    return x


def thunder(seed, seconds, crack, swells, cutoff):
    rng = np.random.default_rng(seed)
    n = int(SR * seconds)
    t = np.arange(n) / SR
    # the rumble: low-passed noise under a slow envelope with a few swells
    rumble = lowpass(rng.normal(0, 1, n), cutoff)
    env = np.exp(-t / (seconds * 0.45)) * np.clip(t / 0.35, 0, 1)
    for _ in range(swells):
        c, w = rng.uniform(0.5, seconds * 0.5), rng.uniform(0.8, 1.6)
        env += rng.uniform(0.3, 0.6) * np.exp(-((t - c) / w) ** 2) * np.exp(-t / seconds)
    k = int(SR * 0.3)
    env = np.convolve(np.pad(env, (k, k), mode='edge'), np.ones(k) / k, 'same')[k:-k]   # no sudden steps
    flutter = 1 + 0.35 * lowpass(rng.normal(0, 1, n), 6) / 0.05       # slow lumpiness
    out = rumble * env * np.clip(flutter, 0.3, 1.8)
    out /= np.max(np.abs(out))
    # the crack, dulled by distance: a burst of mid-band noise in the first fraction of a second
    burst = rng.normal(0, 1, n) * np.exp(-t / 0.18) * np.clip(t / 0.02, 0, 1)
    burst = lowpass(burst, 900) - lowpass(burst, 120)
    out += crack * burst / (np.max(np.abs(burst)) + 1e-9)
    out /= np.max(np.abs(out)) * 1.6                    # peak about -4 dB: thunder far off
    fade = int(SR * 0.4)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out


def save(name, x):
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, name + '.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', wav,
                    '-c:a', 'libvorbis', '-q:a', '4', os.path.join(OUT, name + '.ogg')], check=True)
    os.remove(wav)


if __name__ == '__main__':
    for i, v in enumerate(VARIANTS, 1):
        save('tpsky_thunder%d' % i, thunder(*v))
        print('tpsky_thunder%d done' % i)
