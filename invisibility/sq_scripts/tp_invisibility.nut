// ============================================================================
//  Invisibility Potion  v1.0.0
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

    VERSION = "1.0.0"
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
        iconX          = ["ICON_X", "num", -500, 500]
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
    ICON_X        = -52.0    // HUD eye: canvas units right of the screen's centre (left of the gem)...
    ICON_Y        = 16.0     // ...and above its bottom edge (the canvas is 480 tall)
    ICON_SIZE     = 26.0     // ...and its size
    ICON_ON       = true     // false: no HUD icon
    BM_TIER = 2, BM_MIN = 1, BM_MAX = 1   // Black Market offer: tier, potions per offer
    DEBUG         = false

    ARCH  = "TP_InvisPotion"
    MODEL = "tpinvis"        // obj/tpinvis.bin (+ obj/txt16/TPinvis.png)
    ICON  = "TPiv_eye"       // intrface/TPiv_eye.png
    NAME  = "Invisibility Potion"
    DESC  = "A draught so clear you can hardly see it in the vial. For ten seconds after you drink it no one can see you, though they can still hear you. The eye by the light gem fades as it wears off."

    QV_STOCKED = "tp_invis_stocked"    // mission: regular shop stocked
    TICK       = 0.1                   // seconds between checks while it works
    HOLD_MS    = 1000                  // the "last worked out" time is kept this far ahead of now
    FIELDS     = ["Level", "Light rating", "Movement rating", "Exposure rating"]

    player = 0

    // ---- Archetype setup (the archetype itself is created by tp_invisibility.dml) --
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        Property.SetSimple(a, "CombineType", "TPInvisPotion");  // potions bought or found stack
        // used from the inventory: run our script only (it drinks one from the stack itself)
        try { Property.Set(a, "FrobInfo", "World Action", 1); } catch (e) { Dbg("FrobInfo world: " + e); }
        try { Property.Set(a, "FrobInfo", "Inv Action", 2); } catch (e) { Dbg("FrobInfo inv: " + e); }
        Property.SetSimple(a, "SalePrice", PRICE);
        Dbg("archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // ---- Regular shop --------------------------------------------------------
    function StockRegular()
    {
        if (!ENABLED) return;
        if (Q(QV_STOCKED) == 1) return;   // already stocked (a save loaded)
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Invis_Shop");
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " invisibility potions @ " + PRICE + "g");
    }

    // ---- Unseen ----------------------------------------------------------------
    // Hold the player's visibility at nothing until "until" (sim ms). The game skips working it
    // out again while its last-worked-out time is ahead of now.
    function Hide(p)
    {
        foreach (f in FIELDS) try { Property.Set(p, "AI_Visibility", f, 0); } catch (e) {}
        try { Property.Set(p, "AI_Visibility", "Last update time", Engine.SimTime() + HOLD_MS); } catch (e) {}
    }
    // Let the game work it out again straight away.
    function Unhide(p)
    {
        try { Property.Set(p, "AI_Visibility", "Last update time", 0); } catch (e) {}
    }
    function VisText(p)
    {
        local s = "";
        foreach (f in ["Level", "Light rating", "Last update time"]) try { s += " " + f + "=" + Property.Get(p, "AI_Visibility", f); } catch (e) {}
        return s;
    }

    // ---- The HUD eye -------------------------------------------------------------
    // One overlay layer made from intrface/TPiv_eye.png, drawn scaled with its alpha set each
    // frame. It exists only while the potion works. (Overlay layers outlive the scripts, so it's
    // freed when the scripts end.)
    iconBm = -1
    iconLayer = -1
    iconAlpha = 0
    iconMade = false

    function IconFree()
    {
        if (iconLayer >= 0) try { DarkOverlay.DestroyTOverlayItem(iconLayer); } catch (e) {}
        if (iconBm >= 0) try { DarkOverlay.FlushBitmap(iconBm); } catch (e) {}
        iconLayer = -1; iconBm = -1; iconMade = false; iconAlpha = 0;
    }
    function IconMake()
    {
        if (iconMade || !ICON_ON) return;
        iconMade = true;               // one try per use
        try { iconBm = DarkOverlay.GetBitmap(ICON, "intrface\\"); } catch (e) { iconBm = -1; }
        if (iconBm < 0) { Log("HUD eye picture " + ICON + " not found"); return; }
        try { iconLayer = DarkOverlay.CreateTOverlayItemFromBitmap(0, 0, 0, iconBm, true); } catch (e) { iconLayer = -1; }
        if (iconLayer < 0) { Log("couldn't make the HUD eye layer"); try { DarkOverlay.FlushBitmap(iconBm); } catch (e) {} iconBm = -1; return; }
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
    // The eye's alpha for this much time left (ms): fades in, then over the last WARN seconds it
    // flickers, faster and fainter, until it's gone.
    function IconAlphaFor(left, since)
    {
        local a = 215.0;
        if (since < 400) a *= since / 400.0;
        local warn = WARN * 1000.0;
        if (warn > 0 && left < warn) {
            local f = left / warn;
            local t = (warn - left) / 1000.0;
            local hz = 1.5 + 3.5 * (1.0 - f);
            local flick = 0.35 + 0.65 * (0.5 + 0.5 * cos(2 * PI * hz * t));
            a *= sqrt(f) * flick;
        }
        return a < 0 ? 0 : (a > 255 ? 255 : a.tointeger());
    }

    // ---- Co-op -------------------------------------------------------------------------
    // Our state goes out every second while it works ("TPInvisState 1", and "0" when it ends). On the
    // host's game the avatar's team turns Neutral (as the co-op mod does for a player who has left)
    // and back to Good 2.5 s after the last "1" (or at "0").
    netTick = 0
    function NetReport(on)
    {
        if (!::TPNet.On()) return;
        if (!on) { ::TPNet.Send("TPInvisState", "0"); netTick = 0; return; }
        if (netTick++ % 10 == 0) ::TPNet.Send("TPInvisState", "1");
    }
    function Team(av, team)
    {
        try { Property.SetLocal(av, "AI_Team", "", team); } catch (e) { try { Property.SetLocal(av, "AI_Team", team); } catch (e2) { Log("co-op team: " + e2); } }
    }

    // Drinking: the potion's script tells the player's controller (which runs the effect), then
    // takes one from the stack.
    function Drunk(potion, p)
    {
        local n = 1;
        try { n = Property.Get(potion, "StackCount"); } catch (e) {}
        if (n > 1) Property.SetSimple(potion, "StackCount", n - 1);
        else Object.Destroy(potion);
        if (DRINK_SOUND != "") try { Sound.PlaySchemaAmbient(p, DRINK_SOUND); } catch (e) { Dbg("drink sound: " + e); }
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPInvis.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[Invisibility]", ::TPConfig.Root(), "tp_invisibility.json");
    if ("settings" in cfg) ::TPConfig.Apply("[Invisibility]", ::TPInvis, ::TPInvis.SETTINGS, cfg.settings);
    ::TPInvis.ApplyMarket();
}

// The family's lists: Black Market offers (cheaper once the regular shop sells it), carried to the next
// mission by Persistent Equipment (at most 1), found in the levels (weight 1, one at a time), and on
// Weapon Wheel+'s tools wheel next to the Slow-Fall Potion.
::TPInvis.RegisterTool(1, [1, 1, 1], { wheel = "tools", after = ["tp_slowfall", "speedpotion"], key = "tp_invispotion", works = [2, 2, 2],
    desc = "For ten seconds no one can see you, though they can still hear you." });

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
        try {
            ::TPInvis.player = self;
            if (!::TPInvis.EnsureArchetype()) ::TPInvis.Log("ERROR: archetype " + ::TPInvis.ARCH + " missing - is tp_invisibility.dml loaded?");
            ::TPInvis.StockRegular();
        } catch (e) { ::TPInvis.Log("ERROR: " + e); }
    }

    function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }

    function OnBeginScript()
    {
        ::TPInvis.player = self;
        // a saved game while it worked: pick it up again
        if (!IsDataSet("ivUntil")) return;
        if (GetData("ivUntil") > Engine.SimTime()) {
            ::TPInvis.Hide(self);
            Chain();
            ::TPInvis.Dbg("resumed: " + ((GetData("ivUntil") - Engine.SimTime()) / 1000.0) + " s left");
        } else End();
    }
    function OnEndScript() { ::TPInvis.IconFree(); }

    function Chain()
    {
        local g = Get("ivGen", 0) + 1;
        SetData("ivGen", g);
        SetOneShotTimer("TPInvisTick", ::TPInvis.TICK, g);
    }

    function OnTPInvisDrink()
    {
        local T = ::TPInvis, now = Engine.SimTime();
        local fresh = !IsDataSet("ivUntil");
        SetData("ivUntil", now + (T.SECONDS * 1000).tointeger());
        SetData("ivFrom", fresh ? now : Get("ivFrom", now));
        T.Dbg("drunk: before" + T.VisText(self));
        T.Hide(self);
        T.Dbg("drunk: unseen for " + T.SECONDS + " s" + (fresh ? "" : " (again: time reset)") + ", now" + T.VisText(self));
        T.IconMake();
        Chain();
    }

    function OnTimer()
    {
        local m = message();
        if (m.name == "TPInvisCheck") { ::TPInvis.Dbg("0.5 s later:" + ::TPInvis.VisText(self)); return; }
        if (m.name != "TPInvisTick" || m.data != Get("ivGen", 0)) return;
        local more = false;
        try { more = Tick(); } catch (e) {
            ::TPInvis.Log("ERROR: " + e + " - ending the effect");
            try { End(); } catch (e2) {}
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
        T.IconMake();
        T.iconAlpha = T.IconAlphaFor(left, now - Get("ivFrom", now));
        return true;
    }

    function End()
    {
        foreach (k in ["ivUntil", "ivFrom"]) if (IsDataSet(k)) ClearData(k);
        ::TPInvis.Unhide(self);
        ::TPInvis.NetReport(false);
        ::TPInvis.IconFree();
        ::TPInvis.Dbg("worn off:" + ::TPInvis.VisText(self));
        SetOneShotTimer("TPInvisCheck", 0.5, 0);     // (debug: the game has worked it out again)
    }
}

// On every avatar (tp_invisibility.dml puts it on the "Avatar" archetype): on the host's game, the other
// player has drunk one. Script data: ivNet (1 while their avatar is Neutral), ivLast (sim ms of the last "1").
class TPInvisNet extends SqRootScript
{
    function OnTPInvisState()
    {
        if (!::TPNet.Host()) return;
        if (message().data + "" == "1") {
            SetData("ivLast", Engine.SimTime());
            if (!IsDataSet("ivNet")) {
                SetData("ivNet", 1);
                ::TPInvis.Team(self, 1);                 // Neutral: the servants' team
                SetOneShotTimer("TPInvisNetCheck", 0.5);
                ::TPInvis.Dbg("co-op: the other player is unseen (avatar " + self + " team " + Property.Get(self, "AI_Team") + ")");
            }
        } else Back();
    }
    function OnTimer()
    {
        if (message().name != "TPInvisNetCheck" || !IsDataSet("ivNet")) return;
        if (Engine.SimTime() - (IsDataSet("ivLast") ? GetData("ivLast") : 0) > 2500) { Back(); return; }
        SetOneShotTimer("TPInvisNetCheck", 0.5);
    }
    function Back()
    {
        if (!IsDataSet("ivNet")) return;
        ClearData("ivNet");
        // (a partner who has left the mission stays Neutral: the co-op mod hid them that way)
        local away = ("TfcNet" in getroottable()) && ("partnerAway" in ::TfcNet) && ::TfcNet.partnerAway;
        if (!away) ::TPInvis.Team(self, 0);              // Good, as players are
        ::TPInvis.Dbg("co-op: the other player can be seen again");
    }
}

class TPInvisOverlay extends IDarkOverlayHandler
{
    function DrawTOverlay() { try { ::TPInvis.IconDraw(); } catch (e) {} }
}
if ("g_TPInvisOverlay" in getroottable()) { try { DarkOverlay.RemoveHandler(::g_TPInvisOverlay); } catch (e) {} }
::g_TPInvisOverlay <- TPInvisOverlay();
DarkOverlay.AddHandler(::g_TPInvisOverlay);

try { ::TPInvis.EnsureArchetype(); } catch (e) {}
::TPInvis.Log("Invisibility Potion v" + ::TPInvis.VERSION + " loaded");
if (!::TPInvis.ENABLED) ::TPInvis.Log("switched off in the settings file");
