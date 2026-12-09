// ============================================================================
//  Slow-Fall Potion  v1.0.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A flask of pale, cloudy draught with a grey feather tied at the neck. Drink
//  it and for 30 seconds you are lighter: gravity is halved (your jumps carry
//  about twice as high) and you can't fall faster than 8 ft/s, so no drop
//  hurts you. A small feather by the light gem shows while it lasts; it
//  flickers and fades over the last 5 seconds. Drinking another while one is
//  working starts the 30 seconds again.
//
//  How: Physics.SetGravity on the player, plus a check every 0.05 s that pulls
//  the downward speed back to the limit. (Fall damage starts at about 30 ft/s.)
//
//  Sold in the regular shop from Cragscleft Prison. With the Black Market mod it
//  can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPSlow <- {

    VERSION = "1.0.2"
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
        maxFallSpeed   = ["MAX_FALL", "num", 0, 100]
        warnSeconds    = ["WARN", "num", 0, 60]
        drinkSound     = ["DRINK_SOUND", "text"]
        iconX          = ["ICON_X", "num", -500, 500]
        iconY          = ["ICON_Y", "num", 0, 480]
        iconSize       = ["ICON_SIZE", "num", 4, 200]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 150
    REGULAR_FROM  = 3        // campaign position: Cragscleft Prison
    REGULAR_STACK = 2
    SECONDS       = 30.0     // how long one draught lasts
    GRAVITY       = 0.5      // gravity while it works (1 = normal)
    MAX_FALL      = 8.0      // ft/s: you can't fall faster than this (0 = no limit)
    WARN          = 5.0      // the HUD feather flickers and fades over the last few seconds
    DRINK_SOUND   = "potion_air"   // game sound played when you drink it ("" = none)
    ICON_X        = 52.0     // HUD feather: canvas units right of the screen's centre...
    ICON_Y        = 16.0     // ...and above its bottom edge (the canvas is 480 tall)
    ICON_SIZE     = 26.0     // ...and its size
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, potions per offer
    DEBUG         = false

    ARCH  = "TP_SlowFall"
    MODEL = "tpslowf"        // obj/tpslowf.bin (+ obj/txt16/TPslowf.png)
    ICON  = "TPsf_feather"   // intrface/TPsf_feather.png
    NAME  = "Slow-Fall Potion"
    DESC  = "A pale, cloudy draught with a feather tied at the neck. For thirty seconds after you drink it you fall slowly, land without harm and jump higher. The feather by the light gem fades as it wears off."

    QV_STOCKED = "tp_slow_stocked"     // mission: regular shop stocked
    TICK       = 0.05                  // seconds between checks while it works

    configured = false
    player = 0

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetype itself is created by tp_slowfall.dml) --
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        // (all of this every load too: a save made with an older version restores old values)
        Property.SetSimple(a, "CombineType", "TPSlowFall");     // potions bought or found stack
        // used from the inventory: run our script only (it drinks one from the stack itself)
        try { Property.Set(a, "FrobInfo", "World Action", 1); } catch (e) { Dbg("FrobInfo world: " + e); }
        try { Property.Set(a, "FrobInfo", "Inv Action", 2); } catch (e) { Dbg("FrobInfo inv: " + e); }
        Property.SetSimple(a, "SalePrice", PRICE);
        configured = true;
        Dbg("archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // ---- Regular shop --------------------------------------------------------
    function StockRegular()
    {
        if (!ENABLED) return;
        if (Q(QV_STOCKED) == 1 || Object.Named("TP_Slow_Shop") > 0) return;   // save load
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Slow_Shop");
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " slow-fall potions @ " + PRICE + "g");
    }

    // ---- The HUD feather ---------------------------------------------------------
    // One overlay layer made from intrface/TPsf_feather.png, drawn scaled (sharp at any
    // resolution) with its alpha set each frame. It exists only while the potion works.
    // (Overlay layers outlive the scripts, so it's freed when the scripts end.)
    iconBm = -1
    iconLayer = -1
    iconAlpha = 0            // 0..255, set by the effect each tick
    iconMade = false

    function IconFree()
    {
        if (iconLayer >= 0) try { DarkOverlay.DestroyTOverlayItem(iconLayer); } catch (e) {}
        if (iconBm >= 0) try { DarkOverlay.FlushBitmap(iconBm); } catch (e) {}
        iconLayer = -1; iconBm = -1; iconMade = false; iconAlpha = 0;
    }
    function IconMake()
    {
        if (iconMade) return;
        iconMade = true;               // one try per use
        try { iconBm = DarkOverlay.GetBitmap(ICON, "intrface\\"); } catch (e) { iconBm = -1; }
        if (iconBm < 0) { Log("HUD feather picture " + ICON + " not found"); return; }
        try { iconLayer = DarkOverlay.CreateTOverlayItemFromBitmap(0, 0, 0, iconBm, true); } catch (e) { iconLayer = -1; }
        if (iconLayer < 0) { Log("couldn't make the HUD feather layer"); try { DarkOverlay.FlushBitmap(iconBm); } catch (e) {} iconBm = -1; return; }
        Dbg("HUD feather: bitmap " + iconBm + ", layer " + iconLayer);
    }
    function IconDraw()
    {
        if (iconLayer < 0) return;
        local cw = 853, ch = 480;
        try { local w = int_ref(), h = int_ref(); Engine.GetCanvasSize(w, h); cw = w.tointeger(); ch = h.tointeger(); } catch (e) {}
        local s = ICON_SIZE.tointeger();
        DarkOverlay.UpdateTOverlaySize(iconLayer, s, s);
        DarkOverlay.UpdateTOverlayPosition(iconLayer, (cw / 2 + ICON_X - s / 2).tointeger(), (ch - ICON_Y - s / 2).tointeger());
        DarkOverlay.UpdateTOverlayAlpha(iconLayer, iconAlpha);
        DarkOverlay.DrawTOverlayItem(iconLayer);
    }

    // The feather's alpha for this much time left (ms): fades in, then over the last WARN
    // seconds it flickers, faster and fainter, until it's gone.
    function IconAlphaFor(left, since)
    {
        local a = 215.0;
        if (since < 400) a *= since / 400.0;
        local warn = WARN * 1000.0;
        if (warn > 0 && left < warn) {
            local f = left / warn;                                // 1 -> 0
            local t = (warn - left) / 1000.0;                     // seconds into the warning
            local hz = 1.5 + 3.5 * (1.0 - f);
            local flick = 0.35 + 0.65 * (0.5 + 0.5 * cos(2 * PI * hz * t));
            a *= sqrt(f) * flick;
        }
        return a < 0 ? 0 : (a > 255 ? 255 : a.tointeger());
    }

    // ---- The effect ------------------------------------------------------------
    // State lives in the player's script data (saved with the game): sfUntil (sim ms it
    // ends), sfFrom (sim ms it began), sfGrav (gravity before), sfGen (timer chain).
    // Drinking: the potion's script tells the player's controller (which runs the effect),
    // then takes one from the stack.
    function Drunk(potion, p)
    {
        local n = 1;
        try { n = Property.Get(potion, "StackCount"); } catch (e) {}
        if (n > 1) Property.SetSimple(potion, "StackCount", n - 1);
        else Object.Destroy(potion);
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
{
    local cfg = ::TPConfig.Load("[SlowFall]", ::TPConfig.Root(), "tp_slowfall.json");
    if ("settings" in cfg) ::TPConfig.Apply("[SlowFall]", ::TPSlow, ::TPSlow.SETTINGS, cfg.settings);
    local T = ::TPSlow;
    T.ApplyMarket();
}

// Offer it on the Black Market too (only before it reaches the regular shop).
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};
if (::TPSlow.ENABLED) ::TPMarketRegistry[::TPSlow.ARCH] <- {
    arch = ::TPSlow.ARCH, tier = ::TPSlow.BM_TIER, smin = ::TPSlow.BM_MIN, smax = ::TPSlow.BM_MAX, price = ::TPSlow.PRICE,
    name = ::TPSlow.NAME, desc = ::TPSlow.DESC, regularFrom = ::TPSlow.REGULAR_FROM
};

// Carried to the next mission by Persistent Equipment (Taffer's Economy): at most 2 with its limit on.
// Registered even when switched off, so its count is kept for when it's back on.
if (!("TPItemRegistry" in getroottable())) ::TPItemRegistry <- {};
::TPItemRegistry[::TPSlow.ARCH] <- { arch = ::TPSlow.ARCH, enabled = ::TPSlow.ENABLED, carry = 2 };

// Found in the levels (Taffer's Tools "Found in the Levels" part): now and then one turns up in a
// chest or beside loot. weight = how often, compared with the other tools; smin/smax = how many.
if (!("TPFindRegistry" in getroottable())) ::TPFindRegistry <- {};
if (::TPSlow.ENABLED) ::TPFindRegistry[::TPSlow.ARCH] <- { arch = ::TPSlow.ARCH, name = ::TPSlow.NAME, weight = 2, smin = 1, smax = 1 };

// Weapon Wheel+ (optional): put it on the tools wheel, next to the Speed Potion.
if (!("TPWheelRegistry" in getroottable())) ::TPWheelRegistry <- {};
if (::TPSlow.ENABLED) ::TPWheelRegistry["tp_slowfall"] <- {
    wheel = "tools", after = "speedpotion", key = "tp_slowfall", arch = ::TPSlow.ARCH,
    label = ::TPSlow.NAME, desc = "For thirty seconds you fall slowly and land without harm, and your jumps carry higher."
};

// On the potion (set by tp_slowfall.dml): using it from the inventory drinks one.
class TPSlowFallPotion extends SqRootScript
{
    function OnContained() { ::TPSlow.ContainedMsg(self, message()); }   // a found one picked up
    function OnDestroy() { ::TPSlow.Forget(self); }   // gone without being picked up
    function OnCombine() { try { ::TPSlow.Unplace(message().combiner); } catch (e) {} }   // a found one added to this stack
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
        try {
            ::TPSlow.player = self;
            if (!::TPSlow.EnsureArchetype()) ::TPSlow.Log("ERROR: archetype " + ::TPSlow.ARCH + " missing - is tp_slowfall.dml loaded?");
            ::TPSlow.StockRegular();
        } catch (e) { ::TPSlow.Log("ERROR: " + e); }
    }

    function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }
    function Grav() { local g = 1.0; try { g = Physics.GetGravity(self); } catch (e) {} return g; }

    function OnBeginScript()
    {
        ::TPSlow.player = self;
        // a saved game while it worked: timers are saved but the scripts restarted - pick it up again
        if (!IsDataSet("sfUntil")) return;
        if (GetData("sfUntil") > Engine.SimTime()) {
            try { Physics.SetGravity(self, ::TPSlow.GRAVITY.tofloat()); } catch (e) {}
            Chain();
            ::TPSlow.Dbg("resumed: " + ((GetData("sfUntil") - Engine.SimTime()) / 1000.0) + " s left");
        } else End();
    }
    function OnEndScript() { ::TPSlow.IconFree(); }

    function Chain()
    {
        local g = Get("sfGen", 0) + 1;
        SetData("sfGen", g);
        SetOneShotTimer("TPSlowTick", ::TPSlow.TICK, g);
    }

    function OnTPSlowFallDrink()
    {
        local T = ::TPSlow, now = Engine.SimTime();
        local fresh = !IsDataSet("sfUntil");
        if (fresh) SetData("sfGrav", Grav());
        SetData("sfUntil", now + (T.SECONDS * 1000).tointeger());
        SetData("sfFrom", fresh ? now : Get("sfFrom", now));
        local r = "?";
        try { r = Physics.SetGravity(self, T.GRAVITY.tofloat()); } catch (e) { r = "ERR " + e; }
        T.Dbg("drunk: gravity " + T.GRAVITY + " (" + r + ", now " + Grav() + "), " + T.SECONDS + " s" + (fresh ? "" : " (again: time reset)"));
        T.IconMake();
        Chain();                    // (re)start the checks: a new chain replaces any old one
    }

    function OnTimer()
    {
        local m = message();
        if (m.name != "TPSlowTick" || m.data != Get("sfGen", 0)) return;
        local more = false;
        try { more = Tick(); } catch (e) {
            ::TPSlow.Log("ERROR: " + e + " - ending the effect");
            try { End(); } catch (e2) {}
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
            try { Physics.GetVelocity(self, v); } catch (e) {}
            if (v.z < -T.MAX_FALL) {
                try { Physics.SetVelocity(self, vector(v.x, v.y, -T.MAX_FALL)); } catch (e) {}
            }
        }
        T.IconMake();
        T.iconAlpha = T.IconAlphaFor(left, now - Get("sfFrom", now));
        return true;
    }

    function End()
    {
        local g = Get("sfGrav", 1.0);
        if (g <= 0.0) g = 1.0;
        try { Physics.SetGravity(self, g.tofloat()); } catch (e) {}
        foreach (k in ["sfUntil", "sfFrom", "sfGrav"]) if (IsDataSet(k)) ClearData(k);
        ::TPSlow.IconFree();
        ::TPSlow.Dbg("worn off: gravity back to " + g);
    }
}

class TPSlowOverlay extends IDarkOverlayHandler
{
    function DrawTOverlay() { try { ::TPSlow.IconDraw(); } catch (e) {} }
}
if ("g_TPSlowOverlay" in getroottable()) { try { DarkOverlay.RemoveHandler(::g_TPSlowOverlay); } catch (e) {} }
::g_TPSlowOverlay <- TPSlowOverlay();
DarkOverlay.AddHandler(::g_TPSlowOverlay);

try { ::TPSlow.EnsureArchetype(); } catch (e) {}
::TPSlow.Log("Slow-Fall Potion v" + ::TPSlow.VERSION + " loaded");
if (!::TPSlow.ENABLED) ::TPSlow.Log("switched off in the settings file");
