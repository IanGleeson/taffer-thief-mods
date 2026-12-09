// ---- Taffer's mods: shared helpers (mods-src/_shared/sq/tp_common.nut) -----------------------
// Pasted into each mod's script by mods-src/build.py (//@include tp_common.nut), so every mod
// still works on its own. Each mod's table delegates to it:
//     ::TPDarts.setdelegate(::TPCommon);
// so the mod's Log(), Dbg(), Q(), PutIn(), MissionPos()... come from here and use the mod's own
// TAG and DEBUG. A mod can still define its own version of any of these (its own wins).
// build.py stamps VERSION when it pastes this in; the newest copy loaded replaces older ones.
if (!("TPCommon" in getroottable()) || ::TPCommon.VERSION < __SHARED_VERSION__) ::TPCommon <- {
    VERSION = __SHARED_VERSION__

    TAG   = "Taffer"      // each mod sets its own (the log prefix)
    DEBUG = false         // each mod sets its own

    MAX_OBJ = 8192        // highest object id the object scans look at

    // Map number -> campaign position (the order the campaign plays them in).
    MISSION_ORDER = [1, 2, 3, 4, 5, 15, 6, 7, 16, 9, 17, 10, 11, 12, 13, 14, 18]

    cache = {}            // shared by every mod: looked-up things, keyed with the map's name

    // ---- Log ---------------------------------------------------------------------------------
    function Log(msg) { print("[" + TAG + "] " + msg); }
    function Dev(key) { return ("TP_DEV" in getroottable()) && (key in ::TP_DEV) && ::TP_DEV[key]; }
    function Dbg(msg) { if (DEBUG || Dev("debug")) print("[" + TAG + "] " + msg); }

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
        try { if (msg.event == eContainsEvent.kContainQueryAdd || msg.event == eContainsEvent.kContainQueryCombine) return; } catch (e) {}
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
            try { Property.Remove(o, p); } catch (e) {}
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

    // ---- Settings ---------------------------------------------------------------------------------
    // A tool's "blackMarket": { "tier": 1, "min": 1, "max": 2 } setting (read into CFG_BM) ->
    // BM_TIER, BM_MIN, BM_MAX. Bad values are reported and skipped.
    function ApplyMarket()
    {
        if (!("CFG_BM" in this)) return;
        local c = CFG_BM, tag = "[" + TAG + "] settings: blackMarket";
        if (typeof c != "table") { print(tag + " needs { \"tier\": 1, \"min\": 1, \"max\": 2 } - ignored"); return; }
        foreach (k, f in { tier = "BM_TIER", min = "BM_MIN", max = "BM_MAX" }) {
            if (!(k in c)) continue;
            local v = c[k];
            if (typeof v != "integer" && typeof v != "float") { print(tag + " \"" + k + "\" needs a whole number - ignored"); continue; }
            v = v.tointeger();
            local lo = 1;                                  // tier 1+, and at least one per offer
            if (v < lo) { print(tag + " \"" + k + "\" " + v + " is below " + lo + " - ignored"); continue; }
            this[f] = v;
        }
        if (BM_MAX < BM_MIN) BM_MAX = BM_MIN;
    }
};
