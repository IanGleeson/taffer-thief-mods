// ============================================================================
//  Blessed Oil  v1.1.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A flask of oil blessed by the Hammerites, for a blade. Use it to coat your
//  sword: for thirty seconds every blow it lands on the undead is a blessed
//  one. A zombie struck by a blessed blow can't rise again once it's cut down,
//  and haunts take the holy touch. A small flask by the light gem counts the
//  seconds left. (Settings: a coat of five blows instead of thirty seconds.)
//
//  How: a script on every undead watches the blows it takes. A sword blow
//  (the game's slash from a sword) while the coat lasts:
//   - on a zombie: its Slay Result becomes Normal (zombies have "No Effect",
//     and their ZombieRegen script stands them up again or, on holy damage,
//     bursts them into flying parts), plus a small wound. The sword then kills
//     it like any creature: it falls and the body stays. No holy damage, so no
//     burst next to the player.
//   - on other undead (haunts): the holy touch Holy Water gives (the game's own
//     holy stimulus).
//
//  Co-op (Taffer's Co-op): each player coats their own blade. The client's sword
//  blows reach the host's game blamed on the client's avatar; the client tells
//  the host how long (or how many blows) its coat has left, every second; the
//  host's game blesses the blow there and tells the client (a blow coat uses one up).
//
//  Sold in the regular shop from Cragscleft, the first mission with undead.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPOil <- {

    VERSION = "1.1.2"
    TAG     = "BlessedOil"   // log prefix
    ENABLED = true           // false: this part is switched off (settings file)

    // ---- settings file (config/tp_blessedoil.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        coatBy         = ["COAT_BY", "text"]
        coatSeconds    = ["COAT_SECONDS", "num", 1, 3600]
        maxSeconds     = ["MAX_SECONDS", "num", 1, 7200]
        blowsPerFlask  = ["BLOWS", "int", 1, 100]
        maxBlows       = ["MAX_BLOWS", "int", 1, 500]
        woundDamage    = ["WOUND", "num", 0, 100]
        holyStrength   = ["HOLY", "num", 0.1, 100]
        useSound       = ["USE_SOUND", "text"]
        hitSound       = ["HIT_SOUND", "text"]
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
    REGULAR_FROM  = 3        // campaign position: Cragscleft
    REGULAR_STACK = 3
    COAT_BY       = "time"   // "time": a flask coats the blade for COAT_SECONDS; "blows": for BLOWS blows
    COAT_SECONDS  = 30.0     // time coat: seconds one flask adds (as long as Holy Water blesses water arrows)
    MAX_SECONDS   = 60.0     // ...a coat holds at most this long (a flask is refused when it's full)
    BLOWS         = 5        // blow coat: blessed blows from one flask
    MAX_BLOWS     = 10       // ...a coat holds at most this many
    WOUND         = 1.0      // a blessed blow on a zombie: extra slash damage on top of the sword's (a zombie has 12 hit
                             // points and a sword blow does about 10 to one that is fighting you: two blows; an unaware
                             // one takes the sneak-attack bonus and falls to one)
    HOLY          = 9.0      // a blessed blow on other undead (haunts): strength of the holy stimulus; 9 does ~14 damage
                             // to one that is fighting you (3 did only on an unaware one, through the sneak-attack bonus)
    USE_SOUND     = "frob_holyX"     // game sound when you coat the blade ("" = none)
    HIT_SOUND     = "holyarrow_hit"  // game sound at a blessed blow ("" = none)
    ICON_Y        = 16.0     // HUD flask: up from the screen's bottom edge (the canvas is 480 tall; it sits in the shared row right of the light gem)
    ICON_SIZE     = 26.0     // ...and its size
    ICON_ON       = true     // false: no HUD flask
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, flasks per offer
    DEBUG         = false

    ARCH  = "TP_BlessedOil"
    MODEL = "tpboil"         // obj/tpboil.bin (+ obj/txt16/TPboil.png)
    ICON  = "TPbo_flask"     // intrface/TPbo_flask.png
    NAME  = "Blessed Oil"
    DESC  = ""               // "" = the text below for the coat chosen (filled in once the settings are read)
    DESC_TIME  = "Oil blessed by the Hammerites, for a blade. Use it to coat your sword, and for {time} every blow it lands on the undead is blessed. A zombie struck by a blessed blow stays down once it's cut down. The flask by the light gem counts the seconds left."
    DESC_BLOWS = "Oil blessed by the Hammerites, for a blade. Use it to coat your sword, and its next {blows} against the undead are blessed. A zombie struck by a blessed blow stays down once it's cut down. The flask by the light gem shows how many blows are left."
    WHEEL_BLOWS = "Coats your sword for {blows}: a zombie it strikes stays down once it's cut down, and haunts take the holy touch."
    // the description's {time} and {blows}, from the settings (Fill in tp_common.nut)
    function TextValues() { return { time = TimeWords(COAT_SECONDS), blows = Many(BLOWS, "blow") }; }
    function ByTime() { return COAT_BY != "blows"; }

    QV_STOCKED = "tp_boil_stocked"    // mission: regular shop stocked
    SHOP_NAME  = "TP_BOil_Shop"   // the regular shop's object
    SHOP_NOUN  = "flasks of blessed oil"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")

    player = 0
    blows = 0        // blow coat: a copy of the player's "boBlows", for the undead's scripts
    until = 0        // time coat: a copy of the player's "boUntil" (sim ms the coat runs out)
    function Left() { local l = until - Engine.SimTime(); return l > 0 ? l : 0; }    // time coat: ms left
    function Coated() { return ByTime() ? Left() > 0 : blows > 0; }
    // co-op, on the host's game: the other player's coat as last reported (blows, or ms left for a time
    // coat ("t" in pMode), how many "used one" messages they had had by then, when it came) and how many
    // such messages we've sent
    pMode = "b"
    pBlows = 0
    pAck = 0
    pSeen = -100000
    pSent = 0
    pWeap = ""
    // what the other player holds: the co-op mod's own record (kept up to date as it changes), else their report
    function PartnerWeapon() { return (("TfcAv" in getroottable()) && ("pWeap" in ::TfcAv)) ? ::TfcAv.pWeap : pWeap; }
    function PartnerBlows()
    {
        if (Engine.SimTime() - pSeen > 3000) return 0;
        if (pAck > pSent) pSent = pAck;                 // their count outlived ours (a reload)
        local n = pBlows - (pSent - pAck);
        return n > 0 ? n : 0;
    }
    function PartnerCoated()
    {
        local age = Engine.SimTime() - pSeen;
        if (pMode == "t") return age <= 3000 && pBlows - age > 0;
        return PartnerBlows() > 0;
    }

    // ---- Archetype setup (the archetype itself is created by tp_blessedoil.dml) --
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        Property.SetSimple(a, "ModelName", MODEL);
        SetShopProps(a);                   // name, description (with its price) and price
        Property.SetSimple(a, "CombineType", "TPBlessedOil");
        try { Property.Set(a, "FrobInfo", "World Action", 1); } catch (e) { Dbg("FrobInfo world: " + e); }
        try { Property.Set(a, "FrobInfo", "Inv Action", 2); } catch (e) { Dbg("FrobInfo inv: " + e); }
        DbgOnce("archetype", "archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // Does the player carry a sword (any of the game's swords)?
    function HasSword(p)
    {
        local sw = Object.Named("Swords");
        if (sw == 0) return true;
        foreach (o in Contents(p)) if (Object.InheritsFrom(o, sw)) return true;
        return false;
    }
    function Say(text) { try { DarkUI.TextMessage(text, 0, 3000); } catch (e) { Dbg("message: " + e); } }

    // A blow on an undead (from its script, `script` = that script): a coated sword's is blessed.
    function Blow(victim, kind, culprit, script)
    {
        try {
            if (::TPNet.On() && culprit != 0 && culprit == ::TPNet.Partner()) Dbg("co-op: the other player's blow on " + victim + ", kind " + kind + ", holds " + PartnerWeapon() + ", coat " + (PartnerCoated() ? "on" : "off"));
            local whose = SwordBlow(victim, kind, culprit);
            if (whose == null) return null;
            local p = player != 0 ? player : Object.Named("Player");
            if (whose == "me") {
                if (!ByTime()) blows--;                   // at once: two blows in one frame count twice
                flashUntil = Engine.SimTime() + 400;
            } else pSent++;
            // (the other player's: no source - this game refuses script damage put down to their avatar)
            local src = whose == "me" ? p : 0, hp0 = Property.Get(victim, "HitPoints");
            if (IsZombie(victim)) {
                // a normal death from now on: no getting up, no burst (see the top of the file)
                if (!Property.Possessed(victim, "SlayResult") || Property.Get(victim, "SlayResult") != 0) {
                    Property.Add(victim, "SlayResult");
                    Property.SetSimple(victim, "SlayResult", 0);
                }
                // the wound (its Damage message comes back here: not a sword's, so not a blessed blow)
                if (WOUND > 0) Damage.Damage(victim, src, WOUND.tofloat(), Object.Named("SlashStim"));
            } else ActReact.Stimulate(victim, Object.Named("HolyStim"), HOLY.tofloat(), src);
            if (HIT_SOUND != "") try { Sound.PlaySchemaAtObject(victim, Object.Named(HIT_SOUND), victim); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
            if (whose == "me") { if (p != 0 && !ByTime()) script.SendMessage(p, "TPBlessedOilSpent"); }
            else if (p != 0) script.SendMessage(p, "TPBlessedOilNetOut", format("%d %d %d", victim.tointeger(), pSent, Engine.SimTime()));
            Dbg("blessed blow (" + whose + ") on " + victim + " (" + Object.GetName(Object.Archetype(victim)) + "), hp " + hp0 + " -> " + Property.Get(victim, "HitPoints"));
            return whose;
        } catch (e) { Log("ERROR (blow): " + e); }
        return null;
    }

    // A zombie: the game's zombies (they get up again after a sword kills them)
    function IsZombie(o)
    {
        local zt = Object.Named("ZombieTypes");
        return zt != 0 && Object.InheritsFrom(o, zt);
    }

    // A blow landed on an undead (its script calls this): whose sword was it, and is that blade
    // coated? "me", "partner" (co-op: the client's blow) or null. The client's blows reach the host's
    // game as damage without its kind, blamed on the client's avatar: a blow from the avatar while the
    // client holds a sword counts as a sword blow.
    function SwordBlow(victim, kind, culprit)
    {
        if (culprit == 0 || ::TPNet.Client()) return null;    // the host's game blesses blows, for both
        local slash = Object.Named("SlashStim"), sw = Object.Named("Swords");
        if (kind == slash && Coated() && sw != 0 && Object.Exists(culprit) && Object.InheritsFrom(culprit, sw)) return "me";
        if (::TPNet.On() && culprit == ::TPNet.Partner() && (kind == slash || kind == 0)
            && PartnerWeapon() == "sword" && PartnerCoated()) return "partner";
        return null;
    }

    // ---- The HUD flask: one overlay layer (as the Slow-Fall Potion's feather), shown while the
    // blade is coated, with the seconds (or blows) left written over it. Kept (invisible) once made.
    iconBm = -1
    iconLayer = -1
    iconMade = false
    flashUntil = 0           // a blessed blow: the flask brightens for a moment

    function IconFree()
    {
        if (iconLayer >= 0) try { DarkOverlay.DestroyTOverlayItem(iconLayer); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
        if (iconBm >= 0) try { DarkOverlay.FlushBitmap(iconBm); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
        iconLayer = -1; iconBm = -1; iconMade = false;
    }
    function IconMake()
    {
        if (iconMade || !ICON_ON) return;
        iconMade = true;
        try { iconBm = DarkOverlay.GetBitmap(ICON, "intrface\\"); } catch (e) { iconBm = -1; }
        if (iconBm < 0) { Log("HUD flask picture " + ICON + " not found"); return; }
        try { iconLayer = DarkOverlay.CreateTOverlayItemFromBitmap(0, 0, 0, iconBm, true); } catch (e) { iconLayer = -1; }
        if (iconLayer < 0) { Log("couldn't make the HUD flask layer"); try { DarkOverlay.FlushBitmap(iconBm); } catch (e) { ::TPOil.Quiet(e, __WHERE__); } iconBm = -1; }
    }
    function Canvas()
    {
        local cw = 853, ch = 480;
        try { local w = int_ref(), h = int_ref(); Engine.GetCanvasSize(w, h); cw = w.tointeger(); ch = h.tointeger(); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
        return [cw, ch];
    }
    // The flask's left edge in the shared HUD row (as wide as the other icons: the count is
    // written over the flask's lower right corner).
    function RowX(s) { return HudRowX(ARCH, s); }
    function IconDraw()
    {
        local on = Coated();
        if (on) IconMake();
        if (iconLayer < 0) return;
        local a = (Engine.SimTime() < flashUntil) ? 255 : 200;
        HudIconDraw(iconLayer, ARCH, ICON_SIZE, ICON_Y, a, on);   // kept, invisible, when the coat is gone
    }
    function CountDraw()
    {
        if (!ICON_ON || !Coated()) return;
        local c = Canvas(), s = ICON_SIZE.tointeger(), t = "" + (ByTime() ? (Left() + 999) / 1000 : blows);
        local tw = t.len() * 6, th = 12;
        try { local w = int_ref(), h = int_ref(); DarkOverlay.GetStringSize(t, w, h); tw = w.tointeger(); th = h.tointeger(); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
        local x = (c[0] / 2 + RowX(s) + s - tw + 1).tointeger(), y = (c[1] - ICON_Y + s / 2 - th + 1).tointeger();
        DarkOverlay.SetTextColor(0, 0, 0);                  // a shadow, so it reads over the oil
        DarkOverlay.DrawString(t, x + 1, y + 1);
        DarkOverlay.SetTextColor(226, 232, 244);
        DarkOverlay.DrawString(t, x, y);
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPOil.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPOil.TAG + "]", ::TPConfig.Root(), "tp_blessedoil.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPOil.TAG + "]", ::TPOil, ::TPOil.SETTINGS, cfg.settings);
    ::TPOil.ApplyMarket();
    if (::TPOil.MAX_BLOWS < ::TPOil.BLOWS) ::TPOil.MAX_BLOWS = ::TPOil.BLOWS;
    if (::TPOil.MAX_SECONDS < ::TPOil.COAT_SECONDS) ::TPOil.MAX_SECONDS = ::TPOil.COAT_SECONDS;
    if (::TPOil.COAT_BY != "time" && ::TPOil.COAT_BY != "blows") {
        ::TPOil.Log("settings: \"coatBy\" must be \"time\" or \"blows\" - using \"time\"");
        ::TPOil.COAT_BY = "time";
    }
    if (::TPOil.DESC == "") ::TPOil.DESC = ::TPOil.ByTime() ? ::TPOil.DESC_TIME : ::TPOil.DESC_BLOWS;
}

// The family's lists: Black Market offers, Persistent Equipment (carries 3), Found in the Levels
// (weight 2, one or two at a time), and Weapon Wheel+'s tools wheel next to the Holy Water.
::TPOil.RegisterTool(3, [2, 1, 2], { wheel = "tools", after = ["tp_gravedust", "holyh2o"], key = "tp_blessedoil", works = [0, 0, 2],
    desc = "Coats your sword for {time}: a zombie it strikes stays down once it's cut down, and haunts take the holy touch." });
if (!::TPOil.ByTime() && !::TPOil.Changed("DESC") && ("TPWheelRegistry" in getroottable()) && ("tp_blessedoil" in ::TPWheelRegistry))
    ::TPWheelRegistry.tp_blessedoil.desc = ::TPOil.Fill(::TPOil.WHEEL_BLOWS);   // (no wheel picture for this text: the wheel writes it)

// On the flask (set by tp_blessedoil.dml): using it from the inventory coats the sword.
class TPBlessedOilFlask extends ::TPItemScript
{
    function OnFrobInvEnd()
    {
        try {
            local p = ::TPOil.player;
            if (p == 0 || !Object.Exists(p)) p = Object.Named("Player");
            if (p == 0) { ::TPOil.Log("ERROR: no player"); return; }
            SendMessage(p, "TPBlessedOilUse", self);
        } catch (e) { ::TPOil.Log("ERROR: " + e); }
    }
}

// On the player (set by tp_blessedoil.dml via metaproperty TP_BOilMP). The coat is its script data
// (saved with the game): "boUntil" (time coat: sim ms it runs out) or "boBlows" (blow coat), copied
// to ::TPOil.until / ::TPOil.blows for the undead's scripts.
class TPBlessedOilCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPOil.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPOil.player = self;
            if (!::TPOil.EnsureArchetype()) ::TPOil.Log("ERROR: archetype " + ::TPOil.ARCH + " missing - is tp_blessedoil.dml loaded?");
            ::TPOil.StockRegular();
        } catch (e) { ::TPOil.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        ::TPOil.player = self;
        ::TPOil.blows = IsDataSet("boBlows") ? GetData("boBlows") : 0;
        ::TPOil.until = IsDataSet("boUntil") ? GetData("boUntil") : 0;
        if (::TPNet.Client()) {                         // one report chain (BeginScript can come several times)
            local g = (IsDataSet("boCoatGen") ? GetData("boCoatGen") : 0) + 1;
            SetData("boCoatGen", g);
            SetOneShotTimer("TPOilCoatTick", 1.0, g);
        }
    }
    function OnEndScript() { ::TPOil.IconFree(); }

    // co-op, on the client's game: our coat to the host every second ("<blows or ms left> <used-one
    // messages had> <weapon> <b|t>")
    function OnTimer()
    {
        local m = message();
        if (m.name == "TPOilCoatTick") {
            if (m.data != (IsDataSet("boCoatGen") ? GetData("boCoatGen") : 0)) return;   // an older chain
            if (::TPNet.Client()) {
                local w = "?";
                try { if ("TfcWeaponKind" in getroottable()) w = ::TfcWeaponKind(); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
                local T = ::TPOil;
                ::TPNet.Send("TPOilCoat", format("%d %d %s %s", T.ByTime() ? T.Left() : T.blows, IsDataSet("boAck") ? GetData("boAck") : 0, w, T.ByTime() ? "t" : "b"));
                SetOneShotTimer("TPOilCoatTick", 1.0, m.data);
            }
        } else if (m.name == "TPOilSpentNet") ::TPNet.Send(m.name, m.data);    // SendEvent's repeats
    }
    // co-op, on the host's game: the other player's blow was blessed: tell them (TPOilSpentNet)
    function OnTPBlessedOilNetOut() { ::TPNet.SendEvent(this, "TPOilSpentNet", message().data); }
    // co-op, on the client's game: the host's game blessed one of our blows
    function OnTPBlessedOilNetSpent()
    {
        SetData("boAck", (IsDataSet("boAck") ? GetData("boAck") : 0) + 1);
        ::TPOil.flashUntil = Engine.SimTime() + 400;
        if (!::TPOil.ByTime()) OnTPBlessedOilSpent();
        local v = message().data;
        if (::TPOil.HIT_SOUND != "" && v != 0 && Object.Exists(v))
            try { Sound.PlaySchemaAtObject(self, Object.Named(::TPOil.HIT_SOUND), v); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
    }

    function OnTPBlessedOilUse()
    {
        local T = ::TPOil, flask = message().data;
        if (!T.HasSword(self)) { T.Say("You have no sword to coat."); return; }
        local full = T.ByTime() ? T.Left() >= T.MAX_SECONDS * 1000 - 1000 : T.blows >= T.MAX_BLOWS;
        if (full) { T.Say("Your blade is already well coated."); return; }
        local n = 1;
        try { n = Property.Get(flask, "StackCount"); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
        if (n > 1) Property.SetSimple(flask, "StackCount", n - 1);
        else Object.Destroy(flask);
        if (T.ByTime()) {
            local now = Engine.SimTime(), left = T.Left() + (T.COAT_SECONDS * 1000).tointeger(), most = (T.MAX_SECONDS * 1000).tointeger();
            if (left > most) left = most;
            T.until = now + left;
            SetData("boUntil", T.until);
            T.Dbg("blade coated: " + (left / 1000) + " s");
        } else {
            local b = T.blows + T.BLOWS;
            if (b > T.MAX_BLOWS) b = T.MAX_BLOWS;
            SetData("boBlows", b);
            T.blows = b;
            T.Dbg("blade coated: " + b + " blessed blows");
        }
        if (T.USE_SOUND != "") try { Sound.PlaySchemaAmbient(self, T.USE_SOUND); } catch (e) { T.Dbg("use sound: " + e); }
    }
    // a blessed blow landed (from the undead's script; blow coat only)
    function OnTPBlessedOilSpent()
    {
        local b = (IsDataSet("boBlows") ? GetData("boBlows") : 0) - 1;
        if (b <= 0) { if (IsDataSet("boBlows")) ClearData("boBlows"); b = 0; }
        else SetData("boBlows", b);
        ::TPOil.blows = b;
        ::TPOil.Dbg("blessed blow: " + b + " left");
    }
}

// On every undead (tp_blessedoil.dml puts it on the "Undead" archetype): a sword blow while the
// blade is coated is a blessed one.
class TPBlessedOilUndead extends SqRootScript
{
    function OnDamage() { local m = message(); ::TPOil.Blow(self, m.kind, m.culprit, this); }
}

// On every avatar (tp_blessedoil.dml puts it on the "Avatar" archetype): co-op messages from the
// other player's game.
class TPBOilNetRecv extends SqRootScript
{
    // on the host's game: the client's coat
    function OnTPOilCoat()
    {
        if (!::TPNet.Host()) return;
        local w = ::TPNet.Words(message().data);
        if (w.len() < 2) return;
        local T = ::TPOil;
        T.pBlows = w[0].tointeger(); T.pAck = w[1].tointeger(); T.pSeen = Engine.SimTime();
        if (w.len() >= 3) T.pWeap = w[2];
        T.pMode = (w.len() >= 4 && w[3] == "t") ? "t" : "b";
    }
    // on the client's game: the host's game blessed one of our blows ("<undead> <count> <time>")
    function OnTPOilSpentNet()
    {
        local d = message().data;
        if (!::TPNet.Client() || !::TPNet.Fresh("boil " + d)) return;
        local w = ::TPNet.Words(d), p = ::TPOil.player;
        if (w.len() < 3 || p == 0) return;
        SendMessage(p, "TPBlessedOilNetSpent", w[0].tointeger());
    }
}

class TPBOilOverlay extends IDarkOverlayHandler
{
    function DrawTOverlay() { try { ::TPOil.IconDraw(); } catch (e) { ::TPOil.Quiet(e, __WHERE__); } }
    function DrawHUD() { try { ::TPOil.CountDraw(); } catch (e) { ::TPOil.Quiet(e, __WHERE__); } }
}
if ("g_TPBOilOverlay" in getroottable()) { try { DarkOverlay.RemoveHandler(::g_TPBOilOverlay); } catch (e) { ::TPOil.Quiet(e, __WHERE__); } }
::g_TPBOilOverlay <- TPBOilOverlay();
DarkOverlay.AddHandler(::g_TPBOilOverlay);

try { ::TPOil.EnsureArchetype(); } catch (e) { ::TPOil.Quiet(e, __WHERE__); }
::TPOil.Log("Blessed Oil v" + ::TPOil.VERSION + " loaded");
if (!::TPOil.ENABLED) ::TPOil.Log("switched off in the settings file");
