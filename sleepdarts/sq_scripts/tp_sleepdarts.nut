// ============================================================================
//  Sleep Darts  v1.0.9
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

    VERSION = "1.0.9"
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
    PRICE         = 250    // per dart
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
    DESC  = "A needle dart carrying a vial of sleeping draught. {works}"
    // {works}: who the darts work on, by worksUpToAlert (0-3); at the default it reads as it always has
    WORKS = ["Silently knocks out anyone who is completely calm. It does nothing to a guard who has heard something, is searching or is alert.",
             "Silently knocks out anyone who hasn't noticed something is wrong. It does nothing to a guard who is searching or alert.",
             "Silently knocks out anyone who isn't yet fighting, even a guard who is searching. It does nothing to one who is alert.",
             "Silently knocks out anyone, even a guard who is alert."]
    function TextValues() { return { works = WORKS[MAX_ALERT] }; }

    QV_STOCKED = "tp_darts_stocked"   // mission: regular shop stocked
    SHOP_NAME  = "TP_Darts_Shop"   // the regular shop's object
    SHOP_NOUN  = "sleep darts"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")

    // A dart that hits a guard on alert glances off his armour: it drops from where it struck and
    // breaks when it lands (the game's own sounds), and he flinches as if stung.
    GLANCE_SOUND = "arrow_armor"
    BREAK_SOUND  = "broken_arrow"
    GLANCE_NAME  = "TP_DartGlance"   // the dropping dart (by name, so a saved game knows it too)
    GLANCE_SPEED = 4.0               // ft/s away from the guard as it drops
    GLANCE_LIFT  = 2.0               // ft/s upward at first

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Archetype setup (the archetype itself is created by tp_sleepdarts.dml)
    // every load: a saved game restores the archetype as it was when saved
    function EnsureArchetype()
    {
        // A plain projectile with a broadhead's impact sounds, sticking and weapon-cycle slot
        // (next/prev weapon reaches it), our own model (obj/tpdart.bin), and its own name,
        // price and stack, so it never merges with broadheads.
        local a = SetupArch("TPSleepDart", "Broadhead", ["Class Tags", "CollisionType", "InvCycleOrder"]);
        if (a == 0) return false;
        Property.SetSimple(a, "StackCount", 1);
        return true;
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- The dart hits something ------------------------------------------
    // (where the guards think: single player, or the co-op host)
    // true: knocked out; false: no effect (not an AI, gone, or on alert - the dart glances off)
    function OnHit(dart, hit)
    {
        if (hit <= 0 || !Object.Exists(hit)) return false;
        if (!Property.Possessed(hit, "AI")) { Dbg("dart hit non-AI " + hit); return false; }

        local level = Alert(hit), mode = -1;
        try { mode  = Property.Get(hit, "AI_Mode"); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }

        if (level > MAX_ALERT) {
            Log("Dart hit " + Object.GetName(Object.Archetype(hit)) + " [" + hit + "] - on alert (" + level + "), no effect: " + Sting(dart, hit));
            return false;
        }
        ActReact.Stimulate(hit, Object.Named("Knockout"), KO_INTENSITY, dart);
        local after = -1;
        try { after = Property.Get(hit, "AI_Mode"); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }
        Log("Dart hit " + Object.GetName(Object.Archetype(hit)) + " [" + hit + "] alert=" + level
            + " -> Knockout x" + KO_INTENSITY + " (AI_Mode " + mode + " -> " + after + ")");
        return true;
    }
    function Alert(ai)
    {
        local level = 0;
        try { level = Property.Get(ai, "AI_Alertness", "Level"); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }
        return level;
    }

    // An alert guard flinches and cries out as if stung (the game's own reaction to a hit): one
    // point of damage, given straight back, so the dart still never wounds. Not at his last point.
    function Sting(dart, guard)
    {
        local hp = 0;
        try { hp = Property.Get(guard, "HitPoints"); } catch (e) { return "no hit points"; }
        if (hp <= 1) return "no flinch (hp " + hp + ")";
        try { Damage.Damage(guard, dart, 1, 0); } catch (e) { return "flinch failed: " + e; }   // no stimulus: an arrow's poke would bleed
        local after = hp;
        try { after = Property.Get(guard, "HitPoints"); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }
        Property.SetSimple(guard, "HitPoints", hp);
        return "flinch (hp " + hp + " -> " + after + " -> " + hp + ")";
    }

    // The dart glances off an alert guard (the shooter's copy; the game has already taken the dart
    // that struck him): one drops from where it struck, away from him, and breaks when it lands.
    // Returns the dropping dart: the caller sends it TPGlanceStart (its scripts started before it
    // had its name, so it couldn't tell it was one).
    function Glance(dart, guard) { return GlanceAt(Object.Position(dart), Object.Facing(dart), guard); }
    function GlanceAt(at, fac, guard)
    {
        local g = Object.Position(guard);
        local dx = at.x - g.x, dy = at.y - g.y, d = sqrt(dx * dx + dy * dy);
        if (d < 0.01) { dx = 1.0; dy = 0.0; d = 1.0; }
        local s = Object.Named(GLANCE_SOUND);
        if (s != 0) try { Sound.PlaySchemaAtLocation(::TPNet.Me(), s, at); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }
        local o = Object.BeginCreate(Object.Named(ARCH));
        Object.SetName(o, GLANCE_NAME + "_" + o);
        Object.Teleport(o, vector(at.x + dx / d * 0.6, at.y + dy / d * 0.6, at.z), fac);
        try { Property.Set(o, "FrobInfo", "World Action", 8); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }   // can't be picked up on its way down
        Object.EndCreate(o);
        Physics.SetVelocity(o, vector(dx / d * GLANCE_SPEED, dy / d * GLANCE_SPEED, GLANCE_LIFT));
        Dbg("dart glanced off [" + guard + "]: dropping dart [" + o + "]");
        return o;
    }
    function IsGlance(o)
    {
        local n = Object.GetName(o);
        return typeof n == "string" && n.find(GLANCE_NAME) == 0;
    }
    function BreakSound(o)
    {
        local s = Object.Named(BREAK_SOUND);
        if (s != 0) try { Sound.PlaySchemaAtLocation(::TPNet.Me(), s, Object.Position(o)); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // Guards think on the host's copy, and each copy flies its own twin of a shot, so the shooter's
    // own dart decides: on the host it acts at once; on the client it reports the guard it hit
    // ("<dart> <time> <guard> <where it struck> <its facing>"; guards from the saved game have the same number on every copy) and
    // the host knocks him out, with the dart's twin (blamed on the shooter) as the source. Twins
    // never act on their own.
    // Only the host decides (its guard, its alert level: the shooter's copy of a guard can lag behind, so it once
    // showed the dart glancing off while the host knocked him out). On alert the dart glances off on EVERY copy at
    // the spot where it struck on the shooter's: the host drops it here and tells the others (TPDartGlance
    // "<shooter's number> <dart> <guard> <time> <where> <facing>"); their own copies of the dart vanish in him.
    // The knockout's source is the shooter's stand-in (the co-op script's, blamed on their avatar), not the dart's
    // twin: a knockout strips its source's physics, and the twin, often still flying, stayed lying by the guard.
    // Returns the dart dropping here (the caller, a script, sends it TPGlanceStart), or 0.
    function NetHit(d, from = 0)   // from: the shooter's avatar (the receiver's self)
    {
        if (!::TPNet.Host()) return 0;
        local p = ::TPNet.Words(d);
        if (p.len() < 9 || !::TPNet.Fresh("dart " + p[0] + " " + p[1])) return 0;
        local hit = p[2].tointeger(), src = 0;
        if (from && ("TfcPeerOf" in getroottable())) {
            local P = null; try { P = ::TfcPeerOf(from); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }
            if (P != null && P.koSrc && Object.Exists(P.koSrc)) src = P.koSrc;
        }
        if (src == 0 && ("TfcNet" in getroottable()) && ("koSrc" in ::TfcNet) && Object.Exists(::TfcNet.koSrc)) src = ::TfcNet.koSrc;
        if (src == 0) src = ::TPNet.Twin(p[0].tointeger(), 0, from);   // no stand-in yet: the twin
        Log("co-op: the other player's dart hit [" + hit + "]");
        if (OnHit(src, hit) || !Object.Exists(hit) || !Property.Possessed(hit, "AI")) return 0;
        local n = ::TPNet.Num(from), at = ::TPNet.Vec(p, 3), fac = ::TPNet.Vec(p, 6);
        if (n) ::TPNet.SendEvent(null, "TPDartGlance", n + " " + p[0] + " " + hit + " " + Engine.SimTime() + " " + ::TPNet.VecText(at) + " " + ::TPNet.VecText(fac));
        return GlanceAt(at, fac, hit);
    }
    // a client: the host says a dart glanced off that guard - it drops from where it struck, here too. Returns the
    // dropping dart (the caller, a script, sends it TPGlanceStart), or 0
    function NetGlance(d)
    {
        local p = ::TPNet.Words(d), me = 0;
        if (p.len() < 10 || !::TPNet.Fresh("glance " + p[0] + " " + p[1] + " " + p[3])) return 0;
        local g = p[2].tointeger();
        if (!Object.Exists(g)) return 0;
        try { me = Networking.MyPlayerNum(); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }
        Log("co-op: " + (p[0].tointeger() == me ? "our" : "player " + p[0] + "'s") + " dart glanced off [" + g + "] (on alert on the host's copy)");
        return GlanceAt(::TPNet.Vec(p, 4), ::TPNet.Vec(p, 7), g);
    }
};

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPDarts.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPDarts.TAG + "]", ::TPConfig.Root(), "tp_sleepdarts.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPDarts.TAG + "]", ::TPDarts, ::TPDarts.SETTINGS, cfg.settings);
    local T = ::TPDarts;
    T.ApplyMarket();
}

// The family's lists: Black Market offers (early, then cheaper beside the shop's own), carried to
// the next mission by Persistent Equipment (at most 6), found in the levels (weight 3, two or three),
// and the free bottom slot of Weapon Wheel+'s weapons wheel.
::TPDarts.RegisterTool(6, [3, 2, 3], { key = "tp_sleepdart", works = [2, 1, 0], angle = 180 });

// On the dart itself (set by tp_sleepdarts.dml).
class TPSleepDartScript extends ::TPItemScript
{
    function OnBeginScript() { HearCollisions(true); }
    function OnEndScript() { HearCollisions(false); }
    // a dart that glanced off a guard, just made (Glance): gone even if it never lands (a saved timer still fires after a load)
    function OnTPGlanceStart() { if (::TPDarts.IsGlance(self)) SetOneShotTimer("TPGlanceGone", 4.0); }
    function OnTimer()
    {
        if (message().name == "TPGlanceGone" && ::TPDarts.IsGlance(self)) Object.Destroy(self);
    }
    function OnPhysCollision()
    {
        if (::TPDarts.IsGlance(self)) {                // one that glanced off a guard, landing: it breaks
            if (!IsDataSet("broken")) { SetData("broken", 1); ::TPDarts.BreakSound(self); SetOneShotTimer("TPGlanceGone", 0.05); }
            return;
        }
        if (IsDataSet("hit") || ::TPDarts.IsPlaced(self)) return;   // one effect per dart (and none for one left lying in the mission)
        local other = message().collObj;
        if (::TPDarts.IsThrower(other)) return;  // brushing the shooter as it leaves the bow
        SetData("hit", 1);                      // a dart that missed is spent - it can't KO someone later
        if (::TPNet.IsTwin(self)) return;       // co-op: the other player's dart; their own copy decides
        if (!::TPNet.Host()) {                  // co-op client: the host decides (knockout, or the glance it sends back)
            if (other > 0 && Object.Exists(other) && Property.Possessed(other, "AI")) {
                local now = Engine.SimTime();
                try { ::TPNet.SendEvent(this, "TPDartHit", self + " " + now + " " + other + " " + ::TPNet.VecText(Object.Position(self)) + " " + ::TPNet.VecText(Object.Facing(self))); }
                catch (e) { ::TPDarts.Log("ERROR (co-op): " + e); }
            }
            return;
        }
        // a guard on alert (as the host sees him): the shooter sees the dart glance off
        if (other > 0 && Object.Exists(other) && Property.Possessed(other, "AI") && ::TPDarts.Alert(other) > ::TPDarts.MAX_ALERT)
            try { SendMessage(::TPDarts.Glance(self, other), "TPGlanceStart"); } catch (e) { ::TPDarts.Log("ERROR (glance): " + e); }
        try { ::TPDarts.OnHit(self, other); }
        catch (e) { ::TPDarts.Log("ERROR in OnHit: " + e); }
    }
    // Picked back up (or fired again from the stack): a fresh dart.
    function OnContained() { ::TPCommon.ContainedMsg(self, message()); if (IsDataSet("hit")) ClearData("hit"); }
}

// On the player (set by tp_sleepdarts.dml via metaproperty TP_DartsMP).
class TPDartsCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPDarts.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            if (!::TPDarts.EnsureArchetype()) ::TPDarts.Log("ERROR: archetype " + ::TPDarts.ARCH + " missing - is tp_sleepdarts.dml loaded?");
            ::TPDarts.StockRegular();
        } catch (e) { ::TPDarts.Log("ERROR: " + e); }
    }
}

// On every avatar (tp_sleepdarts.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPDartsNet extends SqRootScript
{
    function OnTPDartHit() { try { local o = ::TPDarts.NetHit(message().data, self); if (o) SendMessage(o, "TPGlanceStart"); } catch (e) { ::TPDarts.Log("ERROR (co-op dart): " + e); } }
    function OnTPDartGlance() { try { local o = ::TPDarts.NetGlance(message().data); if (o) SendMessage(o, "TPGlanceStart"); } catch (e) { ::TPDarts.Log("ERROR (co-op glance): " + e); } }
}

try { ::TPDarts.EnsureArchetype(); } catch (e) { ::TPDarts.Quiet(e, __WHERE__); }
::TPDarts.Log("Sleep Darts v" + ::TPDarts.VERSION + " loaded");
if (!::TPDarts.ENABLED) ::TPDarts.Log("switched off in the settings file");
