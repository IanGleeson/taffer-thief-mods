// ============================================================================
//  Flare Arrows  v1.0.5
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A new arrow tipped with a magnesium flare. It ignites where it lands and
//  burns brilliant white for ten seconds, lighting up everything around it -
//  including you, if you stand in it. Undead caught in its light burn: any
//  zombie, haunt or apparition that stays in the light for the whole burn dies
//  as it goes out (zombies may still rise again, as they do). A flare that hits a
//  creature sticks in it and burns there, following it around: a guard carrying
//  one lights himself up for everyone to see; an undead one burns from within.
//  Selecting it: Weapon Wheel+ gives it a slot; otherwise next/prev weapon.
//  Own model: obj/tpflare.bin.
//
//  Sold in the regular shop from Down in the Bonehoard. With the Black Market
//  mod it can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPFlare <- {

    VERSION = "1.0.5"
    TAG     = "FlareArrows"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_flarearrows.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        seconds        = ["SECONDS", "num", 1, 300]
        brightness     = ["BRIGHTNESS", "int", 10, 5000]
        lightRadius    = ["LIGHT_RADIUS", "num", 1, 200]
        flicker        = ["FLICKER", "num", 0, 1]
        burnUndead     = ["BURN_UNDEAD", "bool"]
        burnRange      = ["BURN_RANGE", "num", 1, 200]
        burnSeconds    = ["BURN_SECONDS", "num", 0.5, 300]
        sparks         = ["SPARKS", "text"]
        sound          = ["SOUND", "text"]
        igniteSound    = ["IGNITE_SOUND", "text"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 200
    REGULAR_FROM  = 4        // campaign position: Down in the Bonehoard
    REGULAR_STACK = 3
    SECONDS       = 10.0     // how long a flare burns
    BRIGHTNESS    = 800      // its light (a fire arrow's glow is 40)
    LIGHT_RADIUS  = 40.0     // feet
    FLICKER       = 0.12     // the light wavers this much
    BURN_UNDEAD   = true
    BURN_RANGE    = 25.0     // undead this close, with nothing solid in between, burn...
    BURN_SECONDS  = 10.0     // ...and die after this long in the light
    SPARKS        = "SparkShower"
    SOUND         = "torch_flame"
    IGNITE_SOUND  = "garfire_sm"
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, arrows per offer
    DEBUG         = false

    ARCH  = "TP_FlareArrow"
    LIT_ARCH = "TP_FlareLit"     // a burning flare riding a creature (the engine deletes arrows that hit one)
    MODEL = "tpflare"         // obj/tpflare.bin (+ obj/txt16/TPflare.png)
    NAME  = "Flare Arrow"
    DESC  = "Tipped with a magnesium flare that ignites where it lands and burns blinding white for {time}, lighting up everything around it, you included. Undead caught in its light burn away."
    // the description's {time}, from the settings (Fill in tp_common.nut)
    function TextValues() { return { time = TimeWords(SECONDS) }; }

    QV_STOCKED = "tp_flares_stocked"   // mission: regular shop stocked
    SHOP_NAME  = "TP_Flares_Shop"   // the regular shop's object
    SHOP_NOUN  = "flare arrows"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    TICK = 0.1
    UNDEAD_MIN_STIM = 200.0             // the game's undead smoke in a LightBright stimulus of at least 200

    burns = {}                          // flare -> { undead -> { t, dealt, max } } (also in the flare's saved data)
    pending = {}                        // new TP_FlareLit -> where to ride (picked up by its script)

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetype itself is created by tp_flarearrows.dml)
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);
        SetShopProps(a);                   // name, description (with its price) and price
        local lit = Object.Named(LIT_ARCH);
        if (lit != 0) {
            Property.SetSimple(lit, "ModelName", MODEL);
            try { Property.Set(lit, "FrobInfo", "World Action", 8); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
        }
        // (all of this every load too: a save made with an older version restores old values)
        local src = Object.Named("Broadhead");
        foreach (p in ["Class Tags", "CollisionType", "InvCycleOrder"]) {
            try { if (Property.Possessed(src, p)) Property.CopyFrom(a, p, src); }
            catch (e) { Dbg("copy " + p + " failed: " + e); }
        }
        Property.SetSimple(a, "CombineType", "TPFlareArrow");
        Property.SetSimple(a, "StackCount", 1);
        DbgOnce("archetype", "archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- Attaching (the engine then carries src with dst every frame) ----------
    // A DetailAttachement link: src (must have no physics) rides dst at pos/rot in dst's frame.
    function Attach(src, dst, pos, rot)
    {
        local l = 0;
        try {
            l = Link.Create(LinkTools.LinkKindNamed("DetailAttachement"), src, dst);
            LinkTools.LinkSetData(l, "Type", 0);              // attached to the object itself
            LinkTools.LinkSetData(l, "rel pos", pos);
            LinkTools.LinkSetData(l, "rel rot", rot);
        } catch (e) { Dbg("attach " + src + " -> " + dst + " failed: " + e); return 0; }
        if (DebugOn()) {
            local info = "attached " + src + " -> " + dst + ":";
            foreach (f in ["Type", "vhot/sub #", "joint", "rel pos", "rel rot", "Flags"]) {
                try { info += " " + f + "=" + LinkTools.LinkGetData(l, f); } catch (e) { info += " " + f + "=?"; }
            }
            Dbg(info);
        }
        return l;
    }

    // ---- Burning the undead ------------------------------------------------
    // Damage an undead creature, as light (the flash bomb's kind); the light stimulus also
    // makes it smoke the way the game's flash makes the undead smoke.
    function Hurt(ai, amount, flare, stim)
    {
        Damage.Damage(ai, flare, amount, stim);
        try { ActReact.Stimulate(ai, stim, UNDEAD_MIN_STIM, flare); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
    }

    // Every half second while a flare burns: the undead in its light take their share of damage.
    // Returns true if any burn changed (the flare then saves them, see BurnsText).
    function Burn(flare, step)
    {
        if (!BURN_UNDEAD) return false;
        if (!::TPNet.Host()) return false;        // co-op: only the host's copy hurts the AIs (once, its flare)
        local und = Object.Named("Undead");
        local fp = Object.Position(flare), eye = vector(fp.x, fp.y, fp.z + 0.5);
        local key = flare.tointeger();
        if (!(key in burns)) burns[key] <- {};
        local seen = burns[key], stim = Object.Named("LightBright"), r2 = BURN_RANGE * BURN_RANGE, changed = false;
        foreach (ai in Objects("AI")) {
            if (!Object.Exists(ai) || (und != 0 && !Object.InheritsFrom(ai, und))) continue;
            local p = Object.Position(ai);
            local dx = p.x - fp.x, dy = p.y - fp.y, dz = p.z - fp.z;
            if (dx * dx + dy * dy + dz * dz > r2) continue;
            local hit = vector(), blocked = false;
            try { blocked = Engine.PortalRaycast(eye, vector(p.x, p.y, p.z + 1.0), hit); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
            if (blocked) continue;                       // a wall in between: not in the light
            local hp = 0;
            try { hp = Property.Get(ai, "HitPoints"); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
            if (typeof hp != "integer" || hp <= 0) continue;
            local id = ai.tointeger();
            if (!(id in seen)) {
                local mx = hp;
                try { local m = Property.Get(ai, "MAX_HP"); if (typeof m == "integer" && m > 0) mx = m; } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
                seen[id] <- { t = 0.0, dealt = 0.0, max = mx };
            }
            local v = seen[id];
            v.t += step;
            changed = true;
            // damage so far should be its share of max health for the time in the light
            local owed = (v.max * (v.t / BURN_SECONDS) - v.dealt).tointeger();
            if (v.t >= BURN_SECONDS && owed < hp) owed = hp;            // the last of it
            if (owed < 1) continue;
            Hurt(ai, owed, flare, stim);
            v.dealt += owed;
            local after = -1;
            try { after = Property.Get(ai, "HitPoints"); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
            Dbg("flare " + flare + " burns " + Object.GetName(Object.Archetype(ai)) + " [" + ai + "] "
                + owed + " (" + format("%.1f", v.t) + " s in the light) hp " + hp + " -> " + after);
        }
        return changed;
    }

    // A flare's burns as text for its saved data ("undead:seconds:dealt:max;..."), and back
    // (a game loaded mid-burn carries on, so the undead still die at the end).
    function BurnsText(flare)
    {
        local key = flare.tointeger(), s = "";
        if (key in burns) foreach (id, v in burns[key]) s += id + ":" + v.t + ":" + v.dealt + ":" + v.max + ";";
        return s;
    }
    function BurnsFrom(flare, s)
    {
        local seen = {};
        foreach (part in split(s, ";")) {
            local f = split(part, ":");
            if (f.len() == 4) seen[f[0].tointeger()] <- { t = f[1].tofloat(), dealt = f[2].tofloat(), max = f[3].tointeger() };
        }
        burns[flare.tointeger()] <- seen;
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // A lit flare is a new object on each copy, which the co-op shot tracking can't follow, so the
    // shooter's copy decides: the moment its arrow lights (stuck, or riding a creature) it sends where
    // (TPFlareLit). The other copy's twin of the arrow never lights itself; it gives way to a burning
    // flare at the shooter's spot. "<arrow> <time> <creature or 0> <pos> <facing> <ox oy oz oh>"
    function LitData(arrow, host, pos, fac, ox, oy, oz, oh)
    {
        return arrow + " " + Engine.SimTime() + " " + host + " " + ::TPNet.VecText(pos) + " " + ::TPNet.VecText(fac)
               + format(" %.3f %.3f %.3f %.2f", ox, oy, oz, oh);
    }
    function NetLit(d)
    {
        local p = ::TPNet.Words(d);
        if (p.len() < 13 || !::TPNet.Fresh("flare " + p[0] + " " + p[1])) return;
        local twin = ::TPNet.Twin(p[0].tointeger(), Object.Named(ARCH));
        if (twin != 0 && !Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, twin)) Object.Destroy(twin);
        local a = Object.Named(LIT_ARCH);
        if (a == 0) return;
        local host = p[2].tointeger(), pos = ::TPNet.Vec(p, 3), fac = ::TPNet.Vec(p, 6);
        if (host != 0 && (!Object.Exists(host) || !Property.Possessed(host, "AI"))) host = 0;
        local ox = p[9].tofloat(), oy = p[10].tofloat(), oz = p[11].tofloat(), oh = p[12].tofloat();
        local o = Object.BeginCreate(a);
        Object.Teleport(o, pos, fac);
        pending[o.tointeger()] <- { host = host, ox = ox, oy = oy, oz = oz, oh = oh, attached = false };
        Object.EndCreate(o);
        if (host != 0 && Attach(o, host, vector(ox, oy, oz), vector(fac.x, fac.y, oh)) != 0) pending[o.tointeger()].attached = true;
        Dbg("co-op: the other player's flare burns here too (" + o + (host ? ", on " + host : "") + ")");
    }
};

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPFlare.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPFlare.TAG + "]", ::TPConfig.Root(), "tp_flarearrows.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPFlare.TAG + "]", ::TPFlare, ::TPFlare.SETTINGS, cfg.settings);
    local T = ::TPFlare;
    T.ApplyMarket();
}

// The family's lists: Black Market offers (cheaper once the regular shop sells them), carried to the next
// mission by Persistent Equipment (at most 4), found in the levels (weight 2, one or two), and a slot
// on Weapon Wheel+'s weapons wheel after the Sleep Dart.
::TPFlare.RegisterTool(4, [2, 1, 2], { key = "tp_flarearrow", works = [0, 0, 2], angle = 198 });

// On the arrow itself (set by tp_flarearrows.dml).
//   data: lit (burning), n (ticks burnt), sparks (the spark effect object), burns (see BurnsText)
class TPFlareArrowScript extends ::TPItemScript
{
    function OnBeginScript()
    {
        HearCollisions(true);
        SetOneShotTimer("TPFlareInit", 0.02);    // a new burning flare? (registered after this runs)
        // a saved game with this flare burning: sounds and the burns kept in memory aren't saved,
        // timers and data are - restart them
        if (IsDataSet("lit")) {
            if (IsDataSet("burns")) ::TPFlare.BurnsFrom(self, GetData("burns"));
            StartSound(false);
            local g = Get("gen", 0) + 1;
            SetData("gen", g);
            SetOneShotTimer("TPFlareTick", ::TPFlare.TICK, g);
        }
    }

    function OnEndScript() { HearCollisions(false); }

    function OnPhysCollision()
    {
        if (IsDataSet("lit") || ::TPFlare.IsPlaced(self)) return;   // burning, or left lying in the mission
        if (::TPNet.IsTwin(self)) return;      // co-op: the other player's flare lights where theirs did (TPFlareLit)
        local other = message().collObj;
        if (other > 0 && Object.InheritsFrom(other, Object.Named("Garrett"))) return;   // leaving the bow
        if (other > 0 && Property.Possessed(other, "AI")) {
            // the engine deletes an arrow that hits a creature: a burning flare takes its place, riding it
            SetData("lit", 1);
            SetData("rider", 1);
            try { SpawnRider(other); } catch (e) { ::TPFlare.Log("ERROR sticking: " + e); }
            return;
        }
        try { Ignite(); } catch (e) { ::TPFlare.Log("ERROR igniting: " + e); }
        if (::TPNet.On()) NetSend(::TPFlare.LitData(self, 0, Object.Position(self), Object.Facing(self), 0.0, 0.0, 0.0, 0.0));
    }
    // co-op: our own arrow lit - tell the other copy (now, and again from the player's controller).
    // Only arrows: a burning flare that takes over (here or for the other player) sends nothing.
    function NetSend(data)
    {
        local fa = Object.Named(::TPFlare.ARCH);
        if (!::TPNet.On() || ::TPNet.IsTwin(self) || fa == 0 || !Object.InheritsFrom(self, fa)) return;
        try { if (::TPNet.Send("TPFlareLit", data)) SendMessage(::TPNet.Me(), "TPFlareNetRepeat", data); }
        catch (e) { ::TPFlare.Log("ERROR (co-op): " + e); }
    }

    // Hit a creature: a TP_FlareLit takes over, remembering where on it (in its own frame) to ride.
    function SpawnRider(host)
    {
        local hp = Object.Position(host), fp = Object.Position(self), ff = Object.Facing(self);
        local h = Object.Facing(host).z * PI / 180.0;
        local rx = fp.x - hp.x, ry = fp.y - hp.y;
        local ox = rx * cos(-h) - ry * sin(-h), oy = rx * sin(-h) + ry * cos(-h);
        local d = sqrt(ox * ox + oy * oy);
        if (d > 0.7) { ox = ox * 0.7 / d; oy = oy * 0.7 / d; }        // stuck in the body, not beside it
        local oz = fp.z - hp.z;
        if (oz < -2.5) oz = -2.5; else if (oz > 2.5) oz = 2.5;
        local a = Object.Named(::TPFlare.LIT_ARCH);
        if (a == 0) { ::TPFlare.Log("ERROR: archetype " + ::TPFlare.LIT_ARCH + " missing"); return; }
        local o = Object.BeginCreate(a);
        Object.Teleport(o, fp, ff);
        ::TPFlare.pending[o.tointeger()] <- { host = host.tointeger(), ox = ox, oy = oy, oz = oz, oh = ff.z - Object.Facing(host).z, attached = false };
        Object.EndCreate(o);
        // let the engine carry it (smooth); if that fails it follows by teleporting each tick
        if (::TPFlare.Attach(o, host, vector(ox, oy, oz), vector(ff.x, ff.y, ff.z - Object.Facing(host).z)) != 0)
            ::TPFlare.pending[o.tointeger()].attached = true;
        ::TPFlare.Dbg("flare " + self + " stuck in " + Object.GetName(Object.Archetype(host)) + " [" + host + "] -> burning flare " + o);
        if (::TPNet.On()) NetSend(::TPFlare.LitData(self, host, fp, ff, ox, oy, oz, ff.z - Object.Facing(host).z));
        if (Object.Exists(self)) Object.Destroy(self);
    }

    // Like a broadhead, a flare that hits anything but wood breaks (the stick script slays it), and
    // the light would go with it: a burning flare takes its place, stuck where it hit.
    function OnSlain()
    {
        if (!IsDataSet("lit") || IsDataSet("rider") || Get("host", 0) != 0) return;
        local a = Object.Named(::TPFlare.LIT_ARCH);
        if (a == 0) return;
        // its sparks and burning sound go with it; the new flare carries on without a second ignite
        local sp = Get("sparks", 0);
        if (sp != 0 && Object.Exists(sp)) Object.Destroy(sp);
        if (::TPFlare.SOUND != "") try { Sound.HaltSchema(self, ::TPFlare.SOUND); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
        local o = Object.BeginCreate(a);
        Object.Teleport(o, Object.Position(self), Object.Facing(self));
        ::TPFlare.pending[o.tointeger()] <- { host = 0, ox = 0.0, oy = 0.0, oz = 0.0, oh = 0.0, attached = false, relit = true };
        Object.EndCreate(o);
        ::TPFlare.Dbg("flare " + self + " broke on impact -> burning flare " + o + " where it hit");
    }

    // Each tick while stuck in a creature: move with it.
    function Ride()
    {
        local host = Get("host", 0);
        if (host == 0 || IsDataSet("attached")) return;          // the engine carries an attached one
        if (!Object.Exists(host)) {                                   // gone: drop to the floor
            ClearData("host");
            try { Physics.StopControlPosition(self); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
            try { Physics.StopControlRotation(self); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
            return;
        }
        local hp = Object.Position(host), hf = Object.Facing(host).z;
        local h = hf * PI / 180.0, ox = Get("ox", 0.0), oy = Get("oy", 0.0);
        local p = vector(hp.x + ox * cos(h) - oy * sin(h), hp.y + ox * sin(h) + oy * cos(h), hp.z + Get("oz", 0.0));
        local f = Object.Facing(self);
        Object.Teleport(self, p, vector(f.x, f.y, hf + Get("oh", 0.0)));
        try { Physics.ControlCurrentPosition(self); Physics.ControlCurrentRotation(self); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
    }

    function StartSound(ignite)
    {
        local T = ::TPFlare;
        if (ignite && T.IGNITE_SOUND != "") {
            local s = Object.Named(T.IGNITE_SOUND);
            if (s != 0) try { Sound.PlaySchemaAtObject(self, s, self); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
        }
        if (T.SOUND != "") {
            local s = Object.Named(T.SOUND);
            if (s != 0) try { Sound.PlaySchemaAtObject(self, s, self); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
        }
    }

    function Ignite()
    {
        local T = ::TPFlare;
        SetData("lit", 1);
        SetData("n", 0);
        // a burning flare can't be picked back up
        try { Property.Set(self, "FrobInfo", "World Action", 8); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }   // 8 = Ignore
        if (!Property.Possessed(self, "SelfLit")) Property.Add(self, "SelfLit");
        if (!Property.Possessed(self, "SelfLitRad")) Property.Add(self, "SelfLitRad");
        Property.SetSimple(self, "SelfLit", T.BRIGHTNESS);
        Property.SetSimple(self, "SelfLitRad", T.LIGHT_RADIUS);
        if (T.SPARKS != "") {
            local a = Object.Named(T.SPARKS);
            if (a != 0) {
                local sp = Object.BeginCreate(a);
                Object.Teleport(sp, Object.Position(self), vector(0, 0, 0));
                Object.EndCreate(sp);
                SetData("sparks", sp.tointeger());
                if (T.Attach(sp, self, vector(0, 0, 0), vector(0, 0, 0)) != 0) SetData("sparksAttached", 1);
            }
        }
        StartSound(!IsDataSet("relit"));               // (a flare taking over from a broken one doesn't ignite again)
        local g = Get("gen", 0) + 1;
        SetData("gen", g);
        SetOneShotTimer("TPFlareTick", T.TICK, g);
        local p = Object.Position(self);
        ::TPFlare.Dbg("flare " + self + " ignited at " + p.x + ", " + p.y + ", " + p.z);
    }

    function Tick()
    {
        local T = ::TPFlare;
        // ticks counted as a whole number (adding 0.1 up drifts, and the half-second burns with it)
        local n = Get("n", 0) + 1;
        SetData("n", n);
        local t = n * T.TICK;
        Ride();
        local pos = Object.Position(self);
        local sp = Get("sparks", 0);
        if (sp != 0 && !IsDataSet("sparksAttached") && Object.Exists(sp)) Object.Teleport(sp, pos, vector(0, 0, 0));   // follows a flare that falls
        if (t < T.SECONDS) {
            local k = 1.0 + T.FLICKER * (Data.RandFlt0to1() * 2.0 - 1.0);
            Property.SetSimple(self, "SelfLit", (T.BRIGHTNESS * k).tointeger());
            // the undead: every half second
            if ((n % 5) == 0) {
                try { if (T.Burn(self, 0.5)) SetData("burns", T.BurnsText(self)); } catch (e) { T.Log("ERROR burning: " + e); }
            }
            return true;
        }
        if (t < T.SECONDS + 1.0) {                              // gutters out over a second
            local k = 1.0 - (t - T.SECONDS);
            Property.SetSimple(self, "SelfLit", (T.BRIGHTNESS * k * k).tointeger());
            if (T.BURN_UNDEAD && (t - T.SECONDS) < T.TICK * 1.5) {
                try { if (T.Burn(self, 0.5)) SetData("burns", T.BurnsText(self)); } catch (e) { T.Log("ERROR burning: " + e); }   // the last of the burn
            }
            return true;
        }
        BurnOut();
        return false;
    }

    function BurnOut()
    {
        local T = ::TPFlare;
        local sp = Get("sparks", 0);
        if (sp != 0 && Object.Exists(sp)) Object.Destroy(sp);
        if (T.SOUND != "") try { Sound.HaltSchema(self, T.SOUND); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
        local key = self.tointeger();
        if (key in T.burns) delete T.burns[key];
        T.Dbg("flare " + self + " burnt out");
        Object.Destroy(self);                                   // burnt away
    }

    function OnTimer()
    {
        local m = message();
        if (m.name == "TPFlareInit") {
            local id = self.tointeger();
            if (id in ::TPFlare.pending) {
                local p = delete ::TPFlare.pending[id];
                SetData("host", p.host);
                SetData("ox", p.ox); SetData("oy", p.oy); SetData("oz", p.oz); SetData("oh", p.oh);
                if (p.attached) SetData("attached", 1);
                if (("relit" in p) && p.relit) SetData("relit", 1);
                try { Ride(); Ignite(); } catch (e) { ::TPFlare.Log("ERROR igniting: " + e); }
            }
            return;
        }
        if (m.name != "TPFlareTick" || m.data != Get("gen", 0)) return;
        local more = false;
        try { more = Tick(); } catch (e) { ::TPFlare.Log("ERROR: " + e); }
        if (more) SetOneShotTimer("TPFlareTick", ::TPFlare.TICK, m.data);
    }
}

// On the player (set by tp_flarearrows.dml via metaproperty TP_FlareMP).
class TPFlareCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPFlare.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            if (!::TPFlare.EnsureArchetype()) ::TPFlare.Log("ERROR: archetype " + ::TPFlare.ARCH + " missing - is tp_flarearrows.dml loaded?");
            ::TPFlare.StockRegular();
        } catch (e) { ::TPFlare.Log("ERROR: " + e); }
    }
    // co-op: repeats of our flare's message (a single one can be lost)
    function OnTPFlareNetRepeat() { SetOneShotTimer("TPFlareLit", 0.5, message().data + ""); SetOneShotTimer("TPFlareLit", 1.5, message().data + ""); }
    function OnTimer() { if (message().name == "TPFlareLit") ::TPNet.Send("TPFlareLit", message().data); }
}

// On every avatar (tp_flarearrows.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPFlareNet extends SqRootScript
{
    function OnTPFlareLit() { try { ::TPFlare.NetLit(message().data); } catch (e) { ::TPFlare.Log("ERROR (co-op flare): " + e); } }
}

try { ::TPFlare.EnsureArchetype(); } catch (e) { ::TPFlare.Quiet(e, __WHERE__); }
::TPFlare.Log("Flare Arrows v" + ::TPFlare.VERSION + " loaded");
if (!::TPFlare.ENABLED) ::TPFlare.Log("switched off in the settings file");
