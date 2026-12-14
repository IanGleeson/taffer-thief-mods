// ============================================================================
//  Votive Candle  v1.0.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A short church candle in a brass cup, blessed for a vigil. Use it to set it
//  down lit on the floor in front of you. For a minute the undead keep away
//  from it: one that comes within a few feet burns, as in a flare's light,
//  and turns and walks off until it's clear. It holds a doorway or a corridor,
//  but its small light shows you to anyone else nearby.
//
//  How: the lit candle is the game's candle flame on our own model, with a
//  small warm light. Every half second it lists the undead near it: each one
//  inside takes a little of the damage a flare's light does (the game's
//  bright-light stimulus, which also makes them smoke) and is made Neutral
//  (the shared TeamHold) and sent to a spot further off; it gets its own team
//  back once it's clear of the candle, or when the candle goes out.
//
//  Co-op (Taffer's Co-op): a candle set down is lit on the other player's game
//  too, at the same spot. Only the host's game keeps the undead away (its
//  undead are the real ones); the other copy is only the candle and its light.
//
//  Sold in the regular shop from Cragscleft, the first mission with undead.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPVotive <- {

    VERSION = "1.0.2"
    TAG     = "VotiveCandle"   // log prefix
    ENABLED = true       // false: this part is switched off (settings file)

    // ---- settings file (config/tp_votive.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        seconds        = ["SECONDS", "num", 1, 3600]
        wardRadius     = ["RADIUS", "num", 1, 60]
        burnPerSecond  = ["BURN", "num", 0, 50]
        turnBack       = ["TURN_BACK", "bool"]
        light          = ["LIGHT", "int", 0, 2000]
        lightRadius    = ["LIGHT_RAD", "num", 1, 60]
        lightHue       = ["HUE", "num", 0, 1]
        lightSaturation = ["SAT", "num", 0, 1]
        lightSound     = ["LIGHT_SOUND", "text"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 200
    REGULAR_FROM  = 3        // campaign position: Cragscleft
    REGULAR_STACK = 2
    SECONDS       = 60.0     // how long it burns
    RADIUS        = 8.0      // ft (across the floor): undead this close burn and turn back
    BURN          = 2.0      // hit points a second an undead inside loses
    TURN_BACK     = true     // false: they only burn (and may still come at you)
    LIGHT         = 500      // its light (SelfLit): the Flare Arrow's is 800 (a hand flare needs 500 to show)
    LIGHT_RAD     = 9.0      // ft
    HUE           = 0.12     // candle-warm yellow (0 red, 0.08 orange, 0.33 green in this renderer)
    SAT           = 0.6
    LIGHT_SOUND   = "garfire_sm"   // game sound as it's lit ("" = none)
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, candles per offer
    DEBUG         = false

    ARCH      = "TP_Votive"         // the candle you carry
    LIT_ARCH  = "TP_VotiveLit"      // the one burning on the floor
    MODEL     = "tpvotive"          // obj/tpvotive.bin (+ obj/txt16/TPvotive.png)
    FLAME     = "CandleFlameSmall"  // the game's candle flame
    WICK      = 0.43                // ft above the candle's base: where the flame sits
    NAME      = "Votive Candle"
    DESC      = "A short church candle in a brass cup, blessed for a vigil. Use it to set it down lit in front of you. For {time} the undead keep away from it, and one that comes close burns and turns back. Its light can show you to anyone else nearby."
    // the description's {time}, from the settings (Fill in tp_common.nut)
    function TextValues() { return { time = TimeWords(SECONDS) }; }

    QV_STOCKED = "tp_votive_stocked"   // mission: regular shop stocked
    SHOP_NAME  = "TP_Votive_Shop"   // the regular shop's object
    SHOP_NOUN  = "votive candles"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    TEAM_BIT   = 2                     // its bit in the shared TeamHold (Grave Dust's is 1); several candles
                                       // share it, counted per undead (mission variable tp_vth_<id>)
    TICK       = 0.5
    CLEAR      = 3.0         // ft beyond the ward an undead must be to get its team back
    AWAY       = 10.0        // ft beyond the ward the turned-back undead are sent

    player = 0

    // ---- Archetype setup (the archetypes themselves are created by tp_votive.dml) --
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH), lit = Object.Named(LIT_ARCH);
        if (a == 0 || lit == 0) return false;
        foreach (o in [a, lit]) Property.SetSimple(o, "ModelName", MODEL);
        SetShopProps(a);                   // name, description (with its price) and price
        Property.SetSimple(lit, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "CombineType", "TPVotive");
        try { Property.Set(a, "FrobInfo", "World Action", 1); } catch (e) { Dbg("FrobInfo world: " + e); }
        try { Property.Set(a, "FrobInfo", "Inv Action", 2); } catch (e) { Dbg("FrobInfo inv: " + e); }
        try { Property.Set(lit, "FrobInfo", "World Action", 0); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }   // a lit one stays where it is
        DbgOnce("archetype", "archetypes " + ARCH + " [" + a + "], " + LIT_ARCH + " [" + lit + "] configured");
        return true;
    }

    function Say(text) { try { DarkUI.TextMessage(text, 0, 3000); } catch (e) { Dbg("message: " + e); } }

    // ---- Setting it down ------------------------------------------------------------------
    // A spot on the floor straight ahead, 2.5 ft (or nearer) with nothing in the way; null if none.
    function Spot(p)
    {
        local cp = Camera.GetPosition(), h = Camera.GetFacing().z * PI / 180.0;
        foreach (d in [2.5, 1.8, 1.2]) {
            local x = cp.x + cos(h) * d, y = cp.y + sin(h) * d, hit = vector();
            local blocked = false;
            try { blocked = Engine.PortalRaycast(cp, vector(x, y, cp.z), hit); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
            if (blocked) continue;                                      // a wall
            local floor = false;
            try { floor = Engine.PortalRaycast(vector(x, y, cp.z), vector(x, y, cp.z - 8.0), hit); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
            if (floor) return vector(x, y, hit.z);
        }
        return null;
    }

    function Light(c, heading = null)
    {
        local lit = Object.BeginCreate(Object.Named(LIT_ARCH));
        Object.Teleport(lit, c, vector(0, 0, heading == null ? Camera.GetFacing().z : heading));
        Object.EndCreate(lit);
        try {
            Property.Add(lit, "SelfLit"); Property.SetSimple(lit, "SelfLit", LIGHT);
            Property.Add(lit, "SelfLitRad"); Property.SetSimple(lit, "SelfLitRad", LIGHT_RAD.tofloat());
            Property.Add(lit, "LightColor"); Property.Set(lit, "LightColor", "hue", HUE.tofloat()); Property.Set(lit, "LightColor", "saturation", SAT.tofloat());
        } catch (e) { Dbg("light: " + e); }
        Flame(lit);
        return lit;
    }
    // The game's candle flame, riding the wick (a detail attachment: it goes with the candle).
    function Flame(lit)
    {
        local fa = Object.Named(FLAME);
        if (fa == 0) { Log("no " + FLAME + " archetype"); return 0; }
        local f = Object.BeginCreate(fa);
        Object.Teleport(f, Object.Position(lit) + vector(0, 0, WICK), vector(0, 0, 0));
        Object.EndCreate(f);
        try {
            local l = Link.Create(LinkTools.LinkKindNamed("DetailAttachement"), f, lit);
            LinkTools.LinkSetData(l, "Type", 0);
            LinkTools.LinkSetData(l, "rel pos", vector(0, 0, WICK));
        } catch (e) { Dbg("flame attach: " + e); }
        return f;
    }
    function Snuff(lit)
    {
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("DetailAttachement"), 0, lit)) {
            local f = sLink(l).source;
            if (Object.Exists(f)) Object.Destroy(f);
        }
    }

    // ---- The ward ---------------------------------------------------------------------------
    // Holding an undead Neutral: candles count their holds (two candles, or a candle and the other
    // player's copy of one, can hold the same undead); its team comes back when the last lets go.
    function Hold(o)
    {
        local id = o.tointeger(), n = Q("tp_vth_" + id);
        if (n == 0 && TeamHold(o, TEAM_BIT)) try { AI.ClearAlertness(o); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
        SetMission("tp_vth_" + id, n + 1);
    }
    function Release(id)
    {
        local n = Q("tp_vth_" + id);
        if (n > 1) { SetMission("tp_vth_" + id, n - 1); return; }
        SetMission("tp_vth_" + id, 0);
        TeamRelease(id, TEAM_BIT);
    }
    function Inside(lit, o, r)
    {
        local p = Object.Position(lit), q = Object.Position(o);
        local dx = q.x - p.x, dy = q.y - p.y, dz = q.z - p.z;
        if (dx * dx + dy * dy > r * r || fabs(dz) > 7.0) return false;
        local hit = vector(), blocked = false;
        try { blocked = Engine.PortalRaycast(p + vector(0, 0, WICK + 0.3), vector(q.x, q.y, q.z + 1.0), hit); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
        return !blocked;                    // not through a wall
    }
    // A spot further off, the way the undead already is from the candle.
    function AwaySpot(lit, o)
    {
        local p = Object.Position(lit), q = Object.Position(o);
        local dx = q.x - p.x, dy = q.y - p.y, d = sqrt(dx * dx + dy * dy);
        if (d < 0.5) { dx = 1.0; dy = 0.0; d = 1.0; }
        local r = RADIUS + AWAY;
        return vector(p.x + dx / d * r, p.y + dy / d * r, q.z);
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPVotive.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPVotive.TAG + "]", ::TPConfig.Root(), "tp_votive.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPVotive.TAG + "]", ::TPVotive, ::TPVotive.SETTINGS, cfg.settings);
    ::TPVotive.ApplyMarket();
}

// The family's lists: Black Market offers, Persistent Equipment (carries 2), Found in the Levels
// (weight 1, one at a time), and Weapon Wheel+'s tools wheel next to the Holy Water.
::TPVotive.RegisterTool(2, [1, 1, 1], { wheel = "tools", after = ["tp_blessedoil", "holyh2o"], key = "tp_votive", works = [0, 0, 2],
    desc = "Set it down lit. For {time} the undead keep away from it, and one that comes close burns and turns back." });

// On the candle you carry (set by tp_votive.dml): using it sets one down lit.
class TPVotiveCandle extends ::TPItemScript
{
    function OnFrobInvEnd()
    {
        local T = ::TPVotive;
        try {
            local p = T.player != 0 && Object.Exists(T.player) ? T.player : Object.Named("Player");
            local c = T.Spot(p);
            if (c == null) { T.Say("There's no room to set it down here."); return; }
            local h = Camera.GetFacing().z, lit = T.Light(c, h);
            if (T.LIGHT_SOUND != "") try { Sound.PlaySchemaAtObject(lit, Object.Named(T.LIGHT_SOUND), lit); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
            if (::TPNet.On() && p != 0)                   // co-op: the other player's game lights one too
                SendMessage(p, "TPVotiveNetOut", format("%.3f %.3f %.3f %.1f %d %d", c.x, c.y, c.z, h, lit.tointeger(), Engine.SimTime()));
            local n = 1;
            try { n = Property.Get(self, "StackCount"); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
            if (n > 1) Property.SetSimple(self, "StackCount", n - 1);
            else Object.Destroy(self);
            T.Dbg("set down lit: " + lit + " at " + c.x + "," + c.y + "," + c.z);
        } catch (e) { T.Log("ERROR: " + e); }
    }
}

// On the lit candle (set by tp_votive.dml). Script data (saved): vtUntil (sim ms it goes out),
// vtHeld (the undead it holds: "id:marker id;..."), vtGen (timer chain). The burn under way per undead
// (a fraction of a hit point) is only kept until a load.
class TPVotiveLitScript extends SqRootScript
{
    burn = null
    function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }

    function OnBeginScript()
    {
        if (!IsDataSet("vtUntil")) SetData("vtUntil", Engine.SimTime() + (::TPVotive.SECONDS * 1000).tointeger());
        Chain();
    }

    function Chain()
    {
        local g = Get("vtGen", 0) + 1;
        SetData("vtGen", g);
        SetOneShotTimer("TPVotiveTick", ::TPVotive.TICK, g);
    }

    function OnTimer()
    {
        local m = message();
        if (m.name != "TPVotiveTick" || m.data != Get("vtGen", 0)) return;
        local more = false;
        try { more = Tick(); } catch (e) { ::TPVotive.Log("ERROR: " + e); }
        if (more) SetOneShotTimer("TPVotiveTick", ::TPVotive.TICK, m.data);
    }

    // the held undead: id -> marker it's sent to
    function Held()
    {
        local out = {}, s = Get("vtHeld", "");
        foreach (part in split(s, ";")) {
            local w = split(part, ":");
            if (w.len() == 2) out[w[0].tointeger()] <- w[1].tointeger();
        }
        return out;
    }
    function SaveHeld(h)
    {
        local s = "";
        foreach (id, mk in h) s += id + ":" + mk + ";";
        SetData("vtHeld", s);
    }
    function Let(id, mk)
    {
        ::TPVotive.Release(id);
        if (mk != 0 && Object.Exists(mk)) Object.Destroy(mk);
        if (burn != null && (id in burn)) delete burn[id];
    }

    function Tick()
    {
        local T = ::TPVotive, now = Engine.SimTime(), held = Held();
        if (now >= Get("vtUntil", now)) {                  // burnt out
            foreach (id, mk in held) Let(id, mk);
            T.Snuff(self);
            T.Dbg("votive " + self + " burnt out");
            foreach (k in ["vtUntil", "vtHeld", "vtGen"]) if (IsDataSet(k)) ClearData(k);   // nothing left for a later object of its number
            Object.Destroy(self);
            return false;
        }
        if (::TPNet.Client()) return true;               // co-op: the host's game keeps the undead away
        local lb = Object.Named("LightBright"), changed = false, step = T.TICK;
        if (burn == null) burn = {};
        foreach (o in T.Objects("Undead", 5.0)) {
            if (!Object.Exists(o) || !T.Awake(o)) continue;
            local id = o.tointeger();
            if (T.Inside(self, o, T.RADIUS)) {
                if (T.BURN > 0) {                         // burns, as in a flare's light (and smokes)
                    local acc = ((id in burn) ? burn[id] : 0.0) + T.BURN * step;
                    if (acc >= 1.0) { Damage.Damage(o, self, acc.tointeger(), lb); acc -= acc.tointeger(); }
                    burn[id] <- acc;
                    try { ActReact.Stimulate(o, lb, 200.0, self); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
                }
                if (!T.TURN_BACK) continue;
                local mk = (id in held) ? held[id] : 0;
                if (!(id in held)) {
                    T.Hold(o);
                    mk = Object.BeginCreate(Object.Named("Marker"));
                    Object.EndCreate(mk);
                    held[id] <- mk; changed = true;
                    T.Dbg("votive " + self + ": " + Object.GetName(Object.Archetype(o)) + " " + o + " turns back");
                }
                if (Object.Exists(mk)) {
                    Object.Teleport(mk, T.AwaySpot(self, o), vector(0, 0, 0));
                    try { AI.MakeGotoObjLoc(o, mk, eAIScriptSpeed.kFast, eAIActionPriority.kHighPriorityAction); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
                }
            } else if ((id in held) && !T.Inside(self, o, T.RADIUS + T.CLEAR)) {
                Let(id, held[id]); delete held[id]; changed = true;
                T.Dbg("votive " + self + ": " + o + " is clear");
            }
        }
        foreach (id, mk in clone held) if (!Object.Exists(id) || !T.Awake(id)) { Let(id, mk); delete held[id]; changed = true; }
        if (changed) SaveHeld(held);
        return true;
    }
}

// On the player (set by tp_votive.dml via metaproperty TP_VotiveMP).
class TPVotiveCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPVotive.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPVotive.player = self;
            if (!::TPVotive.EnsureArchetype()) ::TPVotive.Log("ERROR: archetype " + ::TPVotive.ARCH + " missing - is tp_votive.dml loaded?");
            ::TPVotive.StockRegular();
        } catch (e) { ::TPVotive.Log("ERROR: " + e); }
    }
    function OnBeginScript() { ::TPCommon.MissionLine(); ::TPVotive.player = self; }
    // co-op: a candle we set down, to the other player's game (TPVotiveNet; SendEvent's repeats below)
    function OnTPVotiveNetOut() { ::TPNet.SendEvent(this, "TPVotiveNet", message().data); }
    function OnTimer() { local m = message(); if (m.name == "TPVotiveNet") ::TPNet.Send(m.name, m.data); }
}

// On every avatar (tp_votive.dml puts it on the "Avatar" archetype): co-op, the other player set a
// candle down ("x y z heading <their id> <time>"): light one at the same spot.
class TPVotiveNetRecv extends SqRootScript
{
    function OnTPVotiveNet()
    {
        local d = message().data;
        if (!::TPNet.Fresh("votive " + d)) return;
        local w = ::TPNet.Words(d);
        if (w.len() < 6) return;
        local lit = ::TPVotive.Light(::TPNet.Vec(w, 0), w[3].tofloat());
        ::TPVotive.Dbg("co-op: the other player set a candle down: " + lit + (::TPNet.Host() ? " (it keeps the undead away here)" : ""));
    }
}

try { ::TPVotive.EnsureArchetype(); } catch (e) { ::TPVotive.Quiet(e, __WHERE__); }
::TPVotive.Log("Votive Candle v" + ::TPVotive.VERSION + " loaded");
if (!::TPVotive.ENABLED) ::TPVotive.Log("switched off in the settings file");
