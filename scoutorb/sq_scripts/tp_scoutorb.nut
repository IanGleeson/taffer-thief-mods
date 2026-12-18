// ============================================================================
//  Scouting Orb  v1.1.4
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A ball of smoky glass in a brass cage. Use it and you throw it, and your
//  view goes with it: you see from the orb as it flies, rolls and comes to
//  rest. Move, or press use again, and your view comes back.
//  The orb stays where it landed; walk over and pick it up to use it again.
//  Guards pay it no mind. (From Thief II.)
//
//  How: the orb is thrown by this script, and the game's camera rides a point
//  just above it (the orb itself is held from spinning, so the view doesn't
//  tumble or dip into the floor). Once it stops, the view settles on a point
//  above it kept clear of walls.
//  The game's use key brings the camera back by itself; moving brings it back
//  too. The view is framed by the orb's frosted glass.
//
//  Sold in the regular shop from Cragscleft Prison (Thief II's second shop).
//  With the Black Market mod it can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPOrb <- {

    VERSION = "1.1.4"
    TAG     = "ScoutingOrb"   // log prefix
    ENABLED = true         // false: this part is switched off (settings file)

    // ---- settings file (config/tp_scoutorb.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        throwSpeed     = ["THROW_SPEED", "num", 1, 100]
        eyeHeight      = ["EYE_HEIGHT", "num", 0, 6]
        lens           = ["LENS", "bool"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 300
    REGULAR_FROM  = 3        // campaign position: Cragscleft Prison
    REGULAR_STACK = 2
    THROW_SPEED   = 28.0     // ft/s
    EYE_HEIGHT    = 0.35     // ft above the resting orb that the view is taken from
    LENS          = true     // frame the view with the orb's frosted glass
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 1   // Black Market offer: tier, orbs per offer
    DEBUG         = false

    ARCH      = "TP_ScoutOrb"
    MODEL     = "tporb"        // obj/tporb.bin (+ obj/txt16/TPorb.png)
    LENS_PIC  = "TPorb_lens"   // intrface/TPorb_lens.png
    NAME      = "Scouting Orb"
    DESC      = "A ball of smoky glass in a brass cage. Use it to throw it and see from wherever it goes. Move, or press use again, to bring your view back, then pick the orb up again."
    CLEAR     = 0.6            // ft the resting view keeps from walls
    PITCH_MAX = 80.0           // degrees up or down mouse look can tip the resting view
    MOVE_LIMIT = 0.3           // ft you can drift before the view comes back (when the game lets you move)
    TICK      = 0.05

    QV_STOCKED = "tp_orb_stocked"    // mission: regular shop stocked
    SHOP_NAME  = "TP_Orb_Shop"   // the regular shop's object
    SHOP_NOUN  = "scouting orbs"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    VIEW_NAME  = "TP_OrbView"        // the point the view rests on once the orb stops

    player = 0
    view = null      // while looking: { orb, rider (rides above the orb), cam (resting point, 0 = none yet), t0, attached, rest }

    // ---- Archetype setup (the archetype itself is created by tp_scoutorb.dml) ----
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);
        SetShopProps(a);                   // name, description (with its price) and price
        Property.SetSimple(a, "CombineType", "TPScoutOrb");
        try { Property.Set(a, "FrobInfo", "World Action", 1); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        try { Property.Set(a, "FrobInfo", "Inv Action", 2); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        // a ball: the Mine's body, a Flash Bomb's bounce, and no sound guards hear when it lands
        local mine = Object.Named("Mine"), fb = Object.Named("Flashbomb");
        foreach (pair in [["PhysType", mine], ["PhysDims", mine], ["PhysAttr", fb]]) {
            try { if (pair[1] != 0 && Property.Possessed(pair[1], pair[0])) Property.CopyFrom(a, pair[0], pair[1]); }
            catch (e) { Dbg("copy " + pair[0] + " failed: " + e); }
        }
        try { Property.Set(a, "PhysAttr", "Elasticity", 0.35); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        Property.SetSimple(a, "Class Tags", "Material Flesh");
        DbgOnce("archetype", "archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- Throwing --------------------------------------------------------------------
    function Use(stack, script)
    {
        if (view != null) { Stop("used again"); return; }
        local p = player;
        if (p == 0 || !Object.Exists(p)) p = Object.Named("Player");
        if (p == 0) return;
        if (("TPEye" in getroottable()) && ::TPEye.view != null) try { ::TPEye.Stop("a scouting orb was thrown"); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        local cp = Camera.GetPosition(), f = Camera.GetFacing();
        local h = f.z * PI / 180.0, pt = f.y * PI / 180.0;
        local dir = vector(cos(pt) * cos(h), cos(pt) * sin(h), -sin(pt));
        local at = vector(cp.x + dir.x * 1.2, cp.y + dir.y * 1.2, cp.z + dir.z * 1.2 - 0.3), hit = vector();
        try { if (Engine.PortalRaycast(cp, at, hit)) at = vector(cp.x + dir.x * 0.3, cp.y + dir.y * 0.3, cp.z - 0.3); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        // always a new orb (one taken out of the inventory by a script stays without its physics, hanging
        // in the air: co-op run t2c1); the stack loses one, or goes (at the end: this is its script)
        local o = CreateAt(ARCH, at, vector(0, 0, f.z));
        try { Physics.SetVelocity(o, vector(dir.x * THROW_SPEED, dir.y * THROW_SPEED, dir.z * THROW_SPEED + 2.0)); } catch (e) { Log("ERROR: couldn't throw the orb: " + e); }
        try { Physics.ControlCurrentRotation(o); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }          // no spinning: the view stays level
        // the view rides a point just above the orb (the engine carries it along every frame)
        local rider = Object.BeginCreate(Object.Named("Marker"));
        try { Object.SetName(rider, VIEW_NAME + "_Ride"); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        Object.Teleport(rider, vector(at.x, at.y, at.z + EYE_HEIGHT), vector(0, 0, f.z));
        Object.EndCreate(rider);
        if (Attach(rider, o, vector(0, 0, EYE_HEIGHT)) == 0) Log("ERROR: the view couldn't be fixed to the orb: " + ::TPCommon.attachWhy);
        view = { orb = o, rider = rider, cam = 0, t0 = Engine.SimTime(), attached = false, rest = 0 };
        script.SendMessage(p, "TPOrbWatch");
        local left = TakeOne(stack);
        Dbg("threw orb " + o + (left > 0 ? " (" + left + " left)" : " (the last)"));
    }

    // A saved game was loaded (the scripts start again, and the view with its points isn't kept):
    // the view points saved with it go, and the camera comes back if the save was made while looking.
    function SweepViews()
    {
        foreach (n in [VIEW_NAME, VIEW_NAME + "_Ride"])
            for (local i = 0, o; i < 8 && (o = Object.Named(n)) != 0; i++) {
                try { Object.Destroy(o); } catch (e) { Log("ERROR: couldn't remove the old view point " + n + ": " + e); break; }
            }
        try { if (Camera.IsRemote()) Camera.ForceCameraReturn(); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
    }
    // An orb that was saved while you looked through it: hidden and held from spinning. Seen again.
    function Unhide(o)
    {
        local rt = 0;
        try { if (Property.Possessed(o, "RenderType")) rt = Property.Get(o, "RenderType"); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        if (rt != 1) return;
        Show(o);
        try { Physics.StopControlRotation(o); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        Dbg("orb " + o + " was saved while looking through it: shown again");
    }

    // ---- The view ---------------------------------------------------------------------
    function Show(o) { try { if (Object.Exists(o)) Property.Remove(o, "RenderType"); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); } }
    function Stop(why)
    {
        if (view == null) return;
        local V = view;
        view = null;
        try { Camera.CameraReturn(V.cam != 0 ? V.cam : V.rider); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        try { if (Camera.IsRemote()) Camera.ForceCameraReturn(); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        Show(V.orb);
        try { if (Object.Exists(V.orb)) Physics.StopControlRotation(V.orb); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        foreach (o in [V.cam, V.rider]) if (o != 0 && Object.Exists(o)) Object.Destroy(o);
        Dbg("view back (" + why + ")");
    }
    // The orb has stopped: look from just above it, a little clear of walls (a view right against
    // one shows the void behind it).
    function Rest(V)
    {
        local p = Object.Position(V.orb), hit = vector();
        local at = vector(p.x, p.y, p.z + EYE_HEIGHT);
        try { if (Engine.PortalRaycast(vector(p.x, p.y, p.z + 0.05), at, hit)) at = vector(p.x, p.y, hit.z - 0.1); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        for (local k = 0; k < 8; k++) {
            local a = k * PI / 4, to = vector(at.x + cos(a) * CLEAR, at.y + sin(a) * CLEAR, at.z);
            try {
                if (Engine.PortalRaycast(at, to, hit)) {
                    local d = sqrt((hit.x - at.x) * (hit.x - at.x) + (hit.y - at.y) * (hit.y - at.y));
                    at = vector(at.x - cos(a) * (CLEAR - d), at.y - sin(a) * (CLEAR - d), at.z);
                }
            } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        }
        local cam = LookPoint(VIEW_NAME, at, Camera.GetFacing().z);   // (mouse look turns it)
        V.cam = cam;
        V.camAt <- Engine.SimTime();
        Dbg("orb " + V.orb + " at rest: view " + cam);
    }

    // every TICK while looking
    function Tick()
    {
        if (view == null) return false;
        local V = view, now = Engine.SimTime();
        if (!Object.Exists(V.orb) || Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, V.orb)) { Stop("the orb is gone"); return false; }
        if (!V.attached) {
            if (now - V.t0 < 50) return true;              // (things made this frame can't host the view)
            try { Camera.DynamicAttach(V.rider); } catch (e) { Log("ERROR: couldn't look: " + e); Stop("attach failed"); return false; }
            try { Property.SetSimple(V.orb, "RenderType", 1); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }   // don't see the orb itself
            V.attached = true;
            V.from <- Object.Position(player);
            return true;
        }
        if (!("camAt" in V) && !Camera.IsRemote()) { Stop("you pressed use"); return false; }   // the game brought the view back
        if ("camAt" in V) {                                // moving the view onto its resting point
            if (now - V.camAt >= 50) {
                try { Camera.DynamicAttach(V.cam); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
                delete V.camAt;
                if (Object.Exists(V.rider)) Object.Destroy(V.rider);
                V.rider = 0;
            }
        } else if (V.cam == 0) {
            local v = vector();
            try { Physics.GetVelocity(V.orb, v); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
            V.rest = (v.Length() < 0.5) ? V.rest + 1 : 0;
            if (V.rest >= 6) Rest(V);
        } else LimitPitch(V.cam, PITCH_MAX);
        local pp = Object.Position(player), dx = pp.x - V.from.x, dy = pp.y - V.from.y, dz = pp.z - V.from.z;
        if (dx * dx + dy * dy + dz * dz > MOVE_LIMIT * MOVE_LIMIT) { Stop("you moved"); return false; }
        return true;
    }

    // ---- The lens ------------------------------------------------------------------------
    // Made the first time you look through the orb and kept, drawn invisibly, until the scripts
    // end: destroying an overlay layer during play can blank another mod's (see HudIconDraw).
    lensBm = -1
    lensLayer = -1
    function LensFree()
    {
        LayerForget(lensLayer);
        if (lensLayer >= 0) try { DarkOverlay.DestroyTOverlayItem(lensLayer); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        if (lensBm >= 0) try { DarkOverlay.FlushBitmap(lensBm); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        lensLayer = -1; lensBm = -1;
    }
    function LensDraw()
    {
        local on = LENS && view != null && view.attached;
        if (lensLayer < 0) {
            if (!on || lensBm == -2) return;                       // couldn't load it: no lens this time
            try { lensBm = DarkOverlay.GetBitmap(LENS_PIC, "intrface\\"); } catch (e) { lensBm = -1; }
            if (lensBm < 0) { Log("ERROR: lens picture " + LENS_PIC + " not found"); lensBm = -2; return; }
            try { lensLayer = DarkOverlay.CreateTOverlayItemFromBitmap(0, 0, 255, lensBm, true); } catch (e) { lensLayer = -1; }
            if (lensLayer < 0) { try { DarkOverlay.FlushBitmap(lensBm); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); } lensBm = -2; return; }
        }
        local cw = 853, ch = 480;
        try { local w = int_ref(), h = int_ref(); Engine.GetCanvasSize(w, h); cw = w.tointeger(); ch = h.tointeger(); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
        DarkOverlay.UpdateTOverlaySize(lensLayer, cw, ch);
        DarkOverlay.UpdateTOverlayPosition(lensLayer, 0, 0);
        DarkOverlay.UpdateTOverlayAlpha(lensLayer, on ? 255 : 0);
        LayerRestore(lensLayer, lensBm);   // after a menu: the picture copied in again
        DarkOverlay.DrawTOverlayItem(lensLayer);
    }
}

//@include tp_config.nut
//@include tp_common.nut
::TPOrb.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPOrb.TAG + "]", ::TPConfig.Root(), "tp_scoutorb.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPOrb.TAG + "]", ::TPOrb, ::TPOrb.SETTINGS, cfg.settings);
    ::TPOrb.ApplyMarket();
}

// The family's lists: Black Market offers, Persistent Equipment (carries 2), Found in the Levels
// (weight 1, one at a time), and Weapon Wheel+'s tools wheel next to the Glass Eye.
::TPOrb.RegisterTool(2, [1, 1, 1], { wheel = "tools", after = ["tp_glasseye", "compass"], key = "tp_scoutorb",
    desc = "Throw it and see from wherever it goes. Move, or press use again, to come back." });

// On the orb (set by tp_scoutorb.dml): using it throws one (or, while you look through one,
// brings your view back).
class TPScoutOrbScript extends ::TPItemScript
{
    function OnBeginScript() { try { if (!InInventory()) ::TPOrb.Unhide(self); } catch (e) { ::TPOrb.Log("ERROR: " + e); } }
    function OnFrobInvEnd() { try { ::TPOrb.Use(self, this); } catch (e) { ::TPOrb.Log("ERROR: " + e); } }
}

// On the player (set by tp_scoutorb.dml via metaproperty TP_OrbMP).
class TPOrbCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPOrb.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPOrb.player = self;
            if (!::TPOrb.EnsureArchetype()) ::TPOrb.Log("ERROR: archetype " + ::TPOrb.ARCH + " missing - is tp_scoutorb.dml loaded?");
            ::TPOrb.StockRegular();
        } catch (e) { ::TPOrb.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();
        ::TPOrb.player = self;
        ::TPOrb.view = null;
        try { ::TPOrb.SweepViews(); } catch (e) { ::TPOrb.Log("ERROR: " + e); }
    }
    // the view doesn't survive the scripts (a saved game being loaded, the mission ending)
    function OnEndScript() { try { ::TPOrb.Stop("scripts ending"); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); } ::TPOrb.LensFree(); }
    // the tick's timers carry a generation: a new look (or the timer a saved game brings back) ends an older chain
    function OnTPOrbWatch() { ::TPCommon.StartChain(this, "tick", "TPOrbTick", ::TPOrb.TICK); }
    function OnTimer()
    {
        local m = message();
        if (m.name != "TPOrbTick" || !::TPCommon.ChainOK(this, "tick", m.data)) return;
        local more = false;
        try { more = ::TPOrb.Tick(); } catch (e) { ::TPOrb.Log("ERROR: " + e); try { ::TPOrb.Stop("error"); } catch (e2) { ::TPOrb.Quiet(e2, __WHERE__); } }
        if (more) SetOneShotTimer("TPOrbTick", ::TPOrb.TICK, m.data);
    }
}

class TPOrbOverlay extends IDarkOverlayHandler
{
    function DrawTOverlay() { try { ::TPOrb.LensDraw(); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); } }
}
if ("g_TPOrbOverlay" in getroottable()) { try { DarkOverlay.RemoveHandler(::g_TPOrbOverlay); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); } }
::g_TPOrbOverlay <- TPOrbOverlay();
DarkOverlay.AddHandler(::g_TPOrbOverlay);

try { ::TPOrb.EnsureArchetype(); } catch (e) { ::TPOrb.Quiet(e, __WHERE__); }
::TPOrb.Log("Scouting Orb v" + ::TPOrb.VERSION + " loaded");
if (!::TPOrb.ENABLED) ::TPOrb.Log("switched off in the settings file");
