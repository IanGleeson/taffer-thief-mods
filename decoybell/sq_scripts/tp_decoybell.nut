// ============================================================================
//  Decoy Bell  v1.2.0
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A brass ball like a sleigh bell, with a little clockwork striker inside.
//  Throw it (like a Flash Bomb) and it rolls a long way - about 40 ft on a flat
//  floor, bouncing off walls - without a sound a guard would notice (you hear
//  it land, roll and knock, from our own sound files, which guards never
//  hear). When it lands, "Decoy Bell: Ring" goes into your hand; once the bell is
//  at rest, using that rings it for a few seconds (asked for while it still
//  rolls, it rings as it stops): guards who hear it come to investigate the
//  spot, the way they do for a Noisemaker arrow. It rings `rings` times (1 by
//  default), then it's spent; once it has rung it can't be picked up again.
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

    VERSION = "1.2.0"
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
        rings          = ["RINGS", "int", 1, 20]
        ringOnStop     = ["RING_ON_STOP", "bool"]
        lureEvery      = ["LURE_EVERY", "num", 0.5, 60]
        lureSchema     = ["LURE_SCHEMA", "text"]
        lureReach      = ["LURE_REACH", "num", 0.5, 8]
        ringSound      = ["RING_SOUND", "text"]
        bumpSound      = ["BUMP_SOUND", "text"]
        landSound      = ["LAND_SOUND", "text"]
        rollSound      = ["ROLL_SOUND", "text"]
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
    RING_SECONDS  = 4.0      // how long the clockwork rings each time (= the sound's length)
    RINGS         = 1        // how many times a bell can be rung (with 'Decoy Bell: Ring') before it's spent
    RING_ON_STOP  = false    // true: it rings by itself as soon as it stops (its first ring), as before 1.2
    LURE_EVERY    = 2.0      // guards are called this often while it rings
    LURE_SCHEMA   = "noisemaker"   // the game sound guards react to (started and silenced at once)
    LURE_REACH    = 2.0            // how far guards hear it: the sound's attenuation factor (SchAttFac) for the call;
                                   // 1 = the Noisemaker sound's own reach (about 30 ft down an open street), 2 = 40 ft and more
    RING_SOUND    = "tpbell_ring"  // what you hear (snd/SFX/tpbell_ring.ogg); "" = none
    BUMP_SOUND    = "tpbell_bump"  // soft knock when it hits something (you only); "" = none
    LAND_SOUND    = "tpbell_land"  // thud as it lands (you only); "" = none
    ROLL_SOUND    = "tpbell_roll"  // quiet rumble and rattle while it rolls (you only); "" = none
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, bells per offer
    DEBUG         = false

    ARCH  = "TP_DecoyBell"
    MODEL = "tpbell"         // obj/tpbell.bin (+ obj/txt16/TPbell.png)
    NAME  = "Decoy Bell"
    RING_ARCH = "TP_BellRing"             // "Decoy Bell: Ring": carried while one of your bells is out and can still ring
    RING_NAME = "Decoy Bell: Ring"
    RING_DESC = "Set off the clockwork in your Decoy Bell. It rings for a few seconds, and guards who hear it come to look."
    DESC  = "A brass bell-ball with a clockwork striker. Throw it and it rolls a long way without a sound. Once it has stopped, use 'Decoy Bell: Ring' to set it ringing for a few seconds, and guards who hear it come to investigate. Single use."

    QV_STOCKED = "tp_bell_stocked"     // mission: regular shop stocked
    SHOP_NAME  = "TP_Bell_Shop"   // the regular shop's object
    SHOP_NOUN  = "decoy bells"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    TICK       = 0.1                   // seconds between roll updates
    STILL_SPEED  = 0.6                 // ft/s: slower than this counts as stopped...
    STILL_CHECKS = 3                   // ...for this many updates in a row
    BRAKE        = 0.8                 // after its roll: speed kept per update (it slows to a stop)
    STUCK_CHECKS = 6                   // pushed but not moving this many updates: it's stuck
    ROLL_TIMEOUT = 20.0                // seconds after landing it rings anyway
    BUMP_MIN_SPEED = 3.0               // ft/s change needed for a knock
    BUMP_GAP     = 250                 // ms between knocks
    ROLL_GAP     = 460                 // ms: the rolling sound is played again this often (it's 0.5 s long)
    ROLL_MIN_SPEED = 2.0               // ft/s: slower than this it rolls without a sound
    RADIUS       = 0.21                // ft: the ball (its spin matches its speed)

    player = 0

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetype itself is created by tp_decoybell.dml) --
    // every load: a saved game restores the archetype as it was when saved
    function EnsureArchetype()
    {
        // Thrown like the Flash Bomb (Grenadz, its parent, does the throwing) with its physics
        // (a frictionless, bouncy sphere) - but not built on the Flash Bomb (the remaster's own
        // tools wheel would count it in the Flash Bomb's slot).
        local a = SetupArch("TPDecoyBell", "Flashbomb", ["PhysAttr"]);
        if (a == 0) return false;
        try { Property.Set(a, "PhysAttr", "Elasticity", 0.5); } catch (e) { Dbg("elasticity: " + e); }
        Property.SetSimple(a, "CollisionType", 9);   // bounce, "no collision sound"...
        // ...which the game's guards still hear: they react to every collision sound the game
        // has (all are "anomalies"). No collision sound is made for the "Flesh" material, so
        // the bell lands and bounces unheard by guards (the player hears our own soft knock).
        Property.SetSimple(a, "Class Tags", "Material Flesh");
        // "Decoy Bell: Ring": the bell's look, can't be dropped, "use" runs its script
        local r = Object.Named(RING_ARCH);
        if (r == 0) return false;
        Property.SetSimple(r, "ModelName", MODEL);
        Property.SetSimple(r, "GameName", "@tp: \"" + RING_NAME + "\"");
        Property.SetSimple(r, "GameDesc", "@tp: \"" + RING_DESC + "\"");
        try { Property.Set(r, "FrobInfo", "World Action", 0); } catch (e) { Quiet(e, __WHERE__); }
        try { Property.Set(r, "FrobInfo", "Inv Action", 2); } catch (e) { Quiet(e, __WHERE__); }
        try { Property.SetSimple(r, "NoDrop", true); } catch (e) { Quiet(e, __WHERE__); }
        Property.SetSimple(r, "CombineType", "TPBellRing");
        return true;
    }

    // ---- Ringing on command ------------------------------------------------------------------
    // Your bells that are out and can still ring: id -> { st (1 rolling, 4 waiting), at (landing time) }.
    // Each bell keeps its own entry up to date (Note); the other player's bells in co-op are never in it.
    out = {}
    ready = false        // set once the bells have noted themselves after a load (until then the token is left alone)
    function Live()
    {
        local a = Object.Named(ARCH), gone = [];
        foreach (o, _ in out)
            if (!Object.Exists(o) || a == 0 || !Object.InheritsFrom(o, a) || Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, o)) gone.append(o);
        foreach (o in gone) delete out[o];
        return out;
    }
    function Tokens()
    {
        local t = [], a = Object.Named(RING_ARCH);
        if (player == 0 || a == 0) return t;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, 0)) {
            local o = sLink(l).dest;
            if (Object.InheritsFrom(o, a)) t.append(o);
        }
        return t;
    }
    // The token is carried exactly while one of your bells is out and can still ring.
    function SyncToken()
    {
        if (player == 0 || !ready) return 0;
        local t = Tokens(), want = Live().len() > 0;
        if (want && t.len() == 0) {
            local o = Object.Create(Object.Named(RING_ARCH));
            PutIn(o, player);
            return o;
        }
        if (!want && t.len() > 0) {
            // the Ring was in your hand: your other bells take its place
            local held = 0;
            try { held = DarkUI.InvItem(); } catch (e) { Quiet(e, __WHERE__); }
            foreach (o in t) Object.Destroy(o);
            if (t.find(held) != null) {
                local a = Object.Named(ARCH);
                foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, 0)) {
                    local o = sLink(l).dest;
                    if (a != 0 && Object.InheritsFrom(o, a)) { try { DarkUI.InvSelect(o); } catch (e) { Quiet(e, __WHERE__); } break; }
                }
            }
        }
        else for (local i = 1; i < t.len(); i++) Object.Destroy(t[i]);
        return 0;
    }
    function SelectToken()
    {
        local t = Tokens();
        if (t.len() > 0) try { DarkUI.InvSelect(t[0]); } catch (e) { Dbg("select ring: " + e); }
    }
    // Used: the waiting bell thrown last rings; else the rolling one thrown last rings once it stops.
    function RingNext(script)
    {
        local best = 0, bestAt = -1, roll = 0, rollAt = -1;
        foreach (o, e in Live()) {
            if (e.st == 4 && e.at > bestAt) { best = o; bestAt = e.at; }
            if (e.st == 1 && e.at > rollAt) { roll = o; rollAt = e.at; }
        }
        if (best == 0) best = roll;
        if (best == 0) {
            local ringing = false;
            foreach (o, e in out) if (e.st == 2) ringing = true;
            DarkUI.TextMessage(ringing ? "Your bell is still ringing." : "None of your bells can ring now.", 0, 2000);
            SyncToken();
            return;
        }
        script.SendMessage(best, "TPBellRingNow");
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- Creatures in its way ----------------------------------------------------
    // The engine gives a creature collision spheres at its body and head only, so a ball rolling
    // on the floor passes through a guard's legs. While it rolls, the bell checks the creatures
    // near its next step itself and bounces off them like off a wall (silently, like its other bumps).
    CREATURE_R  = 1.2      // ft: a creature's reach around its middle, at floor level
    creatures   = []       // ids, listed when a bell lands or a save is loaded mid-roll (the shared
                           // list, at most 10 s old: creatures come and go, co-op avatars, spawns)

    function ListCreatures()
    {
        creatures = Objects("Creature", 10.0);
        Dbg("creatures in the mission: " + creatures.len());
    }

    // The creature the bell runs into during its next step (from p, moving at v for one tick), or null:
    // [id, nx, ny] with n the flat direction from the creature to the bell.
    function CreatureAhead(bell, p, v)
    {
        local sx = v.x * TICK, sy = v.y * TICK, sl = sx * sx + sy * sy, reach = CREATURE_R + RADIUS;
        foreach (c in creatures) {
            if (c == bell || c == player || !Object.Exists(c)) continue;
            local q = Object.Position(c), dz = p.z - q.z;
            if (dz < -4.5 || dz > 2.5) continue;               // its middle is about 3 ft above its feet
            local qx = q.x - p.x, qy = q.y - p.y;
            if (qx * qx + qy * qy > 100.0) continue;
            if (qx * v.x + qy * v.y <= 0) continue;            // moving away from it
            local t = (sl > 0.0001) ? (qx * sx + qy * sy) / sl : 0.0;
            if (t < 0) t = 0.0; else if (t > 1) t = 1.0;
            local ex = qx - sx * t, ey = qy - sy * t;
            if (ex * ex + ey * ey > reach * reach) continue;
            local nx = -qx, ny = -qy, nl = sqrt(nx * nx + ny * ny);
            if (nl < 0.01) { local vl = sqrt(v.x * v.x + v.y * v.y); nx = -v.x / vl; ny = -v.y / vl; } else { nx /= nl; ny /= nl; }
            return [c, nx, ny];
        }
        return null;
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
        // Its reach: the schema's attenuation factor (SchAttFac, higher = heard further) is set for this one call and put
        // back at once, so the game's own Noisemaker arrows are unchanged. Verified (2026-12-18, Bafford street): the
        // sound alone reaches a guard 30 ft away but not 35-39 ft; with 2 (or 4) a guard 39 ft away comes.
        local had = false, old = null, set = false;
        if (LURE_REACH != 1.0) try {
            had = Property.PossessedSimple(s, "SchAttFac");   // its own value, not one it inherits
            if (had) old = Property.Get(s, "SchAttFac");
            Property.SetSimple(s, "SchAttFac", LURE_REACH);
            set = true;
        } catch (e) { Dbg("lure reach: " + e); }
        try { ok = Sound.PlaySchemaAtObject(cb, s, bell); } catch (e) { Dbg("lure failed: " + e); }
        try { Sound.HaltSchema(bell, LURE_SCHEMA, cb); } catch (e) { Dbg("lure halt failed: " + e); }
        if (set) try { if (had) Property.SetSimple(s, "SchAttFac", old); else Property.Remove(s, "SchAttFac"); } catch (e) { Log("ERROR putting back the lure sound's reach: " + e); }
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
        local twin = ::TPNet.Twin(p[0].tointeger(), Object.Named(ARCH), script.self);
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
    local cfg = ::TPConfig.Load("[" + ::TPBell.TAG + "]", ::TPConfig.Root(), "tp_decoybell.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPBell.TAG + "]", ::TPBell, ::TPBell.SETTINGS, cfg.settings);
    local T = ::TPBell;
    T.ApplyMarket();
}

// The family's lists: Black Market offers (cheaper once the regular shop sells them), carried to the next
// mission by Persistent Equipment (at most 3), found in the levels (weight 2, one at a time), and
// on Weapon Wheel+'s tools wheel after the Smoke Bomb (or the Flash Bomb).
::TPBell.RegisterTool(3, [2, 1, 1], { wheel = "tools", after = ["tp_smokebomb", "flashbomb"], key = "tp_decoybell", works = [2, 1, 2], arch = [::TPBell.ARCH, ::TPBell.RING_ARCH] });

// On the bell itself (set by tp_decoybell.dml).
//   data: state (1 rolling, 2 ringing, 3 spent, 4 waiting to be rung), dist (ft rolled), lx/ly (last
//         position), dx/dy (rolling direction), still, stuck, landed (ms), rung (ms), ringsLeft,
//         queued (rung while rolling: rings when it stops), gen (timer chain), thud (co-op twin: its
//         landing thud played; it never rolls)
class TPDecoyBellScript extends ::TPItemScript
{
    // The physics slides it (frictionless, like the Flash Bomb); spin it to match, so it rolls.
    function Spin(vx, vy)
    {
        local r = ::TPBell.RADIUS;
        try { Property.Set(self, "PhysState", "Rot Velocity", vector(-vy / r, vx / r, 0.0)); }
        catch (e) { ::TPBell.Quiet(e, __WHERE__); }
    }

    function OnBeginScript()
    {
        HearCollisions(true);
        // a saved game mid-roll or mid-ring: timers are saved, the creature list and sounds
        // aren't - list the creatures again (or it rolls through guards' legs), ring again, and
        // restart the chain
        local st = Get("state", 0);
        if (st == 1) ::TPBell.ListCreatures();
        if (st == 2) RingSound();
        if (st == 1 || st == 2) StartChain("gen", "TPBellTick", ::TPBell.TICK);
        Note();
    }
    // Keeps this bell's entry in ::TPBell.out (and so the Ring token) in step with its state.
    function Note()
    {
        local T = ::TPBell, st = Get("state", 0);
        local live = st == 1 || st == 4 || (st == 2 && Get("ringsLeft", 0) > 0);   // (ringing with rings left: the token stays)
        if (!::TPNet.IsTwin(self) && !InInventory() && live) { T.out[self] <- { st = st, at = Get("landed", 0) }; }
        else if (self in T.out) { delete T.out[self]; }
        T.SyncToken();
    }
    function OnTPBellNote() { Note(); }
    // 'Decoy Bell: Ring' was used and chose this bell
    function OnTPBellRingNow()
    {
        local st = Get("state", 0);
        if (st == 4) { StartRinging(); StartChain("gen", "TPBellTick", ::TPBell.TICK); return; }
        if (st == 1) {
            SetData("queued", 1);
            DarkUI.TextMessage("Your bell will ring when it stops rolling.", 0, 2000);
            return;
        }
        Note();
    }
    function OnDestroy() { ::TPCommon.Forget(self); if (self in ::TPBell.out) { delete ::TPBell.out[self]; ::TPBell.SyncToken(); } }
    function OnEndScript() { HearCollisions(false); }

    function OnPhysCollision()
    {
        if (InInventory() || ::TPBell.IsPlaced(self)) return;   // carried, or left lying in the mission
        local other = message().collObj;
        if (::TPBell.IsThrower(other)) return;                          // leaving the thrower's hand
        if (Get("state", 0) != 0 || IsDataSet("thud")) { Bump(); return; }
        Land();
        if (::TPNet.IsTwin(self)) {
            SetData("thud", 1);
            // it lies where it landed while the thrower's bell rolls and waits: not one to pick up (a second bell)
            try { Property.Set(self, "FrobInfo", "World Action", 8); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
            return;
        }   // co-op: the other player's bell rings where theirs stops (TPBellRingAt)
        // Landed: start rolling, away from the thrower
        local p = Object.Position(self), v = vector();
        try { Physics.GetVelocity(self, v); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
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
        SetData("ringsLeft", ::TPBell.RINGS);
        ::TPBell.ListCreatures();
        StartChain("gen", "TPBellTick", ::TPBell.TICK);
        Note();
        ::TPBell.SelectToken();                           // the Ring goes in your hand, ready to use
        ::TPBell.Dbg("bell " + self + " landed, rolling " + format("%.2f %.2f", dx, dy) + " at " + format("%.1f", hs) + " ft/s");
    }

    // The thud as it lands, for the player (guards never hear our own sound files).
    function Land()
    {
        SetData("bumpAt", Engine.SimTime());          // (no knock on top of it)
        if (::TPBell.LAND_SOUND != "") try { Sound.PlayAtObject(self, ::TPBell.LAND_SOUND, self); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
    }
    // The rolling sound, played again as each one runs out while it still rolls fast enough.
    function RollSound(hs)
    {
        if (::TPBell.ROLL_SOUND == "" || hs < ::TPBell.ROLL_MIN_SPEED) return;
        local now = Engine.SimTime();
        if (now - Get("rollAt", -100000) < ::TPBell.ROLL_GAP) return;
        SetData("rollAt", now);
        try { Sound.PlayAtObject(self, ::TPBell.ROLL_SOUND, self); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
    }

    // A soft knock for the player when it hits something (guards don't hear it).
    function Bump()
    {
        if (::TPBell.BUMP_SOUND == "" || Get("state", 0) >= 2) return;
        local now = Engine.SimTime();
        if (now - Get("bumpAt", -100000) < ::TPBell.BUMP_GAP) return;
        local v = vector();
        try { Physics.GetVelocity(self, v); } catch (e) { ::TPBell.Quiet(e, __WHERE__); return; }
        if (sqrt(v.x * v.x + v.y * v.y + v.z * v.z) < ::TPBell.BUMP_MIN_SPEED) return;
        SetData("bumpAt", now);
        try { Sound.PlayAtObject(self, ::TPBell.BUMP_SOUND, self); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
    }

    // co-op, on a twin (or a stand-in): the thrower's bell stopped here and rings
    function OnTPBellRingAt()
    {
        if (Get("state", 0) == 2 || InInventory()) return;   // (rung again later, with rings over 1: rings again)
        local pos = ::TPNet.Vec(::TPNet.Words(message().data), 0);
        try { Object.Teleport(self, pos, Object.Facing(self)); Physics.SetVelocity(self, vector(0, 0, 0)); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
        StartRinging();
        StartChain("gen", "TPBellTick", ::TPBell.TICK);
    }
    // picked up (a co-op twin too): it lands again with a thud next time
    function OnContained()
    {
        ::TPCommon.ContainedMsg(self, message());
        try { local ev = message().event; if (ev == eContainsEvent.kContainQueryAdd || ev == eContainsEvent.kContainQueryCombine) return; } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
        if (IsDataSet("thud")) ClearData("thud");
        local st = Get("state", 0);
        if (st == 1 || st == 4) {   // picked up before it rang: a fresh bell again (and its roll timer stops)
            foreach (k in ["state", "dist", "lx", "ly", "dx", "dy", "still", "stuck", "landed", "ringsLeft", "queued"]) if (IsDataSet(k)) ClearData(k);
            NewChain("gen");
        }
        Note();
    }

    function OnTimer()
    {
        local m = message();
        if (m.name != "TPBellTick" || !ChainOK("gen", m.data)) return;
        local more = false;
        local st = Get("state", 0);
        try { more = (st == 1) ? Roll() : ((st == 2) ? Ring() : false); } catch (e) { ::TPBell.Log("ERROR: " + e); }
        if (more) SetOneShotTimer("TPBellTick", ::TPBell.TICK, m.data);
    }

    // While rolling: keep it going along its direction (following it round bounces) until
    // it has covered the distance, then let it slow down; ring once it's still.
    function Roll()
    {
        local T = ::TPBell;
        if (InInventory()) {                  // picked up before it rang: it can be thrown again
            foreach (k in ["state", "dist", "lx", "ly", "dx", "dy", "still", "stuck", "landed", "ringsLeft", "queued"]) if (IsDataSet(k)) ClearData(k);
            Note();
            return false;
        }
        local p = Object.Position(self), v = vector();
        try { Physics.GetVelocity(self, v); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
        local mx = p.x - GetData("lx"), my = p.y - GetData("ly");
        local dist = GetData("dist") + sqrt(mx * mx + my * my);
        SetData("dist", dist); SetData("lx", p.x); SetData("ly", p.y);
        local hs = sqrt(v.x * v.x + v.y * v.y);
        local secs = (Engine.SimTime() - GetData("landed")) / 1000.0;
        RollSound(hs);
        if (hs > 0.5) {   // a creature in the way: bounce off it (half the speed, like its walls)
            local hit = T.CreatureAhead(self, p, v);
            if (hit != null) {
                local vn = v.x * hit[1] + v.y * hit[2], rx = (v.x - 2 * vn * hit[1]) * 0.5, ry = (v.y - 2 * vn * hit[2]) * 0.5;
                local rl = sqrt(rx * rx + ry * ry);
                if (rl > 0.01) { SetData("dx", rx / rl); SetData("dy", ry / rl); }
                Bump();
                Physics.SetVelocity(self, vector(rx, ry, v.z));
                Spin(rx, ry);
                SetData("stuck", 0);
                T.Dbg("bell " + self + " bounced off creature " + hit[0]);
                return true;
            }
        }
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
                return Stopped();
            }
        }
        if (secs > T.ROLL_TIMEOUT) return Stopped();
        return true;
    }

    // Still: it rings now if a ring was asked for while it rolled (or ringOnStop), else it waits for one.
    function Stopped()
    {
        if (IsDataSet("queued") || ::TPBell.RING_ON_STOP) { StartRinging(); return true; }
        SetData("state", 4);
        Note();
        ::TPBell.Dbg("bell " + self + " waits to be rung (" + Get("ringsLeft", 1) + " left)");
        return false;
    }

    function StartRinging()
    {
        local T = ::TPBell;
        SetData("state", 2);
        SetData("rung", Engine.SimTime());
        SetData("lured", -1);
        SetData("ringsLeft", Get("ringsLeft", 1) - 1);
        if (IsDataSet("queued")) ClearData("queued");
        Note();
        // spent: stays where it stopped, and can't be picked up
        try { Property.Set(self, "FrobInfo", "World Action", 8); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }   // 8 = Ignore
        try {
            Physics.SetVelocity(self, vector(0, 0, 0));
            Physics.ControlCurrentPosition(self);
            Physics.ControlCurrentRotation(self);
        } catch (e) { T.Dbg("couldn't settle the bell: " + e); }
        RingSound();
        // co-op: our own bell - the other copy's twin rings here too
        if (::TPNet.On() && !::TPNet.IsTwin(self))
            ::TPNet.SendEvent(this, "TPBellRing", self + " " + Engine.SimTime() + " " + ::TPNet.VecText(Object.Position(self)));
    }

    // The ring the player hears (from the start: a sample can't be started part-way through).
    function RingSound()
    {
        local T = ::TPBell;
        if (T.RING_SOUND == "") return;
        local ok = false;
        try { ok = Sound.PlayAtObject(self, T.RING_SOUND, self); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
        T.Dbg("bell " + self + " rings (" + T.RING_SOUND + " -> " + ok + ")");
    }

    // While ringing: call the guards every LURE_EVERY seconds; spent at the end.
    function Ring()
    {
        local T = ::TPBell;
        local t = (Engine.SimTime() - GetData("rung")) / 1000.0;
        if (t >= T.RING_SECONDS) {
            local left = Get("ringsLeft", 0);
            SetData("state", (left > 0 && !::TPNet.IsTwin(self)) ? 4 : 3);
            Note();
            T.Dbg("bell " + self + ((left > 0) ? " can ring " + left + " more time(s)" : " is spent"));
            return false;
        }
        local n = (t / T.LURE_EVERY).tointeger();
        if (n > GetData("lured")) { SetData("lured", n); T.Lure(self); }
        return true;
    }
}

// On the Ring token: use it to ring your bell.
class TPBellRingScript extends SqRootScript
{
    function OnFrobInvBegin() { try { ::TPBell.RingNext(this); } catch (e) { ::TPBell.Log("ERROR: " + e); } }
}

// On the player (set by tp_decoybell.dml via metaproperty TP_BellMP).
class TPBellCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPBell.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPBell.player = self;
            if (!::TPBell.EnsureArchetype()) ::TPBell.Log("ERROR: archetype " + ::TPBell.ARCH + " missing - is tp_decoybell.dml loaded?");
            ::TPBell.StockRegular();
        } catch (e) { ::TPBell.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();
        ::TPBell.player = self;
        ::TPBell.out = {};                        // a saved game: every bell notes itself again
        ::TPBell.ready = false;                   // (the token is left as saved until they have)
        SetOneShotTimer("TPBellNoteAll", 0.3);
    }
    function OnTimer()
    {
        if (message().name != "TPBellNoteAll") return;
        try {
            foreach (o in ::TPBell.Objects(::TPBell.ARCH)) if (Object.Exists(o)) SendMessage(o, "TPBellNote");
            ::TPBell.ready = true;
            ::TPBell.SyncToken();
        } catch (e) { ::TPBell.Log("ERROR: " + e); }
    }
}

// On every avatar (tp_decoybell.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPBellNet extends SqRootScript
{
    function OnTPBellRing() { try { ::TPBell.NetRing(this, message().data); } catch (e) { ::TPBell.Log("ERROR (co-op bell): " + e); } }
}

try { ::TPBell.EnsureArchetype(); } catch (e) { ::TPBell.Quiet(e, __WHERE__); }
::TPBell.Log("Decoy Bell v" + ::TPBell.VERSION + " loaded");
if (!::TPBell.ENABLED) ::TPBell.Log("switched off in the settings file");
