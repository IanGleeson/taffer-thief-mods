// ============================================================================
//  Mission Stats  v0.3.0  (Taffer's Tweaks)
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  The pause menu's Objectives page lists the mission's numbers so far (menu/ext/sim_goals.lua).
//  Most are the game's own statistics, which it keeps up to date as you play; three are only
//  worked out when the mission ends, so this script keeps its own copies in mission quest values
//  for the page to read: the time so far, the loot you carry, and the loot the mission held when
//  play began. It also notes who first detected you and when (the game only says whether).
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPStats <- {

    VERSION = "0.3.0"
    TAG     = "MissionStats"   // log prefix
    ENABLED = true
    DEBUG   = false

    QV_TIME = "tp_ms_time"      // mission: milliseconds of play so far
    QV_LOOT = "tp_ms_loot"      // mission: the loot you carry (gold + gems + goods)
    QV_MAX  = "tp_ms_lootmax"   // mission: all the loot in the mission when play began
    QV_DWHO  = "tp_ms_det_who"  // mission: who detected you first (a number from KINDS; 0 = not found)
    QV_DTIME = "tp_ms_det_time" // mission: when, in milliseconds of play (not set: not seen to happen)
    QV_DOK   = "tp_ms_det_ok"   // mission: 1 once seen undetected (a time is only given for a detection seen to happen)
    EVERY   = 1.0               // seconds between updates

    // who detected you: the first of these the AI inherits from (archetypes and metaproperties of the original
    // campaign); the page shows tftweaks:det<number>
    KINDS = [
        [1, ["hammerite"]], [2, ["guard"]], [3, ["bystander"]], [4, ["thief"]], [5, ["Mage"]], [6, ["KeeperAgent"]],
        [7, ["Burrick"]], [8, ["Spider", "SpiderBeast"]], [9, ["Crayman", "CrayBeast"]], [10, ["ApeBeast"]],
        [11, ["BugBeast"]], [12, ["FrogBeast"]], [13, ["ZombieTypes"]], [14, ["Haunt"]], [15, ["FireShadow"]],
        [16, ["Apparition", "Murus"]], [17, ["Elemental"]], [18, ["Cameras"]], [19, ["ClockworkEye"]], [20, ["Trickster"]],
    ]

    player = 0

    function LootOf(o)
    {
        local t = 0;
        foreach (f in ["Gold", "Gems", "Art"]) {
            try { local v = Property.Get(o, "Loot", f); if (typeof v == "integer" && v > 0) t += v; } catch (e) { Quiet(e, __WHERE__); }
        }
        return t;
    }
    // Not mission loot: Taffer's Economy's saved gold (its purse, given to Garrett once the shop is over).
    function NotLoot(o) { local n = Object.GetName(o); return n == "TP_Purse"; }
    function Carried()
    {
        local t = 0;
        if (player == 0) return 0;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, 0)) {
            local o = sLink(l).dest;
            if (Property.Possessed(o, "Loot") && !NotLoot(o)) t += LootOf(o);
        }
        return t;
    }
    // Every object with loot in the mission that Garrett doesn't hold (lying about, in chests, on belts), once play
    // has begun: the difficulty's own removals are done by then. What he holds is Carried() (a saved game loaded mid-
    // mission may already hold some).
    function Total()
    {
        local t = 0, n = 0, held = LinkTools.LinkKindNamed("Contains");
        for (local o = 1; o <= MAX_OBJ; o++) {
            if (!Object.Exists(o) || !Property.Possessed(o, "Loot") || NotLoot(o)) continue;
            if (player != 0 && Link.AnyExist(held, player, o)) continue;
            local v = LootOf(o);
            if (v > 0) { t += v; n++; }
        }
        Dbg("loot in the mission: " + t + " in " + n + " objects");
        return t;
    }
    function KindOf(ai)
    {
        foreach (k in KINDS) foreach (a in k[1]) {
            try { if (Object.InheritsFrom(ai, a)) return k[0]; } catch (e) { Quiet(e, __WHERE__); }
        }
        return 0;
    }
    // The game sets DrAchDetected when an AI is fully on to you (alert 3, aware of you at level 3, no NoStatDetect):
    // the nearest such AI, as soon as the flag is seen.
    function Detector()
    {
        local best = 0, bd = 0, pp = Object.Position(player);
        foreach (l in Link.GetAll("AIAwareness", 0, player)) {
            local ai = sLink(l).source, lv = 0, al = 0, nsd = false;
            try { lv = LinkTools.LinkGetData(l, "Level"); } catch (e) { Quiet(e, __WHERE__); }
            try { al = Property.Get(ai, "AI_Alertness", "Level"); } catch (e) { Quiet(e, __WHERE__); }
            if (lv < 3 || al < 3) continue;
            try { nsd = Property.Possessed(ai, "NoStatDetect") && Property.Get(ai, "NoStatDetect"); } catch (e) { Quiet(e, __WHERE__); }
            if (nsd) continue;
            local d = (Object.Position(ai) - pp).Length();
            if (best == 0 || d < bd) { best = ai; bd = d; }
        }
        return best;
    }
    function WatchDetection()
    {
        if (Quest.Exists(QV_DTIME)) return;
        local det = Quest.Exists("DrAchDetected") && Quest.Get("DrAchDetected") != 0;
        if (!det) { if (!Quest.Exists(QV_DOK)) SetMission(QV_DOK, 1); return; }
        if (!Quest.Exists(QV_DOK)) return;   // detected before this version saw the mission undetected: no time to give
        local ai = Detector(), kind = ai ? KindOf(ai) : 0;
        SetMission(QV_DWHO, kind);
        SetMission(QV_DTIME, Engine.SimTime());
        Dbg("detected by " + (ai ? ai + " (" + Object.GetName(Object.Archetype(ai)) + ", kind " + kind + ")" : "nobody found") + " at " + Engine.SimTime());
    }
    function Update()
    {
        if (!Quest.Exists("DrSMoneyStart")) return;          // before the shop is over: no play yet
        if (!Quest.Exists(QV_MAX)) SetMission(QV_MAX, Total() + Carried());
        SetMission(QV_TIME, Engine.SimTime());
        SetMission(QV_LOOT, Carried());
        WatchDetection();
    }
};

//@include tp_common.nut
::TPStats.setdelegate(::TPCommon);   // shared helpers (Log, Q, SetMission, MAX_OBJ...)

// Attached to Garrett by dbmods/tp_missionstats.dml (metaproperty TP_StatsMP).
class TPStatsCtl extends SqRootScript
{
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();
        ::TPStats.player = self;
        SetOneShotTimer("TPStatsTick", ::TPStats.EVERY, ::TPCommon.NewChain(this, "statsChain"));
    }
    function OnTimer()
    {
        local m = message();
        if (m.name != "TPStatsTick" || !::TPCommon.ChainOK(this, "statsChain", m.data)) return;
        try { ::TPStats.Update(); } catch (e) { ::TPStats.Log("ERROR: " + e); }
        SetOneShotTimer("TPStatsTick", ::TPStats.EVERY, m.data);
    }
}

::TPStats.Log("Mission Stats v" + ::TPStats.VERSION + " loaded");
