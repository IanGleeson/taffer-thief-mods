// ============================================================================
//  Slow-Fall Potion  v1.2.3
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A flask of pale, cloudy draught with a grey feather tied at the neck. It
//  works as Thief II's does: drink it and for 5 seconds gravity is halved and
//  you walk and run at half speed; drunk in mid-fall, it halves the speed you
//  are already falling at. A long drop can still hurt. A small feather by the
//  light gem shows while it lasts; it flickers and fades over its last 2
//  seconds. Drinking another while one is working starts the time again.
//  Every part of it is in the settings file (the old 30 s, no-harm version:
//  seconds 30, moveSpeed 1, maxFallSpeed 8).
//
//  How: Physics.SetGravity on the player and the game's own speed control
//  (DrkInv.AddSpeedControl, as the Speed Potion uses), both as Thief II's
//  script does. An optional fall-speed limit is checked every 0.05 s. (Fall
//  damage starts at about 30 ft/s.)
//
//  Sold in the regular shop from Lord Bafford's Manor, the first shop, as in
//  Thief II.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPSlow <- {

    VERSION = "1.2.3"
    TAG     = "SlowFall"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_slowfall.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        seconds        = ["SECONDS", "num", 1, 600]
        gravity        = ["GRAVITY", "num", 0.05, 1]
        checkFall      = ["CHECK_FALL", "num", 0, 1]
        moveSpeed      = ["MOVE_SPEED", "num", 0.1, 3]
        turnSpeed      = ["TURN_SPEED", "num", 0.1, 3]
        maxFallSpeed   = ["MAX_FALL", "num", 0, 100]
        warnSeconds    = ["WARN", "num", 0, 60]
        drinkSound     = ["DRINK_SOUND", "text"]
        showIcon       = ["ICON_ON", "bool"]
        iconY          = ["ICON_Y", "num", 0, 480]
        iconSize       = ["ICON_SIZE", "num", 4, 200]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 150
    REGULAR_FROM  = 2        // campaign position: Lord Bafford's Manor
    REGULAR_STACK = 2
    SECONDS       = 5.0      // how long one draught lasts (Thief II: 5)
    GRAVITY       = 0.5      // gravity while it works (1 = normal; Thief II: 0.5)
    CHECK_FALL    = 0.5      // drunk while falling: the fall speed is multiplied by this (1 = unchanged; Thief II: 0.5)
    MOVE_SPEED    = 0.5      // walking and running speed while it works (1 = normal; Thief II: 0.5)
    TURN_SPEED    = 1.0      // turning speed while it works (1 = normal; Thief II: 1)
    MAX_FALL      = 0.0      // ft/s: you can't fall faster than this (0 = no limit, as in Thief II)
    WARN          = 2.0      // the HUD feather flickers and fades over the last few seconds
    DRINK_SOUND   = "potion_air"   // game sound played when you drink it ("" = none)
    ICON_Y        = 16.0     // HUD feather: up from the screen's bottom edge (the canvas is 480 tall; it sits in the shared row right of the light gem)
    ICON_SIZE     = 26.0     // ...and its size
    ICON_ON       = true     // false: no HUD icon
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, potions per offer
    DEBUG         = false

    ARCH  = "TP_SlowFall"
    MODEL = "tpslowf"        // obj/tpslowf.bin (+ obj/txt16/TPslowf.png)
    ICON  = "TPsf_feather"   // intrface/TPsf_feather.png
    NAME  = "Slow-Fall Potion"
    DESC  = "A pale, cloudy draught with a feather tied at the neck. For {time} after you drink it you fall slowly, and walk slowly too. A fall already under way is checked. The feather by the light gem fades as it wears off."
    // the description's {time}, from the settings (Fill in tp_common.nut)
    function TextValues() { return { time = TimeWords(SECONDS) }; }

    QV_STOCKED = "tp_slow_stocked"     // mission: regular shop stocked
    SHOP_NAME  = "TP_Slow_Shop"   // the regular shop's object
    SHOP_NOUN  = "slow-fall potions"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    SPEED_NAME = "TPSlowFall"          // our speed control's name (the Speed Potion's is its own)
    TICK       = 0.05                  // seconds between checks while it works

    player = 0

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetype itself is created by tp_slowfall.dml) --
    // every load: a saved game restores the archetype as it was when saved
    function EnsureArchetype()
    {
        // potions bought or found stack; used from the inventory, it runs our script only (it
        // drinks one from the stack itself)
        return SetupArch("TPSlowFall", null, [], true) != 0;
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- The HUD feather ---------------------------------------------------------
    // intrface/TPsf_feather.png in the shared HUD row (IconNew... in tp_common.nut): made at the
    // first draught, drawn scaled every frame, flickering and fading over the last WARN seconds.
    icon = null              // ::TPSlow.IconNew(ICON, "feather"), set below

    // ---- The effect ------------------------------------------------------------
    // State lives in the player's script data (saved with the game): sfUntil (sim ms it
    // ends), sfFrom (sim ms it began), sfGrav (gravity before), sfGen (timer chain).
    // Walking at half speed while it works: the game's speed control, as the Speed Potion uses
    // (both can apply at once). Taken off at the end, and put back after a saved game loads.
    function SlowWalk(on)
    {
        try { DrkInv.RemoveSpeedControl(SPEED_NAME); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); }
        if (!on || (MOVE_SPEED == 1.0 && TURN_SPEED == 1.0)) return;
        try { DrkInv.AddSpeedControl(SPEED_NAME, MOVE_SPEED.tofloat(), TURN_SPEED.tofloat()); } catch (e) { Dbg("speed control: " + e); }
    }

    // Drinking: the potion's script tells the player's controller (which runs the effect),
    // then takes one from the stack.
    function Drunk(potion, p)
    {
        TakeOne(potion);
        if (DRINK_SOUND != "") {
            local ok = false;
            try { ok = Sound.PlaySchemaAmbient(p, DRINK_SOUND); } catch (e) { Dbg("drink sound: " + e); }
            Dbg("drink sound " + DRINK_SOUND + " -> " + ok);
        }
    }
}

//@include tp_config.nut
//@include tp_common.nut
::TPSlow.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
::TPSlow.icon = ::TPSlow.IconNew(::TPSlow.ICON, "feather");
{
    local cfg = ::TPConfig.Load("[" + ::TPSlow.TAG + "]", ::TPConfig.Root(), "tp_slowfall.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPSlow.TAG + "]", ::TPSlow, ::TPSlow.SETTINGS, cfg.settings);
    local T = ::TPSlow;
    T.ApplyMarket();
}

// The family's lists: Black Market offers (cheaper once the regular shop sells it), carried to the next
// mission by Persistent Equipment (at most 2), found in the levels (weight 2, one at a time), and on
// Weapon Wheel+'s tools wheel next to the Speed Potion.
::TPSlow.RegisterTool(2, [2, 1, 1], { wheel = "tools", after = "speedpotion", key = "tp_slowfall",
    desc = "For {time} you fall slowly and move slowly. A fall already under way is checked." });

// On the potion (set by tp_slowfall.dml): using it from the inventory drinks one.
class TPSlowFallPotion extends ::TPItemScript
{
    function OnFrobInvEnd()
    {
        try {
            local p = ::TPSlow.player;
            if (p == 0 || !Object.Exists(p)) p = Object.Named("Player");
            if (p == 0) { ::TPSlow.Log("ERROR: no player"); return; }
            SendMessage(p, "TPSlowFallDrink");
            ::TPSlow.Drunk(self, p);
        } catch (e) { ::TPSlow.Log("ERROR: " + e); }
    }
}

// On the player (set by tp_slowfall.dml via metaproperty TP_SlowFallMP).
class TPSlowFallCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPSlow.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPSlow.player = self;
            if (!::TPSlow.EnsureArchetype()) ::TPSlow.Log("ERROR: archetype " + ::TPSlow.ARCH + " missing - is tp_slowfall.dml loaded?");
            ::TPSlow.StockRegular();
        } catch (e) { ::TPSlow.Log("ERROR: " + e); }
    }

    function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }
    function Grav() { local g = 1.0; try { g = Physics.GetGravity(self); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); } return g; }

    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        ::TPSlow.player = self;
        // a saved game while it worked: timers are saved but the scripts restarted - pick it up again.
        // One from before a draught: the game's speed control may still be on from the play
        // before the load, so it's taken off.
        if (!IsDataSet("sfUntil")) { ::TPSlow.SlowWalk(false); ::TPSlow.IconOff(::TPSlow.icon); return; }
        if (GetData("sfUntil") > Engine.SimTime()) {
            try { Physics.SetGravity(self, ::TPSlow.GRAVITY.tofloat()); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); }
            ::TPSlow.SlowWalk(true);
            Chain();
            ::TPSlow.Dbg("resumed: " + ((GetData("sfUntil") - Engine.SimTime()) / 1000.0) + " s left");
        } else End();
    }
    function OnEndScript() { ::TPSlow.IconFree(::TPSlow.icon); }

    function Chain() { ::TPCommon.StartChain(this, "sfGen", "TPSlowTick", ::TPSlow.TICK); }

    function OnTPSlowFallDrink()
    {
        local T = ::TPSlow, now = Engine.SimTime();
        local fresh = !IsDataSet("sfUntil");
        if (fresh) SetData("sfGrav", Grav());
        SetData("sfUntil", now + (T.SECONDS * 1000).tointeger());
        SetData("sfFrom", fresh ? now : Get("sfFrom", now));
        local r = "?";
        try { r = Physics.SetGravity(self, T.GRAVITY.tofloat()); } catch (e) { r = "ERR " + e; }
        // drunk in mid-fall: the fall is checked at once
        local v = vector();
        try { Physics.GetVelocity(self, v); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); }
        if (v.z < 0 && T.CHECK_FALL < 1.0) try { Physics.SetVelocity(self, vector(v.x, v.y, v.z * T.CHECK_FALL)); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); }
        T.SlowWalk(true);
        T.Dbg("drunk: gravity " + T.GRAVITY + " (" + r + ", now " + Grav() + "), walking x" + T.MOVE_SPEED + ", fall " + format("%.1f", v.z) + " ft/s, " + T.SECONDS + " s" + (fresh ? "" : " (again: time reset)"));
        T.IconShow(T.icon, T.ICON_ON);
        Chain();                    // (re)start the checks: a new chain replaces any old one
    }

    function OnTimer()
    {
        local m = message();
        if (m.name != "TPSlowTick" || !::TPCommon.ChainOK(this, "sfGen", m.data)) return;
        local more = false;
        try { more = Tick(); } catch (e) {
            ::TPSlow.Log("ERROR: " + e + " - ending the effect");
            try { End(); } catch (e2) { ::TPSlow.Quiet(e2, __WHERE__); }
        }
        if (more) SetOneShotTimer("TPSlowTick", ::TPSlow.TICK, m.data);
    }

    function Tick()
    {
        local T = ::TPSlow, now = Engine.SimTime();
        if (!IsDataSet("sfUntil")) return false;
        local left = GetData("sfUntil") - now;
        if (left <= 0) { End(); return false; }
        if (T.MAX_FALL > 0) {
            local v = vector();
            try { Physics.GetVelocity(self, v); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); }
            if (v.z < -T.MAX_FALL) {
                try { Physics.SetVelocity(self, vector(v.x, v.y, -T.MAX_FALL)); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); }
            }
        }
        T.IconShow(T.icon, T.ICON_ON);
        T.icon.alpha = T.IconAlphaFor(left, now - Get("sfFrom", now), T.WARN);
        return true;
    }

    function End()
    {
        local g = Get("sfGrav", 1.0);
        if (g <= 0.0) g = 1.0;
        try { Physics.SetGravity(self, g.tofloat()); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); }
        foreach (k in ["sfUntil", "sfFrom", "sfGrav"]) if (IsDataSet(k)) ClearData(k);
        ::TPSlow.SlowWalk(false);
        ::TPSlow.IconOff(::TPSlow.icon);
        ::TPSlow.Dbg("worn off: gravity back to " + g);
    }
}

class TPSlowOverlay extends IDarkOverlayHandler
{
    function DrawTOverlay() { try { local T = ::TPSlow; T.IconDraw(T.icon, T.ARCH, T.ICON_SIZE, T.ICON_Y); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); } }
}
if ("g_TPSlowOverlay" in getroottable()) { try { DarkOverlay.RemoveHandler(::g_TPSlowOverlay); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); } }
::g_TPSlowOverlay <- TPSlowOverlay();
DarkOverlay.AddHandler(::g_TPSlowOverlay);

try { ::TPSlow.EnsureArchetype(); } catch (e) { ::TPSlow.Quiet(e, __WHERE__); }
::TPSlow.Log("Slow-Fall Potion v" + ::TPSlow.VERSION + " loaded");
if (!::TPSlow.ENABLED) ::TPSlow.Log("switched off in the settings file");
