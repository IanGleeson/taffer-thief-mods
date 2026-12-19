// ============================================================================
//  Doors Carry On  v0.1.0  (Taffer's Tweaks)
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A door that bumps into Garrett stops where it is (the game's "halted" state) and stays there until someone
//  uses it again. This script watches the doors: when one halts with Garrett in its way, it waits until he has
//  stepped clear, then sends the door on the way it was going. Opening doors always (setting doorResume), closing
//  ones only if doorResumeClose is on: a door that shuts behind you could give you away. A door that stopped
//  against something else (a guard, a body) is left alone.
//
//  Doors report only their state (0 closed, 1 open, 2 closing, 3 opening, 4 halted), so the script polls them
//  four times a second and works out which way a halted door was going from what it saw last.
//  In a co-op game the host's copy decides (on the others the doors are the host's): Taffer's Co-op carries the
//  door's movement to everyone.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPDoors <- {

    VERSION = "0.1.0"
    TAG     = "DoorsCarryOn"   // log prefix
    ENABLED = true
    DEBUG   = false

    EVERY   = 0.25      // seconds between looks at the doors
    REACH   = 1.0       // feet beyond the door's width that still count as "in its way"
    CLEAR   = 2.0       // feet beyond the door's width Garrett has to be before it moves again
    SETTLE  = 2         // looks in a row he has to be clear for

    player = 0
    doors  = null       // door object ids (found once per run of the scripts)
    seen   = null       // door -> the state it had at the last look
    watch  = null       // door -> { open = true/false, clear = n } or { skip = true }
    width  = null       // door -> its width (feet)

    // The Mods tab's settings (Taffer's Engine 1.8.0's TfEngine); the defaults without it
    function Setting(key, def)
    {
        try {
            local v = TfEngine.Setting("tftweaks." + key);
            if (v != null) return v == "1" || v == "true";
        } catch (e) { Quiet(e, __WHERE__); }
        return def;
    }

    function Find()
    {
        doors = []; seen = {}; watch = {}; width = {};
        for (local o = 1; o <= MAX_OBJ; o++)
            if (Object.Exists(o) && Object.InheritsFrom(o, "Door")) doors.append(o);
        Dbg(doors.len() + " doors");
    }

    function Width(d)
    {
        if (d in width) return width[d];
        local w = 4.0;
        try {
            local s = Property.Get(d, "PhysDims", "Size");
            if (s != null) w = (s.x > s.y ? s.x : s.y);
        } catch (e) { Quiet(e, __WHERE__); }
        if (w < 1.0) w = 4.0;
        width[d] <- w;
        return w;
    }

    // Garrett within (door width + extra) of the door's middle, about the same height
    function Near(d, p, extra)
    {
        local q = Object.Position(d), dx = p.x - q.x, dy = p.y - q.y, dz = p.z - q.z, r = Width(d) + extra;
        return dx * dx + dy * dy <= r * r && dz < 8.0 && dz > -8.0;
    }

    function Look()
    {
        if (doors == null) Find();
        local openOn = Setting("doorResume", true), closeOn = openOn && Setting("doorResumeClose", false);
        if (!openOn) { watch = {}; return; }
        local p = Object.Position(player);
        foreach (d in doors) {
            if (!Object.Exists(d)) continue;
            local proxy = false;
            try { proxy = Networking.IsProxy(d); } catch (e) { Quiet(e, __WHERE__); }
            if (proxy) continue;                                   // a co-op guest's copy: the host's decides
            local s = Door.GetDoorState(d), was = (d in seen) ? seen[d] : s;
            seen[d] <- s;
            if (s != 4) { if (d in watch) delete watch[d]; continue; }
            if (!(d in watch)) {
                if (was == 4) { watch[d] <- { skip = true }; continue; }   // halted before we looked
                local open = (was == 3 || was == 0);               // opening (or closed and stopped at once)
                if ((!open && !closeOn) || !Near(d, p, REACH)) { watch[d] <- { skip = true }; continue; }
                watch[d] <- { open = open, clear = 0 };
                Dbg("door " + d + " stopped " + (open ? "opening" : "closing") + " against Garrett");
                continue;
            }
            local w = watch[d];
            if ("skip" in w) continue;
            if (Near(d, p, CLEAR)) { w.clear = 0; continue; }
            if (++w.clear < SETTLE) continue;
            delete watch[d];
            if (w.open) { Door.OpenDoor(d); seen[d] = 3; } else { Door.CloseDoor(d); seen[d] = 2; }
            Dbg("door " + d + " carries on " + (w.open ? "opening" : "closing"));
        }
    }
};

//@include tp_common.nut
::TPDoors.setdelegate(::TPCommon);   // shared helpers (Log, Dbg, Quiet, MAX_OBJ...)

// Attached to Garrett by dbmods/tp_doorresume.dml (metaproperty TP_DoorResumeMP).
class TPDoorResumeCtl extends SqRootScript
{
    function OnBeginScript()
    {
        if (!::TPDoors.ENABLED) return;
        ::TPDoors.player = self;
        ::TPDoors.doors = null;            // a mission or saved game: find them again
        SetOneShotTimer("TPDoorsTick", ::TPDoors.EVERY, ::TPCommon.NewChain(this, "doorsChain"));
    }
    function OnTimer()
    {
        local m = message();
        if (m.name != "TPDoorsTick" || !::TPCommon.ChainOK(this, "doorsChain", m.data)) return;
        try { ::TPDoors.Look(); } catch (e) { ::TPDoors.Log("ERROR: " + e); }
        SetOneShotTimer("TPDoorsTick", ::TPDoors.EVERY, m.data);
    }
}

::TPDoors.Log("Doors Carry On v" + ::TPDoors.VERSION + " loaded");
