// ---- Taffer's mods: shared helpers (mods-src/_shared/sq/tp_common.nut) -----------------------
// Pasted into each mod's script by mods-src/build.py (//@include tp_common.nut), so every mod
// still works on its own. Each mod's table delegates to it:
//     ::TPDarts.setdelegate(::TPCommon);
// so the mod's Log(), Dbg(), Q(), PutIn(), MissionPos()... come from here and use the mod's own
// TAG and DEBUG. A mod can still define its own version of any of these (its own wins).
// build.py stamps VERSION when it pastes this in; the newest copy loaded replaces older ones.
// A newer copy is written into the table already there (::TPShare), not into a new one, so mods
// that loaded earlier and delegate to it get the new code too.
if (!("TPShare" in getroottable())) ::TPShare <- function(name, t) {
    local rt = getroottable();
    if (name in rt) foreach (k, v in t) rt[name][k] <- v;
    else rt[name] <- t;
};
if (!("TPCommon" in getroottable()) || ::TPCommon.VERSION < __SHARED_VERSION__) ::TPShare("TPCommon", {
    VERSION = __SHARED_VERSION__

    TAG   = "Taffer"      // each mod sets its own (the log prefix)
    DEBUG = false         // each mod sets its own

    MAX_OBJ = 8192        // highest object id the object scans look at

    // Map number -> campaign position (the order the campaign plays them in).
    MISSION_ORDER = [1, 2, 3, 4, 5, 15, 6, 7, 16, 9, 17, 10, 11, 12, 13, 14, 18]

    cache = {}            // shared by every mod: looked-up things, keyed with the map's name

    // ---- Log ---------------------------------------------------------------------------------
    // Lines in darkscript.log start with [TAG]. Log: always written. Dbg: only with debug on, which is
    // the mod's own "debug" setting, or for every mod at once a file called tp_debug.txt in the
    // Saved Games folder (whatever it holds; looked for again at every mission or saved game loaded),
    // or the dev tools' debug. Failures start "ERROR"; mistakes in settings files start "settings:".
    function Log(msg) { print("[" + TAG + "] " + msg); }
    function Dev(key) { return ("TP_DEV" in getroottable()) && (key in ::TP_DEV) && ::TP_DEV[key]; }
    debugAll = null       // tp_debug.txt is there (null: not looked for yet)
    function DebugAll()
    {
        local c = ::TPCommon;
        if (c.debugAll == null) {
            c.debugAll = false;
            try { file("user:tp_debug.txt", "rb").close(); c.debugAll = true; } catch (e) { c.debugAll = false; }   // no file
        }
        return c.debugAll || Dev("debug");
    }
    function DebugOn() { return DEBUG || DebugAll(); }
    function Dbg(msg) { if (DebugOn()) print("[" + TAG + "] " + msg); }
    // A debug line for code the engine runs many times in a row: as a mission or saved game loads,
    // the controllers' constructors run about 94 times within a second. Written once per run of
    // calls: again only after 3 s without one (so once per load).
    // For the work in a controller's constructor (stocking the shop, setting up archetypes): the engine
    // builds every script on the player ~94 times in a row as a mission or saved game loads, about 1 ms
    // apart, and keeps only the last one. True for the first call of such a run; a call in a later
    // second starts a new run (a new mission runs the controllers before the shop and again when play
    // starts). A run that crosses into the next second does the work twice, which is harmless.
    burstAt = {}
    function FirstOfBurst(key)
    {
        local k = TAG + ":" + key, now = time(), seen = ::TPCommon.burstAt, again = (k in seen) && seen[k] == now;
        seen[k] <- now;
        return !again;
    }
    dbgOnceAt = {}
    function DbgOnce(key, msg)
    {
        if (!DebugOn()) return;
        local k = TAG + ":" + key, now = time(), seen = ::TPCommon.dbgOnceAt, quiet = (k in seen) && now - seen[k] <= 3;
        seen[k] <- now;
        if (!quiet) print("[" + TAG + "] " + msg);
    }

    // A failure the code expects and carries on from (a property an object may not have, a call some
    // objects refuse). Nothing is written unless debug is on; then each place reports its first one.
    // where: "file:line" in mods-src, written in by build.py in place of __WHERE__.
    quietSeen = {}
    function Quiet(e, where)
    {
        try {
            if (!DebugOn() || (where in ::TPCommon.quietSeen)) return;
            ::TPCommon.quietSeen[where] <- true;
            local fn = "";
            try { fn = " in " + getstackinfos(2).func; } catch (x) { fn = ""; }   // (2: the function that caught it)
            print("[" + TAG + "] (ignored, shown once) " + where + fn + ": " + e);
        } catch (x) { return; }   // logging must never be what breaks a mod
    }

    // One line when a mission or saved game is loaded, before the mods' own lines about it. Every
    // mod's controller calls it as it starts; the first call of a load writes it.
    lastLoad = null
    function MissionLine()
    {
        try {
            local map = MapName(), now = time(), c = ::TPCommon;
            if (c.lastLoad != null && c.lastLoad.map == map && now - c.lastLoad.t <= 3 && c.lastLoad.t - now <= 3) return;
            c.lastLoad = { map = map, t = now };
            c.debugAll = null;                                    // tp_debug.txt may have been added or removed
            local pos = MissionPos(), d = Q("difficulty", -1);
            local diff = (d >= 0 && d <= 2) ? ", " + ["Normal", "Hard", "Expert"][d] : "";
            print("[Taffer] ---- " + (map != "" ? map : "a mission") + " loaded (campaign mission " + pos + diff + ")"
                + (DebugAll() ? ", debug on for every mod (" + (c.debugAll ? "tp_debug.txt" : "dev tools") + ")" : "") + " ----");
        } catch (e) { return; }   // logging must never be what breaks a mod
    }

    // ---- Quest variables -----------------------------------------------------------------------
    function Q(name, dflt = 0) { return Quest.Exists(name) ? Quest.Get(name) : dflt; }
    function SetMission(name, v)  { Quest.Set(name, v, eQuestDataType.kQuestDataMission); }
    function SetCampaign(name, v) { Quest.Set(name, v, eQuestDataType.kQuestDataCampaign); }

    // ---- Tools left lying in a mission (Found in the Levels) ------------------------------------
    // A placed tool isn't a thrown or fired one: its landing mustn't set it off (a smoke bomb
    // bursting, a flare lighting, a dart counting as spent). Marked with a mission variable per
    // object (kept in saved games) holding its kind, so a later object given the same number
    // isn't taken for it; unmarked once it's picked up. While a find is being made its scripts
    // already start, before it can be marked: placingNow covers that moment.
    placingNow = false
    function PlacedVar(o) { return "tp_placed_" + o.tointeger(); }
    function IsPlaced(o)
    {
        if (::TPCommon.placingNow) return true;
        local kind = -Object.Archetype(o);
        return kind > 0 && Q(PlacedVar(o)) == kind;
    }
    function MarkPlaced(o) { SetMission(PlacedVar(o), -Object.Archetype(o)); }
    // On a Contained message: unmark it once it's really taken, not on the "may it be taken?"
    // query that comes first (if this engine doesn't name those events, any message counts).
    function ContainedMsg(o, msg)
    {
        try { if (msg.event == eContainsEvent.kContainQueryAdd || msg.event == eContainsEvent.kContainQueryCombine) return; } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        Unplace(o);
    }
    // Destroyed without being picked up: drop its mark, so a later object given its number isn't
    // taken for a placed one.
    function Forget(o) { if (Q(PlacedVar(o)) != 0) SetMission(PlacedVar(o), 0); }
    function Unplace(o)
    {
        if (Q(PlacedVar(o)) == 0) return;
        SetMission(PlacedVar(o), 0);
        if (!Object.Exists(o)) return;
        foreach (p in ["CollisionType", "PhysControl"])           // its resting bounce, and the hold that kept it still
            try { Property.Remove(o, p); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
    }

    // ---- Remote views ---------------------------------------------------------------------------
    // A point to look from with Camera.DynamicAttach. Mouse look turns the view only if the object
    // it rides on has a physics model: the engine then turns that object (exe 0x1958F0). With none
    // (a bare Marker) the view stays locked and the mouse turns Garrett instead. So the point gets a
    // small sphere that doesn't fall, collide or move.
    function LookPoint(name, at, heading)
    {
        local o = Object.BeginCreate(Object.Named("Marker"));
        try { Object.SetName(o, name); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        Object.Teleport(o, at, vector(0, 0, heading));
        try {
            Property.Set(o, "PhysType", "Type", 1);                // sphere
            Property.Set(o, "PhysType", "# Submodels", 1);
            Property.Set(o, "PhysDims", "Radius 1", 0.1);
            Property.Set(o, "PhysAttr", "Gravity %", 0.0);
            Property.SetSimple(o, "CollisionType", 0);
        } catch (e) { Log("ERROR: view point without physics (no mouse look): " + e); }
        Object.EndCreate(o);
        try { Physics.ControlCurrentPosition(o); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        return o;
    }
    // The engine doesn't limit how far mouse look tips a look point: keep it within maxPitch degrees
    // of level, with no roll. Call it every tick while looking.
    function LimitPitch(o, maxPitch)
    {
        if (!Object.Exists(o)) return;
        local f = Object.Facing(o), p = f.y > 180 ? f.y - 360 : f.y, b = f.x > 180 ? f.x - 360 : f.x;
        if (p >= -maxPitch && p <= maxPitch && fabs(b) < 1) return;
        p = p > maxPitch ? maxPitch : (p < -maxPitch ? -maxPitch : p);
        Object.Teleport(o, Object.Position(o), vector(0, p, f.z));
        try { Physics.ControlCurrentPosition(o); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
    }

    // ---- Objects and containers ---------------------------------------------------------------
    function Contents(container)
    {
        local out = [];
        if (container == 0) return out;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), container, 0))
            out.append(sLink(l).dest);
        return out;
    }

    function PutIn(obj, container)
    {
        try { Container.Add(obj, container, 0, 0); return; }
        catch (e) { Dbg("Container.Add failed (" + e + "), using Contains link"); }
        Link.Create(LinkTools.LinkKindNamed("Contains"), container, obj);
    }

    // The shop's store (0 if the mission has no shop). Looked up once per mission for all mods.
    function FindStore()
    {
        local s = Object.Named("Store");
        if (s > 0 && Property.Possessed(s, "ItemStore")) return s;
        local key = "store:" + MapName();
        local c = ::TPCommon.cache;
        if (key in c && (c[key] == 0 || (Object.Exists(c[key]) && Property.Possessed(c[key], "ItemStore")))) return c[key];
        local found = 0;
        for (local o = 1; o <= MAX_OBJ; o++)
            if (Object.Exists(o) && Property.Possessed(o, "ItemStore")) { found = o; break; }
        c[key] <- found;
        return found;
    }

    function FindStartPoint()
    {
        foreach (n in ["StartingPoint", "Starting Point", "Start Point", "StartPoint"]) {
            local o = Object.Named(n);
            if (o > 0) return o;
        }
        return 0;
    }

    // ---- Which mission ---------------------------------------------------------------------------
    function MapName()            // e.g. "miss4.mis" ("" if it can't be read)
    {
        try { local s = string(); Version.GetMap(s); return s.tostring().tolower(); }
        catch (e) { Dbg("Version.GetMap failed: " + e); }
        return "";
    }
    function MapNum()             // e.g. 4 (-1 if it isn't a missN map)
    {
        local map = MapName(), i = map.find("miss");
        if (i == null) return -1;
        local j = i + 4, digits = "";
        while (j < map.len() && map[j] >= '0' && map[j] <= '9') { digits += map[j].tochar(); j++; }
        return digits.len() > 0 ? digits.tointeger() : -1;
    }
    function MissionKey()         // e.g. "miss4" ("" if unknown)
    {
        local n = MapNum();
        return n < 0 ? "" : "miss" + n;
    }
    // Campaign position (1 = Training). Fan missions: missions played so far + 1.
    function MissionPos()
    {
        local num = MapNum();
        foreach (idx, n in MISSION_ORDER) if (n == num) return idx + 1;
        return Q("DrSCmMissions", 0) + 1;
    }

    // ---- Text --------------------------------------------------------------------------------------
    // Text for a "@tag: \"...\"" name or description: a double quote would end it early.
    function Quote(text)
    {
        local out = "";
        foreach (ch in text.tostring()) out += (ch == '"') ? "'" : ch.tochar();
        return out;
    }

    // The game's own text from its string tables (objnames, objdescs...); fallback when there's none.
    function GameText(table, key, fallback)
    {
        if (typeof key != "string" || key.len() == 0 || key[0] == '@') return fallback;
        try {
            local s = Data.GetString(table, key, "");
            if (typeof s == "string" && s != "" && s != key) return s;
        } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        return fallback;
    }
    // A shop description without the price at its end ("...  Cost: 25", the game's own and ours).
    function StripCost(text)
    {
        local k = text.find("Cost:");
        return strip((k != null) ? text.slice(0, k) : text);
    }

    // Numbers in descriptions, as words: NumWords(20) = "twenty", TimeWords(60) = "a minute",
    // TimeWords(10) = "ten seconds", Many(5, "blow") = "five blows". Past 99 (or not whole): digits.
    WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
             "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
    TENS  = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
    function NumWords(n)
    {
        if (typeof n == "float" && n != n.tointeger()) return format("%.1f", n);
        n = n.tointeger();
        if (n < 0 || n > 99) return n.tostring();
        if (n < 20) return WORDS[n];
        return TENS[n / 10] + ((n % 10 != 0) ? "-" + WORDS[n % 10] : "");
    }
    function Many(n, noun) { return NumWords(n) + " " + noun + ((n == 1) ? "" : "s"); }
    function TimeWords(sec)
    {
        local whole = !(typeof sec == "float" && sec != sec.tointeger());
        if (whole && sec.tointeger() >= 60 && sec.tointeger() % 60 == 0) {
            local m = sec.tointeger() / 60;
            return (m == 1) ? "a minute" : Many(m, "minute");
        }
        return Many(whole ? sec.tointeger() : sec, "second");
    }
    // A description with its {placeholders} filled in from the tool's TextValues() (e.g.
    // { time = TimeWords(SECONDS) }), so the text follows the settings.
    function Fill(text)
    {
        if (typeof text != "string" || text.find("{") == null || !("TextValues" in this)) return text;
        foreach (k, v in TextValues()) {
            local tag = "{" + k + "}", i;
            while ((i = text.find(tag)) != null) text = text.slice(0, i) + v + text.slice(i + tag.len());
        }
        return text;
    }

    // ---- A tool's shop entry ------------------------------------------------------------------------
    // Name, description (with its price) and price on the tool's archetype: every load, as a saved
    // game restores the archetype as it was when saved.
    function SetShopProps(a)
    {
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(Fill(DESC)) + "  Cost: " + PRICE + "\"");
        Property.SetSimple(a, "SalePrice", PRICE);
    }
    // The regular shop: REGULAR_STACK of the tool from mission REGULAR_FROM on, once per mission
    // (QV_STOCKED). SHOP_NAME names the shop's object, SHOP_NOUN the tool in the log ("sleep darts").
    function StockRegular()
    {
        if (!ENABLED) return;
        DbgOnce("controller", "controller running");
        if (Q(QV_STOCKED) == 1) return;   // already stocked (a save loaded)
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        if (REGULAR_STACK <= 0) { Dbg("shopStack 0: not sold"); return; }
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, SHOP_NAME);
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " " + SHOP_NOUN + " @ " + PRICE + "g");
    }

    // ---- Settings ---------------------------------------------------------------------------------
    // A "blackMarket": { "tier": 1, "min": 1, "max": 2 } setting -> m.tier, m.smin, m.smax (tier 0:
    // never offered; at least one per offer). Bad values are reported (when warn) and skipped.
    function MarketParse(tag, c, m, warn = true)
    {
        tag += " blackMarket";
        if (typeof c != "table") { if (warn) print(tag + " needs { \"tier\": 1, \"min\": 1, \"max\": 2 } - ignored"); return; }
        foreach (k, f in { tier = "tier", min = "smin", max = "smax" }) {
            if (!(k in c)) continue;
            local v = c[k], lo = (k == "tier") ? 0 : 1;
            if (typeof v != "integer" && typeof v != "float") { if (warn) print(tag + " \"" + k + "\" needs a whole number - ignored"); continue; }
            v = v.tointeger();
            if (v < lo) { if (warn) print(tag + " \"" + k + "\" " + v + " is below " + lo + " - ignored"); continue; }
            m[f] = v;
        }
        if (warn) foreach (k, _ in c) if (k != "tier" && k != "min" && k != "max" && k.len() > 0 && k[0] != '_')
            print(tag + ": unknown setting \"" + k + "\" - ignored");
        if (m.smax < m.smin) m.smax = m.smin;
    }
    // A tool's "blackMarket" setting (read into CFG_BM) -> BM_TIER, BM_MIN, BM_MAX.
    function ApplyMarket()
    {
        if (!("CFG_BM" in this)) return;
        local m = { tier = BM_TIER, smin = BM_MIN, smax = BM_MAX };
        MarketParse("[" + TAG + "] settings:", CFG_BM, m);
        BM_TIER = m.tier; BM_MIN = m.smin; BM_MAX = m.smax;
    }

    // ---- Creatures ---------------------------------------------------------------------------------
    // Awake and able to act: not dead, dying or knocked out. (AI_Mode only turns 5 a few seconds
    // after death, so hit points and the knocked-out metaproperty are checked too.)
    function Awake(o)
    {
        if (!Object.Exists(o)) return false;
        local mode = 0;
        try { mode = Property.Get(o, "AI_Mode"); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        if (mode == 5) return false;
        try { if (Property.Possessed(o, "HitPoints") && Property.Get(o, "HitPoints") <= 0) return false; } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        local ko = Object.Named("M-KnockedOut");
        return !(ko != 0 && Object.HasMetaProperty(o, ko));
    }

    // ---- Neutral for a while (Grave Dust, Votive Candle) ---------------------------------------
    // Several tools can make a creature Neutral (the team that fights no one) at once. Each holds it
    // with its own bit; its real team is kept (mission variables tp_team_<id> = team + 1 and
    // tp_teamh_<id> = the holders' bits, both saved with the game) and given back only when the
    // last holder lets go, so no tool ever takes another's Neutral for the creature's own team.
    TEAM_NEUTRAL = 1
    function TeamOf(o) { local t = -1; try { t = Property.Get(o, "AI_Team"); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); } return t; }
    function TeamSet(o, t)
    {
        try { Property.SetLocal(o, "AI_Team", "", t); } catch (e) { try { Property.SetLocal(o, "AI_Team", t); } catch (e2) { ::TPCommon.Quiet(e2, __WHERE__); } }
    }
    function TeamHeld(o, bit = 0)
    {
        local h = Q("tp_teamh_" + o.tointeger());
        return bit == 0 ? h != 0 : (h & bit) != 0;
    }
    function TeamHold(o, bit)
    {
        local id = o.tointeger(), h = Q("tp_teamh_" + id);
        if ((h & bit) != 0) return false;
        if (h == 0) SetMission("tp_team_" + id, TeamOf(o) + 1);
        SetMission("tp_teamh_" + id, h | bit);
        TeamSet(o, TEAM_NEUTRAL);
        return true;
    }
    function TeamRelease(o, bit)
    {
        local id = o.tointeger(), h = Q("tp_teamh_" + id);
        if ((h & bit) == 0) return false;
        h = h & ~bit;
        if (!Object.Exists(o)) { TeamForget(o); return true; }   // gone: nothing to give back
        SetMission("tp_teamh_" + id, h);
        if (h != 0) return true;
        local t = Q("tp_team_" + id) - 1;
        SetMission("tp_team_" + id, 0);
        try { Property.Remove(o, "AI_Team"); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        if (t >= 0 && TeamOf(o) != t) TeamSet(o, t);          // it had a team of its own here
        return true;
    }
    // a held creature is being destroyed: drop its record, so an object given its number later isn't taken for it
    function TeamForget(o)
    {
        local id = o.tointeger();
        if (Q("tp_teamh_" + id) != 0) SetMission("tp_teamh_" + id, 0);
        if (Q("tp_team_" + id) != 0) SetMission("tp_team_" + id, 0);
    }

    // ---- Unseeing for a while (Meat Bait) -----------------------------------------------------------
    // The same idea for a creature's sight: its own AI_Vision is kept (tp_sight_<id> = value + 2, so a
    // missing value is 1) and holders are counted (tp_sighth_<id>); it gets it back when the last lets go.
    function SightHold(o)
    {
        local id = o.tointeger(), n = Q("tp_sighth_" + id);
        if (n == 0) {
            local v = -1;
            try { if (Property.Possessed(o, "AI_Vision")) { v = Property.Get(o, "AI_Vision"); if (typeof v != "integer") v = -1; } } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            SetMission("tp_sight_" + id, v + 2);
            try { Property.SetSimple(o, "AI_Vision", 0); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        }
        SetMission("tp_sighth_" + id, n + 1);
    }
    function SightRelease(o)
    {
        local id = o.tointeger(), n = Q("tp_sighth_" + id);
        if (n <= 0) return;
        if (n > 1 && Object.Exists(o)) { SetMission("tp_sighth_" + id, n - 1); return; }
        local v = Q("tp_sight_" + id) - 2;
        SetMission("tp_sighth_" + id, 0); SetMission("tp_sight_" + id, 0);
        if (!Object.Exists(o)) return;
        try { Property.Remove(o, "AI_Vision"); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        if (v >= 0) try { Property.SetSimple(o, "AI_Vision", v); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }   // it had its own value here
    }

    // ---- Who is to blame ------------------------------------------------------------------------------
    // The object behind a culprit: an arrow or a cloud is followed back along the game's CulpableFor links
    // (shooter -> shot; the co-op mod links the partner's relayed shots to their avatar).
    function Blame(o)
    {
        local k = 0;
        try { k = LinkTools.LinkKindNamed("CulpableFor"); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        for (local i = 0; i < 4 && o != 0 && k != 0; i++) {
            local l = 0;
            try { l = Link.GetOne(k, 0, o); } catch (e) { l = 0; }
            if (l == 0) break;
            o = sLink(l).source;
        }
        return o;
    }

    // Objects of one kind, found by a single scan of the mission that every mod shares: "AI" lists
    // everything with an AI (people, beasts, cameras...), any other name the descendants of that
    // archetype. Scanned again once the list is maxAge seconds of game time old (creatures come
    // and go: spawns, co-op avatars) or after loading an earlier save. Check Object.Exists on use.
    function Objects(kind, maxAge = 30.0)
    {
        local key = "objs:" + kind + ":" + MapName(), c = ::TPCommon.cache, now = Engine.SimTime();
        if (key in c) {
            local e = c[key];
            if (now >= e.t && now - e.t <= maxAge * 1000) return e.list;
        }
        local list = [], arch = (kind == "AI") ? 0 : Object.Named(kind);
        if (kind == "AI" || arch != 0)
            for (local o = 1; o <= MAX_OBJ; o++) {
                if (!Object.Exists(o)) continue;
                if (arch == 0 ? Property.Possessed(o, "AI") : Object.InheritsFrom(o, arch)) list.append(o);
            }
        c[key] <- { t = now, list = list };
        return list;
    }

    // ---- The HUD row ------------------------------------------------------------------------------
    // Status icons (the Slow-Fall feather, Invisibility eye, Grave Dust skull, Blessed Oil flask...)
    // share one row right of the light gem, in the order they came up: the first next to the gem,
    // each new one after the last. A mod calls this every frame it draws its icon, with the room the
    // icon takes (its size, plus any text beside it), and gets back the icon's left edge in canvas
    // units right of the screen's centre. An icon that stops being drawn drops out of the row and
    // the ones after it move up. The row itself (::TPHudRow) is kept apart from this table so a
    // newer copy of the shared code doesn't empty it.
    HUD_ROW_START = 39    // left edge of the first icon (canvas units right of the centre)
    HUD_ROW_GAP   = 8     // space between icons

    function HudRowX(id, width)
    {
        local rt = getroottable();
        if (!("TPHudRow" in rt)) rt.TPHudRow <- [];
        local row = ::TPHudRow, now = Engine.SimTime(), mine = -1;
        // Drop icons not drawn for a quarter of a second, and all of them after an earlier save is
        // loaded (game time went back): those still showing come back in the next frame.
        for (local i = row.len() - 1; i >= 0; i--) {
            local e = row[i];
            if (e.id == id) mine = i;
            else if (now - e.seen > 250 || now < e.seen) { row.remove(i); if (mine > i) mine--; }
        }
        if (mine < 0) { row.append({ id = id, w = width, seen = now }); mine = row.len() - 1; }
        else { row[mine].w = width; row[mine].seen = now; }
        local x = ::TPCommon.HUD_ROW_START;
        for (local i = 0; i < mine; i++) x += row[i].w + ::TPCommon.HUD_ROW_GAP;
        return x;
    }

    // Draws a status icon's overlay layer, every frame from the mod's DrawTOverlay: on = in the row,
    // at this alpha; off = drawn invisibly, out of the row. Once made, an icon's layer is kept until
    // the scripts end: destroying a layer during play can blank another mod's icon (verified:
    // destroying layer 1 hid layer 0), and a layer left undrawn for a while comes back once at
    // full size.
    function HudIconDraw(layer, id, size, up, alpha, on)
    {
        local cw = 853, ch = 480;
        try { local w = int_ref(), h = int_ref(); Engine.GetCanvasSize(w, h); cw = w.tointeger(); ch = h.tointeger(); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        local s = size.tointeger();
        DarkOverlay.UpdateTOverlaySize(layer, s, s);
        DarkOverlay.UpdateTOverlayPosition(layer, (cw / 2 + (on ? HudRowX(id, s) : 0)).tointeger(), (ch - up - s / 2).tointeger());
        DarkOverlay.UpdateTOverlayAlpha(layer, on ? alpha : 0);
        DarkOverlay.DrawTOverlayItem(layer);
    }

    // ---- The family's lists -------------------------------------------------------------------------
    // A tool tells the other mods about itself (each reads its list only if it's installed):
    //   carry: Persistent Equipment carries at most this many to the next mission. Listed even when
    //          the tool is switched off, so its count is kept for when it's back on.
    //   find:  [weight, min, max] for Found in the Levels (weight: how often, against other tools).
    //   wheel: its Weapon Wheel+ entry (key, angle or wheel/after...); arch, label and desc default
    //          to the tool's ARCH, NAME and DESC.
    //   more:  optional { canOffer = function, canFind = function } extra conditions.
    // ---- tp_tools.json: settings for many Taffer's Tools at once ----------------------------------
    // "allTools" applies to every tool, "tools" to one tool by its archetype name (TP_SleepDart...),
    // and wins over allTools. Both win over the tool's own settings file. The mod's copy is empty,
    // so only what a player puts in Saved Games/tp_tools.json changes anything.
    TOOLS_FILE = "tp_tools.json"
    TOOLS_FILE_SETTINGS = { enabled = ["ENABLED", "bool"], shopFrom = ["REGULAR_FROM", "mission"],
                            shopStack = ["REGULAR_STACK", "int", 0, 99], price = ["PRICE", "int", 0, 100000],
                            priceScale = ["PRICE_SCALE", "int", 1, 1000], blackMarket = ["CFG_BM", "table"] }

    // { allTools = {...}, tools = {...} }, each a table (empty when missing or the wrong kind).
    // root: where the Taffer's Tools scripts are (their .kpf). Worked out from a tools script, never
    // from here: this shared code may be the copy in another pack's .kpf.
    function ToolsFile(root)
    {
        local cfg = ::TPConfig.Load("[" + TAG + "]", root, TOOLS_FILE, true);
        local s = ("settings" in cfg && typeof cfg.settings == "table") ? cfg.settings : {};
        local out = { allTools = {}, tools = {} };
        foreach (k, _ in out) if (k in s && typeof s[k] == "table") out[k] = s[k];
        return out;
    }

    // Called on a tool's table at the start of RegisterTool (its own settings are read by then).
    // Names and settings it doesn't know are skipped here; Found in the Levels reports them once.
    function ToolPackApply(root)
    {
        local f = ToolsFile(root), over = {};
        foreach (k, v in f.allTools) if (k in TOOLS_FILE_SETTINGS) over[k] <- v;
        foreach (name, t in f.tools)
            if (typeof name == "string" && name.tolower() == ARCH.tolower() && typeof t == "table")
                foreach (k, v in t) if (k in TOOLS_FILE_SETTINGS) over[k] <- v;
        if (over.len() == 0) return;
        if (!("REGULAR_STACK" in this) && ("shopStack" in over)) delete over.shopStack;    // (one of a kind: the Glass Eye)
        local wasOn = ENABLED, wasFrom = REGULAR_FROM, wasPrice = PRICE;
        ::TPConfig.Apply("[" + TAG + "] " + TOOLS_FILE, this, TOOLS_FILE_SETTINGS, over);
        if ("blackMarket" in over) ApplyMarket();
        if ("PRICE_SCALE" in this) {                                    // percent of the price, rounded
            PRICE = (PRICE * PRICE_SCALE + 50) / 100;
            if (PRICE < 1) PRICE = 1;
        }
        local what = "";
        if (ENABLED != wasOn) what += ENABLED ? " switched on" : " switched off";
        if (REGULAR_FROM != wasFrom)
            what += (REGULAR_FROM > MISSION_ORDER.len()) ? " never sold in the regular shop"
                                                         : " sold from mission " + REGULAR_FROM;
        if (PRICE != wasPrice) what += " price " + PRICE;
        if (what != "") Log(TOOLS_FILE + ":" + what);
    }

    // Problems in tp_tools.json that no single tool reports: names that aren't tools, unknown
    // settings. Needs every tool registered (call it once the mission has started), and the root
    // of a Taffer's Tools script (::TPConfig.Root() called from one).
    function ToolsFileProblems(root)
    {
        local f = ToolsFile(root), out = [];
        local known = ("TPItemRegistry" in getroottable()) ? ::TPItemRegistry : {};
        foreach (k, _ in f.allTools)
            if (!(k in TOOLS_FILE_SETTINGS) && k.len() > 0 && k[0] != '_') out.append("allTools: unknown setting \"" + k + "\"");
        foreach (name, t in f.tools) {
            if (name.len() > 0 && name[0] == '_') continue;
            local found = false;
            foreach (a, _ in known) if (a.tolower() == name.tolower()) found = true;
            if (!found) out.append("no tool called \"" + name + "\" (names are like TP_SleepDart)");
            if (typeof t != "table") { out.append("\"" + name + "\" needs { \"enabled\": false } or the like"); continue; }
            foreach (k, _ in t)
                if (!(k in TOOLS_FILE_SETTINGS) && k.len() > 0 && k[0] != '_') out.append(name + ": unknown setting \"" + k + "\"");
        }
        return out;
    }

    // The Black Market offer comes from the tool's BM_TIER, BM_MIN, BM_MAX, PRICE and REGULAR_FROM.
    // Called on the tool's table (::TPDarts.RegisterTool(...)), after its settings are read.
    // A setting the settings files changed from the script's default (::TPConfig.Apply notes them).
    function Changed(field) { return ("CHANGED" in this) && (field in CHANGED); }

    function RegisterTool(carry, find, wheel, more = null)
    {
        local src = getstackinfos(2).src, k = src.find("sq_scripts");   // the tool's own script
        ToolPackApply((k != null) ? src.slice(0, k) : "");
        local rt = getroottable();
        foreach (r in ["TPMarketRegistry", "TPItemRegistry", "TPFindRegistry", "TPWheelRegistry"])
            if (!(r in rt)) rt[r] <- {};
        ::TPItemRegistry[ARCH] <- { arch = ARCH, enabled = ENABLED, carry = carry };
        if (!ENABLED) return;
        local m = { arch = ARCH, tier = BM_TIER, smin = BM_MIN, smax = BM_MAX, price = PRICE,
                    name = NAME, desc = Fill(DESC), regularFrom = REGULAR_FROM };
        local f = { arch = ARCH, name = NAME, weight = find[0], smin = find[1], smax = find[2] };
        if (more != null && ("canOffer" in more)) m.canOffer <- more.canOffer;
        if (more != null && ("canFind" in more)) f.canFind <- more.canFind;
        if (BM_TIER > 0) ::TPMarketRegistry[ARCH] <- m;               // (tier 0: never offered)
        else if (ARCH in ::TPMarketRegistry) delete ::TPMarketRegistry[ARCH];
        ::TPFindRegistry[ARCH] <- f;
        local w = clone wheel;
        if (!("arch" in w)) w.arch <- ARCH;
        if (!("label" in w)) w.label <- NAME;
        // the wheel's own shorter text, unless the player wrote a description of their own
        if (!("desc" in w) || Changed("DESC")) w.desc <- DESC;
        w.desc = Fill(w.desc);
        ::TPWheelRegistry[w.key] <- w;
    }
});

// Base of the scripts on the tools themselves (class TPSleepDartScript extends ::TPItemScript).
// One left lying in a mission by Found in the Levels counts as "placed" until it's picked up
// (see IsPlaced above).
if (!("TPItemScriptVersion" in getroottable()) || ::TPItemScriptVersion < __SHARED_VERSION__) {
    ::TPItemScriptVersion <- __SHARED_VERSION__;
    ::TPItemScript <- class extends SqRootScript
    {
        function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }
        function InInventory() { return Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, self); }
        // collision messages (OnPhysCollision): on in OnBeginScript, off in OnEndScript
        function HearCollisions(on)
        {
            try {
                if (on) Physics.SubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg);
                else Physics.UnsubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg);
            } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        }
        function OnContained() { ::TPCommon.ContainedMsg(self, message()); }   // picked up: no longer a placed one
        function OnDestroy() { ::TPCommon.Forget(self); }                     // gone without being picked up
        function OnCombine() { try { ::TPCommon.Unplace(message().combiner); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); } }   // a found one added to this stack
    };
}
