"""Build the Weapon Wheel art from the game's own data, rendered in Blender.

usage: python -I mods-src/tools/build_wheel_art.py [--only item,item] [--skip-render]

1. extracts each weapon's model (.bin -> .obj via darkbin.py) and texture, the
   wheel font (Podkova) and the item names/descriptions from the game files;
2. writes a manifest and runs Blender (render_wheel_assets.py) to render:
   item stills + spin frames, name/description/count text, the gold pointer;
3. results go to mods-src/weaponwheel/art_src/ (masters, not packaged).
"""
import json
import os
import re
import subprocess
import sys
import zipfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(TOOLS)
GAME = os.path.dirname(SRC)
OUT = os.path.join(SRC, 'weaponwheel', 'art_src')
WORK = os.path.join(OUT, '_work')
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
sys.path.insert(0, TOOLS)
import darkbin  # noqa: E402

ARCHIVES = [os.path.join(GAME, 'mods', 'thiefee.kpf'), os.path.join(GAME, 'mods', 't1fixed.kpf'),
            os.path.join(GAME, 'thief.kpf'), os.path.join(GAME, 'base.kpf')]

# key: wheel id; model: .bin name; name/desc: localization keys (or literal text)
# pose: degrees - yaw flips the model, tilt turns it in the screen plane
# ARROW (arrows and darts): drawn diagonally like the sword and 2.5x thicker, framed tighter -
# side-on at full length they were 1-2 pixel lines on the wheel. rope: a rope coil on the shaft
# (from, to: fractions of the length from the fletching end; the Rope Arrow uses the plain arrow model).
ARROW = {'yaw': 180, 'tilt': 45, 'thick': 2.5, 'zoom': 1.2}
ITEMS = [
    {'key': 'sword',      'model': 'swords',   'name': 'Name_Swords',     'desc': 'use_sword',      'tilt': 135},
    {'key': 'blackjack',  'model': 'blacjack', 'name': 'Name_Blackjack',  'desc': 'use_blackjack',  'tilt': 30},
    {'key': 'broadhead',  'model': 'arrow',    'name': 'Name_broadhead',  'desc': 'use_broadhead',  **ARROW},
    {'key': 'water',      'model': 'arrowwat', 'name': 'Name_water',      'desc': 'use_water',      **ARROW},
    {'key': 'firearr',    'model': 'arrowfir', 'name': 'Name_firearr',    'desc': 'use_fire',       **ARROW},
    {'key': 'eartharrow', 'model': 'ertharo',  'name': 'Name_EarthArrow', 'desc': 'use_moss',       **ARROW},
    {'key': 'gasarrow',   'model': 'arrowgas', 'name': 'Name_GasArrow',   'desc': 'use_gasarrow',   **ARROW},
    {'key': 'ropearrow',  'model': 'arrow',    'name': 'Name_RopeArrow',  'desc': 'use_rope',       **ARROW, 'rope': (0.55, 0.78)},
    {'key': 'noise',      'model': 'noisearr', 'name': 'Name_noise',      'desc': 'use_noisemaker', **ARROW},
    # our own models (tools/make_item_models.py writes them to _work/ - run that first)
    {'key': 'tp_sleepdart', 'model': 'tpdart', 'own_tex': 'TPdart.png', 'name': '=Sleep Dart',
     'desc': "=A needle dart carrying a vial of sleeping draught. Silently knocks out anyone who hasn't noticed something is wrong.",
     **ARROW, 'thick': 4.0},
    {'key': 'tp_markdart', 'model': 'tpmdart', 'own_tex': 'TPmdart.png', 'name': '=Marking Dart',
     'desc': '=Tipped with phosphor paste. Hit a guard and for three minutes you can see where he is, even through walls.',
     **ARROW, 'thick': 4.0, 'pitch': 80, 'round_tip': 0.14},
    {'key': 'tp_flarearrow', 'model': 'tpflare', 'own_tex': 'TPflare.png', 'name': '=Flare Arrow',
     'desc': '=Ignites where it lands and burns blinding white for ten seconds, lighting up everything around it - you included. The undead in its light burn away.',
     **ARROW},
    {'key': 'tp_vinearrow', 'model': 'tpvine', 'own_tex': 'TPvine.png', 'name': '=Vine Arrow',
     'desc': '=Its vine catches on stone, tile and metal as well as wood, and hangs down to climb.',
     **ARROW},
    # ---- tools wheel (X)
    {'key': 'flashbomb',     'model': 'flashbom', 'name': 'Name_Flashbomb',     'desc': 'use_flash'},
    {'key': 'holyh2o',       'model': 'hwflask',  'name': 'Name_HolyH2O',       'desc': 'use_holywater'},
    {'key': 'gasmine',       'model': 'gasmine',  'name': 'Name_GasMine',       'desc': 'use_gasmine', 'pitch': 35},
    {'key': 'mine',          'model': 'expmine',  'name': 'Name_Mine',          'desc': 'use_mine', 'pitch': 35},
    {'key': 'lockpicklg',    'model': 'lockpick', 'name': 'Name_TrLockPick',    'desc': 'use_lockpick', 'tilt': 45},
    {'key': 'lockpicksm',    'model': 'lockpisq', 'name': 'Name_SqLockPick',    'desc': 'use_lockpick', 'tilt': 45},
    {'key': 'speedpotion',   'model': 'speedpot', 'name': 'Name_SpeedPotion',   'desc': 'use_speed'},
    {'key': 'compass',       'model': 'compass',  'name': 'Name_compass',       'desc': '=Shows which way is north.', 'pitch': 70},
    {'key': 'healingpotion', 'model': 'vile1',    'name': 'Name_HealingPotion', 'desc': 'use_healing'},
    {'key': 'airpotion',     'model': 'airpot',   'name': 'Name_AirPotion',     'desc': 'use_breath'},
    {'key': 'tp_smokebomb',  'model': 'tpsmkpot', 'own_tex': 'TPsmkpot.png', 'name': '=Smoke Bomb',
     'desc': '=Bursts into a thick cloud of smoke that hides you and blinds guards looking through it.',
     'pitch': 15},
    {'key': 'tp_glasseye', 'model': 'tpeye', 'own_tex': 'TPeye.png', 'name': '=Glass Eye',
     'desc': '=Throw it, then look through it. Moving brings your view back.',
     'yaw': 330, 'tilt': 10},
    {'key': 'tp_decoybell',  'model': 'tpbell', 'own_tex': 'TPbell.png', 'name': '=Decoy Bell',
     'desc': '=Rolls a long way without a sound, then rings once it stops - and guards come to see what it was.',
     'pitch': 25},
    {'key': 'tp_slowfall',   'model': 'tpslowf', 'own_tex': 'TPslowf.png', 'name': '=Slow-Fall Potion',
     'desc': '=For five seconds you fall slowly and move slowly. A fall already under way is checked.',
     'yaw': 180},
    {'key': 'tp_invispotion', 'model': 'tpinvis', 'own_tex': 'TPinvis.png', 'name': '=Invisibility Potion',
     'desc': '=For ten seconds no one can see you, though they can still hear you.',
     'yaw': 180},
    {'key': 'tp_flashmine', 'model': 'tpfmine', 'own_tex': 'TPfmine.png', 'name': '=Flash Mine',
     'desc': '=Once armed, anyone who comes near sets it off, and it blinds everyone looking at it.',
     'pitch': 35},
    {'key': 'tp_flare', 'model': 'tphflare', 'own_tex': 'TPhflare.png', 'name': '=Flare',
     'desc': '=Use it to light it, and again to throw it. It burns for twenty seconds.',
     'yaw': 200, 'tilt': 20},
    {'key': 'tp_scoutorb', 'model': 'tporb', 'own_tex': 'TPorb.png', 'name': '=Scouting Orb',
     'desc': '=Throw it and see from wherever it goes. Move, or press use again, to come back.',
     'yaw': 330, 'tilt': 10},
    {'key': 'tp_gravedust', 'model': 'tpgdust', 'own_tex': 'TPgdust.png', 'name': '=Grave Dust',
     'desc': '=For a minute the undead take you for one of their own. Hurt one and that one knows you again.',
     'yaw': 210},
    {'key': 'tp_blessedoil', 'model': 'tpboil', 'own_tex': 'TPboil.png', 'name': '=Blessed Oil',
     'desc': "=Coats your sword for thirty seconds: a zombie it strikes stays down once it's cut down, and haunts take the holy touch.",
     'yaw': 200},
    {'key': 'tp_votive', 'model': 'tpvotive', 'own_tex': 'TPvotive.png', 'name': '=Votive Candle',
     'desc': '=Set it down lit. For a minute the undead keep away from it, and one that comes close burns and turns back.',
     'pitch': 15},
    {'key': 'tp_bait', 'model': 'deerleg', 'name': '=Meat Bait',
     'desc': '=Throw it, and burricks, spiders and beasts nearby go to it and eat for a while.',
     'pitch': 30, 'tilt': 20},
]


def archive_read(rel):
    """First archive (mod priority order) containing rel, case-insensitive."""
    for a in ARCHIVES:
        z = zipfile.ZipFile(a)
        for n in z.namelist():
            if n.lower() == rel.lower():
                return z.read(n)
    return None


def load_loc():
    data = archive_read('localization/loc_english.txt').decode('utf-8', 'replace')
    loc = {}
    for m in re.finditer(r'^\$(\S+)\s*=\s*"(.*)"\s*$', data, re.M):
        loc.setdefault(m.group(1), m.group(2))
    return loc


def text(loc, key):
    if key.startswith('='):
        return key[1:]
    s = loc.get(key, key)
    s = re.sub(r'\s*Cost:.*$', '', s)                  # the wheel doesn't show prices
    return s.strip()


# models the tools wheel already has art for (as named items)
TOOL_MODELS = {'airpot', 'compass', 'compass2', 'hwflask', 'lockpick', 'lockpisq', 'speedpot', 'vile1', 'flashbom', 'gasmine', 'expmine'}


def vmodel_items():
    """Items-wheel art: one entry per model (art_src/v_models.json, from a gamesys/mission scan).
    The wheel finds these by the carried object's model: TPww_m_<model>."""
    models = json.load(open(os.path.join(OUT, 'v_models.json')))
    return [dict({'key': 'm_' + m.lower(), 'model': m, 'name': '=' + m, 'desc': '=', 'notext': True},
                 **VPOSE.get(m.lower(), {}))
            for m in models if m.lower() not in TOOL_MODELS]


# poses for items-wheel models that lie flat (seen edge-on) or are rolled up (seen end-on)
_FLAT = {'pitch': 75}
_ROLLED = {'yaw': 90}
VPOSE = {m: _FLAT for m in ['key1a', 'key2a', 'key3a', 'key4a', 'key5a', 'keepmed', 'medal', 'medal2',
                            'rosary', 'torc', 'trring', 'luckcoin', 'scrollop']}
VPOSE.update({m: _ROLLED for m in ['scroll', 'hamscrol', 'lcscroll', 'lcscrosp', 'coinbig']})


def main():
    global ITEMS
    only = None
    if '--only' in sys.argv:
        only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
    if '--vmodels' in sys.argv:
        ITEMS = vmodel_items()
    os.makedirs(WORK, exist_ok=True)
    loc = load_loc()

    font = os.path.join(WORK, 'Podkova-Regular.ttf')
    open(font, 'wb').write(archive_read('fonts/Podkova-Regular.ttf'))
    # the pointer is rendered from the broadhead's head
    manifest = {'out': OUT, 'font': font, 'items': [], 'pointer': None}

    for it in ITEMS:
        if only and it['key'] not in only:
            continue
        binp = os.path.join(WORK, it['model'] + '.bin')
        objp = os.path.join(WORK, it['model'] + '.obj')
        if 'own_tex' in it:                          # our own model: .obj + texture already in _work
            texp = os.path.join(WORK, it['own_tex'])
            if not (os.path.exists(objp) and os.path.exists(texp)):
                print('  (%s: run tools/make_item_models.py first - skipped)' % it['key'])
                continue
            manifest['items'].append(dict(it, obj=objp, tex=texp, texs={},
                                          label=text(loc, it['name']), description=text(loc, it['desc'])))
            continue
        if not os.path.exists(objp):
            data = archive_read('obj/%s.bin' % it['model'])
            if data is None:
                print('  (no model for %s - skipped)' % it['key'])
                continue
            open(binp, 'wb').write(data)
            try:
                darkbin.write_obj(darkbin.read(binp), objp)
            except Exception as e:
                print('  (model %s unreadable: %s - skipped)' % (it['model'], e))
                continue
        mdl = darkbin.read(binp)
        texs = {}                                   # material name -> texture file
        for mt in mdl.mats:
            tex_name = mt['name'].rsplit('.', 1)[0]
            texp = os.path.join(WORK, tex_name + '.dds')
            if not os.path.exists(texp):
                d = archive_read('obj/txt16/%s.dds' % tex_name)
                if d is None:
                    print('  (no texture for %s material %s)' % (it['key'], mt['name']))
                    continue
                open(texp, 'wb').write(d)
            texs[mt['name']] = texp
        if not texs:
            print('  (no textures for %s - skipped)' % it['key'])
            continue
        texp = list(texs.values())[0]
        manifest['items'].append(dict(it, obj=objp, tex=texp, texs=texs,
                                      label=text(loc, it['name']), description=text(loc, it['desc'])))
        if it['key'] == 'broadhead':
            manifest['pointer'] = {'obj': objp, 'tex': texp}

    mpath = os.path.join(WORK, 'manifest.json')
    json.dump(manifest, open(mpath, 'w'), indent=1)
    for it in manifest['items']:
        if not it.get('notext'):
            print('%-13s %-18s %s' % (it['key'], it['label'], it['description'][:70]))
    if '--skip-render' in sys.argv:
        return
    r = subprocess.run([BLENDER, '-b', '--factory-startup', '-P', os.path.join(TOOLS, 'render_wheel_assets.py'),
                        '--', mpath], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.startswith(('ASSET', 'DONE', 'ERROR')) or 'Error' in line or 'Traceback' in line:
            print(line)
    if r.returncode:
        print(r.stderr[-3000:])


if __name__ == '__main__':
    main()
