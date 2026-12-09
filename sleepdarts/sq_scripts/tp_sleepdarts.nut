// ============================================================================
//  Sleep Darts  v1.0.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A new arrow: a needle dart carrying sleeping draught. It silently knocks
//  out anyone who hasn't noticed something is wrong, and does nothing to a
//  guard who is searching or alert. Never wounds or kills. Creatures without a
//  knockout response (undead, most beasts) are immune.
//  Selecting it: Weapon Wheel+ gives it a slot; otherwise next/prev weapon
//  (the remaster's own wheel only lists the original arrows).
//  Own model: obj/tpdart.bin.
//
//  Sold in the regular shop from Break from Cragscleft Prison. If the Black
//  Market mod is installed it can offer them a mission earlier, at Bafford's.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPDarts <- {

    VERSION = "1.0.2"
    TAG     = "SleepDarts"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_sleepdarts.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price           = ["PRICE", "int", 0, 100000]
        shopFrom        = ["REGULAR_FROM", "mission"]
        shopStack       = ["REGULAR_STACK", "int", 0, 99]
        worksUpToAlert  = ["MAX_ALERT", "int", 0, 3]
        knockoutPower   = ["KO_INTENSITY", "num", 0, 100]
        name            = ["NAME", "text"]
        description     = ["DESC", "text"]
        blackMarket     = ["CFG_BM", "table"]
        debug           = ["DEBUG", "bool"]
    }

    // ---- Settings ----------------------------------------------------------
    PRICE         = 150    // per dart
    REGULAR_FROM  = 3      // campaign position where the regular shop starts selling them
                           // (the Black Market's first tier opens at 2, so it can offer them first)
    REGULAR_STACK = 4      // darts available per shop
    MAX_ALERT     = 1      // knock out only calm guards: 0 none, 1 low (heard something);
                           // no effect on 2 (searching) or 3 (hunting you)
    KO_INTENSITY  = 6.0    // strength of the Knockout stimulus (the blackjack's)
    BM_TIER = 1, BM_MIN = 2, BM_MAX = 3   // Black Market offer: tier, darts per offer
    DEBUG         = false

    ARCH  = "TP_SleepDart"
    MODEL = "tpdart"          // obj/tpdart.bin (+ obj/txt16/TPdart.png)
    NAME  = "Sleep Dart"
    DESC  = "A needle dart carrying a vial of sleeping draught. Silently knocks out anyone who hasn't noticed something is wrong. It does nothing to a guard who is searching or alert."

    QV_STOCKED = "tp_darts_stocked"   // mission: regular shop stocked

    configured = false

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetype itself is created by tp_sleepdarts.dml)
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);       // obj/tpdart.bin
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
        // (all of this every load too: a save made with an older version restores old values)
        // A plain projectile with a broadhead's impact sounds, sticking and
        // weapon-cycle slot (next/prev weapon reaches it), and our own model.
        local src = Object.Named("Broadhead");
        foreach (p in ["Class Tags", "CollisionType", "InvCycleOrder"]) {
            try { if (Property.Possessed(src, p)) Property.CopyFrom(a, p, src); }
            catch (e) { Dbg("copy " + p + " failed: " + e); }
        }
        // Its own name, price and stack, so it never merges with broadheads.
        Property.SetSimple(a, "CombineType", "TPSleepDart");
        Property.SetSimple(a, "StackCount", 1);
        Property.SetSimple(a, "SalePrice", PRICE);
        configured = true;
        Dbg("archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // ---- Regular shop --------------------------------------------------------
    function StockRegular()
    {
        if (!ENABLED) return;
        Dbg("controller running");
        if (Q(QV_STOCKED) == 1 || Object.Named("TP_Darts_Shop") > 0) return;   // save load
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;

        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Darts_Shop");
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " sleep darts @ " + PRICE + "g");
    }

    // ---- The dart hits something ------------------------------------------
    function OnHit(dart, hit)
    {
        if (hit <= 0 || !Object.Exists(hit)) return;
        if (!Property.Possessed(hit, "AI")) { Dbg("dart hit non-AI " + hit); return; }

        local level = 0, mode = -1;
        try { level = Property.Get(hit, "AI_Alertness", "Level"); } catch (e) {}
        try { mode  = Property.Get(hit, "AI_Mode"); } catch (e) {}

        if (level > MAX_ALERT) {
            Log("Dart hit " + Object.GetName(Object.Archetype(hit)) + " [" + hit + "] - on alert (" + level + "), no effect");
            return;
        }
        ActReact.Stimulate(hit, Object.Named("Knockout"), KO_INTENSITY, dart);
        local after = -1;
        try { after = Property.Get(hit, "AI_Mode"); } catch (e) {}
        Log("Dart hit " + Object.GetName(Object.Archetype(hit)) + " [" + hit + "] alert=" + level
            + " -> Knockout x" + KO_INTENSITY + " (AI_Mode " + mode + " -> " + after + ")");
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // Guards think on the host's copy, and each copy flies its own twin of a shot, so the shooter's
    // own dart decides: on the host it acts at once; on the client it reports the guard it hit
    // ("<dart> <time> <guard>"; guards from the saved game have the same number on both copies) and
    // the host knocks him out, with the dart's twin (blamed on the shooter) as the source. Twins
    // never act on their own.
    function NetHit(d)
    {
        if (!::TPNet.Host()) return;
        local p = ::TPNet.Words(d);
        if (p.len() < 3 || !::TPNet.Fresh("dart " + p[0] + " " + p[1])) return;
        local hit = p[2].tointeger(), src = ::TPNet.Twin(p[0].tointeger());
        if (src == 0 && ("TfcNet" in getroottable()) && ("koSrc" in ::TfcNet) && Object.Exists(::TfcNet.koSrc)) src = ::TfcNet.koSrc;
        Log("co-op: the other player's dart hit [" + hit + "]");
        OnHit(src, hit);
    }
};

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPDarts.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[SleepDarts]", ::TPConfig.Root(), "tp_sleepdarts.json");
    if ("settings" in cfg) ::TPConfig.Apply("[SleepDarts]", ::TPDarts, ::TPDarts.SETTINGS, cfg.settings);
    local T = ::TPDarts;
    T.ApplyMarket();
}

// Offer them on the Black Market too (only before they reach the regular shop).
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};
if (::TPDarts.ENABLED) ::TPMarketRegistry[::TPDarts.ARCH] <- {
    arch = ::TPDarts.ARCH, tier = ::TPDarts.BM_TIER, smin = ::TPDarts.BM_MIN, smax = ::TPDarts.BM_MAX, price = ::TPDarts.PRICE,
    name = ::TPDarts.NAME, desc = ::TPDarts.DESC, regularFrom = ::TPDarts.REGULAR_FROM
};

// Carried to the next mission by Persistent Equipment (Taffer's Economy): at most 6 with its limit on.
// Registered even when switched off, so its count is kept for when it's back on.
if (!("TPItemRegistry" in getroottable())) ::TPItemRegistry <- {};
::TPItemRegistry[::TPDarts.ARCH] <- { arch = ::TPDarts.ARCH, enabled = ::TPDarts.ENABLED, carry = 6 };

// Found in the levels (Taffer's Tools "Found in the Levels" part): now and then one turns up in a
// chest or beside loot. weight = how often, compared with the other tools; smin/smax = how many.
if (!("TPFindRegistry" in getroottable())) ::TPFindRegistry <- {};
if (::TPDarts.ENABLED) ::TPFindRegistry[::TPDarts.ARCH] <- { arch = ::TPDarts.ARCH, name = ::TPDarts.NAME, weight = 3, smin = 2, smax = 3 };

// Show them in the Weapon Wheel+ mod's wheel (the free bottom slot), if installed.
if (!("TPWheelRegistry" in getroottable())) ::TPWheelRegistry <- {};
if (::TPDarts.ENABLED) ::TPWheelRegistry["tp_sleepdart"] <- {
    key = "tp_sleepdart", arch = ::TPDarts.ARCH, angle = 180,
    label = ::TPDarts.NAME, desc = ::TPDarts.DESC
};

// On the dart itself (set by tp_sleepdarts.dml).
class TPSleepDartScript extends SqRootScript
{
    function OnBeginScript()
    {
        try { Physics.SubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
    }
    function OnEndScript()
    {
        try { Physics.UnsubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {}
    }
    function OnPhysCollision()
    {
        if (IsDataSet("hit") || ::TPDarts.IsPlaced(self)) return;   // one effect per dart (and none for one left lying in the mission)
        local other = message().collObj;
        if (other > 0 && Object.InheritsFrom(other, Object.Named("Garrett"))) return;   // brushing Garrett as it leaves the bow
        SetData("hit", 1);                      // a dart that missed is spent - it can't KO someone later
        if (::TPNet.IsTwin(self)) return;       // co-op: the other player's dart; their own copy decides
        if (!::TPNet.Host()) {                  // co-op client: the host knocks the guard out
            if (other > 0 && Object.Exists(other) && Property.Possessed(other, "AI")) try {
                local d = self + " " + Engine.SimTime() + " " + other;
                if (::TPNet.Send("TPDartHit", d)) SendMessage(::TPNet.Me(), "TPDartsNetRepeat", d);
            } catch (e) { ::TPDarts.Log("ERROR (co-op): " + e); }
            return;
        }
        try { ::TPDarts.OnHit(self, other); }
        catch (e) { ::TPDarts.Log("ERROR in OnHit: " + e); }
    }
    // Picked back up (or fired again from the stack): a fresh dart.
    function OnContained() { ::TPDarts.ContainedMsg(self, message()); if (IsDataSet("hit")) ClearData("hit"); }
    function OnDestroy() { ::TPDarts.Forget(self); }   // gone without being picked up
    function OnCombine() { try { ::TPDarts.Unplace(message().combiner); } catch (e) {} }   // a found one added to this stack
}

// On the player (set by tp_sleepdarts.dml via metaproperty TP_DartsMP).
class TPDartsCtl extends SqRootScript
{
    constructor()
    {
        try {
            if (!::TPDarts.EnsureArchetype()) ::TPDarts.Log("ERROR: archetype " + ::TPDarts.ARCH + " missing - is tp_sleepdarts.dml loaded?");
            ::TPDarts.StockRegular();
        } catch (e) { ::TPDarts.Log("ERROR: " + e); }
    }
    // co-op: repeats of our dart's report (a single one can be lost; the host drops repeats)
    function OnTPDartsNetRepeat() { SetOneShotTimer("TPDartHit", 0.5, message().data + ""); SetOneShotTimer("TPDartHit", 1.5, message().data + ""); }
    function OnTimer() { if (message().name == "TPDartHit") ::TPNet.Send("TPDartHit", message().data); }
}

// On every avatar (tp_sleepdarts.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPDartsNet extends SqRootScript
{
    function OnTPDartHit() { try { ::TPDarts.NetHit(message().data); } catch (e) { ::TPDarts.Log("ERROR (co-op dart): " + e); } }
}

try { ::TPDarts.EnsureArchetype(); } catch (e) {}
::TPDarts.Log("Sleep Darts v" + ::TPDarts.VERSION + " loaded");
if (!::TPDarts.ENABLED) ::TPDarts.Log("switched off in the settings file");
