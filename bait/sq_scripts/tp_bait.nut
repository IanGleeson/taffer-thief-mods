// ============================================================================
//  Meat Bait  v1.0.1
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A haunch of venison gone high. Throw it: once it lies still, burricks,
//  spiders and the Trickster's beasts that catch the smell, and aren't
//  already searching for you, go to it and eat. When they've had it for a
//  while (20 seconds from the first one reaching it) it's gone and they go
//  back to what they were doing. People and the undead pay it no mind.
//
//  How: every second the bait lists the creatures of the kinds in "eaters"
//  within reach of the smell and sends each one to it (the game's own "go
//  to" order, repeated while it's on its way). While one eats it doesn't
//  look up (its sight is off until the bait is gone; it still hears). The
//  bait lands without a sound (the game's flesh material, which no
//  collision sound uses). One that can't get to it is let go after 15
//  seconds; a bait nothing comes to stops calling after 90 seconds.
//
//  Co-op (Taffer's Co-op): a thrown bait reaches the other player's game (the
//  co-op mod relays it). Only the host's game calls the creatures (they are
//  the real ones there); it tells the other game when they start eating and
//  when the bait is gone. Picking a bait up again takes it off both games.
//
//  Sold in the regular shop from Down in the Bonehoard (burricks).
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPBait <- {

    VERSION = "1.0.1"
    TAG     = "Bait"     // log prefix
    ENABLED = true       // false: this part is switched off (settings file)

    // ---- settings file (config/tp_bait.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        smellRadius    = ["RADIUS", "num", 1, 300]
        feedSeconds    = ["FEED", "num", 1, 600]
        maxAlert       = ["MAX_ALERT", "int", 0, 3]
        eaters         = ["EATERS", "list"]
        eatersBlind    = ["BLIND", "bool"]
        giveUpSeconds  = ["GIVE_UP", "num", 0, 3600]
        eatSound       = ["EAT_SOUND", "text"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 100
    REGULAR_FROM  = 4        // campaign position: Down in the Bonehoard
    REGULAR_STACK = 3
    RADIUS        = 40.0     // ft: creatures this close smell it
    FEED          = 20.0     // seconds of eating, from the first one reaching it
    MAX_ALERT     = 1        // creatures more alert than this (searching, fighting) ignore it
    EATERS        = ["Burrick", "Spider", "ApeBeast", "BugBeast", "SpiderBeast", "CrayBeast"]   // archetypes (their kinds too)
    BLIND         = true     // while they eat they don't look up (they still hear)
    GIVE_UP       = 90.0     // seconds lying with no creature coming: it stops calling (0 = never)
    EAT_SOUND     = ""       // game sound now and then while they eat ("" = none; "eat_soft" may be heard by them)
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, haunches per offer
    DEBUG         = false

    ARCH  = "TP_Bait"
    MODEL = "DeerLeg"        // the game's own haunch of venison
    NAME  = "Meat Bait"
    DESC  = "A haunch of venison gone high. Throw it, and burricks, spiders and beasts that catch the smell and aren't already hunting you go to it and eat for a while. People and the undead pay it no mind."

    QV_STOCKED = "tp_bait_stocked"    // mission: regular shop stocked
    TICK       = 1.0
    REST_SPEED = 0.6         // ft/s: slower than this counts as at rest
    REACH      = 4.0         // ft: this close (across the floor) counts as eating
    REORDER    = 3           // ticks between "go to" orders for one on its way
    STUCK_MS   = 15000       // one on its way that gets no closer for this long is let go

    player = 0

    // ---- Archetype setup (the archetype itself is created by tp_bait.dml) --
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        // thrown like a grenade (the engine throws Grenadz children), with the game's haunch's own
        // physics sphere (sized to its model), silent where it lands
        local src = Object.Named("DeerLeg");
        foreach (p in ["PhysAttr", "PhysDims"]) {
            try { if (src != 0 && Property.Possessed(src, p)) Property.CopyFrom(a, p, src); }
            catch (e) { Dbg("copy " + p + " failed: " + e); }
        }
        Property.SetSimple(a, "Class Tags", "Material Flesh");
        Property.SetSimple(a, "CombineType", "TPBait");
        Property.SetSimple(a, "CollisionType", 1);
        Property.SetSimple(a, "SalePrice", PRICE);
        Dbg("archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    function StockRegular()
    {
        if (!ENABLED) return;
        if (Q(QV_STOCKED) == 1) return;
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Bait_Shop");
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " meat baits @ " + PRICE + "g");
    }

    // ---- Who eats ---------------------------------------------------------------------
    eaterArchs = null
    function IsEater(o)
    {
        if (eaterArchs == null) {
            eaterArchs = [];
            foreach (n in EATERS) { local a = Object.Named(n); if (a != 0) eaterArchs.append(a); else Log("settings: eaters: no archetype \"" + n + "\" - skipped"); }
        }
        foreach (a in eaterArchs) if (Object.InheritsFrom(o, a)) return true;
        return false;
    }
    function Alert(o) { local l = 0; try { l = Property.Get(o, "AI_Alertness", "Level"); } catch (e) {} return l; }
    function Dist2(a, b) { local p = Object.Position(a), q = Object.Position(b); local dx = p.x - q.x, dy = p.y - q.y; return dx * dx + dy * dy; }
    function Near(bait, o, r)
    {
        local p = Object.Position(bait), q = Object.Position(o);
        local dx = p.x - q.x, dy = p.y - q.y, dz = p.z - q.z;
        return dx * dx + dy * dy <= r * r && fabs(dz) <= 12.0;
    }
    // co-op: the other game's copy of a bait, the one lying nearest pos (0 if none within 6 ft)
    function Nearest(pos)
    {
        local a = Object.Named(ARCH), best = 0, bd = 6.0;
        if (a != 0) foreach (o in Objects(ARCH, 0.0)) {
            if (!Object.Exists(o) || !Object.InheritsFrom(o, a) || Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, o)) continue;
            local d = (Object.Position(o) - pos).Length();
            if (d < bd) { bd = d; best = o; }
        }
        return best;
    }
    function Goto(o, bait)
    {
        try { AI.MakeGotoObjLoc(o, bait, eAIScriptSpeed.kNormalSpeed, eAIActionPriority.kHighPriorityAction); }
        catch (e) { Dbg("go to: " + e); }
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPBait.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[Bait]", ::TPConfig.Root(), "tp_bait.json");
    if ("settings" in cfg) ::TPConfig.Apply("[Bait]", ::TPBait, ::TPBait.SETTINGS, cfg.settings);
    ::TPBait.ApplyMarket();
}

// The family's lists: Black Market offers, Persistent Equipment (carries 3), Found in the Levels
// (weight 2, one or two at a time), and Weapon Wheel+'s tools wheel next to the Decoy Bell.
::TPBait.RegisterTool(3, [2, 1, 2], { wheel = "tools", after = ["tp_decoybell", "flashbomb"], key = "tp_bait", works = [0, 1, 0],
    desc = "Throw it, and burricks, spiders and beasts nearby go to it and eat for a while." });

// On the bait (set by tp_bait.dml). State in its script data: btState 0 carried or lying unused,
// 1 thrown and settling, 2 lying and calling, 3 being eaten (btEnd = sim ms it's gone).
class TPBaitScript extends ::TPItemScript
{
    tickN = 0
    eaters = null        // id -> [nearest distance so far, sim ms it got that close]: sent to it (this load)
    dropped = null       // id -> true: sent but couldn't get to it, not sent again (this load)

    function OnBeginScript()
    {
        HearCollisions(true);
        if (Get("btState", 0) > 0 && !InInventory()) Chain();   // a saved game: carry on
    }
    function OnEndScript() { HearCollisions(false); }
    // gone by any other way (another script, the mission): the creatures it blinded get their sight back
    function OnDestroy() { UnblindAll(); base.OnDestroy(); }

    // the eaters it has blinded (saved): "id;id;...". Their sight is held through the family's shared
    // SightHold, so two baits eaten by one creature give it back only when both are done.
    function Blinded()
    {
        local out = {};
        foreach (part in split(Get("btBlind", ""), ";")) out[part.tointeger()] <- true;
        return out;
    }
    function SaveBlinded(b)
    {
        local s = "";
        foreach (id, v in b) s += id + ";";
        if (s != "") SetData("btBlind", s); else if (IsDataSet("btBlind")) ClearData("btBlind");
    }
    function UnblindAll()
    {
        foreach (id, v in Blinded()) ::TPBait.SightRelease(id);
        if (IsDataSet("btBlind")) ClearData("btBlind");
    }
    // its script data, before it goes
    function Forget() { foreach (k in ["btState", "btRest", "btEnd", "btPos", "btCall", "btGen"]) if (IsDataSet(k)) ClearData(k); }

    function OnPhysCollision()
    {
        if (Get("btState", 0) != 0 || InInventory() || ::TPBait.IsPlaced(self)) return;   // a find lying in the mission isn't thrown
        local other = message().collObj;
        if (other != 0 && other == ::TPBait.player) return;   // leaving the thrower's hand
        SetData("btState", 1);
        SetData("btRest", 0);
        Chain();
        ::TPBait.Dbg("bait " + self + " landed");
    }

    // picked up again: back to a plain haunch (co-op: and off the other player's game)
    function OnContained()
    {
        base.OnContained();
        if (!InInventory()) return;
        if (IsDataSet("btPos")) Net("gone", GetData("btPos"));
        UnblindAll();
        foreach (k in ["btState", "btRest", "btEnd", "btPos", "btCall"]) if (IsDataSet(k)) ClearData(k);
        eaters = null; dropped = null;
    }
    // co-op: tell the other player's game about this bait ("gone" or "eat"), through the controller
    function Net(kind, pos)
    {
        local p = ::TPBait.player;
        if (!::TPNet.On() || p == 0) return;
        SendMessage(p, "TPBaitNetOut", format("%s %s %d %d", kind, pos, self.tointeger(), Engine.SimTime()));
    }
    // co-op: the other game's bait was eaten or picked up: this copy goes too
    function OnTPBaitRemove()
    {
        UnblindAll();
        ::TPBait.Dbg("co-op: bait " + self + " gone on the other game");
        Forget();
        Object.Destroy(self);
    }

    function Chain()
    {
        local g = Get("btGen", 0) + 1;
        SetData("btGen", g);
        SetOneShotTimer("TPBaitTick", ::TPBait.TICK, g);
    }

    function OnTimer()
    {
        local m = message();
        if (m.name != "TPBaitTick" || m.data != Get("btGen", 0)) return;
        local more = false;
        try { more = Tick(); } catch (e) { ::TPBait.Log("ERROR: " + e); }
        if (more) SetOneShotTimer("TPBaitTick", ::TPBait.TICK, m.data);
    }

    function Tick()
    {
        local T = ::TPBait, state = Get("btState", 0), now = Engine.SimTime();
        if (state == 0 || InInventory()) return false;
        if (state == 1) {                                     // settling
            local v = vector();
            try { Physics.GetVelocity(self, v); } catch (e) {}
            local n = (v.Length() < T.REST_SPEED) ? Get("btRest", 0) + 1 : 0;
            SetData("btRest", n);
            if (n < 2) return true;
            SetData("btState", 2);
            SetData("btPos", ::TPNet.VecText(Object.Position(self)));
            SetData("btCall", now);
            T.Dbg("bait " + self + " at rest" + (::TPNet.Client() ? "" : ": calling"));
            return true;
        }
        if (::TPNet.Client()) return false;                   // co-op: the host's game calls the creatures
        if (eaters == null) eaters = {};
        if (dropped == null) dropped = {};
        tickN++;
        local eating = 0, blind = Blinded(), bchanged = false;
        // one it blinded that's fighting now, or gone: its sight back (a saved game may have it alert)
        foreach (id, v in clone blind) {
            if (Object.Exists(id) && T.Alert(id) < 3) continue;
            T.SightRelease(id); delete blind[id]; bchanged = true;
            if (id in eaters) delete eaters[id];
        }
        foreach (o in T.Objects("AI", 5.0)) {
            if (!Object.Exists(o) || !T.IsEater(o) || !T.Awake(o) || (o in dropped)) continue;
            local sent = (o in eaters);
            if (!sent && (T.Alert(o) > T.MAX_ALERT || !T.Near(self, o, T.RADIUS))) continue;
            if (sent && T.Alert(o) >= 3) { delete eaters[o]; continue; }   // it found something better to do
            local d = sqrt(T.Dist2(self, o)), at = d <= T.REACH;
            if (at) eating++;
            if (at && T.BLIND && !(o in blind)) { T.SightHold(o); blind[o] <- true; bchanged = true; }
            if (!sent) {
                eaters[o] <- [d, now]; T.Goto(o, self);
                T.Dbg("bait " + self + ": " + Object.GetName(Object.Archetype(o)) + " " + o + " comes");
                continue;
            }
            local e = eaters[o];
            if (at || d < e[0] - 1.0) { e[0] = d; e[1] = now; }      // getting there (or there)
            else if (now - e[1] >= T.STUCK_MS) {                     // can't get to it: let it be
                delete eaters[o]; dropped[o] <- true;
                T.Dbg("bait " + self + ": " + o + " can't get to it");
                continue;
            }
            if (!at && tickN % T.REORDER == 0) T.Goto(o, self);
        }
        if (bchanged) SaveBlinded(blind);
        if (state == 2) {
            if (eaters.len() > 0) SetData("btCall", now);
            else if (T.GIVE_UP > 0 && now - Get("btCall", now) >= (T.GIVE_UP * 1000).tointeger()) {
                // nothing came: a plain haunch again, lying where it is (thrown or knocked again, it calls again)
                T.Dbg("bait " + self + ": nothing came, stops calling");
                foreach (k in ["btState", "btRest", "btCall"]) if (IsDataSet(k)) ClearData(k);
                eaters = null; dropped = null;
                return false;
            }
        }
        if (state == 2 && eating > 0) {
            SetData("btState", 3);
            SetData("btEnd", now + (T.FEED * 1000).tointeger());
            try { Property.Set(self, "FrobInfo", "World Action", 0); } catch (e) {}   // being eaten: can't be picked up
            Net("eat", Get("btPos", ::TPNet.VecText(Object.Position(self))));
            T.Dbg("bait " + self + ": eating starts");
        }
        if (Get("btState", 0) == 3) {
            if (eating > 0 && T.EAT_SOUND != "" && tickN % 3 == 0)
                try { Sound.PlaySchemaAtObject(self, Object.Named(T.EAT_SOUND), self); } catch (e) {}
            if (now >= Get("btEnd", now)) {
                T.Dbg("bait " + self + " eaten");
                Net("gone", Get("btPos", ::TPNet.VecText(Object.Position(self))));
                UnblindAll();
                Forget();
                Object.Destroy(self);
                return false;
            }
        }
        return true;
    }
}

// On the player (set by tp_bait.dml via metaproperty TP_BaitMP).
class TPBaitCtl extends SqRootScript
{
    constructor()
    {
        try {
            ::TPBait.player = self;
            if (!::TPBait.EnsureArchetype()) ::TPBait.Log("ERROR: archetype " + ::TPBait.ARCH + " missing - is tp_bait.dml loaded?");
            ::TPBait.StockRegular();
        } catch (e) { ::TPBait.Log("ERROR: " + e); }
    }
    function OnBeginScript() { ::TPBait.player = self; }
    // co-op: a bait's news to the other player's game (TPBaitNet; SendEvent's repeats below)
    function OnTPBaitNetOut() { ::TPNet.SendEvent(this, "TPBaitNet", message().data); }
    function OnTimer() { local m = message(); if (m.name == "TPBaitNet") ::TPNet.Send(m.name, m.data); }
}

// On every avatar (tp_bait.dml puts it on the "Avatar" archetype): co-op, news of a bait on the other
// player's game ("gone|eat x y z <their id> <time>"), applied to this game's copy lying there.
class TPBaitNetRecv extends SqRootScript
{
    function OnTPBaitNet()
    {
        local d = message().data;
        if (!::TPNet.Fresh("bait " + d)) return;
        local w = ::TPNet.Words(d);
        if (w.len() < 6) return;
        local b = ::TPBait.Nearest(::TPNet.Vec(w, 1));
        ::TPBait.Dbg("co-op: bait " + w[0] + " on the other game; our copy " + b);
        if (b == 0) return;
        // gone: the host's copy is told (it may have creatures to give their sight back); on the client's
        // game a bait copy takes no messages once the co-op relay has it, so it's taken away here
        if (w[0] == "gone") {
            if (::TPNet.Host()) { SendMessage(b, "TPBaitRemove"); return; }
            local px = "?";
            try { px = Networking.IsProxy(b); } catch (e) { px = "? (" + e + ")"; }
            try { Object.Destroy(b); } catch (e) { ::TPBait.Dbg("co-op: destroy failed: " + e); }
            if (Object.Exists(b)) {                          // the game keeps it (a network copy): out of sight and reach
                try { Property.SetSimple(b, "RenderType", 1); } catch (e) {}
                try { Property.Set(b, "FrobInfo", "World Action", 0); } catch (e) {}
            }
            ::TPBait.Dbg("co-op: our copy " + b + " (proxy " + px + ") " + (Object.Exists(b) ? "kept by the game: hidden" : "removed"));
        }
        else if (w[0] == "eat") try { Property.Set(b, "FrobInfo", "World Action", 0); } catch (e) {}
    }
}

try { ::TPBait.EnsureArchetype(); } catch (e) {}
::TPBait.Log("Meat Bait v" + ::TPBait.VERSION + " loaded");
if (!::TPBait.ENABLED) ::TPBait.Log("switched off in the settings file");
