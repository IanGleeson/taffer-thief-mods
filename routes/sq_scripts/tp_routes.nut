// ============================================================================
//  Climbing Routes  v1.1.1  - settings
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  The routes themselves are part of the rebuilt missions. This script only applies the two
//  switches in tp_routes.json:
//    floorShortcuts  the floor-level crawlspaces behind sliding grates. Off: the grates stay shut,
//                    locked and can't be highlighted. Applied every time a mission or saved game
//                    is loaded, so it can be changed at any point.
//    bonusLoot       the extra gold and tools in the route caches. Off: they're removed when a
//                    mission starts (the route's own loot stays). A mission already started with
//                    them keeps them.
//  The objects are found by name: TPR_floor_<route>_<A|B> (grates), TPR_bonus_<mission>_<route>_<n>.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPRoutes <- {

    VERSION = "1.1.1"
    TAG     = "ClimbingRoutes"
    DEBUG   = false

    FLOOR = true             // floor-level crawlspaces usable
    BONUS = true             // cache bonus gold + tools

    SETTINGS = {
        floorShortcuts = ["FLOOR", "bool"]
        bonusLoot      = ["BONUS", "bool"]
        debug          = ["DEBUG", "bool"]
    }

    QV_BONUS = "tp_routes_bonus"     // mission: bonus switch applied at the start

    function Named(prefix)
    {
        local out = [];
        for (local o = 1; o <= MAX_OBJ; o++) {
            if (!Object.Exists(o)) continue;
            local n = Object.GetName(o);
            if (n != null && n.len() >= prefix.len() && n.slice(0, prefix.len()) == prefix) out.append(o);
        }
        return out;
    }

    function ApplyPanels()
    {
        local ps = Named("TPR_floor_"), n = 0;
        foreach (o in ps) {
            if (FLOOR) {
                // back to the door's own settings (a sliding grate you can open)
                if (Property.Possessed(o, "Locked")) Property.Remove(o, "Locked");
                if (Property.Possessed(o, "FrobInfo")) Property.Remove(o, "FrobInfo");
            } else {
                // shut, locked and not even highlighted
                try { Door.CloseDoor(o); } catch (e) { ::TPRoutes.Quiet(e, __WHERE__); }
                Property.SetSimple(o, "Locked", true);
                Property.Set(o, "FrobInfo", "World Action", 0);
            }
            n++;
        }
        if (n) Dbg((FLOOR ? "floor crawlspaces open: " : "floor crawlspaces shut: ") + n + " grates");
    }

    function ApplyBonus()
    {
        if (Q(QV_BONUS) == 1) return;
        SetMission(QV_BONUS, 1);
        if (BONUS) return;
        local bs = Named("TPR_bonus_");
        foreach (o in bs) Object.Destroy(o);
        Log("bonus loot switched off: removed " + bs.len() + " items");
    }

    function Run()
    {
        ApplyPanels();
        ApplyBonus();
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // The host's settings count: its copy runs the grates (doors belong to the host, and a client's
    // frob goes there) and its saved game, which the client loads, decides the bonus loot. The client
    // changes nothing on its own: a change to a host-owned object there would go to the host's copy.
    // The host sends floorShortcuts every 5 s; the client shows its grates that way, on its copy only.
    netFloor = null          // the host's floorShortcuts as last applied here (client)
    function NetFloor(v)
    {
        if (!::TPNet.Client() || v == netFloor) return;
        netFloor = v;
        local n = 0;
        foreach (o in Named("TPR_floor_")) {
            local wa = 0;
            if (v) try { wa = Property.Get(Object.Archetype(o), "FrobInfo", "World Action"); wa = (wa == null) ? 0 : wa.tointeger(); } catch (e) { wa = 0; }
            try { Property.SetLocal(o, "Locked", "", !v); } catch (e) { try { Property.SetLocal(o, "Locked", !v); } catch (e2) { ::TPRoutes.Quiet(e2, __WHERE__); } }
            try { Property.SetLocal(o, "FrobInfo", "World Action", wa); } catch (e) { ::TPRoutes.Quiet(e, __WHERE__); }
            n++;
        }
        Log("co-op: floor crawlspaces " + (v ? "open" : "shut") + " as the host has them (" + n + " grates)");
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPRoutes.setdelegate(::TPCommon);
{
    local cfg = ::TPConfig.Load("[" + ::TPRoutes.TAG + "]", ::TPConfig.Root(), "tp_routes.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPRoutes.TAG + "]", ::TPRoutes, ::TPRoutes.SETTINGS, cfg.settings);
}

// On the player (tp_routes.dml): runs when a mission starts and whenever a saved game is loaded.
class TPRoutesCtl extends SqRootScript
{
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        if (::TPNet.On()) {      // co-op: the host applies and sends its settings, the client waits for them
            ::TPRoutes.netFloor = null;
            local chain = (IsDataSet("routesChain") ? GetData("routesChain") : 0) + 1;
            SetData("routesChain", chain);
            SetOneShotTimer("TPRoutesNet", 0.05, chain);
            return;
        }
        try { ::TPRoutes.Run(); } catch (e) { ::TPRoutes.Log("ERROR: " + e); }
    }
    function OnTimer()
    {
        if (message().name != "TPRoutesNet" || message().data != GetData("routesChain")) return;
        if (::TPNet.Host()) {
            if (!IsDataSet("routesRan") || GetData("routesRan") != message().data) {
                SetData("routesRan", message().data);
                try { ::TPRoutes.Run(); } catch (e) { ::TPRoutes.Log("ERROR: " + e); }
            }
            ::TPNet.Send("TPRoutesFloor", ::TPRoutes.FLOOR ? "1" : "0");
        }
        SetOneShotTimer("TPRoutesNet", 5.0, message().data);
    }
}

// On every avatar (tp_routes.dml puts it on the "Avatar" archetype): in a co-op game the host's
// messages arrive at its avatar on the client's copy.
class TPRoutesNet extends SqRootScript
{
    function OnTPRoutesFloor() { try { ::TPRoutes.NetFloor((message().data + "") == "1"); } catch (e) { ::TPRoutes.Log("ERROR (co-op): " + e); } }
}

::TPRoutes.Log("Climbing Routes v" + ::TPRoutes.VERSION + " loaded" + (::TPRoutes.FLOOR ? "" : " (floor crawlspaces off)") + (::TPRoutes.BONUS ? "" : " (bonus loot off)"));
