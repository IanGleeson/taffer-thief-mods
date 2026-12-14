// ============================================================================
//  Smoke Bombs  v1.0.6
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A thrown bomb that rolls to a stop and bursts into a smoke cloud for 10
//  seconds. Guards can't see into, out of, or through the cloud, and standing
//  in it counts as standing in darkness (the light gem shows it) - so a guard
//  right next to you can still notice you, as in a dark corner. It hides you
//  rather than disabling them, and they can still hear you.
//
//  Sold in the regular shop from Down in the Bonehoard. If the Black Market
//  mod is installed it can also offer them earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPSmoke <- {

    VERSION = "1.0.6"
    TAG     = "SmokeBombs"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_smokebombs.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        seconds        = ["DURATION", "num", 1, 300]
        radius         = ["RADIUS", "num", 1, 30]
        height         = ["HEIGHT", "num", 1, 30]
        blindsFrom     = ["CLOSE_RANGE", "num", 0, 50]
        rollTimeout    = ["ROLL_TIMEOUT", "num", 0.5, 30]
        burstSound     = ["BURST_SOUND", "text"]
        particles      = ["FX_COUNT", "int", 10, 1000]
        particleSize   = ["FX_SIZE", "num", 0.2, 10]
        particleAlpha  = ["FX_ALPHA", "int", 0, 255]
        particlesLit   = ["FX_LIT", "bool"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings ----------------------------------------------------------
    PRICE         = 175
    REGULAR_FROM  = 4      // campaign position where the regular shop starts selling them
    REGULAR_STACK = 2
    DURATION      = 10.0   // seconds the cloud lasts
    FADE_OUT      = 4.0    // seconds the smoke takes to thin away, centred on the end (it used to vanish at once)
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, bombs per offer
    RADIUS        = 4.0    // feet: the cloud is a cylinder ~8 ft across...
    HEIGHT        = 7.0    // ...from the floor to 7 ft up
    STILL_SPEED   = 0.6    // ft/s: below this the bomb counts as having stopped rolling
    STILL_CHECKS  = 2      // ...for this many checks in a row (checked every 0.2 s)
    ROLL_TIMEOUT  = 4.0    // seconds after landing it bursts anyway
    BURST_SOUND   = "steam_puff"   // sound schema played when the cloud forms ("" = none)
    AI_RANGE      = 80.0   // only guards within this distance are considered
    TICK          = 0.25   // seconds between updates
    BLIND_VISION  = 0      // AI_Vision value while a guard's view is blocked
    CLOSE_RANGE   = 5.0    // feet: closer than this the smoke doesn't blind a guard -
                           // normal (darkness) rules apply, so he can notice you up close
    DEBUG         = false

    // The cloud is a few big emitters of large, soft smoke particles (our own
    // texture, bitmap/TPsmk*.png) - a centre one and four around it, each
    // filling a ball EMIT_TOP/2 ft across its middle, centred EMIT_TOP/2 ft up
    // (a ball thins out towards its edge; the boxes used before showed flat sides).
    // EMIT_HALF: the box the engine falls back to (unused while the ball works).
    EMITTERS  = [ [0.0, 0.0, 0.1, 0], [1.5, 1.5, 0.1, 0], [-1.5, 1.5, 0.1, 0], [1.5, -1.5, 0.1, 0], [-1.5, -1.5, 0.1, 0] ]
    EMIT_HALF = 1.8
    EMIT_TOP  = 4.8
    // Look of the particles
    FX_BITMAP     = "TPsmk"
    FX_COUNT      = 180     // particles per emitter position (shared by its LAYERS emitters)
    LAYERS        = 8       // emitters per position: one layer of them goes at a time while the cloud thins away
    FX_SIZE       = 2.2     // feet
    FX_GROW       = 0.25    // growth per second
    FX_LIFE_MIN   = 3.0
    FX_LIFE_MAX   = 4.0
    FX_ALPHA      = 110     // 0-255
    FX_FRAME_TIME = 0.3     // seconds per animation frame (16 frames in a loop)
    FX_RISE       = 0.2     // gentle upward drift
    FX_LIT        = false   // true = lit by the level (darker in dark places)

    ARCH      = "TP_SmokeBomb"
    MODEL     = "tpsmkpot"      // obj/tpsmkpot.bin (+ obj/txt16/TPsmkpot.png)
    PUFF_ARCH = "TP_SmokeCloudFX"
    NAME      = "Smoke Bomb"
    DESC      = "Bursts into a thick cloud of smoke. For {time} guards can't see into, out of or through it, and inside it you're as hidden as in a dark corner. They can still hear you, and spot you up close."
    // the description's {time}, from the settings (Fill in tp_common.nut)
    function TextValues() { return { time = TimeWords(DURATION) }; }

    QV_STOCKED = "tp_smoke_stocked"   // mission: regular shop stocked
    SHOP_NAME  = "TP_Smoke_Shop"   // the regular shop's object
    SHOP_NOUN  = "smoke bombs"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")

    // Runtime state (also saved on the player via SetData, see TPSmokeCtl)
    player  = 0
    clouds  = []    // { x, y, z, t0 (ms), puff (archetype name), objs [emitter ids] }
    fading  = []    // clouds whose time is up: smoke still thinning away, no longer hiding anyone
    blinded = {}    // AI -> { had = bool (owned an AI_Vision setting), v = original value }
    ais     = []    // candidate AIs near active clouds
    hidden  = null  // while the player stands in smoke: { had = bool, v = { field: value } } (original AI_VisCtrl)

    // ---- Utilities ---------------------------------------------------------
    function Now() { return Engine.SimTime(); }   // milliseconds of game time




    function Dist2(ax, ay, az, bx, by, bz)
    {
        local dx = ax - bx, dy = ay - by, dz = az - bz;
        return dx * dx + dy * dy + dz * dz;
    }

    function Split(s, sep)   // sep: single character; skips empty parts
    {
        local out = [], cur = "";
        foreach (ch in s) {
            if (ch == sep) { if (cur.len() > 0) out.append(cur); cur = ""; }
            else cur += ch.tochar();
        }
        if (cur.len() > 0) out.append(cur);
        return out;
    }

    // ---- Archetype setup (created by tp_smokebombs.dml) ----------------------
    function EnsureArchetypes()
    {
        local a = Object.Named(ARCH), p = Object.Named(PUFF_ARCH);
        if (a == 0 || p == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);       // our clay pot (obj/tpsmkpot.bin)
        SetShopProps(a);                   // name, description (with its price) and price
        // (all of this every load too: a save made with an older version restores old values)
        ConfigureSmokeFX(p);
        // Bomb: a grenade like the Flash Bomb (throwing and the tools/items family come from
        // Grenadz, its parent), with the Flash Bomb's impact sounds and physics (so it bounces
        // and rolls the same) - but NOT built on the Flash Bomb: the remaster's own tools
        // wheel would count and pick Smoke Bombs in its Flash Bomb slot.
        local fb = Object.Named("Flashbomb");
        foreach (prop in ["Class Tags", "PhysAttr"]) {
            try { if (fb != 0 && Property.Possessed(fb, prop)) Property.CopyFrom(a, prop, fb); }
            catch (e) { Dbg("copy " + prop + " failed: " + e); }
        }
        // ...with its own name, price and stacking (so it never merges with flash bombs).
        Property.SetSimple(a, "CombineType", "TPSmokeBomb");
        Property.SetSimple(a, "CollisionType", 1);   // bounce, don't self-destroy (= no flash)
        return true;
    }

    function SetP(o, prop, field, val)
    {
        if (!Property.Possessed(o, prop)) Property.Add(o, prop);
        Property.SetLocal(o, prop, field, val);
    }
    function SFloat(v) { return (65534 * v).tointeger(); }   // the engine's "sfloat" fields

    // Particle emitter set up from scratch, the way ThiefEE builds its effects.
    function ConfigureSmokeFX(o)
    {
        SetP(o, "ModelName", "", "fx_particle");
        SetP(o, "RenderType", "", 0);
        SetP(o, "BlendMode", "", 0);                       // normal alpha: smoke hides what's behind it
        local h = EMIT_HALF;
        SetP(o, "PGLaunchInfo", "Launch Type", 1);         // sphere
        SetP(o, "PGLaunchInfo", "Min Radius", 0.0);
        SetP(o, "PGLaunchInfo", "Max Radius", EMIT_TOP / 2.0);
        SetP(o, "PGLaunchInfo", "Box Min", vector(-h, -h, 0.0));
        SetP(o, "PGLaunchInfo", "Box Max", vector(h, h, EMIT_TOP));
        SetP(o, "PGLaunchInfo", "Velocity Min", vector(-0.25, -0.25, 0.0));
        SetP(o, "PGLaunchInfo", "Velocity Max", vector(0.25, 0.25, 0.3));
        SetP(o, "PGLaunchInfo", "Min time", FX_LIFE_MIN);
        SetP(o, "PGLaunchInfo", "Max time", FX_LIFE_MAX);
        SetP(o, "PGLaunchInfo", "Loc unrotated?", false);
        SetP(o, "PGLaunchInfo", "Vel unrotated?", false);
        local pg = {
            "Active" : true,
            "Particle Render Type" : 6,                     // bitmap disk
            "Particle Animation" : 1,                       // launched continually
            "Particle Group Motion" : 3,                    // trailing object
            "Group-scale velocity" : 0.0,
            "always simulate (slow)" : true,
            "always simulate group" : false,
            "particles start launched" : true,              // full cloud straight away
            "alpha subpixel particles" : false,
            "skip subpixel particles" : false,
            "ignore attachment refs" : false,
            "force matching unrefs" : false,
            "bitmap name" : FX_BITMAP,
            // 0x01 use lighting, 0x02 fade-in at birth, 0x08 random start frame (the frames loop: 0x10 play once is off)
            "bm-disk flags" : ((FX_LIT ? 0x01 : 0) | 0x02 | 0x08),
            "bm-disk ani frame time" : SFloat(FX_FRAME_TIME),
            "size of particle" : FX_SIZE,
            "bm-disk grow speed" : FX_GROW,
            "alpha" : FX_ALPHA,
            "color (palettized)" : 213,                     // white: don't tint the texture
            "number of particles" : (FX_COUNT + LAYERS - 1) / LAYERS,
            "launch period" : 1000,
            "particle fade time" : SFloat(1.0),
            "bm-disk birth time" : SFloat(0.5),
            "gravity vector" : vector(0.0, 0.0, FX_RISE)
        };
        foreach (k, v in pg) {
            try { SetP(o, "ParticleGroup", k, v); }
            catch (e) { Log("ERROR setting smoke field '" + k + "': " + e); }
        }
        DbgOnce("effect", "smoke effect configured: " + FX_COUNT + " particles x " + EMITTERS.len() + " positions, " + LAYERS + " emitters each");
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- Clouds ----------------------------------------------------------------
    // Which smoke effect a bomb uses (dev tools can map test bombs to other looks).
    function PuffFor(bomb)
    {
        // Dev tools can cycle through test looks, one per throw.
        if (("TP_DEV" in getroottable()) && ("smokeLookCycle" in ::TP_DEV) && ::TP_DEV.smokeLookCycle.len() > 0) {
            local looks = ::TP_DEV.smokeLookCycle;
            local i = ::TP_DEV.smokeLookNext % looks.len();
            ::TP_DEV.smokeLookNext = i + 1;
            DarkUI.TextMessage("Smoke look " + (i + 1) + ": " + looks[i][1], 0, 4000);
            return looks[i][0];
        }
        return PUFF_ARCH;
    }

    // Floor height below a point (the bomb rests a little above it).
    function FloorZ(pos)
    {
        try {
            local hit = vector(pos.x, pos.y, pos.z);
            if (Engine.PortalRaycast(vector(pos.x, pos.y, pos.z + 0.5), vector(pos.x, pos.y, pos.z - 6.0), hit))
                return hit.z;
        } catch (e) { Dbg("floor raycast failed: " + e); }
        return pos.z - 0.5;
    }

    function StartCloud(pos, puff, bomb, snap)
    {
        local fz = FloorZ(pos);
        local c = { x = pos.x, y = pos.y, z = fz, t0 = Now(), puff = puff, objs = [], bomb = bomb };
        // Lock the spent bomb where it stopped (on the floor if it was still
        // rolling), so it stays at the centre of the cloud.
        if (bomb > 0) {
            try {
                if (snap) Object.Teleport(bomb, vector(pos.x, pos.y, fz + 0.15), Object.Facing(bomb));
                Physics.SetVelocity(bomb, vector(0, 0, 0));
                Physics.ControlCurrentPosition(bomb);
                Physics.ControlCurrentRotation(bomb);
            } catch (e) { Dbg("couldn't freeze bomb: " + e); }
        }
        if (BURST_SOUND != "") {
            try { Sound.PlaySchemaAtLocation(player, Object.Named(BURST_SOUND), vector(pos.x, pos.y, fz)); }
            catch (e) { Dbg("burst sound failed: " + e); }
        }
        for (local i = 0; i < EMITTERS.len() * LAYERS; i++) c.objs.append(0);
        clouds.append(c);
        KeepEmitters(c);
        RefreshAIs();
        Log("Smoke cloud (" + puff + ") at (" + pos.x + ", " + pos.y + ", floor " + fz + ", bomb " + pos.z + "), " + ais.len() + " guard(s) in range");
    }

    // Make the cloud's emitters: LAYERS at each position (EMITTERS), each with its share of the particles. A layer
    // that has gone (FadeLayers) stays gone (-1); one that burned out is made again.
    function KeepEmitters(c)
    {
        local arch = Object.Named(c.puff);
        if (arch == 0) return;
        local n = EMITTERS.len();
        for (local j = 0; j < n * LAYERS; j++) {
            if (c.objs[j] < 0 || IsOurs(c.objs[j], arch)) continue;
            local e = EMITTERS[j % n];
            local o = Object.Create(arch);
            Object.Teleport(o, vector(c.x + e[0], c.y + e[1], c.z + EMIT_TOP / 2.0), vector(0, 0, 0));   // the ball's middle
            c.objs[j] = o;
        }
    }

    // The smoke thins away over FADE_OUT seconds around the end: one layer of emitters goes at a time, evenly spread
    // (removing an emitter takes its particles at once, and changing a running emitter's alpha showed nothing: the
    // whole cloud used to vanish together). Layer k goes FADE_OUT/2 before the end + k steps, the last at the end
    // of the fade, when EndCloud clears the rest.
    function FadeLayers(c, age)
    {
        local arch = Object.Named(c.puff), n = EMITTERS.len();
        local from = DURATION * 1000.0 - FADE_OUT * 500.0, step = FADE_OUT * 1000.0 / LAYERS;
        for (local j = 0; j < n * LAYERS; j++) {
            if (c.objs[j] < 0 || age < from + (j / n) * step) continue;
            if (IsOurs(c.objs[j], arch)) Object.Destroy(c.objs[j]);
            c.objs[j] = -1;
        }
    }

    // Object ids get reused: only treat an id as ours if it's still that kind of object.
    function IsOurs(o, arch) { return o > 0 && arch != 0 && Object.Exists(o) && Object.InheritsFrom(o, arch); }

    function EndCloud(c)
    {
        local puff = Object.Named(c.puff), bombArch = Object.Named(ARCH);
        foreach (o in c.objs) if (IsOurs(o, puff)) Object.Destroy(o);
        if (IsOurs(c.bomb, bombArch)) Object.Destroy(c.bomb);   // the spent bomb goes with the smoke
        Log("Smoke cloud cleared");
    }

    // Each tick, the guards near enough to a cloud to matter (so guards who walk up while it
    // lasts are covered too), from the mission's list of everything with an AI (shared scan).
    function RefreshAIs()
    {
        ais = [];
        if (clouds.len() == 0) return;
        local r2 = AI_RANGE * AI_RANGE;
        foreach (o in Objects("AI")) {
            if (!Object.Exists(o)) continue;
            local p = Object.Position(o);
            foreach (c in clouds) {
                if (Dist2(p.x, p.y, p.z, c.x, c.y, c.z) <= r2) { ais.append(o); break; }
            }
        }
    }

    // Is a point inside cloud c (a cylinder standing on the floor)?
    function Inside(c, x, y, z)
    {
        local dx = x - c.x, dy = y - c.y;
        return dx * dx + dy * dy <= RADIUS * RADIUS && z >= c.z - 1.0 && z <= c.z + HEIGHT;
    }

    // Does cloud c block the line between a and b (or contain either end)? Exact: the stretch of
    // the line (t from 0 at a to 1 at b) inside the cloud's circle, seen from above, must overlap
    // the stretch between the cloud's floor and its top.
    function Blocks(c, ax, ay, az, bx, by, bz)
    {
        local dx = bx - ax, dy = by - ay, fx = ax - c.x, fy = ay - c.y;
        local qa = dx * dx + dy * dy, qb = 2.0 * (fx * dx + fy * dy), qc = fx * fx + fy * fy - RADIUS * RADIUS;
        local t0 = 0.0, t1 = 1.0;
        if (qa < 0.000001) {                       // straight up or down: in the circle or not
            if (qc > 0) return false;
        } else {
            local disc = qb * qb - 4.0 * qa * qc;
            if (disc < 0) return false;
            local s = sqrt(disc);
            local e0 = (-qb - s) / (2.0 * qa), e1 = (-qb + s) / (2.0 * qa);
            if (e0 > t0) t0 = e0;
            if (e1 < t1) t1 = e1;
            if (t0 > t1) return false;
        }
        local lo = c.z - 1.0, hi = c.z + HEIGHT, dz = bz - az;
        if (fabs(dz) < 0.000001) return az >= lo && az <= hi;
        local u0 = (lo - az) / dz, u1 = (hi - az) / dz;
        if (u0 > u1) { local u = u0; u0 = u1; u1 = u; }
        return (u0 > t0 ? u0 : t0) <= (u1 < t1 ? u1 : t1);
    }

    function Blind(ai)
    {
        if (ai in blinded) return;
        // Most guards have no AI_Vision setting of their own and use the
        // engine default; remember that so we can remove ours afterwards.
        local had = Property.Possessed(ai, "AI_Vision");
        local v = had ? Property.Get(ai, "AI_Vision") : 0;
        blinded[ai] <- { had = had, v = v };
        Property.SetSimple(ai, "AI_Vision", BLIND_VISION);
        Dbg("guard " + ai + " can't see through the smoke (had=" + had + " vision=" + v + ")");
    }

    function Unblind(ai)
    {
        if (!(ai in blinded)) return;
        local b = blinded[ai];
        if (Object.Exists(ai)) {
            if (b.had) Property.SetSimple(ai, "AI_Vision", b.v);
            else Property.Remove(ai, "AI_Vision");
        }
        Dbg("guard " + ai + " vision restored");
        delete blinded[ai];
    }

    // Standing inside the smoke counts as standing in darkness: the player's
    // light thresholds are raised so any light rates as "low". This is what
    // the engine's visibility rating (and so, hopefully, the light gem) uses.
    HIDE_FIELDS = ["Low light", "Mid light", "High light"]
    HIDE_VALUE  = 100

    function VisReport(tag)
    {
        if (!DebugOn()) return;
        local line = "player visibility " + tag + ":";
        foreach (f in ["Level", "Light rating", "Movement rating", "Exposure rating"]) {
            try { line += " " + f + "=" + Property.Get(player, "AI_Visibility", f); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }
        }
        Dbg(line);
    }

    visLogged = 0
    function IsDataSetVis() { visLogged++; return (visLogged % 8) != 1; }   // log "in smoke" every 2 s

    function HidePlayer()
    {
        if (hidden != null) return;
        local had = Property.Possessed(player, "AI_VisCtrl");
        local v = {};
        if (had) foreach (f in HIDE_FIELDS) try { v[f] <- Property.Get(player, "AI_VisCtrl", f); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }
        hidden = { had = had, v = v };
        VisReport("before smoke");
        if (!had) Property.Add(player, "AI_VisCtrl");
        foreach (f in HIDE_FIELDS) try { Property.Set(player, "AI_VisCtrl", f, HIDE_VALUE); } catch (e) { Dbg("set " + f + ": " + e); }
        Dbg("player entered the smoke (had own visibility control: " + had + ")");
    }

    function UnhidePlayer()
    {
        if (hidden == null) return;
        if (hidden.had) { foreach (f, val in hidden.v) try { Property.Set(player, "AI_VisCtrl", f, val); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); } }
        else Property.Remove(player, "AI_VisCtrl");
        hidden = null;
        Dbg("player left the smoke");
        VisReport("after smoke");
    }

    // Is p hidden from the guard at ap by a cloud? (Not from close up.)
    function Hidden(ap, p)
    {
        if (Dist2(ap.x, ap.y, ap.z, p.x, p.y, p.z) <= CLOSE_RANGE * CLOSE_RANGE) return false;
        foreach (c in clouds) if (Blocks(c, ap.x, ap.y, ap.z + 1.0, p.x, p.y, p.z)) return true;
        return false;
    }
    // No wall between the guard at ap and p (co-op: a player behind a wall doesn't keep him seeing)
    function InView(ap, p)
    {
        local hit = vector();
        try { return !Engine.PortalRaycast(vector(ap.x, ap.y, ap.z + 1.0), p, hit); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }
        return true;
    }

    // Co-op: the other copy's twin of a bomb bursts where the thrower's did. A twin that is gone
    // (or was picked up here) leaves a cloud without a bomb. (script: the receiver, for its messages)
    function NetBurst(script, d)
    {
        local p = ::TPNet.Words(d);
        if (p.len() < 6 || !::TPNet.Fresh("smoke " + p[0] + " " + p[1])) return;
        local pos = ::TPNet.Vec(p, 2), snap = p[5] == "1";
        local twin = ::TPNet.Twin(p[0].tointeger(), Object.Named(ARCH));
        if (twin != 0 && !Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, twin)) {
            script.SendMessage(twin, "TPSmokeBurstAt", ::TPNet.VecText(pos) + (snap ? " 1" : " 0"));
            return;
        }
        StartCloud(pos, PUFF_ARCH, 0, false);
        if (player > 0) try { script.SendMessage(player, "TPSmokePersist"); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }
        Dbg("the other player's smoke bomb burst (no bomb here)");
    }

    // Called every TICK seconds by the player's controller.
    function Tick()
    {
        if (clouds.len() == 0 && fading.len() == 0 && blinded.len() == 0 && hidden == null) return;
        local t = Now();

        local live = [];
        foreach (c in clouds) {
            if (t - c.t0 >= DURATION * 1000.0) { fading.append(c); continue; }   // time's up: it only thins away now
            KeepEmitters(c);
            FadeLayers(c, t - c.t0);
            live.append(c);
        }
        clouds = live;
        local still = [];
        foreach (c in fading) {
            if (t - c.t0 >= (DURATION + FADE_OUT / 2) * 1000.0) { EndCloud(c); continue; }
            FadeLayers(c, t - c.t0);
            still.append(c);
        }
        fading = still;
        RefreshAIs();

        local pp = Object.Position(player);
        local inside = false;
        foreach (c in clouds) if (Inside(c, pp.x, pp.y, pp.z)) { inside = true; break; }
        if (inside) { HidePlayer(); if (hidden != null && !IsDataSetVis()) VisReport("in smoke"); }
        else UnhidePlayer();

        // Co-op: guards think on the host's copy only. There the partner's avatar counts as well; the
        // other copy leaves them alone (its change would reach the host's guard and fight the host's).
        if (!::TPNet.Host()) { blinded = {}; ais = []; return; }
        local others = [];
        if (::TPNet.On()) { local av = ::TPNet.Partner(); if (av) others.append(Object.Position(av)); }
        foreach (ai in ais) {
            if (!Object.Exists(ai)) continue;
            local ap = Object.Position(ai);
            local blocked = Hidden(ap, pp);
            if (others.len() > 0) {
                // blind him only if the smoke hides someone from him and nobody stands in plain view
                local hid = blocked, seen = !blocked && InView(ap, pp);
                foreach (op in others) { if (Hidden(ap, op)) hid = true; else if (InView(ap, op)) seen = true; }
                blocked = hid && !seen;
            }
            if (blocked) Blind(ai); else Unblind(ai);
        }
        local rest = [];
        foreach (ai, b in blinded) if (clouds.len() == 0 || ais.find(ai) == null) rest.append(ai);
        foreach (ai in rest) Unblind(ai);
        if (clouds.len() == 0) ais = [];
    }

    // ---- Save/load: state is stored as strings on the player -------------------
    function Serialize()
    {
        local cs = "";
        local all = clouds.slice(0);
        all.extend(fading);   // a thinning cloud is saved too (its time is up, so it goes on thinning after a load)
        foreach (c in all) {
            local ids = "";
            foreach (o in c.objs) ids += o + "|";
            cs += c.x + "," + c.y + "," + c.z + "," + c.t0 + "," + c.puff + "," + ids + "," + c.bomb + ";";
        }
        local bs = "";
        foreach (ai, b in blinded) bs += ai + ":" + (b.had ? 1 : 0) + ":" + b.v + ";";
        local hs = "";
        if (hidden != null) {
            hs = (hidden.had ? "1" : "0");
            foreach (f, val in hidden.v) hs += ";" + f + "=" + val;
        }
        return { clouds = cs, blinded = bs, hidden = hs };
    }

    // (cs, bs, hs: as Serialize wrote them; null when nothing was saved yet)
    function Deserialize(cs, bs, hs)
    {
        clouds = []; fading = []; blinded = {}; ais = []; hidden = null;
        if (hs != null && hs.len() > 0) {
            local parts = Split(hs, ';');
            hidden = { had = parts[0] == "1", v = {} };
            for (local i = 1; i < parts.len(); i++) {
                local kv = Split(parts[i], '=');
                if (kv.len() == 2) hidden.v[kv[0]] <- kv[1].tointeger();
            }
        }
        if (cs != null) foreach (part in Split(cs, ';')) {
            local f = Split(part, ',');
            if (f.len() != 7) continue;
            local c = { x = f[0].tofloat(), y = f[1].tofloat(), z = f[2].tofloat(), t0 = f[3].tofloat(), puff = f[4], objs = [],
                        bomb = f[6].tointeger() };
            local ids = Split(f[5], '|');
            for (local i = 0; i < EMITTERS.len() * LAYERS; i++) c.objs.append(i < ids.len() ? ids[i].tointeger() : 0);
            clouds.append(c);
        }
        if (bs != null) foreach (part in Split(bs, ';')) {
            local f = Split(part, ':');
            if (f.len() == 3) blinded[f[0].tointeger()] <- { had = f[1] == "1", v = f[2].tointeger() };
        }
        if (clouds.len() > 0 || blinded.len() > 0)
            Log("Restored " + clouds.len() + " cloud(s), " + blinded.len() + " blinded guard(s) after load");
    }
};

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPSmoke.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPSmoke.TAG + "]", ::TPConfig.Root(), "tp_smokebombs.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPSmoke.TAG + "]", ::TPSmoke, ::TPSmoke.SETTINGS, cfg.settings);
    local T = ::TPSmoke;
    T.ApplyMarket();
    // the visible cloud follows the size settings (made for radius 4, height 7)
    local k = T.RADIUS / 4.0, kz = T.HEIGHT / 7.0;
    if (k != 1.0 || kz != 1.0) {
        foreach (e in T.EMITTERS) { e[0] = e[0] * k; e[1] = e[1] * k; }
        T.EMIT_HALF = T.EMIT_HALF * k;
        T.EMIT_TOP = T.EMIT_TOP * kz;
    }
}

// The family's lists: Black Market offers (cheaper once the regular shop sells them), carried to the next
// mission by Persistent Equipment (at most 3), found in the levels (weight 2, one at a time), and
// on Weapon Wheel+'s tools wheel next to the Flash Bomb.
::TPSmoke.RegisterTool(3, [2, 1, 1], { wheel = "tools", after = "flashbomb", key = "tp_smokebomb", works = [2, 2, 2] });

// On the bomb itself (set by tp_smokebombs.dml).
class TPSmokeBombScript extends ::TPItemScript
{
    function OnBeginScript() { HearCollisions(true); }
    function OnEndScript() { HearCollisions(false); }
    function OnPhysCollision()
    {
        if (IsDataSet("boom") || IsDataSet("rolling") || ::TPSmoke.IsPlaced(self)) return;   // (placed = left lying in the mission)
        if (::TPNet.IsTwin(self)) return;   // co-op: the other player's bomb bursts when theirs does (TPSmokeBurstAt)
        local other = message().collObj;
        if (other != 0 && other == ::TPSmoke.player) return;           // leaving the thrower's hand
        if (Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, self)) return;   // still in inventory
        // Landed: let it roll, and burst once it comes to rest. (It can still be
        // picked up until it bursts.)
        SetData("rolling", 1);
        SetData("landed", Engine.SimTime());
        SetData("still", 0);
        SetOneShotTimer("TPSmokeCheck", 0.2);
    }
    function Burst(snap)
    {
        if (IsDataSet("boom") || InInventory()) return;
        SetData("boom", 1);
        // The spent bomb stays (as the smoke's source) until the cloud clears,
        // but can't be picked up and thrown again.
        try { Property.Set(self, "FrobInfo", "World Action", 8); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }   // 8 = Ignore (no pick-up)
        try { Property.SetSimple(self, "BlockFrob", true); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }
        local pos = Object.Position(self);
        try { ::TPSmoke.StartCloud(pos, ::TPSmoke.PuffFor(self), self, snap); }
        catch (e) { ::TPSmoke.Log("ERROR starting cloud: " + e); Object.Destroy(self); return; }
        // co-op: our own bomb - the other copy bursts its twin here too
        if (::TPNet.On() && !::TPNet.IsTwin(self))
            ::TPNet.SendEvent(this, "TPSmokeBurst", self + " " + Engine.SimTime() + " " + ::TPNet.VecText(pos) + (snap ? " 1" : " 0"));
        // save the new cloud with the player now, not at the next tick (a quicksave in
        // between would otherwise keep smoke that never clears)
        if (::TPSmoke.player > 0) try { SendMessage(::TPSmoke.player, "TPSmokePersist"); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }
    }
    // co-op: the thrower's copy says where its bomb burst (see TPSmokeNet)
    function OnTPSmokeBurstAt()
    {
        if (IsDataSet("boom")) return;
        local p = ::TPNet.Words(message().data), pos = ::TPNet.Vec(p, 0);
        try { Object.Teleport(self, pos, Object.Facing(self)); Physics.SetVelocity(self, vector(0, 0, 0)); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }
        Burst(p.len() > 3 && p[3] == "1");
    }
    function OnTimer()
    {
        if (message().name == "TPSmokeBurst") { ::TPNet.Send("TPSmokeBurst", message().data); return; }   // co-op repeat
        if (message().name != "TPSmokeCheck" || IsDataSet("boom")) return;
        if (InInventory()) {
            // Picked up before it went off: reset, it can be thrown again.
            ClearData("rolling"); ClearData("landed"); ClearData("still");
            return;
        }
        local speed = 0.0;
        try { local v = vector(); Physics.GetVelocity(self, v); speed = sqrt(v.x * v.x + v.y * v.y + v.z * v.z); }
        catch (e) { speed = 0.0; }
        local still = (speed < ::TPSmoke.STILL_SPEED) ? GetData("still") + 1 : 0;
        SetData("still", still);
        local rolled = (Engine.SimTime() - GetData("landed")) / 1000.0;
        ::TPSmoke.Dbg("bomb speed " + speed + " ft/s after " + rolled + " s");
        if (still >= ::TPSmoke.STILL_CHECKS) { ::TPSmoke.Dbg("came to rest after " + rolled + " s"); Burst(false); return; }
        if (rolled >= ::TPSmoke.ROLL_TIMEOUT) { ::TPSmoke.Dbg("still rolling after " + rolled + " s - bursting anyway"); Burst(true); return; }
        SetOneShotTimer("TPSmokeCheck", 0.2);
    }
}

// On the player (set by tp_smokebombs.dml via metaproperty TP_SmokeMP).
class TPSmokeCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPSmoke.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPSmoke.player = self;
            if (!::TPSmoke.EnsureArchetypes()) ::TPSmoke.Log("ERROR: archetypes missing - is tp_smokebombs.dml loaded?");
            ::TPSmoke.StockRegular();
        } catch (e) { ::TPSmoke.Log("ERROR: " + e); }
    }

    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        ::TPSmoke.player = self;
        ::TPSmoke.Deserialize(IsDataSet("clouds") ? GetData("clouds") : null,
                              IsDataSet("blinded") ? GetData("blinded") : null,
                              IsDataSet("hidden") ? GetData("hidden") : null);
        // New tick chain; timers restored from a save carry an old id and are ignored.
        local chain = (IsDataSet("chain") ? GetData("chain") : 0) + 1;
        SetData("chain", chain);
        SetOneShotTimer("TPSmokeTick", ::TPSmoke.TICK, chain);
    }

    function OnTimer()
    {
        if (message().name != "TPSmokeTick") return;
        if (message().data != GetData("chain")) return;      // stale chain
        try { ::TPSmoke.Tick(); Persist(); }
        catch (e) { ::TPSmoke.Log("ERROR in Tick: " + e); }
        SetOneShotTimer("TPSmokeTick", ::TPSmoke.TICK, message().data);
    }

    // Into the saved game, only when something changed (it's checked 4 times a second).
    function Persist()
    {
        local s = ::TPSmoke.Serialize();
        if (IsDataSet("clouds") && GetData("clouds") == s.clouds && GetData("blinded") == s.blinded
            && GetData("hidden") == s.hidden) return;
        SetData("clouds", s.clouds);
        SetData("blinded", s.blinded);
        SetData("hidden", s.hidden);
    }
    function OnTPSmokePersist() { try { Persist(); } catch (e) { ::TPSmoke.Log("ERROR saving cloud: " + e); } }
}

// On every avatar (tp_smokebombs.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPSmokeNet extends SqRootScript
{
    function OnTPSmokeBurst() { try { ::TPSmoke.NetBurst(this, message().data); } catch (e) { ::TPSmoke.Log("ERROR (co-op burst): " + e); } }
}

try { ::TPSmoke.EnsureArchetypes(); } catch (e) { ::TPSmoke.Quiet(e, __WHERE__); }
::TPSmoke.Log("Smoke Bombs v" + ::TPSmoke.VERSION + " loaded");
if (!::TPSmoke.ENABLED) ::TPSmoke.Log("switched off in the settings file");
