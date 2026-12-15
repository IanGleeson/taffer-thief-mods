// ============================================================================
//  Dev tools: hinder probe (TESTING ONLY, never packaged).
//  TP_DEV.hinderProbe = true: 3 s after load, turn Garrett to the longest open floor, borrow the
//  nearest mission guard and send him along it (MakeGotoObjLoc to a marker at the far end), once
//  per variant. Variants try AI_MoveSpeed, AI.Stun, AI.UnStun and AI.Freeze on him. Every 0.2 s
//  the log gets how far along he is, his speed, AI mode, IsStunned / IsFrozen and AI_MoveSpeed;
//  the same step is shown on screen (DarkUI.TextMessage) so window shots can be matched to it.
// ============================================================================

::TPDevHinder <- {
    // { name, speed "fast" | "normal", acts = [[t s after the goto, action]...] (t 0 = before
    //   the goto), watch s }
    // actions: msN (AI_MoveSpeed = original * N), stunA / stunB / stunC / stunD (2 s, tag sets
    //   below), stun5 (5 s), unstun, freeze (2 s), unfreeze
    VARIANTS = [
        { name = "control run", speed = "fast", watch = 4.0 },
        { name = "control walk", speed = "normal", watch = 5.0 },
        { name = "MoveSpeed x0.5 before, run", speed = "fast", acts = [[0.0, "ms0.5"]], watch = 4.0 },
        { name = "MoveSpeed x0.5 before, walk", speed = "normal", acts = [[0.0, "ms0.5"]], watch = 5.0 },
        { name = "MoveSpeed x0.5 at +1 s, run", speed = "fast", acts = [[1.0, "ms0.5"]], watch = 4.0 },
        { name = "MoveSpeed x2 before, walk", speed = "normal", acts = [[0.0, "ms2"]], watch = 4.0 },
        { name = "Stun A 2 s at +1 s, walk", speed = "normal", acts = [[1.0, "stunA"]], watch = 5.0 },
        { name = "Stun A 2 s at +0.6 s, run", speed = "fast", acts = [[0.6, "stunA"]], watch = 5.0 },
        { name = "Stun B 2 s at +1 s, walk", speed = "normal", acts = [[1.0, "stunB"]], watch = 5.0 },
        { name = "Stun C 2 s at +1 s, walk", speed = "normal", acts = [[1.0, "stunC"]], watch = 5.0 },
        { name = "Stun D 2 s at +1 s, walk", speed = "normal", acts = [[1.0, "stunD"]], watch = 5.0 },
        { name = "Stun 5 s at +1 s, UnStun at +2 s, walk", speed = "normal", acts = [[1.0, "stun5"], [2.0, "unstun"]], watch = 5.0 },
        { name = "Freeze 2 s at +1 s, walk", speed = "normal", acts = [[1.0, "freeze"]], watch = 5.0 },
        { name = "Freeze 2 s at +0.6 s, run", speed = "fast", acts = [[0.6, "freeze"]], watch = 5.0 },
    ]
    // [start tags, loop tags]
    STUN = {
        stunA = ["discover, recoil", ""],
        stunB = ["discover, recoil", "discover, recoil"],
        stunC = ["ReceiveWound 0, Direction 3, MeleeCombat 0", ""],
        stunD = ["", ""],
    }
    STEP = 0.2
    g = 0
    home = null
    mk = 0
    start = null
    h = 0.0
    len = 0.0
    ms0 = null
    k = -1
    t = 0.0
    last = null
    done = null
    function Log(s) { print("[DEV] hinder: " + s); }
    function V(n, key, def) { return (key in VARIANTS[n]) ? VARIANTS[n][key] : def; }
    function Floor(x, y, z)
    {
        local hit = vector(), fz = z - 5.0;
        try { if (Engine.PortalRaycast(vector(x, y, z), vector(x, y, z - 14.0), hit)) fz = hit.z; } catch (e) {}
        return fz;
    }
    function Setup()
    {
        local cp = Camera.GetPosition(), h0 = Camera.GetFacing().z, hit = vector();
        local fz0 = Floor(cp.x, cp.y, cp.z) + 0.6, bh = h0, bl = 0.0;
        for (local dh = 0; dh < 360; dh += 10) {
            local hh = h0 + dh, r = hh * PI / 180.0, l0 = 70.0;
            foreach (zz in [fz0, fz0 + 2.5, cp.z])
                if (Engine.PortalRaycast(vector(cp.x, cp.y, zz), vector(cp.x + cos(r) * 70.0, cp.y + sin(r) * 70.0, zz), hit)) {
                    local l = sqrt((hit.x - cp.x) * (hit.x - cp.x) + (hit.y - cp.y) * (hit.y - cp.y));
                    if (l < l0) l0 = l;
                }
            if (l0 > bl) { bl = l0; bh = hh; }
        }
        local pl = Object.Named("Player");
        try { Object.Teleport(pl, Object.Position(pl), vector(0, 0, bh)); } catch (e) { Log("turn: " + e); }
        h = bh; len = bl;
        local r = h * PI / 180.0, sx = cp.x + cos(r) * 5.0, sy = cp.y + sin(r) * 5.0;
        start = vector(sx, sy, Floor(sx, sy, cp.z) + 3.2);
        local ex = cp.x + cos(r) * (len - 3.0), ey = cp.y + sin(r) * (len - 3.0);
        mk = Object.BeginCreate(Object.Named("Marker"));
        Object.Teleport(mk, vector(ex, ey, Floor(ex, ey, cp.z) + 0.5), vector(0, 0, 0));
        Object.EndCreate(mk);
        local bd = 1e9;
        for (local o = 1; o < 4000; o++) {
            if (!Object.Exists(o) || !Object.InheritsFrom(o, Object.Named("Guard"))) continue;
            try { if (Property.Get(o, "AI_Mode") == 5) continue; } catch (e) {}
            local q = Object.Position(o), d = (q.x - cp.x) * (q.x - cp.x) + (q.y - cp.y) * (q.y - cp.y);
            if (d < bd) { bd = d; g = o; }
        }
        if (g == 0) { Log("ERROR: no mission guard"); return false; }
        home = [Object.Position(g), Object.Facing(g)];
        local msInfo = "not possessed";
        try { if (Property.Possessed(g, "AI_MoveSpeed")) { ms0 = Property.Get(g, "AI_MoveSpeed"); msInfo = "" + ms0; } } catch (e) { msInfo = "read error " + e; }
        local arch = Object.Archetype(g), msArch = "-";
        try { if (Property.Possessed(arch, "AI_MoveSpeed")) msArch = "" + Property.Get(arch, "AI_MoveSpeed"); } catch (e) {}
        local mt = "-", tw = "-";
        try { if (Property.Possessed(g, "AI_MotTags")) mt = "'" + Property.Get(g, "AI_MotTags") + "'"; } catch (e) { mt = "err " + e; }
        Log("open floor " + format("%.1f", len) + " ft at heading " + format("%.0f", h) + "; guard [" + g + "] " + Object.GetName(arch)
            + " from " + format("%.0f", sqrt(bd)) + " ft; AI_MoveSpeed " + msInfo + " (archetype " + msArch + "), AI_MotTags " + mt);
        if (len < 25.0) Log("WARNING: short run line");
        return true;
    }
    function Along()
    {
        local p = Object.Position(g), r = h * PI / 180.0, dx = p.x - start.x, dy = p.y - start.y;
        return [dx * cos(r) + dy * sin(r), -dx * sin(r) + dy * cos(r)];
    }
    function Reset()
    {
        try { AI.UnStun(g); } catch (e) {}
        try { AI.UnFreeze(g); } catch (e) {}
        try { if (ms0 != null) Property.SetSimple(g, "AI_MoveSpeed", ms0); else if (Property.Possessed(g, "AI_MoveSpeed")) Property.Remove(g, "AI_MoveSpeed"); } catch (e) { Log("ms reset: " + e); }
        try { AI.ClearGoals(g); } catch (e) {}
        Object.Teleport(g, start, vector(0, 0, h));
        try { Physics.SetVelocity(g, vector(0, 0, 0)); } catch (e) {}
    }
    function Act(a)
    {
        local out = "?";
        try {
            if (a.find("ms") == 0) {
                local f = a.slice(2).tofloat(), b0 = (ms0 != null) ? ms0 : 1.0;
                Property.SetSimple(g, "AI_MoveSpeed", b0 * f);
                out = "AI_MoveSpeed now " + Property.Get(g, "AI_MoveSpeed");
            }
            else if (a in STUN) out = "Stun('" + STUN[a][0] + "', '" + STUN[a][1] + "', 2) -> " + AI.Stun(g, STUN[a][0], STUN[a][1], 2.0);
            else if (a == "stun5") out = "Stun('discover, recoil', '', 5) -> " + AI.Stun(g, "discover, recoil", "", 5.0);
            else if (a == "unstun") out = "UnStun -> " + AI.UnStun(g);
            else if (a == "freeze") out = "Freeze(2) -> " + AI.Freeze(g, 2.0);
            else if (a == "unfreeze") out = "UnFreeze -> " + AI.UnFreeze(g);
        } catch (e) { out = "ERROR " + e; }
        Log(format("  +%.1f %s: %s", t, a, out));
    }
    function State()
    {
        local m = "?", st = "?", fr = "?", ms = "-", afr = "";
        try { m = Property.Get(g, "AI_Mode"); } catch (e) {}
        try { st = AI.IsStunned(g); } catch (e) { st = "err"; }
        try { fr = AI.IsFrozen(g); } catch (e) { fr = "err"; }
        try { if (Property.Possessed(g, "AI_MoveSpeed")) ms = Property.Get(g, "AI_MoveSpeed"); } catch (e) {}
        try { if (Property.Possessed(g, "AI_Frozen")) afr = " AI_Frozen " + Property.Get(g, "AI_Frozen", "StartTime") + "/" + Property.Get(g, "AI_Frozen", "Duration"); } catch (e) { afr = " AI_Frozen err " + e; }
        return "mode " + m + " stunned " + st + " frozen " + fr + " movespeed " + ms + afr;
    }
}

class TPDevHinderProbe extends SqRootScript
{
    function OnBeginScript()
    {
        if (!("hinderProbe" in ::TP_DEV) || !::TP_DEV.hinderProbe || ("TPDevHinderArmed" in getroottable())) return;
        ::TPDevHinderArmed <- true;
        SetOneShotTimer("TPDevHinder", 3.0, -1);
    }
    function Begin(k)
    {
        local T = ::TPDevHinder;
        T.k = k; T.t = 0.0; T.done = {};
        T.Reset();
        T.Log("variant " + k + " '" + T.V(k, "name", "") + "'");
        DarkUI.TextMessage("v" + k + " " + T.V(k, "name", ""), 0, 1500);
        SetOneShotTimer("TPDevHinder", 0.6, k * 1000);
    }
    function OnTimer()
    {
        local msg = message();
        if (msg.name != "TPDevHinder") return;
        local T = ::TPDevHinder, st = msg.data;
        try {
            if (st == -1) { if (!T.Setup()) return; Begin(0); return; }
            local k = st / 1000, ph = st % 1000;
            local acts = T.V(k, "acts", []), n = (T.V(k, "watch", 4.0) / T.STEP).tointeger();
            if (ph == 0) {
                foreach (i, a in acts) if (a[0] <= 0.0) { T.Act(a[1]); T.done[i] <- true; }
                local sp = T.V(k, "speed", "fast") == "fast" ? eAIScriptSpeed.kFast : eAIScriptSpeed.kNormalSpeed;
                local ok = "?";
                try { ok = AI.MakeGotoObjLoc(T.g, T.mk, sp, eAIActionPriority.kHighPriorityAction); } catch (e) { ok = "ERROR " + e; }
                T.last = T.Along();
                T.Log("  goto -> " + ok + "; " + T.State());
                SetOneShotTimer("TPDevHinder", T.STEP, st + 1); return;
            }
            if (ph <= n) {
                T.t = ph * T.STEP;
                foreach (i, a in acts) if (!(i in T.done) && a[0] <= T.t + 0.01) { T.Act(a[1]); T.done[i] <- true; }
                local al = T.Along(), v = (al[0] - T.last[0]) / T.STEP;
                T.last = al;
                T.Log(format("  +%.1f along %.1f side %.1f speed %.1f ft/s; ", T.t, al[0], al[1], v) + T.State());
                DarkUI.TextMessage(format("v%d +%.1f", k, T.t), 0, 300);
                SetOneShotTimer("TPDevHinder", T.STEP, st + 1); return;
            }
            if (k + 1 < T.VARIANTS.len()) { Begin(k + 1); return; }
            T.Reset();
            if (T.home != null) Object.Teleport(T.g, T.home[0], T.home[1]);
            if (T.mk != 0 && Object.Exists(T.mk)) Object.Destroy(T.mk);
            T.Log("done");
            DarkUI.TextMessage("hinder probe done", 0, 3000);
        } catch (e) { T.Log("ERROR step " + st + ": " + e); }
    }
}
