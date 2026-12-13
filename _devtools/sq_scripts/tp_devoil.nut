// ============================================================================
//  Dev tools: Blessed Oil burst probe (TESTING ONLY, never packaged).
//  TP_DEV.oilProbe = true: 3 s after load, for each variant spawn an undead ahead, do something to
//  it, and log every 0.25 s: the creature (hp, AI mode), the burst (body parts / kaboom objects
//  alive) and every hit the player takes (amount, kind, culprit and what it came from).
// ============================================================================

::TPDevOil <- {
    // { name, arch, dist ft, hostile (keeps its team), alert (minimum alert 3: it fights), wait (s
    //   before the first action), acts = [[delay s, action]...], watch (s of reports) }
    // actions: "slashReal" (sword 10, the coat as it is), "slashOil" (sword 10 with a 5-blow count set),
    // "slash" (sword 10, blow count 0), "useFlask" (three flasks used: 30 s, 60 s, refused), "coat" /
    // "expire" (time coat on / off), "holyN" / "holyNSN" (HolyStim N from the player / no source),
    // "dmgHolyN" (Damage.Damage N HolyStim), "hurtMe" (2 bash damage on the player), "throwPart" (a
    // zombie head thrown at the player at 30 ft/s)
    // Blessed Oil 1.1 checks (the real code; 2026-12-13 all passed): time coat + refusal, zombies fall
    // for good with no burst, haunts take the holy touch, a consecrated zombie stays down after the
    // coat runs out, an uncoated zombie still gets up
    VARIANTS = [
        { name = "use a flask: time coat", arch = "HammerZombie", dist = 8.0, acts = [[0.0, "useFlask"]], watch = 1.0 },
        { name = "unaware zombie, one blessed blow", arch = "HammerZombie", dist = 3.5, acts = [[0.0, "slashReal"]], watch = 8.0 },
        { name = "fighting zombie (alert 3), blessed blows 1 s apart", arch = "HammerZombie", dist = 3.5, alert = true, wait = 1.5, acts = [[0.0, "slashReal"], [1.0, "slashReal"]], watch = 8.0 },
        { name = "fighting haunt, one blessed blow", arch = "Haunt", dist = 3.5, alert = true, wait = 1.5, acts = [[0.0, "slashReal"]], watch = 3.0 },
        { name = "blessed blow, coat runs out, plain blow kills it", arch = "HammerZombie", dist = 3.5, alert = true, wait = 1.5, acts = [[0.0, "slashReal"], [0.5, "expire"], [0.5, "slashReal"]], watch = 8.0 },
        { name = "coat gone: plain zombie gets up (control)", arch = "HammerZombie", dist = 3.5, alert = true, wait = 1.5, acts = [[0.0, "slashReal"], [0.5, "slashReal"]], watch = 5.0 },
    ]
    k = -1
    z = 0
    on = false
    seenParts = {}
    function Log(s) { print("[DEV] oil: " + s); }
    function V(n, key, def) { return (key in VARIANTS[n]) ? VARIANTS[n][key] : def; }
    function Player() { return Object.Named("Player"); }
    function Sword(p)
    {
        local sw = Object.Named("Swords");
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), p, 0)) {
            local o = sLink(l).dest;
            if (Object.InheritsFrom(o, sw)) return o;
        }
        return 0;
    }
    function Dist(a, b) { local x = a.x - b.x, y = a.y - b.y, zz = a.z - b.z; return sqrt(x * x + y * y + zz * zz); }
    function Arch(o) { return (o != 0 && Object.Exists(o)) ? Object.GetName(Object.Archetype(o)) : "-"; }
    function Burst()
    {
        local bp = Object.Named("BodyParts"), kb = Object.Named("DelayZomKaboom"), zk = Object.Named("ZomKaboom"), n = 0, d = 0, b = 0;
        for (local o = 1; o < 8192; o++) {
            if (!Object.Exists(o)) continue;
            if (Object.InheritsFrom(o, bp)) {
                n++;
                if (!(o in seenParts)) { seenParts[o] <- true; Log("    part [" + o + "] " + Arch(o) + format(" at %.1f ft", Dist(Object.Position(o), Camera.GetPosition()))); }
            }
            else if (Object.InheritsFrom(o, kb)) d++;
            else if (Object.InheritsFrom(o, zk)) b++;
        }
        return "parts " + n + " delaykaboom " + d + " kaboom " + b;
    }
    function ClearBurst()
    {
        seenParts = {};
        local bp = Object.Named("BodyParts");
        for (local o = 1; o < 8192; o++) if (Object.Exists(o) && Object.InheritsFrom(o, bp)) Object.Destroy(o);
    }
    function Spawn()
    {
        local p = Player();
        try { Property.SetSimple(p, "HitPoints", Property.Get(p, "MAX_HP")); } catch (e) {}
        local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0, dist = V(k, "dist", 3.5);
        local x = cp.x + cos(r) * dist, y = cp.y + sin(r) * dist, hit = vector(), fz = cp.z - 5.0;
        try { if (Engine.PortalRaycast(vector(x, y, cp.z), vector(x, y, cp.z - 12.0), hit)) fz = hit.z; } catch (e) {}
        z = Object.BeginCreate(Object.Named(V(k, "arch", "HammerZombie")));
        Object.Teleport(z, vector(x, y, fz + 3.2), vector(0, 0, h + 180));
        Object.EndCreate(z);
        if (!V(k, "hostile", false)) Property.SetLocal(z, "AI_Team", "", 1);
        if (V(k, "alert", false)) { try { AI.SetMinimumAlert(z, 3); } catch (e) { Log("SetMinimumAlert: " + e); } }
        Log("variant " + k + " '" + V(k, "name", "") + "': " + Arch(z) + " [" + z + "] at " + dist + " ft, slay " + Property.Get(z, "SlayResult")
            + ", hp " + Property.Get(z, "HitPoints") + "/" + Property.Get(z, "MAX_HP") + ", player hp " + Property.Get(p, "HitPoints") + "; " + Burst());
    }
    function EndVariant()
    {
        if (z != 0 && Object.Exists(z)) Object.Destroy(z);
        ClearBurst(); z = 0;
    }
    function Act(a, scr)
    {
        local p = Player(), sw = Sword(p), slash = Object.Named("SlashStim"), holy = Object.Named("HolyStim");
        local hp0 = Object.Exists(z) ? Property.Get(z, "HitPoints") : "-";
        if (a == "slashOil") { ::TPOil.blows = 5; Damage.Damage(z, sw, 10, slash); }
        else if (a == "slash") { ::TPOil.blows = 0; Damage.Damage(z, sw, 10, slash); }
        else if (a == "hurtMe") Damage.Damage(p, z, 2, Object.Named("BashStim"));
        else if (a == "throwPart") {
            local cp = Camera.GetPosition(), h = Camera.GetFacing().z * PI / 180.0;
            local o = Object.BeginCreate(Object.Named("HamZomHead"));
            Object.Teleport(o, vector(cp.x + cos(h) * 3.0, cp.y + sin(h) * 3.0, cp.z - 1.0), vector(0, 0, 0));
            Object.EndCreate(o);
            Physics.SetVelocity(o, vector(-cos(h) * 30.0, -sin(h) * 30.0, 2.0));
        }
        else if (a == "slashReal") Damage.Damage(z, sw, 10, slash);
        else if (a == "expire") ::TPOil.until = 0;
        else if (a == "coat") ::TPOil.until = Engine.SimTime() + 60000;
        else if (a == "useFlask") {
            local f = Object.Create(Object.Named("TP_BlessedOil"));
            Container.Add(f, p);
            scr.SendMessage(f, "FrobInvEnd");
            Log("  coat after a flask: " + ::TPOil.Left() + " ms, mode " + ::TPOil.COAT_BY + ", desc: " + ::TPOil.DESC);
            local f2 = Object.Create(Object.Named("TP_BlessedOil"));
            Container.Add(f2, p);
            scr.SendMessage(f2, "FrobInvEnd");
            Log("  coat after a second flask: " + ::TPOil.Left() + " ms");
            local f3 = Object.Create(Object.Named("TP_BlessedOil"));
            Container.Add(f3, p);
            scr.SendMessage(f3, "FrobInvEnd");
            Log("  coat after a third flask (refused?): " + ::TPOil.Left() + " ms, third flask still exists " + Object.Exists(f3));
        }
        else if (a.find("holyNS") == 0) ActReact.Stimulate(z, holy, a.slice(6).tofloat(), 0);
        else if (a.find("dmgHoly") == 0) Damage.Damage(z, p, a.slice(7).tofloat(), holy);
        else if (a.find("holy") == 0) ActReact.Stimulate(z, holy, a.slice(4).tofloat(), p);
        Log("  " + a + ": " + Arch(z) + " hp " + hp0 + " -> " + (Object.Exists(z) ? Property.Get(z, "HitPoints") : "gone") + ", player hp " + Property.Get(p, "HitPoints"));
    }
    function Report(tag)
    {
        local p = Player(), zs = "gone";
        if (z != 0 && Object.Exists(z)) {
            local m = "?", lv = "?";
            try { m = Property.Get(z, "AI_Mode"); } catch (e) {}
            try { lv = Property.Get(z, "AI_Alertness", "Level"); } catch (e) {}
            zs = "hp " + Property.Get(z, "HitPoints") + " mode " + m + " alert " + lv + format(" dist %.1f", Dist(Object.Position(z), Camera.GetPosition()));
        }
        Log("  " + tag + " " + zs + "; " + Burst() + "; player hp " + Property.Get(p, "HitPoints") + "; coat " + ::TPOil.Left() + " ms");
    }
}

class TPDevOilProbe extends SqRootScript
{
    function OnBeginScript()
    {
        if (!("oilProbe" in ::TP_DEV) || !::TP_DEV.oilProbe || ("TPDevOilArmed" in getroottable())) return;
        ::TPDevOilArmed <- true;
        SetOneShotTimer("TPDevOil", 3.0, 0);
    }
    // every hit the player takes while the probe runs
    function OnDamage()
    {
        if (!::TPDevOil.on) return;
        local m = message(), c = m.culprit, src = "";
        try {
            local o = c;
            for (local i = 0; i < 4 && o != 0; i++) {
                local l = Link.GetOne(LinkTools.LinkKindNamed("~CulpableFor"), o);
                if (l == 0) break;
                o = sLink(l).dest;
                src += " <- " + o + " " + ::TPDevOil.Arch(o);
            }
        } catch (e) { src += " (blame: " + e + ")"; }
        ::TPDevOil.Log("  PLAYER HIT " + m.damage + " kind " + ::TPDevOil.Arch(m.kind) + " culprit " + c + " " + ::TPDevOil.Arch(c) + src
            + " hp now " + Property.Get(self, "HitPoints"));
    }
    // step = variant * 1000 + phase: 0 spawn, 1..99 actions, 100.. reports (0.25 s apart), then clear
    function OnTimer()
    {
        local msg = message();
        if (msg.name != "TPDevOil") return;
        local T = ::TPDevOil, st = msg.data, k = st / 1000, ph = st % 1000;
        try {
            if (k >= T.VARIANTS.len()) { T.on = false; T.Log("done"); return; }
            T.k = k;
            local acts = T.V(k, "acts", []), reports = (T.V(k, "watch", 3.0) * 4).tointeger();
            if (ph == 0) { T.on = true; T.Spawn(); SetOneShotTimer("TPDevOil", T.V(k, "wait", 1.0), st + 1); return; }
            if (ph >= 1 && ph < 100) {
                local i = ph - 1;
                T.Act(acts[i][1], this);
                if (i + 1 < acts.len()) {
                    local d = acts[i + 1][0];
                    SetOneShotTimer("TPDevOil", d <= 0 ? 0.01 : d, st + 1); return;
                }
                SetOneShotTimer("TPDevOil", 0.05, k * 1000 + 100); return;
            }
            if (ph >= 100 && ph < 100 + reports) { T.Report(format("t+%.2f", 0.05 + (ph - 100) * 0.25)); SetOneShotTimer("TPDevOil", 0.25, st + 1); return; }
            T.EndVariant();
            SetOneShotTimer("TPDevOil", 0.5, (k + 1) * 1000);
        } catch (e) { T.Log("ERROR step " + st + ": " + e); try { T.EndVariant(); } catch (e2) {} SetOneShotTimer("TPDevOil", 0.5, (k + 1) * 1000); }
    }
}
