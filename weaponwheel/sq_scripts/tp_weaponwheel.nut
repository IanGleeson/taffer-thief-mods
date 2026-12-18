// ============================================================================
//  Weapon Wheel+  v1.2.5
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Replaces the three action wheels - weapons (hold Z), tools (X) and items
//  (V), or whichever keys they're bound to in the game's controls - with look-alikes that can also show items added by mods (Sleep
//  Darts in the weapon wheel's free bottom slot, Smoke Bombs beside the Flash
//  Bomb). Same layout as the original: point the cursor at an item, release
//  the key to select it, Esc to cancel; items you don't carry are dimmed; the
//  highlighted one revolves.
//
//  Other mods add slots via ::TPWheelRegistry (format at the bottom).
//  Art: intrface/TPww_<key>*.png (sharp, drawn as scaled overlay layers) and
//  intrface/TPwf_<key>*.png (fallback, drawn 1:1 on the 480-tall canvas).
//  Names, descriptions and counts are pictures too (intrface/TPwt_*, TPwx_*:
//  three-quarters of the overlay's one text size, from tools/make_wheel_text.py,
//  listed in tp_weaponwheel_text.nut); any text without a picture is drawn as
//  plain overlay text. Small icons by each picture show what it works on
//  (intrface/TPwi_*: people, creatures, undead; dim = only some of them).
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPWheel <- {

    VERSION = "1.2.5"
    TAG     = "WeaponWheel"   // log prefix
    ENABLED = true            // false: the game's own wheels (this mod takes no keys and draws nothing)

    // ---- settings file (config/tp_weaponwheel.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled           = ["ENABLED", "bool"]
        selectWith        = ["INPUT", "text"]
        cursorDeadZone    = ["CURSOR_DEAD", "num", 0, 200]
        snapDegrees       = ["SNAP_DEG", "num", 1, 180]
        lookGain          = ["LOOK_GAIN", "num", 0.01, 10]
        lookDeadZone      = ["STICK_DEAD", "num", 0, 0.95]
        spinMsPerFrame    = ["SPIN_MS", "int", 10, 1000]
        namesUpTo         = ["CROWDED", "int", 1, 60]
        smallText         = ["SMALL_TEXT", "bool"]
        worksOnIcons      = ["WORKS_ON", "bool"]
        backgroundOpacity = ["BG_ALPHA", "int", 0, 255]
        showPointer       = ["SHOW_POINTER", "bool"]
        keys              = ["CFG_KEYS", "list"]
        labelColour       = ["COL_LABEL", "list"]
        highlightColour   = ["COL_HI", "list"]
        dimColour         = ["COL_DIM", "list"]
        descriptionColour = ["COL_DESC", "list"]
        debug             = ["DEBUG", "bool"]
    }

    // ---- Settings ----------------------------------------------------------
    // keys that open each wheel: weapons, tools, items (null: left to the game's own wheel).
    // Set by SetKeys from the game's own Action Wheel keys, or the "keys" setting.
    WHEEL_KEYS  = [['z', "weapons"], ['x', "tools"], ['v', "items"]]
    DEFAULT_KEYS = ['z', 'x', 'v']
    WHEEL_BINDS  = ["+action_wheel_toggle_weapon", "+action_wheel_toggle_tool", "+action_wheel_toggle_item"]
    KEYS_SET     = null     // the "keys" setting, checked: three key codes (null = follow the game)
    TOOLS_START = -18     // tools are spaced evenly round the wheel, the first this far from the top
    RING_UNITS  = 376     // the ring of pictures is one layer this many canvas units square...
    RING_PX     = 1692    // ...made from intrface/TPww_ring.png (blank, 4.5 px per unit = sharp at 4K)
    RADIUS      = 162     // canvas units (canvas is 480 tall, scaled to the screen)
    ICON        = 46      // item picture size
    ICON_HI     = 62      // highlighted (revolving) picture size
    ICON_ABOVE  = 22      // picture centre sits this far above its label
    LABEL_DROP  = 3       // names and counts this much lower again (a little clear of the picture)
    PTR_RADIUS  = 125     // gold pointer distance from the centre
    PTR_SIZE    = 22
    DESC_Y      = 438     // description line (canvas y) - below the bottom slot's label
    DESC_W      = 600     // longer descriptions wrap onto more lines
    CROWDED     = 13      // with more items than this, only the highlighted item's name is shown
    SMALL_TEXT  = true    // names, descriptions and counts drawn from pictures, smaller than the overlay's text
    WORKS_ON    = true    // the small "works on" icons by each picture
    BG_ALPHA    = 150     // the dark disc behind the wheel: 0 (none) to 255 (its full darkness)
    BG_UNITS    = 444     // its size in canvas units (intrface/TPww_bg.png, a smooth gradient drawn scaled up)
    CURSOR_DEAD = 40      // cursor mode: no pick while the cursor is this close to the centre (canvas units)
    SHOW_POINTER = false  // the gold arrowhead (the cursor does that job in cursor mode)
    INPUT       = "cursor" // "cursor": cursor mode (view stays still; cursor visible)
                           // "look": mouse-look (no cursor, but leaves a small up/down tilt)
    LOOK_GAIN   = 0.3     // stick travel per degree the view turns (full lean at ~3 degrees)
    LOOK_SIGN_X = 1.0     // flip if left/right is reversed
    LOOK_SIGN_Y = 1.0     // flip if up/down is reversed
    STICK_DEAD  = 0.35    // stick must lean this far before anything is picked
    SNAP_DEG    = 30      // pick the nearest item within this many degrees
    SPIN_FRAMES = 48      // revolve frames per turn (intrface/TPww_<key>_s00.._s47)
    SPIN_MS     = 42      // ms per revolve frame (48 x 42 ms = one turn in 2 s)
    DEBUG       = false

    COL_LABEL   = [214, 208, 196]
    COL_HI      = [255, 255, 255]
    COL_DIM     = [96, 96, 96]
    COL_DESC    = [232, 228, 220]
    // the colours the text pictures are made in (with other colours the text is drawn as text);
    // also what a colour setting falls back to when it's wrong
    DEFAULT_COLS = { COL_LABEL = [214, 208, 196], COL_HI = [255, 255, 255], COL_DIM = [96, 96, 96], COL_DESC = [232, 228, 220] }

    // The original wheel's 9 weapons, 36 degrees apart clockwise from the top
    // (0 = up). The bottom position (180) is free for mods.
    SLOTS = [
        { key = "blackjack",  arch = "Blackjack",  angle = 0,   label = "Blackjack",        desc = "This weapon will knock out an unsuspecting target with little noise and no blood.", works = [2, 1, 0] }
        { key = "water",      arch = "Water",      angle = 36,  label = "Water Arrow",      desc = "The water arrow does not do any damage, but it douses torches and other burning objects.", works = [0, 1, 1] }
        { key = "eartharrow", arch = "EarthArrow", angle = 72,  label = "Moss Arrow",       desc = "This arrow sends out a cloud of moss upon impact, which settles into a soft and silent carpet." }
        { key = "noise",      arch = "Noise",      angle = 108, label = "Noisemaker Arrow", desc = "The mechanism in this arrow produces a strange noise upon impact, useful as a distraction.", works = [2, 1, 2] }
        { key = "ropearrow",  arch = "RopeArrow",  angle = 144, label = "Rope Arrow",       desc = "This arrow will stick into wooden surfaces and deploy a hanging rope." }
        { key = "gasarrow",   arch = "GasArrow",   angle = 216, label = "Gas Arrow",        desc = "This arrow explodes on impact into a cloud of knockout gas, putting most living creatures inside its area to sleep.", works = [2, 2, 0] }
        { key = "firearr",    arch = "FireArr",    angle = 252, label = "Fire Arrow",       desc = "This arrow will explode on impact, damaging its target and setting burnables such as torches on fire.", works = [2, 2, 2] }
        { key = "broadhead",  arch = "Broadhead",  angle = 288, label = "Broadhead Arrow",  desc = "This is a sharp arrow.", works = [2, 2, 1] }
        { key = "sword",      arch = ["Sword", "ConstantineSword"], angle = 324, label = "Sword",            desc = "In addition to putting holes in the enemy, a sword can block a foe's attack.", works = [2, 2, 1] }
    ]

    // The original tools wheel, clockwise from the top-left (spaced evenly).
    TOOLS = [
        { key = "flashbomb",     arch = "Flashbomb",     label = "Flash Bomb",                desc = "This grenade will produce a bright flash of light, blinding enemies who are looking at it - or the unwary thief.", works = [2, 2, 2] }
        { key = "holyh2o",       arch = "HolyH2O",       label = "Holy Water",                desc = "This vial of Hammer-sanctified liquid is potent protection against the undead when used on your water arrows.", works = [0, 0, 2] }
        { key = "gasmine",       arch = "GasMine",       label = "Gas Mine",                  desc = "This grenade will explode when touched into a cloud of knockout gas, putting most living creatures inside its area to sleep.", works = [2, 2, 0] }
        { key = "lockpicklg",    arch = "LockPickLG",    label = "Triangle-toothed Lockpick", desc = "These tools will let you unlock most locks, with a little work." }
        { key = "speedpotion",   arch = "SpeedPotion",   label = "Speed Potion",              desc = "This potion will greatly increase your speed for a little while." }
        { key = "compass",       arch = ["Compass", "Compass2"], label = "Compass",           desc = "Shows which way is north." }
        { key = "healingpotion", arch = "HealingPotion", label = "Healing Potion",            desc = "This potion restores lost health." }
        { key = "airpotion",     arch = "AirPotion",     label = "Breath Potion",             desc = "This potion will provide you an extra few seconds of air when swimming underwater." }
        { key = "lockpicksm",    arch = "LockPickSM",    label = "Square-toothed Lockpick",   desc = "These tools will let you unlock most locks, with a little work." }
        { key = "mine",          arch = "Mine",          label = "Mine",                      desc = "This grenade will produce a fiery explosion when touched.", works = [2, 2, 2] }
    ]

    // ---- Runtime -----------------------------------------------------------
    wheel = "weapons"   // which wheel is open
    wheelKey = 'z'

    player = 0
    open = false
    toggledCursor = false
    mouse = [426, 240]  // (written in place by IsMouseOver every frame)
    lastMouse = null
    moved = false
    stick = [0.0, 0.0]
    slots = []          // { def, obj, count, x, y, bm, ...text measured once per open }
    sel = -1
    openedAt = 0
    cv = [853, 480]     // canvas size, read at each open
    pics = false        // names, counts and descriptions from pictures (this open)
    emptySize = null    // "Nothing here", measured once
    layers = null       // true = overlay layers work, false = plain fallback, null = untested
    loggedOnce = false
    // Engine limits (measured in-game):
    //  - (an old note said only ~12-15 layers draw per frame: not so - the engine has no such cap; layers
    //    vanished because destroying a non-last layer blanks another, so layers are kept and drawn at alpha 0)
    //  - ~128 loaded bitmaps; layers and bitmaps both outlive the scripts
    //  - a layer can only be redrawn during DrawTOverlay, before any layer is drawn
    //    (BeginTOverlayUpdate fails elsewhere; redrawing after drawing breaks the pass)
    //  - destroying a layer during play can blank another mod's layer (seen: destroying
    //    layer 1 hid layer 0, a status icon), so layers are only destroyed when the scripts end
    // So the wheel uses 4 layers: the background, the ring (all item pictures, drawn into one
    // big layer when the wheel opens or the highlight moves), the revolving item and the
    // pointer. They're made at the first open and kept (drawn invisibly while the wheel is
    // closed); the item pictures are loaded at each open and let go after it closes.
    // The highlighted item's revolve frames are loaded as the turn reaches them and kept until the
    // highlight moves (then let go half a second later), so a turn never reads a frame twice.
    bgLayer = -1
    ringLayer = -1
    ringSel = -2        // highlight the ring was last drawn for
    spinLayer = -1
    ptrLayer = -1
    layerBms = []       // bitmaps the layers were made from (kept with the layers)
    stillBms = {}       // picture name -> bitmap: item pictures for this open (two items with one model share one)
    frameBms = {}       // revolve frame -> bitmap, for the highlighted item (loaded as needed)
    ptrBms = {}         // pointer step -> bitmap
    hiKey = ""
    hiAt = 0
    spinShown = -1      // revolve frame currently drawn into spinLayer (-1 = none yet)
    ptrShown = -1
    ptrAt = [0, 0]


    function Canvas()           // (allocates: read once per open into cv)
    {
        local w = int_ref(), h = int_ref();
        try { Engine.GetCanvasSize(w, h); return [w.tointeger(), h.tointeger()]; } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
        return [853, 480];
    }

    function Registry(which)
    {
        local out = [];
        if ("TPWheelRegistry" in getroottable())
            foreach (k, d in ::TPWheelRegistry)
                if ((("wheel" in d) ? d.wheel : "weapons") == which) out.append(d);
        return out;
    }

    function Arches(d) { return (typeof d.arch == "array") ? d.arch : [d.arch]; }

    // A name or description changed in a settings file (Shop Goods' tp_shop.json fills
    // ::TPItemNames: lowercase archetype -> { name?, desc? }). Such a name has no picture, so it's
    // drawn as text.
    function Renamed(d)
    {
        if (!("TPItemNames" in getroottable()) || ("obj" in d)) return d;
        foreach (a in Arches(d)) {
            local k = a.tolower();
            if (!(k in ::TPItemNames)) continue;
            local n = ::TPItemNames[k], e = clone d;
            if ("name" in n) e.label = n.name;
            if ("desc" in n) e.desc = n.desc;
            return e;
        }
        return d;
    }
    function Norm(a) { a = a % 360.0; return (a < 0) ? a + 360.0 : a; }

    // Every archetype that has a place on the weapons or tools wheel.
    function Claimed()
    {
        local c = {};
        foreach (list in [SLOTS, TOOLS, Registry("weapons"), Registry("tools")])
            foreach (d in list) foreach (a in Arches(d)) c[a.tolower()] <- true;
        if ("TPWheelHidden" in getroottable()) foreach (k, v in ::TPWheelHidden) c[k.tolower()] <- true;
        return c;
    }

    // The entries for one wheel: { key, arch, label, desc, angle, obj? }
    function Defs(which, inv)
    {
        local defs = [];
        if (which == "weapons") {
            foreach (d in SLOTS) defs.append(d);
            local extra = Registry("weapons");
            foreach (d in extra) defs.append(d);
            if (extra.len() <= 1) return defs;     // the original layout; one extra takes the free bottom slot
            // several extra weapons (e.g. Sleep Darts and Flare Arrows): everything evenly
            // round the ring, in the order of the angles they ask for
            defs.sort(@(a, b) (a.angle <=> b.angle));
            local out = [], n = defs.len();
            foreach (i, d in defs) {
                local e = clone d;
                e.angle = i * 360.0 / n;
                out.append(e);
            }
            return out;
        }
        if (which == "tools") {
            foreach (d in TOOLS) defs.append(d);
            // registered tools, each placed after the one it names (which may itself be a
            // registered tool: those wait until it's in place). "after" can be a list: the first
            // one that's on the wheel (or still to be placed) is used, so a part that's switched
            // off falls back to the next name.
            local pending = Registry("tools");
            while (pending.len() > 0) {
                local later = [], keys = {};
                foreach (d in pending) keys[d.key] <- true;
                foreach (d in pending) {
                    local at = -1, wait = false;
                    local names = !("after" in d) ? [] : (typeof d.after == "array" ? d.after : [d.after]);
                    foreach (name in names) {
                        foreach (i, e in defs) if (e.key == name) at = i + 1;
                        if (at >= 0) break;
                        if ((name in keys) && name != d.key) { wait = true; break; }
                    }
                    if (wait) { later.append(d); continue; }
                    defs.insert(at < 0 ? defs.len() : at, d);
                }
                if (later.len() == pending.len()) { foreach (d in later) defs.append(d); break; }   // a loop
                pending = later;
            }
        } else {
            // items: whatever else you carry
            local claimed = Claimed();
            foreach (o in inv.objs) {
                local arch = Object.GetName(Object.Archetype(o));
                if (arch.tolower() in claimed) continue;
                local t = -1;
                try { t = Property.Get(o, "InvType"); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
                if (t == 2) continue;                                // a weapon
                local model = "";
                try { model = Property.Get(o, "ModelName"); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
                if (typeof model != "string") model = "";
                local label = ObjText(o, "objnames", "GameName");
                defs.append({ key = "m_" + model.tolower(), arch = arch, obj = o,
                              label = (label != "") ? label : arch, desc = ObjText(o, "objdescs", "GameDesc") });
            }
        }
        // evenly spaced
        local n = defs.len();
        local start = (which == "tools") ? TOOLS_START : ((n <= 1) ? 0.0 : -180.0 / n);
        local out = [];
        foreach (i, d in defs) {
            local e = clone d;
            e.angle <- Norm(start + i * 360.0 / n);
            out.append(e);
        }
        return out;
    }

    // An object's display name / description: the game's string tables, else the
    // quoted text in its GameName / GameDesc property.
    function ObjText(o, table, prop)
    {
        local s = "";
        try { s = Data.GetObjString(o, table); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
        if (typeof s == "string" && s != "" && s.find("_") == null) return StripCost(s);   // shop descriptions end with a price
        try {
            local g = Property.Get(o, prop);
            if (typeof g == "string") {
                local q = g.find("\""), r = (q != null) ? g.find("\"", q + 1) : null;
                if (r != null) return StripCost(g.slice(q + 1, r));
            }
        } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
        return "";
    }

    function Inventory()
    {
        local have = {}, objs = [];
        if (player == 0) return { have = have, objs = objs };
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, 0)) {
            local o = sLink(l).dest;
            have[Object.GetName(Object.Archetype(o)).tolower()] <- o;
            objs.append(o);
        }
        return { have = have, objs = objs };
    }

    // ---- Bitmaps and overlay layers ------------------------------------------------
    function Two(n) { return (n < 10 ? "0" : "") + n; }
    function Load(name)
    {
        local bm = -1;
        try { bm = DarkOverlay.GetBitmap(name, "intrface\\"); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
        return bm;
    }
    // (A picture loaded twice by name is one bitmap: the pointer's and the first revolve frame's
    // pictures are also what layers were made from. Those stay until the layers go.)
    function Flush(bm) { if (bm >= 0 && layerBms.find(bm) == null) try { DarkOverlay.FlushBitmap(bm); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); } }
    function Free(h) { if (h >= 0) try { DarkOverlay.DestroyTOverlayItem(h); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); } }

    // A layer made from a picture file (its bitmap is kept as long as the layer).
    function MakeLayer(name)
    {
        local bm = Load(name);
        if (bm < 0) return -1;
        local h = -1;
        try { h = DarkOverlay.CreateTOverlayItemFromBitmap(0, 0, 255, bm, true); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
        if (h < 0) { Flush(bm); return -1; }
        layerBms.append(bm);
        return h;
    }

    // Replace a layer's picture. Only works inside DrawTOverlay, before drawing.
    function Redraw(layer, bm)
    {
        if (layer < 0 || bm < 0) return false;
        if (!DarkOverlay.BeginTOverlayUpdate(layer)) return false;
        DarkOverlay.FillTOverlay(0, 0);                 // clear to transparent
        DarkOverlay.DrawBitmap(bm, 0, 0);
        DarkOverlay.EndTOverlayUpdate();
        return true;
    }

    // Pictures no longer needed are let go a little later, not at once: the engine may
    // still be drawing from one this frame, and a freed slot gets reused by the next picture
    // loaded (seen as a big stray picture when jiggling the mouse). Kept by name: a picture
    // loaded again by name is the same bitmap, so one wanted again before it goes is taken
    // back from here (Take), not loaded and then freed under the new user.
    retired = {}        // picture name -> [bitmap, release time]
    retiredDue = 0      // the earliest release time in retired
    flushNow = []       // (kept, so FlushRetired allocates nothing)
    function Retire(name, bm)
    {
        if (bm < 0) return;
        local at = Engine.SimTime() + 500;
        if (retired.len() == 0 || at < retiredDue) retiredDue = at;
        retired[name] <- [bm, at];
    }
    function Take(name)
    {
        if (!(name in retired)) return Load(name);
        local bm = retired[name][0];
        delete retired[name];
        return bm;
    }
    function FrameName(key, f) { return "TPww_" + key + "_s" + Two(f); }
    function FlushFrames()          // (before hiKey changes: the frames are hiKey's)
    {
        foreach (f, bm in frameBms) Retire(FrameName(hiKey, f), bm);
        frameBms.clear();
    }
    function FlushRetired(all)
    {
        if (retired.len() == 0) return;
        local now = Engine.SimTime();
        if (!all && now < retiredDue) return;
        flushNow.clear();
        local due = 0;
        foreach (n, r in retired) {
            if (all || now >= r[1]) flushNow.append(n);
            else if (due == 0 || r[1] < due) due = r[1];
        }
        foreach (n in flushNow) { Flush(retired[n][0]); delete retired[n]; }
        flushNow.clear();
        retiredDue = due;
    }

    // Draw every item picture into the ring layer - except the highlighted one, which
    // revolves in its own layer (unless it has no revolve frames: spinShown == -2).
    function RedrawRing()
    {
        if (ringLayer < 0 || !DarkOverlay.BeginTOverlayUpdate(ringLayer)) return false;
        DarkOverlay.FillTOverlay(0, 0);
        local c = cv, k = RING_PX.tofloat() / RING_UNITS;
        local x0 = c[0] / 2 - RING_UNITS / 2, y0 = c[1] / 2 - ICON_ABOVE - RING_UNITS / 2;
        foreach (i, s in slots) {
            if ((i == sel && spinShown != -2) || s.bm < 0) continue;
            DarkOverlay.DrawBitmap(s.bm, ((s.x - ICON / 2 - x0) * k).tointeger(), ((s.y - ICON_ABOVE - ICON / 2 - y0) * k).tointeger());
        }
        DarkOverlay.EndTOverlayUpdate();
        ringSel = sel;
        return true;
    }

    // Start of DrawTOverlay: redraw what changed (ring, pointer, revolving item).
    function UpdateLayers()
    {
        // At most ONE layer redraw per frame: a second one in the same frame can land on
        // the screen itself (a big copy of the picture flashing up at the left).
        // (Letting pictures go and following the highlight is for the plain fallback too.)
        FlushRetired(false);
        local key = (sel >= 0) ? slots[sel].def.key : "";
        if (key != hiKey) {
            FlushFrames();
            RetireText(hiKey);
            hiKey = key; hiAt = Engine.SimTime(); spinShown = -1;
        }
        if (layers != true) return;
        local f = ((Engine.SimTime() - hiAt) / SPIN_MS).tointeger() % SPIN_FRAMES;
        if (key.len() > 2 && key.slice(0, 2) == "m_") f -= f % 2;         // items-wheel art: every other frame (24)
        if (key != "" && spinShown == -1) { SpinTo(key, f); if (spinShown != -2) return; }   // newly highlighted item first
        if (ringSel != sel) { RedrawRing(); return; }                      // then the ring without it
        if (key == "") return;
        local step = ((slots[sel].def.angle + 5) / 10).tointeger() % 36;
        if (ptrLayer >= 0 && step != ptrShown) {
            if (!(step in ptrBms)) ptrBms[step] <- Take("TPww_ptr" + Two(step));
            if (Redraw(ptrLayer, ptrBms[step])) ptrShown = step;
            return;
        }
        if (spinShown >= 0 && f != spinShown) SpinTo(key, f);
    }

    // spinShown: frame on show, -1 = not yet, -2 = this item can't revolve (no revolve
    // frames, or no spin layer) - its still stays in the ring instead.
    function SpinTo(key, f)
    {
        if (spinLayer < 0) { spinShown = -2; return; }
        if (!(f in frameBms)) frameBms[f] <- Take(FrameName(key, f));
        if (frameBms[f] < 0) { spinShown = -2; return; }
        if (!Redraw(spinLayer, frameBms[f])) return;
        spinShown = f;
    }

    // The wheel has closed: let go of this open's pictures. They go half a second later (like
    // revolve frames); the layers show nothing until the next open.
    function ReleasePictures()
    {
        foreach (n, bm in stillBms) Retire(n, bm);
        foreach (st, bm in ptrBms) Retire("TPww_ptr" + Two(st), bm);
        stillBms = {}; ptrBms = {};
        FlushFrames();
        RetireAllText();
        ringSel = -2; hiKey = ""; spinShown = -1; ptrShown = -1;
    }
    // The scripts are ending: everything goes, layers too.
    function DestroyAll()
    {
        ReleasePictures();
        FlushRetired(true);            // no more drawing: nothing can still use them
        Free(ptrLayer); Free(spinLayer); Free(ringLayer); Free(bgLayer);      // newest first
        bgLayer = -1; ringLayer = -1; spinLayer = -1; ptrLayer = -1;
        local lb = layerBms;
        layerBms = [];
        foreach (bm in lb) Flush(bm);
    }

    function Place(layer, cx, cy, size, alpha)
    {
        DarkOverlay.UpdateTOverlaySize(layer, size, size);
        DarkOverlay.UpdateTOverlayPosition(layer, (cx - size / 2).tointeger(), (cy - size / 2).tointeger());
        DarkOverlay.UpdateTOverlayAlpha(layer, alpha);
        DarkOverlay.DrawTOverlayItem(layer);
    }

    // ---- Mouse input ------------------------------------------------------------------
    // No working way to hide or move the cursor (cursor cvars do nothing from scripts,
    // every ShockOverlay call CRASHES the game) and scripts can't change the mouse
    // sensitivity. So the wheel stays in mouse-look: the view's turn each frame drives
    // the stick (a few degrees is a full lean), and when the wheel closes the player is
    // turned back to where they were facing when it opened.
    lastFacing = false  // facing holds last frame's view (heading, pitch)
    facing = [0.0, 0.0]
    openView = null     // camera facing when the wheel opened
    rawLook = [0.0, 0.0]
    function Facing() { try { local f = Camera.GetFacing(); return [f.z, f.y]; } catch (e) { ::TPWheel.Quiet(e, __WHERE__); } return null; }
    function AngleDiff(a, b) { local d = a - b; while (d > 180.0) d -= 360.0; while (d < -180.0) d += 360.0; return d; }
    // Turn the player back to the heading they had when the wheel opened. (Measured:
    // Object.Teleport restores the heading exactly; the up/down look angle can't be
    // set from scripts, so a small tilt from picking a top/bottom item stays.)
    function RestoreView()
    {
        if (openView == null || player == 0) return;
        try { Object.Teleport(player, Object.Position(player), vector(0, openView.y, openView.z), 0); }
        catch (e) { Log("ERROR: couldn't turn back: " + e); }
        openView = null;
    }
    invertY = 1.0
    function ReadInvert()
    {
        try { local v = Engine.BindingGetFloat("mouse_invert"); invertY = (v != null && v.tofloat() > 0.5) ? -1.0 : 1.0; } catch (e) { invertY = 1.0; }
    }

    // ---- Open / close ------------------------------------------------------------
    // A failure part-way (e.g. a malformed entry from another mod) frees what was already made,
    // instead of leaving overlay layers behind on every key press.
    function Open(which)
    {
        if (open) return;
        try { OpenWheel(which); }
        catch (e) {
            Log("ERROR opening the wheel: " + e);
            if (open) Close(false); else { ReleasePictures(); slots = []; }
        }
    }
    function OpenWheel(which)
    {
        wheel = which;
        // pictures from the last open still waiting to go, go now: loading one again by name would
        // give back the same bitmap, freed half a second later while this open uses it (seen when
        // reopening at once). The layers are hidden and get redrawn before they show.
        FlushRetired(true);
        cv = Canvas();
        pics = Pics();
        emptySize = null;
        local c = cv, cx = c[0] / 2, cy = c[1] / 2;
        local inv = Inventory();
        slots = [];
        foreach (def in Defs(which, inv)) {
            local d = Renamed(def), a = d.angle * PI / 180.0;
            local obj = ("obj" in d) ? d.obj : 0;
            if (obj == 0) foreach (k in Arches(d)) if (k.tolower() in inv.have) { obj = inv.have[k.tolower()]; break; }
            // another item in a slot (Constantine's Sword in the Sword's, in Return to the Cathedral and Escape!): its own
            // name and description from the game's string tables
            if (obj > 0 && !("obj" in d) && Arches(d).len() > 1 && Object.GetName(Object.Archetype(obj)).tolower() != Arches(d)[0].tolower()) {
                local l = ObjText(obj, "objnames", "GameName"), ds = ObjText(obj, "objdescs", "GameDesc");
                if (l != "" || ds != "") { d = clone d; if (l != "") d.label = l; if (ds != "") d.desc = ds; }
            }
            local count = -1;
            if (obj > 0) try { if (Property.Possessed(obj, "StackCount")) count = Property.Get(obj, "StackCount"); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
            // the text's sizes and picture names are worked out once per open, when first drawn
            slots.append({ def = d, obj = obj, count = count, bm = -1,
                           x = cx + sin(a) * RADIUS, y = cy - cos(a) * RADIUS,
                           cstr = "" + count, lsize = null, csize = null, desc = null, dpic = null,
                           lpic = pics ? LabelPic(d) : null,
                           lnames = { n = "TPwt_" + d.key + "_n", h = "TPwt_" + d.key + "_h", d = "TPwt_" + d.key + "_d" } });
        }
        // the layers, each made from a picture file of the right pixel size, at the first open
        // (a missing one is tried again at the next)
        if (slots.len() > 0) {
            if (BG_ALPHA > 0 && bgLayer < 0) bgLayer = MakeLayer("TPww_bg");
            if (ringLayer < 0) ringLayer = MakeLayer("TPww_ring");
            if (spinLayer < 0) spinLayer = MakeLayer("TPww_blackjack_s00");      // any revolve frame
            if (SHOW_POINTER && ptrLayer < 0) ptrLayer = MakeLayer("TPww_ptr00");
            layers = (ringLayer >= 0);
            if (!layers) Log("overlay layers unavailable - using small plain pictures");
        }
        // item pictures: full-size (dimmed if you don't carry it) for the ring, small for the fallback
        // (two items with one model have one picture name, so one bitmap: kept and let go once)
        foreach (s in slots) {
            local name = ((layers == true) ? ((s.obj > 0) ? "TPww_" : "TPwd_") : "TPwf_") + s.def.key;
            if (!(name in stillBms)) stillBms[name] <- Take(name);
            s.bm = stillBms[name];
        }
        open = true; sel = -1; openedAt = Engine.SimTime();
        stick = [0.0, 0.0]; lastMouse = null; moved = false; toggledCursor = false; lastFacing = false;
        if (INPUT == "look") { ReadInvert(); try { local f = Camera.GetFacing(); openView = vector(f.x, f.y, f.z); } catch (e) { openView = null; } }
        else {
            try { if (!ShockGame.MouseCursor()) { ShockGame.ToggleCursor(); toggledCursor = true; } }
            catch (e) { Log("ERROR: cursor mode failed: " + e); }
        }
        if (!loggedOnce) {
            loggedOnce = true;
            Log("first open: canvas " + c[0] + "x" + c[1] + ", " + slots.len() + " slots, pictures via "
                + (layers == true ? "scaled overlay layers" : "plain fallback"));
        }
    }

    function Close(choose)
    {
        if (!open) return;
        open = false;
        if (choose && sel >= 0) {
            local s = slots[sel];
            // After clear_item (the Backspace key, or a mod putting the item away) the game still counts the item as
            // selected and ignores InvSelect on it; its select command (no toggle, unlike the F-keys) takes it out.
            try {
                if (DarkUI.InvItem() == s.obj) {
                    Debug.Command("inv_select", Object.GetName(Object.Archetype(s.obj)));
                    // inv_select sends no InvSelect: tell the AutoTool mod (if loaded) the item is in hand again, or its
                    // clean-up after a lock opens keeps putting it away for up to 10 s
                    if (("g_AutoToolAway" in getroottable()) && (s.obj in ::g_AutoToolAway)) delete ::g_AutoToolAway[s.obj];
                }
                else DarkUI.InvSelect(s.obj);
                Dbg("selected " + s.def.label);
            }
            catch (e) { Log("ERROR selecting " + s.def.label + ": " + e); }
        }
        sel = -1;
        ReleasePictures();             // item pictures only exist while the wheel is open
        if (INPUT == "look") RestoreView();
        if (toggledCursor) { try { ShockGame.ToggleCursor(); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); } toggledCursor = false; }
    }

    // ---- Per frame -----------------------------------------------------------------
    // The mouse works like a stick: its movement leans the stick, and the
    // selection snaps to the item the stick leans towards.
    function UpdateSelection()
    {
        local ang = null;
        if (INPUT == "look") {
            local f = null;
            try { f = Camera.GetFacing(); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
            if (f != null) {
                if (lastFacing) {
                    stick[0] += -AngleDiff(f.z, facing[0]) * LOOK_GAIN * LOOK_SIGN_X;
                    stick[1] += AngleDiff(f.y, facing[1]) * LOOK_GAIN * LOOK_SIGN_Y * invertY;
                }
                facing[0] = f.z; facing[1] = f.y; lastFacing = true;
            }
            local slen = sqrt(stick[0] * stick[0] + stick[1] * stick[1]);
            if (slen > 1.0) { stick[0] /= slen; stick[1] /= slen; slen = 1.0; }
            if (slen >= STICK_DEAD) ang = atan2(stick[0], -stick[1]) * 180.0 / PI;
        } else {
            // the item the cursor points at, seen from the centre of the wheel
            if (lastMouse == null) lastMouse = [mouse[0], mouse[1]];
            if (!moved && fabs(mouse[0] - lastMouse[0]) + fabs(mouse[1] - lastMouse[1]) > 3) moved = true;
            local dx = mouse[0] - cv[0] / 2, dy = mouse[1] - cv[1] / 2;
            stick[0] = dx; stick[1] = dy;
            // nothing until the mouse moves (the cursor reopens where it was left),
            // and nothing while it's near the centre
            if (moved && sqrt(dx * dx + dy * dy) >= CURSOR_DEAD) ang = atan2(dx, -dy) * 180.0 / PI;
        }
        if (ang == null) { sel = -1; return; }
        if (ang < 0) ang += 360.0;                             // 0 = up, clockwise
        local snap = (slots.len() > 0 && 180.0 / slots.len() > SNAP_DEG) ? 180.0 / slots.len() : SNAP_DEG;
        local best = 999.0, pick = -1;
        foreach (i, s in slots) {
            local d = fabs(ang - s.def.angle);
            if (d > 180.0) d = 360.0 - d;
            if (d < best) { best = d; pick = i; }
        }
        // the slot pointed at; nothing if it's too far off or you don't carry its item
        // (not its neighbour: pointing at a dimmed slot mustn't pick the one beside it)
        sel = (pick >= 0 && best <= snap && slots[pick].obj > 0) ? pick : -1;
    }

    // A text's size in canvas units: [w, h]. Measured once per open (the slots keep theirs).
    function Measure(str)
    {
        local w = int_ref(), h = int_ref();
        try { DarkOverlay.GetStringSize(str, w, h); return [w.tointeger(), h.tointeger()]; } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
        return [str.len() * 6, 12];
    }
    // Drawn centred on (x, y); size from Measure. Returns its height.
    function Text(str, size, x, y, col)
    {
        DarkOverlay.SetTextColor(col[0], col[1], col[2]);
        DarkOverlay.DrawString(str, (x - size[0] / 2).tointeger(), (y - size[1] / 2).tointeger());
        return size[1];
    }

    // Split a long line at spaces so each piece fits in maxw canvas units: [[line, size], ...].
    function Wrap(str, maxw)
    {
        local whole = Measure(str);
        if (whole[0] <= maxw) return [[str, whole]];
        local lines = [], line = "", size = null;
        foreach (word in split(str, " ")) {
            local tryLine = (line == "") ? word : line + " " + word, ts = Measure(tryLine);
            if (line != "" && ts[0] > maxw) { lines.append([line, size]); line = word; size = Measure(word); }
            else { line = tryLine; size = ts; }
        }
        if (line != "") lines.append([line, size]);
        return lines;
    }

    // ---- Text as pictures (tools/make_wheel_text.py) ------------------------------------------
    // A name, description or count comes from its picture when there's one made from exactly that
    // text and the colours are the defaults (the pictures have them baked in); otherwise it's drawn
    // as overlay text. The pictures are loaded as they're needed and let go half a second after the
    // wheel closes; the description and highlighted name of an item no longer highlighted go half a
    // second after (as its revolve frames do), and come back from there if it's highlighted again
    // before that.
    textBms = {}        // name -> bitmap (-1: no such picture)
    function TBm(name)
    {
        if (name in textBms) return textBms[name];
        local bm = Take(name);
        textBms[name] <- bm;
        return bm;
    }
    function RetireText(key)
    {
        if (key == "") return;
        local n = "TPwx_" + key;
        if (n in textBms) Retire(n, delete textBms[n]);
        n = "TPwt_" + key + "_h";
        if (n in textBms) Retire(n, delete textBms[n]);
    }
    function RetireAllText()
    {
        foreach (n, bm in textBms) Retire(n, bm);
        textBms.clear();
    }
    function Pics()
    {
        if (!SMALL_TEXT || !("TPWheelText" in getroottable())) return false;
        foreach (k, c in DEFAULT_COLS) { local v = this[k]; if (v[0] != c[0] || v[1] != c[1] || v[2] != c[2]) return false; }
        return true;
    }
    function Pic(name, x, y)        // top-left corner, canvas units; false if there's no such picture
    {
        local bm = TBm(name);
        if (bm < 0) return false;
        DarkOverlay.DrawBitmap(bm, (x + 0.5).tointeger(), (y + 0.5).tointeger());
        return true;
    }
    function LabelPic(d)
    {
        local L = ::TPWheelText.labels;
        return ((d.key in L) && L[d.key][0] == d.label) ? L[d.key] : null;
    }
    // digit pictures: DIG_PICS[colour][digit] (colour "n", "h" or "d")
    DIG_PICS = {}
    function CountPic(str, cx, cy, c)
    {
        local T = ::TPWheelText, w = 0;
        if (!(c in DIG_PICS)) { local a = []; for (local i = 0; i < 10; i++) a.append("TPwt_dig" + i + "_" + c); DIG_PICS[c] <- a; }
        local names = DIG_PICS[c];
        foreach (ch in str) w += T.digitAdv[ch - '0'];
        local x = cx - w / 2.0;
        foreach (ch in str) {
            local d = ch - '0';
            if (!Pic(names[d], x + T.digitAdv[d] / 2.0 - T.digits[d] / 2.0, cy - T.digitH / 2.0)) return false;
            x += T.digitAdv[d];
        }
        return true;
    }
    // "Works on" icons, across the top-left corner of an item's picture: people, creatures, undead
    // (works = [p, c, u] in its wheel entry: 2 works, 1 only on some of them, 0 no icon).
    WORKS_PICS = [["TPwi_person_1", "TPwi_person_2"], ["TPwi_creature_1", "TPwi_creature_2"], ["TPwi_undead_1", "TPwi_undead_2"]]
    function DrawWorks(s, hi)
    {
        if (!WORKS_ON || !("works" in s.def) || !("TPWheelText" in getroottable())) return;
        local size = hi ? ICON_HI : ICON;                 // the highlighted picture is bigger: keep clear of it
        local x0 = s.x - size / 2 - 4, top = s.y - ICON_ABOVE - size / 2 + 2;
        foreach (j, st in s.def.works) {
            if (j > 2 || st <= 0) continue;
            Pic(WORKS_PICS[j][st >= 2 ? 1 : 0], x0 + j * 10.5 - 2, top - 2);   // icons 9 units + 2 margin
        }
    }

    function DrawText()
    {
        local crowded = slots.len() > CROWDED;        // too many names to fit: only the highlighted one
        foreach (i, s in slots) {
            DrawWorks(s, i == sel);
            local c = (s.obj <= 0) ? "d" : ((i == sel) ? "h" : "n");
            local col = (s.obj <= 0) ? COL_DIM : ((i == sel) ? COL_HI : COL_LABEL);
            local show = !crowded || i == sel || s.bm < 0;
            local lp = s.lpic, th = 12, ly = s.y + LABEL_DROP;
            if (lp != null) {
                th = 9;
                if (show && !Pic(s.lnames[c], s.x - lp[1] / 2.0, ly - lp[2] / 2.0)) th = LabelText(s, ly, col);
            }
            else if (show) th = LabelText(s, ly, col);
            if (s.obj > 0 && s.count > 0 && !(pics && CountPic(s.cstr, s.x, ly + th + 1, c))) {
                if (s.csize == null) s.csize = Measure(s.cstr);
                Text(s.cstr, s.csize, s.x, ly + th + 1, col);
            }
        }
        if (slots.len() == 0) {
            if (emptySize == null) emptySize = Measure("Nothing here");
            Text("Nothing here", emptySize, cv[0] / 2, cv[1] / 2, COL_DIM);
        }
        if (sel >= 0) {
            local s = slots[sel], d = s.def, drawn = false;
            if (s.dpic == null) s.dpic = (pics && (d.key in ::TPWheelText.descs) && ::TPWheelText.descs[d.key][0] == d.desc) ? ::TPWheelText.descs[d.key] : false;
            if (s.dpic) {
                local e = s.dpic, n = e[3];
                local cy = DESC_Y - (n - 1) * 5 + (n - 1) * ::TPWheelText.lineUnits / 2.0;   // the lines centred where the text's would be
                drawn = Pic("TPwx_" + d.key, cv[0] / 2 - e[1] / 2.0, cy - e[2] / 2.0);
            }
            if (!drawn) {
                if (s.desc == null) s.desc = Wrap(d.desc, DESC_W);
                local y = DESC_Y - (s.desc.len() - 1) * 7;
                foreach (l in s.desc) y += Text(l[0], l[1], cv[0] / 2, y, COL_DESC) + 1;
            }
        }
        if (Dev("debug")) {
            DarkOverlay.SetTextColor(255, 230, 120);
            DarkOverlay.DrawString("ring layer " + ringLayer + " (for sel " + ringSel + ")  spin layer " + spinLayer + " frame " + spinShown + "  pointer layer " + ptrLayer + " step " + ptrShown
                + "  bitmaps " + (stillBms.len() + frameBms.len() + ptrBms.len() + textBms.len() + retired.len()), 12, 12);
            local cf = Facing();
            DarkOverlay.DrawString("view " + (cf ? cf[0] + " " + cf[1] : "?") + "  d " + rawLook[0] + " " + rawLook[1] + "  stick " + stick[0] + " " + stick[1] + "  ptr at " + ptrAt[0] + "," + ptrAt[1], 12, 26);
        }
    }
    function LabelText(s, ly, col)
    {
        if (s.lsize == null) s.lsize = Measure(s.def.label);
        return Text(s.def.label, s.lsize, s.x, ly, col);
    }

    // Plain fallback pictures (no layers): drawn during the HUD pass.
    function DrawPlain()
    {
        if (layers == true) return;
        foreach (i, s in slots) {
            if (s.bm < 0 || s.obj <= 0) continue;
            DarkOverlay.DrawBitmap(s.bm, (s.x - 22).tointeger(), (s.y - ICON_ABOVE - 22).tointeger());
        }
    }

    // Wheel closed: the kept layers are still drawn every frame, invisibly (see DrawLayers).
    function DrawHidden()
    {
        FlushRetired(false);
        if (bgLayer >= 0)   Place(bgLayer, -100, -100, 16, 0);
        if (ringLayer >= 0) Place(ringLayer, -100, -100, 16, 0);
        if (spinLayer >= 0) Place(spinLayer, -100, -100, 16, 0);
        if (ptrLayer >= 0)  Place(ptrLayer, -100, -100, 16, 0);
    }

    // Layer pictures: drawn during the transparent-overlay pass, after UpdateLayers.
    function DrawLayers()
    {
        if (layers != true) return;
        local c = cv;
        local spinning = (sel >= 0) && (spinShown >= 0) && (spinLayer >= 0);
        // Every layer is drawn every frame - when there's nothing to show, invisibly and
        // off to the side. A layer that skipped frames and is then redrawn and shown again
        // gets drawn once at its raw size (a big stray picture), so never let one rest.
        if (bgLayer >= 0) Place(bgLayer, c[0] / 2, c[1] / 2 - ICON_ABOVE / 2, BG_UNITS, (ringSel > -2) ? BG_ALPHA : 0);   // first: under everything
        if (ringLayer >= 0) Place(ringLayer, c[0] / 2, c[1] / 2 - ICON_ABOVE, RING_UNITS, (ringSel > -2) ? 255 : 0);
        if (spinLayer >= 0) {
            if (spinning) Place(spinLayer, slots[sel].x, slots[sel].y - ICON_ABOVE, ICON_HI, 255);
            else Place(spinLayer, -100, -100, ICON_HI, 0);
        }
        if (ptrLayer >= 0 && (sel < 0 || ptrShown < 0)) Place(ptrLayer, -100, -100, PTR_SIZE, 0);
        if (sel < 0) return;
        local s = slots[sel];
        local a = s.def.angle * PI / 180.0;
        if (ptrShown >= 0 && ptrLayer >= 0) {
            // keep the pointer clear of the picture (matters for lower slots, whose
            // picture sits between the label and the centre)
            local dx = s.x - c[0] / 2, dy = (s.y - ICON_ABOVE) - c[1] / 2;
            local r = sqrt(dx * dx + dy * dy) - ICON_HI / 2 - PTR_SIZE / 2 - 4;
            if (r > PTR_RADIUS) r = PTR_RADIUS;
            ptrAt[0] = c[0] / 2 + sin(a) * r; ptrAt[1] = c[1] / 2 - cos(a) * r;
            Place(ptrLayer, ptrAt[0], ptrAt[1], PTR_SIZE, 255);
        }
    }

    cancelledKey = 0    // wheel key still held after Esc: its key-repeats mustn't reopen the wheel
    function OnKey(ch, keycode)
    {
        local down = (keycode & 256) != 0;
        local c = (ch >= 'A' && ch <= 'Z') ? ch + 32 : ch;
        foreach (wk in WHEEL_KEYS) {
            if (wk[0] == null || c != wk[0]) continue;
            if (down) {
                if (cancelledKey == wk[0]) return true;
                if (open && wheelKey != wk[0]) Close(false);    // another wheel's key: switch wheels
                if (!open) { wheelKey = wk[0]; Open(wk[1]); }
            } else {
                if (cancelledKey == wk[0]) cancelledKey = 0;
                // Releasing the open wheel's key picks. (If its key-up got lost - alt-tab
                // while holding it - tapping the key again or Esc closes the wheel.)
                else if (open && wheelKey == wk[0]) Close(true);
            }
            return true;                                        // the original wheels stay closed
        }
        if (open && ch == 27) { if (down) { cancelledKey = wheelKey; Close(false); } return true; }   // Esc cancels
        return false;
    }

    // ---- Which keys open the wheels ---------------------------------------------------
    // The "keys" setting if the player set one; otherwise the keys the game's own Action Wheels
    // are bound to (Saved Games/.../user.bnd, read again whenever the scripts start). A wheel
    // whose game key isn't a letter or digit (the wheel only sees those) opens on its usual
    // letter, unless that letter does something else in the game: then it's left to the game's
    // own wheel.
    function KeyCode(k) { return (k.len() == 1 && ((k[0] >= 'a' && k[0] <= 'z') || (k[0] >= '0' && k[0] <= '9'))) ? k[0] : null; }
    function SetKeys()
    {
        if (!ENABLED) return;                               // switched off: the keys are all the game's
        if (KEYS_SET != null) {
            foreach (i, k in KEYS_SET) WHEEL_KEYS[i][0] = k;
            return;
        }
        local binds = {};                                   // key -> what it does
        try {
            foreach (line in split(::TPConfig.ReadText("user:user.bnd"), "\n")) {
                local w = split(line, " \t\r\"");
                if (w.len() >= 3 && w[0].tolower() == "bind") binds[w[1].tolower()] <- w[2].tolower();
            }
        } catch (e) { Dbg("can't read user.bnd (" + e + "): the usual keys"); }
        local used = [];
        foreach (i, action in WHEEL_BINDS) {
            local key = null, other = null;
            foreach (k, a in binds) {
                if (a != action) continue;
                if (KeyCode(k) != null) { key = KeyCode(k); break; }
                other = k;
            }
            if (key == null && binds.len() > 0 && other == null)
                Dbg(WHEEL_KEYS[i][1] + " wheel: not bound in the game's controls");
            if (key == null) {
                local d = DEFAULT_KEYS[i], name = d.tochar();
                if (!(name in binds) || binds[name] == action) key = d;
                else Log("the " + WHEEL_KEYS[i][1] + " wheel's game key (" + (other != null ? other : "none") + ") can't be used and "
                    + name + " is bound to " + binds[name] + ": that wheel is left to the game");
            }
            WHEEL_KEYS[i][0] = key;
            used.append(key == null ? "game" : key.tochar());
        }
        Dbg("wheel keys: " + used[0] + " " + used[1] + " " + used[2]);
    }
};

//@include tp_config.nut
//@include tp_common.nut
::TPWheel.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPWheel.TAG + "]", ::TPConfig.Root(), "tp_weaponwheel.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPWheel.TAG + "]", ::TPWheel, ::TPWheel.SETTINGS, cfg.settings);
    local T = ::TPWheel;
    if (T.INPUT != "cursor" && T.INPUT != "look") {
        print("[" + ::TPWheel.TAG + "] settings: \"selectWith\" must be \"cursor\" or \"look\" - using \"cursor\"");
        T.INPUT = "cursor";
    }
    // colours: [red, green, blue], each a number 0-255; a wrong one gets its own default
    foreach (name, spec in T.SETTINGS) {
        local k = spec[0];
        if (!(k in T.DEFAULT_COLS)) continue;
        local c = T[k], out = [], ok = typeof c == "array" && c.len() == 3;
        if (ok) foreach (v in c) {
            local n = -1;
            try { if (typeof v == "integer" || typeof v == "float") n = v.tointeger(); } catch (e) { T.Quiet(e, __WHERE__); }
            if (n < 0 || n > 255) { ok = false; break; }
            out.append(n);
        }
        if (!ok) {
            local d = T.DEFAULT_COLS[k];
            print("[" + T.TAG + "] settings: \"" + name + "\" needs [red, green, blue], each a number from 0 to 255 - using " + d[0] + ", " + d[1] + ", " + d[2]);
            out = clone d;
        }
        T[k] = out;
    }
    if (("CFG_KEYS" in T) && T.CFG_KEYS.len() > 0) {   // ["z", "x", "v"]: weapons, tools, items ([] = the game's keys)
        local k = T.CFG_KEYS, codes = [];
        if (k.len() == 3) foreach (c in k) if (typeof c == "string" && T.KeyCode(c.tolower()) != null) codes.append(T.KeyCode(c.tolower()));
        if (codes.len() != 3 || codes[0] == codes[1] || codes[0] == codes[2] || codes[1] == codes[2])
            print("[" + ::TPWheel.TAG + "] settings: \"keys\" needs three different single letters or digits, e.g. [\"z\", \"x\", \"v\"] - the game's own keys are used");
        else T.KEYS_SET = codes;
    }
    T.SetKeys();
}

// Mods add items here.
//   weapons wheel (angle: 0 = top, clockwise; 180 is free - with more than one added
//   weapon, the whole wheel is spaced evenly in the order of the angles asked for):
//     ::TPWheelRegistry["mykey"] <- { key = "mykey", arch = "MyArchetype", angle = 180,
//                                     label = "Shown Name", desc = "Description." };
//   tools wheel (spaced evenly; "after" puts it next to another tool):
//     ::TPWheelRegistry["mykey"] <- { wheel = "tools", after = "flashbomb", key = ..., arch = ..., label = ..., desc = ... };
//     (after can also be a list, e.g. ["tp_smokebomb", "flashbomb"]: the first one on the wheel is used)
// Pictures: intrface/TPww_mykey.png (+ _s00.._s47 revolve frames) - optional.
// Items the items wheel should not list (e.g. hidden upgrade tokens):
//     ::TPWheelHidden["MyArchetype"] <- true;
// The items wheel finds pictures by model: intrface/TPww_m_<modelname>.png
// (+ even revolve frames only: _s00, _s02 .. _s46).
if (!("TPWheelRegistry" in getroottable())) ::TPWheelRegistry <- {};
if (!("TPWheelHidden" in getroottable())) ::TPWheelHidden <- {};

class TPWheelOverlay extends IDarkOverlayHandler
{
    cursorChecked = false
    function DrawHUD()
    {
        DarkOverlay.SetKeyboardInputCapture(true);
        if (!cursorChecked) {
            // First frame after a (re)load: if a wheel was open when the scripts restarted,
            // its cursor mode may still be on - nothing else in Thief uses it in play.
            cursorChecked = true;
            try { if (!::TPWheel.open && ShockGame.MouseCursor()) ShockGame.ToggleCursor(); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); }
        }
        if (!::TPWheel.open) return;
        try {
            ::TPWheel.UpdateSelection();
            ::TPWheel.DrawPlain();
            ::TPWheel.DrawText();
        } catch (e) { ::TPWheel.Log("ERROR (draw): " + e); ::TPWheel.Close(false); }
    }
    function DrawTOverlay()
    {
        if (!::TPWheel.open) { try { ::TPWheel.DrawHidden(); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); } return; }
        // a failure closes the wheel (once per open in the log, not every frame), as in DrawHUD
        try { ::TPWheel.UpdateLayers(); ::TPWheel.DrawLayers(); } catch (e) { ::TPWheel.Log("ERROR (layer draw): " + e); ::TPWheel.Close(false); }
    }
    function IsMouseOver(x, y) { local m = ::TPWheel.mouse; m[0] = x; m[1] = y; return ::TPWheel.open; }
    function HandleKey(ch, keycode) { return ::TPWheel.OnKey(ch, keycode); }
}

// On the player (set by tp_weaponwheel.dml): tells the wheel whose inventory to show.
class TPWheelCtl extends SqRootScript
{
    constructor()        { ::TPWheel.player = self; }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        ::TPWheel.player = self;
        try { ::TPWheel.SetKeys(); } catch (e) { ::TPWheel.Log("ERROR reading the keys: " + e); }   // the controls may have changed
    }
    // Mission ending or a save being loaded: close a wheel that's open (cursor mode), and give
    // back its layers and pictures now (they outlive the scripts).
    function OnEndScript()   { try { ::TPWheel.Close(false); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); } try { ::TPWheel.DestroyAll(); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); } }
}

if ("g_TPWheelOverlay" in getroottable()) { try { DarkOverlay.RemoveHandler(::g_TPWheelOverlay); } catch (e) { ::TPWheel.Quiet(e, __WHERE__); } }
::g_TPWheelOverlay <- TPWheelOverlay();
if (::TPWheel.ENABLED) DarkOverlay.AddHandler(::g_TPWheelOverlay);   // (switched off: not a key or a picture of ours)
::TPWheel.Log("Weapon Wheel+ v" + ::TPWheel.VERSION + " loaded");
if (!::TPWheel.ENABLED) ::TPWheel.Log("switched off in the settings file: the game's own wheels");
