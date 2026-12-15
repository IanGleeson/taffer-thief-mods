// ============================================================================
//  Meat Bait  v1.1.3
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A haunch of venison gone high. Throw it: once it lies still, burricks,
//  spiders and the Trickster's beasts that catch the smell, and aren't
//  already searching for you, go to it and eat. When they've had it for a
//  while (20 seconds from the first one reaching it) it's gone and they
//  walk back to where they were when they caught the smell. People and the
//  undead pay it no mind.
//
//  How: every second the bait lists the creatures of the kinds in "eaters"
//  within reach of the smell and sends each one to it (the game's own "go
//  to" order, repeated while it's on its way), noting where each one was.
//  While one eats it doesn't look up (its sight is off; it still hears).
//  When the bait is gone, whatever they heard while eating is forgotten,
//  each is sent back to where it was, and their sight stays off for a few
//  more seconds as they go. Until they're back (or 30 seconds) the eaten
//  bait stays as an unseen point holding their "go back" spots. The bait
//  lands without a sound (the game's flesh material, which no collision
//  sound uses). One that can't get to it is let go after 15 seconds; a
//  bait nothing comes to stops calling after 90 seconds. Picked up (or
//  taken away) before it's eaten, the creatures it called are sent back too.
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

    VERSION = "1.1.3"
    TAG     = "MeatBait"     // log prefix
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
        goHome         = ["HOME", "bool"]
        graceSeconds   = ["GRACE", "num", 0, 60]
        eatSound      = ["EAT_SOUND", "text"]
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
    HOME          = true     // when it's gone: they forget what they heard and walk back to where they caught the smell
    GRACE         = 4.0      // seconds their sight stays off after it's gone, while they walk off (0 = back at once)
    EAT_SOUND     = ""       // game sound now and then while they eat ("" = none; "eat_soft" may be heard by them)
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, haunches per offer
    DEBUG         = false

    ARCH  = "TP_Bait"
    MODEL = "DeerLeg"        // the game's own haunch of venison
    NAME  = "Meat Bait"
    DESC  = "A haunch of venison gone high. Throw it, and burricks, spiders and beasts that catch the smell and aren't already hunting you go to it and eat for a while. People and the undead pay it no mind."

    QV_STOCKED = "tp_bait_stocked"    // mission: regular shop stocked
    SHOP_NAME  = "TP_Bait_Shop"   // the regular shop's object
    SHOP_NOUN  = "meat baits"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    TICK       = 1.0
    REST_SPEED = 0.6         // ft/s: slower than this counts as at rest
    REACH      = 4.0         // ft: this close (across the floor) counts as eating
    REORDER    = 3           // ticks between "go to" orders for one on its way
    STUCK_MS   = 15000       // one on its way that gets no closer for this long is let go
    HOME_MIN   = 8.0         // ft: a creature that caught the smell closer to the bait than this stays where it is
    HOME_AT    = 3.0         // ft: this close to its spot counts as back
    HOME_MS    = 30000       // the eaten bait stops sending them back after this long

    player = 0

    // ---- Archetype setup (the archetype itself is created by tp_bait.dml) --
    function EnsureArchetype()
    {
        // every load (SetupArch in tp_common.nut): model, shop entry, and thrown like a grenade (the
        // engine throws Grenadz children), with the game's haunch's own physics sphere (sized to its
        // model), silent where it lands
        local a = SetupArch("TPBait", "DeerLeg", ["PhysAttr", "PhysDims"]);
        if (a == 0) return false;
        Property.SetSimple(a, "Class Tags", "Material Flesh");
        Property.SetSimple(a, "CollisionType", 1);
        return true;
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
    function Alert(o) { local l = 0; try { l = Property.Get(o, "AI_Alertness", "Level"); } catch (e) { ::TPBait.Quiet(e, __WHERE__); } return l; }
    function Dist2(a, b) { local p = Object.Position(a), q = Object.Position(b); local dx = p.x - q.x, dy = p.y - q.y; return dx * dx + dy * dy; }
    function Near(bait, o, r)
    {
        local p = Object.Position(bait), q = Object.Position(o);
        local dx = p.x - q.x, dy = p.y - q.y, dz = p.z - q.z;
        return dx * dx + dy * dy <= r * r && fabs(dz) <= 12.0;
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
    local cfg = ::TPConfig.Load("[" + ::TPBait.TAG + "]", ::TPConfig.Root(), "tp_bait.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPBait.TAG + "]", ::TPBait, ::TPBait.SETTINGS, cfg.settings);
    ::TPBait.ApplyMarket();
}

// The family's lists: Black Market offers, Persistent Equipment (carries 3), Found in the Levels
// (weight 2, one or two at a time), and Weapon Wheel+'s tools wheel next to the Decoy Bell.
::TPBait.RegisterTool(3, [2, 1, 2], { wheel = "tools", after = ["tp_decoybell", "flashbomb"], key = "tp_bait", works = [0, 1, 0],
    desc = "Throw it, and burricks, spiders and beasts nearby go to it and eat for a while." });

// On the bait (set by tp_bait.dml). State in its script data: btState 0 carried or lying unused,
// 1 thrown and settling, 2 lying and calling, 3 being eaten (btEnd = sim ms it's eaten), 4 eaten:
// unseen, walking the eaters back (btEnd = sim ms their sight comes back, btQuit = sim ms it goes).
class TPBaitScript extends ::TPItemScript
{
    tickN = 0
    eaters = null        // id -> [nearest distance so far, sim ms it got that close]: sent to it (this load)
    dropped = null       // id -> true: sent but couldn't get to it, not sent again (this load)
    homeBest = null      // state 4: id -> [nearest distance to its spot so far, sim ms] (this load)

    function OnBeginScript()
    {
        HearCollisions(true);
        if (Get("btState", 0) > 0 && !InInventory()) StartChain("btGen", "TPBaitTick", ::TPBait.TICK);   // a saved game: carry on
    }
    function OnEndScript() { HearCollisions(false); }
    // gone by any other way (another script, the mission): the creatures it blinded get their sight back
    // (and picked up into a stack you carry: that one is destroyed, not contained)
    function OnDestroy()
    {
        try { SendHome(); } catch (e) { ::TPBait.Log("ERROR: " + e); }
        UnblindAll(); DropMarks(); base.OnDestroy();
    }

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
    // where each creature it called was when it caught the smell (saved): "id x y z marker;..." (marker
    // 0 until it's sent back there; the marker is the spot it walks to)
    function Homes()
    {
        local out = {};
        foreach (part in split(Get("btHome", ""), ";")) {
            local w = split(part, " ");
            if (w.len() == 5) out[w[0].tointeger()] <- [vector(w[1].tofloat(), w[2].tofloat(), w[3].tofloat()), w[4].tointeger()];
        }
        return out;
    }
    function SaveHomes(h)
    {
        local s = "";
        foreach (id, e in h) s += format("%d %.2f %.2f %.2f %d;", id, e[0].x, e[0].y, e[0].z, e[1]);
        if (s != "") SetData("btHome", s); else if (IsDataSet("btHome")) ClearData("btHome");
    }
    function DropMarks()
    {
        foreach (id, e in Homes()) if (e[1] != 0 && Object.Exists(e[1])) Object.Destroy(e[1]);
        if (IsDataSet("btHome")) ClearData("btHome");
    }

    // Taken before it was eaten (picked up, or gone another way): the creatures it called are sent back
    // to where they caught the smell (as Eaten does), else they walk on to where it lay. Their spots'
    // markers go to the controller, which clears them away later (this bait may be gone by then).
    function SendHome()
    {
        local T = ::TPBait, st = Get("btState", 0);
        if (!T.HOME || (st != 2 && st != 3) || ::TPNet.Client()) return;   // (co-op: the host's game moves the creatures)
        local here = IsDataSet("btPos") ? ::TPNet.Vec(::TPNet.Words(GetData("btPos")), 0) : Object.Position(self), marks = "";
        foreach (id, h in Homes()) {
            if (!Object.Exists(id) || !T.Awake(id) || T.Alert(id) >= 3) continue;
            // it caught the smell about here anyway: it stays where it stands (the new order replaces "go to the bait")
            local at = h[0], dx = at.x - here.x, dy = at.y - here.y;
            if (dx * dx + dy * dy < T.HOME_MIN * T.HOME_MIN) at = Object.Position(id);
            local mk = T.CreateAt("Marker", at);
            T.Goto(id, mk);
            marks += (marks == "" ? "" : " ") + mk;
            T.Dbg("bait " + self + " taken: " + id + " walks back");
        }
        local p = T.player;
        if (marks != "" && p != 0 && Object.Exists(p)) SendMessage(p, "TPBaitMarks", marks);
    }

    // its script data and markers, before it goes
    function Forget()
    {
        DropMarks();
        foreach (k in ["btState", "btRest", "btEnd", "btQuit", "btPos", "btCall", "btGen"]) if (IsDataSet(k)) ClearData(k);
    }

    function OnPhysCollision()
    {
        if (Get("btState", 0) != 0 || InInventory() || ::TPBait.IsPlaced(self)) return;   // a find lying in the mission isn't thrown
        local other = message().collObj;
        if (::TPBait.IsThrower(other)) return;   // leaving the thrower's hand (ours, or the partner's for their copy)
        SetData("btState", 1);
        SetData("btRest", 0);
        StartChain("btGen", "TPBaitTick", ::TPBait.TICK);
        ::TPBait.Dbg("bait " + self + " landed");
    }

    // picked up again: back to a plain haunch (co-op: and off the other player's game)
    function OnContained()
    {
        base.OnContained();
        if (!InInventory()) return;
        if (IsDataSet("btPos")) Net("gone", GetData("btPos"));
        try { SendHome(); } catch (e) { ::TPBait.Log("ERROR: " + e); }
        UnblindAll();
        DropMarks();
        foreach (k in ["btState", "btRest", "btEnd", "btQuit", "btPos", "btCall"]) if (IsDataSet(k)) ClearData(k);
        eaters = null; dropped = null; homeBest = null;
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
        try { SendHome(); } catch (e) { ::TPBait.Log("ERROR: " + e); }
        UnblindAll();
        ::TPBait.Dbg("co-op: bait " + self + " gone on the other game");
        Forget();
        Object.Destroy(self);
    }

    function OnTimer()
    {
        local m = message();
        if (m.name != "TPBaitTick" || !ChainOK("btGen", m.data)) return;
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
            try { Physics.GetVelocity(self, v); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }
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
        local eating = 0, blind = Blinded(), bchanged = false, homes = Homes(), hchanged = false;
        // one it blinded that's fighting now, or gone: its sight back (a saved game may have it alert)
        foreach (id, v in clone blind) {
            if (Object.Exists(id) && T.Alert(id) < 3) continue;
            T.SightRelease(id); delete blind[id]; bchanged = true;
            if (id in eaters) delete eaters[id];
            if (state != 4 && (id in homes)) { delete homes[id]; hchanged = true; }
        }
        if (state == 4) {
            if (bchanged) SaveBlinded(blind);
            return After(now);
        }
        foreach (o in T.Objects("AI")) {
            if (!Object.Exists(o) || !T.IsEater(o) || !T.Awake(o) || (o in dropped)) continue;
            local sent = (o in eaters);
            if (!sent && (T.Alert(o) > T.MAX_ALERT || !T.Near(self, o, T.RADIUS))) continue;
            if (sent && T.Alert(o) >= 3) {                           // it found something better to do
                delete eaters[o];
                if (o in homes) { delete homes[o]; hchanged = true; }
                continue;
            }
            local d = sqrt(T.Dist2(self, o)), at = d <= T.REACH;
            if (at) eating++;
            if (at && T.BLIND && !(o in blind)) { T.SightHold(o); blind[o] <- true; bchanged = true; }
            if (!sent) {
                eaters[o] <- [d, now]; T.Goto(o, self);
                if (!(o in homes)) { homes[o] <- [Object.Position(o), 0]; hchanged = true; }   // where it walks back to
                T.Dbg("bait " + self + ": " + Object.GetName(Object.Archetype(o)) + " " + o + " comes");
                continue;
            }
            local e = eaters[o];
            if (at || d < e[0] - 1.0) { e[0] = d; e[1] = now; }      // getting there (or there)
            else if (now - e[1] >= T.STUCK_MS) {                     // can't get to it: let it be
                delete eaters[o]; dropped[o] <- true;
                if (o in homes) { delete homes[o]; hchanged = true; }
                T.Dbg("bait " + self + ": " + o + " can't get to it");
                continue;
            }
            if (!at && tickN % T.REORDER == 0) T.Goto(o, self);
        }
        if (bchanged) SaveBlinded(blind);
        if (hchanged) SaveHomes(homes);
        if (state == 2) {
            if (eaters.len() > 0) SetData("btCall", now);
            else if (T.GIVE_UP > 0 && now - Get("btCall", now) >= (T.GIVE_UP * 1000).tointeger()) {
                // nothing came: a plain haunch again, lying where it is (thrown or knocked again, it calls again)
                T.Dbg("bait " + self + ": nothing came, stops calling");
                DropMarks();
                foreach (k in ["btState", "btRest", "btCall"]) if (IsDataSet(k)) ClearData(k);
                eaters = null; dropped = null;
                return false;
            }
        }
        if (state == 2 && eating > 0) {
            SetData("btState", 3);
            SetData("btEnd", now + (T.FEED * 1000).tointeger());
            try { Property.Set(self, "FrobInfo", "World Action", 0); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }   // being eaten: can't be picked up
            Net("eat", Get("btPos", ::TPNet.VecText(Object.Position(self))));
            T.Dbg("bait " + self + ": eating starts");
        }
        if (Get("btState", 0) == 3) {
            if (eating > 0 && T.EAT_SOUND != "" && tickN % 3 == 0)
                try { Sound.PlaySchemaAtObject(self, Object.Named(T.EAT_SOUND), self); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }
            if (now >= Get("btEnd", now)) return Eaten(now);
        }
        return true;
    }

    // Eaten: out of sight and reach (the other player's game takes its copy away now). Whatever the
    // eaters heard while they ate is forgotten and each walks back to where it caught the smell; their
    // sight stays off for GRACE seconds.
    function Eaten(now)
    {
        local T = ::TPBait, homes = T.HOME ? Homes() : {}, here = Object.Position(self);
        T.Dbg("bait " + self + " eaten");
        Net("gone", Get("btPos", ::TPNet.VecText(here)));
        try { Property.SetSimple(self, "RenderType", 1); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }      // not drawn
        try { Property.SetSimple(self, "CollisionType", 0); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }   // nothing bumps into it
        try { Physics.ControlCurrentPosition(self); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }           // and it doesn't move
        foreach (id, h in clone homes) {
            if (!Object.Exists(id) || !T.Awake(id) || T.Alert(id) >= 3) { delete homes[id]; continue; }
            try { AI.ClearAlertness(id); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }
            // it was about here anyway: it stays where it stands. Either way it gets a new order, which
            // replaces a "go to the bait" still pending (seen in tests: one that had wandered off the bait
            // walked back to its spot after it was gone, towards whoever threw it)
            local dx = h[0].x - here.x, dy = h[0].y - here.y;
            if (dx * dx + dy * dy < T.HOME_MIN * T.HOME_MIN) h[0] = Object.Position(id);
            local mk = T.CreateAt("Marker", h[0]);
            h[1] = mk;
            T.Goto(id, mk);
            T.Dbg("bait " + self + ": " + id + " walks back");
        }
        SaveHomes(homes);
        homeBest = {};
        SetData("btState", 4);
        SetData("btEnd", now + (T.BLIND ? (T.GRACE * 1000).tointeger() : 0));
        SetData("btQuit", now + T.HOME_MS);
        if (!T.BLIND || T.GRACE <= 0) UnblindAll();
        return true;
    }

    // Eaten, unseen: the eaters' sight back after GRACE; each is sent on to its spot until it's there,
    // can't get there, turns to something else, or HOME_MS have passed. Then the bait goes for good.
    function After(now)
    {
        local T = ::TPBait, homes = Homes(), changed = false;
        if (now >= Get("btEnd", now) && IsDataSet("btBlind")) UnblindAll();
        if (homeBest == null) homeBest = {};
        foreach (id, h in clone homes) {
            local back = true, d = 0.0;
            if (Object.Exists(id) && T.Awake(id) && T.Alert(id) < 2 && h[1] != 0 && Object.Exists(h[1])) {
                local p = Object.Position(id), dx = p.x - h[0].x, dy = p.y - h[0].y;
                d = sqrt(dx * dx + dy * dy);
                back = d <= T.HOME_AT;
            }
            if (!back) {
                if (!(id in homeBest) || d < homeBest[id][0] - 1.0) homeBest[id] <- [d, now];   // getting there
                else if (now - homeBest[id][1] >= T.STUCK_MS) back = true;                       // can't: let it be
                if (!back && tickN % T.REORDER == 0) T.Goto(id, h[1]);
            }
            if (back) {
                if (h[1] != 0 && Object.Exists(h[1])) Object.Destroy(h[1]);
                delete homes[id]; changed = true;
                T.Dbg("bait " + self + ": " + id + " is back (or let be)");
            }
        }
        if (changed) SaveHomes(homes);
        if ((homes.len() > 0 || IsDataSet("btBlind")) && now < Get("btQuit", now)) return true;
        T.Dbg("bait " + self + " gone");
        Forget();
        Object.Destroy(self);
        return false;
    }
}

// On the player (set by tp_bait.dml via metaproperty TP_BaitMP).
class TPBaitCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPBait.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPBait.player = self;
            if (!::TPBait.EnsureArchetype()) ::TPBait.Log("ERROR: archetype " + ::TPBait.ARCH + " missing - is tp_bait.dml loaded?");
            ::TPBait.StockRegular();
        } catch (e) { ::TPBait.Log("ERROR: " + e); }
    }
    function OnBeginScript() { ::TPCommon.MissionLine(); ::TPBait.player = self; }
    // co-op: a bait's news to the other player's game (TPBaitNet; SendEvent's repeats below)
    function OnTPBaitNetOut() { ::TPNet.SendEvent(this, "TPBaitNet", message().data); }
    // The spots creatures were sent back to from a bait taken before it was eaten ("marker marker ..."):
    // removed HOME_MS later. Script data btMarks (saved): "marker:sim ms it goes;...".
    function OnTPBaitMarks()
    {
        local s = IsDataSet("btMarks") ? GetData("btMarks") : "", until = Engine.SimTime() + ::TPBait.HOME_MS;
        foreach (mk in ::TPNet.Words(message().data)) s += mk + ":" + until + ";";
        SetData("btMarks", s);
        ::TPCommon.StartChain(this, "btmGen", "TPBaitMarks", 5.0);
    }
    function OnTimer()
    {
        local m = message();
        if (m.name == "TPBaitNet") { ::TPNet.Send(m.name, m.data); return; }
        if (m.name != "TPBaitMarks" || !::TPCommon.ChainOK(this, "btmGen", m.data)) return;
        local now = Engine.SimTime(), keep = "", ma = Object.Named("Marker");
        try {
            foreach (part in split(IsDataSet("btMarks") ? GetData("btMarks") : "", ";")) {
                local w = split(part, ":");
                if (w.len() != 2) continue;
                local mk = w[0].tointeger();
                if (now < w[1].tointeger()) { keep += part + ";"; continue; }
                if (Object.Exists(mk) && ma != 0 && Object.InheritsFrom(mk, ma)) Object.Destroy(mk);
            }
        } catch (e) { ::TPBait.Log("ERROR: " + e); }
        if (keep == "") { if (IsDataSet("btMarks")) ClearData("btMarks"); return; }
        SetData("btMarks", keep);
        SetOneShotTimer("TPBaitMarks", 5.0, m.data);
    }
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
        local b = ::TPNet.NearestCopy(::TPBait.ARCH, ::TPNet.Vec(w, 1), 6.0);
        ::TPBait.Dbg("co-op: bait " + w[0] + " on the other game; our copy " + b);
        if (b == 0) return;
        // gone: the host's copy is told (it may have creatures to give their sight back); on the client's
        // game a bait copy takes no messages once the co-op relay has it, so it's taken away here
        if (w[0] == "gone") {
            if (::TPNet.Host()) { SendMessage(b, "TPBaitRemove"); return; }
            local gone = ::TPNet.RemoveCopy(b);              // (a network copy the game keeps: out of sight and reach)
            ::TPBait.Dbg("co-op: our copy " + b + (gone ? " removed" : " kept by the game: hidden"));
        }
        else if (w[0] == "eat") try { Property.Set(b, "FrobInfo", "World Action", 0); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }
    }
}

try { ::TPBait.EnsureArchetype(); } catch (e) { ::TPBait.Quiet(e, __WHERE__); }
::TPBait.Log("Meat Bait v" + ::TPBait.VERSION + " loaded");
if (!::TPBait.ENABLED) ::TPBait.Log("switched off in the settings file");
