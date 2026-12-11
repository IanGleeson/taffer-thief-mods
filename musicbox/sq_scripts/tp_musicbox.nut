// ============================================================================
//  Music Boxes (Taffer's Thief Tweaks)
//    Parlour music boxes (TP_MusicBox, see dbmods/tp_musicbox.dml), placed in the
//    grand houses when a mission starts.
//    Use one: the lid opens, its tune plays once and winds down while the cylinder
//    turns, then the lid closes. Use it again while it plays: it stops and closes.
//    Boxes that are "already playing" stand open and loop their tune until stopped.
//    No effect on guards: the sounds carry no AI noise type.
//
//  SETTINGS: config/tp_musicbox.json in this mod. A file of the same name in the game's
//    Saved Games folder (Saved Games/Nightdive Studios/Thief Remastered) is laid over it:
//    "settings" and "tunes" key by key, the "boxes" list as a whole. Mistakes are
//    reported in darkscript.log ([MBOX]) and skipped.
//
//  Animation: the model's lid is JointPos "Joint 1" (0 closed .. 102 open, degrees),
//  the cylinder "Joint 2" (0..360); driven from here by a short timer while moving.
// ============================================================================

::TPMBox <- {
    debug = false
    MODEL = "tpmbox"            // obj/tpmbox.bin (tools/make_item_models.py): base at z=0, front +x
    NAME  = "Music Box"

    LID_OPEN  = 102.0           // degrees (the model's joint limit)
    LID_SPEED = 120.0           // degrees per second            (setting "lidSpeed")
    CYL_SPEED = 30.0            // degrees per second            (setting "cylinderSpeed")
    TICK      = 0.04            // animation step, seconds
    FAR       = 60.0            // ft: further than this from the camera, the box animates slowly
    START_AT  = 0.7             // the tune starts when the lid is this far open ("tuneStartsAt")

    TUNES = {}                  // id -> { file (snd/SFX/<file>_play / _loop), seconds (of _play) }
    FIRST_TUNE = null
    SPOTS = {}                  // map file -> [ { pos, heading, playing, tune } ]

    // ---- settings file (config/tp_musicbox.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        lidSpeed      = ["LID_SPEED", "num", 1, 2000]
        cylinderSpeed = ["CYL_SPEED", "num", 0, 2000]
        tuneStartsAt  = ["START_AT", "num", 0, 1]
        debug         = ["debug", "bool"]
    }

    function Log(msg) { if (debug) print("[MBOX] " + msg); }
    function Warn(msg) { print("[MBOX] " + msg); }

    function Num(t, k, d) { return (k in t && (typeof t[k] == "integer" || typeof t[k] == "float")) ? t[k].tofloat() : d; }

    // tunes and boxes from the settings file (lists: a copy in Saved Games replaces the mod's)
    function Apply(cfg)
    {
        if ("settings" in cfg) ::TPConfig.Apply("[MBOX]", this, SETTINGS, cfg.settings);
        TUNES = {}; FIRST_TUNE = null;
        if ("tunes" in cfg) foreach (id, t in cfg.tunes) {
            if (!("file" in t)) { Warn("tune \"" + id + "\" has no \"file\""); continue; }
            TUNES[id] <- { file = t.file, seconds = Num(t, "seconds", 30.0) };
            if (FIRST_TUNE == null) FIRST_TUNE = id;
        }
        SPOTS = {};
        local n = 0;
        if ("boxes" in cfg) foreach (i, b in cfg.boxes) {
            try {
                if ("enabled" in b && b.enabled == false) continue;
                local map = b.map.tolower();
                if (map.find(".mis") == null) map += ".mis";
                if (!(map in SPOTS)) SPOTS[map] <- [];
                local tune = ("tune" in b) ? b.tune : FIRST_TUNE;
                if (!(tune in TUNES)) Warn("box " + (i + 1) + ": unknown tune \"" + tune + "\"");
                SPOTS[map].append({ pos = vector(b.pos[0].tofloat(), b.pos[1].tofloat(), b.pos[2].tofloat()),
                                    heading = Num(b, "heading", 0.0), playing = ("playing" in b && b.playing == true),
                                    tune = tune });
                n++;
            } catch (e) { Warn("box " + (i + 1) + " in the settings is incomplete (" + e + ")"); }
        }
        Log("settings: " + n + " box(es), " + TUNES.len() + " tune(s)");
    }

    function Tune(id)               // null: the settings have no tunes at all
    {
        if (id != null && id in TUNES) return TUNES[id];
        return (FIRST_TUNE != null) ? TUNES[FIRST_TUNE] : null;
    }

    // Saved games restore archetype properties -> (re)apply the look on every load.
    function SetupArchetype()
    {
        local a = Object.Named("TP_MusicBox");
        if (a == 0) { print("[MBOX] TP_MusicBox archetype missing - dbmods/tp_musicbox.dml not loaded?"); return; }
        Property.SetSimple(a, "ModelName", MODEL);
        Property.SetSimple(a, "GameName", "@tpmb: \"" + NAME + "\"");
        try { Property.Set(a, "FrobInfo", "World Action", 2); } catch (e) { Log("FrobInfo: " + e); }   // 2 = Script
    }

    function LoopFlag()
    {
        try { return eSoundSpecial.kSoundLoop; } catch (e) { Log("no eSoundSpecial enum, using 1"); return 1; }
    }

    // ---- placement --------------------------------------------------------------------
    pending = {}                // obj -> { mode, tune } for its script to pick up when it starts
    lastHeading = 0.0

    function MapName()
    {
        try { local s = string(); Version.GetMap(s); return s.tostring().tolower(); } catch (e) { return ""; }
    }
    // The spots are for the original missions: a fan mission can use the same map names.
    function IsFanMission()
    {
        try { local s = string(); Version.GetCurrentFM(s); return s.tostring() != ""; } catch (e) {}
        return false;
    }

    // Free distance from p along a horizontal heading (degrees), up to maxd.
    function Free(p, hdg, maxd)
    {
        local r = hdg * PI / 180.0, hit = vector(p.x, p.y, p.z);
        local to = vector(p.x + cos(r) * maxd, p.y + sin(r) * maxd, p.z);
        try { if (Engine.PortalRaycast(p, to, hit)) return sqrt((hit.x - p.x) * (hit.x - p.x) + (hit.y - p.y) * (hit.y - p.y)); } catch (e) {}
        return maxd;
    }

    // A box on a surface at (x, y, z) (the surface's top), its long side along `hdg`; its
    // front faces whichever side is more open (so boxes on tables against a wall face the
    // room). mode: 0 silent, 2 playing, 3 open and silent (dev). Returns the box (0 = skipped).
    function Place(x, y, z, hdg, mode, tune = null, name = null)
    {
        local arch = Object.Named("TP_MusicBox");
        if (arch == 0) return 0;
        // sanity check: the spot must be inside the level (the spots come from the missions
        // the game ships; a different version of a mission could have moved things)
        local eye = vector(x, y, z + 1.2), hit = vector();
        local inside = false;
        try { inside = Engine.PortalRaycast(eye, vector(x, y, z - 40.0), hit); } catch (e) {}
        if (!inside) { Warn("box at " + x + ", " + y + ", " + z + " is outside the level - skipped"); return 0; }
        if (Free(eye, hdg + 180, 12.0) > Free(eye, hdg, 12.0)) hdg += 180;
        lastHeading = hdg;
        local o = Object.BeginCreate(arch);
        if (name != null) Object.SetName(o, name);
        Object.Teleport(o, vector(x, y, z + 0.005), vector(0, 0, hdg));
        pending[o.tointeger()] <- { mode = mode, tune = tune };
        Object.EndCreate(o);
        Log("placed [" + o + "] at " + x + ", " + y + ", " + z + " facing " + hdg + " mode " + mode + " tune " + tune);
        return o;
    }

    function PlaceMission()
    {
        local map = MapName();
        if (!(map in SPOTS) || IsFanMission()) return 0;
        local n = 0;
        foreach (i, s in SPOTS[map])
            if (Place(s.pos.x, s.pos.y, s.pos.z, s.heading, s.playing ? 2 : 0, s.tune, "TPMusicBox" + i) != 0) n++;
        return n;
    }

    // ---- co-op (Taffer's Co-op) ---------------------------------------------------------------
    // A box is wound or stopped on the copy of whoever used it. That copy sends the box's name (the
    // same on both copies), the time and the new state; the other copy's box does the same. Repeats
    // and anything older than the last change heard for that box are dropped.
    lastSeq = {}                // box name -> the sender's time of the last change applied
    function NetSet(script, d)
    {
        local p = split(d + "", " ");
        if (p.len() < 3) return;
        local name = p[0], seq = p[1].tointeger();
        if ((name in lastSeq) && seq <= lastSeq[name]) return;
        lastSeq[name] <- seq;
        local o = Object.Named(name), a = Object.Named("TP_MusicBox");
        if (o != 0 && a != 0 && Object.InheritsFrom(o, a)) script.SendMessage(o, "TPMBoxNetSet", p[2].tointeger());
    }
};

//@include tp_config.nut
//@include tp_net.nut
{
    local cfg = ::TPConfig.Load("[MBOX]", ::TPConfig.Root(), "tp_musicbox.json");
    ::TPMBox.Apply(cfg);
}
::TPMBox.SetupArchetype();


class TPMusicBox extends SqRootScript
{
    // data: state 0 silent / 1 playing once (wound by the player) / 2 looping (was already playing)
    //       / 3 standing open, silent (dev tour)
    //       sounding 1 once the tune has been started for this state
    //       lid, cyl: joint angles; gen: animation timer generation
    function Get(k, d) { return IsDataSet(k) ? GetData(k) : d; }
    function State() { return Get("state", 0); }

    function OnBeginScript()
    {
        ::TPMBox.SetupArchetype();           // a loaded save restored the archetype's old look
        SetOneShotTimer("TPMBoxInit", 0.05);   // just placed? (Place() registers it after this runs)
        local s = State();
        ::TPMBox.Log("BeginScript " + self + " state " + s);
        // After loading a save: a looping box starts its loop again (sounds aren't saved);
        // a box that was playing once has run down -> it closes.
        SetData("sounding", 0);
        if (s == 1) SetData("state", 0);
        Animate();
    }

    function OnFrobWorldEnd()
    {
        if (State() != 0) Stop(); else Wind(1);
        // co-op: the other player's copy of this box does the same
        local name = Object.GetName(self);
        if (::TPNet.On() && name != null && name != "") ::TPNet.SendEvent(this, "TPMBoxSet", name + " " + Engine.SimTime() + " " + State());
    }
    // co-op: the other player used this box on their copy (0 stopped, 1 playing)
    function OnTPMBoxNetSet()
    {
        local st = message().data;
        if (st == 0 && State() != 0) Stop();
        else if (st == 1 && State() == 0) Wind(1);
    }

    // Sent by whoever places the box, for boxes that are already playing when you arrive.
    function OnTPMBoxPlay() { Wind(1); }    // (dev test: wind it without aiming at it)

    function Wind(kind)
    {
        SetData("state", kind);
        SetData("sounding", 0);
        ::TPMBox.Log((kind == 2 ? "autoplay " : "wind ") + self);
        Animate();
    }

    function Stop()
    {
        SetData("state", 0);
        SetData("sounding", 0);
        local ok = Sound.Halt(self);
        ::TPMBox.Log("stop " + self + " -> " + ok);
        Animate();
    }

    // ---- the tune. A sound started in the same frame the box was created doesn't play
    //      (PlayAtObject returns false) -> retry every 0.5 s, up to 10 times.
    function Start(kind)
    {
        local t = ::TPMBox.Tune(Get("tune", null));
        if (t == null) { ::TPMBox.Warn("no tunes in the settings: the box stays silent"); SetData("state", 0); Animate(); return; }
        local ok = (kind == 2) ? Sound.PlayAtObject(self, t.file + "_loop", self, ::TPMBox.LoopFlag())
                               : Sound.PlayAtObject(self, t.file + "_play", self);
        ::TPMBox.Log((kind == 2 ? "loop " : "play ") + t.file + " on " + self + " -> " + ok);
        local tries = Get("tries", 0);
        if (ok) {
            ClearData("tries");
            if (kind == 1) {
                // back-up for SoundDone: after the tune's length the box runs down
                local g = Get("endgen", 0) + 1;
                SetData("endgen", g);
                SetOneShotTimer("TPMBoxEnd", t.seconds + 0.5, g);
            }
            return;
        }
        if (tries >= 10) { ClearData("tries"); SetData("state", 0); Animate(); return; }
        SetData("tries", tries + 1);
        SetOneShotTimer("TPMBoxRetry", 0.5, kind);
    }

    function OnSoundDone()
    {
        ::TPMBox.Log("SoundDone " + self + " '" + message().name + "'");
        if (State() == 1) { SetData("state", 0); SetData("sounding", 0); Animate(); }
    }

    // ---- animation: lid toward open (playing) or closed (silent); cylinder turns while playing
    function Animate()
    {
        local g = Get("gen", 0) + 1;         // a new chain of ticks replaces any older one
        SetData("gen", g);                   // (timers survive saved games; BeginScript restarts)
        Tick(g);
    }

    function Joints(lid, cyl)
    {
        if (!Property.Possessed(self, "JointPos")) Property.Add(self, "JointPos");
        Property.Set(self, "JointPos", "Joint 1", lid);
        Property.Set(self, "JointPos", "Joint 2", cyl);
    }

    function Tick(g)
    {
        local T = ::TPMBox;
        local s = State();
        local lid = Get("lid", 0.0), cyl = Get("cyl", 0.0);
        local target = (s != 0) ? T.LID_OPEN : 0.0;
        // Out of sight range (and the lid not moving): tick 12 times less often and leave the
        // joints alone; the cylinder still turns at the same speed, and catches up on the way back.
        local far = false;
        if (lid == target) {
            try {
                local c = Camera.GetPosition(), b = Object.Position(self);
                local dx = b.x - c.x, dy = b.y - c.y, dz = b.z - c.z;
                far = dx * dx + dy * dy + dz * dz > T.FAR * T.FAR;
            } catch (e) {}
        }
        local dt = far ? T.TICK * 12 : T.TICK;
        local step = T.LID_SPEED * dt;
        if (lid < target) lid = (lid + step > target) ? target : lid + step;
        else if (lid > target) lid = (lid - step < target) ? target : lid - step;
        if ((s == 1 || s == 2) && Get("sounding", 0) == 0 && lid >= T.LID_OPEN * T.START_AT) {
            SetData("sounding", 1);
            Start(s);
        }
        if (s != 0 && Get("sounding", 0) == 1 && lid >= T.LID_OPEN * T.START_AT) {
            cyl += T.CYL_SPEED * dt;
            if (cyl >= 360.0) cyl -= 360.0;
        }
        SetData("lid", lid);
        SetData("cyl", cyl);
        if (!far) Joints(lid, cyl);
        if (s != 0 || lid != target) SetOneShotTimer("TPMBoxTick", dt, g);
    }

    function OnTimer()
    {
        local m = message();
        if (m.name == "TPMBoxSet") { ::TPNet.Send(m.name, m.data); return; }   // co-op repeat
        if (m.name == "TPMBoxInit") {
            local id = self.tointeger();
            if (id in ::TPMBox.pending) {
                local p = delete ::TPMBox.pending[id];
                if (p.tune != null) SetData("tune", p.tune);
                if (p.mode != 0) {
                    SetData("lid", ::TPMBox.LID_OPEN);
                    Wind(p.mode);            // 2 = playing; 3 = (dev) open and silent
                }
            }
        } else if (m.name == "TPMBoxTick") {
            if (m.data == Get("gen", 0)) Tick(m.data);
        } else if (m.name == "TPMBoxRetry") {
            if (State() == m.data) Start(m.data);
        } else if (m.name == "TPMBoxEnd") {
            if (State() == 1 && Get("endgen", 0) == m.data) {
                ::TPMBox.Log("tune over " + self);
                SetData("state", 0); SetData("sounding", 0); Animate();
            }
        }
    }
}


// On every avatar (tp_musicbox.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPMBoxNet extends SqRootScript
{
    function OnTPMBoxSet() { try { ::TPMBox.NetSet(this, message().data); } catch (e) { ::TPMBox.Warn("co-op: " + e); } }
}


// Controller on the player: puts this mission's boxes in place once, when the mission starts.
class TPMBoxCtl extends SqRootScript
{
    function OnBeginScript()
    {
        ::TPMBox.lastSeq = {};               // (a loaded game restarts the other player's clock too)
        if (!("TPMBoxCtlArmed" in getroottable())) { ::TPMBoxCtlArmed <- true; SetOneShotTimer("TPMBoxPlace", 0.5); }
    }

    function OnTimer()
    {
        if (message().name != "TPMBoxPlace") return;
        if (Quest.Exists("tp_mbox_placed")) return;          // (mission quest data: saved, reset on restart)
        Quest.Set("tp_mbox_placed", 1, eQuestDataType.kQuestDataMission);
        local n = ::TPMBox.PlaceMission();
        ::TPMBox.Log("placed " + n + " box(es) in " + ::TPMBox.MapName());
    }
}
