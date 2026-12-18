// ============================================================================
//  ThiefPurse dev tools - TESTING ONLY, never packaged.
//    unlockAll      : every package stocks its items in every shop, tiers ignored
//    debug          : verbose logging in every package
//    autowinSeconds : >0 = complete all goals and end the mission N s after start
//    bonusGold      : extra starting gold in every shop
//    smokeLookCycle : (optional) each smoke bomb throw uses the next test look
//  Test items stocked (see zz_tp_devtools.dml):
//    4x Rope Arrow @ 10g
// ============================================================================

::TP_DEV <- {
    // mission AIs blind, deaf and Neutral from load (tp_devquiet.nut): null = auto (on unless a test
    // that borrows a mission guard is on), true / false = force
    quietGuards    = null
    unlockAll      = true
    findsTest      = false   // Found in the Levels: always the most finds
    findsLoose     = false   // Found in the Levels: every find lies beside loose loot (while any is left)
    findsVisit     = false   // 4 s after a mission start, stand 5 ft from the first find left lying (screenshot)
    storeDump      = false   // log the shop's objects in link order (link id, object id, archetype, shown name)
    // finds loose test: 3 s after load, lay every findable tool on the floor ahead (as finds are
    // laid), log what they do, pick them all up at 8 s
    findsLooseTest = false
    findsLooseKeep = false   // loose test: leave them lying (hands-on test), no pick-up
    // flare wall test: 3 s after load, fire a Flare Arrow at the wall in the most open direction
    // and log it every 0.05 s for 2 s (does a stone hit delete it?)
    flareWall      = false
    // finds frob test: 3 s after load, lay a found Vine Arrow and stand 2 ft from it looking down
    // (the harness then presses the use key), and log at 8 s whether Garrett picked it up
    findsFrob      = false
    // glass eye smoke test: drop an eye 7 ft in front of the nearest guard inside a fresh smoke
    // cloud, and log for 25 s whether he spots it (the cloud lasts 10 s)
    eyeSmokeTest   = false
    // HUD row test: 3 s after load use the Invisibility, Slow-Fall, Grave Dust and Blessed Oil items
    // one after another; log the shared icon row and every icon's layer every 0.5 s
    hudRow         = false
    oilProbe       = false   // Blessed Oil checks (tp_devoil.nut): undead spawned ahead and struck, coat/creature/burst/player hits logged
    srcProbe       = false   // stimulus sources (tp_devsrc.nut): arSrcDesc field names at load; KO gas changed at run time vs a spawned servant
    goodsProbe     = false   // Shop Goods behaviour (tp_devgoods.nut): strengths, scripts, gas reach, speed/holy timing, mine box; needs a test tp_shop.json
    hinderProbe    = false   // AI slowing (tp_devhinder.nut): a borrowed guard sent along open floor; AI_MoveSpeed, AI.Stun/UnStun, AI.Freeze tried, position logged
    debug          = true
    autowinSeconds = 0     // was 15 (off while testing the wheel)
    autowinMaps    = ["miss1.mis"]   // only these missions auto-win (empty = all)
    // items handed to Garrett on every load if he hasn't got one (items wheel testing)
    giveItems      = []   // e.g. ["Key1", "FireKey", "Scroll", "Apple"] to test the items wheel
    bonusGold      = 5000
    giveLoot       = 0      // >0: this much gold added to Garrett's loot in play (fence's cut test)
    gearDump       = false   // log each mission's start-point contents (starting-gear survey)
    carryTest      = false   // carried-items shop test: items + labelled purse in the start point
    // model check: N s after each load, float these archetypes in front of the camera, turning
    showcase       = []    // e.g. ["TP_SleepDart", "TP_SmokeBomb"]
    showcaseIllum  = 0.0   // SelfIllum on the showcase copies (0 = natural lighting)
    // music box test: 2 s after the first load of a mission, put two boxes on the floor in front
    // of the player - A silent (use it to play), B already playing
    musicTest      = false
    // music box spot tour: on mission start, open boxes at every candidate spot of this map
    // (tp_devtools_mbspots.nut), then teleport the player in front of each in turn (5 s each)
    mboxTour       = false
    oggTest        = false
    mboxCheck      = false   // 2.5 s after a mission start: measure the surface under every music box, then show each (camera) 4 s
    mboxOnly       = []      // mboxCheck: only these boxes (e.g. ["TPMusicBox0"]; empty = all)
    mboxViews      = [[35.0, 3.2, 1.6, 25.0]]   // mboxCheck camera per box: [degrees off the box's front, distance ft, height ft, pitch down]
    mboxLabel      = true    // mboxCheck: the "Box n/m" text on screen (false for pictures)
    mboxStep       = 4.0     // mboxCheck: seconds per view
    mboxAway       = false   // Bafford: beside box 0, away at box 1, back; then wind box 0 and do it again (audio meter test)
    fadeSweep      = []      // distance sweep variants (audio meter test), e.g. ["S:tpmb_tone", "C:tpmbt_v0@2.0"] - see TPDevSweep
    soundProbe     = false   // 3 s after load: tune / vanilla sounds played several ways, 2 s each (audio meter test)
    // flare probe: 3 s after load, a lit flare 5 ft ahead for 10 s (light, sparks, sound), visibility logged
    flareTest      = false
    // flare arrow test: 3 s after load spawn this creature 14 ft ahead ("" = none), then shoot a
    // Flare Arrow at it (or at the floor ahead if none)
    flareShot      = null
    // listening cone test: 3 s after load, stand 1.8 ft from the wall ahead facing it, a guard 12 ft
    // beyond it, the cone selected (then hold the item key)
    coneTest       = false
    // glass eye test: throw an eye at 3 s, use Look at 6 s, (harness walks at ~9.5 s), Look again at
    // 12 s and 14 s, pick the eye up at 15.5 s - logging the camera and the Look token
    eyeTest        = false
    // picture: 3 s after load, a lit Merchant 7 ft ahead facing the camera (null = off)
    portrait       = null
    portraitDist   = 7.0
    portraitLight  = 140
    shotArch       = "TP_MarkDart"   // what the shot test fires
    shotFaceAway   = true            // the target faces away from the player
    shotTurnAt     = 5               // report step at which the player turns round (off-screen pointer test; 0 = never)
    // decoy bell hearing probe: for each sound variant, spawn this AI 20 ft ahead facing away,
    // play the sound 12 ft to its side, log its alert level and distance for 8 s (null = off)
    bellProbe      = null
    // decoy bell throw test: 3 s after load, find the longest open line, put this AI 15 ft beside
    // the far end of it (facing away), throw a bell along it and log the roll and the AI (null = off)
    bellThrow      = null
    throwInPath    = 0        // bell throw test: the guard stands this far down the throw line (0 = beside the far end)
    // camera probe (glass eye research): attach the view to a marker 15 ft ahead - static at 3 s,
    // dynamic at 7 s, back at 13.5 s - logging camera/player state (false = off)
    camProbe       = false
    camControl     = false    // true = no attach: just log camera/player each step (input control run)
    giveBells      = 3
    // variants thrown one after another, each at a fresh guard
    throwVariants  = [{ name = "thrown, FULL: ring + lure", full = true }]   // also: blind; gdist = N: a real mission guard N ft ahead, facing away (Garrett turned to open floor first; bellThrow just switches the test on)
    throwDelay     = 3.0    // seconds after load before the test starts
    throwFace      = true    // turn the player to face the throw (for screenshots)
    bellVariants   = [["noisemaker", "halt0"], ["noisemaker", "halt1"], ["noisemaker", "halt1all"]]
    // slow-fall probe: 3 s after load, lift the player and drop him once per variant, logging
    // gravity, fall speed and hit points (variant = [label, gravity, max fall speed ft/s (0 = no cap), lift ft])
    fallProbe      = false
    // slow-fall potion test: 3 s after load give 2 potions and drink one, then drop from 40 ft (logged)
    slowTest       = false
    // rope probe: fire rope arrows at a wall ahead with different CanAttach flags on stone/tile/metal,
    // count the ropes that deploy (variant = [label, flags, clear after s (0 = keep till next)])
    ropeProbe      = false
    // glass eye guard test: drop an eye 7 ft in front of the nearest awake guard, watch him take it,
    // then look from his belt and stand behind him (screenshots)
    eyeGuardTest   = false
    // suspicious-object probe: drop an eye with SuspObj (min light per variant) in front of the nearest
    // guard (our own spotting off), and watch for AISuspiciousLink from anyone to it
    susProbe       = false
    susVariants    = [0.05, 0.2, 0.5]
    fpsProbe       = false   // frames per second in the log every second; 8 s: all mist emitters and 20 torches brought into view
    ambTour        = false   // Smoke and Mist: 3 s the nearest torch is brought 4 ft in front, 11 s the nearest mist 9 ft, 15 s the torch is doused
    eyeSubs        = true    // eye test: subtitles on for the test (off again at step 20)
    eyeGuardDrunk  = false   // true: pick the nearest drunk (who must NOT notice it)
    eyeGuardBelt   = false   // pick a guard who already has something on his belt; then knock him out, then kill him
    ropeVariants   = [["flags 0 (search)", 0, 0, "RopeArrow"], ["VINE ARROW", -1, 0, "TP_VineArrow"], ["plain rope after", -1, 0, "RopeArrow"]]   // flags -1 = leave alone
    fallVariants   = [["normal 16", 1.0, 0, 16.0], ["normal 20", 1.0, 0, 20.0], ["grav 0.25 / 40", 0.25, 0, 40.0], ["cap 8 / 40", 1.0, 8.0, 40.0], ["grav 0.5 / 40", 0.5, 0, 40.0], ["normal 25", 1.0, 0, 25.0], ["normal 30", 1.0, 0, 30.0], ["normal 40", 1.0, 0, 40.0]]
    giveFlares     = 0      // flare arrows handed to the player on load (0 = none)
    flareLit       = 150     // SelfLit brightness
    flareRad       = 20.0    // SelfLitRad radius   // play snd/SFX/tpmb_oggtest.ogg at the player 3 s after load, log the result
    // smokeLookCycle = [["TP_SmokePuff", "label"], ...]  // optional: cycle test looks per throw
    // smokeLookNext  = 0
};

::TPDev <- {
    sndObj = 0
    function Log(msg) { print("[DEV] " + msg); }

    function FindStore()
    {
        local s = Object.Named("Store");
        if (s > 0 && Property.Possessed(s, "ItemStore")) return s;
        return 0;
    }

    function PutIn(o, c)
    {
        try { Container.Add(o, c, 0, 0); } catch (e) { Link.Create(LinkTools.LinkKindNamed("Contains"), c, o); }
    }

    function MapName()
    {
        try { local s = string(); Version.GetMap(s); return s.tostring().tolower(); } catch (e) { return ""; }
    }

    function Report()
    {
        local g = Object.Named("Garrett");
        foreach (mp in ["TP_PurseMP", "TP_MarketMP", "TP_DartsMP", "TP_RopesMP", "TP_SmokeMP", "TP_DevMP"]) {
            local m = Object.Named(mp);
            local has = (m != 0) ? Object.HasMetaProperty(g, m) : false;
            Log("metaprop " + mp + ": " + ((m == 0) ? "MISSING (DML not loaded?)" : (has ? "on Garrett" : "NOT on Garrett")));
        }
        foreach (a in ["TP_SleepDart", "TP_SleepDartB", "TP_SmokeBomb",
                       "TP_SmokePuff", "TP_LongerRopes"])
            Log("archetype " + a + " = " + Object.Named(a));
    }

    // ---- model showcase: archetypes floating 3 ft in front of the camera, slowly turning
    show = null
    function Showcase(spawn)
    {
        if (spawn) {
            show = { objs = [], ang = 0.0, cp = Camera.GetPosition(), h = Camera.GetFacing().z };
            foreach (i, a in ::TP_DEV.showcase) {
                local old = Object.Named("TPDevShow" + i);
                if (old != 0) Object.Destroy(old);
                local arch = Object.Named(a);
                if (arch == 0) { Log("showcase: no archetype " + a); continue; }
                local o = Object.Create(arch);
                Object.SetName(o, "TPDevShow" + i);
                if (::TP_DEV.showcaseIllum > 0) Property.SetSimple(o, "SelfIllum", ::TP_DEV.showcaseIllum);
                try { Property.Set(o, "PhysType", "Remove on Sleep", false); } catch (e) {}   // projectiles vanish at rest
                show.objs.append(o);
            }
            Log("showcase: " + show.objs.len() + " object(s)");
        }
        if (show == null) return false;
        show.ang += 3.0;
        local h = show.h * PI / 180.0, n = show.objs.len();
        foreach (i, o in show.objs) {
            if (!Object.Exists(o)) continue;
            local side = (i - (n - 1) / 2.0) * 1.6;
            local p = vector(show.cp.x + cos(h) * 3.2 - sin(h) * side, show.cp.y + sin(h) * 3.2 + cos(h) * side, show.cp.z - 0.3);
            Object.Teleport(o, p, vector(0, 0, show.h + 90 + show.ang));
            try { Physics.ControlCurrentPosition(o); Physics.ControlCurrentRotation(o); } catch (e) {}
        }
        return true;
    }

    // ---- music box test
    function MusicTest()
    {
        if (Object.Named("TPDevMBoxA") != 0) { Log("music test boxes already placed"); return 0; }
        local arch = Object.Named("TP_MusicBox");
        if (arch == 0) { Log("music test: no TP_MusicBox archetype"); return 0; }
        local playing = [];
        local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0;
        foreach (i, side in [-1.2, 1.2]) {
            local x = cp.x + cos(r) * 7.0 - sin(r) * side, y = cp.y + sin(r) * 7.0 + cos(r) * side;
            local hit = vector();
            local floor = cp.z - 5.0;
            try { if (Engine.PortalRaycast(vector(x, y, cp.z), vector(x, y, cp.z - 12.0), hit)) floor = hit.z; } catch (e) {}
            local o = Object.BeginCreate(arch);
            Object.SetName(o, i == 0 ? "TPDevMBoxA" : "TPDevMBoxB");
            Object.Teleport(o, vector(x, y, floor), vector(0, 0, h + 180));
            Object.EndCreate(o);
            Log("music test: placed " + Object.GetName(o) + " [" + o + "] floor " + floor);
            playing.append(o);
        }
        // does PlayAtObject report a missing sample? (tells us whether "true" means "found")
        try { Log("music test: missing sample -> " + Sound.PlayAtObject(Object.Named("Garrett"), "tpmbox_nosuch", Object.Named("Garrett"))); } catch (e) { Log("music test: missing sample threw " + e); }
        return playing;
    }

    // ---- music box placement check
    mbc = null
    function Under(x, y, z, box)        // [kind, z, object] of what's under a point (ObjRaycast, 1 ft above to 3 ft below)
    {
        local hit = vector(), ho = object(), r = -1;
        try { r = Engine.ObjRaycast(vector(x, y, z + 1.0), vector(x, y, z - 3.0), hit, ho, 0, 0, box, Object.Named("Player")); } catch (e) { return [-1, 0.0, 0]; }
        return [r, hit.z, ho];
    }
    function MBoxCheck(k, ctl)
    {
        if (k == 0) {
            local a = Object.Named("TP_MusicBox"), all = [];
            for (local i = 1; i <= 20; i++) {
                local q = Object.Named("TPMusicBox" + (i - 1));
                if (q != 0 && (::TP_DEV.mboxOnly.len() == 0 || ::TP_DEV.mboxOnly.find("TPMusicBox" + (i - 1)) != null)) all.append(q);
            }
            local cnt = 0;
            try { for (local i = 1; i < 8192; i++) if (Object.Exists(i) && Object.InheritsFrom(i, a)) cnt++; } catch (e) { Log("mbox check count: " + e); }
            Log("mbox check: " + cnt + " TP_MusicBox objects in all");
            Log("mbox check: " + all.len() + " music box(es) in " + MapName());
            try { ::TPMBox.debug = true; } catch (e) {}
            mbc = { boxes = [], i = 0, m = 0 };
            foreach (o in all) {
                local P = Object.Position(o), h = Object.Facing(o).z, r = h * PI / 180.0, c = cos(r), sn = sin(r);
                local u = Under(P.x, P.y, P.z, o), corners = "";
                foreach (d in [[0.4, 0.8], [0.4, -0.8], [-0.4, 0.8], [-0.4, -0.8]]) {
                    local q = Under(P.x + d[0] * c - d[1] * sn, P.y + d[0] * sn + d[1] * c, P.z, o);
                    corners += format(" %.2f", q[0] < 0 ? 99.0 : P.z - q[1]);
                }
                local an = "-";
                try { if (u[2] != 0) an = Object.GetName(Object.Archetype(u[2])); } catch (e) { an = "? " + e; }
                Log(format("mbox check: %s [%s] at (%.2f %.2f %.3f) hdg %.0f: under r %s z %.3f gap %.3f obj %s %s; corner gaps%s",
                    Object.GetName(o) + "", o + "", P.x, P.y, P.z, h, u[0] + "", u[1], P.z - u[1], u[2] + "", an + "", corners));
                foreach (v in ::TP_DEV.mboxViews) mbc.boxes.append([o, v]);
            }
            local m = Object.BeginCreate(Object.Named("Marker"));
            Object.EndCreate(m);
            mbc.m = m;
            return mbc.boxes.len() > 0;
        }
        if (mbc.i >= mbc.boxes.len()) { try { Camera.CameraReturn(mbc.m); } catch (e) {} Log("mbox check: done"); return false; }
        local o = mbc.boxes[mbc.i][0], v = mbc.boxes[mbc.i][1], P = Object.Position(o), h = Object.Facing(o).z;
        local vh = h + v[0], r = vh * PI / 180.0, d = v[1];      // in front (+x), to the side, above
        local eye = vector(P.x + cos(r) * d, P.y + sin(r) * d, P.z + v[2]);
        Object.Teleport(mbc.m, eye, vector(0, v[3], vh + 180.0));
        local pl = Object.Named("Player"), fh = vector(), fz = P.z - 3.0;
        try { if (Engine.PortalRaycast(eye, vector(eye.x, eye.y, eye.z - 20.0), fh)) fz = fh.z; } catch (e) {}
        if (mbc.i == 0) { local cp = Object.Position(pl), f2 = vector(); mbc.off <- 3.0; try { if (Engine.PortalRaycast(cp, vector(cp.x, cp.y, cp.z - 12.0), f2)) mbc.off = cp.z - f2.z; } catch (e) {} }
        Object.Teleport(pl, vector(eye.x, eye.y, fz + mbc.off), vector(0, 0, vh + 180.0));
        try { Camera.StaticAttach(mbc.m); } catch (e) { Log("cam: " + e); }
        local label = "Box " + (mbc.i + 1) + "/" + mbc.boxes.len() + " " + Object.GetName(o) + format(" view [%.0f %.1f %.1f %.0f]", v[0], v[1], v[2], v[3]);
        if (::TP_DEV.mboxLabel) try { DarkUI.TextMessage(label, 0, 3800); } catch (e) {}
        Log("mbox check view " + label);
        if (("mboxWind" in ::TP_DEV) && ::TP_DEV.mboxWind) ctl.SendMessage(o, "TPMBoxPlay");
        mbc.i++;
        return true;
    }

    // ---- music box spot tour
    tour = null
    function TourStart(player)
    {
        local map = MapName();
        if (!("TPDevMBoxSpots" in getroottable()) || !(map in ::TPDevMBoxSpots)) { Log("tour: no spots for " + map); return false; }
        local cp = Camera.GetPosition(), hit = vector(), floor = cp.z - 5.0;
        try { if (Engine.PortalRaycast(cp, vector(cp.x, cp.y, cp.z - 12.0), hit)) floor = hit.z; } catch (e) {}
        tour = { i = 0, boxes = [], off = Object.Position(player).z - floor };
        ::TPMBox.MIN_SPACING = 0.0;           // the tour shows every candidate, however close
        foreach (k, s in ::TPDevMBoxSpots[map]) {
            local o = ::TPMBox.Place(s[0], s[1], s[2], s[3], 3, null, "TPDevTour" + k);
            if (o != 0) tour.boxes.append([o, ::TPMBox.lastHeading, s[4], s]);
            else Log("tour: skipped " + s[4]);
        }
        Log("tour: " + tour.boxes.len() + " spots in " + map + ", player offset " + tour.off);
        return true;
    }

    function TourNext(player)
    {
        if (tour == null || tour.i >= tour.boxes.len()) { Log("tour: done"); return false; }
        local b = tour.boxes[tour.i];
        local P = Object.Position(b[0]), h = b[1], r = h * PI / 180.0;
        local eye = vector(P.x, P.y, P.z + 1.2);
        local d = ::TPMBox.Free(eye, h, 6.5) - 1.3;
        if (d < 2.0) d = 2.0;
        local vx = P.x + cos(r) * d, vy = P.y + sin(r) * d;
        local hit = vector(), fz = P.z - 3.0;
        try { if (Engine.PortalRaycast(vector(vx, vy, P.z + 1.0), vector(vx, vy, P.z - 20.0), hit)) fz = hit.z; } catch (e) {}
        Object.Teleport(player, vector(vx, vy, fz + tour.off), vector(0, 0, h + 180));
        local label = "Tour " + (tour.i + 1) + "/" + tour.boxes.len() + ": " + b[2];
        try { DarkUI.TextMessage(label, 0, 5500); } catch (e) {}
        Log(label + " box " + b[0] + " at " + P.x + "," + P.y + "," + P.z + " view dist " + d);
        tour.i++;
        return true;
    }

    // ---- flare probe
    flare = null
    function Vis(player, tag)
    {
        local line = "flare probe vis " + tag + ":";
        foreach (f in ["Level", "Light rating", "Movement rating", "Exposure rating"]) {
            try { line += " " + f + "=" + Property.Get(player, "AI_Visibility", f); } catch (e) { line += " " + f + "=?"; }
        }
        Log(line);
    }
    function FlareOn(player)
    {
        Vis(player, "before");
        local cp = Camera.GetPosition(), r = Camera.GetFacing().z * PI / 180.0;
        local x = cp.x + cos(r) * 9.0, y = cp.y + sin(r) * 9.0, hit = vector(), fz = cp.z - 5.0;
        try { if (Engine.PortalRaycast(vector(x, y, cp.z), vector(x, y, cp.z - 12.0), hit)) fz = hit.z; } catch (e) {}
        local o = Object.BeginCreate(Object.Named("Broadhead"));
        Object.Teleport(o, vector(x, y, fz + 0.3), vector(0, 0, 0));
        Object.EndCreate(o);
        try { Physics.ControlCurrentPosition(o); } catch (e) {}
        local ok1 = "?", ok2 = "?";
        try { Property.Add(o, "SelfLit"); Property.SetSimple(o, "SelfLit", ::TP_DEV.flareLit); ok1 = Property.Get(o, "SelfLit"); } catch (e) { ok1 = "ERR " + e; }
        try { Property.Add(o, "SelfLitRad"); Property.SetSimple(o, "SelfLitRad", ::TP_DEV.flareRad); ok2 = Property.Get(o, "SelfLitRad"); } catch (e) { ok2 = "ERR " + e; }
        local sfx = 0;
        try {
            sfx = Object.BeginCreate(Object.Named("SparkShower"));
            Object.Teleport(sfx, vector(x, y, fz + 0.3), vector(0, 0, 0));
            Object.EndCreate(sfx);
        } catch (e) { Log("flare probe sparks ERR " + e); }
        local snd1 = null, snd2 = null;
        try { snd1 = Sound.PlaySchemaAtObject(player, Object.Named("firestarter"), o); } catch (e) { snd1 = "ERR " + e; }
        try { snd2 = Sound.PlaySchemaAtObject(player, Object.Named("torch_flame"), o); } catch (e) { snd2 = "ERR " + e; }
        flare = { o = o, sfx = sfx };
        Log("flare probe: at " + x + "," + y + "," + fz + " SelfLit " + ok1 + " SelfLitRad " + ok2 + " sparks " + sfx + " sounds " + snd1 + "/" + snd2);
    }
    function FlareOff(player)
    {
        if (flare == null) return;
        try { Property.SetSimple(flare.o, "SelfLit", 0); } catch (e) {}
        try { if (flare.sfx) Object.Destroy(flare.sfx); } catch (e) {}
        try { Sound.HaltSchema(flare.o, "torch_flame"); } catch (e) {}
        Log("flare probe: off");
    }

    fw = null
    function FlareWall(player)
    {
        local pp = Camera.GetPosition(), f = 0.0, best = -1.0, hit = vector(), wall = null;
        for (local a = 0; a < 24; a++) {
            local r = a * PI / 12.0;
            if (!Engine.PortalRaycast(pp, vector(pp.x + cos(r) * 40.0, pp.y + sin(r) * 40.0, pp.z), hit)) continue;
            local d = sqrt((hit.x - pp.x) * (hit.x - pp.x) + (hit.y - pp.y) * (hit.y - pp.y));
            if (d > best && d < 30.0) { best = d; f = r; wall = vector(hit.x, hit.y, hit.z); }
        }
        if (wall == null) { Log("flare wall: no wall"); return; }
        local arch = Object.Named("TP_FlareArrow"), ct = "?";
        try { ct = Property.Get(arch, "CollisionType"); } catch (e) {}
        local dx = wall.x - pp.x, dy = wall.y - pp.y, dz = wall.z - pp.z, d = sqrt(dx * dx + dy * dy + dz * dz);
        local o = Object.BeginCreate(arch);
        Object.Teleport(o, vector(pp.x + dx / d * 1.5, pp.y + dy / d * 1.5, pp.z + dz / d * 1.5), vector(0, 0, atan2(dy, dx) * 180.0 / PI));
        Object.EndCreate(o);
        Physics.SetVelocity(o, vector(dx / d * 60.0, dy / d * 60.0, dz / d * 60.0));
        local oct = "?"; try { oct = Property.Get(o, "CollisionType"); } catch (e) {}
        fw = { o = o, t0 = Engine.SimTime() };
        Log("flare wall: fired [" + o + "] at the wall " + format("%.1f", best) + " ft away " + V(wall) + "; CollisionType archetype " + ct + ", arrow " + oct);
    }
    function FlareWallReport()
    {
        local o = fw.o, t = (Engine.SimTime() - fw.t0) / 1000.0;
        if (!Object.Exists(o)) { Log("flare wall t" + format("%.2f", t) + ": GONE"); return false; }
        local lit = "?"; try { lit = Property.Get(o, "SelfLit"); } catch (e) {}
        Log("flare wall t" + format("%.2f", t) + ": at " + V(Object.Position(o)) + " lit " + lit);
        return t < 2.0;
    }
    function FlareLitReport()
    {
        local la = Object.Named("TP_FlareLit"), out = "";
        for (local o = 1; o < 8192; o++) if (Object.Exists(o) && Object.InheritsFrom(o, la)) { local l = "?"; try { l = Property.Get(o, "SelfLit"); } catch (e) {} out += " [" + o + "] at " + V(Object.Position(o)) + " lit " + l; }
        local a = Object.Named("SparkShower"), n = 0;
        if (a != 0) for (local o = 1; o < 8192; o++) if (Object.Exists(o) && Object.InheritsFrom(o, a)) n++;
        Log("flare wall: burning flares:" + out + "; spark effects " + n);
    }

    shot = null
    function ShotSetup(player)
    {
        local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0;
        local x = cp.x + cos(r) * 14.0, y = cp.y + sin(r) * 14.0, hit = vector(), fz = cp.z - 5.0;
        try { if (Engine.PortalRaycast(vector(x, y, cp.z), vector(x, y, cp.z - 12.0), hit)) fz = hit.z; } catch (e) {}
        local tgt = 0;
        if (::TP_DEV.flareShot != "") {
            local a = Object.Named(::TP_DEV.flareShot);
            if (a != 0) {
                tgt = Object.BeginCreate(a);
                local fh = (("shotFaceAway" in ::TP_DEV) && ::TP_DEV.shotFaceAway) ? h : h + 180;
                Object.Teleport(tgt, vector(x, y, fz + 3.2), vector(0, 0, fh));
                Object.EndCreate(tgt);
            }
        }
        shot = { tgt = tgt, x = x, y = y, z = fz };
        Log("flare shot: target " + ::TP_DEV.flareShot + " [" + tgt + "] at " + x + "," + y + "," + fz);
    }
    function ShotFire(player)
    {
        local cp = Camera.GetPosition();
        local tx = shot.x, ty = shot.y, tz = shot.z + 0.3;
        if (shot.tgt != 0 && Object.Exists(shot.tgt)) { local p = Object.Position(shot.tgt); tx = p.x; ty = p.y; tz = p.z + 0.8; }
        local dx = tx - cp.x, dy = ty - cp.y, dz = tz - cp.z, d = sqrt(dx * dx + dy * dy + dz * dz);
        local o = Object.BeginCreate(Object.Named(("shotArch" in ::TP_DEV) ? ::TP_DEV.shotArch : "TP_FlareArrow"));
        Object.Teleport(o, vector(cp.x + dx / d * 1.5, cp.y + dy / d * 1.5, cp.z + dz / d * 1.5), vector(0, 0, atan2(dy, dx) * 180.0 / PI));
        Object.EndCreate(o);
        Physics.SetVelocity(o, vector(dx / d * 70.0, dy / d * 70.0, dz / d * 70.0 + 2.0));
        local hp = "?";
        try { if (shot.tgt != 0) hp = Property.Get(shot.tgt, "HitPoints"); } catch (e) {}
        Log("flare shot: fired [" + o + "] target hp " + hp);
    }
    function ShotReport()
    {
        if (shot == null || shot.tgt == 0) return;
        local hp = "?", mode = "?";
        try { hp = Property.Get(shot.tgt, "HitPoints"); } catch (e) {}
        try { mode = Property.Get(shot.tgt, "AI_Mode"); } catch (e) {}
        local lv = "?";
        try { lv = Property.Get(shot.tgt, "AI_Alertness", "Level"); } catch (e) {}
        Log("flare shot: target exists " + Object.Exists(shot.tgt) + " hp " + hp + " AI_Mode " + mode + " alert " + lv);
    }

    // ---- suspicious probe ----
    sus = null
    function SusDrop(player, k)
    {
        try { ::TPEye.GUARDS_TAKE = false; } catch (e) {}
        if (k == 0) {
            if (!EyeGuardSetup(player)) return false;     // drops eye eg.e in front of the nearest guard
            sus = { g = eg.g };
            Object.Destroy(eg.e);
        }
        local g = sus.g, gp = Object.Position(g), f = Object.Facing(g).z * PI / 180.0;
        local ex = gp.x + cos(f) * 6.0, ey = gp.y + sin(f) * 6.0, hit = vector(), fz = gp.z - 3.0;
        if (Engine.PortalRaycast(vector(ex, ey, gp.z + 1.0), vector(ex, ey, gp.z - 10.0), hit)) fz = hit.z;
        local e = Object.BeginCreate(Object.Named("TP_GlassEye"));
        Object.Teleport(e, vector(ex, ey, fz + 0.4), vector(0, 0, 0));
        Object.EndCreate(e);
        local ml = ::TP_DEV.susVariants[k], r = "";
        foreach (fld in [["Is Suspicious", true], ["Suspicious Type", "glasseye"], ["Minimum Light Level", ml]]) {
            try { Property.Set(e, "SuspObj", fld[0], fld[1]); r += fld[0] + "=" + Property.Get(e, "SuspObj", fld[0]) + " "; } catch (ex2) { r += fld[0] + " ERR " + ex2 + " "; }
        }
        sus.e <- e; sus.k <- k;
        if (k == 0) {
            // how lit is that spot by the light-gem measure? stand the player on it for a moment
            local back = Object.Position(player), bf = Object.Facing(player);
            Object.Teleport(player, vector(ex, ey, fz + 3.0), bf);
            sus.back <- [back, bf];
        }
        Log("sus probe [min light " + ml + "]: eye " + e + " 6 ft before guard " + g + ": " + r);
        return true;
    }
    function SusWatch(t)
    {
        if (("back" in sus) && t == 1.0) {
            local pl = Object.Named("Player"), r = "";
            foreach (f in ["Level", "Light rating", "Movement rating", "Exposure rating"]) { try { r += f + "=" + Property.Get(pl, "AI_Visibility", f) + " "; } catch (e) { r += f + "=? "; } }
            Log("sus probe: player standing on the spot: " + r);
            Object.Teleport(pl, sus.back[0], sus.back[1]);
            delete sus.back;
        }
        local e = sus.e, who = "", kind = LinkTools.LinkKindNamed("AISuspiciousLink");
        try {
            foreach (l in Link.GetAll(kind, 0, e)) who += sLink(l).source + " ";
        } catch (ex) { who = "ERR " + ex; }
        local any = 0;
        try { foreach (l in Link.GetAll(kind, 0, 0)) any++; } catch (ex) {}
        Log("sus probe [min light " + ::TP_DEV.susVariants[sus.k] + "] t+" + t + ": noticed by [" + who + "] (all such links " + any + "), guard " + Alert(sus.g));
    }

    // ---- Found in the Levels: tools laid loose ----
    lt = null
    function FindsLoose(player)
    {
        // face the most open direction (the test save may start facing a wall)
        local pp = Object.Position(player), f = 0.0, best = -1.0, hit = vector();
        for (local a = 0; a < 24; a++) {
            local r = a * PI / 12.0, d = 30.0;
            if (Engine.PortalRaycast(vector(pp.x, pp.y, pp.z), vector(pp.x + cos(r) * 30.0, pp.y + sin(r) * 30.0, pp.z), hit))
                d = sqrt((hit.x - pp.x) * (hit.x - pp.x) + (hit.y - pp.y) * (hit.y - pp.y));
            if (d > best) { best = d; f = r; }
        }
        Object.Teleport(player, pp, vector(0, 0, f * 180.0 / PI));
        local c = vector(pp.x + cos(f) * 5.0, pp.y + sin(f) * 5.0, pp.z);
        lt = [];
        foreach (e in ::TPFinds.Pool()) {
            local before = ::TPFinds.placed.len();
            ::TPFinds.PlaceLoose(e, c, "dev loose test");
            if (::TPFinds.placed.len() > before) lt.append([::TPFinds.placed.top()[0], e.arch]);
            else Log("finds loose test: no room for " + e.arch);
        }
        Log("finds loose test: " + lt.len() + " laid round " + V(c));
    }
    ff = null
    function FindsFrob(player)
    {
        local pp = Object.Position(player), f = 0.0, best = -1.0, hit = vector();
        for (local a = 0; a < 24; a++) {
            local r = a * PI / 12.0, d = 30.0;
            if (Engine.PortalRaycast(vector(pp.x, pp.y, pp.z), vector(pp.x + cos(r) * 30.0, pp.y + sin(r) * 30.0, pp.z), hit))
                d = sqrt((hit.x - pp.x) * (hit.x - pp.x) + (hit.y - pp.y) * (hit.y - pp.y));
            if (d > best) { best = d; f = r; }
        }
        local e = null;
        foreach (x in ::TPFinds.Pool()) if (x.arch == "TP_VineArrow") e = x;
        if (e == null) { Log("finds frob: vine arrows not findable"); return; }
        ::TPFinds.PlaceLoose(e, vector(pp.x + cos(f) * 5.0, pp.y + sin(f) * 5.0, pp.z), "dev frob test");
        local o = ::TPFinds.placed.top()[0], op = Object.Position(o);
        local dx = op.x - pp.x, dy = op.y - pp.y, d = sqrt(dx * dx + dy * dy);
        local sx = op.x - dx / d * 2.0, sy = op.y - dy / d * 2.0, h = atan2(dy, dx) * 180.0 / PI;
        Object.Teleport(player, vector(sx, sy, pp.z), vector(0, 60, h));
        ff = o;
        Log("finds frob: vine arrow [" + o + "] at " + V(op) + ", standing 2 ft off looking down");
    }
    function FindsFrobReport(player)
    {
        local o = ff, held = false;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, 0)) if (sLink(l).dest == o) held = true;
        local ctl = "?"; try { ctl = Property.Possessed(o, "PhysControl"); } catch (e) {}
        Log("finds frob: arrow [" + o + "] exists " + Object.Exists(o) + ", held by Garrett " + held + ", still marked " + ::TPFinds.Q(::TPFinds.PlacedVar(o)) + ", PhysControl " + ctl);
    }
    function FindsLooseReport(tag)
    {
        local line = "finds loose test [" + tag + "]:";
        foreach (x in lt) {
            local o = x[0];
            line += " " + x[1] + "[" + o + "] " + (Object.Exists(o) ? ("placed=" + ::TPFinds.IsPlaced(o) + " held=" + ::TPFinds.Contained(o) + " at " + V(Object.Position(o))) : "GONE") + ";";
        }
        local lit = 0, la = Object.Named("TP_FlareLit");
        if (la != 0) for (local o = 1; o < 8192; o++) if (Object.Exists(o) && Object.InheritsFrom(o, la)) lit++;
        line += " | clouds=" + (("TPSmoke" in getroottable()) ? ::TPSmoke.clouds.len() : -1) + " flaresLit=" + lit + " eyeOut=" + (("TPEye" in getroottable()) ? ::TPEye.OutEye() : -1);
        Log(line);
    }
    function FindsPickUp(player)
    {
        // as a real pick-up does: added to a stack you already carry if there is one (1 = combine)
        foreach (x in lt) if (Object.Exists(x[0])) try { Container.Add(x[0], player, 0, 1); } catch (e) { Log("pick up " + x[1] + ": " + e); }
        local line = "finds loose test: picked up:";
        foreach (x in lt) line += " " + x[1] + (Object.Exists(x[0]) ? " kept" : " merged") + " mark=" + ::TPFinds.Q(::TPFinds.PlacedVar(x[0])) + ";";
        Log(line);
    }
    function FindsThrow(player, arch)        // out of the inventory and thrown: must work as normal
    {
        local a = Object.Named(arch), o = 0;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, 0)) { local d = sLink(l).dest; if (Object.InheritsFrom(d, a)) o = d; }
        if (o == 0) { Log("finds throw: no " + arch + " held"); return; }
        try { Property.SetSimple(o, "StackCount", 1); } catch (e) {}
        try { Container.Remove(o, player); } catch (e) { foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, o)) Link.Destroy(l); }
        local pp = Object.Position(player), f = Object.Facing(player).z * PI / 180.0;
        Object.Teleport(o, vector(pp.x + cos(f) * 2.0, pp.y + sin(f) * 2.0, pp.z + 1.0), vector(0, 0, 0));
        try { Physics.SetVelocity(o, vector(cos(f) * 12.0, sin(f) * 12.0, 4.0)); } catch (e) { Log("velocity: " + e); }
        Log("finds throw: " + arch + " [" + o + "] thrown, placed=" + ::TPFinds.IsPlaced(o));
    }
    function FindsVisit(player)
    {
        foreach (x in ::TPFinds.placed) {
            local o = x[0];
            if (!Object.Exists(o) || ::TPFinds.Contained(o)) continue;
            local p = Object.Position(o), best = null;
            for (local a = 0; a < 360; a += 30) {        // a spot 5 ft away with a clear view of it
                local r = a * PI / 180.0, sx = p.x + cos(r) * 5.0, sy = p.y + sin(r) * 5.0, hit = vector();
                if (Engine.PortalRaycast(vector(p.x, p.y, p.z + 0.5), vector(sx, sy, p.z + 3.0), hit)) continue;
                if (!Engine.PortalRaycast(vector(sx, sy, p.z + 3.0), vector(sx, sy, p.z - 3.0), hit) || fabs(hit.z - p.z) > 1.0) continue;
                best = vector(sx, sy, hit.z + 3.0); break;
            }
            if (best == null) { Log("finds visit: no view of " + o + " " + x[1]); continue; }
            Object.Teleport(player, best, vector(0, 0, atan2(p.y - best.y, p.x - best.x) * 180.0 / PI));
            Log("finds visit: standing by " + Object.GetName(Object.Archetype(o)) + " [" + o + "] " + x[1] + " at " + V(p));
            return;
        }
        Log("finds visit: nothing left lying");
    }

    // ---- glass eye in smoke ----
    function EyeSmoke(player)
    {
        if (!EyeGuardSetup(player, 14.0)) return false;
        local ep = Object.Position(eg.e);
        ::TPSmoke.StartCloud(ep, ::TPSmoke.PUFF_ARCH, 0, false);
        Log("eye smoke test: cloud on the eye at " + V(ep));
        return true;
    }
    function EyeSmokeReport(t)
    {
        local F = ::TPEye.fetch, seen = false;
        try { seen = Link.AnyExist(LinkTools.LinkKindNamed("AISuspiciousLink"), eg.g, eg.e); } catch (e) {}
        local h = 0;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), 0, eg.e)) h = sLink(l).source;
        local gp = Object.Position(eg.g), ep = Object.Position(eg.e);
        local d = sqrt((gp.x - ep.x) * (gp.x - ep.x) + (gp.y - ep.y) * (gp.y - ep.y));
        Log("eye smoke test t" + t + ": guard " + format("%.1f", d) + " ft from the eye, clouds " + ::TPSmoke.clouds.len() + ", game link " + seen + ", fetching " + (F == null ? "no" : ("guard " + F.guard)) + ", eye held by " + h + ", out " + ::TPEye.OutEye());
    }

    // ---- glass eye guard test ----
    eg = null
    function EyeGuardSetup(player, dist = 7.0)
    {
        local h = Object.Named("Human"), pp = Object.Position(player), best = 0, bd = 1e9;
        for (local o = 1; o < 8192; o++) {
            if (!Object.Exists(o) || o == player || !Object.InheritsFrom(o, h)) continue;
            local m = 0; try { m = Property.Get(o, "AI_Mode"); } catch (e) {}
            if (m == 5) continue;
            local q = Object.Position(o), d = (q.x - pp.x) * (q.x - pp.x) + (q.y - pp.y) * (q.y - pp.y);
            if (("eyeGuardBelt" in ::TP_DEV) && ::TP_DEV.eyeGuardBelt && Belt(o).len() == 0) continue;
            local vo = ""; try { vo = Property.Get(o, "SpchVoice"); } catch (e) {}
            local dr = (typeof vo == "string" && vo.tolower().find("drunk") != null);
            if (dr != (("eyeGuardDrunk" in ::TP_DEV) && ::TP_DEV.eyeGuardDrunk)) continue;
            if (d < bd) { bd = d; best = o; }
        }
        if (best == 0) { Log("eye guard test: no guard"); return false; }
        Log("eye guard test: his belt before: " + BeltText(best));
        local g = best, gp = Object.Position(g), f = Object.Facing(g).z * PI / 180.0;
        local ex = gp.x + cos(f) * dist, ey = gp.y + sin(f) * dist;
        local hit = vector(), fz = gp.z - 3.0;
        if (Engine.PortalRaycast(vector(ex, ey, gp.z + 1.0), vector(ex, ey, gp.z - 10.0), hit)) fz = hit.z;
        local e = Object.BeginCreate(Object.Named("TP_GlassEye"));
        Object.Teleport(e, vector(ex, ey, fz + 0.6), vector(0, 0, 0));
        Object.EndCreate(e);
        // stand 14 ft behind and to the side of him, facing the eye
        local px = gp.x - cos(f) * 8.0 + cos(f + PI / 2) * 6.0, py = gp.y - sin(f) * 8.0 + sin(f + PI / 2) * 6.0;
        Object.Teleport(player, vector(px, py, gp.z), vector(0, 0, atan2(ey - py, ex - px) * 180.0 / PI));
        eg = { g = g, e = e };
        local gv = ""; try { gv = Property.Get(g, "SpchVoice"); } catch (e) {}
        Log("eye guard test: guard " + g + " (" + Object.GetName(Object.Archetype(g)) + ", voice " + gv + ") dist " + format("%.0f", sqrt(bd)) + " ft; eye " + e + " dropped 7 ft in front of him");
        return true;
    }
    function Belt(g)
    {
        local out = [];
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), g, 0)) {
            local t = "?"; try { t = LinkTools.LinkGetData(l, ""); } catch (e) {}
            out.append([sLink(l).dest, t]);
        }
        return out.filter(@(i, x) x[1] == -1);
    }
    function BeltText(g)
    {
        local t = "";
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), g, 0)) {
            local d = sLink(l).dest, ty = "?"; try { ty = LinkTools.LinkGetData(l, ""); } catch (e) {}
            t += Object.GetName(Object.Archetype(d)) + "[" + d + "] type " + ty + "; ";
        }
        return t == "" ? "nothing" : t;
    }
    function EyeGuardReport(tag)
    {
        local e = eg.e, h = 0;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), 0, e)) h = sLink(l).source;
        local gp = Object.Position(eg.g), ep = Object.Position(e);
        local look = 0, pl = Object.Named("Player");
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), pl, 0)) { local d = sLink(l).dest; if (Object.InheritsFrom(d, Object.Named("TP_EyeLook"))) look = d; }
        local remote = "?"; try { remote = Camera.IsRemote(); } catch (e2) {}
        local mode = "?"; try { mode = Property.Get(eg.g, "AI_Mode"); } catch (e2) {}
        Log("eye guard test [" + tag + "]: eye held by " + h + " (exists " + Object.Exists(e) + "), guard " + eg.g + " exists " + Object.Exists(eg.g) + " mode " + mode + " at " + V(gp) + " eye at " + V(ep) + ", look token " + look + ", remote " + remote + ", belt: " + (Object.Exists(eg.g) ? BeltText(eg.g) : "-"));
        return look;
    }

    // ---- rope probe ----
    rope = null
    function Ropes()
    {
        local a = Object.Named("RopeArrowRope"), n = 0;
        for (local o = 1; o < 8192; o++) if (Object.Exists(o) && Object.InheritsFrom(o, a)) n++;
        return n;
    }
    function Flags()
    {
        local out = "";
        foreach (m in ["MatStone", "MatTile", "MatMetal"]) { local r = "?"; try { r = Property.Get(Object.Named(m), "CanAttach", "Flags"); } catch (e) {} out += m + "=" + r + " "; }
        return out;
    }
    function NewestRope()
    {
        local a = Object.Named("RopeArrowRope"), b = 0;
        for (local o = 1; o < 8192; o++) if (Object.Exists(o) && Object.InheritsFrom(o, a) && o > b) b = o;
        return b;
    }
    function SetAttach(v)
    {
        local out = "";
        foreach (m in ["MatStone", "MatTile", "MatMetal"]) {
            local o = Object.Named(m), r = "";
            try { Property.Set(o, "CanAttach", "Flags", v); r = Property.Get(o, "CanAttach", "Flags"); } catch (e) { r = "ERR " + e; }
            out += m + "=" + r + " ";
        }
        return out;
    }
    function RopeSetup()
    {
        // every wall hit 6-40 ft away round the player, nearest first (tried one by one until
        // one rejects a plain rope arrow)
        local c = Camera.GetPosition(), h = vector(), cands = [];
        for (local a = 0; a < 24; a++) {
            local r = a * PI / 12.0, q = vector(c.x + cos(r) * 40.0, c.y + sin(r) * 40.0, c.z + 1.0);
            if (Engine.PortalRaycast(vector(c.x, c.y, c.z + 1.0), q, h)) {
                local d = sqrt((h.x - c.x) * (h.x - c.x) + (h.y - c.y) * (h.y - c.y));
                if (d > 6.0) cands.append([d, vector(h.x, h.y, h.z)]);
            }
        }
        cands.sort(@(x, y) x[0] <=> y[0]);
        rope = { cands = cands, ci = 0, wall = null, found = false };
        Log("rope probe: " + cands.len() + " candidate walls; ropes now " + Ropes());
    }
    function RopeFire(k)
    {
        local v = ::TP_DEV.ropeVariants[k];
        Log("rope probe [" + v[0] + "] at wall " + rope.ci + " " + V(rope.wall) + ": " + (v[1] >= 0 ? SetAttach(v[1]) : "flags left alone"));
        local c = Camera.GetPosition(), w = rope.wall;
        if (k == 1) {             // face the wall (screenshots)
            local pl = Object.Named("Player");
            Object.Teleport(pl, Object.Position(pl), vector(0, 0, atan2(w.y - c.y, w.x - c.x) * 180.0 / PI));
        }
        local tx = w.x, ty = w.y, tz = w.z + (k % 3) * 0.9 - 0.9 + (k == 1 ? 4.0 : 0.0);
        local dx = tx - c.x, dy = ty - c.y, dz = tz - c.z, d = sqrt(dx * dx + dy * dy + dz * dz);
        local o = Object.BeginCreate(Object.Named(v.len() > 3 ? v[3] : "RopeArrow"));
        Object.Teleport(o, vector(c.x + dx / d * 1.5, c.y + dy / d * 1.5, c.z + dz / d * 1.5), vector(0, 0, atan2(dy, dx) * 180.0 / PI));
        rope.before <- Ropes();
        Object.EndCreate(o);
        Physics.SetVelocity(o, vector(dx / d * 70.0, dy / d * 70.0, dz / d * 70.0 + 1.0));
        rope.arrow <- o;
        Log("rope probe [" + v[0] + "]: fired [" + o + "] " + Object.GetName(Object.Archetype(o)) + "; flags now " + Flags());
    }

    // ---- slow-fall probe ----
    fall = null
    function HP(p) { local h = "?", m = "?"; try { h = Property.Get(p, "HitPoints"); } catch (e) {} try { m = Property.Get(p, "MAX_HP"); } catch (e) {} return h + "/" + m; }
    function Grav(p) { local g = "?"; try { g = Physics.GetGravity(p); } catch (e) { g = "ERR " + e; } return g; }
    function FallStart(p, k)
    {
        local v = ::TP_DEV.fallVariants[k];
        if (fall == null) {
            // a spot near the start with the most clear air above it (objects too: ObjRaycast)
            local s = Object.Position(p), best = s, bestu = -1.0;
            for (local dx = -12.0; dx <= 12.0; dx += 3.0) for (local dy = -12.0; dy <= 12.0; dy += 3.0) {
                local q = vector(s.x + dx, s.y + dy, s.z), h = vector(), ho = object(), u = 44.0;
                if (Engine.PortalRaycast(s, q, h)) continue;                       // wall between
                local f = vector();
                if (!Engine.PortalRaycast(q, vector(q.x, q.y, q.z - 6.0), f) || fabs(f.z - (s.z - 3.0)) > 0.6) continue;   // same floor
                local r = 0;
                try { r = Engine.ObjRaycast(q, vector(q.x, q.y, q.z + 44.0), h, ho, 1, 0, p, 0); } catch (e) { Log("fall probe: ObjRaycast " + e); return; }
                if (r != 0) u = h.z - q.z;
                if (u > bestu) { bestu = u; best = q; }
            }
            ::TPDev.fallSpot <- best;
            Log("fall probe: start " + V(s) + " spot " + V(best) + " clear above " + format("%.1f", bestu) + " ft");
            ::TPDev.fallClear <- bestu;
        }
        local pos = ::TPDev.fallSpot, up = v[3];
        Object.Teleport(p, pos, Object.Facing(p));
        if (up > ::TPDev.fallClear - 4.0) up = ::TPDev.fallClear - 4.0;
        if (up < 1.0) up = 1.0;
        // heal up first
        try { local m = Property.Get(p, "MAX_HP"); Property.SetSimple(p, "HitPoints", m); } catch (e) { Log("fall probe: heal " + e); }
        local sg = "?";
        try { sg = Physics.SetGravity(p, v[1].tofloat()); } catch (e) { sg = "ERR " + e; }
        fall = { k = k, z0 = pos.z, top = pos.z + up, minvz = 0.0, t0 = Engine.SimTime(), cap = v[2].tofloat(), landed = false, prevz = pos.z + up, still = 0 };
        Object.Teleport(p, vector(pos.x, pos.y, pos.z + up), Object.Facing(p));
        try { Physics.SetVelocity(p, vector(0, 0, 0)); } catch (e) {}
        Log("fall probe [" + v[0] + "]: SetGravity -> " + sg + ", GetGravity " + Grav(p) + ", lift " + format("%.1f", up) + " ft, HP " + HP(p));
    }
    function FallTick(p, keepGrav = false)
    {
        local f = fall, v = vector();
        try { Physics.GetVelocity(p, v); } catch (e) { Log("fall probe: GetVelocity " + e); }
        local z = Object.Position(p).z;
        if (f.cap > 0 && v.z < -f.cap) {
            try { Physics.SetVelocity(p, vector(v.x, v.y, -f.cap)); } catch (e) { Log("fall probe: SetVelocity " + e); }
        }
        if (v.z < f.minvz) f.minvz = v.z;
        local t = (Engine.SimTime() - f.t0) / 1000.0;
        f.still = (fabs(z - f.prevz) < 0.02 && f.top - z > 0.3) ? f.still + 1 : 0;
        f.prevz = z;
        if (f.still >= 4 || t > 20.0) {
            Log("fall probe [" + ::TP_DEV.fallVariants[f.k][0] + "]: landed after " + format("%.2f", t) + " s, fell " + format("%.1f", f.top - z) + " ft, fastest " + format("%.1f", -f.minvz) + " ft/s, HP " + HP(p) + ", gravity " + Grav(p));
            if (!keepGrav) try { Physics.SetGravity(p, 1.0); } catch (e) {}
            return false;
        }
        return true;
    }

    bell = null
    function Floor(x, y, z)
    {
        local hit = vector(), fz = z - 5.0;
        try { if (Engine.PortalRaycast(vector(x, y, z), vector(x, y, z - 14.0), hit)) fz = hit.z; } catch (e) {}
        return fz;
    }
    function Alert(g)
    {
        local lv = "?", ai = "?";
        try { lv = Property.Get(g, "AI_Alertness", "Level"); } catch (e) {}
        try { ai = AI.GetAlertLevel(g); } catch (e) { ai = "err"; }
        return "alert " + lv + "/" + ai;
    }
    function BellInfo()
    {
        foreach (n in ["noisemaker", "HIT_PROJECTILE", "tpbell_a", "tpbell_b", "tpbell_dml"]) {
            local o = Object.Named(n), t = "-", sig = "-";
            if (o != 0) {
                try { t = Property.Get(o, "AI_SndType", "Type"); } catch (e) { t = "err " + e; }
                try { sig = Property.Get(o, "AI_SndType", "Signal"); } catch (e) {}
            }
            Log("bell probe: schema " + n + " = " + o + " AI_SndType " + t + " signal " + sig);
        }
    }
    function BellSpawn(k)
    {
        local v = ::TP_DEV.bellVariants[k];
        if (bell == null) {
            local cp = Camera.GetPosition(), h0 = Camera.GetFacing().z, hit = vector(), best = null;
            foreach (dh in [0, 20, -20, 40, -40, 60, -60, 80, -80, 100, -100, 120, -120, 140, -140, 160, -160, 180]) {
                local h = h0 + dh, r = h * PI / 180.0;
                local gx = cp.x + cos(r) * 20.0, gy = cp.y + sin(r) * 20.0;
                if (Engine.PortalRaycast(cp, vector(cp.x + cos(r) * 26.0, cp.y + sin(r) * 26.0, cp.z), hit)) continue;
                local sx = gx - sin(r) * 12.0, sy = gy + cos(r) * 12.0;
                if (Engine.PortalRaycast(vector(gx, gy, cp.z), vector(sx, sy, cp.z), hit)) {
                    sx = gx + sin(r) * 12.0; sy = gy - cos(r) * 12.0;          // try its right
                    if (Engine.PortalRaycast(vector(gx, gy, cp.z), vector(sx, sy, cp.z), hit)) continue;
                }
                best = { h = h, sx = sx, sy = sy }; break;
            }
            if (best == null) { Log("bell probe: no open direction here"); best = { h = h0, sx = 0, sy = 0 }; }
            bell = { cp = cp, h = best.h, sx = best.sx, sy = best.sy };
            Log("bell probe: heading " + best.h + " (view " + h0 + ")");
        }
        local cp = bell.cp, h = bell.h, r = h * PI / 180.0;
        local gx = cp.x + cos(r) * 20.0, gy = cp.y + sin(r) * 20.0;
        local sx = bell.sx, sy = bell.sy;                            // 12 ft to its side
        if (v.len() > 2) {   // [schema, mode, D]: the guard D ft ahead along the longest open line, facing away; the sound at Garrett's feet
            if (!("dh" in bell)) {
                local hit = vector(), bl = 0.0, bh = h;
                for (local d = 0; d < 360; d += 10) {
                    local hh = bell.h + d, rr = hh * PI / 180.0, len = 70.0;
                    if (Engine.PortalRaycast(cp, vector(cp.x + cos(rr) * 70.0, cp.y + sin(rr) * 70.0, cp.z), hit))
                        len = sqrt((hit.x - cp.x) * (hit.x - cp.x) + (hit.y - cp.y) * (hit.y - cp.y));
                    if (len > bl) { bl = len; bh = hh; }
                }
                bell.dh <- bh;
                Log("bell probe: distance runs along heading " + bh + " (open " + format("%.1f", bl) + " ft)");
            }
            h = bell.dh; r = h * PI / 180.0;
            gx = cp.x + cos(r) * v[2]; gy = cp.y + sin(r) * v[2];
            sx = cp.x + cos(r) * 1.0; sy = cp.y + sin(r) * 1.0;
        }
        local gz = Floor(gx, gy, cp.z), sz = Floor(sx, sy, cp.z);
        local g = Object.BeginCreate(Object.Named(::TP_DEV.bellProbe));
        Object.Teleport(g, vector(gx, gy, gz + 3.2), vector(0, 0, h));
        Object.EndCreate(g);
        bell.g <- g; bell.spot <- vector(sx, sy, sz + 0.5); bell.v <- v;
        local mk = Object.BeginCreate(Object.Named("Marker"));
        Object.Teleport(mk, bell.spot, vector(0, 0, 0));
        Object.EndCreate(mk);
        bell.mk <- mk;
        Log("bell probe [" + v[0] + "]: " + ::TP_DEV.bellProbe + " [" + g + "] at " + gx + "," + gy + "," + gz + "  spot " + sx + "," + sy + "," + sz);
    }
    function BellPlay(player)
    {
        local v = bell.v, res = "?";
        Log("bell probe [" + v[0] + "]: before " + Alert(bell.g));
        try {
            if (v[1] == "schema") res = Sound.PlaySchemaAtLocation(player, Object.Named(v[0]), bell.spot);
            else if (v[1] == "sample") res = Sound.PlayAtLocation(player, v[0], bell.spot);
            else {
                // a marker object at the spot carries the sound
                local mk = bell.mk;              // created with the guard (sounds fail on brand-new objects)
                if (v[1] == "arrow") {   // a real one of archetype v[0] dropped onto the spot (its own script makes the noise)
                    local a = Object.BeginCreate(Object.Named(v[0]));
                    Object.Teleport(a, vector(bell.spot.x, bell.spot.y, bell.spot.z + 1.5), vector(0, 90, 0));
                    Object.EndCreate(a);
                    Physics.SetVelocity(a, vector(0, 0, -40.0));
                    bell.arrow <- a;
                    res = "arrow [" + a + "]";
                    try { res += " SchPlayParams volume " + Property.Get(Object.Named("noisemaker"), "SchPlayParams", "Volume"); } catch (e) { res += " (volume: " + e + ")"; }
                }
                else if (v[1] == "objsample") res = Sound.PlayAtObject(player, v[0], mk);
                else if (v[1] == "halt0att") {   // [schema, "halt0att", D, factor]: SchAttFac set for this one call, then put back
                    local sch = Object.Named(v[0]), had = Property.Possessed(sch, "SchAttFac"), old = null;
                    if (had) try { old = Property.Get(sch, "SchAttFac"); } catch (e) { old = "err " + e; }
                    local set = "?";
                    try { Property.SetSimple(sch, "SchAttFac", v[3]); set = Property.Get(sch, "SchAttFac"); } catch (e) { set = "ERR " + e; }
                    res = Sound.PlaySchemaAtObject(player, sch, mk);
                    local h = "?";
                    try { h = Sound.HaltSchema(mk, v[0], player); } catch (e) { h = "ERR " + e; }
                    if (had) Property.SetSimple(sch, "SchAttFac", old); else Property.Remove(sch, "SchAttFac");
                    res = res + " halt -> " + h + "; SchAttFac was " + (had ? old : "(not set)") + ", set " + set + ", back " + (Property.Possessed(sch, "SchAttFac") ? Property.Get(sch, "SchAttFac") : "(not set)");
                }
                else {
                    res = Sound.PlaySchemaAtObject(player, Object.Named(v[0]), mk);
                    if (v[1] == "halt0") {
                        local h = "?";
                        try { h = Sound.HaltSchema(mk, v[0], player); } catch (e) { h = "ERR " + e; }
                        res = res + " halt(same frame) -> " + h;
                    }
                }
            }
        } catch (e) { res = "ERROR " + e; }
        bell.t0 <- time();
        Log("bell probe [" + v[0] + "]: played -> " + res);
    }
    function BellWatch(t)
    {
        local g = bell.g;
        if (!Object.Exists(g)) { Log("bell probe [" + bell.v[0] + "]: AI gone"); return; }
        local p = Object.Position(g), dx = p.x - bell.spot.x, dy = p.y - bell.spot.y;
        Log("bell probe [" + bell.v[0] + "]: +" + t + "s " + Alert(g) + " dist to spot " + format("%.1f", sqrt(dx * dx + dy * dy))
            + " facing " + format("%.0f", Object.Facing(g).z));
    }
    throwT = null
    function ThrowSetup(va = {})
    {
        local cp = Camera.GetPosition(), h0 = Camera.GetFacing().z, hit = vector(), best = null, bestLen = 0.0;
        for (local dh = 0; dh < 360; dh += 15) {
            local h = h0 + dh, r = h * PI / 180.0, len = 70.0;
            local fz = cp.z - 2.5;                           // test along waist height
            if (Engine.PortalRaycast(vector(cp.x, cp.y, fz), vector(cp.x + cos(r) * 70.0, cp.y + sin(r) * 70.0, fz), hit))
                len = sqrt((hit.x - cp.x) * (hit.x - cp.x) + (hit.y - cp.y) * (hit.y - cp.y));
            if (len > bestLen) { bestLen = len; best = h; }
        }
        local gd0 = ("gdist" in va) ? va.gdist : (("throwInPath" in ::TP_DEV) ? ::TP_DEV.throwInPath : 0);
        if (gd0 > 0) {   // guard in the path: straight ahead of the camera, as the player sees it right now
            // turn Garrett to the longest stretch of open floor first (the Bafford Quick Save faces a wall)
            local fz0 = Floor(cp.x, cp.y, cp.z) + 0.6, bh = h0, bl = 0.0;
            for (local dh = 0; dh < 360; dh += 10) {
                local h = h0 + dh, r2 = h * PI / 180.0, len = 30.0;
                foreach (zz in [fz0, fz0 + 2.5, cp.z])
                    if (Engine.PortalRaycast(vector(cp.x, cp.y, zz), vector(cp.x + cos(r2) * 30.0, cp.y + sin(r2) * 30.0, zz), hit)) {
                        local l = sqrt((hit.x - cp.x) * (hit.x - cp.x) + (hit.y - cp.y) * (hit.y - cp.y));
                        if (l < len) len = l;
                    }
                if (len > bl) { bl = len; bh = h; }
            }
            local pl = Object.Named("Player");
            if (pl == 0) pl = ::TPBell.player;
            try { Object.Teleport(pl, Object.Position(pl), vector(0, 0, bh)); } catch (e) { Log("turn: " + e); }
            Log("bell throw: turned to heading " + bh + " (open floor " + format("%.1f", bl) + " ft)");
            h0 = bh;
            best = h0; bestLen = gd0 + 2.5;
            local rr = h0 * PI / 180.0, fz = Floor(cp.x, cp.y, cp.z) + 0.6, wall = "clear";
            foreach (zz in [fz, cp.z])
                if (Engine.PortalRaycast(vector(cp.x, cp.y, zz), vector(cp.x + cos(rr) * (gd0 + 1.0), cp.y + sin(rr) * (gd0 + 1.0), zz), hit))
                    wall = format("WALL at %.1f ft (height %.1f)", sqrt((hit.x - cp.x) * (hit.x - cp.x) + (hit.y - cp.y) * (hit.y - cp.y)), zz - fz + 0.6);
            Log("bell throw: guard " + gd0 + " ft ahead at heading " + format("%.0f", h0) + ": " + wall);
        }
        local r = best * PI / 180.0, far = bestLen - 6.0;
        if (far > 48.0) far = 48.0;
        local ex = cp.x + cos(r) * far, ey = cp.y + sin(r) * far;
        // the guard 15 ft to one side of the far end (whichever side is open), facing away
        local gx = ex - sin(r) * 15.0, gy = ey + cos(r) * 15.0;
        if (Engine.PortalRaycast(vector(ex, ey, cp.z), vector(gx, gy, cp.z), hit)) { gx = ex + sin(r) * 15.0; gy = ey - cos(r) * 15.0; }
        local gd = gd0;
        if (gd > bestLen - 2.5) gd = bestLen - 2.5;   // he must stand on the clear line
        if (gd > 0) {   // the guard right in the bell's path, facing away
            gx = cp.x + cos(r) * gd; gy = cp.y + sin(r) * gd; ex = gx - cos(r); ey = gy - sin(r);   // ex/ey behind him: he faces away
        }
        local g = 0, home = null;
        if (gd > 0) {   // borrow the nearest real mission guard (the "Guard" archetype itself has no model: invisible)
            local bd = 1e9;
            for (local o = 1; o < 4000; o++) {
                if (!Object.Exists(o) || !Object.InheritsFrom(o, Object.Named("Guard"))) continue;
                try { if (Property.Get(o, "AI_Mode") == 5) continue; } catch (e) {}   // not a dead one
                local q = Object.Position(o), d = (q.x - cp.x) * (q.x - cp.x) + (q.y - cp.y) * (q.y - cp.y);
                if (d < bd) { bd = d; g = o; }
            }
            if (g != 0) {
                home = [Object.Position(g), Object.Facing(g)];
                if ("blind" in va) Property.SetSimple(g, "AI_Vision", 0);
                Object.Teleport(g, vector(gx, gy, Floor(gx, gy, cp.z) + 3.2), vector(0, 0, atan2(gy - ey, gx - ex) * 180.0 / PI));
                Log("bell throw: borrowed mission guard [" + g + "] " + Object.GetName(Object.Archetype(g)) + " from " + format("%.0f", sqrt(bd)) + " ft away");
            }
        } else if (::TP_DEV.bellThrow != "") {
            g = Object.BeginCreate(Object.Named(::TP_DEV.bellThrow));
            Object.Teleport(g, vector(gx, gy, Floor(gx, gy, cp.z) + 3.2), vector(0, 0, atan2(gy - ey, gx - ex) * 180.0 / PI));
            if ("blind" in va) Property.SetSimple(g, "AI_Vision", 0);   // before he can see Garrett
            Object.EndCreate(g);
        }
        throwT = { h = best, len = bestLen, g = g, ex = ex, ey = ey, bell = 0, home = home };
        if (("throwFace" in ::TP_DEV) && ::TP_DEV.throwFace) {
            local pl = Object.Named("Player");
            if (pl == 0) pl = ::TPBell.player;
            try { Object.Teleport(pl, Object.Position(pl), vector(0, 0, best)); } catch (e) { Log("face: " + e); }
        }
        Log("bell throw: heading " + best + " open " + format("%.1f", bestLen) + " ft, guard [" + g + "] beside " + format("%.1f", far) + " ft");
    }
    function ThrowBell(player, va)
    {
        local cp = Camera.GetPosition(), r = throwT.h * PI / 180.0;
        ::TPBell.BUMP_SOUND = ("nobump" in va) ? "" : "tpbell_bump";
        local o = Object.BeginCreate(Object.Named("TP_DecoyBell"));
        ::TPBell.ROLL_SPEED = ("speed" in va) ? va.speed : 14.0;
        ::TPBell.LURE_SCHEMA = ("full" in va) ? "noisemaker" : "tp_no_lure";   // test: no lure, so only impacts can alert
        ::TPBell.RING_SOUND = ("full" in va) ? "tpbell_ring" : "";
        local g = throwT.g;
        if ("blind" in va) { Property.SetSimple(g, "AI_Vision", 0); Log("bell throw: guard blinded, AI_Vision " + Property.Get(g, "AI_Vision")); }
        if ("deaf" in va) {
            local before = "-";
            try { if (Property.Possessed(g, "AI_Hearing")) before = Property.Get(g, "AI_Hearing"); } catch (e) {}
            Property.SetSimple(g, "AI_Hearing", 0);
            Log("bell throw: guard deafened, AI_Hearing " + before + " -> " + Property.Get(g, "AI_Hearing"));
        }
        ::TPBell.ROLL_DISTANCE = ("drop" in va) ? 0.0 : 40.0;
        if ("drop" in va) {
            // dropped 8 ft from the guard, straight down
            local gp = Object.Position(throwT.g), x = (gp.x + throwT.ex) / 2, y = (gp.y + throwT.ey) / 2;
            Object.Teleport(o, vector(x, y, Floor(x, y, cp.z) + 0.22 + va.drop), vector(0, 0, 0));
        } else if ("floor" in va) {
            local st = ("gdist" in va) ? 2.5 : 10.0, x = cp.x + cos(r) * st, y = cp.y + sin(r) * st;   // guard in the path: start before him
            Object.Teleport(o, vector(x, y, Floor(x, y, cp.z) + 0.25), vector(0, 0, throwT.h));
        } else Object.Teleport(o, vector(cp.x + cos(r) * 1.5, cp.y + sin(r) * 1.5, cp.z - 0.5), vector(0, 0, throwT.h));
        if ("tags" in va) Property.SetSimple(o, "Class Tags", va.tags);
        Object.EndCreate(o);
        if ("drop" in va) {}
        else if ("floor" in va) Physics.SetVelocity(o, vector(cos(r) * va.speed, sin(r) * va.speed, 0.0));
        else Physics.SetVelocity(o, vector(cos(r) * 18.0, sin(r) * 18.0, 6.0));
        local ct = "?", tg = "?";
        try { ct = Property.Get(o, "CollisionType"); } catch (e) {}
        try { tg = Property.Get(o, "Class Tags"); } catch (e) {}
        Log("bell throw: variant '" + va.name + "' CollisionType " + ct + " Class Tags '" + tg + "', camera heading now " + format("%.0f", Camera.GetFacing().z));
        throwT.bell = o;
        throwT.from <- cp;
        Log("bell throw: thrown [" + o + "]");
    }
    function Aware(g)
    {
        local out = "";
        try {
            foreach (l in Link.GetAll(LinkTools.LinkKindNamed("AIAwareness"), g)) {
                local d = sLink(l).dest, lv = "?";
                try { lv = LinkTools.LinkGetData(l, "Level"); } catch (e) {}
                out += " " + Object.GetName(Object.Archetype(d)) + "[" + d + "]=" + lv;
            }
        } catch (e) { out = " (aware: " + e + ")"; }
        return out;
    }
    function ThrowClear()
    {
        if (throwT.home != null && Object.Exists(throwT.g)) { Object.Teleport(throwT.g, throwT.home[0], throwT.home[1]); throwT.g = 0; }   // borrowed: put him back
        foreach (o in [throwT.g, throwT.bell]) if (o != 0 && Object.Exists(o)) Object.Destroy(o);
        throwT = null;
    }
    function GuardOnly(t)
    {
        local g = throwT.g;
        if (g != 0 && Object.Exists(g)) Log("bell throw control +" + format("%.1f", t) + "s: guard " + Alert(g) + " aware:" + Aware(g));
    }
    // hand variant (hand = true): the bell stack in Garrett's inventory is selected and the harness throws it with a real
    // right-click; the watch finds the thrown bell (a TP_DecoyBell no one holds)
    function HandReady(player)
    {
        local stack = 0;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, 0)) {
            local o = sLink(l).dest;
            if (Object.GetName(Object.Archetype(o)) == "TP_DecoyBell") stack = o;
        }
        try { DarkUI.InvSelect(stack); } catch (e) { Log("hand: select " + e); }
        throwT.from <- Camera.GetPosition();
        throwT.bell = 0;
        Log("bell throw: HAND - bell stack [" + stack + "] selected, waiting for the harness right-click");
    }
    function FindLooseBell()
    {
        local a = Object.Named("TP_DecoyBell");
        for (local o = 1; o < 8000; o++)
            if (Object.Exists(o) && Object.Archetype(o) == a && !Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, o)) return o;
        return 0;
    }
    function ThrowWatch(t)
    {
        if (throwT.bell == 0) { throwT.bell = FindLooseBell(); if (throwT.bell != 0) Log("bell throw: hand-thrown bell [" + throwT.bell + "]"); }
        local b = throwT.bell, info = "";
        if (b != 0 && Object.Exists(b)) {
            local p = Object.Position(b), dx = p.x - throwT.from.x, dy = p.y - throwT.from.y;
            local st = "?";
            try { st = "state " + (Property.Possessed(b, "Scripts") ? "" : "") ; } catch (e) {}
            local f = Object.Facing(b);
            local r = throwT.h * PI / 180.0, along = dx * cos(r) + dy * sin(r), side = -dx * sin(r) + dy * cos(r);
            info = "bell at " + format("%.1f", sqrt(dx * dx + dy * dy)) + " ft from the throw (along " + format("%.1f", along) + ", side " + format("%.1f", side) + "), z " + format("%.1f", p.z)
                 + " facing " + format("%.0f %.0f %.0f", f.x, f.y, f.z);
        } else info = "bell gone";
        local g = throwT.g;
        if (g != 0 && Object.Exists(g) && b != 0 && Object.Exists(b)) {
            local gp = Object.Position(g), bp = Object.Position(b), dx = gp.x - bp.x, dy = gp.y - bp.y;
            local r = throwT.h * PI / 180.0, ox = gp.x - throwT.from.x, oy = gp.y - throwT.from.y;
            info += "; guard " + Alert(g) + " " + format("%.1f", sqrt(dx * dx + dy * dy)) + " ft from the bell (guard along " + format("%.1f", ox * cos(r) + oy * sin(r)) + ", side " + format("%.1f", -ox * sin(r) + oy * cos(r)) + "), aware:" + Aware(g);
        }
        if (!("other" in throwT)) {
            local best = 0, bd = 1e9, me = Object.Position(throwT.g);
            foreach (a in ["Guard"]) {
                // nearest mission guard other than ours
                for (local o = 1; o < 4000; o++) {
                    if (o == throwT.g || !Object.Exists(o) || !Object.InheritsFrom(o, Object.Named("Guard"))) continue;
                    local q = Object.Position(o), d = (q.x - me.x) * (q.x - me.x) + (q.y - me.y) * (q.y - me.y);
                    if (d < bd) { bd = d; best = o; }
                }
            }
            throwT.other <- best;
        }
        if (throwT.other != 0 && Object.Exists(throwT.other)) info += "; mission guard [" + throwT.other + "] " + Alert(throwT.other);
        Log("bell throw +" + format("%.1f", t) + "s: " + info);
    }

    cam = null
    function V(v) { return format("(%.2f %.2f %.2f)", v.x, v.y, v.z); }
    function CamState(tag)
    {
        local pl = Object.Named("Player"), rem = "?", par = "?";
        try { rem = Camera.IsRemote(); } catch (e) { rem = "err " + e; }
        try { par = Camera.GetCameraParent(); } catch (e) { par = "err " + e; }
        Log("cam " + tag + ": remote " + rem + " parent " + par + " campos " + V(Camera.GetPosition()) + " camfacing " + V(Camera.GetFacing())
            + " player " + V(Object.Position(pl)) + " pfacing " + V(Object.Facing(pl)));
    }
    function CamStep(k)
    {
        if (k == 0) {
            local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0;
            // WorldToCamera convention: points 10 ft ahead, 3 ft left, 2 ft up
            foreach (d in [[10, 0, 0], [10, 3, 0], [10, 0, 2]]) {
                local w = vector(cp.x + cos(r) * d[0] - sin(r) * d[1], cp.y + sin(r) * d[0] + cos(r) * d[1], cp.z + d[2]);
                local c = "?";
                try { c = V(Camera.WorldToCamera(w)); } catch (e) { c = "err " + e; }
                Log("cam W2C ahead " + d[0] + " left " + d[1] + " up " + d[2] + " -> " + c);
            }
            local m = Object.BeginCreate(Object.Named("Marker"));
            Object.Teleport(m, vector(cp.x + cos(r) * 15.0, cp.y + sin(r) * 15.0, cp.z), vector(0, 0, h));
            Object.EndCreate(m);
            cam = { m = m };
            CamState("before");
        } else if ("camControl" in ::TP_DEV && ::TP_DEV.camControl) {
            CamState("control step " + k);
        } else if (k == 1) {
            local ok = "?";
            try { ok = Camera.StaticAttach(cam.m); } catch (e) { ok = "err " + e; }
            Log("cam StaticAttach -> " + ok);
            CamState("static +0");
        } else if (k == 2) CamState("static +2");
        else if (k == 3) CamState("static +3.5");
        else if (k == 4) {
            local ok = "?";
            try { ok = Camera.CameraReturn(cam.m); } catch (e) { ok = "err " + e; }
            Log("cam CameraReturn -> " + ok);
            try { ok = Camera.DynamicAttach(cam.m); } catch (e) { ok = "err " + e; }
            Log("cam DynamicAttach -> " + ok);
            CamState("dynamic +0");
        } else if (k < 10) CamState("dynamic +" + (k - 4));
        else if (k == 10) {
            local ok = "?";
            try { ok = Camera.CameraReturn(cam.m); } catch (e) { ok = "err " + e; }
            Log("cam CameraReturn -> " + ok);
            CamState("returned");
        } else CamState("after +" + (k - 10));
    }

    function ConeSetup(player)
    {
        local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0, hit = vector();
        local fz = cp.z - 2.5, wall = null;
        if (Engine.PortalRaycast(vector(cp.x, cp.y, fz), vector(cp.x + cos(r) * 60, cp.y + sin(r) * 60, fz), hit)) wall = hit;
        if (wall == null) { Log("cone test: no wall ahead"); return; }
        local pl = Object.Named("Player");
        local pp = Object.Position(pl);
        Object.Teleport(pl, vector(wall.x - cos(r) * 1.8, wall.y - sin(r) * 1.8, pp.z), vector(0, 0, h));
        local g = Object.BeginCreate(Object.Named("Guard"));
        local gx = wall.x + cos(r) * 12, gy = wall.y + sin(r) * 12;
        Object.Teleport(g, vector(gx, gy, Floor(gx, gy, cp.z + 2) + 3.2), vector(0, 0, h));
        Object.EndCreate(g);
        local c = Object.Create(Object.Named("TP_ListenCone"));
        try { Container.Add(c, player); } catch (e) { Link.Create(LinkTools.LinkKindNamed("Contains"), player, c); }
        local sel = "?";
        try { sel = DarkUI.InvSelect(c); } catch (e) { sel = "err " + e; }
        Log("cone test: wall at " + V(wall) + ", guard [" + g + "] beyond, cone [" + c + "] selected (" + sel + ")");
    }

    function EyeTokens()
    {
        local out = [], a = Object.Named("TP_EyeLook"), pl = Object.Named("Player");
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), pl, 0)) { local d = sLink(l).dest; if (a != 0 && Object.InheritsFrom(d, a)) out.append(d); }
        return out;
    }
    function EyeState(tag)
    {
        local rem = "?";
        try { rem = Camera.IsRemote(); } catch (e) {}
        local e = ::TPEye.OutEye(), ep = (e != 0) ? V(Object.Position(e)) : "-";
        Log("eye test " + tag + ": out eye " + e + " at " + ep + ", look tokens " + EyeTokens().len() + ", remote " + rem
            + ", campos " + V(Camera.GetPosition()) + ", player " + V(Object.Position(Object.Named("Player"))));
    }
    function EyeStep(k)
    {
        if (k == 0) {
            local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0;
            local o = Object.BeginCreate(Object.Named("TP_GlassEye"));
            Object.Teleport(o, vector(cp.x + cos(r) * 1.5, cp.y + sin(r) * 1.5, cp.z - 0.5), vector(0, 0, h));
            Object.EndCreate(o);
            Physics.SetVelocity(o, vector(cos(r) * 16.0, sin(r) * 16.0, 6.0));
            Log("eye test: thrown [" + o + "]");
        } else if (k == 1 || k == 4 || k == 5) {
            local t = EyeTokens();
            EyeState("before use " + k);
            if (t.len()) return t[0];          // the caller (a script) sends it "use"
        } else if (k == 6) {
            local e = ::TPEye.OutEye();
            if (e != 0) { try { Container.Add(e, Object.Named("Player")); } catch (x) { Log("pick up: " + x); } }
            EyeState("after pick-up");
        } else EyeState("step " + k);
    }

    function Portrait()
    {
        local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0;
        local d = ::TP_DEV.portraitDist, x = cp.x + cos(r) * d, y = cp.y + sin(r) * d;
        local a = Object.BeginCreate(Object.Named(::TP_DEV.portrait));
        Object.Teleport(a, vector(x, y, Floor(x, y, cp.z) + 3.2), vector(0, 0, h + 180));
        Object.EndCreate(a);
        try { Property.SetSimple(a, "SelfLit", ::TP_DEV.portraitLight); Property.SetSimple(a, "SelfLitRad", 14.0); } catch (e) { Log("light: " + e); }
        try { Property.SetSimple(a, "AI_Vision", 0); Property.SetSimple(a, "AI_Hearing", 0); } catch (e) { Log("senses: " + e); }   // he stays put, idle
        Log("portrait: " + ::TP_DEV.portrait + " [" + a + "]");
    }

    // ---- Smoke and Mist tour ----
    amb = null
    function AmbStep(player, k)
    {
        local pp = Object.Position(player);
        if (k == 0 || k == 2) {
            if (k == 2) k = 4;
            local arch = Object.Named(k == 0 ? "Torch" : "TP_WaterMist"), best = 0, bd = 1e9;
            for (local o = 1; o <= 8192; o++) {
                if (!Object.Exists(o) || !Object.InheritsFrom(o, arch)) continue;
                local d = (Object.Position(o) - pp).Length();
                if (d < bd) { bd = d; best = o; }
            }
            if (best == 0) { Log("amb: none found"); return; }
            // bring it to the player (never move the player into unknown geometry)
            local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0;
            local d = (k == 0) ? 4.0 : 9.0, x = cp.x + cos(r) * d, y = cp.y + sin(r) * d;
            if (k == 0) {
                amb = best;
                Object.Teleport(best, vector(x, y, cp.z - 1.6), vector(0, 0, h + 180));
            } else Object.Teleport(best, vector(x, y, Floor(x, y, cp.z) + 0.25), vector(0, 0, 0));
            Log("amb: moved " + Object.GetName(Object.Archetype(best)) + " " + best + " (was " + bd + " ft away) " + d + " ft in front");
        } else if (k == 1 && amb) {
            foreach (l in Link.GetAll(LinkTools.LinkKindNamed("ParticleAttachement"), 0, amb)) {
                local fx = sLink(l).source, act = "?";
                try { act = Property.Get(fx, "ParticleGroup", "Active"); } catch (e) {}
                Log("amb:   attached " + Object.GetName(Object.Archetype(fx)) + " " + fx + " at " + Object.Position(fx) + " active " + act);
            }
            Log("amb:   torch at " + Object.Position(amb));
        } else if (k == 3 && amb) {
            local r = null;
            try { r = ActReact.Stimulate(amb, Object.Named("WaterStim"), 50.0, player); } catch (e) { r = e; }
            Log("amb: doused torch " + amb + " -> " + r);
        }
    }

    // ---- Frame rate probe ----
    function FpsStress(player)
    {
        local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0;
        local fx = cos(r), fy = sin(r), sx = -fy, sy = fx, f = Floor(cp.x + fx * 12, cp.y + fy * 12, cp.z);
        local mist = Object.Named("TP_WaterMist"), torch = Object.Named("Torch"), nm = 0, nt = 0;
        for (local o = 1; o <= 8192; o++) {
            if (!Object.Exists(o)) continue;
            if (mist != 0 && Object.InheritsFrom(o, mist)) {
                local a = 6.0 + (nm % 8) * 3.0, b = ((nm / 8) % 10) * 3.0 - 15.0;
                Object.Teleport(o, vector(cp.x + fx * a + sx * b, cp.y + fy * a + sy * b, f + 0.25), vector(0, 0, 0));
                nm++;
            } else if (nt < 20 && Object.InheritsFrom(o, torch)) {
                local b = nt * 1.5 - 14.0;
                Object.Teleport(o, vector(cp.x + fx * 10 + sx * b, cp.y + fy * 10 + sy * b, cp.z - 1.6), vector(0, 0, h + 180));
                nt++;
            }
        }
        Log("fps: stress - " + nm + " mist emitters and " + nt + " torches in view");
    }

    function BellClear()
    {
        if (bell != null && ("g" in bell) && Object.Exists(bell.g)) Object.Destroy(bell.g);
        if (bell != null && ("mk" in bell) && Object.Exists(bell.mk)) Object.Destroy(bell.mk);
        if (bell != null && ("arrow" in bell) && Object.Exists(bell.arrow)) Object.Destroy(bell.arrow);
    }

    function Inventory(player)
    {
        local k = LinkTools.LinkKindNamed("Contains");
        foreach (l in Link.GetAll(k, player, 0)) {
            local o = sLink(l).dest;
            local line = "  carrying [" + o + "] " + Object.GetName(Object.Archetype(o));
            try { line += "  cycle=" + Property.Get(o, "InvCycleOrder"); } catch (e) {}
            try { if (Property.Possessed(o, "StackCount")) line += "  x" + Property.Get(o, "StackCount"); } catch (e) {}
            Log(line);
        }
    }

    function Name(archName, label, combine)
    {
        local a = Object.Named(archName);
        if (a == 0) return 0;
        Property.SetSimple(a, "GameName", "@tp: \"" + label + "\"");
        Property.SetSimple(a, "CombineType", combine);
        Property.SetSimple(a, "SalePrice", 10);
        return a;
    }

    function Stock(store, arch, n, label)
    {
        if (arch == 0) { Log("can't stock " + label + " (archetype missing)"); return; }
        local o = Object.Create(arch);
        Object.SetName(o, "TP_Dev_" + label);
        Property.SetSimple(o, "StackCount", n);
        Property.SetSimple(o, "SalePrice", 10);
        PutIn(o, store);
        Log("stocked " + n + "x " + label + " @ 10g");
    }

    // gearDump: log the start point's contents once per mission (starting-gear survey)
    function GearDump()
    {
        if (!(("gearDump" in ::TP_DEV) && ::TP_DEV.gearDump) || Quest.Exists("tp_dev_gd")) return;
        Quest.Set("tp_dev_gd", 1, eQuestDataType.kQuestDataMission);
        local s = string(); Version.GetMap(s);
        foreach (who in ["StartingPoint", "Player"]) {
            local c = 0;
            if (who == "Player") c = Object.Named("Player");
            else foreach (n in ["StartingPoint", "Starting Point", "Start Point", "StartPoint"]) if (c == 0 && Object.Named(n) > 0) c = Object.Named(n);
            local line = "";
            if (c > 0) foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), c, 0)) {
                local o = sLink(l).dest;
                local n = Property.Possessed(o, "StackCount") ? Property.Get(o, "StackCount") : 1;
                line += " " + Object.GetName(Object.Archetype(o)) + "=" + n;
            }
            Log("GEAR " + s.tostring() + " " + who + "(" + c + "):" + line);
        }
    }

    function StockTests()
    {
        if (Quest.Exists("tp_dev_stocked") || Object.Named("TP_Dev_rope") > 0) return;
        local store = FindStore();
        if (store == 0) return;
        Quest.Set("tp_dev_stocked", 1, eQuestDataType.kQuestDataMission);

        // Sleep Dart test B removed: suspected of jamming weapon switching (session 2+3).
        Stock(store, Object.Named("RopeArrow"), 4, "rope");

        if (::TP_DEV.bonusGold > 0) {
            local sp = Object.Named("StartingPoint");
            if (sp == 0) sp = Object.Named("Starting Point");
            if (sp != 0) {
                local p = Object.Create(Object.Named("Purse"));
                Object.SetName(p, "TP_Dev_Gold");
                Property.Set(p, "Loot", "Gold", ::TP_DEV.bonusGold);
                Property.Set(p, "Loot", "Gems", 0);
                Property.Set(p, "Loot", "Art", 0);
                if (::TP_DEV.carryTest)
                    try { Property.SetSimple(p, "GameName", "@LOOT: \"Saved purse\nGold: " + ::TP_DEV.bonusGold + "\""); } catch (e) { Log("label ERROR: " + e); }
                PutIn(p, sp);
                Log("added " + ::TP_DEV.bonusGold + " bonus gold");
            }
        }
        // item carry-over test: put carried items in the start point before the shop
        if (::TP_DEV.carryTest) {
            local sp = Object.Named("StartingPoint");
            if (sp == 0) sp = Object.Named("Starting Point");
            foreach (it in [["Water", 7], ["Flashbomb", 2], ["TP_GlassEye", 1], ["TP_SleepDart", 3]]) {
                local a = Object.Named(it[0]);
                if (a == 0 || sp == 0) { Log("carry test: can't give " + it[0] + " (sp " + sp + ")"); continue; }
                local o = Object.Create(a);
                if (it[1] > 1 || Property.Possessed(a, "StackCount")) Property.SetSimple(o, "StackCount", it[1]);
                PutIn(o, sp);
                Log("carry test: " + it[1] + "x " + it[0] + " -> start point " + sp);
            }
            // a label-only entry for the saved gold (purses are folded into Cash)
            foreach (la in ["Scroll", "Tulz"]) {
                local a = Object.Named(la);
                if (a == 0) { Log("carry test: no archetype " + la); continue; }
                local o = Object.Create(a);
                try { Property.SetSimple(o, "ModelName", Property.Get(Object.Named("Purse"), "ModelName")); } catch (e) { Log("model ERROR: " + e); }
                Property.SetSimple(o, "GameName", "@tpp: \"Saved purse (" + la + "): 155 gold\"");
                Property.SetSimple(o, "GameDesc", "@tpp: \"Gold you didn't spend last time. It's already in your cash.\"");
                PutIn(o, sp);
                Log("carry test: label on " + la + " = " + o);
            }
            local names = "";
            foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), sp, 0)) {
                local o = sLink(l).dest;
                names += " " + Object.GetName(Object.Archetype(o)) + "(" + o + ")";
            }
            Log("carry test: start point holds:" + names);
        }
    }
};


class TPDevCtl extends SqRootScript
{
    function OnSchemaDone()
    {
        local t = "?";
        try { if (::TPDev.bell != null && ("t0" in ::TPDev.bell)) t = format("%.2f", time() - ::TPDev.bell.t0); } catch (e) {}
        ::TPDev.Log("schema done: " + message().name + " after " + t + " s");
    }
    function OnSoundDone() { ::TPDev.Log("sound done: " + message().name); }

    constructor()
    {
        try { ::TPDev.GearDump(); ::TPDev.Report(); ::TPDev.StockTests(); } catch (e) { ::TPDev.Log("ERROR: " + e); }
        if (("storeDump" in ::TP_DEV) && ::TP_DEV.storeDump) try {
            local store = ::TPDev.FindStore(), i = 0;
            foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), store, 0)) {
                local o = sLink(l).dest, n = "";
                try { n = Property.Get(o, "GameName"); } catch (e) {}
                ::TPDev.Log("store " + (i++) + ": link " + l + " obj " + o + " arch " + Object.Archetype(o) + " " + Object.GetName(Object.Archetype(o)) + " '" + n + "'");
            }
        } catch (e) { ::TPDev.Log("store dump ERROR: " + e); }
    }

    function OnBeginScript()
    {
        SetOneShotTimer("TPDevTG", 0.2);      // test harness (tg.ps1) waits for this line
        if (("giveItems" in ::TP_DEV) && ::TP_DEV.giveItems.len() > 0 && !("TPDevGiven" in getroottable())) {
            ::TPDevGiven <- true;          // BeginScript can fire many times per load
            local have = {};
            foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), self, 0))
                have[Object.GetName(Object.Archetype(sLink(l).dest)).tolower()] <- true;
            foreach (a in ::TP_DEV.giveItems) {
                if (a.tolower() in have) continue;
                try {
                    local o = Object.Create(Object.Named(a));
                    try { Container.Add(o, self); } catch (e) { Link.Create(LinkTools.LinkKindNamed("Contains"), self, o); }
                    ::TPDev.Log("gave " + a);
                } catch (e) { ::TPDev.Log("couldn't give " + a + ": " + e); }
            }
        }
        // giveLoot: gold added to Garrett's loot once per game (counts at mission end, e.g. for the fence's cut test)
        if (("giveLoot" in ::TP_DEV) && ::TP_DEV.giveLoot > 0 && Quest.Exists("DrSMoneyStart") && !("TPDevLootGiven" in getroottable())) {
            ::TPDevLootGiven <- true;
            try {
                local o = Object.Create(Object.Named("Purse"));
                Property.Set(o, "Loot", "Gold", ::TP_DEV.giveLoot); Property.Set(o, "Loot", "Gems", 0); Property.Set(o, "Loot", "Art", 0);
                Container.Add(o, self, 0, 1);   // combines with Garrett's loot (as co-op's loot stand-ins)
                ::TPDev.Log("gave " + ::TP_DEV.giveLoot + "g of loot");
            } catch (e) { ::TPDev.Log("couldn't give loot: " + e); }
        }
        try { ::TPDev.Inventory(self); } catch (e) { ::TPDev.Log("ERROR listing inventory: " + e); }
        if (("showcase" in ::TP_DEV) && ::TP_DEV.showcase.len() > 0) SetOneShotTimer("TPDevShow", 1.5);
        if (("flareShot" in ::TP_DEV) && ::TP_DEV.flareShot != null && !("TPDevShotArmed" in getroottable())) {
            ::TPDevShotArmed <- true;
            SetOneShotTimer("TPDevShot", 3.0, 0);
            if (::TP_DEV.giveFlares > 0) {
                try {
                    local f = Object.Create(Object.Named("TP_FlareArrow"));
                    Property.SetSimple(f, "StackCount", ::TP_DEV.giveFlares);
                    Container.Add(f, self);
                } catch (e) { ::TPDev.Log("give flares: " + e); }
            }
        }
        if (("portrait" in ::TP_DEV) && ::TP_DEV.portrait != null && !("TPDevPortraitArmed" in getroottable())) {
            ::TPDevPortraitArmed <- true;
            SetOneShotTimer("TPDevPortrait", 3.0);
        }
        if (("fpsProbe" in ::TP_DEV) && ::TP_DEV.fpsProbe && !("TPDevFpsArmed" in getroottable())) {
            ::TPDevFpsArmed <- true;
            ::TPDevFps <- { last = 0, n = 0 };
            ::TPDevFpsOverlay <- class extends IDarkOverlayHandler {
                function DrawHUD() {
                    local t = time(), F = ::TPDevFps;
                    if (t != F.last) { if (F.last != 0) print("[DEV] fps " + F.n); F.last = t; F.n = 0; }
                    F.n++;
                }
            };
            ::g_TPDevFps <- ::TPDevFpsOverlay();
            DarkOverlay.AddHandler(::g_TPDevFps);
            SetOneShotTimer("TPDevFpsStress", 8.0);
        }
        if (("ambTour" in ::TP_DEV) && ::TP_DEV.ambTour && !("TPDevAmbArmed" in getroottable())) {
            ::TPDevAmbArmed <- true;
            SetOneShotTimer("TPDevAmb", 3.0, 0);
        }
        if (("eyeTest" in ::TP_DEV) && ::TP_DEV.eyeTest && !("TPDevEyeArmed" in getroottable())) {
            ::TPDevEyeArmed <- true;
            SetOneShotTimer("TPDevEye", 3.0, 0);
        }
        if (("coneTest" in ::TP_DEV) && ::TP_DEV.coneTest && !("TPDevConeArmed" in getroottable())) {
            ::TPDevConeArmed <- true;
            SetOneShotTimer("TPDevCone", 3.0, 0);
        }
        if (("camProbe" in ::TP_DEV) && ::TP_DEV.camProbe && !("TPDevCamArmed" in getroottable())) {
            ::TPDevCamArmed <- true;
            SetOneShotTimer("TPDevCam", 2.0, 0);
        }
        if (("bellThrow" in ::TP_DEV) && ::TP_DEV.bellThrow != null && !("TPDevThrowArmed" in getroottable())) {
            ::TPDevThrowArmed <- true;
            SetOneShotTimer("TPDevThrow", ("throwDelay" in ::TP_DEV) ? ::TP_DEV.throwDelay : 3.0, 0);
            if (::TP_DEV.giveBells > 0) {
                try {
                    local f = Object.Create(Object.Named("TP_DecoyBell"));
                    Property.SetSimple(f, "StackCount", ::TP_DEV.giveBells);
                    Container.Add(f, self);
                } catch (e) { ::TPDev.Log("give bells: " + e); }
            }
        }
        if (("bellProbe" in ::TP_DEV) && ::TP_DEV.bellProbe != null && !("TPDevBellArmed" in getroottable())) {
            ::TPDevBellArmed <- true;
            SetOneShotTimer("TPDevBell", 3.0, 0);
        }
        if (("flareTest" in ::TP_DEV) && ::TP_DEV.flareTest && !("TPDevFlareArmed" in getroottable())) {
            ::TPDevFlareArmed <- true;
            SetOneShotTimer("TPDevFlare", 3.0, 0);
        }
        if (("susProbe" in ::TP_DEV) && ::TP_DEV.susProbe && !("TPDevSusArmed" in getroottable())) {
            ::TPDevSusArmed <- true;
            SetOneShotTimer("TPDevSus", 3.0, 0);
        }
        if (("findsLooseTest" in ::TP_DEV) && ::TP_DEV.findsLooseTest && !("TPDevFLArmed" in getroottable())) {
            ::TPDevFLArmed <- true;
            SetOneShotTimer("TPDevFL", 3.0, 0);
        }
        if (("flareWall" in ::TP_DEV) && ::TP_DEV.flareWall && !("TPDevFWArmed" in getroottable())) {
            ::TPDevFWArmed <- true;
            SetOneShotTimer("TPDevFW", 3.0, 0);
        }
        if (("findsFrob" in ::TP_DEV) && ::TP_DEV.findsFrob && !("TPDevFFArmed" in getroottable())) {
            ::TPDevFFArmed <- true;
            SetOneShotTimer("TPDevFF", 3.0, 0);
        }
        if (("findsVisit" in ::TP_DEV) && ::TP_DEV.findsVisit && !("TPDevFVArmed" in getroottable())) {
            ::TPDevFVArmed <- true;
            SetOneShotTimer("TPDevFV", 4.0, 0);
        }
        if (("eyeSmokeTest" in ::TP_DEV) && ::TP_DEV.eyeSmokeTest && !("TPDevESArmed" in getroottable())) {
            ::TPDevESArmed <- true;
            SetOneShotTimer("TPDevES", 3.0, 0);
        }
        if (("eyeGuardTest" in ::TP_DEV) && ::TP_DEV.eyeGuardTest && !("TPDevEyeGArmed" in getroottable())) {
            ::TPDevEyeGArmed <- true;
            SetOneShotTimer("TPDevEyeG", 3.0, 0);
        }
        if (("ropeProbe" in ::TP_DEV) && ::TP_DEV.ropeProbe && !("TPDevRopeArmed" in getroottable())) {
            ::TPDevRopeArmed <- true;
            SetOneShotTimer("TPDevRope", 3.0, 0);
        }
        if (("hudRow" in ::TP_DEV) && ::TP_DEV.hudRow && !("TPDevHudRowArmed" in getroottable())) {
            ::TPDevHudRowArmed <- true;
            SetOneShotTimer("TPDevHudRow", 3.0, 0);
        }
        if (("slowTest" in ::TP_DEV) && ::TP_DEV.slowTest && !("TPDevSlowArmed" in getroottable())) {
            ::TPDevSlowArmed <- true;
            SetOneShotTimer("TPDevSlow", 3.0, 0);
        }
        if (("fallProbe" in ::TP_DEV) && ::TP_DEV.fallProbe && !("TPDevFallArmed" in getroottable())) {
            ::TPDevFallArmed <- true;
            SetOneShotTimer("TPDevFall", 3.0, 0);
        }
        if (("mboxCheck" in ::TP_DEV) && ::TP_DEV.mboxCheck && !("TPDevMBCArmed" in getroottable())) {
            ::TPDevMBCArmed <- true;
            SetOneShotTimer("TPDevMBC", 2.5, 0);
        }
        if (("mboxAway" in ::TP_DEV) && ::TP_DEV.mboxAway && !("TPDevAwayArmed" in getroottable())) {
            ::TPDevAwayArmed <- true;
            SetOneShotTimer("TPDevAway", 2.5, 0);
        }
        if (("fadeSweep" in ::TP_DEV) && ::TP_DEV.fadeSweep.len() > 0 && !("TPDevSweepArmed" in getroottable())) {
            ::TPDevSweepArmed <- true;
            SetOneShotTimer("TPDevSweep", 3.0, 0);
        }
        if (("soundProbe" in ::TP_DEV) && ::TP_DEV.soundProbe && !("TPDevSndArmed" in getroottable())) {
            ::TPDevSndArmed <- true;
            SetOneShotTimer("TPDevSnd", 3.0, 0);
        }
        if (("oggTest" in ::TP_DEV) && ::TP_DEV.oggTest && !("TPDevOggArmed" in getroottable())) {
            ::TPDevOggArmed <- true;
            SetOneShotTimer("TPDevOgg", 3.0);
        }
        if (("mboxTour" in ::TP_DEV) && ::TP_DEV.mboxTour && !("TPDevTourArmed" in getroottable())) {
            ::TPDevTourArmed <- true;
            SetOneShotTimer("TPDevTour0", 2.0);
        }
        if (("musicTest" in ::TP_DEV) && ::TP_DEV.musicTest && !("TPDevMusicDone" in getroottable())) {
            ::TPDevMusicDone <- true;
            SetOneShotTimer("TPDevMusic", 2.0);
        }
        local secs = ::TP_DEV.autowinSeconds;
        local maps = ::TP_DEV.autowinMaps;
        if (secs > 0 && (maps.len() == 0 || maps.find(::TPDev.MapName()) != null)) {
            SetOneShotTimer("TPDevWin", secs.tofloat());
            ::TPDev.Log("auto-win in " + secs + "s");
        }
    }

    function OnTimer()
    {
        local n = message().name;
        if (n == "TPDevMusic") {
            try {
                local b = ::TPDev.MusicTest();       // [A, B]: A plays the tune once, B loops
                if (b != 0) { SetOneShotTimer("TPDevMusicA", 8.0, b[0]); SendMessage(b[1], "TPMBoxPlay"); }
            } catch (e) { ::TPDev.Log("music test ERROR: " + e); }
            return;
        }
        if (n == "TPDevFL") {
            // data = step (0.5 s): 0 lay, 1..15 watch, 16 pick up, 20 throw bomb + bell, 21..28 watch
            local k = message().data;
            try {
                if (k == 0) ::TPDev.FindsLoose(self);
                else if (k == 16) { if (("findsLooseKeep" in ::TP_DEV) && ::TP_DEV.findsLooseKeep) { ::TPDev.Log("finds loose test: left lying"); return; } ::TPDev.FindsPickUp(self); }
                else if (k % 2 == 0) ::TPDev.FindsLooseReport("t" + (k * 0.5));
                if (k < 18) SetOneShotTimer("TPDevFL", 0.5, k + 1);
                else ::TPDev.Log("finds loose test: done");
            } catch (e) { ::TPDev.Log("finds loose test ERROR: " + e); }
            return;
        }
        if (n == "TPDevFW") {
            try {
                if (message().data == 0) { ::TPDev.FlareWall(self); SetOneShotTimer("TPDevFW", 0.05, 1); }
                else if (message().data == 2) ::TPDev.FlareLitReport();
                else if (::TPDev.FlareWallReport()) SetOneShotTimer("TPDevFW", 0.05, 1);
                else SetOneShotTimer("TPDevFW", 3.0, 2);
            } catch (e) { ::TPDev.Log("flare wall ERROR: " + e); }
            return;
        }
        if (n == "TPDevFF") {
            local k = message().data;
            try {
                if (k == 0) { ::TPDev.FindsFrob(self); SetOneShotTimer("TPDevFF", 5.0, 1); }
                else ::TPDev.FindsFrobReport(self);
            } catch (e) { ::TPDev.Log("finds frob ERROR: " + e); }
            return;
        }
        if (n == "TPDevFV") { try { ::TPDev.FindsVisit(self); } catch (e) { ::TPDev.Log("finds visit ERROR: " + e); } return; }
        if (n == "TPDevES") {
            local k = message().data;
            try {
                if (k == 0) { if (!::TPDev.EyeSmoke(self)) return; }
                else ::TPDev.EyeSmokeReport(k);
                if (k < 25) SetOneShotTimer("TPDevES", 1.0, k + 1);
                else ::TPDev.Log("eye smoke test: done");
            } catch (e) { ::TPDev.Log("eye smoke test ERROR: " + e); }
            return;
        }
        if (n == "TPDevSus") {
            // data = variant * 100 + step: 0 drop, 1..16 watch (0.5 s), 17 clear
            local d = message().data, k = d / 100, st = d % 100;
            try {
                if (k >= ::TP_DEV.susVariants.len()) { ::TPDev.Log("sus probe: done"); return; }
                if (st == 0) { if (!::TPDev.SusDrop(self, k)) return; }
                else if (st < 25) { ::TPDev.SusWatch(st * 0.5); if (st == 24) { SetOneShotTimer("TPDevSus", 0.5, (k + 1) * 100 - 1); return; } }
                else { Object.Destroy(::TPDev.sus.e); SetOneShotTimer("TPDevSus", 3.0, (k + 1) * 100); return; }
                SetOneShotTimer("TPDevSus", 0.5, d + 1);
            } catch (e) { ::TPDev.Log("sus probe ERROR: " + e); }
            return;
        }
        if (n == "TPDevEyeG") {
            local k = message().data;
            try {
                if (k == 0) {
                    if (("eyeSubs" in ::TP_DEV) && ::TP_DEV.eyeSubs) { local r = "?"; try { r = Debug.Command("enable_subtitles", "1") + "/" + Debug.Command("enable_sub_bark", "1"); } catch (e2) { r = "err " + e2; } ::TPDev.Log("subtitles on -> " + r); }
                    if (!::TPDev.EyeGuardSetup(self)) return;
                }
                else if (k == 20 && ("eyeSubs" in ::TP_DEV) && ::TP_DEV.eyeSubs) { local r = "?"; try { r = Debug.Command("enable_subtitles", "0") + "/" + Debug.Command("enable_sub_bark", "0"); } catch (e2) { r = "err " + e2; } ::TPDev.Log("subtitles off -> " + r); }
                else if (k < 30) {
                    ::TPDev.EyeGuardReport("t" + k);
                    if (!("spk" in ::TPDev)) ::TPDev.spk <- {};
                    try {
                        foreach (g in ::TPEye.People()) {
                            local tm = -1, cc = -1;
                            try { tm = Property.Get(g, "Speech", "Time"); cc = Property.Get(g, "Speech", "Concept"); } catch (e2) {}
                            if ((g in ::TPDev.spk) && ::TPDev.spk[g] != tm) ::TPDev.Log("eye guard test t" + k + ": SPEECH from " + g + " concept " + cc + " time " + tm);
                            ::TPDev.spk[g] <- tm;
                        }
                    } catch (e2) { ::TPDev.Log("speech poll: " + e2); }
                }
                else if (k == 30) { local t = ::TPDev.EyeGuardReport("look"); if (t) SendMessage(t, "FrobInvBegin"); }
                else if (k < 36) ::TPDev.EyeGuardReport("looking " + (k - 30));
                else if (k == 36) {
                    local t = ::TPDev.EyeGuardReport("stop"); if (t) SendMessage(t, "FrobInvBegin");
                    local g = ::TPDev.eg.g, gp = Object.Position(g), f = Object.Facing(g).z * PI / 180.0;
                    Object.Teleport(self, vector(gp.x - cos(f) * 3.0, gp.y - sin(f) * 3.0, gp.z), vector(0, 0, Object.Facing(g).z));
                }
                else if (k == 37) ::TPDev.EyeGuardReport("behind");
                else if (k == 38) { ActReact.Stimulate(::TPDev.eg.g, Object.Named("Knockout"), 100.0, self); ::TPDev.Log("eye guard test: knocked him out"); }
                else if (k == 41) { local t = ::TPDev.EyeGuardReport("KO look"); if (t) SendMessage(t, "FrobInvBegin"); }
                else if (k == 45) { local t = ::TPDev.EyeGuardReport("KO stop"); if (t) SendMessage(t, "FrobInvBegin"); }
                else if (k == 46) { try { Damage.Slay(::TPDev.eg.g, self); } catch (e2) { ::TPDev.Log("slay: " + e2); } ::TPDev.Log("eye guard test: killed him"); }
                else if (k == 50) { local t = ::TPDev.EyeGuardReport("dead look"); if (t) SendMessage(t, "FrobInvBegin"); }
                else if (k == 54) { local t = ::TPDev.EyeGuardReport("dead stop"); if (t) SendMessage(t, "FrobInvBegin"); }
                else if (k > 56) { ::TPDev.EyeGuardReport("end"); return; }
                else ::TPDev.EyeGuardReport("t" + k);
                SetOneShotTimer("TPDevEyeG", k == 0 ? 0.5 : 0.5, k + 1);
            } catch (e) { ::TPDev.Log("eye guard test ERROR: " + e); }
            return;
        }
        if (n == "TPDevRope") {
            // data: 1000 + i = search (fire a plain arrow, flags 0, at candidate i); then variant * 10 + step
            local d = message().data;
            try {
                if (d == 0) { ::TPDev.RopeSetup(); SetOneShotTimer("TPDevRope", 0.2, 1000); return; }
                local R = ::TPDev.rope;
                if (d >= 2000) {                       // search: check the result
                    local got = ::TPDev.Ropes() > R.before;
                    ::TPDev.Log("rope probe: wall " + R.ci + " " + (got ? "takes ropes (skip)" : "REJECTS ropes - testing here"));
                    if (!got) { SetOneShotTimer("TPDevRope", 0.5, 10); return; }
                    R.ci++; SetOneShotTimer("TPDevRope", 0.2, 1000); return;
                }
                if (d >= 1000) {
                    if (R.ci >= R.cands.len() || R.ci >= 10) { ::TPDev.Log("rope probe: no wall rejected a rope arrow"); return; }
                    R.wall = R.cands[R.ci][1];
                    ::TPDev.RopeFire(0); SetOneShotTimer("TPDevRope", 2.0, 2000); return;
                }
                local k = d / 10, st = d % 10;
                if (k >= ::TP_DEV.ropeVariants.len()) { ::TPDev.Log("rope probe: done; " + ::TPDev.SetAttach(0)); return; }
                local v = ::TP_DEV.ropeVariants[k];
                if (st == 0) { ::TPDev.RopeFire(k); SetOneShotTimer("TPDevRope", v[2] > 0 ? v[2] : 1.0, d + 1); }
                else if (st == 1) { if (v[2] > 0) ::TPDev.Log("rope probe [" + v[0] + "]: cleared: " + ::TPDev.SetAttach(0)); SetOneShotTimer("TPDevRope", 2.0, d + 1); }
                else {
                    local a = R.arrow, where = "gone";
                    if (Object.Exists(a)) where = ::TPDev.V(Object.Position(a));
                    local nr = ::TPDev.NewestRope(), mdl = "-";
                    if (nr != 0) try { mdl = Property.Get(nr, "ModelName"); } catch (e) {}
                    ::TPDev.Log("rope probe [" + v[0] + "]: " + (::TPDev.Ropes() > R.before ? "ROPE" : "no rope") + ", arrow " + where + ", newest rope " + nr + " model " + mdl + ", flags " + ::TPDev.Flags());
                    if (v[1] >= 0) ::TPDev.SetAttach(0);
                    SetOneShotTimer("TPDevRope", 0.5, (k + 1) * 10);
                }
            } catch (e) { ::TPDev.Log("rope probe ERROR: " + e); }
            return;
        }
        // HUD row: the four status icons used one after another (eye, feather, skull, flask); the
        // feather (5 s) and the eye (10 s) wear off and the others should close up behind the gem.
        if (n == "TPDevHudRow") {
            local k = message().data;
            local arches = ["TP_InvisPotion", "TP_SlowFall", "TP_GraveDust", "TP_BlessedOil"];
            local RowText = function() {
                local t = "";
                if ("TPHudRow" in getroottable()) foreach (e in ::TPHudRow) t += " " + e.id + "@" + e.w;
                return t == "" ? " (empty)" : t;
            };
            try {
                if (k < arches.len()) {
                    local o = Object.Create(Object.Named(arches[k]));
                    Property.SetSimple(o, "StackCount", 2);
                    Container.Add(o, self);
                    SendMessage(o, "FrobInvEnd");
                    if (arches[k] == "TP_BlessedOil" && Object.Exists(o)) SendMessage(o, "FrobInvEnd");   // 10 blows: the widest count
                    ::TPDev.Log("hud row: used " + arches[k] + "; row" + RowText());
                    SetOneShotTimer("TPDevHudRow", k + 1 < arches.len() ? 0.7 : 2.0, k + 1);
                    if (k == 0) SetOneShotTimer("TPDevHudProbe", 0.5, 1);
                } else if (k == arches.len()) {
                    ::TPDev.Log("hud row: all four; row" + RowText());
                    SetOneShotTimer("TPDevHudRow", 8.0, k + 1);
                    // the wheel opened and closed twice, then a look through a scouting orb, while
                    // the icons show (their layers must survive the others')
                    SetOneShotTimer("TPDevHudOther", 0.2, 0);
                } else {
                    ::TPDev.Log("hud row: eye and feather worn off; row" + RowText());
                }
            } catch (e) { ::TPDev.Log("hud row ERROR: " + e); }
            return;
        }
        if (n == "TPDevHudOther") {
            local k = message().data, W = ("TPWheel" in getroottable()) ? ::TPWheel : null;
            try {
                if (k == 0 || k == 2) { if (W) W.Open("tools"); ::TPDev.Log("hud other: wheel open " + (W ? W.open : "no wheel") + (W ? " layers " + W.bgLayer + "," + W.ringLayer + "," + W.spinLayer + "," + W.ptrLayer : "")); }
                else if (k == 1 || k == 3) { if (W) W.Close(false); ::TPDev.Log("hud other: wheel closed"); }
                else if (k == 4) {
                    local o = Object.Create(Object.Named(::TPOrb.ARCH));
                    Container.Add(o, self);
                    SendMessage(o, "FrobInvEnd");
                    ::TPDev.Log("hud other: orb thrown");
                } else if (k == 5) { ::TPDev.Log("hud other: orb lens layer " + ::TPOrb.lensLayer + ", view " + (::TPOrb.view != null)); ::TPOrb.Stop("test"); ::TPDev.Log("hud other: orb view back"); }
                if (k < 5) SetOneShotTimer("TPDevHudOther", k == 4 ? 1.5 : (k == 1 ? 0.2 : (k == 2 ? 1.0 : 0.5)), k + 1);
            } catch (e) { ::TPDev.Log("hud other ERROR: " + e); }
            return;
        }
        // HUD row probe: every icon's bitmap/layer handles and alpha, every 0.5 s for 12 s
        if (n == "TPDevHudProbe") {
            local k = message().data, t = "";
            foreach (nm in ["TPInvis", "TPSlow", "TPGDust", "TPOil"]) {
                if (!(nm in getroottable())) continue;
                local T = getroottable()[nm];
                t += " " + nm + " bm " + T.iconBm + " layer " + T.iconLayer + (("iconAlpha" in T) ? " a " + T.iconAlpha : "") + ";";
            }
            ::TPDev.Log("hud probe " + (k * 0.5) + "s:" + t);
            if (k < 24) SetOneShotTimer("TPDevHudProbe", 0.5, k + 1);
            return;
        }
        if (n == "TPDevSlow") {
            local k = message().data;
            try {
                if (k == 0) {
                    local o = Object.Create(Object.Named("TP_SlowFall"));
                    Property.SetSimple(o, "StackCount", 2);
                    Container.Add(o, self);
                    ::TPDev.slowPot <- o;
                    ::TPDev.Log("slow test: gave potion [" + o + "] x2, gravity " + ::TPDev.Grav(self));
                    SendMessage(o, "FrobInvEnd");
                    local n = "gone";
                    try { if (Object.Exists(o)) n = Property.Get(o, "StackCount"); } catch (e) {}
                    ::TPDev.Log("slow test: drank one; stack now " + n + ", gravity " + ::TPDev.Grav(self));
                    SetOneShotTimer("TPDevSlow", 1.0, 1);
                } else if (k == 1) {
                    ::TP_DEV.fallVariants = [["potion / 40", 0.5, 0, 40.0]];
                    ::TPDev.FallStart(self, 0);
                    try { Physics.SetGravity(self, 0.5); } catch (e) {}   // FallStart set the variant's gravity; same value
                    SetOneShotTimer("TPDevSlow", 0.05, 2);
                } else if (k == 2) {
                    if (::TPDev.FallTick(self, true)) SetOneShotTimer("TPDevSlow", 0.05, 2);
                    else SetOneShotTimer("TPDevSlow", 1.0, 3);
                } else if (k < 40) {
                    if (k % 4 == 3) ::TPDev.Log("slow test: t+" + (k - 3) + " s after landing, gravity " + ::TPDev.Grav(self) + ", HP " + ::TPDev.HP(self));
                    SetOneShotTimer("TPDevSlow", 1.0, k + 1);
                }
            } catch (e) { ::TPDev.Log("slow test ERROR: " + e); }
            return;
        }
        if (n == "TPDevFall") {
            // data = variant * 1000 + tick (0 = start)
            local d = message().data, k = d / 1000, tk = d % 1000;
            try {
                if (k >= ::TP_DEV.fallVariants.len()) { ::TPDev.Log("fall probe: done"); return; }
                if (tk == 0) { ::TPDev.FallStart(self, k); SetOneShotTimer("TPDevFall", 0.05, d + 1); }
                else if (::TPDev.FallTick(self)) SetOneShotTimer("TPDevFall", 0.05, d + 1);
                else SetOneShotTimer("TPDevFall", 1.5, (k + 1) * 1000);
            } catch (e) { ::TPDev.Log("fall probe ERROR: " + e); try { Physics.SetGravity(self, 1.0); } catch (e2) {} }
            return;
        }
        if (n == "TPDevFpsStress") { try { ::TPDev.FpsStress(self); } catch (e) { ::TPDev.Log("fps stress ERROR: " + e); } return; }
        if (n == "TPDevAmb") {
            local k = message().data;
            try { ::TPDev.AmbStep(self, k); } catch (e) { ::TPDev.Log("amb ERROR: " + e); }
            if (k < 4) SetOneShotTimer("TPDevAmb", 4.0, k + 1);
            return;
        }
        if (n == "TPDevPortrait") { try { ::TPDev.Portrait(); } catch (e) { ::TPDev.Log("portrait ERROR: " + e); } return; }
        if (n == "TPDevEye") {
            local k = message().data;
            try { local tok = ::TPDev.EyeStep(k); if (tok) SendMessage(tok, "FrobInvBegin"); } catch (e) { ::TPDev.Log("eye test ERROR: " + e); }
            // 0 throw 3 s; 1 look 6 s; 2 8 s; 3 11 s; 4 look 12 s; 5 look (off) 14 s; 6 pick up 15.5 s; 7 16.5 s
            local gaps = [3.0, 2.0, 3.0, 1.0, 2.0, 1.5, 1.0];
            if (k < gaps.len()) SetOneShotTimer("TPDevEye", gaps[k], k + 1);
            return;
        }
        if (n == "TPDevCone") {
            // 0 setup; 1 press the item key (+use_item); 2 release; 3 if nothing happened, send the
            // messages straight to the cone (tests our logic without the input path)
            local k = message().data;
            try {
                if (k == null || k == 0) { ::TPDev.ConeSetup(self); SetOneShotTimer("TPDevCone", 2.5, 1); }
                else if (k == 1) { local r = "?"; try { r = Debug.Command("+use_item"); } catch (e) { r = "err " + e; } ::TPDev.Log("cone test: +use_item -> " + r); SetOneShotTimer("TPDevCone", 3.5, 2); }
                else if (k == 2) {
                    local r = "?"; try { r = Debug.Command("-use_item"); } catch (e) { r = "err " + e; } ::TPDev.Log("cone test: -use_item -> " + r);
                    SetOneShotTimer("TPDevCone", 4.0, 3);
                } else if (k == 3) {
                    local c = Object.Named("Player");
                    local cone = 0;
                    foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), c, 0)) { local d = sLink(l).dest; if (Object.InheritsFrom(d, Object.Named("TP_ListenCone"))) cone = d; }
                    ::TPDev.Log("cone test: direct FrobInvBegin to cone [" + cone + "]");
                    if (cone) SendMessage(cone, "FrobInvBegin");
                    SetOneShotTimer("TPDevCone", 3.0, 4);
                } else if (k == 4) {
                    local c = Object.Named("Player"), cone = 0;
                    foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), c, 0)) { local d = sLink(l).dest; if (Object.InheritsFrom(d, Object.Named("TP_ListenCone"))) cone = d; }
                    if (cone) SendMessage(cone, "FrobInvEnd");
                    ::TPDev.Log("cone test: direct FrobInvEnd");
                }
            } catch (e) { ::TPDev.Log("cone test ERROR: " + e); }
            return;
        }
        if (n == "TPDevCam") {
            local k = message().data;
            try { ::TPDev.CamStep(k); } catch (e) { ::TPDev.Log("cam probe ERROR: " + e); }
            local gaps = [1.0, 2.0, 1.5, 0.5, 1.0, 1.0, 1.0, 1.0, 1.0, 1.5, 1.0, 1.0];
            if (k < gaps.len()) SetOneShotTimer("TPDevCam", gaps[k], k + 1);
            return;
        }
        if (n == "TPDevTG") {
            // the test harness writes a run token to Saved Games/tg_run.txt; print it so the
            // harness can find where this run's lines start in darkscript.log
            local tok = "?";
            try {
                local f = file("user:tg_run.txt", "rb"), t = "";
                for (local i = 0; i < f.len() && i < 64; i++) { local c = f.readn('b'); if (c > 32) t += c.tochar(); }
                f.close(); tok = t;
            } catch (e) {}
            ::TPDev.Log("tg: playing run " + tok);
            return;
        }
        if (n == "TPDevThrow") {
            local k = message().data;
            try {
                // per variant v (k = v * 100 + ph): ph 0 setup, 1..3 wait, 4 throw, then the watch (6 s, or the
                // variant's watch = seconds)
                local v = k / 100, ph = k % 100;
                if (v >= ::TP_DEV.throwVariants.len()) { ::TPDev.Log("bell throw: done"); ::TPBell.BUMP_SOUND = "tpbell_bump"; ::TPBell.LURE_SCHEMA = "noisemaker"; ::TPBell.RING_SOUND = "tpbell_ring"; ::TPBell.ROLL_SPEED = 14.0; ::TPBell.ROLL_DISTANCE = 40.0; return; }
                if (ph == 0) { local va = ::TP_DEV.throwVariants[v]; ::TPDev.ThrowSetup(va); SetOneShotTimer("TPDevThrow", ("gdist" in va) ? 0.3 : 0.5, ("gdist" in va) ? k + 4 : k + 1); }
                else if (ph < 4) { ::TPDev.GuardOnly(ph * 0.5); SetOneShotTimer("TPDevThrow", 0.5, k + 1); }
                else if (ph == 4 && ("hand" in ::TP_DEV.throwVariants[v])) { ::TPDev.HandReady(self); SetOneShotTimer("TPDevThrow", 0.5, k + 1); }
                else if (ph == 4) { ::TPDev.ThrowBell(self, ::TP_DEV.throwVariants[v]); SetOneShotTimer("TPDevThrow", 0.5, k + 1); }
                else if (ph < 5 + 2 * (("watch" in ::TP_DEV.throwVariants[v]) ? ::TP_DEV.throwVariants[v].watch : 6)) { ::TPDev.ThrowWatch((ph - 4) * 0.5); SetOneShotTimer("TPDevThrow", 0.5, k + 1); }
                else { ::TPDev.ThrowClear(); SetOneShotTimer("TPDevThrow", 0.5, (v + 1) * 100); }
            } catch (e) { ::TPDev.Log("bell throw ERROR: " + e); }
            return;
        }
        if (n == "TPDevBellHalt") {
            local b = ::TPDev.bell, h = "?";
            try { h = (b.v[1] == "halt1") ? Sound.HaltSchema(b.mk, b.v[0], self) : Sound.HaltSchema(b.mk); } catch (e) { h = "ERR " + e; }
            ::TPDev.Log("bell probe [" + b.v[0] + "]: halted after 0.1 s -> " + h);
            return;
        }
        if (n == "TPDevBell") {
            // step = variant * 20 + phase: 0 spawn, 1 play (3 s later), 2..13 watch (1 s apart), 14 clear
            local st = message().data, k = st / 20, ph = st % 20;
            if (k >= ::TP_DEV.bellVariants.len()) { ::TPDev.Log("bell probe: done"); return; }
            try {
                if (st == 0) ::TPDev.BellInfo();
                if (ph == 0) { ::TPDev.BellSpawn(k); SetOneShotTimer("TPDevBell", 3.0, st + 1); }
                else if (ph == 1) {
                    ::TPDev.BellPlay(self);
                    if (::TPDev.bell.v[1].find("halt1") == 0) SetOneShotTimer("TPDevBellHalt", 0.1);
                    SetOneShotTimer("TPDevBell", 1.0, st + 1);
                }
                else if (ph < 14) { ::TPDev.BellWatch(ph - 1); SetOneShotTimer("TPDevBell", 1.0, st + 1); }
                else { ::TPDev.BellClear(); SetOneShotTimer("TPDevBell", 1.0, (k + 1) * 20); }
            } catch (e) { ::TPDev.Log("bell probe ERROR: " + e); }
            return;
        }
        if (n == "TPDevShot") {
            local k = message().data;
            try {
                if (k == 0) { ::TPDev.ShotSetup(self); SetOneShotTimer("TPDevShot", 2.0, 1); }
                else if (k == 1) { ::TPDev.ShotFire(self); SetOneShotTimer("TPDevShot", 2.0, 2); }
                else if (k < 9) {
                    ::TPDev.ShotReport();
                    if (("shotTurnAt" in ::TP_DEV) && k == ::TP_DEV.shotTurnAt) {
                        local pl = Object.Named("Player"), f = Object.Facing(pl);
                        Object.Teleport(pl, Object.Position(pl), vector(0, 0, f.z + 180));
                        ::TPDev.Log("shot test: player turned round");
                    }
                    SetOneShotTimer("TPDevShot", 2.0, k + 1);
                }
            } catch (e) { ::TPDev.Log("flare shot ERROR: " + e); }
            return;
        }
        if (n == "TPDevFlare") {
            // steps: 0 on (150/20) -> 1 (255/30) -> 2 (600/40) -> 3 (1500/40) -> 4 off -> 5 report
            local k = message().data;
            local steps = [[150, 20.0], [255, 30.0], [600, 40.0], [1500, 40.0]];
            try {
                if (k == 0) { ::TPDev.FlareOn(self); }
                if (k < steps.len()) {
                    Property.SetSimple(::TPDev.flare.o, "SelfLit", steps[k][0]);
                    Property.SetSimple(::TPDev.flare.o, "SelfLitRad", steps[k][1]);
                    ::TPDev.Log("flare probe step " + k + ": SelfLit " + Property.Get(::TPDev.flare.o, "SelfLit") + " rad " + Property.Get(::TPDev.flare.o, "SelfLitRad"));
                    SetOneShotTimer("TPDevFlare", 1.5, 100 + k);
                } else if (k >= 100) {
                    ::TPDev.Vis(self, "step " + (k - 100));
                    SetOneShotTimer("TPDevFlare", 2.5, k - 99);
                } else if (k == steps.len()) {
                    ::TPDev.FlareOff(self); SetOneShotTimer("TPDevFlare", 1.0, 99);
                } else if (k == 99) { ::TPDev.Vis(self, "after"); }
            } catch (e) { ::TPDev.Log("flare probe ERROR: " + e); }
            return;
        }
        if (n == "TPDevMBC") {
            local k = message().data;
            try { if (::TPDev.MBoxCheck(k, this)) SetOneShotTimer("TPDevMBC", ::TP_DEV.mboxStep, k + 1); } catch (e) { ::TPDev.Log("mbox check ERROR: " + e); }
            return;
        }
        if (n == "TPDevAway") {
            // 0 near A (loop) / 1 away / 2 near A / 3 wind A, near / 4 away / 5 near A / 6 end
            local k = message().data, a = Object.Named("TPMusicBox0"), b = Object.Named("TPMusicBox1"), pl = Object.Named("Player");
            try {
                ::TPMBox.debug = true;
                local stay = ("mboxStay" in ::TP_DEV) && ::TP_DEV.mboxStay;
                local where = (k == 1 || (k == 4 && !stay)) ? b : a;
                if (k == 3) { Sound.Halt(a); SendMessage(a, "TPMBoxPlay"); }
                local P = Object.Position(where), h = Object.Facing(where).z * PI / 180.0;
                local e = vector(P.x + cos(h) * 3.0, P.y + sin(h) * 3.0, P.z + 1.0), f = vector(), fz = P.z - 3.0;
                try { if (Engine.PortalRaycast(e, vector(e.x, e.y, e.z - 20.0), f)) fz = f.z; } catch (x) {}
                if (k < 6) Object.Teleport(pl, vector(e.x, e.y, fz + 3.0), vector(0, 0, Object.Facing(where).z + 180.0));
                ::TPDev.Log("mbox away step " + k + (k == 1 || k == 4 ? " away" : " near") + (k == 3 ? " (wound)" : ""));
                if (k < 6) SetOneShotTimer("TPDevAway", (k == 4 && ("awaySecs" in ::TP_DEV)) ? ::TP_DEV.awaySecs : 5.0, k + 1);
            } catch (x) { ::TPDev.Log("mbox away ERROR: " + x); }
            return;
        }
        if (n == "TPDevSweep") {
            // distance sweep (audio meter test): for each variant in TP_DEV.fadeSweep a looping sound on a
            // marker at eye height that steps away from Garrett along the most open heading. Variants:
            // "S:sample" = PlayAtObject loop, "C:schema" = PlaySchemaAtObject, "C:schema@2.0" = with SchAttFac 2.0,
            // "A:schema@radius" = AmbientHacked on the marker. Log: "sweep <v> d <ft>" at each step.
            local k = message().data, P = ::TPDev, D = ("sweepDists" in ::TP_DEV) ? ::TP_DEV.sweepDists
                : [3, 5, 8, 11, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 80, 90, 100, 115, 130, 150];
            local hold = ("sweepHold" in ::TP_DEV) ? ::TP_DEV.sweepHold : 1.0;
            try {
                if (k == 0) {                          // the most open heading from Garrett's eyes
                    local cp = Camera.GetPosition(), best = 0.0, bh = 0.0, be = 0.0, hit = vector();
                    foreach (el in [0.0, 15.0, 30.0, 45.0, 60.0]) for (local i = 0; i < 24; i++) {
                        local h = i * 15.0 * PI / 180.0, e = el * PI / 180.0;
                        local u = vector(cos(h) * cos(e), sin(h) * cos(e), sin(e));
                        local far = vector(cp.x + u.x * 400.0, cp.y + u.y * 400.0, cp.z + u.z * 400.0), d = 400.0;
                        if (Engine.PortalRaycast(cp, far, hit)) { local dx = hit.x - cp.x, dy = hit.y - cp.y, dz = hit.z - cp.z; d = sqrt(dx * dx + dy * dy + dz * dz); }
                        if (d > best) { best = d; bh = h; be = e; }
                    }
                    P.sweep <- { eye = cp, h = bh, e = be, free = best, v = 0, i = -1, m = 0 };
                    P.sweep.At <- function(d) { return vector(eye.x + cos(h) * cos(e) * d, eye.y + sin(h) * cos(e) * d, eye.z + sin(e) * d); };
                    for (local i = 0; i < 20; i++) { local b = Object.Named("TPMusicBox" + i); if (b != 0) try { Sound.Halt(b); } catch (e) {} }
                    P.Log(format("sweep: heading %.0f deg, elevation %.0f deg, open %.1f ft", bh * 180.0 / PI, be * 180.0 / PI, best));
                }
                local S = P.sweep, V = ::TP_DEV.fadeSweep;
                if (S.v >= V.len()) { P.Log("sweep: done"); return; }
                local spec = V[S.v], kind = spec.slice(0, 1), rest = spec.slice(2), arg = null;
                local at = rest.find("@");
                if (at != null) { arg = rest.slice(at + 1).tofloat(); rest = rest.slice(0, at); }
                if (S.i == -1) {                        // marker at the first distance (a sound can't start on it this frame)
                    S.m = Object.BeginCreate(Object.Named("Marker"));
                    local d0 = D[0];
                    Object.Teleport(S.m, S.At(d0), vector());
                    Object.EndCreate(S.m);
                    S.i = -2;
                    SetOneShotTimer("TPDevSweep", 0.5, 1);
                    return;
                }
                if (S.i == -2) {                        // start this variant
                    local r = null;
                    if (kind == "S") r = Sound.PlayAtObject(self, rest, S.m, ::TPMBox.LoopFlag());
                    else if (kind == "C") {
                        local sc = Object.Named(rest);
                        if (arg != null) { Property.SetSimple(sc, "SchAttFac", arg); }
                        r = Sound.PlaySchemaAtObject(self, sc, S.m);
                        r = "" + r + " (schema " + sc + ", SchAttFac " + (Property.Possessed(sc, "SchAttFac") ? Property.Get(sc, "SchAttFac") : "-") + ")";
                    } else if (kind == "A") {
                        Property.Set(S.m, "AmbientHacked", "Radius", arg.tointeger());
                        Property.Set(S.m, "AmbientHacked", "Override Volume", 0);
                        Property.Set(S.m, "AmbientHacked", "Schema Name", rest);
                        r = "ambient radius " + Property.Get(S.m, "AmbientHacked", "Radius");
                    }
                    P.Log("sweep " + spec + " start -> " + r);
                    S.i = 0;
                    P.Log("sweep " + spec + " d " + D[0]);
                    SetOneShotTimer("TPDevSweep", 1.0 + hold, 1);
                    return;
                }
                S.i++;
                if (S.i < D.len()) {
                    local d = D[S.i] < S.free - 2.0 ? D[S.i] : S.free - 2.0;
                    Object.Teleport(S.m, S.At(d), vector());
                    P.Log("sweep " + spec + " d " + d);
                    SetOneShotTimer("TPDevSweep", hold, 1);
                    return;
                }
                try { Sound.Halt(S.m); } catch (e) {}
                Object.Destroy(S.m);
                P.Log("sweep " + spec + " end (gap)");
                S.v++; S.i = -1;
                SetOneShotTimer("TPDevSweep", 2.0, 1);
            } catch (e) { P.Log("sweep ERROR: " + e); }
            return;
        }
        if (n == "TPDevSnd") {
            // sound probe: every 3 s one way of playing a sound for 2 s (step 0 = silence)
            local k = message().data, r = null, P = ::TPDev;
            local steps = ["silence", "ambient tune", "tune on Garrett", "tune on object 5 ft ahead",
                           "ambient vanilla AAHS1", "vanilla AAHS1 on object ahead", "schema frob_holyX on object ahead", "silence"];
            if ("sndNames" in ::TP_DEV) { steps = ["silence"]; foreach (nm in ::TP_DEV.sndNames) steps.append(nm); steps.append("silence"); }
            if (k >= 100) { local o = k - 100; try { Sound.Halt(self); if (P.sndObj != 0) Sound.Halt(P.sndObj); } catch (e) {}
                            P.Log("sound probe stop " + o); if (o + 1 < steps.len()) SetOneShotTimer("TPDevSnd", 1.0, o + 1); return; }
            if (k == 0 && P.sndObj == 0) {
                local cp = Camera.GetPosition(), h = Camera.GetFacing().z * PI / 180.0;
                P.sndObj = Object.BeginCreate(Object.Named("Marker"));
                Object.Teleport(P.sndObj, vector(cp.x + cos(h) * 5.0, cp.y + sin(h) * 5.0, cp.z), vector());
                Object.EndCreate(P.sndObj);
            }
            if ("sndNames" in ::TP_DEV) {      // list mode: each name played ambient for 2 s
                // "L:name" = on Garrett, looping; "O:name" = on Garrett, once; else ambient
                if (k > 0 && k < steps.len() - 1) try {
                    local nm = steps[k], md = (nm.len() > 2 && nm.slice(1, 2) == ":") ? nm.slice(0, 1) : "";
                    if (md != "") nm = nm.slice(2);
                    if (md == "L") r = Sound.PlayAtObject(self, nm, self, ::TPMBox.LoopFlag());
                    else if (md == "O") r = Sound.PlayAtObject(self, nm, self);
                    else r = Sound.PlayAmbient(self, nm);
                } catch (e) { r = "error " + e; }
                P.Log("sound probe start " + k + " " + steps[k] + " -> " + r);
                SetOneShotTimer("TPDevSnd", ("sndHold" in ::TP_DEV) ? ::TP_DEV.sndHold : 2.0, 100 + k);
                return;
            }
            local tune = ("sndTune" in ::TP_DEV) ? ::TP_DEV.sndTune : "tpmb_lullaby_play";
            try {
                if (k == 1) r = Sound.PlayAmbient(self, tune);
                else if (k == 2) r = Sound.PlayAtObject(self, tune, self);
                else if (k == 3) r = Sound.PlayAtObject(self, tune, P.sndObj);
                else if (k == 4) r = Sound.PlayAmbient(self, "AAHS1");
                else if (k == 5) r = Sound.PlayAtObject(self, "AAHS1", P.sndObj);
                else if (k == 6) r = Sound.PlaySchemaAtObject(self, Object.Named("frob_holyX"), P.sndObj);
            } catch (e) { r = "error " + e; }
            P.Log("sound probe start " + k + " " + steps[k] + " -> " + r);
            SetOneShotTimer("TPDevSnd", 2.0, 100 + k);
            return;
        }
        if (n == "TPDevOgg") {
            local r = null;
            try { r = Sound.PlayAtObject(self, "tpmb_oggtest", self); } catch (e) { r = "error " + e; }
            ::TPDev.Log("ogg test: PlayAtObject(tpmb_oggtest) -> " + r);
            return;
        }
        if (n == "TPDevTour0") { try { if (::TPDev.TourStart(self)) SetOneShotTimer("TPDevTourNext", 4.0); } catch (e) { ::TPDev.Log("tour ERROR: " + e); } return; }
        if (n == "TPDevTourNext") { try { if (::TPDev.TourNext(self)) SetOneShotTimer("TPDevTourNext", 6.0); } catch (e) { ::TPDev.Log("tour ERROR: " + e); } return; }
        if (n == "TPDevMusicA") { SendMessage(message().data, "TPMBoxPlay"); return; }
        if (n == "TPDevShow") { ::TPDev.Showcase(true); SetOneShotTimer("TPDevSpin", 0.05); return; }
        if (n == "TPDevSpin") { if (::TPDev.Showcase(false)) SetOneShotTimer("TPDevSpin", 0.05); return; }
        if (n == "TPDevWin") {
            local done = 0;
            for (local i = 0; i < 32; i++) {
                local s = "goal_state_" + i;
                if (!Quest.Exists(s)) continue;
                if (Quest.Exists("goal_reverse_" + i) && Quest.Get("goal_reverse_" + i) == 1) continue;
                if (Quest.Get(s) != 1) { Quest.Set(s, 1); done++; }
            }
            ::TPDev.Log("marked " + done + " goal(s) complete");
            SetOneShotTimer("TPDevWin2", 4.0);
        } else if (n == "TPDevWin2") {
            ::TPDev.Log("ending mission");
            DarkGame.EndMission();
        }
    }
}


// ---- probe: which file paths/modes can scripts read and write?
{
    foreach (path in ["user:user.bnd", "user:/user.bnd", "user:\\user.bnd", "user:/\\user.bnd"]) {
        try { local f = file(path, "rb"); print("[DEV] FILEPROBE read " + path + " OK len " + f.len()); f.close(); }
        catch (e) { print("[DEV] FILEPROBE read " + path + " FAIL " + e); }
    }
    local k = 0;
    foreach (path in ["user:tpmb_probe_a.txt", "user:\\tpmb_probe_b.txt", "user:/\\tpmb_probe_c.txt", "user:/sq_cache/tpmb_probe_d.txt", "temp:/tpmb_probe_e.txt", "temp:tpmb_probe_f.txt"]) {
        foreach (mode in ["w", "wb", "wb+"]) {
            try { local f = file(path, mode); f.writen('x', 'b'); f.close(); print("[DEV] FILEPROBE write " + path + " mode " + mode + " OK"); break; }
            catch (e) { print("[DEV] FILEPROBE write " + path + " mode " + mode + " FAIL " + e); }
        }
    }
}
::TPDev.Log("dev tools loaded: unlockAll=" + ::TP_DEV.unlockAll + " debug=" + ::TP_DEV.debug + " autowin=" + ::TP_DEV.autowinSeconds);
