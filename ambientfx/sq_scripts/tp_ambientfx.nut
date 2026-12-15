// ============================================================================
//  Smoke and Mist  v1.0.3   (part of Taffer's Visuals)
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Torches and braziers trail a thin column of smoke, with a few sparks
//  rising out of the flame, and a low mist hangs over the water.
//
//  How:
//   - Smoke and sparks are particle effects attached to every torch and
//     brazier at the flame's vhot 3, the way the missions attach their own
//     flames, so they go out and light again with the flame. They're made on
//     the first load of a mission and kept in the saved game; a change in
//     the settings rebuilds or removes them on the next load.
//     If the Remastered Graphics already turn the torches' smoke into rising
//     embers, our sparks are left out.
//   - The mist is placed: tp_ambientfx_water.nut (make_water_mist.py) lists
//     points over the water of every original mission, found in the
//     missions' own geometry. They're made once per mission and kept in the
//     saved game; a change in the settings rebuilds or removes them on the
//     next load.
//  None of it is light: particles don't change how well you're hidden.
//  Fan missions are never touched.
//
//  Files: bitmap/TPvsmoke.png, TPvmist.png, TPvember.png (make_fx_textures.py).
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPAmbient <- {

    VERSION = "1.0.3"
    TAG     = "SmokeAndMist"
    ENABLED = true

    SETTINGS = {
        enabled       = ["ENABLED", "bool"]
        torchSmoke    = ["TORCH_SMOKE", "bool"]
        sparks        = ["SPARKS", "bool"]
        mist          = ["MIST", "bool"]
        mistMissions  = ["MIST_CFG", "table"]
        smokeStrength = ["SMOKE_STRENGTH", "num", 0.1, 3.0]
        mistStrength  = ["MIST_STRENGTH", "num", 0.1, 3.0]
        debug         = ["DEBUG", "bool"]
    }

    TORCH_SMOKE = true
    SPARKS = true
    MIST = true
    MIST_CFG = {}              // mission -> "all", "outdoors" or false
    SMOKE_STRENGTH = 1.0
    MIST_STRENGTH = 1.0
    DEBUG = false

    ORIGINAL_MAPS = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17]
    FIRES = ["Torch", "Brazier"]          // archetypes that get smoke and sparks (their flames sit at vhot 3)
    FLAME_VHOT = 3
    SMOKE = "TP_TorchSmoke"
    SPARK = "TP_TorchSparks"
    MIST_ARCH = "TP_WaterMist"

    mistFor = {}               // campaign position -> "all" / "outdoors"
    busy = false

    function IsFanMission()
    {
        try { local s = string(); Version.GetCurrentFM(s); return s.tostring() != ""; } catch (e) { ::TPAmbient.Quiet(e, __WHERE__); }
        return false;
    }
    function Ours() { return ORIGINAL_MAPS.find(MapNum()) != null && !IsFanMission(); }

    function SetP(o, prop, field, val)
    {
        if (!Property.Possessed(o, prop)) Property.Add(o, prop);
        Property.SetLocal(o, prop, field, val);
    }
    function SFloat(v) { return (65534 * v).tointeger(); }   // the engine's "sfloat" fields

    // A particle effect set up from scratch (the way ThiefEE builds its effects).
    // look: bitmap, blend, lit, box [min, max], vel [min, max], life [min, max],
    //       count, size, grow, alpha, fade, birth, gravity
    function Configure(o, look)
    {
        SetP(o, "ModelName", "", "fx_particle");
        SetP(o, "RenderType", "", look.lit ? 0 : 2);           // 2 = unlit
        SetP(o, "BlendMode", "", look.blend);
        SetP(o, "PGLaunchInfo", "Launch Type", 0);              // bounding box
        SetP(o, "PGLaunchInfo", "Box Min", look.box[0]);
        SetP(o, "PGLaunchInfo", "Box Max", look.box[1]);
        SetP(o, "PGLaunchInfo", "Velocity Min", look.vel[0]);
        SetP(o, "PGLaunchInfo", "Velocity Max", look.vel[1]);
        SetP(o, "PGLaunchInfo", "Min time", look.life[0]);
        SetP(o, "PGLaunchInfo", "Max time", look.life[1]);
        SetP(o, "PGLaunchInfo", "Loc unrotated?", true);       // world axes: smoke rises whichever way a torch faces
        SetP(o, "PGLaunchInfo", "Vel unrotated?", true);
        local pg = {
            "Active" : true,
            "Particle Render Type" : 6,                         // bitmap disk
            "Particle Animation" : 1,                           // launched continually
            "Particle Group Motion" : 3,                        // particles stay where they were launched
            "Group-scale velocity" : 0.0,
            "always simulate (slow)" : false,
            "always simulate group" : false,
            "particles start launched" : true,
            "alpha subpixel particles" : false,
            "skip subpixel particles" : true,
            "ignore attachment refs" : false,
            "force matching unrefs" : false,
            "bitmap name" : look.bitmap,
            // 0x01 use lighting, 0x02 fade in at birth
            "bm-disk flags" : ((look.lit ? 0x01 : 0) | 0x02),
            "size of particle" : look.size,
            "bm-disk grow speed" : look.grow,
            "alpha" : look.alpha,
            "color (palettized)" : 213,                         // white: don't tint the texture
            "number of particles" : look.count,
            "launch period" : 1000,
            "particle fade time" : SFloat(look.fade),
            "bm-disk birth time" : SFloat(look.birth),
            "gravity vector" : look.gravity
        };
        foreach (k, v in pg) {
            try { SetP(o, "ParticleGroup", k, v); }
            catch (e) { Log("ERROR setting effect field '" + k + "': " + e); }
        }
    }
    function Clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }

    // Smoke and mist are drawn unlit: lit by the level they vanish in all but the brightest
    // places (tested). Their strength is in the alpha, kept low.
    function SmokeLook()
    {
        local s = SMOKE_STRENGTH;
        return { bitmap = "TPvsmoke", blend = 0, lit = false,
                 box = [vector(-0.06, -0.06, 0.35), vector(0.06, 0.06, 0.55)],
                 vel = [vector(-0.1, -0.1, 0.8), vector(0.1, 0.1, 1.2)],
                 life = [3.0, 4.2], count = Clamp((16 * s).tointeger(), 4, 60), size = 0.35, grow = 0.55,
                 alpha = Clamp((100 * s).tointeger(), 10, 255), fade = 1.8, birth = 0.6, gravity = vector(0, 0, 0.1) };
    }
    function SparkLook()
    {
        return { bitmap = "TPvember", blend = 5, lit = false,
                 box = [vector(-0.08, -0.08, 0.0), vector(0.08, 0.08, 0.2)],
                 vel = [vector(-0.35, -0.35, 1.4), vector(0.35, 0.35, 2.4)],
                 life = [0.8, 1.6], count = 4, size = 0.05, grow = 0.0,
                 alpha = 255, fade = 0.5, birth = 0.1, gravity = vector(0, 0, -0.6) };
    }
    // Each emitter's box is as wide as the grid of points (10 ft; wider in the Maw, which has
    // far more water: TPAmbWaterSpacing).
    function MistLook()
    {
        local s = MIST_STRENGTH, num = MapNum(), h = 5.0;
        if (("TPAmbWaterSpacing" in getroottable()) && (num in ::TPAmbWaterSpacing)) h = ::TPAmbWaterSpacing[num] / 2.0;
        return { bitmap = "TPvmist", blend = 0, lit = false,
                 box = [vector(-h, -h, 0.3), vector(h, h, 1.0)],
                 vel = [vector(-0.25, -0.25, 0.0), vector(0.25, 0.25, 0.06)],
                 life = [7.0, 10.0], count = 10, size = 4.0, grow = 0.12,
                 alpha = Clamp((22 * s).tointeger(), 4, 255), fade = 3.0, birth = 2.5, gravity = vector(0, 0, 0) };
    }

    // Do the Remastered Graphics (ThiefEE) already turn torch smoke into embers?
    function EmbersAlready()
    {
        local a = Object.Named("TorchFlameSmoke");
        if (a == 0) return false;
        try { return Property.Get(a, "ParticleGroup", "bitmap name").tostring().tolower().find("ember") != null; }
        catch (e) { return false; }
    }

    // ---- Smoke and sparks on the torches and braziers -----------------------------------------
    // Each fire gets its own effect objects, attached at the flame's vhot like the missions' own
    // flames, so the torch's Extinguishable script turns them off and on with the flame. (A link
    // between the archetypes does nothing for torches already in the mission - tested.)
    function Remove(archName)
    {
        local arch = Object.Named(archName), n = 0;
        if (arch == 0) return 0;
        for (local o = 1; o <= MAX_OBJ; o++)
            if (Object.Exists(o) && Object.InheritsFrom(o, arch)) { Object.Destroy(o); n++; }
        return n;
    }

    // Is the fire burning? Read from one of the flames the mission attached to it (null: no flame).
    function Burning(fire, kind)
    {
        foreach (l in Link.GetAll(kind, 0, fire)) {
            local fx = sLink(l).source;
            if (Object.InheritsFrom(fx, Object.Named(SMOKE)) || Object.InheritsFrom(fx, Object.Named(SPARK))) continue;
            try { return Property.Get(fx, "ParticleGroup", "Active") ? true : false; } catch (e) { ::TPAmbient.Quiet(e, __WHERE__); }
        }
        return null;
    }

    function AddTo(ctl, fire, archName, burning, kind)
    {
        local fx = Object.Create(Object.Named(archName));
        if (fx == 0) return false;
        Object.Teleport(fx, Object.Position(fire), vector(0, 0, 0));
        local l = Link.Create(kind, fx, fire);
        LinkTools.LinkSetData(l, "Type", 1);                    // at a vhot
        LinkTools.LinkSetData(l, "vhot #", FLAME_VHOT);
        if (!burning) ctl.PostMessage(fx, "TurnOff");             // as the torch's own script does to its flames
        return true;
    }

    // ctl: the controller script (its data, kept in saved games, says what is made).
    function ApplyFires(ctl)
    {
        local smoke = ENABLED && TORCH_SMOKE && Ours();
        local sparks = ENABLED && SPARKS && Ours() && (!EmbersAlready() || Dev("ambSparks"));
        if (smoke) Configure(Object.Named(SMOKE), SmokeLook());       // the look is on the archetype,
        if (sparks) Configure(Object.Named(SPARK), SparkLook());      // so setting changes apply at once
        local sig = (smoke ? "smoke" : "") + (sparks ? "+sparks" : "");
        local had = ctl.IsDataSet("fireSig") ? ctl.GetData("fireSig") : "";
        if (sig == had) { Dbg("fires: " + (sig == "" ? "nothing added" : sig + " as before")); return; }
        ctl.SetData("fireSig", sig);
        if (had != "") Dbg("fires: removed " + Remove(SMOKE) + " smoke, " + Remove(SPARK) + " sparks");
        if (sig != "") {
            local kind = LinkTools.LinkKindNamed("ParticleAttachement"), arches = [], n = 0, unlit = 0;
            foreach (name in FIRES) { local a = Object.Named(name); if (a != 0) arches.append(a); }
            for (local o = 1; o <= MAX_OBJ; o++) {
                if (!Object.Exists(o)) continue;
                local fire = false;
                foreach (a in arches) if (Object.InheritsFrom(o, a)) { fire = true; break; }
                if (!fire) continue;
                local burning = Burning(o, kind);
                if (burning == null) continue;                          // no flame of its own: leave it
                if (smoke) AddTo(ctl, o, SMOKE, burning, kind);
                if (sparks) AddTo(ctl, o, SPARK, burning, kind);
                n++;
                if (!burning) unlit++;
            }
            Dbg("fires: " + sig + " added to " + n + " torches and braziers (" + unlit + " out)");
        }
    }

    // ---- Mist over water ------------------------------------------------------------------
    function MistPoints()
    {
        if (!ENABLED || !MIST || !Ours()) return null;
        local pos = MissionPos();
        if (!(pos in mistFor)) return null;
        local num = MapNum();
        if (!("TPAmbWater" in getroottable()) || !(num in ::TPAmbWater)) return null;
        local out = [], outdoorsOnly = mistFor[pos] == "outdoors";
        foreach (p in ::TPAmbWater[num]) if (!outdoorsOnly || p[3] == 1) out.append(p);
        return out;
    }

    // ctl: the controller script (its data, kept in saved games, says what mist is made).
    function ApplyMist(ctl)
    {
        local pts = MistPoints();
        local sig = pts ? (MapNum() + ":" + pts.len()) : "";
        local had = ctl.IsDataSet("mistSig") ? ctl.GetData("mistSig") : "";
        local arch = Object.Named(MIST_ARCH);
        if (pts && arch != 0) Configure(arch, MistLook());              // look: archetype, so changes apply at once
        if (sig == had) { Dbg("mist: " + (pts ? pts.len() + " emitters" : "none")); return; }
        ctl.SetData("mistSig", sig);
        if (had != "") Dbg("mist: removed " + Remove(MIST_ARCH) + " emitters");
        if (pts && arch != 0) {
            foreach (p in pts) {
                local o = Object.Create(arch);
                if (o == 0) { Log("ERROR (mist): couldn't create an emitter - stopped"); break; }
                Object.Teleport(o, vector(p[0], p[1], p[2]), vector(0, 0, 0));
            }
            Dbg("mist: made " + pts.len() + " emitters");
        }
    }
}

//@include tp_config.nut
//@include tp_common.nut
::TPAmbient.setdelegate(::TPCommon);
{
    local cfg = ::TPConfig.Load("[" + ::TPAmbient.TAG + "]", ::TPConfig.Root(), "tp_ambientfx.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPAmbient.TAG + "]", ::TPAmbient, ::TPAmbient.SETTINGS, cfg.settings);
    local T = ::TPAmbient;
    T.mistFor = {};
    foreach (m, how in T.MIST_CFG) {
        if (m.len() && m[0] == '_') continue;
        local pos = ::TPConfig.Mission(m);
        if (pos <= 0) { T.Log("settings: mistMissions: \"" + m + "\" isn't a mission of the campaign - ignored"); continue; }
        if (how == false) continue;
        if (how != "all" && how != "outdoors") { T.Log("settings: mistMissions: \"" + m + "\" needs \"all\", \"outdoors\" or false - ignored"); continue; }
        T.mistFor[pos] <- how;
    }
    T.Log("Smoke and Mist v" + T.VERSION + " loaded");
    if (!T.ENABLED) T.Log("switched off in the settings file");
}

// On the player (tp_ambientfx.dml, metaproperty TP_AmbientFXMP): every mission and saved-game load.
class TPAmbientFXCtl extends SqRootScript
{
    // Creating the effect objects starts their scripts, and that can call this again before it
    // has finished: the guard keeps it to one pass.
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        local T = ::TPAmbient;
        if (T.busy) return;
        T.busy = true;
        try { T.ApplyFires(this); } catch (e) { T.Log("ERROR (smoke): " + e); }
        try { T.ApplyMist(this); } catch (e) { T.Log("ERROR (mist): " + e); }
        T.busy = false;
    }
}
