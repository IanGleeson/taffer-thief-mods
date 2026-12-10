// ============================================================================
//  Vine Arrows  v1.1.0
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A rope arrow whose head is a coil of tough green vine behind an iron hook.
//  Rope arrows only catch in wood and earth; a Vine Arrow also catches in stone,
//  tile and metal, and drops a vine you climb like a rope.
//
//  How: the arrow has its own deploy script, as Thief 2's vine arrow does (its
//  DeployVine). When the arrow hits, this script decides whether it holds: where
//  a rope arrow would catch, or on stone, tile or metal. If it holds, the arrow
//  stops there and a vine (TP_VineArrowVine, a kind of the game's rope arrow rope)
//  hangs from it, made and linked the way the game's rope script (DeployRope)
//  makes its rope; if not, the arrow breaks, as a rope arrow does on stone.
//  Nothing outside the arrow changes, so ordinary rope arrows still only catch
//  in wood. Frobbing the vine gives the arrow back (the rope's own script).
//
//  Sold in the regular shop from Down in the Bonehoard. With the Black Market
//  mod they can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPVine <- {

    VERSION = "1.1.0"
    TAG     = "VineArrows"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_vinearrows.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        surfaces       = ["SURFACES", "list"]
        vineLook       = ["VINE_LOOK", "bool"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 300
    REGULAR_FROM  = 4        // campaign position: Down in the Bonehoard
    REGULAR_STACK = 3
    SURFACES      = ["MatStone", "MatTile", "MatMetal"]   // where vines catch, besides wood and earth
    VINE_LOOK     = true     // the dropped rope looks like a vine
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, arrows per offer
    DEBUG         = false

    ARCH  = "TP_VineArrow"
    VINE_ARCH = "TP_VineArrowVine"   // the vine it drops (tp_vinearrows.dml: a RopeArrowRope)
    MODEL = "tpvine"         // obj/tpvine.bin (+ obj/txt16/TPvine.png)
    NAME  = "Vine Arrow"
    DESC  = "A rope arrow with a coil of tough vine behind an iron hook. It catches in stone, tile and metal as well as wood, and drops a vine you can climb."

    QV_STOCKED = "tp_vine_stocked"     // mission: regular shop stocked

    configured = false
    player = 0

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetypes themselves are created by tp_vinearrows.dml) --
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        // (all of this every load too: a save made with an older version restores old values)
        // shot, picked back up and sorted like the Rope Arrow
        local src = Object.Named("RopeArrow");
        foreach (p in ["Class Tags", "CollisionType", "InvCycleOrder", "FrobInfo"]) {
            try { if (Property.Possessed(src, p)) Property.CopyFrom(a, p, src); }
            catch (e) { Dbg("copy " + p + " failed: " + e); }
        }
        Property.SetSimple(a, "CombineType", "TPVineArrow");
        Property.SetSimple(a, "StackCount", 1);
        Property.SetSimple(a, "SalePrice", PRICE);
        configured = true;
        Dbg("archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // ---- Regular shop --------------------------------------------------------
    function StockRegular()
    {
        if (!ENABLED) return;
        if (Q(QV_STOCKED) == 1 || Object.Named("TP_Vine_Shop") > 0) return;   // save load
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Vine_Shop");
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " vine arrows @ " + PRICE + "g");
    }

    // ---- Where a vine holds --------------------------------------------------------
    function Flags(o)
    {
        local f = 0;
        try { f = Property.Get(o, "CanAttach", "Flags"); } catch (e) { try { f = Property.Get(o, "CanAttach"); } catch (e2) {} }
        return (typeof f == "integer") ? f : 0;
    }
    function Has(o, prop) { try { return Property.Possessed(o, prop); } catch (e) { return false; } }
    // The game's rope arrow test (ShouldStick in gen.dll), with stone, tile and metal added: the surface must take
    // ropes (CanAttach, which walls get from their material) or be one of SURFACES; then a wall, floor or ceiling
    // holds, and an object only if it's fixed in place and not a door or a moving platform. (The game also rolls
    // the object's scriptTiming there; left at its default it always holds, and nothing in the missions sets it.)
    function Holds(c)
    {
        if (c == 0) return false;
        local ok = Flags(c) != 0;
        if (!ok) foreach (m in SURFACES) { local mat = Object.Named(m); if (mat != 0 && Object.InheritsFrom(c, mat)) { ok = true; break; } }
        if (!ok) return false;
        local tex = Object.Named("Texture");
        if (tex != 0 && Object.InheritsFrom(c, tex)) return true;
        local fixed = false;
        try { fixed = Property.Get(c, "Immobile") ? true : false; } catch (e) {}
        return fixed && !Has(c, "RotDoor") && !Has(c, "TransDoor") && !Has(c, "MovingTerrain");
    }
    // Hang the vine from an arrow that holds, as the game's rope script does: made by the arrow, owned by it (so
    // frobbing the vine gives the arrow back), a foot behind its tip.
    function Deploy(arrow)
    {
        local a = Object.Named(VINE_LOOK ? VINE_ARCH : "RopeArrowRope");
        if (a == 0) return 0;
        local r = Object.BeginCreate(a);
        if (!r) return 0;
        Link.Create("Owns", arrow, r);
        Object.Teleport(r, vector(-1, 0, 0), vector(0, 0, 0), arrow);
        Object.EndCreate(r);
        return r;
    }
    // the vine an arrow hangs (0 = none)
    function RopeOf(arrow)
    {
        local ra = Object.Named("RopeArrowRope");
        if (ra == 0 || !Object.Exists(arrow)) return 0;
        foreach (l in Link.GetAll("Owns", arrow)) { local r = sLink(l).dest; if (Object.Exists(r) && Object.InheritsFrom(r, ra)) return r; }
        return 0;
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // Each copy flies its own twin of a shot, so a vine could hang on one copy only. The shooter's
    // copy decides: once its arrow has landed it sends where the arrow is and whether a vine hangs
    // (TPVineDeploy). The other copy keeps its twin's vine if it hangs there too; otherwise it
    // removes it and, if the shooter's vine hangs, fires a fresh twin into the same spot.
    gripped = {}             // arrow -> sim time (ms) it was set up as a shot
    refired = {}             // fresh twins fired by Refire (they never refire again)
    function Hung(o) { return RopeOf(o) != 0; }   // for the co-op script's rest rule
    // our own arrow: "<id> <time> <rope 1/0> <pos> <forward> <facing>"
    function SendDeploy(script, arrow, hung)
    {
        local p = Object.Position(arrow), f = Object.Facing(arrow);
        local d = Object.ObjectToWorld(arrow, vector(1, 0, 0)) - p;
        ::TPNet.SendEvent(script, "TPVineDeploy", arrow + " " + Engine.SimTime() + " " + (hung ? 1 : 0) + " "
                          + ::TPNet.VecText(p) + " " + ::TPNet.VecText(d) + " " + ::TPNet.VecText(f));
    }
    // the other copy (receiver on the avatar)
    function NetDeploy(script, d)
    {
        local p = ::TPNet.Words(d);
        if (p.len() < 12 || !::TPNet.Fresh("vine " + p[0] + " " + p[1])) return;
        local id = p[0].tointeger(), want = p[2] == "1";
        local twin = ::TPNet.Twin(id, Object.Named(ARCH));
        local rest = id + " " + p[2];
        for (local i = 3; i < 12; i++) rest += " " + p[i];
        if (twin != 0) { script.SendMessage(twin, "TPVineWant", rest); return; }
        if (want) Refire(id, ::TPNet.Vec(p, 3), ::TPNet.Vec(p, 6), ::TPNet.Vec(p, 9));   // no twin here: fire one
    }
    // A fresh twin, fired from just short of the spot straight into it, so it hangs its vine there.
    // Registered with the co-op script as the partner's shot (not sent back).
    function Refire(id, pos, fwd, fac)
    {
        local a = Object.Named(ARCH), n = sqrt(fwd.x * fwd.x + fwd.y * fwd.y + fwd.z * fwd.z);
        if (a == 0 || n < 0.01) return 0;
        fwd = vector(fwd.x / n, fwd.y / n, fwd.z / n);
        local o = Object.BeginCreate(a);
        if (!o) return 0;
        if ("TfcNet" in getroottable()) {
            if ("remote" in ::TfcNet) ::TfcNet.remote[o] <- true;
            if (!("twins" in ::TfcNet)) ::TfcNet.twins <- {};
            ::TfcNet.twins[id] <- [o, a];
        }
        refired[o] <- true;
        Object.Teleport(o, vector(pos.x - fwd.x * 2.0, pos.y - fwd.y * 2.0, pos.z - fwd.z * 2.0), fac);
        Object.EndCreate(o);
        try { Debug.Command("tfcoop_shot", o + ""); } catch (e) {}
        try { Physics.SetVelocity(o, vector(fwd.x * 60.0, fwd.y * 60.0, fwd.z * 60.0)); } catch (e) {}
        Log("co-op: fired a vine arrow (" + o + ") where the other player's vine hangs");
        return o;
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPVine.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[VineArrows]", ::TPConfig.Root(), "tp_vinearrows.json");
    if ("settings" in cfg) ::TPConfig.Apply("[VineArrows]", ::TPVine, ::TPVine.SETTINGS, cfg.settings);
    local T = ::TPVine;
    T.ApplyMarket();
}

// Offer them on the Black Market too (only before they reach the regular shop).
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};
if (::TPVine.ENABLED) ::TPMarketRegistry[::TPVine.ARCH] <- {
    arch = ::TPVine.ARCH, tier = ::TPVine.BM_TIER, smin = ::TPVine.BM_MIN, smax = ::TPVine.BM_MAX, price = ::TPVine.PRICE,
    name = ::TPVine.NAME, desc = ::TPVine.DESC, regularFrom = ::TPVine.REGULAR_FROM
};

// Carried to the next mission by Persistent Equipment (Taffer's Economy): at most 4 with its limit on.
// Registered even when switched off, so its count is kept for when it's back on.
if (!("TPItemRegistry" in getroottable())) ::TPItemRegistry <- {};
::TPItemRegistry[::TPVine.ARCH] <- { arch = ::TPVine.ARCH, enabled = ::TPVine.ENABLED, carry = 4 };

// Found in the levels (Taffer's Tools "Found in the Levels" part): now and then one turns up in a
// chest or beside loot. weight = how often, compared with the other tools; smin/smax = how many.
if (!("TPFindRegistry" in getroottable())) ::TPFindRegistry <- {};
if (::TPVine.ENABLED) ::TPFindRegistry[::TPVine.ARCH] <- { arch = ::TPVine.ARCH, name = ::TPVine.NAME, weight = 2, smin = 1, smax = 2 };

// Weapon Wheel+ (optional): on the weapons wheel, next to the Rope Arrow.
if (!("TPWheelRegistry" in getroottable())) ::TPWheelRegistry <- {};
if (::TPVine.ENABLED) ::TPWheelRegistry["tp_vinearrow"] <- {
    key = "tp_vinearrow", arch = ::TPVine.ARCH, angle = 150,
    label = ::TPVine.NAME, desc = "Its vine catches on stone, tile and metal as well as wood, and hangs down to climb."
};

// On every Vine Arrow (set by tp_vinearrows.dml).
//   data: vineShot (fired), vineHit (landed), vineWant (co-op twin: how the shooter's arrow landed)
class TPVineArrowScript extends SqRootScript
{
    function Carried() { return Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, self); }

    function OnBeginScript()
    {
        // a newly fired arrow: not in anyone's inventory, not fired before
        if (Carried() || IsDataSet("vineShot") || ::TPVine.IsPlaced(self)) {   // (placed = left lying in the mission)
            ::TPVine.Dbg("arrow " + self + " starts: not a new shot (carried " + Carried() + ", shot before " + IsDataSet("vineShot")
                         + ", placed " + ::TPVine.IsPlaced(self) + " [" + ::TPVine.Q(::TPVine.PlacedVar(self)) + "])");
            return;
        }
        StartShot();
    }
    // Taffer's Co-op: our player fired this arrow (its shot watcher saw it leave the bow). On a co-op client the
    // fired arrow never gets OnBeginScript - it arrives as a copy of the inventory stack, with that stack's data
    // (run m16) - so the setup runs from here; data copied from the stack is cleared first.
    function OnTfcOwnShot()
    {
        if (IsDataSet("vineHit") || Carried() || ::TPVine.IsPlaced(self) || JustSetUp()) return;   // (ids are reused and data comes with the stack: only a setup in this flight counts)
        foreach (k in ["vineShot", "vineWant"]) if (IsDataSet(k)) ClearData(k);
        ::TPVine.Dbg("arrow " + self + " fired by us (co-op shot watcher) - setting it up as a shot");
        StartShot();
    }
    function JustSetUp()   // set up as a shot within the last second
    {
        if (!(self in ::TPVine.gripped)) return false;
        local t = ::TPVine.gripped[self], now = Engine.SimTime();
        return now >= t && now - t < 1000;
    }
    function StartShot()
    {
        ::TPVine.gripped[self] <- Engine.SimTime();
        SetData("vineShot", 1);
        try { Physics.SubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
        ::TPVine.Dbg("vine arrow " + self + " away");
    }

    // The arrow hits something: it holds there and hangs its vine, or it breaks (the reply tells the game which).
    function OnPhysCollision()
    {
        if (!IsDataSet("vineShot") || IsDataSet("vineHit") || Carried() || ::TPVine.IsPlaced(self)) return;
        local T = ::TPVine, c = message().collObj;
        if (c != 0 && c == T.player) return;                       // leaving the bow
        SetData("vineHit", 1);
        try { Physics.UnsubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
        local holds = false;
        try { holds = T.Holds(c); } catch (e) { T.Log("ERROR: " + e); }
        if (T.DEBUG) try { T.Dbg("arrow " + self + " hit " + c + " (" + Object.GetName(Object.Archetype(c)) + "): " + (holds ? "holds" : "breaks")); } catch (e) {}
        local net = ::TPNet.On() && !::TPNet.IsTwin(self);
        if (!holds) {
            // co-op twin: the shooter's vine hangs, so ours must too - fire a fresh twin into that spot
            if (IsDataSet("vineWant")) { local p = ::TPNet.Words(GetData("vineWant")); if (p.len() >= 11 && p[1] == "1") T.Refire(p[0].tointeger(), ::TPNet.Vec(p, 2), ::TPNet.Vec(p, 5), ::TPNet.Vec(p, 8)); }
            if (net) try { T.SendDeploy(this, self, false); } catch (e) { T.Log("ERROR (co-op): " + e); }
            Reply(ePhysMessageResult.kPM_Slay);
            return;
        }
        // one arrow comes back when the vine is taken down, even if this one left the bow as a copy of the stack
        try { if (Property.Get(self, "StackCount") != 1) Property.SetSimple(self, "StackCount", 1); } catch (e) {}
        local r = 0;
        try { r = T.Deploy(self); } catch (e) { T.Log("ERROR: " + e); }
        Reply(ePhysMessageResult.kPM_NonPhys);                      // stops where it hit
        T.Dbg("vine " + r + " hangs from arrow " + self);
        if (net) try { T.SendDeploy(this, self, r != 0); } catch (e) { T.Log("ERROR (co-op): " + e); }
    }
    // the arrow itself taken out of the wall: its vine goes (the game's rope script does the same)
    function OnFrobWorldEnd()
    {
        local r = ::TPVine.RopeOf(self);
        if (r != 0) try { Damage.Slay(r, self); } catch (e) { try { Object.Destroy(r); } catch (e2) {} }
    }
    function OnTimer()
    {
        local n = message().name;
        if (n == "TPVineDeploy") { ::TPNet.Send(n, message().data); return; }   // co-op repeat
        if (n == "TPVineSync") { Sync(message().data); return; }
    }

    // co-op, on a twin: the shooter's copy says how its arrow landed ("<id> <rope 1/0> <pos> <forward> <facing>").
    // Wait until this twin has landed (up to 4 s), then match it.
    function OnTPVineWant()
    {
        if (IsDataSet("vineWant") || (self in ::TPVine.refired)) return;
        SetData("vineWant", message().data + "");
        SetOneShotTimer("TPVineSync", 0.1, 0);
    }
    function Sync(k)
    {
        if (k < 20 && !IsDataSet("vineHit") && !Carried()) { SetOneShotTimer("TPVineSync", 0.2, k + 1); return; }
        local T = ::TPVine, p = ::TPNet.Words(GetData("vineWant"));
        if (p.len() < 11) return;
        local want = p[1] == "1", pos = ::TPNet.Vec(p, 2), rope = T.RopeOf(self);
        local q = Object.Position(self), dx = q.x - pos.x, dy = q.y - pos.y, dz = q.z - pos.z;
        local same = dx * dx + dy * dy + dz * dz < 9.0;
        if (rope != 0 && want && same) return;                       // hangs where the shooter's does
        if (rope != 0) { Object.Destroy(rope); T.Dbg("co-op: twin " + self + "'s vine removed (" + (want ? "elsewhere" : "none on the shooter's copy") + ")"); }
        if (!want || Carried()) return;
        if (T.Refire(p[0].tointeger(), pos, ::TPNet.Vec(p, 5), ::TPNet.Vec(p, 8)) != 0) Object.Destroy(self);
    }
    function OnEndScript()
    {
        if (self in ::TPVine.refired) delete ::TPVine.refired[self];
        if (self in ::TPVine.gripped) delete ::TPVine.gripped[self];
    }
    function OnCombine() { try { ::TPVine.Unplace(message().combiner); } catch (e) {} }   // a found one added to this stack
    function OnDestroy() { ::TPVine.Forget(self); }   // gone without being picked up
    // picked back up: it can be fired again
    function OnContained()
    {
        ::TPVine.ContainedMsg(self, message());
        if (self in ::TPVine.gripped) delete ::TPVine.gripped[self];
        foreach (k in ["vineShot", "vineHit", "vineWant"]) if (IsDataSet(k)) ClearData(k);
    }
}

// On the player (set by tp_vinearrows.dml via metaproperty TP_VineMP).
class TPVineCtl extends SqRootScript
{
    constructor()
    {
        try {
            ::TPVine.player = self;
            if (!::TPVine.EnsureArchetype()) ::TPVine.Log("ERROR: archetype " + ::TPVine.ARCH + " missing - is tp_vinearrows.dml loaded?");
            ::TPVine.StockRegular();
        } catch (e) { ::TPVine.Log("ERROR: " + e); }
    }
    function OnBeginScript() { ::TPVine.player = self; }
}

// On every avatar (tp_vinearrows.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPVineNet extends SqRootScript
{
    function OnTPVineDeploy() { try { ::TPVine.NetDeploy(this, message().data); } catch (e) { ::TPVine.Log("ERROR (co-op vine): " + e); } }
}

try { ::TPVine.EnsureArchetype(); } catch (e) {}
::TPVine.Log("Vine Arrows v" + ::TPVine.VERSION + " loaded");
if (!::TPVine.ENABLED) ::TPVine.Log("switched off in the settings file");
