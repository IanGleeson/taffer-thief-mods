// ============================================================================
//  Dev tools: Shop Goods behaviour probe (TESTING ONLY, never packaged).
//  TP_DEV.goodsProbe = true, with a test tp_shop.json in Saved Games. 3 s after play starts it logs
//  what Shop Goods applied (stimulus strengths, rope length, swapped scripts, gas corpse links, the
//  mine trigger box), then runs: gas reach (servants at set distances from each kind of cloud),
//  Speed and Holy Water (started by their own messages; does each end at the set time?), healing
//  (does a RestoreStim of 2 give 2 hit points?), and an armed mine setting its trigger box.
//  Only names from the engine's field tables are read (an unknown link field crashes the game).
// ============================================================================

::TPDevGoods <- {
    t0 = 0
    srv = []
    function Log(s) { print("[DEV] goods: " + s); }
    function V(v) { try { return format("(%.2f %.2f %.2f)", v.x, v.y, v.z); } catch (e) { return "" + v; } }
    function Player() { return Object.Named("Player"); }
    function Now() { return format("%.1f s", (Engine.SimTime() - t0) / 1000.0); }

    function Strengths(arch, stim)
    {
        local a = Object.Named(arch), st = Object.Named(stim), s = "";
        if (a == 0) return arch + " missing";
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("arSrcDesc"), a, 0))
            if (sLink(l).dest == st) s += " " + LinkTools.LinkGetData(l, "Intensity");
        return arch + " " + stim + ":" + s;
    }
    function Script0(arch) { local a = Object.Named(arch), s = "?"; try { s = Property.Get(a, "Scripts", "Script 0"); } catch (e) {} return arch + " script " + s; }
    function Corpse(arch)
    {
        local a = Object.Named(arch), s = "";
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Corpse"), a, 0)) s += " " + Object.GetName(sLink(l).dest);
        return arch + " corpse" + s;
    }
    function Report()
    {
        foreach (x in [["FireArrowExplosion", "FireStim"], ["firearr", "FireStim"], ["LandMineExplosion", "FireStim"],
                       ["FlashSource", "LightBright"], ["HealingPotion", "RestoreStim"], ["GasArrPuff", "KOGas"]])
            Log(Strengths(x[0], x[1]));
        Log("rope " + Property.Get(Object.Named("RopeArrowRope"), "PhysRope", "Desired Length"));
        foreach (a in ["M-SpeedyPlayer", "Garrett", "AirPotion"]) Log(Script0(a));
        foreach (a in ["GasArrow", "GasMine", "ActiveGasMine"]) Log(Corpse(a));
        Log("MineBounds size " + V(Property.Get(Object.Named("MineBounds"), "PhysDims", "Size")));
        Log(Strengths("Sword", "SlashStim"));
        try { Log("moss lasts " + Property.Get(Object.Named("mosslump"), "CfgTweqDelete", "Rate") + " ms"); } catch (e) { Log("moss ?" + e); }
        local rf = Object.Named("renderflash"), fs = "";
        foreach (k in ["world flash duration", "max screen flash duration (ms)", "after-effect duration (ms)"])
            try { fs += " " + Property.Get(rf, "RenderFlash", k); } catch (e) { fs += " ?"; }
        Log("screen flash" + fs);
        local nm = Object.Named("noisemaker");
        Log("noisemaker attenuation " + (Property.Possessed(nm, "SchAttFac") ? Property.Get(nm, "SchAttFac") : "(none: the game's)"));
        local locks = 0, tp = "";
        for (local o = 1; o < 8192; o++) if (Object.Exists(o) && Property.Possessed(o, "PickCfg")) {
            if (locks == 0) tp = " first [" + o + "] TimePct " + Property.Get(o, "PickCfg", "TimePct 1") + " " + Property.Get(o, "PickCfg", "TimePct 2") + " " + Property.Get(o, "PickCfg", "TimePct 3");
            locks++;
        }
        Log("pickable locks " + locks + tp);
        local c = Object.Named("TP_GasArrowCloud");
        try { Log("arrow cloud spread " + V(Property.Get(c, "PGLaunchInfo", "Velocity Max"))); } catch (e) { Log("arrow cloud spread ?" + e); }
    }

    // a point d ft ahead of the camera, on the floor below it
    function Ahead(d)
    {
        local cp = Camera.GetPosition(), r = Camera.GetFacing().z * PI / 180.0;
        local x = cp.x + cos(r) * d, y = cp.y + sin(r) * d, hit = vector(), fz = cp.z - 5.0;
        try { if (Engine.PortalRaycast(vector(x, y, cp.z), vector(x, y, cp.z - 12.0), hit)) fz = hit.z; } catch (e) {}
        return vector(x, y, fz + 3.2);
    }
    function Servant(d)
    {
        local z = Object.BeginCreate(Object.Named("Servant"));
        Object.Teleport(z, Ahead(d), vector(0, 0, 0));
        Object.EndCreate(z);
        Property.SetLocal(z, "AI_Team", "", 1);
        srv.append(z);
        return z;
    }
    function Cloud(kind, d)
    {
        local o = Object.BeginCreate(Object.Named(kind));
        local p = Ahead(d);
        Object.Teleport(o, vector(p.x, p.y, p.z - 0.2), vector(0, 0, 0));
        Object.EndCreate(o);
        return o;
    }
    function KO(z)
    {
        if (!Object.Exists(z)) return "gone";
        local mp = Object.Named("M-KnockedOut");
        return Object.HasMetaProperty(z, mp) ? "KNOCKED OUT" : "awake";
    }
    function Alert(z) { local l = "?"; try { l = Property.Get(z, "AI_Alertness", "Level"); } catch (e) {} return l; }
    noiseAt = 0
    function Noise(self_, d)
    {
        local z = Servant(d);
        local m = Object.BeginCreate(Object.Named("Marker"));
        Object.Teleport(m, Ahead(2.0), vector(0, 0, 0));
        Object.EndCreate(m);
        local ok = false;
        try { ok = Sound.PlaySchemaAtObject(self_, Object.Named("noisemaker"), m); } catch (e) { Log("noise: " + e); }
        Log("  noisemaker played (" + ok + ") " + (d - 2.0) + " ft from a servant (alert " + Alert(z) + ")");
        noiseAt = z;
    }
    function Water() { foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), Player(), 0)) { local o = sLink(l).dest; if (Object.InheritsFrom(o, Object.Named("water"))) return o; } return 0; }
    function HolyState()
    {
        local w = Water();
        if (w == 0) return "no water arrows";
        local n = "?"; try { n = Property.Get(w, "GameName"); } catch (e) {}
        return (Object.HasMetaProperty(w, Object.Named("ArrowIsHoly")) ? "HOLY" : "plain") + " name " + n;
    }
}

class TPDevGoodsProbe extends SqRootScript
{
    function OnBeginScript()
    {
        if (!("goodsProbe" in ::TP_DEV) || !::TP_DEV.goodsProbe || ("TPDevGoodsArmed" in getroottable())) return;
        ::TPDevGoodsArmed <- true;
        SetOneShotTimer("TPDevGoods", 3.0, 0);
    }
    function OnTimer()
    {
        if (message().name != "TPDevGoods") return;
        local T = ::TPDevGoods, ph = message().data, p = T.Player();
        try {
            switch (ph) {
            case 0:
                T.t0 = Engine.SimTime();
                T.Report();
                // healing: does the reaction follow the strength?
                Property.SetSimple(p, "HitPoints", 5);
                ActReact.Stimulate(p, Object.Named("RestoreStim"), 2.0, p);
                T.Log("heal: hp 5 + RestoreStim 2 (source: Garrett) -> " + Property.Get(p, "HitPoints") + " at once");
                // speed and holy water, by their own messages (as the potions send them)
                if (!Object.HasMetaProperty(p, Object.Named("M-SpeedyPlayer"))) Object.AddMetaProperty(p, Object.Named("M-SpeedyPlayer"));
                PostMessage(p, "Speedy");
                PostMessage(p, "Sanctify");
                T.Log("speed + holy started");
                // gas: arrow cloud 10 ft from a servant (reach set to 12), mine cloud 4 ft from one (reach 3)
                T.Servant(8.0); T.Cloud("TP_GasArrowCloud", 18.0);
                SetOneShotTimer("TPDevGoods", 1.5, 1); return;
            case 1:
                T.Log("  heal, 1.5 s later: hp " + Property.Get(p, "HitPoints"));
                T.Log("  gas arrow cloud 10 ft away (reach 12): " + T.KO(T.srv[0]));
                T.Log("  " + T.Now() + ": speedy " + Object.HasMetaProperty(p, Object.Named("M-SpeedyPlayer")) + ", water " + T.HolyState());
                T.Servant(8.0); T.Cloud("TP_GasMineCloud", 12.0);
                SetOneShotTimer("TPDevGoods", 1.5, 2); return;
            case 2:
                T.Log("  gas mine cloud 4 ft away (reach 3): " + T.KO(T.srv[1]));
                T.Servant(8.0); T.Cloud("TP_GasMineCloud", 10.0);
                SetOneShotTimer("TPDevGoods", 1.5, 3); return;
            case 3:
                T.Log("  gas mine cloud 2 ft away (reach 3): " + T.KO(T.srv[2]));
                // an armed mine: its script sets the trigger box for its kind (8 ft set for Mine)
                local m = Object.BeginCreate(Object.Named("ActiveMine"));
                Object.Teleport(m, vector(0, 0, -2000), vector(0, 0, 0));
                Object.EndCreate(m);
                T.Log("  armed mine made: MineBounds size " + T.V(Property.Get(Object.Named("MineBounds"), "PhysDims", "Size")));
                Object.Destroy(m);
                foreach (z in T.srv) if (Object.Exists(z)) Object.Destroy(z);
                SetOneShotTimer("TPDevGoods", 1.0, 4); return;
            case 5:       // the noisemaker, 43 ft from a servant who can hear (reach 300% in the test file)
                T.Noise(self, 45.0);
                T.Log("  " + T.Now() + ": speedy " + Object.HasMetaProperty(p, Object.Named("M-SpeedyPlayer")) + ", water " + T.HolyState());
                SetOneShotTimer("TPDevGoods", 1.0, ph + 1); return;
            case 8:
                T.Log("  noise: servant alert after 3 s: " + T.Alert(T.noiseAt));
                T.Log("  " + T.Now() + ": speedy " + Object.HasMetaProperty(p, Object.Named("M-SpeedyPlayer")) + ", water " + T.HolyState());
                SetOneShotTimer("TPDevGoods", 1.0, ph + 1); return;
            default:      // speed set to 5 s, holy water to 10 s (the game's: 8.6 s and 30 s)
                T.Log("  " + T.Now() + ": speedy " + Object.HasMetaProperty(p, Object.Named("M-SpeedyPlayer")) + ", water " + T.HolyState());
                if (ph < 14) { SetOneShotTimer("TPDevGoods", 1.0, ph + 1); return; }
                T.Log("done");
            }
        } catch (e) { T.Log("ERROR: " + e); }
    }
}
