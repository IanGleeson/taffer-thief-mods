"""Build helper for the ThiefPurse family of mods.

usage (from anywhere):
    python -I mods-src/build.py dev [pkg ...]  # copy packages (all, or the ones named) + devtools into <game>/res for testing
                                               # (name only packages that are NOT enabled as .kpf, or scripts load twice)
    python -I mods-src/build.py dist [pkg ...] # build <game>/mods/<name>.kpf for release packages (names: kpf_names.json)
    python -I mods-src/build.py clean          # remove <game>/res

Each package folder contains: modinfo.json, README.txt, modimage.png (Mods menu picture), sq_scripts/*.nut, dbmods/*.dml, bitmap/*, menu/*, intrface/*, obj/*, snd/* and fam/* (optional)
Folders starting with "_" (e.g. _devtools) are dev-only and never packaged.

BUNDLES: the game keeps only the first 255 characters of its enabled-mods list (cam_mod.ini
mod_path), so the mods ship as a few bundles. A bundle folder has modinfo.json, README.txt,
modimage.png and bundle.json ({"parts": [...]}); its .kpf holds all its parts' files. A part is
a folder with part.json (its title/description) instead of modinfo.json; it isn't shipped on its
own. "dev" accepts bundle or part names.
"""
import json, os, shutil, sys, zipfile

SRC = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(SRC)
RES = os.path.join(GAME, 'res')
MODS = os.path.join(GAME, 'mods')


def packages(include_dev=False):
    out = []
    for name in sorted(os.listdir(SRC)):
        p = os.path.join(SRC, name)
        if not os.path.isdir(p) or name.startswith('.') or name == '__pycache__':
            continue
        if name.startswith('_') and not include_dev:
            continue
        if not name.startswith('_') and not os.path.exists(os.path.join(p, 'modinfo.json')):
            continue                              # tools/, bundle parts etc. - not a package
        out.append(name)
    return out


def parts(pkg):
    """The source folders a package is built from: a bundle's parts, or the package itself."""
    bj = os.path.join(SRC, pkg, 'bundle.json')
    if os.path.exists(bj):
        return json.load(open(bj, encoding='utf-8'))['parts']
    return [pkg]


def bundle_of(part):
    for pkg in packages():
        if part in parts(pkg) and pkg != part:
            return pkg
    return None


# Files shared by several packages (identical copies, so it doesn't matter
# which package's copy the game ends up using): game path -> (source, packages)
SHARED = {
    # (menu/options_kbmbinds.rml "Select Sleep Dart/Smoke Bomb" entries: dropped - the game doesn't
    #  read menu files from mod .kpf packages; _shared/options_kbmbinds.rml kept for reference)
    'obj/txt16/TPenv.png': ('_shared/obj/txt16/TPenv.png', ['sleepdarts', 'smokebombs', 'musicbox', 'flarearrows', 'decoybell', 'markingdarts', 'listeningcone', 'glasseye', 'slowfall', 'vinearrows']),   # model materials
    'obj/txt16/TPrim.png': ('_shared/obj/txt16/TPrim.png', ['sleepdarts', 'smokebombs', 'musicbox', 'flarearrows', 'decoybell', 'markingdarts', 'listeningcone', 'glasseye', 'slowfall', 'vinearrows']),
}


INCLUDE = '//@include '
DEFLATE_MIS = True     # rebuilt .mis files compress ~6:1; the game reads deflated kpf entries (tested before release)


def content(ap):
    """A file's bytes; in .nut scripts, a line '//@include <name>' is replaced by
    _shared/sq/<name> (shared code pasted into every mod that uses it)."""
    data = open(ap, 'rb').read()
    if not ap.endswith('.nut') or INCLUDE.encode() not in data:
        return data
    out = []
    for line in data.decode('utf-8').split('\n'):
        if line.strip().startswith(INCLUDE):
            name = line.strip()[len(INCLUDE):].strip()
            sp = os.path.join(SRC, '_shared', 'sq', name)
            text = open(sp, encoding='utf-8').read().rstrip('\n')
            # the shared file's version: its last change (minutes), so the newest copy loaded wins
            out.append(text.replace('__SHARED_VERSION__', str(int(os.path.getmtime(sp)) // 60)))
        else:
            out.append(line)
    return '\n'.join(out).encode('utf-8')


def payload(pkg):
    """(relative path, absolute path) of every game-facing file in a package (a bundle: all its parts)."""
    done = set()
    for part in parts(pkg):
        for rel, (src, pkgs) in SHARED.items():
            if part in pkgs and rel not in done:
                done.add(rel)
                yield rel, os.path.join(SRC, src)
        root = os.path.join(SRC, part)
        for sub in ('sq_scripts', 'dbmods', 'bitmap', 'menu', 'intrface', 'obj', 'mesh', 'snd', 'config', 'schema', 'books', 'localization', 'guide', 'fam'):
            d = os.path.join(root, sub)
            if not os.path.isdir(d):
                continue
            for dirpath, _, files in os.walk(d):
                for f in sorted(files):
                    ap = os.path.join(dirpath, f)
                    yield os.path.relpath(ap, root).replace(os.sep, '/'), ap
        md = os.path.join(root, 'missions')          # rebuilt missions (Climbing Routes): kpf root, replace T1 Fixed's
        if os.path.isdir(md):
            for f in sorted(os.listdir(md)):
                if f.lower().endswith('.mis'):
                    yield f, os.path.join(md, f)


def dev(names=None):
    if os.path.isdir(RES):
        shutil.rmtree(RES)
    seen = {}
    want = None
    if names:
        want = set()
        for n in names:
            want.update(parts(n) if os.path.exists(os.path.join(SRC, n, 'bundle.json')) else [n])
    units = [p for p in packages(include_dev=True) if p.startswith('_')]
    for pkg in packages():
        units += parts(pkg)
    for n in names or []:                     # packages kept inside a dev folder (e.g. _coop/tfcoop)
        if '/' in n and n not in units:
            units.append(n)
    for pkg in units:
        if want is not None and pkg not in want and not pkg.startswith('_'):
            continue
        for rel, ap in payload(pkg):
            if rel in seen:
                if rel in SHARED:
                    continue                      # identical shared copy
                sys.exit(f'name clash: {rel} in {pkg} and {seen[rel]}')
            seen[rel] = pkg
            dst = os.path.join(RES, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(content(ap))
            print(f'  res/{rel:40} <- {pkg}')


def kpf_name(pkg):
    """The release file name of a package (kpf_names.json; short, for the 255-character mod list)."""
    f = os.path.join(SRC, 'kpf_names.json')
    names = json.load(open(f, encoding='utf-8'))['names'] if os.path.exists(f) else {}
    return names.get(pkg, pkg)


def stage(pkg, dest):
    """Copy one package's game files (includes expanded) into dest, e.g. a test run's res folder."""
    for rel, ap in payload(pkg):
        dst = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(content(ap))
        print(f'  {rel:40} <- {pkg}')


def dist(names):
    for pkg in names or packages():
        root = os.path.join(SRC, pkg)
        out = os.path.join(MODS, kpf_name(pkg) + '.kpf')
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_STORED) as z:
            for f in ('modinfo.json', 'README.txt', 'modimage.png'):
                if os.path.exists(os.path.join(root, f)):
                    z.write(os.path.join(root, f), f)
            for rel, ap in payload(pkg):
                zi = zipfile.ZipInfo(rel, date_time=(2026, 12, 5, 0, 0, 0))
                if rel.lower().endswith('.mis') and DEFLATE_MIS:
                    zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, content(ap))
        gd = os.path.join(root, 'guide')            # spoiler guide (Climbing Routes): also a plain folder in the game folder
                                                    # (not in mods/: the game lists every folder there as a mod)
        if os.path.isdir(gd):
            info = json.load(open(os.path.join(root, 'modinfo.json'), encoding='utf-8'))
            plain = os.path.join(GAME, info['title'] + ' guide')
            if os.path.isdir(plain):
                shutil.rmtree(plain)
            shutil.copytree(gd, plain)
            print(f'  {info["title"]} guide/ in the game folder ({len(os.listdir(plain))} files)')
        with zipfile.ZipFile(out) as z:
            assert z.testzip() is None
            print(f'  mods/{kpf_name(pkg)}.kpf ({pkg}): {len(z.namelist())} files')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'dev':
        dev(sys.argv[2:])
    elif cmd == 'dist':
        dist(sys.argv[2:])
    elif cmd == 'stage':                      # stage <package> <folder>
        stage(sys.argv[2], sys.argv[3])
    elif cmd == 'clean':
        if os.path.isdir(RES):
            shutil.rmtree(RES)
        print('res removed')
    else:
        print(__doc__)
