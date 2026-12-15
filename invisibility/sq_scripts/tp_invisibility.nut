// ============================================================================
//  Invisibility Potion  v1.1.3
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A slim vial of a draught so clear it's hard to see. Drink it and for 10
//  seconds no one can see you, in any light. They can still hear you, and
//  they'll still notice if they walk into you. A small eye by the light gem
//  shows while it works and fades over the last 3 seconds. Drinking another
//  while one is working starts the 10 seconds again. (From Thief II.)
//
//  How: Thief II's own way. The game works out how visible you are a few times
//  a second (light, movement, exposure) and keeps the time it last did so.
//  While the potion works your visibility is held at nothing, and that time
//  is kept in the future so the game doesn't work it out again.
//
//  Co-op (Taffer's Co-op): guards think on the host's game, where the other
//  player is an avatar the game doesn't work out visibility for. While the
//  other player is unseen, the host's guards treat their avatar as one of the
//  servants (a different team), so they neither see nor fight them.
//
//  Sold in the regular shop from Lord Bafford's Manor, the first shop, as in
//  Thief II.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPInvis <- {

    VERSION = "1.1.3"
    TAG     = "Invisibility"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_invisibility.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        seconds        = ["SECONDS", "num", 1, 600]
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
    PRICE         = 600
    REGULAR_FROM  = 2        // campaign position: Lord Bafford's Manor
    REGULAR_STACK = 1
    SECONDS       = 10.0     // how long one draught lasts (Thief II: 10)
    WARN          = 3.0      // the HUD eye flickers and fades over the last few seconds
    DRINK_SOUND   = "potion_air"   // game sound played when you drink it ("" = none)
    ICON_Y        = 16.0     // HUD eye: up from the screen's bottom edge (the canvas is 480 tall; it sits in the shared row right of the light gem)
    ICON_SIZE     = 26.0     // ...and its size
    ICON_ON       = true     // false: no HUD icon
    BM_TIER = 2, BM_MIN = 1, BM_MAX = 1   // Black Market offer: tier, potions per offer
    DEBUG         = false

    ARCH  = "TP_InvisPotion"
    MODEL = "tpinvis"        // obj/tpinvis.bin (+ obj/txt16/TPinvis.png)
    ICON  = "TPiv_eye"       // intrface/TPiv_eye.png
    NAME  = "Invisibility Potion"
    DESC  = "A draught so clear you can hardly see it in the vial. For {time} after you drink it no one can see you, though they can still hear you. The eye by the light gem fades as it wears off."
    // the description's {time}, from the settings (Fill in tp_common.nut)
    function TextValues() { return { time = TimeWords(SECONDS) }; }

    QV_STOCKED = "tp_invis_stocked"    // mission: regular shop stocked
    SHOP_NAME  = "TP_Invis_Shop"   // the regular shop's object
    SHOP_NOUN  = "invisibility potions"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    TICK       = 0.1                   // seconds between checks while it works
    HOLD_MS    = 1000                  // the "last worked out" time is kept this far ahead of now
    FIELDS     = ["Level", "Light rating", "Movement rating", "Exposure rating"]

    player = 0

    // ---- Archetype setup (the archetype itself is created by tp_invisibility.dml) --
    // every load (SetupArch in tp_common.nut): model, shop entry, potions bought or found stack, and
    // used from the inventory runs our script only (it drinks one from the stack itself)
    function EnsureArchetype() { return SetupArch("TPInvisPotion", null, [], true) != 0; }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- Unseen ----------------------------------------------------------------
    // Hold the player's visibility at nothing until "until" (sim ms). The game skips working it
    // out again while its last-worked-out time is ahead of now.
    function Hide(p)
    {
        foreach (f in FIELDS) try { Property.Set(p, "AI_Visibility", f, 0); } catch (e) { ::TPInvis.Quiet(e, __WHERE__); }
        try { Property.Set(p, "AI_Visibility", "Last update time", Engine.SimTime() + HOLD_MS); } catch (e) { ::TPInvis.Quiet(e, __WHERE__); }
    }
    // Let the game work it out again straight away.
    function Unhide(p)
    {
        try { Property.Set(p, "AI_Visibility", "Last update time", 0); } catch (e) { ::TPInvis.Quiet(e, __WHERE__); }
    }
    function VisText(p)
    {
        local s = "";
        foreach (f in ["Level", "Light rating", "Last update time"]) try { s += " " + f + "=" + Property.Get(p, "AI_Visibility", f); } catch (e) { ::TPInvis.Quiet(e, __WHERE__); }
        return s;
    }

    // ---- The HUD eye -------------------------------------------------------------
    // intrface/TPiv_eye.png in the shared HUD row (IconNew in tp_common.nut): made at the first
    // draught and kept, drawn invisibly when off, until the scripts end.
    icon = null              // set below, once the shared helpers are there

    // ---- Co-op -------------------------------------------------------------------------
    // Our state goes out every second while it works ("TPInvisState 1", and "0" when it ends). On the
    // host's game the avatar is held Neutral (TeamHold with our bit, so the co-op mod's own hold for
    // a player who is down or has left isn't undone by ours) and let go 2.5 s after the last "1" (or at "0").
    TEAM_BIT   = 4                     // our holder bit for TeamHold (Grave Dust 1, Votive 2, co-op 8)
    netTick = 0
    function NetReport(on)
    {
        if (!::TPNet.On()) return;
        if (!on) { ::TPNet.Send("TPInvisState", "0"); netTick = 0; return; }
        if (netTick++ % 10 == 0) ::TPNet.Send("TPInvisState", "1");
    }

    // Drinking: the potion's script tells the player's controller (which runs the effect), then
    // takes one from the stack.
    function Drunk(potion, p)
    {
        TakeOne(potion);
        if (DRINK_SOUND != "") try { Sound.PlaySchemaAmbient(p, DRINK_SOUND); } catch (e) { Dbg("drink sound: " + e); }
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPInvis.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
::TPInvis.icon = ::TPInvis.IconNew(::TPInvis.ICON, "eye");
{
    local cfg = ::TPConfig.Load("[" + ::TPInvis.TAG + "]", ::TPConfig.Root(), "tp_invisibility.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPInvis.TAG + "]", ::TPInvis, ::TPInvis.SETTINGS, cfg.settings);
    ::TPInvis.ApplyMarket();
}

// The family's lists: Black Market offers (cheaper once the regular shop sells it), carried to the next
// mission by Persistent Equipment (at most 1), found in the levels (weight 1, one at a time), and on
// Weapon Wheel+'s tools wheel next to the Slow-Fall Potion.
::TPInvis.RegisterTool(1, [1, 1, 1], { wheel = "tools", after = ["tp_slowfall", "speedpotion"], key = "tp_invispotion", works = [2, 2, 2],
    desc = "For {time} no one can see you, though they can still hear you." });

// On the potion (set by tp_invisibility.dml): using it from the inventory drinks one.
class TPInvisPotion extends ::TPItemScript
{
    function OnFrobInvEnd()
    {
        try {
            local p = ::TPInvis.player;
            if (p == 0 || !Object.Exists(p)) p = Object.Named("Player");
            if (p == 0) { ::TPInvis.Log("ERROR: no player"); return; }
            SendMessage(p, "TPInvisDrink");
            ::TPInvis.Drunk(self, p);
        } catch (e) { ::TPInvis.Log("ERROR: " + e); }
    }
}

// On the player (set by tp_invisibility.dml via metaproperty TP_InvisMP).
class TPInvisCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPInvis.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPInvis.player = self;
            if (!::TPInvis.EnsureArchetype()) ::TPInvis.Log("ERROR: archetype " + ::TPInvis.ARCH + " missing - is tp_invisibility.dml loaded?");
            ::TPInvis.StockRegular();
        } catch (e) { ::TPInvis.Log("ERROR: " + e); }
    }

    function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }

    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        ::TPInvis.player = self;
        // a saved game while it worked: pick it up again
        if (!IsDataSet("ivUntil")) return;
        if (GetData("ivUntil") > Engine.SimTime()) {
            ::TPInvis.Hide(self);
            Chain();
            ::TPInvis.Dbg("resumed: " + ((GetData("ivUntil") - Engine.SimTime()) / 1000.0) + " s left");
        } else End();
    }
    function OnEndScript() { ::TPInvis.IconFree(::TPInvis.icon); }

    function Chain() { ::TPCommon.StartChain(this, "ivGen", "TPInvisTick", ::TPInvis.TICK); }

    function OnTPInvisDrink()
    {
        local T = ::TPInvis, now = Engine.SimTime();
        local fresh = !IsDataSet("ivUntil");
        SetData("ivUntil", now + (T.SECONDS * 1000).tointeger());
        SetData("ivFrom", fresh ? now : Get("ivFrom", now));
        T.Dbg("drunk: before" + T.VisText(self));
        T.Hide(self);
        T.Dbg("drunk: unseen for " + T.SECONDS + " s" + (fresh ? "" : " (again: time reset)") + ", now" + T.VisText(self));
        T.IconShow(T.icon, T.ICON_ON);
        Chain();
    }

    function OnTimer()
    {
        local m = message();
        if (m.name == "TPInvisCheck") { ::TPInvis.Dbg("0.5 s later:" + ::TPInvis.VisText(self)); return; }
        if (m.name != "TPInvisTick" || !::TPCommon.ChainOK(this, "ivGen", m.data)) return;
        local more = false;
        try { more = Tick(); } catch (e) {
            ::TPInvis.Log("ERROR: " + e + " - ending the effect");
            try { End(); } catch (e2) { ::TPInvis.Quiet(e2, __WHERE__); }
        }
        if (more) SetOneShotTimer("TPInvisTick", ::TPInvis.TICK, m.data);
    }

    function Tick()
    {
        local T = ::TPInvis, now = Engine.SimTime();
        if (!IsDataSet("ivUntil")) return false;
        local left = GetData("ivUntil") - now;
        if (left <= 0) { End(); return false; }
        T.Hide(self);
        T.NetReport(true);
        T.IconShow(T.icon, T.ICON_ON);
        T.icon.alpha = T.IconAlphaFor(left, now - Get("ivFrom", now), T.WARN);
        return true;
    }

    function End()
    {
        foreach (k in ["ivUntil", "ivFrom"]) if (IsDataSet(k)) ClearData(k);
        ::TPInvis.Unhide(self);
        ::TPInvis.NetReport(false);
        ::TPInvis.IconOff(::TPInvis.icon);
        ::TPInvis.Dbg("worn off:" + ::TPInvis.VisText(self));
        if (::TPInvis.DebugOn()) SetOneShotTimer("TPInvisCheck", 0.5, 0);     // (debug: the game has worked it out again)
    }
}

// On every avatar (tp_invisibility.dml puts it on the "Avatar" archetype): on the host's game, the other
// player has drunk one. Their avatar is held Neutral with our TeamHold bit (saved in mission variables);
// script data ivLast: sim ms of the last "1".
class TPInvisNet extends SqRootScript
{
    function OnTPInvisState()
    {
        if (!::TPNet.Host()) return;
        try {
            if (message().data + "" == "1") {
                SetData("ivLast", Engine.SimTime());
                if (::TPInvis.TeamHold(self, ::TPInvis.TEAM_BIT)) {      // Neutral: the servants' team
                    ::TPCommon.StartChain(this, "ivNetGen", "TPInvisNetCheck", 0.5);
                    ::TPInvis.Dbg("co-op: the other player is unseen (avatar " + self + " team " + ::TPInvis.TeamOf(self) + ")");
                }
            } else Back();
        } catch (e) { ::TPInvis.Log("ERROR (co-op): " + e); }
    }
    function OnTimer()
    {
        local m = message();
        if (m.name != "TPInvisNetCheck" || !::TPCommon.ChainOK(this, "ivNetGen", m.data) || !::TPInvis.TeamHeld(self, ::TPInvis.TEAM_BIT)) return;
        if (Engine.SimTime() - (IsDataSet("ivLast") ? GetData("ivLast") : 0) > 2500) { Back(); return; }
        SetOneShotTimer("TPInvisNetCheck", 0.5, m.data);
    }
    // our hold ends; the avatar gets its own team back unless another holder (the co-op mod, for a
    // partner who is down or has left) still holds it
    function Back()
    {
        if (!::TPInvis.TeamRelease(self, ::TPInvis.TEAM_BIT)) return;
        ::TPInvis.Dbg("co-op: the other player can be seen again (avatar team " + ::TPInvis.TeamOf(self) + ")");
    }
}

class TPInvisOverlay extends IDarkOverlayHandler
{
    function DrawTOverlay() { try { ::TPInvis.IconDraw(::TPInvis.icon, ::TPInvis.ARCH, ::TPInvis.ICON_SIZE, ::TPInvis.ICON_Y); } catch (e) { ::TPInvis.Quiet(e, __WHERE__); } }
}
if ("g_TPInvisOverlay" in getroottable()) { try { DarkOverlay.RemoveHandler(::g_TPInvisOverlay); } catch (e) { ::TPInvis.Quiet(e, __WHERE__); } }
::g_TPInvisOverlay <- TPInvisOverlay();
DarkOverlay.AddHandler(::g_TPInvisOverlay);

try { ::TPInvis.EnsureArchetype(); } catch (e) { ::TPInvis.Quiet(e, __WHERE__); }
::TPInvis.Log("Invisibility Potion v" + ::TPInvis.VERSION + " loaded");
if (!::TPInvis.ENABLED) ::TPInvis.Log("switched off in the settings file");
