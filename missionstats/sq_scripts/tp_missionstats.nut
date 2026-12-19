// ============================================================================
//  Mission Stats  v0.2.0  (Taffer's Tweaks)
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  The pause menu's Objectives page lists the mission's numbers so far (menu/ext/sim_goals.lua).
//  Most are the game's own statistics, which it keeps up to date as you play; three are only
//  worked out when the mission ends, so this script keeps its own copies in mission quest values
//  for the page to read: the time so far, the loot you carry, and the loot the mission held when
//  play began.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPStats <- {

    VERSION = "0.2.0"
    TAG     = "MissionStats"   // log prefix
    ENABLED = true
    DEBUG   = false

    QV_TIME = "tp_ms_time"      // mission: milliseconds of play so far
    QV_LOOT = "tp_ms_loot"      // mission: the loot you carry (gold + gems + goods)
    QV_MAX  = "tp_ms_lootmax"   // mission: all the loot in the mission when play began
    EVERY   = 1.0               // seconds between updates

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
    function Update()
    {
        if (!Quest.Exists("DrSMoneyStart")) return;          // before the shop is over: no play yet
        if (!Quest.Exists(QV_MAX)) SetMission(QV_MAX, Total() + Carried());
        SetMission(QV_TIME, Engine.SimTime());
        SetMission(QV_LOOT, Carried());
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
