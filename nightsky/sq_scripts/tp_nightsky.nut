// ============================================================================
//  Night Skies  v1.0.3   (part of Taffer's Visuals)
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Gives the original missions that have open sky a night sky of their own: a
//  dark gradient, a moon (its phase and place differ from mission to mission),
//  a cloud layer drifting across, and stars. The skies are named in the
//  settings file ("skies"), each listing only what differs from the base night
//  below, and "missions" says which sky each mission gets.
//
//  A sky can also change while the mission is played ("change": its colours
//  move towards others over a set number of minutes of mission time, so clouds
//  gather or clear, the moon dims, a glow on the horizon grows or fades) and can
//  have lightning ("lightning": now and then the sky and clouds flash, and
//  distant thunder follows a few seconds later). Only colours can change during
//  a mission: the engine reads the moon's place, sizes and the clouds' opacity
//  once, when it first draws the sky (tested: switching the sky off and on
//  again doesn't make it read them again).
//
//  How: the engine still has Thief 2's "new sky" renderer (gradient dome, moon,
//  cloud deck, stars), driven by the mission's SKYOBJVAR, CELOBJVAR1,
//  CLOUDOBJVAR and STAROBJVAR blocks. None of the original missions use it, so
//  they show the painted sky. Engine.SetTagBlock writes those blocks while the
//  mission runs and the sky changes at once, so this runs on every mission or
//  saved-game load and follows the settings file each time. With the setting
//  off, or in a mission not on the list, the new sky is switched off again
//  (as the original missions ship). Fan missions are never touched.
//  The sky lights nothing in the level itself, so none of this changes how
//  well you're hidden. The thunder is played by file name, which guards don't
//  hear.
//
//  Files: fam/skyhw/tpsky_*.png and stars.bin (make_sky_textures.py),
//  snd/SFX/tpsky_thunder1-3.ogg (make_thunder_sound.py).
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPSky <- {

    VERSION = "1.0.3"
    TAG     = "NightSkies"   // log prefix
    ENABLED = true

    // ---- settings file (config/tp_nightsky.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled   = ["ENABLED", "bool"]
        missions  = ["MISSIONS_CFG", "table"]
        skies     = ["SKIES", "table"]
        moon      = ["MOON", "bool"]
        clouds    = ["CLOUDS", "bool"]
        stars     = ["STARS", "bool"]
        lightning = ["LIGHTNING", "bool"]
        change    = ["CHANGE", "bool"]
        debug     = ["DEBUG", "bool"]
    }

    MISSIONS_CFG = {}          // mission name or position -> sky name (false: the mission's own)
    SKIES  = {}                // sky name -> { "BLOCK": { "Field": value }, "moon", "change", "lightning" }
    MOON   = true
    CLOUDS = true
    STARS  = true
    LIGHTNING = true           // false: no lightning in any sky
    CHANGE = true              // false: skies stay as they start
    DEBUG  = false

    CHANGE_STEP = 4.0          // seconds of mission time between steps of a sky's change

    // Map numbers of the original campaign (positions 1-16 and the blooper reel).
    ORIGINAL_MAPS = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]

    // The base night sky. Colours are [red, green, blue] (0-1), written to the engine as text.
    // Angles in degrees; latitude 90 is straight up.
    SKY = {
        SKYOBJVAR = {
            ["Enable New Sky"] = 1,
            ["Enable Fog"] = 0,
            ["Atmosphere radius"] = 55000.0,
            ["Earth Radius"] = 50000.0,
            ["# of latitude points"] = 8,
            ["# of longitude points"] = 32,
            ["Horizon dip angle"] = 120.0,
            ["Pole color"] = [0.004, 0.006, 0.016],
            ["70 degree color"] = [0.010, 0.015, 0.035],
            ["45 degree color"] = [0.020, 0.030, 0.065],
            ["Horizon color"] = [0.050, 0.060, 0.095],
            ["Horizon dip color"] = [0.010, 0.010, 0.016],
            ["Glow color"] = [0.10, 0.11, 0.14],
            ["Glow latitude"] = 38.0,
            ["Glow longitude"] = -20.0,
            ["Glow angle"] = 28.0,
            ["Glow scale"] = 0.5,
            ["Glow method"] = 0,
            ["Clip latitude"] = -1.0
        }
        CELOBJVAR1 = {
            ["Enable Celestial object"] = 1,
            ["Enable Fog"] = 0,
            ["Is Alpha Texture"] = 1,
            ["Texture"] = "tpsky_moon.png",
            ["Alpha"] = 0.95,
            ["Celestial Offset"] = 0.0,
            ["Angular Size"] = 8.0,
            ["Latitude"] = 38.0,
            ["Longitude"] = -20.0,
            ["Rotation"] = 0.0,
            ["Color"] = [0.85, 0.85, 0.80]
        }
        CLOUDOBJVAR = {
            ["Enable Cloud Deck"] = 1,
            ["Enable Fog"] = 0,
            ["Alpha Texture"] = 1,
            ["Texture"] = "tpsky_clouds.png",
            ["Alpha"] = 0.8,
            ["Height"] = 250.0,
            ["Tile size"] = 600.0,
            ["Tiles per side"] = 6,
            ["# subtiles"] = 2,
            ["Wind velocity"] = [2, 5, 0],
            ["Overall color"] = [0.070, 0.075, 0.095],
            ["East color"] = [0.110, 0.120, 0.150],
            ["East color method"] = 0,
            ["East scale"] = 1.0,
            ["West color"] = [0.085, 0.090, 0.115],
            ["West color method"] = 0,
            ["West scale"] = 2.0,
            ["East/West rotation"] = 0.0,
            ["Glow color"] = [0.40, 0.40, 0.42],
            ["Glow color method"] = 0,
            ["Glow scale"] = 1.0,
            ["Glow latitude"] = 38.0,
            ["Glow longitude"] = -20.0,
            ["Glow angle"] = 12.0,
            ["Glow tiles"] = 3
        }
        STAROBJVAR = {
            ["Enable Stars"] = 1,
            ["Enable Fog"] = 0,
            ["Star Density"] = 1.0,
            ["Star Offset"] = 500.0,
            ["Max Sky Intensity"] = 0.7
        }
    }
    // "moon": [latitude, longitude] in a sky moves the moon and both glows. (Not in its "change":
    // only colours can change once the sky is drawn.)
    MOON_FIELDS = [["CELOBJVAR1", "Latitude", "Longitude"], ["SKYOBJVAR", "Glow latitude", "Glow longitude"],
                   ["CLOUDOBJVAR", "Glow latitude", "Glow longitude"]]
    // Lit up by a lightning flash: the sky's gradient and the clouds.
    FLASH_FIELDS = [["SKYOBJVAR", "Pole color"], ["SKYOBJVAR", "70 degree color"], ["SKYOBJVAR", "45 degree color"],
                    ["SKYOBJVAR", "Horizon color"], ["CLOUDOBJVAR", "Overall color"], ["CLOUDOBJVAR", "East color"],
                    ["CLOUDOBJVAR", "West color"]]
    // The switches written when the night sky is off (how the original missions ship).
    OFF = [["SKYOBJVAR", "Enable New Sky"], ["CELOBJVAR1", "Enable Celestial object"],
           ["CLOUDOBJVAR", "Enable Cloud Deck"], ["STAROBJVAR", "Enable Stars"]]
    NOT_BLOCKS = ["moon", "change", "lightning", "minutes"]   // other keys of a sky or its change

    skyFor = {}                // campaign position -> sky name, from MISSIONS_CFG
    start = null               // this mission's sky at the start: { BLOCK = { Field = value } }
    target = null              // its change: { minutes, values = { BLOCK = { Field = value } } } or null
    bolt = null                // its lightning: { lo, hi, flash, thunder } or null
    shown = {}                 // what was last written, { BLOCK = { Field = value } }

    function IsFanMission()
    {
        try { local s = string(); Version.GetCurrentFM(s); return s.tostring() != ""; } catch (e) { ::TPSky.Quiet(e, __WHERE__); }
        return false;
    }

    // A value as the engine wants it: [r, g, b] -> "r, g, b", true/false -> 1/0.
    function Engined(v)
    {
        if (typeof v == "bool") return v ? 1 : 0;
        if (typeof v != "array") return v;
        local s = "";
        foreach (i, c in v) s += (i ? ", " : "") + c;
        return s;
    }

    function Write(block, field, value)
    {
        local r = null;
        try { r = Engine.SetTagBlock(block, field, Engined(value)); } catch (e) { r = e; }
        if (r != 0) Log(block + " \"" + field + "\" = " + Engined(value) + " was refused (" + r + ")");
        return r == 0;
    }
    function Set(block, field, value)
    {
        if (!Write(block, field, value)) return false;
        if (!(block in shown)) shown[block] <- {};
        shown[block][field] <- value;
        return true;
    }

    // Lays a sky's settings ({ "BLOCK": {...}, "moon": [lat, long] }) over values (a table of blocks).
    // moon: false for a change (the moon is placed only when the sky is first drawn).
    function Lay(values, sky, what, moon = true)
    {
        foreach (block, fields in sky) {
            if (block.len() && block[0] == '_') continue;              // a note
            if (block == "moon") {
                if (!moon) { Log("settings: " + what + ": the moon can't move during a mission, only colours can change - \"moon\" ignored"); continue; }
                if (typeof fields != "array" || fields.len() != 2) { Log("settings: " + what + " \"moon\" needs [latitude, longitude] - ignored"); continue; }
                foreach (m in MOON_FIELDS) {
                    if (!(m[0] in values)) values[m[0]] <- {};
                    values[m[0]][m[1]] <- fields[0];
                    values[m[0]][m[2]] <- fields[1];
                }
                continue;
            }
            if (NOT_BLOCKS.find(block) != null) continue;
            if (typeof fields != "table") { Log("settings: " + what + " \"" + block + "\" needs { \"Field\": value } - ignored"); continue; }
            if (!(block in values)) values[block] <- {};
            foreach (field, v in fields) values[block][field] <- v;
        }
        return values;
    }

    function Copy(t)
    {
        local out = {};
        foreach (b, f in t) out[b] <- clone f;
        return out;
    }

    // The sky name for this mission, false for its own sky, null if it isn't ours to touch.
    function Wanted()
    {
        local num = MapNum();
        if (ORIGINAL_MAPS.find(num) == null || IsFanMission()) return null;
        if (!ENABLED) return false;
        local pos = MissionPos();
        return (pos in skyFor) ? skyFor[pos] : false;
    }

    // Called on every mission and saved-game load.
    function Apply()
    {
        start = null; target = null; bolt = null; shown = {};
        local want = Wanted();
        if (want == null) { Dbg("not an original mission - sky left as it is"); return; }
        if (want == false) {
            foreach (f in OFF) Set(f[0], f[1], 0);
            Dbg(MapName() + ": original sky");
            return;
        }
        local sky = SKIES[want], what = "skies \"" + want + "\"";
        start = Lay(Copy(SKY), sky, what);
        if (!MOON)   start.CELOBJVAR1["Enable Celestial object"] <- 0;
        if (!CLOUDS) start.CLOUDOBJVAR["Enable Cloud Deck"] <- 0;
        if (!STARS)  start.STAROBJVAR["Enable Stars"] <- 0;

        if (CHANGE && "change" in sky) {
            local c = sky.change;
            local mins = (typeof c == "table" && "minutes" in c) ? c.minutes : 0;
            if ((typeof mins != "integer" && typeof mins != "float") || mins <= 0)
                Log("settings: " + what + " \"change\" needs \"minutes\" (more than 0) - ignored");
            else {
                local to = Lay({}, c, what + " change", false);
                foreach (block, fields in to) {                        // only colours change once the sky is drawn
                    local drop = [];
                    foreach (field, v in fields)
                        if (!(block in start) || !(field in start[block]) || !Blendable(start[block][field], v)) drop.append(field);
                    foreach (field in drop) {
                        Log("settings: " + what + " change: \"" + field + "\" isn't a colour, and only colours can change during a mission - ignored");
                        delete fields[field];
                    }
                }
                target = { minutes = mins.tofloat(), values = to };
            }
        }
        if (LIGHTNING && "lightning" in sky) {
            local l = sky.lightning;
            local every = (typeof l == "table" && "seconds" in l) ? l.seconds : [40, 120];
            local flash = (typeof l == "table" && "flash" in l) ? l.flash : [0.5, 0.55, 0.6];
            if (typeof every != "array" || every.len() != 2 || !IsNum(every[0]) || !IsNum(every[1]) || every[0] <= 0 || every[1] < every[0])
                Log("settings: " + what + " lightning \"seconds\" needs [shortest, longest] - ignored");
            else if (typeof flash != "array" || flash.len() != 3 || !IsNum(flash[0]) || !IsNum(flash[1]) || !IsNum(flash[2]))
                Log("settings: " + what + " lightning \"flash\" needs [red, green, blue] (numbers) - ignored");
            else bolt = { lo = every[0].tofloat(), hi = every[1].tofloat(), flash = flash,
                          thunder = !(typeof l == "table" && "thunder" in l) || l.thunder };
        }

        local n = 0, bad = 0;
        foreach (block, fields in Now())
            foreach (field, v in fields) { if (Set(block, field, v)) n++; else bad++; }
        Dbg(MapName() + ": sky \"" + want + "\" (" + n + " values set" + (bad ? ", " + bad + " refused" : "")
            + (target ? ", changing over " + target.minutes + " min, now " + format("%.0f", Progress() * 100) + "%" : "")
            + (bolt ? ", lightning every " + bolt.lo + "-" + bolt.hi + " s" : "") + ")");
    }

    // ---- Change over the mission ----------------------------------------------------------
    function IsNum(x) { return typeof x == "integer" || typeof x == "float"; }
    function Blendable(a, b)
    {
        if (typeof a != "array" || typeof b != "array" || a.len() != b.len()) return false;
        foreach (i, x in a) if (!IsNum(x) || !IsNum(b[i])) return false;
        return true;
    }
    function Blend(a, b, p)
    {
        local out = [];
        foreach (i, x in a) out.append(x + (b[i] - x) * p);
        return out;
    }
    function Progress()
    {
        if (!target) return 0.0;
        local p = Engine.SimTime() / (target.minutes * 60000.0);
        return p < 0 ? 0.0 : (p > 1 ? 1.0 : p);
    }
    // The sky's values at this moment of the mission.
    function Now()
    {
        local out = Copy(start);
        if (!target) return out;
        local p = Progress();
        foreach (block, fields in target.values)
            foreach (field, v in fields) out[block][field] <- Blend(start[block][field], v, p);
        return out;
    }
    // One step of the change: writes only the values it moves. Returns false once it's done.
    function Step()
    {
        if (!target) return false;
        local now = Now();
        foreach (block, fields in target.values)
            foreach (field, v in fields) Set(block, field, now[block][field]);
        return Progress() < 1.0;
    }

    // ---- Lightning ---------------------------------------------------------------------------
    function Rand(lo, hi) { return lo + (hi - lo) * Data.RandFlt0to1(); }
    // The gradient and clouds lit towards the flash colour by strength (0-1); 0 puts them back.
    function Flash(strength)
    {
        if (!bolt) return;
        foreach (f in FLASH_FIELDS) {
            if (!(f[0] in shown) || !(f[1] in shown[f[0]])) continue;
            local was = shown[f[0]][f[1]];
            if (strength <= 0) { Write(f[0], f[1], was); continue; }
            if (!Blendable(was, bolt.flash)) continue;                 // not an [r, g, b] colour
            local lit = [];
            foreach (i, c in was) lit.append(c + (bolt.flash[i] - c) * strength);
            Write(f[0], f[1], lit);
        }
    }
}

//@include tp_config.nut
//@include tp_common.nut
::TPSky.setdelegate(::TPCommon);   // shared helpers (Log, Dbg, MapNum, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPSky.TAG + "]", ::TPConfig.Root(), "tp_nightsky.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPSky.TAG + "]", ::TPSky, ::TPSky.SETTINGS, cfg.settings);
    local T = ::TPSky;
    T.skyFor = {};
    foreach (m, sky in T.MISSIONS_CFG) {
        if (m.len() && m[0] == '_') continue;
        local pos = ::TPConfig.Mission(m);
        if (pos <= 0) { T.Log("settings: missions: \"" + m + "\" isn't a mission of the campaign - ignored"); continue; }
        if (sky == false) continue;                                  // its own sky
        if (typeof sky != "string" || !(sky in T.SKIES) || typeof T.SKIES[sky] != "table") {
            T.Log("settings: missions: \"" + m + "\" asks for sky " + sky + ", which isn't in \"skies\" - it keeps its own");
            continue;
        }
        T.skyFor[pos] <- sky;
    }
    T.Log("Night Skies v" + T.VERSION + " loaded");
    if (!T.ENABLED) T.Log("switched off in the settings file");
}

// On the player (set by tp_nightsky.dml via metaproperty TP_NightSkyMP): every mission and
// saved-game load sets the sky before the first frame is drawn, then runs its change and
// lightning. Timer data = generation * 100 + step: a saved game keeps its timers, but the
// chains start afresh on every load, so timers from before the load are ignored.
class TPNightSkyCtl extends SqRootScript
{
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        local T = ::TPSky;
        local gen = (IsDataSet("skyGen") ? GetData("skyGen") : 0) + 1;
        SetData("skyGen", gen);
        try { T.Apply(); } catch (e) { T.Log("ERROR: " + e); return; }
        if (T.target && T.Progress() < 1.0) SetOneShotTimer("TPSkyChange", T.CHANGE_STEP, gen * 100);
        if (T.bolt) SetOneShotTimer("TPSkyBolt", T.Rand(T.bolt.lo, T.bolt.hi), gen * 100);
    }

    function OnTimer()
    {
        local m = message(), T = ::TPSky;
        if (m.name.find("TPSky") != 0) return;
        local gen = m.data / 100, step = m.data % 100;
        if (gen != GetData("skyGen")) return;                      // from before a load
        try {
            if (m.name == "TPSkyChange") {
                if (T.Step()) SetOneShotTimer("TPSkyChange", T.CHANGE_STEP, gen * 100);
                else T.Dbg("sky change done");
            } else if (m.name == "TPSkyBolt") {
                if (!T.bolt) return;
                SetOneShotTimer("TPSkyFlash", 0.01, gen * 100 + 1);
                if (T.bolt.thunder) SetOneShotTimer("TPSkyThunder", T.Rand(1.0, 4.0), gen * 100);
                SetOneShotTimer("TPSkyBolt", T.Rand(T.bolt.lo, T.bolt.hi), gen * 100);
                T.Dbg("lightning");
            } else if (m.name == "TPSkyFlash") {
                // 1 bright, 2 back, then sometimes 3 a weaker flicker and 4 back
                T.Flash(step == 1 ? 1.0 : (step == 3 ? 0.6 : 0));
                if (step == 1) SetOneShotTimer("TPSkyFlash", 0.08, gen * 100 + 2);
                else if (step == 2 && Data.RandInt(0, 1) == 1) SetOneShotTimer("TPSkyFlash", 0.12, gen * 100 + 3);
                else if (step == 3) SetOneShotTimer("TPSkyFlash", 0.06, gen * 100 + 4);
            } else if (m.name == "TPSkyThunder") {
                local snd = "tpsky_thunder" + Data.RandInt(1, 3), ok = false;
                try { ok = Sound.PlayAmbient(self, snd); } catch (e) { T.Dbg("thunder: " + e); }
                T.Dbg("thunder " + snd + " -> " + ok);
            }
        } catch (e) { T.Log("ERROR: " + e); }
    }
}
