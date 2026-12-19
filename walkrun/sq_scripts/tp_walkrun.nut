// ============================================================================
//  Walk by Default  v0.1.0  (Taffer's Tweaks)
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  The walking itself is tftweaks.dll's (Taffer's Tweaks' plugin): it turns the Creep key round, so Garrett
//  creeps unless the key is held. This script tells the plugin two things through its console command
//  tftweaks_run: the Run / walk key (tfengine/actions.json, "tftweaks.runToggle") was pressed, and a mission or
//  saved game has started (the game starts every one without creep), then once a second in case the game turned
//  creep down while it couldn't change (the plugin does nothing when walk by default and the toggle are both off).
//  Without the plugin the command doesn't exist and nothing happens.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPWalk <- {

    VERSION = "0.1.0"
    TAG     = "WalkByDefault"   // log prefix
    ENABLED = true
    DEBUG   = false

    EVERY   = 1.0               // seconds between reminders to the plugin
    ACTION  = "tftweaks.runToggle"

    function Tell(what)
    {
        try { Debug.Command("tftweaks_run", what); } catch (e) { Quiet(e, __WHERE__); }
    }
};

//@include tp_common.nut
::TPWalk.setdelegate(::TPCommon);   // shared helpers (Log, Dbg, Quiet...)

// Attached to Garrett by dbmods/tp_walkrun.dml (metaproperty TP_WalkRunMP).
class TPWalkRunCtl extends SqRootScript
{
    function OnBeginScript()
    {
        if (!::TPWalk.ENABLED) return;
        SetOneShotTimer("TPWalkTick", 0.2, ::TPCommon.NewChain(this, "walkChain"));
    }
    function OnTimer()
    {
        local m = message();
        if (m.name != "TPWalkTick" || !::TPCommon.ChainOK(this, "walkChain", m.data)) return;
        ::TPWalk.Tell("sync");
        SetOneShotTimer("TPWalkTick", ::TPWalk.EVERY, m.data);
    }
    function OnTfAction()
    {
        local m = message();
        if (m.data != ::TPWalk.ACTION || m.data2 != 1) return;   // pressed, not released
        ::TPWalk.Tell("toggle");
        ::TPWalk.Dbg("Run / walk key");
    }
}

::TPWalk.Log("Walk by Default v" + ::TPWalk.VERSION + " loaded");
