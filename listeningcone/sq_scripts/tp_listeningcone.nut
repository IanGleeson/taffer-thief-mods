// ============================================================================
//  Listening Cone  v1.1.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A brass ear-trumpet. Put it to a wall or door and hold the item key (right
//  mouse button by default): after a moment you can tell where the guards
//  beyond are - a small marker shows each creature in earshot, through the
//  wall, coloured by how alert it is. The markers stay while you keep still and
//  listen, and fade a few seconds after you stop. Moving ends it.
//  Bought for each mission, like other equipment. OFF BY DEFAULT (it lets you
//  hear through walls): switch it on in its settings file.
//
//  Sold in the regular shop from Cragscleft Prison. With the Black Market mod
//  it can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPCone <- {

    VERSION = "1.1.2"
    TAG     = "ListeningCone"   // log prefix
    ENABLED = false           // OFF unless switched on in the settings file (it lets you hear through walls)

    // ---- settings file (config/tp_listeningcone.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        reach          = ["REACH", "num", 0.5, 10]
        hearing        = ["RANGE", "num", 5, 300]
        settle         = ["SETTLE", "num", 0, 10]
        linger         = ["LINGER", "num", 0, 60]
        moveLimit      = ["MOVE_LIMIT", "num", 0.05, 10]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE        = 300
    REGULAR_FROM = 3         // campaign position: Cragscleft Prison
    REACH        = 3.0       // ft: a wall or door must be this close in front of you
    RANGE        = 45.0      // ft: creatures this close are heard
    SETTLE       = 0.8       // seconds of listening before you can tell where they are
    LINGER       = 3.0       // seconds the markers stay after you stop listening
    MOVE_LIMIT   = 0.4       // ft you can drift before listening stops
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 1   // Black Market offer: tier, cones per offer
    DEBUG        = false

    ARCH  = "TP_ListenCone"
    MODEL = "tpcone"          // obj/tpcone.bin (+ obj/txt16/TPcone.png)
    NAME  = "Listening Cone"
    DESC  = "A brass ear-trumpet. Put it to a wall or door and hold the item key to hear who is on the other side, and where. Keep still while you listen."
    SOURCE = "cone"           // our marks in ::TPMarks
    TICK  = 0.2

    QV_STOCKED = "tp_cone_stocked"   // mission: regular shop stocked

    configured = false
    player = 0
    listening = null          // { cone, from (player pos), t0 (ms), held, ais }

    // ---- Utilities (the shared ones are in tp_common.nut) ----
    function Contents(container)
    {
        local out = [];
        if (container == 0) return out;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), container, 0)) out.append(sLink(l).dest);
        return out;
    }

    // ---- Archetype setup (the archetype itself is created by tp_listeningcone.dml)
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        // (all of this every load too: a save made with an older version restores old values)
        // picked up in the world; "use" in the inventory runs our script (begin + end)
        try { Property.Set(a, "FrobInfo", "World Action", 1); } catch (e) { Dbg("FrobInfo world: " + e); }
        try { Property.Set(a, "FrobInfo", "Inv Action", 2); } catch (e) { Dbg("FrobInfo inv: " + e); }
        Property.SetSimple(a, "CombineType", "TPListenCone");
        Property.SetSimple(a, "SalePrice", PRICE);
        configured = true;
        Dbg("archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    function StockRegular()
    {
        if (!ENABLED) return;
        if (Q(QV_STOCKED) == 1 || Object.Named("TP_Cone_Shop") > 0) return;
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Cone_Shop");
        PutIn(o, store);
        Log("Shop stocked: listening cone @ " + PRICE + "g");
    }

    // ---- Listening -------------------------------------------------------------
    // Something solid (wall or door) right in front of the view?
    function Against()
    {
        local cp = Camera.GetPosition(), f = Camera.GetFacing();
        local h = f.z * PI / 180.0, p = f.y * PI / 180.0;
        local dir = vector(cos(p) * cos(h), cos(p) * sin(h), -sin(p));
        local to = vector(cp.x + dir.x * REACH, cp.y + dir.y * REACH, cp.z + dir.z * REACH);
        local hit = vector();
        try {
            local obj = object();
            local r = Engine.ObjRaycast(cp, to, hit, obj, 0, 0, player, 0);
            if (r > 0) return true;
        } catch (e) { Dbg("ObjRaycast: " + e); }
        try { if (Engine.PortalRaycast(cp, to, hit)) return true; } catch (e) {}
        return false;
    }

    function Start(cone)
    {
        if (listening != null) {
            if (listening.toggle) { listening.held = false; Dbg("click: stop listening"); }   // second click
            return;
        }
        if (!Against()) {
            DarkUI.TextMessage("Put the cone to a wall or door to listen.", 0, 2500);
            return;
        }
        local ais = [];
        local pp = Object.Position(player);
        for (local o = 1; o <= MAX_OBJ; o++) {
            if (o == player || !Object.Exists(o) || !Property.Possessed(o, "AI")) continue;
            ais.append(o);
        }
        listening = { cone = cone, from = pp, t0 = Engine.SimTime(), held = true, ais = ais, heard = 0, toggle = false };
        Dbg("listening (" + ais.len() + " creatures in the mission)");
    }
    // The item key let go. A quick click (rather than a hold) switches to listening until you
    // move or click again.
    function Release()
    {
        if (listening == null || listening.toggle) return;
        if (Engine.SimTime() - listening.t0 < 350) { listening.toggle = true; Dbg("click: listening until you move or click again"); }
        else listening.held = false;
    }

    // every TICK while listening; false = done
    function Tick()
    {
        if (listening == null) return false;
        local L = listening;
        local pp = Object.Position(player);
        local dx = pp.x - L.from.x, dy = pp.y - L.from.y, dz = pp.z - L.from.z;
        if (!L.held || dx * dx + dy * dy + dz * dz > MOVE_LIMIT * MOVE_LIMIT) {
            Dbg("stopped listening (" + (L.held ? "moved" : "released") + "), heard " + L.heard);
            listening = null;
            return false;
        }
        if (Engine.SimTime() - L.t0 < SETTLE * 1000) return true;
        local n = 0;
        foreach (ai in L.ais) {
            if (!Object.Exists(ai)) continue;
            local mode = 0;
            try { mode = Property.Get(ai, "AI_Mode"); } catch (e) {}
            if (mode == 5) continue;                       // dead or out cold: nothing to hear
            local p = Object.Position(ai), ex = p.x - pp.x, ey = p.y - pp.y, ez = p.z - pp.z;
            if (ex * ex + ey * ey + ez * ez > RANGE * RANGE) continue;
            ::TPMarks.Set(SOURCE, ai, LINGER + TICK * 2);
            n++;
        }
        if (n != L.heard) Dbg("hearing " + n + " creature(s)");
        L.heard = n;
        return true;
    }
}

//@include tp_config.nut
//@include tp_common.nut
::TPCone.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
//@include tp_marks.nut
{
    local cfg = ::TPConfig.Load("[ListeningCone]", ::TPConfig.Root(), "tp_listeningcone.json");
    if ("settings" in cfg) ::TPConfig.Apply("[ListeningCone]", ::TPCone, ::TPCone.SETTINGS, cfg.settings);
    local T = ::TPCone;
    T.ApplyMarket();
}

// Offer it on the Black Market too (only before the regular shop sells it).
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};
if (::TPCone.ENABLED) ::TPMarketRegistry[::TPCone.ARCH] <- {
    arch = ::TPCone.ARCH, tier = ::TPCone.BM_TIER, smin = ::TPCone.BM_MIN, smax = ::TPCone.BM_MAX, price = ::TPCone.PRICE,
    name = ::TPCone.NAME, desc = ::TPCone.DESC, regularFrom = ::TPCone.REGULAR_FROM
};

// Carried to the next mission by Persistent Equipment (Taffer's Economy): not carried over (a one-time buy otherwise).
// Registered even when switched off, so its count is kept for when it's back on.
if (!("TPItemRegistry" in getroottable())) ::TPItemRegistry <- {};
::TPItemRegistry[::TPCone.ARCH] <- { arch = ::TPCone.ARCH, enabled = ::TPCone.ENABLED, carry = 0 };

// Found in the levels (Taffer's Tools "Found in the Levels" part): now and then one turns up in a
// chest or beside loot. weight = how often, compared with the other tools; smin/smax = how many.
if (!("TPFindRegistry" in getroottable())) ::TPFindRegistry <- {};
if (::TPCone.ENABLED) ::TPFindRegistry[::TPCone.ARCH] <- { arch = ::TPCone.ARCH, name = ::TPCone.NAME, weight = 1, smin = 1, smax = 1 };

// Weapon Wheel+ (optional): on the tools wheel.
if (!("TPWheelRegistry" in getroottable())) ::TPWheelRegistry <- {};
if (::TPCone.ENABLED) ::TPWheelRegistry["tp_listencone"] <- {
    wheel = "tools", after = "compass", key = "tp_listencone", arch = ::TPCone.ARCH,
    label = ::TPCone.NAME, desc = ::TPCone.DESC
};

// On the cone (set by tp_listeningcone.dml): the item key pressed / released.
class TPListenConeScript extends SqRootScript
{
    function OnContained() { ::TPCone.ContainedMsg(self, message()); }   // a found one picked up
    function OnDestroy() { ::TPCone.Forget(self); }   // gone without being picked up
    function OnCombine() { try { ::TPCone.Unplace(message().combiner); } catch (e) {} }   // a found one added to this stack
    function OnFrobInvBegin()
    {
        try { ::TPCone.Start(self); } catch (e) { ::TPCone.Log("ERROR: " + e); }
        if (::TPCone.listening != null) {
            local g = (IsDataSet("gen") ? GetData("gen") : 0) + 1;
            SetData("gen", g);
            SetOneShotTimer("TPConeTick", ::TPCone.TICK, g);
        }
    }
    function OnFrobInvEnd() { ::TPCone.Release(); }
    function OnTimer()
    {
        if (message().name != "TPConeTick" || message().data != GetData("gen")) return;
        local more = false;
        try { more = ::TPCone.Tick(); } catch (e) { ::TPCone.Log("ERROR: " + e); }
        if (more) SetOneShotTimer("TPConeTick", ::TPCone.TICK, message().data);
    }
}

// On the player (set by tp_listeningcone.dml via metaproperty TP_ConeMP).
class TPConeCtl extends SqRootScript
{
    constructor()
    {
        try {
            ::TPCone.player = self;
            if (!::TPCone.EnsureArchetype()) ::TPCone.Log("ERROR: archetype " + ::TPCone.ARCH + " missing - is tp_listeningcone.dml loaded?");
            ::TPCone.StockRegular();
        } catch (e) { ::TPCone.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCone.player = self;
        ::TPCone.listening = null;
    }
}

try { ::TPCone.EnsureArchetype(); } catch (e) {}
::TPCone.Log("Listening Cone v" + ::TPCone.VERSION + " loaded");
if (!::TPCone.ENABLED) ::TPCone.Log("switched off in the settings file");
