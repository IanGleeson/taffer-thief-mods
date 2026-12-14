// ============================================================================
//  Found in the Levels  v1.5.1
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Now and then one of Taffer's Tools turns up in a mission: a couple of Sleep
//  Darts in a footlocker, a Slow-Fall Potion beside a candlestick. Only tools
//  that are switched on are found. Two finds per mission on average (one to
//  three, now and then none), from Lord Bafford's Manor on. A find is put in a
//  chest, footlocker, cabinet or money box (ones that already hold something
//  first), or left lying on the floor beside loot that's lying about. A mission
//  without chests gets all its finds beside loot lying about.
//
//  The game's own goods (broadheads, flash bombs...) can be found too when
//  the settings give them a weight; they only ever go in chests.
//
//  The finds are chosen once, when a mission starts. Loading a saved game keeps
//  them; restarting the mission chooses again.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPFinds <- {

    VERSION = "1.5.1"
    TAG     = "FoundInTheLevels"   // log prefix
    ENABLED = true

    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        perMission     = ["AVERAGE", "num", 0, 10]
        maxPerMission  = ["MAX", "int", 0, 10]
        fromMission    = ["FROM", "mission"]
        looseShare     = ["LOOSE_SHARE", "num", 0, 1]
        items          = ["CFG_ITEMS", "table"]
        debug          = ["DEBUG", "bool"]
    }

    AVERAGE = 2.0            // finds per mission on average...
    MAX     = 3              // ...and at most
    FROM    = 2              // campaign position of the first mission with finds: Lord Bafford's Manor
    LOOSE_SHARE = 0.4        // the share of finds left lying beside loose loot instead of in a chest
    DEBUG   = false

    // per-tool settings in "items": { "TP_SleepDart": { "weight": 3, "min": 2, "max": 3 } }
    ITEM_SETTINGS = {
        weight = ["weight", "int", 0, 1000]
        from   = ["from", "mission"]
        min    = ["smin", "int", 0, 99]
        max    = ["smax", "int", 0, 99]
    }
    itemSettings = {}                  // tool -> its checked settings (made from CFG_ITEMS on load)

    // the game's own goods that can be found (given a weight in "items"): they only go in chests
    GOODS = ["Broadhead", "Water", "FireArr", "EarthArrow", "GasArrow", "Noise", "RopeArrow", "Flashbomb",
             "Mine", "GasMine", "HealingPotion", "AirPotion", "SpeedPotion", "HolyH2O"]

    QV_DONE = "tp_finds_done"          // mission: finds placed
    SLOT_PREFIX = "TPSlot_"            // Climbing Routes' invisible cache markers: TPSlot_<mission>_<route>
    placed  = []                       // this load's finds: [object, where] (for the dev tools)

    function Rand(lo, hi)            // lo..hi inclusive
    {
        if (hi <= lo) return lo;
        try { return Data.RandInt(lo, hi); } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
        return lo + (rand() % (hi - lo + 1));
    }
    function Chance(p) { return Rand(0, 9999) < (p * 10000).tointeger(); }


    // Not yet: the item's own first mission ("from" in its settings) is still to come.
    function Early(e, pos) { return ("from" in e) && pos < e.from && !Dev("unlockAll"); }

    // The tools that can be found (registered by each tool's own script, if switched on),
    // with any changes from the settings file; and the game's own goods given a weight there.
    function Pool()
    {
        local out = [], rt = getroottable(), pos = MissionPos();
        foreach (k, s in itemSettings) {
            if (!("weight" in s) || s.weight <= 0) continue;
            local g = null;
            foreach (n in GOODS) if (n.tolower() == k.tolower()) g = n;
            if (g == null) continue;                    // a tool (they're below), or reported at load
            if (("TPShop" in rt) && ::TPShop.Off(g)) { Dbg(g + " is switched off in tp_shop.json"); continue; }
            if (Object.Named(g) == 0) { Dbg("no item called " + g); continue; }
            local e = { arch = g, name = g, weight = s.weight, smin = 1, smax = 1, chestOnly = true };
            foreach (f, v in s) e[f] <- v;
            if (e.smax < e.smin) e.smax = e.smin;
            if (Early(e, pos)) { Dbg(g + " isn't found before mission " + e.from); continue; }
            if (e.smin > 0) out.append(e);
        }
        if (!("TPFindRegistry" in rt)) return out;
        foreach (k, r in ::TPFindRegistry) {
            if ("canFind" in r) {                   // optional: the tool's own condition
                local ok = true;
                try { ok = r.canFind(); } catch (ex) { Log("ERROR: canFind for " + k + " failed: " + ex); }
                if (!ok) { Dbg(k + " can't be found in this mission (its own rule)"); continue; }
            }
            local e = { arch = r.arch, name = r.name, weight = r.weight, smin = r.smin, smax = r.smax };
            if (k in itemSettings) foreach (f, v in itemSettings[k]) e[f] <- v;
            if (e.smax < e.smin) e.smax = e.smin;
            if (Early(e, pos)) { Dbg(k + " isn't found before mission " + e.from); continue; }
            if (e.weight > 0 && e.smin > 0 && Object.Named(e.arch) != 0) out.append(e);
        }
        return out;
    }
    function Pick(pool)
    {
        local total = 0;
        foreach (e in pool) total += e.weight;
        local r = Rand(1, total);
        foreach (e in pool) { r -= e.weight; if (r <= 0) return e; }
        return pool[pool.len() - 1];
    }

    function Contained(o) { return Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, o); }
    function HasContents(o) { return Link.AnyExist(LinkTools.LinkKindNamed("Contains"), o, 0); }

    // Chests, footlockers, cabinets, armoires and money boxes lying in the mission: [filled, empty]
    function Containers()
    {
        local c = Object.Named("Container"), filled = [], empty = [];
        if (c == 0) return [filled, empty];
        for (local o = 1; o <= MAX_OBJ; o++) {
            if (!Object.Exists(o) || !Object.InheritsFrom(o, c) || Contained(o)) continue;
            if (Property.Possessed(o, "ItemStore")) continue;
            if (HasContents(o)) { filled.append(o); continue; }
            // an empty one must be something the player can open (not set dressing)
            local wa = 1;
            try { wa = Property.Get(o, "FrobInfo", "World Action"); } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
            if (wa == 0 || Property.Possessed(o, "BlockFrob")) continue;
            empty.append(o);
        }
        return [filled, empty];
    }
    // Loot lying loose (not in anything): somewhere to leave a find on the floor. The bonus
    // loot Climbing Routes leaves at the top of its climbs is left out: finds don't go there.
    function LooseLoot()
    {
        local out = [], caches = RouteCaches();
        for (local o = 1; o <= MAX_OBJ; o++) {
            if (!Object.Exists(o) || !Property.Possessed(o, "Loot") || Contained(o)) continue;
            local p = Object.Position(o), near = false;
            foreach (c in caches)
                if (fabs(p.x - c.x) < 6.0 && fabs(p.y - c.y) < 6.0 && fabs(p.z - c.z) < 4.0) { near = true; break; }
            if (!near) out.append(o);
        }
        return out;
    }

    // Where Climbing Routes (if on) has its caches: the positions of its invisible markers.
    function RouteCaches()
    {
        local out = [], key = MissionKey(), mk = Object.Named("Marker");
        if (key == "" || mk == 0) return out;
        local pre = SLOT_PREFIX + key + "_";
        for (local o = 1; o <= MAX_OBJ; o++) {
            if (!Object.Exists(o) || !Object.InheritsFrom(o, mk)) continue;
            local n = ""; try { n = Object.GetName(o); } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
            if (typeof n == "string" && n.find(pre) == 0) out.append(Object.Position(o));
        }
        return out;
    }

    // ---- Laying a find on the floor ----
    function GroundAt(x, y, z)          // the floor itself under a point, within 4 ft (null if none)
    {
        local hit = vector();
        try { if (Engine.PortalRaycast(vector(x, y, z), vector(x, y, z - 4.0), hit)) return hit.z; } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
        return null;
    }
    // What's under a point, within 4 ft: the floor, or a rug or table on it (null if nothing).
    // bare: only the floor itself counts (an arrow or dart that drops onto an object is lost).
    function FloorAt(x, y, z, bare = false)
    {
        local a = vector(x, y, z), b = vector(x, y, z - 4.0), hit = vector(), ground = null;
        try { if (Engine.PortalRaycast(a, b, hit)) ground = hit.z; } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
        try {
            local ho = object(), oh = vector();
            local r = Engine.ObjRaycast(a, b, oh, ho, 1, 0, Object.Named("Player"), 0);   // 1 = the floor, 2+ = an object
            if (r > 1) return bare ? null : oh.z;          // something lies on the floor here, however flat
            if (r == 1) return oh.z;
        } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
        return ground;
    }
    function Open(ax, ay, az, bx, by, bz)   // no wall or post between two points
    {
        local hit = vector();
        try { return !Engine.PortalRaycast(vector(ax, ay, az), vector(bx, by, bz), hit); } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
        return false;
    }
    // Nothing at all between two points: no wall, and no object either (a grate or door,
    // a crate, loot)
    function Clear(ax, ay, az, bx, by, bz)
    {
        local hit = vector();
        try { local ho = object(); return Engine.ObjRaycast(vector(ax, ay, az), vector(bx, by, bz), hit, ho, 1, 0, Object.Named("Player"), 0) == 0; } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
        return Open(ax, ay, az, bx, by, bz);
    }
    // Things lying round a point (loot, other finds, a ladder's top...): [x, y, ladder?]
    function Things(c)
    {
        local out = [], mk = Object.Named("Marker");
        for (local o = 1; o <= MAX_OBJ; o++) {
            if (!Object.Exists(o) || Contained(o) || (mk != 0 && Object.InheritsFrom(o, mk))) continue;
            local p = Object.Position(o);
            if (fabs(p.x - c.x) > 4.5 || fabs(p.y - c.y) > 4.5) continue;
            local an = ""; try { an = Object.GetName(Object.Archetype(o)).tolower(); } catch (e) { ::TPFinds.Quiet(e, __WHERE__); }
            local ladder = an.find("ladder") != null;            // a ladder's origin is half way up it
            if (!ladder && fabs(p.z - c.z) > 3.0) continue;
            out.append([p.x, p.y, ladder]);
        }
        return out;
    }
    // How far point (px, py) is from the strip of floor an item covers: from its centre (x, y)
    // half its length either way along heading h.
    function Reach(px, py, x, y, h, half)
    {
        local ux = cos(h), uy = sin(h), t = (px - x) * ux + (py - y) * uy;
        if (t > half) t = half; else if (t < -half) t = -half;
        local dx = px - (x + ux * t), dy = py - (y + uy * t);
        return sqrt(dx * dx + dy * dy);
    }
    // A free bit of floor near point c, on the same level, away from edges, walls and other
    // things: [x, y, floor z, heading] or null. Arrows and darts are 3.5 ft long and need
    // the whole length clear (an end off a ledge would hang in the air: they're held still).
    function LaySpot(c, long)
    {
        local floor0 = GroundAt(c.x, c.y, c.z + 0.5);        // (not the loot lying at c)
        if (floor0 == null) return null;
        local things = Things(c), a0 = Rand(0, 359), half = long ? 1.8 : 0.4, room = 0.6;
        foreach (r in [0.9, 1.3, 1.7, 2.1]) {
            for (local k = 0; k < 12; k++) {
                local a = (a0 + k * 30) * PI / 180.0, x = c.x + cos(a) * r, y = c.y + sin(a) * r;
                local f = FloorAt(x, y, floor0 + 1.0, long);
                if (f == null || fabs(f - floor0) > 0.3 || !Open(c.x, c.y, floor0 + 0.5, x, y, f + 0.5)) continue;
                local h = a + PI / 2, ok = true;            // lying across the line from c
                local ends = [[cos(h) * half, sin(h) * half], [-cos(h) * half, -sin(h) * half],
                              [cos(a) * 0.4, sin(a) * 0.4], [-cos(a) * 0.4, -sin(a) * 0.4]];
                if (long) ends.extend([[cos(h) * 0.9, sin(h) * 0.9], [-cos(h) * 0.9, -sin(h) * 0.9]]);   // and part way (a gap or step)
                foreach (d in ends) {
                    local g = FloorAt(x + d[0], y + d[1], f + 1.0, long);
                    if (g == null || fabs(g - f) > 0.3 || !Clear(x, y, f + 0.3, x + d[0], y + d[1], f + 0.3)) { ok = false; break; }
                }
                if (!ok) continue;
                foreach (t in things) {                    // kept clear of the loot and a ladder's top, along its whole length
                    if (Reach(t[0], t[1], x, y, h, long ? half : 0.0) < (t[2] ? 1.3 : room)) { ok = false; break; }
                }
                if (ok) return [x, y, f, h * 180.0 / PI];
            }
        }
        return null;
    }
    // Leave a find lying near c. It's marked as placed, so landing doesn't set it off.
    function PlaceLoose(e, c, where)
    {
        local arch = Object.Named(e.arch), proj = Object.InheritsFrom(arch, Object.Named("Projectile"));
        local s = LaySpot(c, proj);
        if (s == null) { Dbg("no room for " + e.name + " " + where); return false; }
        local n = Rand(e.smin, e.smax);
        ::TPCommon.placingNow = true;                      // its scripts start before it can be marked
        local o = 0;
        try { o = Object.BeginCreate(arch); MarkPlaced(o); } catch (ex) { Log("ERROR making " + e.name + ": " + ex); }
        ::TPCommon.placingNow = false;
        if (o == 0) return false;
        try { Property.SetSimple(o, "StackCount", n); } catch (ex) { ::TPFinds.Quiet(ex, __WHERE__); }
        if (proj) {                                       // an arrow or dart lies still, like the game's own loose arrows
            try { Property.SetSimple(o, "CollisionType", 1); } catch (ex) { ::TPFinds.Quiet(ex, __WHERE__); }
            try { Property.SetSimple(o, "PhysFaceVel", true); } catch (ex) { ::TPFinds.Quiet(ex, __WHERE__); }
        }
        Object.Teleport(o, vector(s[0], s[1], s[2] + (proj ? 0.14 : 0.3)), vector(0, 0, s[3]));
        Object.EndCreate(o);
        if (proj) {           // held still where it lies: an arrow or dart that settles counts as landing (a
                              // rope or vine arrow's own game script then removes it); let go when picked up
            try { Physics.SetVelocity(o, vector(0, 0, 0)); Physics.ControlCurrentPosition(o); Physics.ControlCurrentRotation(o); }
            catch (ex) { Dbg("couldn't hold " + e.name + " still: " + ex); }
        } else {          // a grenade's physics ball can be bigger than it looks: rest it on that
            local r = 0.0;
            try { r = Property.Get(o, "PhysDims", "Radius 1"); } catch (ex) { ::TPFinds.Quiet(ex, __WHERE__); }
            if (r > 0.25) Object.Teleport(o, vector(s[0], s[1], s[2] + r + 0.05), vector(0, 0, s[3]));
            Dbg(e.name + ": ball radius " + r);
        }
        placed.append([o, where]);
        Log("found in this mission: " + n + " x " + e.name + " " + where);
        return true;
    }

    function PlaceIn(e, filled, empty)
    {
        local n = Rand(e.smin, e.smax);
        local o = Object.Create(Object.Named(e.arch));
        Property.SetSimple(o, "StackCount", n);
        local list = (filled.len() > 0 && (empty.len() == 0 || Chance(0.75))) ? filled : empty;
        local c = list[Rand(0, list.len() - 1)];
        try { Container.Add(o, c, 0, 0); } catch (ex) { Link.Create(LinkTools.LinkKindNamed("Contains"), c, o); }
        local where = "in " + Object.GetName(Object.Archetype(c)) + " [" + c + "]";
        placed.append([o, where]);
        Log("found in this mission: " + n + " x " + e.name + " " + where);
    }

    function Place(e, filled, empty, loot)
    {
        // on the floor beside loot lying about: a share of the finds, or all of them in a
        // mission without chests. Each bit of loot gets one find at most.
        local chests = filled.len() + empty.len() > 0;
        // the game's own goods only go in chests: lying loose they'd have to be held still, and only
        // the tools' own scripts let go of them when they're picked up
        if (!("chestOnly" in e) && loot.len() > 0 && (!chests || Dev("findsLoose") || Chance(LOOSE_SHARE))) {
            for (local tries = 0; tries < 6 && loot.len() > 0; tries++) {
                local i = Rand(0, loot.len() - 1), l = loot[i];
                loot.remove(i);
                if (PlaceLoose(e, Object.Position(l), "beside " + Object.GetName(Object.Archetype(l)) + " [" + l + "]")) return;
            }
        }
        if (chests) { PlaceIn(e, filled, empty); return; }
        Dbg("nowhere to put " + e.name);
    }

    function Run()
    {
        if (Q(QV_DONE) == 1) return;
        foreach (p in ToolsFileProblems(::TPConfig.Root())) Log(TOOLS_FILE + ": " + p + " - ignored");   // reported once, here
        if (!ENABLED) return;
        if (MissionPos() < FROM && !Dev("unlockAll")) { SetMission(QV_DONE, 1); Dbg("no finds before mission " + FROM); return; }
        local pool = Pool();                     // (before marking the mission done: if this failed, the next try runs it again)
        SetMission(QV_DONE, 1);
        if (pool.len() == 0) { Dbg("nothing to find (no tools switched on)"); return; }
        local count = 0;
        if (MAX > 0) for (local i = 0; i < MAX; i++) if (Chance(AVERAGE / MAX)) count++;
        if (Dev("findsTest")) count = MAX;
        Dbg(count + " find(s) this mission (from " + pool.len() + " kinds of tool)");
        if (count == 0) return;
        local cs = Containers();
        if (cs[0].len() + cs[1].len() == 0) {           // no chests: the game's own goods can't be found here
            local tools = [];
            foreach (e in pool) if (!("chestOnly" in e)) tools.append(e);
            pool = tools;
            if (pool.len() == 0) { Dbg("no chests, and only the game's own goods to find"); return; }
        }
        local loot = (cs[0].len() + cs[1].len() == 0 || LOOSE_SHARE > 0 || Dev("findsLoose")) ? LooseLoot() : [];
        Dbg(cs[0].len() + cs[1].len() + " chests, " + loot.len() + " bits of loose loot");
        for (local i = 0; i < count; i++) {
            local e = Pick(pool);
            try { Place(e, cs[0], cs[1], loot); }          // one failed find doesn't stop the others
            catch (ex) { ::TPCommon.placingNow = false; Log("ERROR placing " + e.name + ": " + ex); }
        }
    }
}

//@include tp_config.nut
//@include tp_common.nut
::TPFinds.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPFinds.TAG + "]", ::TPConfig.Root(), "tp_levelfinds.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPFinds.TAG + "]", ::TPFinds, ::TPFinds.SETTINGS, cfg.settings);
    local T = ::TPFinds;
    if ("CFG_ITEMS" in T) foreach (k, c in T.CFG_ITEMS) {   // bad entries are reported and skipped
        if (typeof c != "table") { print("[" + ::TPFinds.TAG + "] settings: items \"" + k + "\" needs { \"weight\": 1, \"min\": 1, \"max\": 1 } - ignored"); continue; }
        if (k.tolower().find("tp_") != 0 && k.len() > 0 && k[0] != '_') {
            local ok = false;
            foreach (n in T.GOODS) if (n.tolower() == k.tolower()) ok = true;
            if (!ok) { print("[" + ::TPFinds.TAG + "] settings: items \"" + k + "\" is neither a tool nor one of the game's shop goods - ignored"); continue; }
        }
        local t = {};
        ::TPConfig.Apply("[" + ::TPFinds.TAG + "] items \"" + k + "\"", t, T.ITEM_SETTINGS, c);
        T.itemSettings[k] <- t;
    }
}

// On the player (set by tp_levelfinds.dml): places the finds when a mission starts (before
// the shop, so they're part of the mission from the beginning).
class TPFindsCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPFinds.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try { ::TPFinds.Run(); } catch (e) { ::TPFinds.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        try { ::TPFinds.Run(); } catch (e) { ::TPFinds.Log("ERROR: " + e); }
    }
}

::TPFinds.Log("Found in the Levels v" + ::TPFinds.VERSION + " loaded");
if (!::TPFinds.ENABLED) ::TPFinds.Log("switched off in the settings file");
