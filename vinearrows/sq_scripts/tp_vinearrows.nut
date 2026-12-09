// ============================================================================
//  Vine Arrows  v1.0.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A rope arrow whose head is a coil of tough green vine behind an iron hook.
//  Rope arrows only catch in wood and earth; a Vine Arrow also catches in stone,
//  tile and metal, and drops a vine you climb like a rope.
//
//  How: the game decides where a rope can catch from each surface material's
//  "CanAttach" flags, read when the arrow hits. While a Vine Arrow is in flight
//  the flags are switched on for stone, tile and metal, and the moment it lands
//  (after the game's rope script has read them) they're put back as they were,
//  so ordinary rope arrows still only catch in wood. The arrow runs the game's own rope script (DeployRope); the
//  rope it drops is then given the look of the vines found in some missions.
//
//  Sold in the regular shop from Down in the Bonehoard. With the Black Market
//  mod they can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPVine <- {

    VERSION = "1.0.2"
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
    MODEL = "tpvine"         // obj/tpvine.bin (+ obj/txt16/TPvine.png)
    VINE_MODEL = "ropevine"  // the game's own vine (archetype Vine)
    NAME  = "Vine Arrow"
    DESC  = "A rope arrow with a coil of tough vine behind an iron hook. It catches in stone, tile and metal as well as wood, and drops a vine you can climb."

    QV_STOCKED = "tp_vine_stocked"     // mission: regular shop stocked
    RELEASE_AFTER = 0.0                // s after it lands that the surfaces go back to normal (0 = at once)
    GIVE_UP       = 5.0                // s after firing: back to normal even if it never landed

    configured = false
    player = 0
    flying = 0               // Vine Arrows in flight (surfaces gripped while > 0)
    orig = null              // each surface's own CanAttach flags (read before the mission loads)
    ropesBefore = {}         // arrow -> the ropes that existed when it was fired

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetype itself is created by tp_vinearrows.dml) --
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

    // ---- Which surfaces a rope catches on ----------------------------------------
    function Flags(mat)
    {
        local f = 0;
        try { f = Property.Get(mat, "CanAttach", "Flags"); } catch (e) { try { f = Property.Get(mat, "CanAttach"); } catch (e2) {} }
        return (typeof f == "integer") ? f : 0;
    }
    // Each surface's own flags, as the game data has them (read at script load, before a mission
    // or saved game is loaded, so a save made mid-flight can't fool it).
    function ReadOriginal()
    {
        if (orig != null) return;
        orig = {};
        foreach (m in SURFACES) { local mat = Object.Named(m); if (mat != 0) orig[m] <- Flags(mat); }
    }
    function SetSurfaces(on)
    {
        ReadOriginal();
        foreach (m in SURFACES) {
            local mat = Object.Named(m);
            if (mat == 0) { Dbg("no material " + m); continue; }
            local o = (m in orig) ? orig[m] : 0;
            if (o != 0) continue;                       // ropes already catch there: leave it alone
            local v = on ? 1 : o;                       // 1 = "Rope"
            try { Property.Set(mat, "CanAttach", "Flags", v); }
            catch (e) { try { Property.SetSimple(mat, "CanAttach", v); } catch (e2) {} }
        }
    }
    // Every rope in the mission (run when a vine arrow is fired and again when it lands). After the
    // first look it only goes a little past the highest object id in use, not to MAX_OBJ: a shot
    // creates a handful of objects, and freed ids that get reused are below that anyway.
    topId = 0
    topMap = ""
    function Ropes()
    {
        local ra = Object.Named("RopeArrowRope"), out = {};
        if (ra == 0) return out;
        local map = MapName();
        local hi = (topMap == map && topId > 0) ? topId + 512 : MAX_OBJ, top = 0;
        if (hi > MAX_OBJ) hi = MAX_OBJ;
        for (local o = 1; o <= hi; o++) {
            if (!Object.Exists(o)) continue;
            top = o;
            if (top + 512 > hi) hi = (top + 512 > MAX_OBJ) ? MAX_OBJ : top + 512;   // more objects than last time
            if (Object.InheritsFrom(o, ra)) out[o] <- true;
        }
        topId = top; topMap = map;
        return out;
    }
    function Grip()
    {
        flying++;
        if (flying == 1) SetSurfaces(true);
        Dbg("vine arrow away (" + flying + " in flight): ropes catch on " + SURFACES.len() + " more surfaces");
    }
    function Release()
    {
        if (flying > 0) flying--;
        if (flying == 0) SetSurfaces(false);
        Dbg("vine arrow done (" + flying + " in flight)");
    }

    // The rope a vine arrow just dropped: a RopeArrowRope near it that didn't exist when it was fired.
    // Dress the arrow's new rope as a vine. false = no rope yet (look again next frame), unless last.
    // (ropesBefore is only kept with the vine look on, or in co-op, where the rope found is kept in ropeOf.)
    function MakeVine(arrow, last = true)
    {
        local before = (arrow in ropesBefore) ? ropesBefore[arrow] : null;
        local ra = Object.Named("RopeArrowRope");
        if (before == null || ra == 0 || !Object.Exists(arrow)) { if (arrow in ropesBefore) delete ropesBefore[arrow]; return true; }
        local p = Object.Position(arrow), best = 0;
        foreach (o, _ in Ropes()) {
            if (o in before) continue;
            local q = Object.Position(o), dx = q.x - p.x, dy = q.y - p.y, dz = q.z - p.z;
            if (dx * dx + dy * dy + dz * dz < 9.0) best = o;
        }
        if (best == 0) {
            if (!last) return false;
            delete ropesBefore[arrow];
            Dbg("no new rope by arrow " + arrow);
            return true;
        }
        delete ropesBefore[arrow];
        if (::TPNet.On()) ropeOf[arrow] <- best;
        if (!VINE_LOOK) return true;
        Property.SetSimple(best, "ModelName", VINE_MODEL);
        Dbg("rope " + best + " is a vine");
        return true;
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // Each copy flies its own twin of a shot, so a vine could hang on one copy only. The shooter's
    // copy decides: once its arrow has landed and dressed its rope it sends where the arrow is and
    // whether a rope hangs (TPVineDeploy). The other copy keeps its twin's rope if it hangs there too;
    // otherwise it removes it and, if the shooter's rope hangs, fires a fresh twin into the same spot.
    ropeOf = {}              // arrow -> the rope it dropped (co-op)
    refired = {}             // fresh twins fired by Refire (they never refire again)
    function Hung(o) { return (o in ropeOf) && Object.Exists(ropeOf[o]); }   // for the co-op script's rest rule
    function RopeOf(o)
    {
        local r = (o in ropeOf) ? ropeOf[o] : 0, ra = Object.Named("RopeArrowRope");
        return (r != 0 && ra != 0 && Object.Exists(r) && Object.InheritsFrom(r, ra)) ? r : 0;
    }
    // our own arrow: "<id> <time> <rope 1/0> <pos> <forward> <facing>"
    function SendDeploy(script, arrow)
    {
        local p = Object.Position(arrow), f = Object.Facing(arrow);
        local d = Object.ObjectToWorld(arrow, vector(1, 0, 0)) - p;
        ::TPNet.SendEvent(script, "TPVineDeploy", arrow + " " + Engine.SimTime() + " " + (RopeOf(arrow) ? 1 : 0) + " "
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
    // A fresh twin, fired from just short of the spot straight into it, so the game's own rope script
    // hangs the rope there. Registered with the co-op script as the partner's shot (not sent back).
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
//   data: vineShot (fired, surfaces gripped), vineHit (landed)
class TPVineArrowScript extends SqRootScript
{
    function Carried() { return Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, self); }

    function OnBeginScript()
    {
        // a newly fired arrow: not in anyone's inventory, not fired before
        if (Carried() || IsDataSet("vineShot") || ::TPVine.IsPlaced(self)) return;   // (placed = left lying in the mission)
        SetData("vineShot", 1);
        ::TPVine.Grip();
        if (::TPVine.VINE_LOOK || ::TPNet.On()) ::TPVine.ropesBefore[self] <- ::TPVine.Ropes();
        try { Physics.SubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
        SetOneShotTimer("TPVineGiveUp", ::TPVine.GIVE_UP);
        SetOneShotTimer("TPVineCheck", 0.1);          // really flying? (one placed in the world isn't)
    }
    function OnPhysCollision()
    {
        if (!IsDataSet("vineShot") || IsDataSet("vineHit") || Carried() || ::TPVine.IsPlaced(self)) return;
        SetData("vineHit", 1);
        try { Physics.UnsubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
        // the game's rope script (Script 0, so it gets this collision first) has decided by now:
        // put the surfaces back at once, then dress the rope as a vine a moment later
        if (::TPVine.RELEASE_AFTER <= 0) {
            if (!IsDataSet("vineReleased")) { SetData("vineReleased", 1); ::TPVine.Release(); }
            Dress(0);                                   // as soon as the rope is there (no brown rope showing first)
        } else SetOneShotTimer("TPVineRelease", ::TPVine.RELEASE_AFTER);
    }
    function OnTimer()
    {
        local n = message().name;
        if (n == "TPVineCheck") {
            if (IsDataSet("vineHit") || IsDataSet("vineReleased")) return;
            local v = vector();
            try { Physics.GetVelocity(self, v); } catch (e) { return; }
            if (v.x * v.x + v.y * v.y + v.z * v.z < 25.0) {          // under 5 ft/s: not a shot
                SetData("vineReleased", 1);
                ::TPVine.Release();
                ::TPVine.Dbg("arrow " + self + " isn't flying - not a shot");
            }
            return;
        }
        if (n == "TPVineLook") { Dress(message().data); return; }
        if (n == "TPVineDeploy") { ::TPNet.Send(n, message().data); return; }   // co-op repeat
        if (n == "TPVineSync") { Sync(message().data); return; }
        if (n == "TPVineRelease" || n == "TPVineGiveUp") {
            if (IsDataSet("vineShot") && !IsDataSet("vineReleased")) {
                SetData("vineReleased", 1);
                ::TPVine.Release();
                if (n == "TPVineRelease") try { ::TPVine.MakeVine(self); } catch (e) { ::TPVine.Log("ERROR: " + e); }
            }
        }
    }
    // the rope appears within a frame or two of the hit: look for it each frame, for up to half a second
    function Dress(k)
    {
        local done = true;
        try { done = ::TPVine.MakeVine(self, k >= 25); } catch (e) { ::TPVine.Log("ERROR: " + e); }
        if (!done) { SetOneShotTimer("TPVineLook", 0.02, k + 1); return; }
        SetData("vineDressed", 1);
        // co-op: our own arrow tells the other copy where it landed and whether its vine hangs
        if (::TPNet.On() && !::TPNet.IsTwin(self)) try { ::TPVine.SendDeploy(this, self); } catch (e) { ::TPVine.Log("ERROR (co-op): " + e); }
    }

    // co-op, on a twin: the shooter's copy says how its arrow landed ("<id> <rope 1/0> <pos> <forward> <facing>").
    // Wait until this twin has landed and looked for its own rope (up to 4 s), then match it.
    function OnTPVineWant()
    {
        if (IsDataSet("vineWant") || (self in ::TPVine.refired)) return;
        SetData("vineWant", message().data + "");
        SetOneShotTimer("TPVineSync", 0.1, 0);
    }
    function Sync(k)
    {
        if (k < 20 && !(IsDataSet("vineHit") && IsDataSet("vineDressed")) && !Carried()) { SetOneShotTimer("TPVineSync", 0.2, k + 1); return; }
        local T = ::TPVine, p = ::TPNet.Words(GetData("vineWant"));
        if (p.len() < 11) return;
        local want = p[1] == "1", pos = ::TPNet.Vec(p, 2), rope = T.RopeOf(self);
        local q = Object.Position(self), dx = q.x - pos.x, dy = q.y - pos.y, dz = q.z - pos.z;
        local same = dx * dx + dy * dy + dz * dz < 9.0;
        if (rope != 0 && want && same) return;                       // hangs where the shooter's does
        if (rope != 0) { Object.Destroy(rope); delete T.ropeOf[self]; T.Dbg("co-op: twin " + self + "'s rope removed (" + (want ? "elsewhere" : "none on the shooter's copy") + ")"); }
        if (!want || Carried()) return;
        if (T.Refire(p[0].tointeger(), pos, ::TPNet.Vec(p, 5), ::TPNet.Vec(p, 8)) != 0) Object.Destroy(self);
    }
    // destroyed in flight (an arrow that hits a creature is deleted): don't leave the surfaces gripped
    function OnEndScript()
    {
        if (IsDataSet("vineShot") && !IsDataSet("vineReleased")) { SetData("vineReleased", 1); ::TPVine.Release(); }
        if (self in ::TPVine.refired) delete ::TPVine.refired[self];
    }
    function OnCombine() { try { ::TPVine.Unplace(message().combiner); } catch (e) {} }   // a found one added to this stack
    function OnDestroy() { ::TPVine.Forget(self); }   // gone without being picked up
    // picked back up: it can be fired again
    function OnContained()
    {
        ::TPVine.ContainedMsg(self, message());
        foreach (k in ["vineShot", "vineHit", "vineReleased", "vineDressed", "vineWant"]) if (IsDataSet(k)) ClearData(k);
        if (self in ::TPVine.ropeOf) delete ::TPVine.ropeOf[self];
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
    function OnBeginScript()
    {
        // after a load nothing is in flight: the surfaces are back to normal (a game saved
        // while a vine arrow flew would otherwise keep ropes catching everywhere)
        ::TPVine.player = self;
        ::TPVine.flying = 0;
        try { ::TPVine.SetSurfaces(false); } catch (e) {}
    }
}

// On every avatar (tp_vinearrows.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPVineNet extends SqRootScript
{
    function OnTPVineDeploy() { try { ::TPVine.NetDeploy(this, message().data); } catch (e) { ::TPVine.Log("ERROR (co-op vine): " + e); } }
}

try { ::TPVine.EnsureArchetype(); } catch (e) {}
try { ::TPVine.ReadOriginal(); } catch (e) {}
::TPVine.Log("Vine Arrows v" + ::TPVine.VERSION + " loaded");
if (!::TPVine.ENABLED) ::TPVine.Log("switched off in the settings file");
