"""Music box tunes for the musicbox package: old public-domain pieces, arranged here for a
music box comb and synthesized as a worn antique box (no recordings or third-party audio used).

usage: python mods-src/tools/make_music.py [tune ...]     (needs numpy + ffmpeg; run WITHOUT -I)

For each tune writes (Ogg Vorbis, 22.05 kHz mono) to musicbox/snd/SFX/:
  tpmb_<short>_p.ogg   the piece once; the spring runs down over the last bars (the player winds it)
  tpmb_<short>_l.ogg   the piece plus a short pause, seamless loop (boxes already playing)
  tpmb_<short>_<k>.ogg the once version from k * SEG seconds on (k = 1..9, a..), same loudness
  (the game finds a sample only if its name has at most 15 characters: <short> = SHORT[id])
and musicbox/art_src/tunes.json (id -> title, file, seconds) for tools/make_musicbox_config.py.

Note text: tokens separated by spaces, "|" marks bars (checked against the bar length).
  NOTE:DUR     e.g. E5:1, F#4:1.5, Bb3:2   (DUR in the tune's unit, e.g. eighth notes)
  A+B+C:DUR    several notes struck together
  r:DUR        rest
Accompaniment is either the same kind of text, or generated from chord names per bar
("chords": "C | G7 | Am E | ..."; two names in a bar split it) with a pattern:
  waltz  bass on beat 1, chord on beats 2 and 3 (3/4)
  six8   bass on 1, chord on 4 (6/8)
  arp    root-fifth-octave as quick notes at the start of the bar
  block  one chord per bar
The worn sound: every tine is slightly out of tune (a few badly), a couple of teeth are dead
(a dull tick instead of a note), re-struck tines buzz on their damper, the governor makes the
speed waver, the spring grinds, and the whole thing is thin, hissy and crackly, like a box that
has sat in an attic for a century.
"""
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

SR = 22050
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(SRC, 'musicbox', 'snd', 'SFX')
ART = os.path.join(SRC, 'musicbox', 'art_src')

NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

# ------------------------------------------------------------------------------------- tunes
SEG = 6.0                           # tails start every SEG seconds
TAIL_KEYS = '123456789abcdefghij'   # one character each (sample names are at most 15 characters)

# sample name part per tune: the game's sample lookup fails for names over 15 characters
SHORT = {'gymnopedie': 'gymnoped', 'greensleeves': 'greensl', 'mountainking': 'mtking', 'funeralmarch': 'funeral',
         'scarborough': 'scarboro', 'auldlangsyne': 'auldlang'}

TUNES = {
    'lullaby': {
        'title': 'Brahms - Lullaby (Wiegenlied, 1868)',
        'unit_bpm': 150, 'bar': 6, 'pickup': 2, 'mel_tr': 12, 'acc_tr': 0, 'pattern': 'waltz',
        'melody': """E4:1 E4:1 | G4:3 E4:1 E4:2 | G4:3 E4:1 G4:2 | C5:2 B4:3 A4:1 | A4:2 G4:2 D4:1 E4:1 |
                     F4:2 D4:2 D4:1 E4:1 | F4:4 D4:1 F4:1 | B4:1 A4:1 G4:2 B4:2 | C5:4 C4:1 C4:1 |
                     C5:4 A4:1 F4:1 | G4:4 E4:1 C4:1 | F4:2 G4:2 A4:2 | G4:4 C4:1 C4:1 |
                     C5:4 A4:1 F4:1 | G4:4 E4:1 C4:1 | F4:2 E4:2 D4:2 | C4:6 |""",
        'chords': "- | C | C | G7 | C | G7 | G7 | G7 | C | F | C | G7 | C | F | C | G7 | C",
    },
    'elise': {
        'title': 'Beethoven - Fur Elise (1810)',
        'unit_bpm': 290, 'bar': 6, 'pickup': 2, 'mel_tr': 0, 'acc_tr': 0, 'pattern': 'arp',
        'melody': """E5:1 D#5:1 |
            E5:1 D#5:1 E5:1 B4:1 D5:1 C5:1 | A4:2 r:1 C4:1 E4:1 A4:1 | B4:2 r:1 E4:1 G#4:1 B4:1 | C5:2 r:1 E4:1 E5:1 D#5:1 |
            E5:1 D#5:1 E5:1 B4:1 D5:1 C5:1 | A4:2 r:1 C4:1 E4:1 A4:1 | B4:2 r:1 E4:1 C5:1 B4:1 | A4:2 r:2 E5:1 D#5:1 |
            E5:1 D#5:1 E5:1 B4:1 D5:1 C5:1 | A4:2 r:1 C4:1 E4:1 A4:1 | B4:2 r:1 E4:1 G#4:1 B4:1 | C5:2 r:1 E4:1 E5:1 D#5:1 |
            E5:1 D#5:1 E5:1 B4:1 D5:1 C5:1 | A4:2 r:1 C4:1 E4:1 A4:1 | B4:2 r:1 E4:1 C5:1 B4:1 | A4:2 r:1 B4:1 C5:1 D5:1 |
            E5:3 G4:1 F5:1 E5:1 | D5:3 F4:1 E5:1 D5:1 | C5:3 E4:1 D5:1 C5:1 | B4:2 r:1 E4:1 E5:1 r:1 |
            r:1 E5:1 E6:1 r:1 r:1 D#5:1 | E5:1 r:1 r:1 D#5:1 E5:1 D#5:1 |
            E5:1 D#5:1 E5:1 B4:1 D5:1 C5:1 | A4:2 r:1 C4:1 E4:1 A4:1 | B4:2 r:1 E4:1 G#4:1 B4:1 | C5:2 r:1 E4:1 E5:1 D#5:1 |
            E5:1 D#5:1 E5:1 B4:1 D5:1 C5:1 | A4:2 r:1 C4:1 E4:1 A4:1 | B4:2 r:1 E4:1 C5:1 B4:1 | A4:6 |""",
        'chords': """- | - | Am | E | Am | - | Am | E | Am |
                     - | Am | E | Am | - | Am | E | Am |
                     C | G | Am | E | - | - |
                     - | Am | E | Am | - | Am | E | Am""",
    },
    'gymnopedie': {
        'title': 'Satie - Gymnopedie No. 1 (1888)',
        'unit_bpm': 66, 'bar': 3, 'pickup': 0, 'mel_tr': 0, 'acc_tr': 0,
        'melody': """r:3 | r:3 | r:3 | r:3 |
                     r:1 F#5:1 A5:1 | G5:1 F#5:1 C#5:1 | B4:1 C#5:1 D5:1 | A4:3 | F#4:3 | r:3 | r:3 | r:3 |
                     r:1 F#5:1 A5:1 | G5:1 F#5:1 C#5:1 | B4:1 C#5:1 D5:1 | A4:3 | C#5:3 | F#5:3 | E5:3 | r:3 |""",
        'accomp': """G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 | G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 |
                     G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 | G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 |
                     G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 | G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 |
                     G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 | G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 |
                     G3:1 B3+D4+F#4:2 | D3:1 A3+C#4+F#4:2 | B2:1 A3+C#4+F#4:2 | D3:1 A3+D4+F#4:2 |""",
    },
    'greensleeves': {
        'title': 'Greensleeves (traditional, 16th century)',
        'unit_bpm': 150, 'bar': 6, 'pickup': 1, 'mel_tr': 12, 'acc_tr': 0, 'pattern': 'six8',
        'melody': """A4:1 |
            C5:2 D5:1 E5:1.5 F5:0.5 E5:1 | D5:2 B4:1 G4:1.5 A4:0.5 B4:1 | C5:2 A4:1 A4:1.5 G#4:0.5 A4:1 | B4:2 G#4:1 E4:2 A4:1 |
            C5:2 D5:1 E5:1.5 F5:0.5 E5:1 | D5:2 B4:1 G4:1.5 A4:0.5 B4:1 | C5:1.5 B4:0.5 A4:1 G#4:1.5 F#4:0.5 G#4:1 | A4:6 |
            G5:3 G5:1.5 F#5:0.5 E5:1 | D5:2 B4:1 G4:1.5 A4:0.5 B4:1 | C5:2 A4:1 A4:1.5 G#4:0.5 A4:1 | B4:2 G#4:1 E4:3 |
            G5:3 G5:1.5 F#5:0.5 E5:1 | D5:2 B4:1 G4:1.5 A4:0.5 B4:1 | C5:1.5 B4:0.5 A4:1 G#4:1.5 F#4:0.5 G#4:1 | A4:6 |""",
        'chords': """- | Am | G | Am | E | Am | G | Am E | Am | C | G | Am | E | C | G | Am E | Am""",
    },
    'odetojoy': {
        'title': 'Beethoven - Ode to Joy (Symphony No. 9, 1824)',
        'unit_bpm': 108, 'bar': 4, 'pickup': 0, 'mel_tr': 12, 'acc_tr': 0, 'pattern': 'oompah',
        'melody': """F#4:1 F#4:1 G4:1 A4:1 | A4:1 G4:1 F#4:1 E4:1 | D4:1 D4:1 E4:1 F#4:1 | F#4:1.5 E4:0.5 E4:2 |
                     F#4:1 F#4:1 G4:1 A4:1 | A4:1 G4:1 F#4:1 E4:1 | D4:1 D4:1 E4:1 F#4:1 | E4:1.5 D4:0.5 D4:2 |
                     E4:1 E4:1 F#4:1 D4:1 | E4:1 F#4:0.5 G4:0.5 F#4:1 D4:1 | E4:1 F#4:0.5 G4:0.5 F#4:1 E4:1 | D4:1 E4:1 A3:2 |
                     F#4:1 F#4:1 G4:1 A4:1 | A4:1 G4:1 F#4:1 E4:1 | D4:1 D4:1 E4:1 F#4:1 | E4:1.5 D4:0.5 D4:2 |""",
        'chords': "D | A | D | A D | D | A | D | A D | A | A D | A D | D A | D | A | D | A D",
    },
    'minuet': {
        'title': 'Petzold - Minuet in G (Anna Magdalena Bach notebook, 1725)',
        'unit_bpm': 200, 'bar': 6, 'pickup': 0, 'mel_tr': 0, 'acc_tr': 0, 'pattern': 'waltz',
        'melody': """D5:2 G4:1 A4:1 B4:1 C5:1 | D5:2 G4:2 G4:2 | E5:2 C5:1 D5:1 E5:1 F#5:1 | G5:2 G4:2 G4:2 |
                     C5:2 D5:1 C5:1 B4:1 A4:1 | B4:2 C5:1 B4:1 A4:1 G4:1 | F#4:2 G4:1 A4:1 B4:1 G4:1 | A4:6 |
                     D5:2 G4:1 A4:1 B4:1 C5:1 | D5:2 G4:2 G4:2 | E5:2 C5:1 D5:1 E5:1 F#5:1 | G5:2 G4:2 G4:2 |
                     C5:2 D5:1 C5:1 B4:1 A4:1 | B4:2 C5:1 B4:1 A4:1 G4:1 | A4:2 B4:1 A4:1 G4:1 F#4:1 | G4:6 |""",
        'chords': "G | G | C | G | Am | G | D | D | G | G | C | G | Am | G | D | G",
    },
    'toccata': {
        'title': 'Bach - Toccata in D minor (BWV 565)',
        'unit_bpm': 224, 'bar': 16, 'pickup': 0, 'mel_tr': 0, 'acc_tr': 0,
        'melody': """A5:1 G5:1 A5:6 r:2 G5:1 F5:1 E5:1 D5:1 C#5:2 | D5:8 r:8 |
                     A4:1 G4:1 A4:6 r:2 E4:2 F4:2 C#4:2 | D4:8 r:8 |
                     A3:1 G3:1 A3:6 r:2 G3:1 F3:1 E3:1 D3:1 C#3:2 | D3:4 r:4 C#4:1 E4:1 G4:1 A#4:1 C#5:1 E5:1 G5:1 A#5:1 |
                     C#5+E5+G5+A#5:8 r:8 | D4+F#4+A4+D5:16 |""",
    },
    'mountainking': {
        'title': 'Grieg - In the Hall of the Mountain King (1875)',
        'unit_bpm': 220, 'bar': 8, 'pickup': 0, 'mel_tr': 12, 'acc_tr': 12,
        'melody': """B3:1 C#4:1 D4:1 E4:1 F#4:1 D4:1 F#4:2 | F4:1 C#4:1 F4:2 E4:1 C4:1 E4:2 |
                     B3:1 C#4:1 D4:1 E4:1 F#4:1 D4:1 F#4:1 B4:1 | A4:1 F#4:1 D4:1 F#4:1 A4:4 |
                     B3:1 C#4:1 D4:1 E4:1 F#4:1 D4:1 F#4:2 | F4:1 C#4:1 F4:2 E4:1 C4:1 E4:2 |
                     B3:1 C#4:1 D4:1 E4:1 F#4:1 D4:1 F#4:1 B4:1 | A4:1 F#4:1 D4:1 F#4:1 A4:4 |
                     F#4:1 G#4:1 A#4:1 B4:1 C#5:1 A#4:1 C#5:2 | D5:1 A#4:1 D5:2 C#5:1 A#4:1 C#5:2 |
                     F#4:1 G#4:1 A#4:1 B4:1 C#5:1 A#4:1 C#5:2 | D5:1 A#4:1 D5:2 C#5:4 |
                     B3:1 C#4:1 D4:1 E4:1 F#4:1 D4:1 F#4:2 | F4:1 C#4:1 F4:2 E4:1 C4:1 E4:2 |
                     B3:1 C#4:1 D4:1 E4:1 F#4:1 D4:1 F#4:1 B4:1 | A4:1 F#4:1 D4:1 F#4:1 B4:4 |""",
        'accomp': """B2:2 F#3:2 B2:2 F#3:2 | C#3:2 G#3:2 C3:2 G3:2 | B2:2 F#3:2 B2:2 F#3:2 | D3:2 A3:2 D3:2 A3:2 |
                     B2:2 F#3:2 B2:2 F#3:2 | C#3:2 G#3:2 C3:2 G3:2 | B2:2 F#3:2 B2:2 F#3:2 | D3:2 A3:2 D3:2 A3:2 |
                     F#2:2 C#3:2 F#2:2 C#3:2 | F#2:2 C#3:2 F#2:2 C#3:2 | F#2:2 C#3:2 F#2:2 C#3:2 | F#2:2 C#3:2 F#2:2 C#3:2 |
                     B2:2 F#3:2 B2:2 F#3:2 | C#3:2 G#3:2 C3:2 G3:2 | B2:2 F#3:2 B2:2 F#3:2 | B2:2 F#3:2 B2:4 |""",
    },
    'funeralmarch': {
        'title': 'Chopin - Funeral March (Piano Sonata No. 2, 1839)',
        'unit_bpm': 216, 'bar': 16, 'pickup': 0, 'mel_tr': 12, 'acc_tr': 12,
        'melody': """A#3:4 A#3:3 A#3:1 A#3:8 | C#4:3 C4:1 C4:3 A#3:1 A#3:3 A3:1 A#3:4 |
                     A#3:4 A#3:3 A#3:1 A#3:8 | C#4:3 C4:1 C4:3 A#3:1 A#3:3 A3:1 A#3:4 |
                     A#3:4 A#3:3 A#3:1 A#3:8 | C#4:3 C4:1 C4:3 A#3:1 A#3:3 A3:1 A#3:4 |
                     A#3:4 A#3:3 A#3:1 A#3:8 | C#4:3 C4:1 C4:3 A#3:1 A#3:3 A3:1 A#3:4 |""",
        'accomp': """A#1+F2+C#3:4 F#1+C#2+A#2:4 A#1+F2+C#3:4 F#1+C#2+A#2:4 | A#1+F2+C#3:4 F#1+C#2+A#2:4 A#1+F2+C#3:4 F#1+C#2+A#2:4 |
                     A#1+F2+C#3:4 F#1+C#2+A#2:4 A#1+F2+C#3:4 F#1+C#2+A#2:4 | A#1+F2+C#3:4 F#1+C#2+A#2:4 A#1+F2+C#3:4 F#1+C#2+A#2:4 |
                     A#1+F2+C#3:4 F#1+C#2+A#2:4 A#1+F2+C#3:4 F#1+C#2+A#2:4 | A#1+F2+C#3:4 F#1+C#2+A#2:4 A#1+F2+C#3:4 F#1+C#2+A#2:4 |
                     A#1+F2+C#3:4 F#1+C#2+A#2:4 A#1+F2+C#3:4 F#1+C#2+A#2:4 | A#1+F2+C#3:4 F#1+C#2+A#2:4 A#1+F2+C#3:8 |""",
    },
    'scarborough': {
        'title': 'Scarborough Fair (traditional English ballad)',
        'unit_bpm': 96, 'bar': 3, 'pickup': 0, 'mel_tr': 12, 'acc_tr': 0, 'pattern': 'waltz',
        'melody': """D4:2 D4:1 | A4:2 A4:1 | E4:1.5 F4:0.5 E4:1 | D4:3 | r:1 A4:1 C5:1 | D5:2 C5:1 | A4:1 B4:1 G4:1 | A4:3 |
                     r:2 D5:1 | D5:2 D5:1 | C5:2 A4:1 | A4:1 G4:1 F4:1 | E4:1 C4:2 | D4:2 A4:1 | G4:2 F4:1 | E4:1 D4:1 C4:1 | D4:3 |""",
        'chords': "Dm | Dm | C | Dm | Dm | F | C | Dm | Dm | F | Am | F | C | Dm | C | C | Dm",
    },
    'auldlangsyne': {
        'title': 'Auld Lang Syne (traditional Scottish, 1788)',
        'unit_bpm': 190, 'bar': 8, 'pickup': 2, 'mel_tr': 12, 'acc_tr': 0, 'pattern': 'oompah',
        'melody': """C4:2 |
                     F4:3 F4:1 F4:2 A4:2 | G4:3 F4:1 G4:2 A4:2 | F4:3 F4:1 A4:2 C5:2 | D5:6 D5:2 |
                     C5:3 A4:1 A4:2 F4:2 | G4:3 F4:1 G4:2 A4:1 G4:1 | F4:3 D4:1 D4:2 C4:2 | F4:6 D5:2 |
                     C5:3 A4:1 A4:2 F4:2 | G4:3 F4:1 G4:2 D5:2 | C5:3 A4:1 A4:2 C5:2 | D5:6 F5:2 |
                     C5:3 A4:1 A4:2 F4:2 | G4:3 F4:1 G4:2 A4:1 G4:1 | F4:3 D4:1 D4:2 C4:2 | F4:8 |""",
        'chords': "- | F | C | F | Bb | F | C | Bb C | F | F | C | F | Bb | F | C | Bb C | F",
    },
    'canon': {
        'title': 'Pachelbel - Canon in D (c. 1690)',
        'unit_bpm': 140, 'bar': 8, 'pickup': 0, 'mel_tr': 0, 'acc_tr': 0,
        'melody': """F#5:4 E5:4 | D5:4 C#5:4 | B4:4 A4:4 | B4:4 C#5:4 |
                     D5:2 C#5:2 B4:2 A4:2 | G4:2 F#4:2 G4:2 E4:2 | D4:2 F#4:2 A4:2 G4:2 | F#4:2 D4:2 F#4:2 E4:2 |
                     F#5+D5:2 C#5:2 E5+B4:2 A4:2 | D5+G4:2 F#4:2 C#5+G4:2 E4:2 | B4+D4:2 F#4:2 A4+C#4:2 G4:2 | B4+F#4:2 D4:2 C#5+F#4:2 E4:2 |
                     D5:8 |""",
        'accomp': """D3:4 A2:4 | B2:4 F#2:4 | G2:4 D2:4 | G2:4 A2:4 |
                     D3:4 A2:4 | B2:4 F#2:4 | G2:4 D2:4 | G2:4 A2:4 |
                     D3:4 A2:4 | B2:4 F#2:4 | G2:4 D2:4 | G2:4 A2:4 |
                     D3:8 |""",
    },
    'habanera': {
        'title': 'Bizet - Habanera (Carmen, 1875)',
        'unit_bpm': 270, 'bar': 8, 'pickup': 0, 'mel_tr': 0, 'acc_tr': 0,
        'melody': """D5:3 C#5:1 C5:2 C5:2 | B4:3 A#4:1 A4:2 A4:2 | G#4:2 G4:2 F4:3 E4:1 | F4:2 G4:1 F4:1 E4:4 |
                     D5:3 C#5:1 C5:2 C5:2 | B4:3 A#4:1 A4:2 A4:2 | G#4:2 G4:2 F4:3 E4:1 | D4:8 |
                     D6:3 C#6:1 C6:2 C6:2 | B5:3 A#5:1 A5:2 A5:2 | G#5:2 G5:2 F5:3 E5:1 | F5:2 G5:1 F5:1 E5:4 |
                     D6:3 C#6:1 C6:2 C6:2 | B5:3 A#5:1 A5:2 A5:2 | G#5:2 G5:2 F5:3 E5:1 | D5:8 |""",
        'accomp': """D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 |
                     D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 |
                     D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 |
                     D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 | D3:3 A3:1 D4:2 A3:2 | D3+A3+D4:8 |""",
    },
    'cancan': {
        'title': 'Offenbach - Can-Can (Orpheus in the Underworld, 1858)',
        'unit_bpm': 280, 'bar': 4, 'pickup': 0, 'mel_tr': 0, 'acc_tr': 0, 'pattern': 'march',
        'melody': """C5:4 | C5:1 D5:1 F5:1 E5:1 | D5:2 G5:2 | G5:1 A5:1 E5:1 F5:1 | D5:2 D5:2 | D5:1 F5:1 E5:1 D5:1 | C5:1 C6:1 B5:1 A5:1 | G5:1 F5:1 E5:1 D5:1 |
                     C5:4 | C5:1 D5:1 F5:1 E5:1 | D5:2 G5:2 | G5:1 A5:1 E5:1 F5:1 | D5:2 D5:2 | D5:1 F5:1 E5:1 D5:1 | C5:1 G5:1 E5:1 D5:1 | C5:2 r:2 |
                     C5:4 | C5:1 D5:1 F5:1 E5:1 | D5:2 G5:2 | G5:1 A5:1 E5:1 F5:1 | D5:2 D5:2 | D5:1 F5:1 E5:1 D5:1 | C5:1 C6:1 B5:1 A5:1 | G5:1 F5:1 E5:1 D5:1 |
                     C5:4 | C5:1 D5:1 F5:1 E5:1 | D5:2 G5:2 | G5:1 A5:1 E5:1 F5:1 | D5:2 D5:2 | D5:1 F5:1 E5:1 D5:1 | C5:1 G5:1 E5:1 D5:1 | C5:2 r:2 |""",
        'chords': """C | C | G | G | G7 | G7 | C | G | C | C | G | G | G7 | G7 | C G | C |
                     C | C | G | G | G7 | G7 | C | G | C | C | G | G | G7 | G7 | C G | C""",
    },
}

CHORDS = {'': [0, 4, 7], 'm': [0, 3, 7], '7': [0, 4, 7, 10], 'm7': [0, 3, 7, 10], 'dim': [0, 3, 6], 'maj7': [0, 4, 7, 11]}


def midi(name):
    n = NAMES[name[0]]
    rest = name[1:]
    while rest and rest[0] in '#b':
        n += 1 if rest[0] == '#' else -1
        rest = rest[1:]
    return n + 12 * (int(rest) + 1)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def parse(text, bar, pickup, what):
    """-> [(time in units, [midi notes])], total units. Checks bar lengths."""
    ev, t = [], 0.0
    bars = [b.split() for b in text.replace('\n', ' ').split('|')]
    bars = [b for b in bars if b]
    for i, toks in enumerate(bars):
        start = t
        for tok in toks:
            notes, dur = tok.split(':')
            dur = float(dur)
            if notes != 'r':
                ev.append((t, [midi(n) for n in notes.split('+')]))
            t += dur
        want = pickup if (i == 0 and pickup) else bar
        if abs((t - start) - want) > 1e-6:
            print('  %s bar %d: %.2f units, expected %s  (%s)' % (what, i + 1, t - start, want, ' '.join(toks)))
    return ev, t


def chord_notes(sym):
    root = sym[0]
    k = 1
    if len(sym) > 1 and sym[1] in '#b':
        k = 2
    r = midi(root + sym[1:k] + '3') if k == 2 else midi(root + '3')
    q = sym[k:]
    return r, [r + 12 + iv for iv in CHORDS[q]]


def accomp_from_chords(text, bar, pickup, pattern):
    ev, t = [], 0.0
    bars = [b.split() for b in text.replace('\n', ' ').split('|')]
    for i, syms in enumerate(bars):
        length = pickup if (i == 0 and pickup) else bar
        if not syms or syms == ['-']:
            t += length
            continue
        part = length / len(syms)
        for k, sym in enumerate(syms):
            t0 = t + k * part
            bass, ch = chord_notes(sym)
            if pattern == 'waltz':
                ev.append((t0, [bass]))
                for beat in (1, 2):
                    if beat * part / 3 < part:
                        ev.append((t0 + beat * part / 3, ch[1:3] if len(ch) > 2 else ch))
            elif pattern in ('six8', 'march'):
                ev.append((t0, [bass]))
                ev.append((t0 + part / 2, ch[:3]))
            elif pattern == 'oompah':
                if part >= length:                       # whole bar: bass, chord, fifth, chord
                    ev.append((t0, [bass]))
                    ev.append((t0 + part / 4, ch[1:3]))
                    ev.append((t0 + part / 2, [bass + 7]))
                    ev.append((t0 + 3 * part / 4, ch[1:3]))
                else:                                    # half bar: bass + chord
                    ev.append((t0, [bass]))
                    ev.append((t0 + part / 2, ch[1:3]))
            elif pattern == 'arp':
                for j, n in enumerate([bass, bass + 7, bass + 12]):
                    ev.append((t0 + j, [n]))
            else:
                ev.append((t0, [bass] + ch[:3]))
        t += length
    return ev, t


# ------------------------------------------------------------------------------------- sound
class Box:
    """One particular old music box: its comb's tuning faults are fixed per tune (seed)."""

    def __init__(self, seed, notes):
        self.rng = np.random.default_rng(seed)
        pitches = sorted(set(notes))
        self.cents = {p: float(np.clip(self.rng.normal(0, 8), -20, 20)) for p in pitches}
        for p in self.rng.choice(pitches, size=min(2, len(pitches)), replace=False):
            self.cents[int(p)] += float(self.rng.choice([-1, 1]) * self.rng.uniform(25, 40))   # sour teeth
        common = {}
        for n in notes:
            common[n] = common.get(n, 0) + 1
        rare = [p for p in pitches if common[p] <= 3] or pitches
        self.dead = {int(self.rng.choice(rare))}                                               # a broken tooth
        self.last = {}

    def tine(self, m, t0, vel):
        rng = self.rng
        n = int(SR * 2.2)
        t = np.arange(n) / SR
        f = hz(m) * 2 ** (self.cents.get(m, 0.0) / 1200)
        if m in self.dead:                                                    # dull tick, no ring
            s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.035) * 0.5
            s += rng.normal(0, 1, n) * np.exp(-t / 0.006) * 0.35
            return s * vel
        tau = 1.3 * np.sqrt(440.0 / f)
        s = np.sin(2 * np.pi * f * t) * np.exp(-t / tau)
        s += 0.10 * np.sin(2 * np.pi * 2.01 * f * t + 0.3) * np.exp(-t / (tau * 0.4))
        for ratio, amp, d in ((5.93, 0.26, 0.08), (11.2, 0.10, 0.03), (17.6, 0.05, 0.012)):
            if f * ratio < SR / 2.2:
                s += amp * np.sin(2 * np.pi * f * ratio * t + rng.uniform(0, 6)) * np.exp(-t / d)
        s *= np.clip(t / 0.0012, 0, 1)
        s += rng.normal(0, 1, n) * np.exp(-t / 0.0015) * 0.32                 # the pin scraping the tooth
        prev = self.last.get(m)
        if prev is not None and t0 - prev < 0.35:                             # still ringing: the damper buzzes
            bz = int(SR * 0.04)
            buzz = np.sign(np.sin(2 * np.pi * f * 0.5 * t[:bz])) * rng.normal(0.6, 0.2, bz) * np.exp(-t[:bz] / 0.015)
            s[:bz] += buzz * 0.35
        self.last[m] = t0
        return s * vel * (0.85 + 0.3 * rng.random())


def lowpass(x, fc):
    spec = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    spec *= 1 / np.sqrt(1 + (fr / fc) ** 4)
    return np.fft.irfft(spec, len(x))


def highpass(x, fc):
    spec = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    spec *= 1 / np.sqrt(1 + (fc / np.maximum(fr, 1)) ** 4)
    return np.fft.irfft(spec, len(x))


def reverb(x, rng, mix=0.18, length=0.8):
    n = int(SR * length)
    t = np.arange(n) / SR
    ir = rng.normal(0, 1, n) * np.exp(-t / 0.18)
    ir[: int(SR * 0.01)] = 0
    ir = lowpass(ir, 3500)
    ir /= np.sqrt((ir ** 2).sum())
    m = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]
    return x + mix * wet / (np.abs(wet).max() + 1e-9) * np.abs(x).max()


def age(x, rng, start_grind=True):
    """Mechanism + attic: governor whirr, spring grind, hiss, crackle, thin old tone."""
    n = len(x)
    t = np.arange(n) / SR
    fan = lowpass(highpass(rng.normal(0, 1, n), 500), 1400)
    fan = fan / (np.abs(fan).max() + 1e-9) * (0.6 + 0.4 * np.sin(2 * np.pi * 19 * t))
    x = x + fan * 0.018
    hiss = lowpass(rng.normal(0, 1, n), 5000)
    x = x + hiss / (np.abs(hiss).max() + 1e-9) * 0.012
    crack = np.zeros(n)
    k = rng.poisson(7 * n / SR)
    pos = rng.integers(0, n - 40, k)
    for p in pos:                                                             # dust and scratches
        a = rng.choice([1, -1]) * rng.exponential(0.06)
        L = rng.integers(3, 30)
        crack[p:p + L] += a * np.exp(-np.arange(L) / (L / 3))
    x = x + highpass(crack, 1200)
    if start_grind:                                                           # spring released
        g = int(SR * 0.35)
        gr = rng.normal(0, 1, g) * np.abs(np.sin(np.linspace(0, 40, g))) * np.exp(-np.arange(g) / (g / 2))
        x[:g] += highpass(gr, 900) * 0.05
    x = highpass(lowpass(x, 6500), 180)                                       # small wooden box, old comb
    return np.tanh(x * 1.6) / 1.6


def render(tune, events, total, wind_down, seed, gap=0.0):
    """events: [(units, [midi], velocity)]. Tempo wavers (governor); with wind_down the spring
    runs out over the last 3 bars."""
    rng = np.random.default_rng(seed + 1)
    spu = 60.0 / tune['unit_bpm']
    end_units = total + gap
    grid = np.linspace(0, end_units, int(end_units * 32) + 2)
    wob = 1 + 0.02 * np.sin(2 * np.pi * grid * spu / 3.3 + 1.0) + 0.012 * np.sin(2 * np.pi * grid * spu / 1.1)
    if wind_down:
        k0 = total - 3 * tune['bar']
        slow = np.where(grid > k0, 1 - 0.5 * np.clip((grid - k0) / (total - k0), 0, 1) ** 1.5, 1.0)
        wob = wob * slow
    if gap:                                                                    # loop: tempo wobble must close the loop
        wob = 1 + 0.02 * np.sin(2 * np.pi * grid / end_units * max(1, round(end_units * spu / 3.3)))
    secs = np.concatenate([[0], np.cumsum(spu / wob[:-1] * np.diff(grid))])
    t_end = np.interp(end_units, grid, secs)
    out = np.zeros(int(t_end * SR) + SR * 3)
    box = Box(seed, [m for _, ms, _ in events for m in ms])
    for u, ms, vel in sorted(events, key=lambda e: e[0]):
        ts = float(np.interp(u, grid, secs)) + rng.normal(0, 0.006)
        for j, m in enumerate(ms):
            tj = max(0.0, ts + j * 0.004 + rng.normal(0, 0.002))              # chords roll a little
            s = box.tine(m, tj, vel)
            i0 = int(tj * SR)
            out[i0:i0 + len(s)] += s[:len(out) - i0]
    return out, int(t_end * SR)


def tune_events(tid):
    tu = TUNES[tid]
    mel, total = parse(tu['melody'], tu['bar'], tu['pickup'], tid + ' melody')
    if 'accomp' in tu:
        acc, at = parse(tu['accomp'], tu['bar'], tu['pickup'], tid + ' accomp')
    elif 'chords' in tu:
        acc, at = accomp_from_chords(tu['chords'], tu['bar'], tu['pickup'], tu.get('pattern', 'block'))
    else:
        acc, at = [], total                              # solo line (e.g. the organ toccata)
    if abs(at - total) > 1e-6:
        print('  %s: melody %.1f units, accompaniment %.1f' % (tid, total, at))
    ev = [(u, [m + tu['mel_tr'] for m in ms], 1.0) for u, ms in mel]
    ev += [(u, [m + tu['acc_tr'] for m in ms], 0.5) for u, ms in acc]
    return ev, max(total, at)


LEVEL = 0.1   # peak level of the written samples (0.8 until Music Boxes 1.1.0, 0.2 in 1.1.1-1.1.4, 0.1 from 1.1.5: the user found it too loud each time)


def save_ogg(path, x, peak=None):
    x = x / ((np.abs(x).max() if peak is None else peak) + 1e-9) * LEVEL
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with tempfile.TemporaryDirectory() as td:
        wav_path = os.path.join(td, 'x.wav')
        with wave.open(wav_path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        os.makedirs(os.path.dirname(path), exist_ok=True)
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', wav_path,
                        '-c:a', 'libvorbis', '-q:a', '3', path], check=True)
    return len(x) / SR


def make(tid, seed):
    tu = TUNES[tid]
    ev, total = tune_events(tid)
    rng = np.random.default_rng(seed + 7)
    # once, winding down
    x, end = render(tu, ev, total, True, seed)
    x = x[: end + int(SR * 2.0)]
    tail = int(SR * 0.5)
    x[-tail:] *= np.linspace(1, 0, tail)
    x = age(reverb(x, rng), rng)
    base = 'tpmb_' + SHORT.get(tid, tid)
    assert len(base) + 2 <= 15, 'sample name too long for the game: ' + base
    secs = save_ogg(os.path.join(OUT, base + '_p.ogg'), x)
    # tails: the same piece from every SEG seconds on (<base>_1, _2 ...), at the same loudness. A
    # box whose tune the engine dropped while the player was away picks it up again from one.
    peak, fade = np.abs(x).max(), int(SR * 0.01)
    for k in range(1, len(TAIL_KEYS) + 1):
        a = int(k * SEG * SR)
        if a >= len(x) - SR * 3:
            break
        y = x[a:].copy()
        y[:fade] *= np.linspace(0, 1, fade)
        save_ogg(os.path.join(OUT, '%s_%s.ogg' % (base, TAIL_KEYS[k - 1])), y, peak)
    # loop: the piece + a pause, ringing folded back over the start
    gap = tu['bar'] - (total % tu['bar']) if total % tu['bar'] else tu['bar'] / 2
    y, end = render(tu, ev, total, False, seed, gap=gap)
    loop = y[:end].copy()
    tl = y[end:]
    loop[: len(tl)] += tl[: len(loop)]
    m = len(loop)
    loop = reverb(np.concatenate([loop, loop]), rng)[m:]
    loop = age(loop, rng, start_grind=False)
    lsecs = save_ogg(os.path.join(OUT, base + '_l.ogg'), loop)
    print('%-13s play %.1f s, loop %.1f s  (%s)' % (tid, secs, lsecs, tu['title']))
    return {'title': tu['title'], 'file': base, 'seconds': round(secs, 1)}


def main():
    only = sys.argv[1:]
    path = os.path.join(ART, 'tunes.json')
    info = json.load(open(path)) if os.path.exists(path) else {}
    info.pop('waltz', None)
    for i, tid in enumerate(TUNES):
        if only and tid not in only:
            continue
        info[tid] = make(tid, 100 + i)
    info = {k: info[k] for k in TUNES if k in info}
    json.dump(info, open(path, 'w'), indent=1)


if __name__ == '__main__':
    main()
