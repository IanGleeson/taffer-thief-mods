"""Build helper for Taffer's mods.

usage (from anywhere):
    python -I mods-src/build.py dev [pkg ...]  # copy packages (all, or the ones named) + _devtools into <game>/res for testing
                                               # (name only packages that are NOT enabled as .kpf, or scripts load twice;
                                               # other dev folders such as _mapprobe only when named)
    python -I mods-src/build.py dist [pkg ...] # build <game>/mods/<name>.kpf for release packages (names: kpf_names.json)
    python -I mods-src/build.py check [pkg ...] # compile every script (shared code pasted in) with Squirrel 3.1: syntax
                                               # errors only; config defaults = script defaults, versions agree (dist runs this first
                                               # and stops on an error)
    python -I mods-src/build.py clean          # remove <game>/res

Each package folder contains: modinfo.json, README.txt, modimage.png (Mods menu picture), sq_scripts/*.nut, dbmods/*.dml, bitmap/*, menu/*, intrface/*, obj/*, snd/* and fam/* (optional)
Folders starting with "_" (e.g. _devtools) are dev-only and never packaged.
A package whose bundle.json (or modinfo.json) has "release": false is retired: dist, check and
make_readmes leave it out unless it's named (tpupgrades).

BUNDLES: the mods ship as a few bundles (one Extras > Mods entry each). A bundle folder has modinfo.json, README.txt,
modimage.png and bundle.json ({"parts": [...]}); its .kpf holds all its parts' files. A part is
a folder with part.json (its title/description) instead of modinfo.json; it isn't shipped on its
own. "dev" accepts bundle or part names.
"""
import json, os, shutil, subprocess, sys, zipfile

SRC = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(SRC)
RES = os.path.join(GAME, 'res')
MODS = os.path.join(GAME, 'mods')


def load_json(path):
    """A settings or info file as the game's scripts read it (tp_config.nut's reader): // comments,
    trailing commas and a UTF-8 BOM are allowed. Raises ValueError on anything else."""
    text = open(path, encoding='utf-8-sig').read()
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == '"':                                  # a string: copied as it is
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == '\\' else 1
            out.append(text[i:j + 1])
            i = j + 1
        elif c == '/' and text.startswith('//', i):  # a comment: up to the end of the line
            while i < n and text[i] != '\n':
                i += 1
        else:
            out.append(c)
            i += 1
    import re
    return json.loads(re.sub(r',(\s*[}\]])', r'\1', ''.join(out)))


def released(name):
    """False for a retired package ("release": false in its bundle.json or modinfo.json)."""
    for f in ('bundle.json', 'modinfo.json'):
        p = os.path.join(SRC, name, f)
        if os.path.exists(p) and load_json(p).get('release', True) is False:
            return False
    return True


def packages(include_dev=False, include_retired=False):
    out = []
    for name in sorted(os.listdir(SRC)):
        p = os.path.join(SRC, name)
        if not os.path.isdir(p) or name.startswith('.') or name == '__pycache__':
            continue
        if name.startswith('_') and not include_dev:
            continue
        if not name.startswith('_') and not os.path.exists(os.path.join(p, 'modinfo.json')):
            continue                              # tools/, bundle parts etc. - not a package
        if not name.startswith('_') and not include_retired and not released(name):
            continue
        out.append(name)
    return out


def kpf_packages():
    """Packages kept inside a dev folder that still ship (kpf_names.json entries such as _coop/tfcoop)."""
    return [p for p in kpf_names() if '/' in p and os.path.isdir(os.path.join(SRC, p))]


DEV_ALWAYS = ('_devtools', '_shared')   # dev folders "dev" always copies; others only when named


def parts(pkg):
    """The source folders a package is built from: a bundle's parts, or the package itself."""
    bj = os.path.join(SRC, pkg, 'bundle.json')
    if os.path.exists(bj):
        return json.load(open(bj, encoding='utf-8'))['parts']
    return [pkg]


def bundle_of(part):
    for pkg in packages(include_retired=True):
        if part in parts(pkg) and pkg != part:
            return pkg
    return None


# Files shared by several packages (identical copies, so it doesn't matter
# which package's copy the game ends up using): game path -> (source, packages)
SHARED = {
    # (menu/options_kbmbinds.rml "Select Sleep Dart/Smoke Bomb" entries: dropped - the game doesn't
    #  read menu files from mod .kpf packages; _shared/options_kbmbinds.rml kept for reference)
    'obj/txt16/TPenv.png': ('_shared/obj/txt16/TPenv.png', ['sleepdarts', 'itemlooks', 'smokebombs', 'musicbox', 'flarearrows', 'decoybell', 'markingdarts', 'glasseye', 'slowfall', 'vinearrows', 'flares', 'flashmines', 'invisibility', 'scoutorb', 'gravedust', 'blessedoil', 'votive']),   # model materials
    'obj/txt16/TPrim.png': ('_shared/obj/txt16/TPrim.png', ['sleepdarts', 'itemlooks', 'smokebombs', 'musicbox', 'flarearrows', 'decoybell', 'markingdarts', 'glasseye', 'slowfall', 'vinearrows', 'flares', 'flashmines', 'invisibility', 'scoutorb', 'gravedust', 'blessedoil', 'votive']),
}


INCLUDE = '//@include '
DEFLATE_MIS = True     # rebuilt .mis files compress ~6:1; the game reads deflated kpf entries (tested before release)
# Other files stored deflated in the kpf: these shrink (DDS textures ~40%, scripts ~70%); PNG and OGG are
# compressed already and stay stored. Maps and Notes 125 -> ~62 MB (2026-12-16).
DEFLATE_EXT = ('.dds', '.pcx', '.nut', '.dml', '.bin', '.str', '.txt', '.json', '.mtl')


_versions = {}


def shared_version(sp):
    """A shared file's version, in minutes: when it last changed. That's its last commit when it
    has no uncommitted changes (so checking out or restoring older code doesn't make it look
    new), otherwise the file's own time. The newest copy loaded in the game wins."""
    if sp not in _versions:
        v = None
        try:
            rel = os.path.relpath(sp, SRC)
            git = ['git', '-C', SRC]
            dirty = subprocess.run(git + ['status', '--porcelain', '--', rel], capture_output=True, text=True, check=True).stdout.strip()
            if not dirty:
                t = subprocess.run(git + ['log', '-1', '--format=%ct', '--', rel], capture_output=True, text=True, check=True).stdout.strip()
                if t:
                    v = int(t) // 60
        except (OSError, subprocess.CalledProcessError):
            pass
        _versions[sp] = v if v is not None else int(os.path.getmtime(sp)) // 60
    return _versions[sp]


WHERE = '__WHERE__'


def where(text, name):
    """Each __WHERE__ in a script becomes "<file>:<line>" (its place in mods-src), for the log
    lines of Quiet() (tp_common.nut), which would otherwise name a line of the built file."""
    if WHERE not in text:
        return text
    return '\n'.join(line.replace(WHERE, f'"{name}:{n}"') for n, line in enumerate(text.split('\n'), 1))


def content(ap):
    """A file's bytes; in .nut scripts, a line '//@include <name>' is replaced by
    _shared/sq/<name> (shared code pasted into every mod that uses it), and __WHERE__ as above."""
    data = open(ap, 'rb').read()
    if not ap.endswith('.nut') or (INCLUDE.encode() not in data and WHERE.encode() not in data):
        return data
    out = []
    for line in where(data.decode('utf-8'), os.path.basename(ap)).split('\n'):
        if line.strip().startswith(INCLUDE):
            name = line.strip()[len(INCLUDE):].strip()
            sp = os.path.join(SRC, '_shared', 'sq', name)
            text = where(open(sp, encoding='utf-8').read().rstrip('\n'), name)
            out.append(text.replace('__SHARED_VERSION__', str(shared_version(sp))))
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
        for sub in ('sq_scripts', 'dbmods', 'bitmap', 'menu', 'intrface', 'obj', 'mesh', 'motions', 'snd', 'config', 'schema', 'books', 'localization', 'guide', 'fam'):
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
    pc = os.path.join(SRC, pkg, 'config')            # a bundle's own settings for all its parts (tptools/config/tp_tools.json)
    if os.path.exists(os.path.join(SRC, pkg, 'bundle.json')) and os.path.isdir(pc):
        for f in sorted(os.listdir(pc)):
            yield 'config/' + f, os.path.join(pc, f)
    te = os.path.join(SRC, pkg, 'tfengine')          # what Taffer's Engine reads from the package (tfengine/shop.json: the shop's order and boxes)
    if os.path.isdir(te):
        for f in sorted(os.listdir(te)):
            if os.path.isfile(os.path.join(te, f)):
                yield 'tfengine/' + f, os.path.join(te, f)


def dev(names=None):
    if os.path.isdir(RES):
        shutil.rmtree(RES)
    seen = {}
    want = None
    if names:
        want = set()
        for n in names:
            want.update(parts(n) if os.path.exists(os.path.join(SRC, n, 'bundle.json')) else [n])
    units = [p for p in DEV_ALWAYS if os.path.isdir(os.path.join(SRC, p))]
    units += [n for n in names or [] if n.startswith('_') and '/' not in n and n not in units]   # other dev folders: named
    for pkg in packages():
        units += parts(pkg)
    for n in names or []:                     # named retired packages, and packages kept inside a dev folder (_coop/tfcoop)
        for u in (parts(n) if os.path.exists(os.path.join(SRC, n, 'bundle.json')) else [n]):
            if u not in units and (not u.startswith('_') or '/' in u):
                units.append(u)
    for pkg in units:
        if want is not None and pkg not in want and not pkg.startswith('_'):
            continue
        for rel, ap in payload(pkg):
            if rel.lower() in seen:
                if rel in SHARED:
                    continue                      # identical shared copy
                sys.exit(f'name clash: {rel} in {pkg} and {seen[rel.lower()]} (names are case-insensitive in the game)')
            seen[rel.lower()] = pkg
            dst = os.path.join(RES, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(content(ap))
            print(f'  res/{rel:40} <- {pkg}')


def kpf_names():
    f = os.path.join(SRC, 'kpf_names.json')
    return load_json(f)['names'] if os.path.exists(f) else {}


def kpf_name(pkg):
    """The release file name of a package (kpf_names.json: short names)."""
    return kpf_names().get(pkg, pkg)


def stage(pkg, dest):
    """Copy one package's game files (includes expanded) into dest, e.g. a test run's res folder."""
    for rel, ap in payload(pkg):
        dst = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(content(ap))
        print(f'  {rel:40} <- {pkg}')


SQ = os.environ.get('TP_SQ', r'C:\Users\Ian_G\tools\squirrel31\sq.exe')   # stock Squirrel 3.1 (the game's version)


def check(names=None):
    """Compiles every script of the packages (all, or the ones named) as the game gets it, shared
    code pasted in, with the stock Squirrel 3.1 compiler: catches syntax errors without starting
    the game (not wrong engine calls); then the prices below. Returns the number of errors."""
    import tempfile
    bad = 0
    names = names or (packages() + kpf_packages())
    if not os.path.exists(SQ):
        print(f'  syntax check skipped: no Squirrel compiler at {SQ} (set TP_SQ)')
    else:
        with tempfile.TemporaryDirectory() as tmp:
            for pkg in names:
                for rel, ap in payload(pkg):
                    if not rel.endswith('.nut'):
                        continue
                    src = os.path.join(tmp, 'check.nut')
                    with open(src, 'wb') as f:
                        f.write(content(ap))
                    r = subprocess.run([SQ, '-c', '-o', os.path.join(tmp, 'check.cnut'), src], capture_output=True, text=True)
                    msg = (r.stdout + r.stderr).strip()
                    if r.returncode != 0 or 'error' in msg.lower():
                        bad += 1
                        print(f'  ERROR {pkg}: {os.path.relpath(ap, SRC)} (line numbers are with shared code pasted in)\n    {msg}')
    # a part's default price lives twice: PRICE in its script and "price" in its config file
    # (the config wins in the game, the README shows the config's): they must agree
    import re
    _bad_json.clear()
    for pkg in names:
        for part in parts(pkg):
            cfg_dir, sq_dir = os.path.join(SRC, part, 'config'), os.path.join(SRC, part, 'sq_scripts')
            if not os.path.isdir(cfg_dir) or not os.path.isdir(sq_dir):
                continue
            prices = set()
            for f in os.listdir(sq_dir):
                if f.endswith('.nut'):
                    prices.update(int(m) for m in re.findall(r'^\s*PRICE\s*=\s*(\d+)', open(os.path.join(sq_dir, f), encoding='utf-8').read(), re.M))
            for f in os.listdir(cfg_dir):
                cfg = config_json(part, os.path.join(cfg_dir, f))
                if cfg is None:
                    continue
                p = cfg.get('settings', {}).get('price') if isinstance(cfg, dict) else None
                if isinstance(p, int) and prices and p not in prices:
                    bad += 1
                    print(f'  ERROR {part}: config/{f} price {p} but the script says PRICE = {sorted(prices)}')
    bad += check_versions(names) + check_defaults(names) + len(_bad_json)
    print(f'  check: {"no errors" if bad == 0 else str(bad) + " error(s)"}')
    return bad


_bad_json = set()


def config_json(part, path):
    """A part's config file read as the game reads it; None (reported once, counted as an error
    by check) if it isn't valid."""
    if not path.endswith('.json'):
        return None
    try:
        return load_json(path)
    except ValueError as e:
        if path not in _bad_json:
            _bad_json.add(path)
            print(f'  ERROR {part}: config/{os.path.basename(path)} is not valid JSON ({e})')
        return None


def _scripts(part):
    d = os.path.join(SRC, part, 'sq_scripts')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.nut'):
            yield os.path.join(d, f), open(os.path.join(d, f), encoding='utf-8').read()


def check_versions(names=None):
    """A part's version is written three times: part.json (or modinfo.json), the script's
    VERSION (its "loaded" log line) and the script's header comment. They must agree."""
    import re
    bad = 0
    for pkg in names or packages():
        for part in parts(pkg):
            info = modinfo_of(part)
            if not info:
                continue
            for path, text in _scripts(part):
                m = re.search(r'^\s*VERSION\s*=\s*"([^"]+)"', text, re.M)
                if not m:
                    continue
                head = re.search(r'^//.*\sv(\d+\.\d+(?:\.\d+)?)\b', '\n'.join(text.split('\n')[:4]), re.M)
                rel = os.path.relpath(path, SRC)
                if m.group(1) != info['version']:
                    bad += 1
                    print(f'  ERROR {rel}: VERSION {m.group(1)} but {part} is {info["version"]}')
                if head and head.group(1) != m.group(1):
                    bad += 1
                    print(f'  ERROR {rel}: header says v{head.group(1)} but VERSION is {m.group(1)}')
    return bad


def modinfo_of(part):
    for name in ('part.json', 'modinfo.json'):
        f = os.path.join(SRC, part, name)
        if os.path.exists(f):
            return json.load(open(f, encoding='utf-8'))
    return None


def mission_names():
    """The mission names the scripts accept (TPConfig.MISSIONS in _shared/sq/tp_config.nut), in
    campaign order."""
    import re
    text = open(os.path.join(SRC, '_shared', 'sq', 'tp_config.nut'), encoding='utf-8').read()
    m = re.search(r'^\s*MISSIONS = \[(.*?)\]', text, re.S | re.M)
    return re.findall(r'"([^"]*)"', m.group(1))


MISSIONS = mission_names()


def mission_pos(v):
    """As TPConfig.Mission: a number, or the name found earliest in the text (the longer one if
    two start at the same place). 0: not a mission."""
    if isinstance(v, bool):
        return 0
    if isinstance(v, (int, float)):
        return int(v)
    if not isinstance(v, str):
        return 0
    s, best = v.lower(), (None, 0, 0)
    for i, m in enumerate(MISSIONS):
        k = s.find(m)
        if k >= 0 and (best[0] is None or k < best[0] or (k == best[0] and len(m) > best[2])):
            best = (k, i + 1, len(m))
    return best[1]


def check_defaults(names=None):
    """Each setting's default is written twice: the script's constant (its SETTINGS spec names
    it) and the mod's config file (what the game uses, and what the READMEs show). They must
    agree, so a player who deletes a setting gets what the file said. Compares numbers, true/false,
    text, missions and the blackMarket table; skips anything not written as a plain value."""
    import re
    lit = r'("(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?|true|false)'
    bad = 0
    for pkg in names or packages():
        for part in parts(pkg):
            cfgd = os.path.join(SRC, part, 'config')
            if not os.path.isdir(cfgd):
                continue
            cfgs = [c for c in (config_json(part, os.path.join(cfgd, f)) for f in sorted(os.listdir(cfgd))) if c is not None]
            for path, text in _scripts(part):
                spec = re.search(r'\n    SETTINGS = \{\n(.*?)\n    \}', text, re.S)
                if not spec:
                    continue
                consts = {}
                for line in text.split('\n'):
                    if not line.startswith('    ') or line.startswith('     '):
                        continue                                  # table members only (4 spaces)
                    for c, v in re.findall(r'\b([A-Z][A-Z0-9_]*)\s*=\s*' + lit, line):
                        consts.setdefault(c, v)
                for key, const, kind in re.findall(r'^\s*(\w+)\s*=\s*\["(\w+)",\s*"(\w+)"', spec.group(1), re.M):
                    for cfg in cfgs:
                        sett = cfg.get('settings', {}) if isinstance(cfg, dict) else {}
                        if key not in sett:
                            continue
                        want, rel = sett[key], os.path.relpath(path, SRC)
                        if kind == 'table' and key == 'blackMarket':
                            for k, c in (('tier', 'BM_TIER'), ('min', 'BM_MIN'), ('max', 'BM_MAX')):
                                if k in want and c in consts and float(consts[c]) != float(want[k]):
                                    bad += 1
                                    print(f'  ERROR {rel}: {c} = {consts[c]} but config blackMarket.{k} is {want[k]}')
                            continue
                        if const not in consts or kind not in ('int', 'num', 'bool', 'text', 'mission'):
                            continue
                        have = consts[const]
                        if kind in ('int', 'num'):
                            ok = isinstance(want, (int, float)) and not isinstance(want, bool) and float(have) == float(want)
                        elif kind == 'bool':
                            ok = isinstance(want, bool) and have == ('true' if want else 'false')
                        elif kind == 'text':
                            ok = have.startswith('"') and json.loads(have) == want
                        else:
                            ok = have.lstrip('-').isdigit() and int(have) == mission_pos(want)
                        if not ok:
                            bad += 1
                            print(f'  ERROR {rel}: {const} = {have[:60]} but config "{key}" is {json.dumps(want)[:60]}')
    return bad


def dist(names):
    names = names or packages()
    if check(names):
        sys.exit('dist stopped: fix the script errors first')
    for pkg in names:
        root = os.path.join(SRC, pkg)
        out = os.path.join(MODS, kpf_name(pkg) + '.kpf')
        tmp = out + '.tmp'                          # written aside, tested, then put in place: never a broken kpf in mods/
        seen = {}
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_STORED) as z:
            for f in ('modinfo.json', 'README.txt', 'modimage.png'):
                if os.path.exists(os.path.join(root, f)):
                    z.write(os.path.join(root, f), f)
                    seen[f.lower()] = pkg
            for rel, ap in payload(pkg):
                if rel.lower() in seen:
                    z.close()
                    os.remove(tmp)
                    sys.exit(f'name clash in {pkg}: {rel} twice (names are case-insensitive in the game)')
                seen[rel.lower()] = pkg
                zi = zipfile.ZipInfo(rel, date_time=(2026, 12, 5, 0, 0, 0))
                if (rel.lower().endswith('.mis') and DEFLATE_MIS) or rel.lower().endswith(DEFLATE_EXT):
                    zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, content(ap))
        with zipfile.ZipFile(tmp) as z:
            broken = z.testzip()
            count = len(z.namelist())
        if broken is not None:
            os.remove(tmp)
            sys.exit(f'dist stopped: {broken} in {tmp} is broken; mods/{kpf_name(pkg)}.kpf left as it was')
        os.replace(tmp, out)
        gd = os.path.join(root, 'guide')            # spoiler guide (Climbing Routes): also a plain folder in the game folder
                                                    # (not in mods/: the game lists every folder there as a mod)
        if os.path.isdir(gd):
            info = json.load(open(os.path.join(root, 'modinfo.json'), encoding='utf-8'))
            plain = os.path.join(GAME, info['title'] + ' guide')
            if os.path.isdir(plain):
                shutil.rmtree(plain)
            shutil.copytree(gd, plain)
            print(f'  {info["title"]} guide/ in the game folder ({len(os.listdir(plain))} files)')
        print(f'  mods/{kpf_name(pkg)}.kpf ({pkg}): {count} files')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'dev':
        dev(sys.argv[2:])
    elif cmd == 'dist':
        dist(sys.argv[2:])
    elif cmd == 'check':
        sys.exit(1 if check(sys.argv[2:]) else 0)
    elif cmd == 'stage':                      # stage <package> <folder>
        stage(sys.argv[2], sys.argv[3])
    elif cmd == 'clean':
        if os.path.isdir(RES):
            shutil.rmtree(RES)
        print('res removed')
    else:
        print(__doc__)
