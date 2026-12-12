// ============================================================================
//  Quiet mission AI - TESTING ONLY, never packaged.
//  Once per load, every AI the mission placed (guards, servants, creatures) is
//  made blind, deaf and Neutral, so it can't notice, chase or fight Garrett
//  during a test. (The Bafford Quick Save has two guards in the street who
//  walk over and attack whenever a test lights Garrett or makes noise.)
//  AIs a test spawns afterwards, co-op avatars and Garrett are left alone.
//
//  Who decides (first match wins):
//    ::TP_QUIET = true / false          set by a harness (co-op run, route probe)
//    ::TP_DEV.quietGuards = true/false  dev tools setting
//    ::TP_DEV.quietGuards = null        auto: on, unless a dev test that borrows a
//                                       mission guard is switched on (NEEDS_GUARDS)
//    neither table present              on
// ============================================================================

::TPDevQuietAI <- {
    NEEDS_GUARDS = ["eyeGuardTest", "susProbe", "eyeSmokeTest", "bellThrow", "bellProbe", "coneTest"]

    function Log(m) { print("[DEV] quiet: " + m); }

    function Wanted()
    {
        local rt = getroottable();
        if ("TP_QUIET" in rt) return [::TP_QUIET, "TP_QUIET"];
        if ("TP_DEV" in rt) {
            local d = ::TP_DEV;
            if (("quietGuards" in d) && d.quietGuards != null) return [d.quietGuards, "quietGuards setting"];
            foreach (k in NEEDS_GUARDS) if ((k in d) && d[k] != null && d[k] != false) return [false, "auto: the " + k + " test uses mission guards"];
            return [true, "auto"];
        }
        return [true, "default"];
    }

    function Run()
    {
        local w = Wanted();
        if (!w[0]) { Log("off (" + w[1] + ")"); return; }
        local player = Object.Named("Player"), av = Object.Named("Avatar"), n = 0, errs = 0, first = "";
        for (local o = 1; o < 8192; o++) {
            if (!Object.Exists(o) || o == player || !Property.Possessed(o, "AI")) continue;
            if (av != 0 && Object.InheritsFrom(o, av)) continue;
            try { Property.SetLocal(o, "AI_Team", "", 1); } catch (e) { try { Property.SetLocal(o, "AI_Team", 1); } catch (e2) { errs++; } }
            try { Property.SetSimple(o, "AI_Vision", 0); Property.SetSimple(o, "AI_Hearing", 0); } catch (e) { errs++; }
            try { AI.ClearAlertness(o); } catch (e) {}
            n++;
        }
        Log(n + " mission AIs blind, deaf and Neutral (" + w[1] + ")" + (errs > 0 ? ", " + errs + " property errors" : "")
            + ". Keep them normal: TP_DEV.quietGuards = false");
    }
};

class TPDevQuiet extends SqRootScript
{
    function OnBeginScript()
    {
        if ("TPDevQuietArmed" in getroottable()) return;   // BeginScript can fire many times per load
        ::TPDevQuietArmed <- true;
        SetOneShotTimer("TPDevQuiet", 0.1);
    }
    function OnTimer()
    {
        if (message().name == "TPDevQuiet") ::TPDevQuietAI.Run();
    }
}
