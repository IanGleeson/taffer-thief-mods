// ============================================================================
//  Decoy Bell  v1.0.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A brass ball like a sleigh bell, with a little clockwork striker inside.
//  Throw it (like a Flash Bomb) and it rolls a long way - about 40 ft on a flat
//  floor, bouncing off walls - without a sound a guard would notice. Once it
//  comes to rest, the clockwork rings it for a few seconds: guards who hear it
//  come to investigate the spot, the way they do for a Noisemaker arrow. It's
//  spent after ringing and can't be picked up again.
//
//  How the guards hear it: the game's guards only react to its own sound
//  "schemas". The bell rings with its own sound for you, and at the same moment
//  starts the Noisemaker arrow's schema at the bell and silences it at once -
//  you don't hear it, but the guards do, and go looking.
//
//  Sold in the regular shop from Cragscleft Prison. With the Black Market mod it
//  can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPBell <- {

    VERSION = "1.0.2"
    TAG     = "DecoyBell"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_decoybell.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        rollDistance   = ["ROLL_DISTANCE", "num", 0, 500]
        rollSpeed      = ["ROLL_SPEED", "num", 2, 60]
        ringSeconds    = ["RING_SECONDS", "num", 0.5, 60]
        lureEvery      = ["LURE_EVERY", "num", 0.5, 60]
        lureSchema     = ["LURE_SCHEMA", "text"]
        ringSound      = ["RING_SOUND", "text"]
        bumpSound      = ["BUMP_SOUND", "text"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 175
    REGULAR_FROM  = 3        // campaign position: Cragscleft Prison
    REGULAR_STACK = 3
    ROLL_DISTANCE = 40.0     // feet it is kept rolling after it lands (then it slows to a stop)
    ROLL_SPEED    = 14.0     // feet per second it rolls at
    RING_SECONDS  = 4.0      // how long the clockwork rings once it stops (= the sound's length)
    LURE_EVERY    = 2.0      // guards are called this often while it rings
    LURE_SCHEMA   = "noisemaker"   // the game sound guards react to (started and silenced at once)
    RING_SOUND    = "tpbell_ring"  // what you hear (snd/SFX/tpbell_ring.ogg); "" = none
    BUMP_SOUND    = "tpbell_bump"  // soft knock when it hits something (you only); "" = none
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, bells per offer
    DEBUG         = false

    ARCH  = "TP_DecoyBell"
    MODEL = "tpbell"         // obj/tpbell.bin (+ obj/txt16/TPbell.png)
    NAME  = "Decoy Bell"
    DESC  = "A brass bell-ball with a clockwork striker. Throw it and it rolls a long way without a sound; once it stops it rings for a few seconds, and guards who hear it come to investigate. Single use."

    QV_STOCKED = "tp_bell_stocked"     // mission: regular shop stocked
    TICK       = 0.1                   // seconds between roll updates
    STILL_SPEED  = 0.6                 // ft/s: slower than this counts as stopped...
    STILL_CHECKS = 3                   // ...for this many updates in a row
    BRAKE        = 0.8                 // after its roll: speed kept per update (it slows to a stop)
    STUCK_CHECKS = 6                   // pushed but not moving this many updates: it's stuck
    ROLL_TIMEOUT = 20.0                // seconds after landing it rings anyway
    BUMP_MIN_SPEED = 3.0               // ft/s change needed for a knock
    BUMP_GAP     = 250                 // ms between knocks
    RADIUS       = 0.21                // ft: the ball (its spin matches its speed)

    configured = false
    player = 0

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetype itself is created by tp_decoybell.dml) --
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        // (all of this every load too: a save made with an older version restores old values)
        // Thrown like the Flash Bomb (Grenadz, its parent, does the throwing) with its physics
        // (a frictionless, bouncy sphere) - but not built on the Flash Bomb (the remaster's own
        // tools wheel would count it in the Flash Bomb's slot).
        local fb = Object.Named("Flashbomb");
        try { if (fb != 0 && Property.Possessed(fb, "PhysAttr")) Property.CopyFrom(a, "PhysAttr", fb); }
        catch (e) { Dbg("copy PhysAttr failed: " + e); }
        try { Property.Set(a, "PhysAttr", "Elasticity", 0.5); } catch (e) { Dbg("elasticity: " + e); }
        Property.SetSimple(a, "CombineType", "TPDecoyBell");
        Property.SetSimple(a, "CollisionType", 9);   // bounce, "no collision sound"...
        // ...which the game's guards still hear: they react to every collision sound the game
        // has (all are "anomalies"). No collision sound is made for the "Flesh" material, so
        // the bell lands and bounces unheard by guards (the player hears our own soft knock).
        Property.SetSimple(a, "Class Tags", "Material Flesh");
        Property.SetSimple(a, "SalePrice", PRICE);
        configured = true;
        Dbg("archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // ---- Regular shop --------------------------------------------------------
    function StockRegular()
    {
        if (!ENABLED) return;
        if (Q(QV_STOCKED) == 1 || Object.Named("TP_Bell_Shop") > 0) return;   // save load
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Bell_Shop");
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " decoy bells @ " + PRICE + "g");
    }

    // ---- Calling the guards ----------------------------------------------------
    // Start the lure schema at the bell and silence it in the same moment: the game
    // tells every guard in earshot about it (they come to investigate), the player
    // hears nothing of it - only the bell's own ring.
    function Lure(bell)
    {
        local s = Object.Named(LURE_SCHEMA);
        if (s == 0) { Dbg("lure schema " + LURE_SCHEMA + " not found"); return false; }
        local cb = (player > 0) ? player : bell;
        local ok = false;
        try { ok = Sound.PlaySchemaAtObject(cb, s, bell); } catch (e) { Dbg("lure failed: " + e); }
        try { Sound.HaltSchema(bell, LURE_SCHEMA, cb); } catch (e) { Dbg("lure halt failed: " + e); }
        Dbg("bell " + bell + " calls the guards (" + LURE_SCHEMA + " -> " + ok + ")");
        return ok;
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // The other copy's twin of a bell follows the thrower's roll (the co-op shot tracking), but its own
    // roll could end elsewhere and ring there first, calling the host's guards to the wrong spot. So a
    // twin never rolls or rings by itself: the thrower's bell sends where it stopped when it starts
    // ringing ("<bell> <time> <pos>"), and the twin rings there. No twin here: a new bell rings there.
    function NetRing(script, d)
    {
        local p = ::TPNet.Words(d);
        if (p.len() < 5 || !::TPNet.Fresh("bell " + p[0] + " " + p[1])) return;
        local pos = ::TPNet.VecText(::TPNet.Vec(p, 2));
        local twin = ::TPNet.Twin(p[0].tointeger(), Object.Named(ARCH));
        if (twin == 0 || Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, twin)) {
            local a = Object.Named(ARCH);
            if (a == 0) return;
            twin = Object.BeginCreate(a);
            if (!twin) return;
            if (("TfcNet" in getroottable()) && ("remote" in ::TfcNet)) ::TfcNet.remote[twin] <- true;   // not a shot to send back
            Object.Teleport(twin, ::TPNet.Vec(p, 2), vector(0, 0, 0));
            Object.EndCreate(twin);
            Dbg("co-op: no twin of the other player's bell here - a new one rings at its spot");
        }
        script.SendMessage(twin, "TPBellRingAt", pos);
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPBell.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[DecoyBell]", ::TPConfig.Root(), "tp_decoybell.json");
    if ("settings" in cfg) ::TPConfig.Apply("[DecoyBell]", ::TPBell, ::TPBell.SETTINGS, cfg.settings);
    local T = ::TPBell;
    T.ApplyMarket();
}

// Offer them on the Black Market too (only before they reach the regular shop).
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};
if (::TPBell.ENABLED) ::TPMarketRegistry[::TPBell.ARCH] <- {
    arch = ::TPBell.ARCH, tier = ::TPBell.BM_TIER, smin = ::TPBell.BM_MIN, smax = ::TPBell.BM_MAX, price = ::TPBell.PRICE,
    name = ::TPBell.NAME, desc = ::TPBell.DESC, regularFrom = ::TPBell.REGULAR_FROM
};

// Carried to the next mission by Persistent Equipment (Taffer's Economy): at most 3 with its limit on.
// Registered even when switched off, so its count is kept for when it's back on.
if (!("TPItemRegistry" in getroottable())) ::TPItemRegistry <- {};
::TPItemRegistry[::TPBell.ARCH] <- { arch = ::TPBell.ARCH, enabled = ::TPBell.ENABLED, carry = 3 };

// Found in the levels (Taffer's Tools "Found in the Levels" part): now and then one turns up in a
// chest or beside loot. weight = how often, compared with the other tools; smin/smax = how many.
if (!("TPFindRegistry" in getroottable())) ::TPFindRegistry <- {};
if (::TPBell.ENABLED) ::TPFindRegistry[::TPBell.ARCH] <- { arch = ::TPBell.ARCH, name = ::TPBell.NAME, weight = 2, smin = 1, smax = 1 };

// Weapon Wheel+ (optional): put it on the tools wheel, after the Smoke Bomb / Flash Bomb.
if (!("TPWheelRegistry" in getroottable())) ::TPWheelRegistry <- {};
if (::TPBell.ENABLED) ::TPWheelRegistry["tp_decoybell"] <- {
    wheel = "tools", after = ["tp_smokebomb", "flashbomb"], key = "tp_decoybell", arch = ::TPBell.ARCH,
    label = ::TPBell.NAME, desc = ::TPBell.DESC
};

// On the bell itself (set by tp_decoybell.dml).
//   data: state (1 rolling, 2 ringing, 3 spent), dist (ft rolled), lx/ly (last position),
//         dx/dy (rolling direction), still, stuck, landed (ms), rung (ms), gen (timer chain)
class TPDecoyBellScript extends SqRootScript
{
    function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }
    function InInventory() { return Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, self); }

    // The physics slides it (frictionless, like the Flash Bomb); spin it to match, so it rolls.
    function Spin(vx, vy)
    {
        local r = ::TPBell.RADIUS;
        try { Property.Set(self, "PhysState", "Rot Velocity", vector(-vy / r, vx / r, 0.0)); }
        catch (e) {}
    }

    function OnBeginScript()
    {
        try { Physics.SubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
        // a saved game mid-roll or mid-ring: timers are saved, sounds aren't - restart the chain
        local st = Get("state", 0);
        if (st == 1 || st == 2) {
            local g = Get("gen", 0) + 1;
            SetData("gen", g);
            SetOneShotTimer("TPBellTick", ::TPBell.TICK, g);
        }
    }
    function OnEndScript()
    {
        try { Physics.UnsubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
    }
    function OnContained() { ::TPBell.ContainedMsg(self, message()); }   // picked up: from now on it's a bell to throw
    function OnDestroy() { ::TPBell.Forget(self); }   // gone without being picked up
    function OnCombine() { try { ::TPBell.Unplace(message().combiner); } catch (e) {} }   // a found one added to this stack

    function OnPhysCollision()
    {
        if (InInventory() || ::TPBell.IsPlaced(self)) return;   // carried, or left lying in the mission
        local other = message().collObj;
        if (other != 0 && other == ::TPBell.player) return;            // leaving the thrower's hand
        Bump();
        if (Get("state", 0) != 0) return;
        if (::TPNet.IsTwin(self)) return;      // co-op: the other player's bell rings where theirs stops (TPBellRingAt)
        // Landed: start rolling, away from the thrower
        local p = Object.Position(self), v = vector();
        try { Physics.GetVelocity(self, v); } catch (e) {}
        local hs = sqrt(v.x * v.x + v.y * v.y), dx = 0.0, dy = 0.0;
        if (hs > 0.5) { dx = v.x / hs; dy = v.y / hs; }
        else if (::TPBell.player > 0) {
            local pp = Object.Position(::TPBell.player), ex = p.x - pp.x, ey = p.y - pp.y, el = sqrt(ex * ex + ey * ey);
            if (el > 0.01) { dx = ex / el; dy = ey / el; }
        }
        SetData("state", 1);
        SetData("dist", 0.0);
        SetData("lx", p.x); SetData("ly", p.y);
        SetData("dx", dx); SetData("dy", dy);
        SetData("still", 0); SetData("stuck", 0);
        SetData("landed", Engine.SimTime());
        local g = Get("gen", 0) + 1;
        SetData("gen", g);
        SetOneShotTimer("TPBellTick", ::TPBell.TICK, g);
        ::TPBell.Dbg("bell " + self + " landed, rolling " + format("%.2f %.2f", dx, dy) + " at " + format("%.1f", hs) + " ft/s");
    }

    // A soft knock for the player when it hits something (guards don't hear it).
    function Bump()
    {
        if (::TPBell.BUMP_SOUND == "" || Get("state", 0) >= 2) return;
        local now = Engine.SimTime();
        if (now - Get("bumpAt", -100000) < ::TPBell.BUMP_GAP) return;
        local v = vector();
        try { Physics.GetVelocity(self, v); } catch (e) { return; }
        if (sqrt(v.x * v.x + v.y * v.y + v.z * v.z) < ::TPBell.BUMP_MIN_SPEED) return;
        SetData("bumpAt", now);
        try { Sound.PlayAtObject(self, ::TPBell.BUMP_SOUND, self); } catch (e) {}
    }

    // co-op, on a twin (or a stand-in): the thrower's bell stopped here and rings
    function OnTPBellRingAt()
    {
        if (Get("state", 0) >= 2 || InInventory()) return;
        local pos = ::TPNet.Vec(::TPNet.Words(message().data), 0);
        try { Object.Teleport(self, pos, Object.Facing(self)); Physics.SetVelocity(self, vector(0, 0, 0)); } catch (e) {}
        StartRinging();
        local g = Get("gen", 0) + 1;
        SetData("gen", g);
        SetOneShotTimer("TPBellTick", ::TPBell.TICK, g);
    }

    function OnTimer()
    {
        local m = message();
        if (m.name == "TPBellRing") { ::TPNet.Send("TPBellRing", m.data); return; }   // co-op repeat
        if (m.name != "TPBellTick" || m.data != Get("gen", 0)) return;
        local more = false;
        try { more = (Get("state", 0) == 1) ? Roll() : Ring(); } catch (e) { ::TPBell.Log("ERROR: " + e); }
        if (more) SetOneShotTimer("TPBellTick", ::TPBell.TICK, m.data);
    }

    // While rolling: keep it going along its direction (following it round bounces) until
    // it has covered the distance, then let it slow down; ring once it's still.
    function Roll()
    {
        local T = ::TPBell;
        if (InInventory()) {                  // picked up before it rang: it can be thrown again
            foreach (k in ["state", "dist", "lx", "ly", "dx", "dy", "still", "stuck", "landed"]) ClearData(k);
            return false;
        }
        local p = Object.Position(self), v = vector();
        try { Physics.GetVelocity(self, v); } catch (e) {}
        local mx = p.x - GetData("lx"), my = p.y - GetData("ly");
        local dist = GetData("dist") + sqrt(mx * mx + my * my);
        SetData("dist", dist); SetData("lx", p.x); SetData("ly", p.y);
        local hs = sqrt(v.x * v.x + v.y * v.y);
        local secs = (Engine.SimTime() - GetData("landed")) / 1000.0;
        if (dist < T.ROLL_DISTANCE && GetData("stuck") < T.STUCK_CHECKS) {
            // follow its actual direction (it changes when it bounces off a wall)
            local dx = GetData("dx"), dy = GetData("dy");
            if (hs > 1.0) { dx = v.x / hs; dy = v.y / hs; SetData("dx", dx); SetData("dy", dy); }
            SetData("stuck", (hs < 0.5) ? GetData("stuck") + 1 : 0);
            local sp = (hs > T.ROLL_SPEED) ? hs : T.ROLL_SPEED;
            Physics.SetVelocity(self, vector(dx * sp, dy * sp, v.z));
            Spin(dx * sp, dy * sp);
            T.Dbg("bell " + self + " rolling: " + format("%.1f", dist) + " ft, " + format("%.1f", hs) + " ft/s");
        } else {
            // its roll is over: slow it down, and ring once it has stopped
            if (hs > 0.05) {
                Physics.SetVelocity(self, vector(v.x * T.BRAKE, v.y * T.BRAKE, v.z));
                Spin(v.x * T.BRAKE, v.y * T.BRAKE);
            } else Spin(0.0, 0.0);
            local speed = sqrt(v.x * v.x + v.y * v.y + v.z * v.z);
            local still = (speed < T.STILL_SPEED) ? GetData("still") + 1 : 0;
            SetData("still", still);
            if (still >= T.STILL_CHECKS || secs > T.ROLL_TIMEOUT) {
                T.Dbg("bell " + self + " stopped after " + format("%.1f", dist) + " ft, " + format("%.1f", secs) + " s");
                StartRinging();
                return true;
            }
        }
        if (secs > T.ROLL_TIMEOUT) { StartRinging(); return true; }
        return true;
    }

    function StartRinging()
    {
        local T = ::TPBell;
        SetData("state", 2);
        SetData("rung", Engine.SimTime());
        SetData("lured", -1);
        // spent: stays where it stopped, and can't be picked up
        try { Property.Set(self, "FrobInfo", "World Action", 8); } catch (e) {}   // 8 = Ignore
        try {
            Physics.SetVelocity(self, vector(0, 0, 0));
            Physics.ControlCurrentPosition(self);
            Physics.ControlCurrentRotation(self);
        } catch (e) { T.Dbg("couldn't settle the bell: " + e); }
        if (T.RING_SOUND != "") {
            local ok = false;
            try { ok = Sound.PlayAtObject(self, T.RING_SOUND, self); } catch (e) {}
            T.Dbg("bell " + self + " rings (" + T.RING_SOUND + " -> " + ok + ")");
        }
        // co-op: our own bell - the other copy's twin rings here too
        if (::TPNet.On() && !::TPNet.IsTwin(self))
            ::TPNet.SendEvent(this, "TPBellRing", self + " " + Engine.SimTime() + " " + ::TPNet.VecText(Object.Position(self)));
    }

    // While ringing: call the guards every LURE_EVERY seconds; spent at the end.
    function Ring()
    {
        local T = ::TPBell;
        local t = (Engine.SimTime() - GetData("rung")) / 1000.0;
        if (t >= T.RING_SECONDS) {
            SetData("state", 3);
            T.Dbg("bell " + self + " is spent");
            return false;
        }
        local n = (t / T.LURE_EVERY).tointeger();
        if (n > GetData("lured")) { SetData("lured", n); T.Lure(self); }
        return true;
    }
}

// On the player (set by tp_decoybell.dml via metaproperty TP_BellMP).
class TPBellCtl extends SqRootScript
{
    constructor()
    {
        try {
            ::TPBell.player = self;
            if (!::TPBell.EnsureArchetype()) ::TPBell.Log("ERROR: archetype " + ::TPBell.ARCH + " missing - is tp_decoybell.dml loaded?");
            ::TPBell.StockRegular();
        } catch (e) { ::TPBell.Log("ERROR: " + e); }
    }
    function OnBeginScript() { ::TPBell.player = self; }
}

// On every avatar (tp_decoybell.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPBellNet extends SqRootScript
{
    function OnTPBellRing() { try { ::TPBell.NetRing(this, message().data); } catch (e) { ::TPBell.Log("ERROR (co-op bell): " + e); } }
}

try { ::TPBell.EnsureArchetype(); } catch (e) {}
::TPBell.Log("Decoy Bell v" + ::TPBell.VERSION + " loaded");
if (!::TPBell.ENABLED) ::TPBell.Log("switched off in the settings file");
