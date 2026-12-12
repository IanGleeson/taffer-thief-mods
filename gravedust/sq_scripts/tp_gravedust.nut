// ============================================================================
//  Grave Dust  v1.0.0
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Dust swept from a crypt floor, in a small leather pouch. Use it and for a
//  minute the undead take you for one of their own: zombies, haunts and the
//  rest walk past you, and one already fighting you stops. Hurt one and that
//  one knows you again. A skull by the light gem shows while it works and
//  fades over its last seconds.
//
//  How: while it works, every awake undead in the mission is switched to the
//  Neutral team (the team that fights no one) and its alertness is cleared.
//  Checked every half second, so undead that rise or wake later are covered
//  too. A script on the "Undead" archetype does it, and gives each its own
//  team back when the dust wears off or when it's hurt (the shared TeamHold,
//  so the Votive Candle can hold the same undead at the same time).
//
//  Co-op (Taffer's Co-op): the undead live in the host's game, so the client's
//  pouch is sent to it. With the co-op mod's proxy v24 or later the dust covers
//  only the player who used it: the proxy answers the game's own "is this AI
//  hostile to that player?" for the undead (tfcoop_dust: who is dusted, and
//  which undead each has hurt since). With an older proxy the undead are made
//  Neutral as in single player, which covers both players.
//
//  Sold in the regular shop from Cragscleft, the first mission with undead.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPGDust <- {

    VERSION = "1.0.0"
    TAG     = "GraveDust"   // log prefix
    ENABLED = true          // false: this part is switched off (settings file)

    // ---- settings file (config/tp_gravedust.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        seconds        = ["SECONDS", "num", 1, 3600]
        breakOnHarm    = ["BREAK_ON_HARM", "bool"]
        warnSeconds    = ["WARN", "num", 0, 60]
        useSound       = ["USE_SOUND", "text"]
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
    PRICE         = 300
    REGULAR_FROM  = 3        // campaign position: Cragscleft
    REGULAR_STACK = 2
    SECONDS       = 60.0     // how long one pouch lasts
    BREAK_ON_HARM = true     // an undead that's hurt while it works knows you again
    WARN          = 5.0      // the HUD skull flickers and fades over the last few seconds
    USE_SOUND     = "pickup"        // game sound when you use it ("" = none)
    ICON_X        = -86.0    // HUD skull: canvas units right of the screen's centre (left of the gem)...
    ICON_Y        = 16.0     // ...and above its bottom edge (the canvas is 480 tall)
    ICON_SIZE     = 26.0     // ...and its size
    ICON_ON       = true     // false: no HUD skull
    BM_TIER = 1, BM_MIN = 1, BM_MAX = 1   // Black Market offer: tier, pouches per offer
    DEBUG         = false

    ARCH  = "TP_GraveDust"
    MODEL = "tpgdust"        // obj/tpgdust.bin (+ obj/txt16/TPgdust.png)
    ICON  = "TPgd_skull"     // intrface/TPgd_skull.png
    NAME  = "Grave Dust"
    DESC  = "Dust swept from a crypt floor, in a small leather pouch. Rub it on and for a minute the undead take you for one of their own. Hurt one and that one knows you again. The skull by the light gem fades as it wears off."

    QV_STOCKED = "tp_gdust_stocked"    // mission: regular shop stocked
    TEAM_BIT   = 1                     // its bit in the shared TeamHold (the Votive Candle's is 2)
    TICK       = 0.5

    player = 0
    sent = {}        // undead told this load (they keep their own state; cleared on load)

    // ---- Who hurt an undead: our player (or the sword in their hand, or their shot) or the other player
    // (their avatar here); anything else - a candle, a flare, another creature - doesn't count.
    function Whose(culprit)
    {
        if (culprit == 0) return 0;
        local b = Blame(culprit), sw = Object.Named("Swords");
        if (b == player || (sw != 0 && Object.Exists(b) && Object.InheritsFrom(b, sw))) return player;
        if (::TPNet.On() && b != 0 && b == ::TPNet.Partner()) return b;
        return 0;
    }

    // ---- Co-op with proxy v24+: only the dusted player is spared (host's game) ------------------
    // The list is the host's: kept in its controller's script data (gdDustList), so a load brings it back;
    // sent to the proxy every second while anyone is dusted (the proxy forgets a list not refreshed for
    // 3 s, so none outlives the session or the scripts).
    dusted = {}      // player or avatar object -> { until = sim ms, known = { undead -> true } }
    pendingPartner = null   // after a load: the partner's entry, until their avatar is back
    lastSent = ""
    MAX_KNOWN = 32   // the proxy keeps this many hurt undead per player
    function PerPlayer() { return ::TPNet.On() && Q("tp_coop_dust") == 1; }
    function DustSend(force = false)
    {
        local team = 6;
        try { local t = Property.Get(Object.Named("Undead"), "AI_Team"); if (typeof t == "integer") team = t; } catch (e) {}
        local s = "" + team;
        foreach (id, d in dusted) {
            local k = "";
            foreach (u, _ in d.known) k += (k == "" ? "" : ",") + u;
            s += " " + id + (k != "" ? ":" + k : "");
        }
        if (s == lastSent && !force) return;
        lastSent = s;
        try { Debug.Command("tfcoop_dust", s); } catch (e) { Log("co-op: tfcoop_dust failed: " + e); }
        Dbg("co-op: the undead leave alone: " + s);
    }
    function DustOn(who, ms)
    {
        if (who == 0) return;
        local u = Engine.SimTime() + ms;
        if (who in dusted) { if (u > dusted[who].until) dusted[who].until = u; }
        else dusted[who] <- { until = u, known = {} };
        DustSend();
    }
    tickN = 0
    function DustTick()            // true while anyone is dusted
    {
        local now = Engine.SimTime(), gone = [];
        if (pendingPartner != null && ::TPNet.Partner() != 0) {     // the partner is back after a load
            local av = ::TPNet.Partner();
            if (pendingPartner.until > now) dusted[av] <- pendingPartner;
            pendingPartner = null;
        }
        foreach (id, d in dusted) if (d.until <= now) gone.append(id);
        foreach (id in gone) delete dusted[id];
        tickN++;
        DustSend(tickN % 2 == 0);   // changes at once, and again every second
        return dusted.len() > 0 || pendingPartner != null;
    }
    // the list as text for the controller's script data: "me|partner:until:undead,undead;..."
    function DustText()
    {
        local s = "";
        foreach (id, d in dusted) {
            local k = "";
            foreach (u, _ in d.known) k += (k == "" ? "" : ",") + u;
            s += (id == player ? "me" : "partner") + ":" + d.until + ":" + k + ";";
        }
        if (pendingPartner != null) {
            local k = "";
            foreach (u, _ in pendingPartner.known) k += (k == "" ? "" : ",") + u;
            s += "partner:" + pendingPartner.until + ":" + k + ";";
        }
        return s;
    }
    function DustRestore(text)
    {
        dusted = {}; pendingPartner = null;
        local now = Engine.SimTime();
        foreach (part in split(text, ";")) {
            local w = split(part, ":");
            if (w.len() < 2) continue;
            local d = { until = w[1].tointeger(), known = {} };
            if (d.until <= now) continue;
            if (w.len() >= 3) foreach (u in split(w[2], ",")) d.known[u.tointeger()] <- true;
            if (w[0] == "me") dusted[player] <- d;
            else pendingPartner = d;
        }
    }
    // an undead was hurt by a dusted player (our own or the other, as Whose gives it): it knows them now
    function DustHurt(undead, who)
    {
        if (who == 0 || !(who in dusted) || (undead in dusted[who].known)) return;
        if (dusted[who].known.len() >= MAX_KNOWN) { Dbg("co-op: more than " + MAX_KNOWN + " undead hurt - " + undead + " not noted"); return; }
        dusted[who].known[undead] <- true;
        DustSend();
    }

    // ---- Archetype setup (the archetype itself is created by tp_gravedust.dml) --
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        Property.SetSimple(a, "CombineType", "TPGraveDust");     // pouches bought or found stack
        // used from the inventory: run our script only (it uses one from the stack itself)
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
        Object.SetName(o, "TP_GDust_Shop");
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " pouches of grave dust @ " + PRICE + "g");
    }

    // ---- The undead -------------------------------------------------------------
    function Undead() { return Objects("Undead", 5.0); }

    // Every awake undead not told yet this load is told to take the player for its own.
    function Cover(script)
    {
        foreach (o in Undead()) {
            if (!Object.Exists(o) || (o in sent) || !Awake(o)) continue;
            sent[o] <- true;
            script.SendMessage(o, "TPGDustOn");
        }
    }
    // Worn off: every undead gets its own team back (and forgets being hurt).
    function Uncover(script)
    {
        sent = {};
        local list = (clone Undead());
        foreach (o in Objects("Undead", 0.0)) if (list.find(o) == null) list.append(o);
        foreach (o in list) if (Object.Exists(o)) script.SendMessage(o, "TPGDustOff");
    }

    // ---- The HUD skull (as the Slow-Fall Potion's feather) -------------------------
    // One overlay layer made from intrface/TPgd_skull.png, drawn scaled with its alpha set each
    // frame. It exists only while the dust works. (Layers outlive the scripts: freed on end.)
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
        iconMade = true;
        try { iconBm = DarkOverlay.GetBitmap(ICON, "intrface\\"); } catch (e) { iconBm = -1; }
        if (iconBm < 0) { Log("HUD skull picture " + ICON + " not found"); return; }
        try { iconLayer = DarkOverlay.CreateTOverlayItemFromBitmap(0, 0, 0, iconBm, true); } catch (e) { iconLayer = -1; }
        if (iconLayer < 0) { Log("couldn't make the HUD skull layer"); try { DarkOverlay.FlushBitmap(iconBm); } catch (e) {} iconBm = -1; return; }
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
    function IconAlphaFor(left, since)
    {
        local a = 215.0;
        if (since < 400) a *= since / 400.0;
        local warn = WARN * 1000.0;
        if (warn > 0 && left < warn) {
            local f = left / warn, t = (warn - left) / 1000.0;
            local hz = 1.0 + 2.5 * (1.0 - f);
            local flick = 0.35 + 0.65 * (0.5 + 0.5 * cos(2 * PI * hz * t));
            a *= sqrt(f) * flick;
        }
        return a < 0 ? 0 : (a > 255 ? 255 : a.tointeger());
    }

    // Used from the inventory: one from the stack, and its sound.
    function Used(pouch, p)
    {
        local n = 1;
        try { n = Property.Get(pouch, "StackCount"); } catch (e) {}
        if (n > 1) Property.SetSimple(pouch, "StackCount", n - 1);
        else Object.Destroy(pouch);
        if (USE_SOUND != "") try { Sound.PlaySchemaAmbient(p, USE_SOUND); } catch (e) { Dbg("use sound: " + e); }
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPGDust.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[GraveDust]", ::TPConfig.Root(), "tp_gravedust.json");
    if ("settings" in cfg) ::TPConfig.Apply("[GraveDust]", ::TPGDust, ::TPGDust.SETTINGS, cfg.settings);
    ::TPGDust.ApplyMarket();
}

// The family's lists: Black Market offers, Persistent Equipment (carries 2), Found in the Levels
// (weight 1, one at a time), and Weapon Wheel+'s tools wheel next to the Holy Water.
::TPGDust.RegisterTool(2, [1, 1, 1], { wheel = "tools", after = "holyh2o", key = "tp_gravedust", works = [0, 0, 2],
    desc = "For a minute the undead take you for one of their own. Hurt one and that one knows you again." });

// On the pouch (set by tp_gravedust.dml): using it from the inventory uses one.
class TPGraveDustPouch extends ::TPItemScript
{
    function OnFrobInvEnd()
    {
        try {
            local p = ::TPGDust.player;
            if (p == 0 || !Object.Exists(p)) p = Object.Named("Player");
            if (p == 0) { ::TPGDust.Log("ERROR: no player"); return; }
            SendMessage(p, "TPGraveDustUse");
            ::TPGDust.Used(self, p);
        } catch (e) { ::TPGDust.Log("ERROR: " + e); }
    }
}

// On the player (set by tp_gravedust.dml via metaproperty TP_GDustMP). State in its script data
// (saved with the game): gdUntil (sim ms the undead stop being covered: only the host's game covers
// them, its undead are the real ones), gdHud (sim ms our HUD skull goes: only for our own pouch),
// gdFrom (when the skull came), gdGen (timer chain).
// Co-op: the client's pouch is sent to the host (TPGDustNet), whose game covers the undead for both.
class TPGraveDustCtl extends SqRootScript
{
    constructor()
    {
        try {
            ::TPGDust.player = self;
            if (!::TPGDust.EnsureArchetype()) ::TPGDust.Log("ERROR: archetype " + ::TPGDust.ARCH + " missing - is tp_gravedust.dml loaded?");
            ::TPGDust.StockRegular();
        } catch (e) { ::TPGDust.Log("ERROR: " + e); }
    }

    function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }

    function OnBeginScript()
    {
        ::TPGDust.player = self;
        ::TPGDust.sent = {};
        // co-op, per player (the host's list, saved with the game): back after a load
        if (::TPNet.Host() && ::TPNet.On() && ::TPGDust.lastSent == "") {
            ::TPGDust.lastSent = "-";
            ::TPGDust.DustRestore(Get("gdDustList", ""));
            if (::TPGDust.dusted.len() > 0 || ::TPGDust.pendingPartner != null) { ::TPGDust.DustSend(true); DustChain(); ::TPGDust.Dbg("co-op: dust list back after a load"); }
            else try { Debug.Command("tfcoop_dust", ""); } catch (e) {}
        }
        if (!IsDataSet("gdUntil") && !IsDataSet("gdHud")) return;
        // a saved game while it worked: the undead kept their state; carry on
        local now = Engine.SimTime();
        if (Get("gdUntil", 0) > now || Get("gdHud", 0) > now) { Chain(); ::TPGDust.Dbg("resumed"); }
        else End();
    }
    function OnEndScript() { ::TPGDust.IconFree(); }

    function Chain()
    {
        local g = Get("gdGen", 0) + 1;
        SetData("gdGen", g);
        SetOneShotTimer("TPGDustTick", ::TPGDust.TICK, g);
    }

    // our own pouch
    function OnTPGraveDustUse()
    {
        local T = ::TPGDust, now = Engine.SimTime(), ms = (T.SECONDS * 1000).tointeger();
        local fresh = Get("gdHud", 0) <= now;
        SetData("gdHud", now + ms);
        SetData("gdFrom", fresh ? now : Get("gdFrom", now));
        if (::TPNet.Client()) {
            ::TPNet.SendEvent(this, "TPGDustNet", format("%d %d %d", ms, self.tointeger(), now));
            T.Dbg("used: " + T.SECONDS + " s (the host's game covers the undead)");
        } else if (T.PerPlayer()) {
            T.DustOn(self, ms);
            DustChain();
            T.Dbg("used: " + T.SECONDS + " s (co-op: only we are spared)");
        } else {
            Cover(ms);
            T.Dbg("used: " + T.SECONDS + " s" + (fresh ? "" : " (again: time reset)"));
        }
        T.IconMake();
        Chain();
    }
    // co-op, on the host's game: the other player used a pouch (from TPGDustNet on their avatar)
    function OnTPGraveDustRemote()
    {
        local T = ::TPGDust, ms = message().data.tointeger();
        if (T.PerPlayer()) { T.DustOn(::TPNet.Partner(), ms); DustChain(); }
        else { Cover(ms); Chain(); }
        T.Dbg("co-op: the other player used grave dust" + (T.PerPlayer() ? " (only they are spared)" : ""));
    }
    // co-op, per player: the dusted list is checked every half second until no one is dusted
    function DustChain()            // (a new chain replaces any older one: generation check)
    {
        local g = Get("gdPPGen", 0) + 1;
        SetData("gdPPGen", g);
        SetOneShotTimer("TPGDustPP", ::TPGDust.TICK, g);
    }
    function Cover(ms)
    {
        local u = Engine.SimTime() + ms;
        if (u > Get("gdUntil", 0)) SetData("gdUntil", u);
        ::TPGDust.Cover(this);
    }

    function OnTimer()
    {
        local m = message();
        if (m.name == "TPGDustNet") { ::TPNet.Send(m.name, m.data); return; }   // SendEvent's repeats
        if (m.name == "TPGDustPP") {
            if (m.data != Get("gdPPGen", 0)) return;
            local more = ::TPGDust.DustTick(), t = ::TPGDust.DustText();
            if (t == "") { if (IsDataSet("gdDustList")) ClearData("gdDustList"); }
            else if (Get("gdDustList", "") != t) SetData("gdDustList", t);
            if (more) SetOneShotTimer("TPGDustPP", ::TPGDust.TICK, m.data);
            return;
        }
        if (m.name != "TPGDustTick" || m.data != Get("gdGen", 0)) return;
        local more = false;
        try { more = Tick(); } catch (e) {
            ::TPGDust.Log("ERROR: " + e + " - ending the effect");
            try { End(); } catch (e2) {}
        }
        if (more) SetOneShotTimer("TPGDustTick", ::TPGDust.TICK, m.data);
    }

    function Tick()
    {
        local T = ::TPGDust, now = Engine.SimTime();
        if (IsDataSet("gdUntil") && GetData("gdUntil") <= now) EndCover();
        if (IsDataSet("gdHud") && GetData("gdHud") <= now) EndHud();
        if (!IsDataSet("gdUntil") && !IsDataSet("gdHud")) return false;
        if (IsDataSet("gdUntil")) T.Cover(this);
        if (IsDataSet("gdHud")) {
            T.IconMake();
            T.iconAlpha = T.IconAlphaFor(GetData("gdHud") - now, now - Get("gdFrom", now));
        }
        return true;
    }

    function EndCover()
    {
        if (IsDataSet("gdUntil")) ClearData("gdUntil");
        ::TPGDust.Uncover(this);
        ::TPGDust.Dbg("worn off");
    }
    function EndHud()
    {
        foreach (k in ["gdHud", "gdFrom"]) if (IsDataSet(k)) ClearData(k);
        ::TPGDust.IconFree();
    }
    function End() { if (IsDataSet("gdUntil")) EndCover(); EndHud(); }
}

// On every avatar (tp_gravedust.dml puts it on the "Avatar" archetype): co-op, the other player used
// a pouch. Only the host's game acts on it (its undead are the real ones).
class TPGDustNetRecv extends SqRootScript
{
    function OnTPGDustNet()
    {
        local d = message().data;
        if (!::TPNet.Host() || !::TPNet.Fresh("gdust " + d)) return;
        local w = ::TPNet.Words(d), p = ::TPGDust.player;
        if (w.len() < 3 || p == 0) return;
        SendMessage(p, "TPGraveDustRemote", w[0].tointeger());
    }
}

// On every undead (tp_gravedust.dml puts it on the "Undead" archetype). Its team is kept by the
// shared TeamHold / TeamRelease (bit TEAM_BIT; the Votive Candle holds with its own); gdBroken in
// its script data = hurt while covered (not covered again until the dust wears off).
class TPGraveDustUndead extends SqRootScript
{
    function OnTPGDustOn()
    {
        local T = ::TPGDust;
        if (IsDataSet("gdBroken") || !T.TeamHold(self, T.TEAM_BIT)) return;
        try { AI.ClearAlertness(self); } catch (e) {}
        T.Dbg("undead " + self + " (" + Object.GetName(Object.Archetype(self)) + "): Neutral, own team " + (T.Q("tp_team_" + self.tointeger()) - 1));
    }
    function OnTPGDustOff()
    {
        if (::TPGDust.TeamRelease(self, ::TPGDust.TEAM_BIT)) ::TPGDust.Dbg("undead " + self + ": worn off, team " + ::TPGDust.TeamOf(self));
        if (IsDataSet("gdBroken")) ClearData("gdBroken");
    }
    function OnDamage()
    {
        local T = ::TPGDust;
        if (!T.BREAK_ON_HARM) return;
        local who = T.Whose(message().culprit);
        if (who == 0) return;                     // a candle, a flare, another creature: not you
        if (T.dusted.len() > 0) T.DustHurt(self, who);   // co-op, per player
        if (!T.TeamHeld(self, T.TEAM_BIT)) return;
        T.TeamRelease(self, T.TEAM_BIT);
        SetData("gdBroken", 1);
        T.Dbg("undead " + self + ": hurt, team " + T.TeamOf(self));
    }
    // destroyed (a holy kill, burnt away): its team record goes, so an object given its number later starts clean
    function OnDestroy() { if (::TPGDust.TeamHeld(self)) ::TPGDust.TeamForget(self); }
}

class TPGDustOverlay extends IDarkOverlayHandler
{
    function DrawTOverlay() { try { ::TPGDust.IconDraw(); } catch (e) {} }
}
if ("g_TPGDustOverlay" in getroottable()) { try { DarkOverlay.RemoveHandler(::g_TPGDustOverlay); } catch (e) {} }
::g_TPGDustOverlay <- TPGDustOverlay();
DarkOverlay.AddHandler(::g_TPGDustOverlay);

try { ::TPGDust.EnsureArchetype(); } catch (e) {}
::TPGDust.Log("Grave Dust v" + ::TPGDust.VERSION + " loaded");
if (!::TPGDust.ENABLED) ::TPGDust.Log("switched off in the settings file");
