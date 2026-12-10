// ============================================================================
//  Glass Eye  v1.1.3
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A copper-cased scrying eye with a glass lens. Throw it (like a Flash Bomb) round a corner or into
//  a room. While it's out, "Glass Eye: Look" sits in your inventory: use it to
//  see what the eye sees. Use it again, or move, and your view comes back.
//  Walk over and pick the eye up when you're done.
//
//  Guards can find it. One who sees it (with his own eyes: the game's vision
//  for "suspicious objects", which needs the eye to be in some light) walks
//  over, picks it up and hangs it on his belt. Look still works from there (you see what's in
//  front of him as he goes); pick his pocket, or knock him out, to get it back.
//
//  Bought for each mission, like other equipment.
//
//  Sold in the regular shop from Down in the Bonehoard. With the Black Market
//  mod it can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPEye <- {

    VERSION = "1.1.3"
    TAG     = "GlassEye"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_glasseye.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        eyeHeight      = ["EYE_HEIGHT", "num", 0, 6]
        moveLimit      = ["MOVE_LIMIT", "num", 0.05, 10]
        guardsTakeIt   = ["GUARDS_TAKE", "bool"]
        spotDistance   = ["SPOT_DIST", "num", 0, 500]
        spotLight      = ["SPOT_LIGHT", "num", 0, 1]
        guardSpeaks    = ["SPEAKS", "bool"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE        = 350
    REGULAR_FROM = 4         // campaign position: Down in the Bonehoard
    EYE_HEIGHT   = 0.6       // ft above where the eye rests that the view is taken from
    MOVE_LIMIT   = 0.3       // ft you can drift before the view comes back to you
    CLEAR        = 0.8       // ft the view keeps from walls
    GUARDS_TAKE  = true      // guards who see the eye pick it up
    SPOT_DIST    = 25.0      // ft: guards further away than this ignore it (0 = no limit)
    SPOT_LIGHT   = 0.15      // how lit the eye must be for a guard to notice it (0 dark .. 1 bright)
    SPEAKS       = true      // he says one of his "what's this?" lines when he notices it
    TAKE_REACH   = 3.0       // ft: close enough to pick it up
    FETCH_GIVEUP = 25.0      // s: a guard who can't reach it gives up (and ignores it for a minute)
    BELT_VIEW    = [0.9, 0.35, -0.3]   // the view from a guard's belt: ft ahead, to his right, up from his middle
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 1   // Black Market offer: tier, eyes per offer
    DEBUG        = false

    ARCH      = "TP_GlassEye"
    LOOK_ARCH = "TP_EyeLook"
    MODEL     = "tpeye"           // obj/tpeye.bin (+ obj/txt16/TPeye.png)
    NAME      = "Glass Eye"
    DESC      = "A copper-cased scrying eye. Throw it, then use 'Glass Eye: Look' to see what it sees; moving brings your view back. Pick it up again when you're done. A guard who spots it will take it, so you may have to pick his pocket."
    LOOK_NAME = "Glass Eye: Look"
    LOOK_DESC = "See what your Glass Eye sees. Use again, or move, to come back."
    TICK      = 0.1

    QV_STOCKED = "tp_eye_stocked"   // mission: regular shop stocked
    VIEW_NAME  = "TP_EyeView"       // the object the view rides on while looking

    configured = false
    player = 0
    view = null               // while looking: { eye, cam (the view's carrier), from (player pos) }

    // ---- Utilities (the shared ones are in tp_common.nut) ----
    function Contents(container)
    {
        local out = [];
        if (container == 0) return out;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), container, 0)) out.append(sLink(l).dest);
        return out;
    }
    function Carried(arch)
    {
        local a = Object.Named(arch), out = [];
        if (a != 0) foreach (o in Contents(player)) if (Object.InheritsFrom(o, a)) out.append(o);
        return out;
    }
    function InInventory(o) { return Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, o); }
    function Holder(o)
    {
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), 0, o)) return sLink(l).source;
        return 0;
    }
    function IsHuman(o) { local h = Object.Named("Human"); return h != 0 && Object.InheritsFrom(o, h); }

    // ---- Archetype setup (the archetypes themselves are created by tp_glasseye.dml)
    function EnsureArchetypes()
    {
        local a = Object.Named(ARCH), l = Object.Named(LOOK_ARCH);
        if (a == 0 || l == 0) return false;
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        Property.SetSimple(l, "ModelName", MODEL);
        Property.SetSimple(l, "GameName", "@tp: \"" + LOOK_NAME + "\"");
        Property.SetSimple(l, "GameDesc", "@tp: \"" + LOOK_DESC + "\"");
        // (all of this every load too: a save made with an older version restores old values)
        // the eye: thrown like the Flash Bomb (its physics), lands without a sound guards
        // notice (they hear every collision sound the game has; none is made for "Flesh")
        local fb = Object.Named("Flashbomb");
        try { if (fb != 0 && Property.Possessed(fb, "PhysAttr")) Property.CopyFrom(a, "PhysAttr", fb); } catch (e) {}
        try { Property.Set(a, "PhysAttr", "Elasticity", 0.3); } catch (e) {}
        Property.SetSimple(a, "Class Tags", "Material Flesh");
        Property.SetSimple(a, "CombineType", "TPGlassEye");
        Property.SetSimple(a, "CollisionType", 9);
        Property.SetSimple(a, "SalePrice", PRICE);
        // the look token: can't be dropped, "use" runs its script
        try { Property.Set(l, "FrobInfo", "World Action", 0); } catch (e) {}
        try { Property.Set(l, "FrobInfo", "Inv Action", 2); } catch (e) {}
        try { Property.SetSimple(l, "NoDrop", true); } catch (e) {}
        Property.SetSimple(l, "CombineType", "TPEyeLook");
        configured = true;
        Dbg("archetypes configured");
        return true;
    }

    function Keep() { SyncLook(); }
    // Not for sale while you bring one from your last mission (Persistent Equipment carries items).
    function Owned() { return ("TPEquip" in getroottable()) && ::TPEquip.Owned(ARCH) > 0; }
    function StockRegular()
    {
        if (!ENABLED) return;
        if (Q(QV_STOCKED) == 1 || Object.Named("TP_Eye_Shop") > 0) return;
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        if (Owned()) { Log("Not stocked: you already have a glass eye"); return; }
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Eye_Shop");
        PutIn(o, store);
        Log("Shop stocked: glass eye @ " + PRICE + "g");
    }

    // Every Glass Eye in the mission: each eye adds itself when its script starts; the first
    // call after a load also looks through all objects once (in case the eyes started first).
    eyes = {}
    eyesScanned = false
    function Eyes()
    {
        if (!eyesScanned) {
            eyesScanned = true;
            local a = Object.Named(ARCH);
            if (a != 0) for (local o = 1; o <= MAX_OBJ; o++) if (Object.Exists(o) && Object.InheritsFrom(o, a)) {
                if (IsStandIn(o)) { Object.Destroy(o); continue; }   // co-op stand-ins in a saved game: the client's eyes aren't in it
                eyes[o] <- true;
            }
        }
        // (an id in the list may since belong to something else: an eye merged into another one's stack is
        // destroyed and its number reused - co-op run e2, where the client reported it as an eye lying out)
        local out = [], gone = [], a = Object.Named(ARCH);
        foreach (o, _ in eyes) { if (Object.Exists(o) && a != 0 && Object.InheritsFrom(o, a) && !IsStandIn(o)) out.append(o); else gone.append(o); }
        foreach (o in gone) delete eyes[o];
        out.sort();
        return out;
    }
    // The thrown eye lying in the world (0 = none): one that isn't in anything (not carried,
    // not in the shop or a chest).
    function OutEye()
    {
        foreach (o in Eyes()) if (!InInventory(o) && !IsPlaced(o) && !(o in onGuard)) return o;   // (a found one lying where it was left isn't out)
        return 0;
    }
    // An eye hanging on a guard's belt: [eye, guard] (or null)
    function BeltEye()
    {
        foreach (o in Eyes()) {
            local h = HolderOf(o);
            if (h != 0 && h != player && IsHuman(h)) return [o, h];
        }
        return null;
    }
    // The eye you can look through: { eye, guard (0 = lying out) } or null
    function LookEye()
    {
        local e = OutEye();
        if (e != 0) return { eye = e, guard = 0 };
        local b = BeltEye();
        return (b == null) ? null : { eye = b[0], guard = b[1] };
    }

    // The "Look" token is carried exactly while an eye is out (or on a guard).
    function SyncLook()
    {
        local tokens = Carried(LOOK_ARCH), le = LookEye(), eye = (le == null) ? 0 : le.eye;
        if (eye != 0 && tokens.len() == 0) PutIn(Object.Create(Object.Named(LOOK_ARCH)), player);
        if (eye == 0) foreach (t in tokens) Object.Destroy(t);
        if (eye == 0 && view != null) Stop("the eye is gone");
    }

    // ---- Looking through it ---------------------------------------------------
    function Start()
    {
        local le = LookEye();
        if (le == null) { DarkUI.TextMessage("Your Glass Eye isn't out.", 0, 2000); return; }
        if (le.guard != 0) { StartBelt(le.eye, le.guard); return; }
        local eye = le.eye;
        // the view sits a little above the eye, facing the way it was thrown
        local p = Object.Position(eye), h = 0.0;
        try { h = GetHeading(eye); } catch (e) {}
        // ...and kept a little clear of walls (a view right against one shows the void behind it)
        local at = vector(p.x, p.y, p.z + EYE_HEIGHT), hit = vector();
        try { if (Engine.PortalRaycast(vector(p.x, p.y, p.z + 0.1), at, hit)) at = vector(p.x, p.y, hit.z - 0.15); } catch (e) {}
        for (local pass = 0; pass < 2; pass++) {
            for (local k = 0; k < 8; k++) {
                local a = k * PI / 4, to = vector(at.x + cos(a) * CLEAR, at.y + sin(a) * CLEAR, at.z);
                try {
                    if (Engine.PortalRaycast(at, to, hit)) {
                        local d = sqrt((hit.x - at.x) * (hit.x - at.x) + (hit.y - at.y) * (hit.y - at.y));
                        at = vector(at.x - cos(a) * (CLEAR - d), at.y - sin(a) * (CLEAR - d), at.z);
                    }
                } catch (e) {}
            }
        }
        local cam = Object.BeginCreate(Object.Named("Marker"));
        try { Object.SetName(cam, VIEW_NAME); } catch (e) {}
        Object.Teleport(cam, at, vector(0, 0, h));
        Object.EndCreate(cam);
        view = { eye = eye, cam = cam, from = Object.Position(player), t0 = Engine.SimTime(), attached = false, guard = 0 };
        Dbg("looking through eye " + eye + " (view " + cam + ")");
    }
    // From a guard's belt: the view rides along with him, looking where he faces.
    function StartBelt(eye, guard)
    {
        local cam = Object.BeginCreate(Object.Named("Marker"));
        try { Object.SetName(cam, VIEW_NAME); } catch (e) {}
        Object.Teleport(cam, Object.Position(guard), Object.Facing(guard));
        Object.EndCreate(cam);
        local l = 0;
        try {
            l = Link.Create(LinkTools.LinkKindNamed("DetailAttachement"), cam, guard);
            LinkTools.LinkSetData(l, "Type", 0);
            LinkTools.LinkSetData(l, "rel pos", vector(BELT_VIEW[0], -BELT_VIEW[1], BELT_VIEW[2]));
            LinkTools.LinkSetData(l, "rel rot", vector(0, 0, 0));
        } catch (e) { Log("couldn't ride on guard " + guard + ": " + e); Object.Destroy(cam); return; }
        view = { eye = eye, cam = cam, from = Object.Position(player), t0 = Engine.SimTime(), attached = false, guard = guard };
        Dbg("looking from guard " + guard + "'s belt (eye " + eye + ", view " + cam + ")");
    }
    function GetHeading(eye) { return (eye in heading) ? heading[eye] : Object.Facing(player).z; }   // (lost on load: then your own heading)
    heading = {}              // eye -> heading it was thrown with

    function Stop(why)
    {
        if (view == null) return;
        try { Camera.CameraReturn(view.cam); } catch (e) {}
        try { if (Object.Exists(view.eye)) Property.Remove(view.eye, "RenderType"); } catch (e) {}
        try { if (Camera.IsRemote()) Camera.ForceCameraReturn(); } catch (e) {}
        if (Object.Exists(view.cam)) Object.Destroy(view.cam);
        Dbg("view back (" + why + ")");
        view = null;
    }
    function Toggle() { if (view != null) Stop("used again"); else Start(); }

    // ---- Guards finding it ---------------------------------------------------------
    // Every half second, while an eye lies out: a guard who can see it (near, in front of him,
    // nothing in between) walks over and puts it on his belt.
    humans = null           // the mission's people (found once)
    fetch = null            // { guard, eye, t0, order }
    ignore = {}             // guard -> time he stops ignoring the eye (couldn't reach it)
    nextLook = 0
    function People()
    {
        if (humans != null) return humans;
        humans = [];
        local h = Object.Named("Human");
        if (h != 0) for (local o = 1; o <= MAX_OBJ; o++) if (Object.Exists(o) && Object.InheritsFrom(o, h) && o != player) humans.append(o);
        Dbg(humans.len() + " people in the mission");
        return humans;
    }
    function Drunk(g)
    {
        local v = "";
        try { v = Property.Get(g, "SpchVoice"); } catch (e) {}
        return typeof v == "string" && v.tolower().find("drunk") != null;
    }
    function Awake(g)
    {
        if (!Object.Exists(g)) return false;
        local mode = 0;
        try { mode = Property.Get(g, "AI_Mode"); } catch (e) {}
        if (mode == 5) return false;                           // dead or knocked out
        try { if (Property.Possessed(g, "HitPoints") && Property.Get(g, "HitPoints") <= 0) return false; } catch (e) {}   // dying
        local ko = Object.Named("M-KnockedOut");
        return !(ko != 0 && Object.HasMetaProperty(g, ko));
    }
    // Searching for or chasing someone (alert 2 or 3): he has better things to do than pick up
    // an eye (and an eye shouldn't be a way to call off a chase).
    function Busy(g)
    {
        local level = 0;
        try { level = Property.Get(g, "AI_Alertness", "Level"); } catch (e) {}
        return level >= 2;
    }
    // Has he noticed it? The game's vision makes a link from a guard to a suspicious object he
    // sees (in enough light, in his view); checked every few seconds.
    function Noticed(g, eye)
    {
        local seen = false;
        try { seen = Link.AnyExist(LinkTools.LinkKindNamed("AISuspiciousLink"), g, eye); } catch (e) {}
        if (!seen || Smoked(g, eye)) return false;
        if (SPOT_DIST <= 0) return true;
        local gp = Object.Position(g), ep = Object.Position(eye);
        local dx = ep.x - gp.x, dy = ep.y - gp.y, dz = ep.z - gp.z;
        return dx * dx + dy * dy + dz * dz <= SPOT_DIST * SPOT_DIST;
    }
    // Smoke Bombs (if on): an eye inside a cloud or behind one is hidden from him, as you are
    // (and, as with you, not from close up). His sighting counts again once the smoke clears.
    function Smoked(g, eye)
    {
        if (!("TPSmoke" in getroottable()) || !("clouds" in ::TPSmoke) || ::TPSmoke.clouds.len() == 0) return false;
        local S = ::TPSmoke, gp = Object.Position(g), ep = Object.Position(eye);
        local dx = ep.x - gp.x, dy = ep.y - gp.y, dz = ep.z - gp.z;
        if (dx * dx + dy * dy + dz * dz <= S.CLOSE_RANGE * S.CLOSE_RANGE) return false;
        foreach (c in S.clouds) if (S.Blocks(c, gp.x, gp.y, gp.z + 1.0, ep.x, ep.y, ep.z)) { Dbg("guard " + g + " can't see the eye through the smoke"); return true; }
        return false;
    }
    // Guards notice it with the game's own vision for suspicious objects (it needs some light).
    // Set on each eye as it lands: the game only watches objects that have it themselves.
    function MakeNoticeable(eye)
    {
        if (!GUARDS_TAKE) return;
        try {
            Property.Set(eye, "SuspObj", "Is Suspicious", true);
            Property.Set(eye, "SuspObj", "Suspicious Type", "tpglasseye");
            Property.Set(eye, "SuspObj", "Minimum Light Level", SPOT_LIGHT.tofloat());
        } catch (e) { Log("couldn't make the eye noticeable: " + e); }
    }
    // Forget who saw it before (it was picked up and thrown again).
    function Unnotice(eye)
    {
        try {
            local kind = LinkTools.LinkKindNamed("AISuspiciousLink"), gone = [];
            foreach (l in Link.GetAll(kind, 0, eye)) gone.append(l);
            foreach (l in gone) Link.Destroy(l);
        } catch (e) {}
    }
    // He says something, in his own voice: raising him to the first alert level makes the game
    // play his own "Huh? Something there?" line (positional, subtitled), as any guard would. He
    // settles back once he has the eye.
    QV_FETCHER = "tp_eye_fetcher"      // mission: the guard raised to alert 1 (to settle after a load)
    function Say(g)
    {
        if (!SPEAKS) return;
        Quest.Set(QV_FETCHER, g, eQuestDataType.kQuestDataMission);
        local ok = "?";
        try { ok = AI.SetMinimumAlert(g, eAIScriptAlertLevel.kLowAlert); } catch (e) { ok = "ERR " + e; }
        Dbg("guard " + g + " is puzzled (alert 1 -> " + ok + ")");
    }
    function Settle(g)
    {
        if (Q(QV_FETCHER) == g) Quest.Set(QV_FETCHER, 0, eQuestDataType.kQuestDataMission);
        if (!SPEAKS || g == 0 || !Object.Exists(g)) return;
        try { AI.SetMinimumAlert(g, eAIScriptAlertLevel.kNoAlert); } catch (e) {}
    }
    function Order(g, eye)
    {
        try { AI.MakeGotoObjLoc(g, eye, eAIScriptSpeed.kNormalSpeed, eAIActionPriority.kHighPriorityAction); }
        catch (e) { Dbg("goto order failed: " + e); }
    }
    function Guards()
    {
        if (!GUARDS_TAKE || !::TPNet.Host()) return;   // (co-op: on the client's copy the guards are the host's)
        local now = Engine.SimTime();
        if (fetch != null) {
            local F = fetch;
            if (!Object.Exists(F.eye) || InInventory(F.eye) || !Awake(F.guard)) { Dbg("fetch off"); Settle(F.guard); fetch = null; return; }
            if (Busy(F.guard)) { ignore[F.guard] <- now + 30000; Settle(F.guard); Dbg("guard " + F.guard + " is on alert - fetch off"); fetch = null; return; }
            local gp = Object.Position(F.guard), ep = Object.Position(F.eye);
            local dx = ep.x - gp.x, dy = ep.y - gp.y;
            if (dx * dx + dy * dy <= TAKE_REACH * TAKE_REACH && fabs(ep.z - gp.z) < 5.0) { Take(F.guard, F.eye); fetch = null; return; }
            if (now - F.t0 > FETCH_GIVEUP * 1000) { ignore[F.guard] <- now + 60000; Settle(F.guard); Dbg("guard " + F.guard + " gave up on the eye"); fetch = null; return; }
            if (now - F.order > 3000) { Order(F.guard, F.eye); F.order = now; }
            return;
        }
        if (now < nextLook) return;
        nextLook = now + 500;
        local list = [], eye = OutEye();
        if (eye != 0) list.append(eye);
        foreach (id, o in standins) if (Object.Exists(o) && !InInventory(o)) list.append(o);   // co-op: the client's eyes
        if (list.len() == 0) return;
        foreach (g in People()) {
            if ((g in ignore) && ignore[g] > now) continue;
            if (!Awake(g) || Drunk(g) || Busy(g)) continue;   // drunks don't notice it
            foreach (e in list) {
                if (!Noticed(g, e)) continue;
                fetch = { guard = g, eye = e, t0 = now, order = now };
                Order(g, e);
                Say(g);
                Log("guard " + g + " has spotted " + (IsStandIn(e) ? "the other player's" : "your") + " Glass Eye");
                return;
            }
        }
    }
    function Take(g, eye)
    {
        if (view != null && view.eye == eye) Stop("a guard picked it up");
        try { Property.Remove(eye, "RenderType"); } catch (e) {}
        try { Container.Add(eye, g, -1, 0); }                 // -1: on his belt, like a key
        catch (e) { Link.Create(LinkTools.LinkKindNamed("Contains"), g, eye); }
        Unnotice(eye);
        Settle(g);
        local id = StandInOf(eye);
        Log("guard " + g + " picked up " + (id != null ? "the other player's" : "your") + " Glass Eye");
        SyncLook();
        if (id != null) ::TPNet.Send("TPEyeTaken", id + " " + g);   // co-op: their eye goes to him on their copy
    }

    // every TICK
    function Tick()
    {
        try { Guards(); } catch (e) { Log("ERROR (guards): " + e); }
        if (::TPNet.On()) try { FollowGuards(); NetReport(); } catch (e) { Log("ERROR (co-op): " + e); }
        if (view == null) return;
        local V = view;
        if (!V.attached) {
            // attach a moment after the carrier exists (things made this frame can't host the view)
            if (Engine.SimTime() - V.t0 < 50) return;
            try { Camera.DynamicAttach(V.cam); V.attached = true; } catch (e) { Log("couldn't look: " + e); Stop("attach failed"); return; }
            try { Property.SetSimple(V.eye, "RenderType", 1); } catch (e) {}    // don't see the eye itself
            return;
        }
        if (!Object.Exists(V.eye) || HolderOf(V.eye) != V.guard) { Stop("the eye moved"); return; }
        local pp = Object.Position(player), dx = pp.x - V.from.x, dy = pp.y - V.from.y, dz = pp.z - V.from.z;
        if (dx * dx + dy * dy + dz * dz > MOVE_LIMIT * MOVE_LIMIT) Stop("you moved");
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // An eye stays on its owner's copy (its view is theirs), but the guards think on the host's copy,
    // so they never saw an eye the client threw. Now the client reports its eyes once a second
    // (TPEyeState "<eye> <pos>" lying out, "<eye> g<guard>" on a guard's belt, entries split by ";").
    // The host keeps a stand-in for each: an eye its guards notice and fetch like any other, which
    // its player can't take. When a guard takes one, the host says so (TPEyeTaken "<eye> <guard>")
    // and the client's own eye hangs at that guard's belt (on its copy only): Look works from there,
    // and frobbing it (pick his pocket) gets it back. The host's own eye works as before.
    STANDIN  = "TP_EyeStandIn_"   // stand-in names (a saved game can hold them: removed on load)
    standins = {}           // host: the client's eye id -> stand-in
    onGuard  = {}           // client: our eye -> the guard whose belt it hangs at
    netTick  = 0
    netLast  = -100000      // client: when an eye was last reported
    function IsStandIn(o) { local n = Object.GetName(o); return n != null && n.find(STANDIN) == 0; }
    function StandInOf(o)
    {
        if (!IsStandIn(o)) return null;
        foreach (id, s in standins) if (s == o) return id;
        return null;
    }
    function HolderOf(o) { return (o in onGuard) ? onGuard[o] : Holder(o); }

    // client, every second: our eyes that are out
    function NetReport()
    {
        if (!::TPNet.Client() || ++netTick % 10 != 0) return;
        local s = "", now = Engine.SimTime();
        foreach (o in Eyes()) {
            if (InInventory(o) || IsPlaced(o)) continue;
            if (o in onGuard) { s += (s.len() ? ";" : "") + o + " g" + onGuard[o]; continue; }
            local v = vector();
            try { Physics.GetVelocity(o, v); } catch (e) {}
            if (v.Length() > 1.0) continue;                      // still flying or rolling
            local p = Object.Position(o);
            s += (s.len() ? ";" : "") + o + format(" %.2f %.2f %.2f", p.x, p.y, p.z);
        }
        if (s.len() > 0) netLast = now;
        else if (now >= netLast && now - netLast > 5000) return;   // nothing out for a while: quiet
        ::TPNet.Send("TPEyeState", s.len() > 0 ? s : "-");
    }
    // host: the client's eyes as reported
    function NetState(d)
    {
        if (!::TPNet.On() || !::TPNet.Host()) return;
        local listed = {};
        foreach (part in split(d + "", ";")) {
            local p = split(part, " ");
            if (p.len() < 2) continue;
            local id = p[0].tointeger();
            listed[id] <- true;
            local o = (id in standins) ? standins[id] : 0;
            if (o != 0 && (!Object.Exists(o) || !IsStandIn(o))) o = 0;
            if (p[1].len() > 1 && p[1].slice(0, 1) == "g") {     // on a guard (put back after a lost stand-in)
                local g = p[1].slice(1).tointeger();
                if (!Object.Exists(g)) continue;
                if (o == 0) o = StandIn(id, Object.Position(g));
                if (o != 0 && Holder(o) != g) try { Container.Add(o, g, -1, 0); } catch (e) {}
                continue;
            }
            if (p.len() < 4) continue;
            local pos = vector(p[1].tofloat(), p[2].tofloat(), p[3].tofloat());
            if (o == 0) { StandIn(id, pos); continue; }
            local h = Holder(o);
            if (h != 0) { ::TPNet.Send("TPEyeTaken", id + " " + h); continue; }   // a guard has it: again, in case it was lost
            if ((Object.Position(o) - pos).Length() > 0.5) {
                Object.Teleport(o, pos, Object.Facing(o));
                try { Physics.ControlCurrentPosition(o); Physics.ControlCurrentRotation(o); } catch (e) {}
            }
        }
        foreach (id, o in clone standins) {
            if (id in listed) continue;                           // taken back, or gone, on the client's copy
            if (Object.Exists(o) && IsStandIn(o)) Object.Destroy(o);
            delete standins[id];
        }
    }
    function StandIn(id, pos)
    {
        local a = Object.Named(ARCH);
        if (a == 0) return 0;
        local o = Object.BeginCreate(a);
        if (!o) return 0;
        try { Object.SetName(o, STANDIN + o); } catch (e) {}
        Object.Teleport(o, pos, vector(0, 0, 0));
        Object.EndCreate(o);
        try { Property.Set(o, "FrobInfo", "World Action", 0); } catch (e) {}   // the host's player can't take it
        try { Physics.ControlCurrentPosition(o); Physics.ControlCurrentRotation(o); } catch (e) {}
        MakeNoticeable(o);
        standins[id] <- o;
        Dbg("co-op: stand-in " + o + " for the other player's eye " + id);
        return o;
    }
    // client: a guard on the host's copy took our eye
    function NetTaken(d)
    {
        if (!::TPNet.Client()) return;
        local p = split(d + "", " "), a = Object.Named(ARCH);
        if (p.len() < 2 || a == 0) return;
        local eye = p[0].tointeger(), g = p[1].tointeger();
        if (!Object.Exists(eye) || !Object.InheritsFrom(eye, a) || InInventory(eye) || !Object.Exists(g)) return;
        if ((eye in onGuard) && onGuard[eye] == g) return;
        if (view != null && view.eye == eye) Stop("a guard picked it up");
        onGuard[eye] <- g;
        FollowGuards();
        Log("guard " + g + " picked up your Glass Eye");
        SyncLook();
    }
    // client: our eyes at their guards' belts (moved with them every tick)
    function FollowGuards()
    {
        foreach (eye, g in clone onGuard) {
            if (!Object.Exists(eye) || InInventory(eye) || !Object.Exists(g)) {
                delete onGuard[eye];
                if (Object.Exists(eye)) try { Physics.StopControlPosition(eye); Physics.StopControlRotation(eye); } catch (e) {}
                continue;
            }
            Object.Teleport(eye, Object.ObjectToWorld(g, vector(0.25, -0.55, -0.6)), Object.Facing(g));
            try { Physics.SetVelocity(eye, vector(0, 0, 0)); Physics.ControlCurrentPosition(eye); Physics.ControlCurrentRotation(eye); } catch (e) {}
        }
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPEye.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[GlassEye]", ::TPConfig.Root(), "tp_glasseye.json");
    if ("settings" in cfg) ::TPConfig.Apply("[GlassEye]", ::TPEye, ::TPEye.SETTINGS, cfg.settings);
    local T = ::TPEye;
    T.ApplyMarket();
}

// Offer it on the Black Market too (only before the regular shop sells it).
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};
if (::TPEye.ENABLED) ::TPMarketRegistry[::TPEye.ARCH] <- {
    arch = ::TPEye.ARCH, tier = ::TPEye.BM_TIER, smin = ::TPEye.BM_MIN, smax = ::TPEye.BM_MAX, price = ::TPEye.PRICE,
    name = ::TPEye.NAME, desc = ::TPEye.DESC, regularFrom = ::TPEye.REGULAR_FROM,
    canOffer = function() { return !::TPEye.Owned(); }
};

// Carried to the next mission by Persistent Equipment (Taffer's Economy): at most 1 with its limit on.
// Registered even when switched off, so its count is kept for when it's back on.
if (!("TPItemRegistry" in getroottable())) ::TPItemRegistry <- {};
::TPItemRegistry[::TPEye.ARCH] <- { arch = ::TPEye.ARCH, enabled = ::TPEye.ENABLED, carry = 1 };

// Found in the levels (Taffer's Tools "Found in the Levels" part): now and then one turns up in a
// chest or beside loot. weight = how often, compared with the other tools; smin/smax = how many.
if (!("TPFindRegistry" in getroottable())) ::TPFindRegistry <- {};
if (::TPEye.ENABLED) ::TPFindRegistry[::TPEye.ARCH] <- { arch = ::TPEye.ARCH, name = ::TPEye.NAME, weight = 1, smin = 1, smax = 1,
    canFind = function() { return !::TPEye.Owned(); } };   // not while you bring one from the last mission

// Weapon Wheel+ (optional): the eye and its Look on the tools wheel.
if (!("TPWheelRegistry" in getroottable())) ::TPWheelRegistry <- {};
if (::TPEye.ENABLED) ::TPWheelRegistry["tp_glasseye"] <- {
    wheel = "tools", after = ["tp_listencone", "compass"], key = "tp_glasseye", arch = [::TPEye.ARCH, ::TPEye.LOOK_ARCH],
    label = ::TPEye.NAME, desc = ::TPEye.DESC
};

// On the eye (set by tp_glasseye.dml).
class TPGlassEyeScript extends SqRootScript
{
    function OnBeginScript()
    {
        ::TPEye.eyes[self] <- true;
        if (IsDataSet("heading")) ::TPEye.heading[self] <- GetData("heading");
        try { Physics.SubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
    }
    function OnEndScript() { try { Physics.UnsubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {} }
    function OnPhysCollision()
    {
        if (IsDataSet("out") || ::TPEye.InInventory(self) || ::TPEye.IsPlaced(self)) return;   // left lying in the mission: not thrown
        if (::TPEye.IsStandIn(self)) return;   // co-op: the host's stand-in for the client's eye
        local other = message().collObj;
        if (other != 0 && other == ::TPEye.player) return;           // leaving the thrower's hand
        // landed: it's out
        SetData("out", 1);
        local T = ::TPEye;
        T.Unnotice(self);
        T.MakeNoticeable(self);
        local h = Object.Facing(T.player).z;
        T.heading[self] <- h;
        SetData("heading", h);
        T.SyncLook();
        T.Dbg("eye " + self + " landed");
    }
    function OnCombine() { try { ::TPEye.Unplace(message().combiner); } catch (e) {} }   // a found one added to this stack
    function OnDestroy() { ::TPEye.Forget(self); if (self in ::TPEye.eyes) delete ::TPEye.eyes[self]; }   // gone without being picked up (or merged into another eye)
    // picked up (by you or a guard), pickpocketed back, or put in a chest: it isn't out any
    // more; old sightings are forgotten and the Look token follows where it is now
    function OnContained()
    {
        local T = ::TPEye;
        T.ContainedMsg(self, message());
        if (IsDataSet("out")) ClearData("out");
        if (self in T.onGuard) {                    // co-op: taken back from a guard's belt
            delete T.onGuard[self];
            try { Physics.StopControlPosition(self); Physics.StopControlRotation(self); } catch (e) {}
        }
        T.Unnotice(self);
        T.SyncLook();
        T.Dbg("eye " + self + " contained (" + T.Holder(self) + ")");
    }
}

// On the Look token: use it to look through the eye (or come back).
class TPEyeLookScript extends SqRootScript
{
    function OnFrobInvBegin() { try { ::TPEye.Toggle(); } catch (e) { ::TPEye.Log("ERROR: " + e); } }
}

// On the player (set by tp_glasseye.dml via metaproperty TP_EyeMP).
class TPEyeCtl extends SqRootScript
{
    constructor()
    {
        try {
            ::TPEye.player = self;
            if (!::TPEye.EnsureArchetypes()) ::TPEye.Log("ERROR: archetypes missing - is tp_glasseye.dml loaded?");
            ::TPEye.StockRegular();
        } catch (e) { ::TPEye.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        local T = ::TPEye;
        T.player = self;
        // a saved game: never resume inside the eye's view; find eyes that are out
        try { if (Camera.IsRemote()) Camera.ForceCameraReturn(); } catch (e) {}
        T.view = null;
        T.fetch = null; T.humans = null; T.ignore = {}; T.eyes = {}; T.eyesScanned = false;
        T.standins = {}; T.onGuard = {};
        local old = Object.Named(T.VIEW_NAME);
        if (old != 0) try { Object.Destroy(old); } catch (e) {}
        local uneasy = T.Q(T.QV_FETCHER);              // saved while a guard walked to the eye
        if (uneasy != 0) T.Settle(uneasy);
        local out = T.OutEye();                       // saved mid-look: show the eye again
        if (out != 0) try { Property.Remove(out, "RenderType"); } catch (e) {}
        local chain = (IsDataSet("eyeChain") ? GetData("eyeChain") : 0) + 1;
        SetData("eyeChain", chain);
        SetOneShotTimer("TPEyeKeep", 0.5, chain);
        SetOneShotTimer("TPEyeTick", T.TICK, chain);
    }
    function OnTimer()
    {
        local m = message();
        if (m.data != GetData("eyeChain")) return;
        if (m.name == "TPEyeKeep") { try { ::TPEye.Keep(); } catch (e) { ::TPEye.Log("ERROR: " + e); } return; }
        if (m.name == "TPEyeTick") {
            try { ::TPEye.Tick(); } catch (e) { ::TPEye.Log("ERROR: " + e); }
            SetOneShotTimer("TPEyeTick", ::TPEye.TICK, m.data);
        }
    }
}

// On every avatar (tp_glasseye.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPEyeNet extends SqRootScript
{
    function OnTPEyeState() { try { ::TPEye.NetState(message().data); } catch (e) { ::TPEye.Log("ERROR (co-op eyes): " + e); } }
    function OnTPEyeTaken() { try { ::TPEye.NetTaken(message().data); } catch (e) { ::TPEye.Log("ERROR (co-op eye taken): " + e); } }
}

try { ::TPEye.EnsureArchetypes(); } catch (e) {}
::TPEye.Log("Glass Eye v" + ::TPEye.VERSION + " loaded");
if (!::TPEye.ENABLED) ::TPEye.Log("switched off in the settings file");
