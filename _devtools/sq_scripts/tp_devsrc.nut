// ============================================================================
//  Dev tools: stimulus source probe (TESTING ONLY, never packaged).
//  TP_DEV.srcProbe = true:
//   1. when play starts: for the game items' stimulus sources (arSrcDesc links on archetypes) log what
//      LinkTools.LinkGetData returns for each candidate field name, to learn the names a script
//      must use for the intensity, the radius and the life cycle.
//   2. 3 s after play starts: does changing an archetype's source at run time change objects made
//      afterwards, in proportion? (KO gas can't tell: any amount knocks out.) A fire arrow's explosion
//      is set off beside a new servant at 0, 0.2 and 0.4 of the game's strength; logs his hit points.
// ============================================================================

::TPDevSrc <- {
    ARCHS  = ["GasArrPuff", "FlashSource", "LandMineExplosion", "FireArrowExplosion", "HealingPotion", "broadhead"]
    // The only named fields of a stimulus source (sStimSourceDesc's field table in the exe, 0xF37F10):
    // the radius, shape flags and life cycle are unnamed sub-structures. Asking LinkGetData for an
    // empty or unknown field name CRASHES the game (2026-12-14), so only these three are read.
    FIELDS = ["Propagator", "Intensity", "Valid Fields"]
    n = 0
    z = 0
    puff = 0
    saved = null
    function Log(s) { print("[DEV] src: " + s); }
    function Val(v) { return (v == null) ? "null" : (typeof v + " " + v); }

    function Links(archName)
    {
        local a = Object.Named(archName), out = [];
        if (a == 0) return out;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("arSrcDesc"), a, 0)) out.append(l);
        return out;
    }

    function DumpFields()
    {
        foreach (an in ARCHS) {
            foreach (l in Links(an)) {
                local s = an + " -> " + Object.GetName(sLink(l).dest) + ":";
                foreach (f in FIELDS) {
                    local r = "ERR";
                    try { r = Val(LinkTools.LinkGetData(l, f)); } catch (e) { r = "ERR " + e; }
                    if (r.find("ERR") != 0 || f == "") s += "\n      '" + f + "' = " + r;
                }
                Log(s);
            }
        }
    }

    SCALES = [0.0, 0.2, 0.4]          // of the game's own strength (3 + 12: a servant has 7 hit points)
    orig = null                        // link -> the game's own intensity
    function Scale(f)
    {
        if (orig == null) { orig = {}; foreach (l in Links("FireArrowExplosion")) orig[l] <- LinkTools.LinkGetData(l, "Intensity"); }
        local s = "";
        foreach (l, v in orig) { LinkTools.LinkSetData(l, "Intensity", v * f); s += " " + LinkTools.LinkGetData(l, "Intensity"); }
        Log("fire explosion x" + f + ": intensities now" + s);
    }
    function Restore()
    {
        if (orig == null) return;
        foreach (l, v in orig) LinkTools.LinkSetData(l, "Intensity", v);
    }

    function Spawn(dist, what)
    {
        local cp = Camera.GetPosition(), h = Camera.GetFacing().z, r = h * PI / 180.0;
        local x = cp.x + cos(r) * dist, y = cp.y + sin(r) * dist, hit = vector(), fz = cp.z - 5.0;
        try { if (Engine.PortalRaycast(vector(x, y, cp.z), vector(x, y, cp.z - 12.0), hit)) fz = hit.z; } catch (e) {}
        z = Object.BeginCreate(Object.Named("Servant"));
        Object.Teleport(z, vector(x, y, fz + 3.2), vector(0, 0, h + 180));
        Object.EndCreate(z);
        Property.SetLocal(z, "AI_Team", "", 1);
        puff = Object.BeginCreate(Object.Named(what));
        Object.Teleport(puff, vector(x, y, fz + 3.0), vector(0, 0, 0));
        Object.EndCreate(puff);
        Log("servant [" + z + "] + " + what + " [" + puff + "] " + dist + " ft ahead");
    }

    function State()
    {
        if (z == 0 || !Object.Exists(z)) return "gone";
        local m = "?", ko = false, hp = "?";
        try { m = Property.Get(z, "AI_Mode"); } catch (e) {}
        try { hp = Property.Get(z, "HitPoints"); } catch (e) {}
        try { local mp = Object.Named("M-KnockedOut"); ko = mp != 0 && Object.HasMetaProperty(z, mp); } catch (e) {}
        return "mode " + m + " hp " + hp + (ko ? " KNOCKED OUT" : " awake");
    }
}

class TPDevSrcProbe extends SqRootScript
{
    function OnBeginScript()
    {
        if (!("srcProbe" in ::TP_DEV) || !::TP_DEV.srcProbe || ("TPDevSrcArmed" in getroottable())) return;
        ::TPDevSrcArmed <- true;
        ::TPDevSrc.Log("field names:");
        try { ::TPDevSrc.DumpFields(); } catch (e) { ::TPDevSrc.Log("ERROR: " + e); }
        SetOneShotTimer("TPDevSrc", 3.0, 0);
    }
    // phase 2k: fire explosion at SCALES[k] of the game's strength beside a new servant; 2k+1: report
    function OnTimer()
    {
        if (message().name != "TPDevSrc") return;
        local T = ::TPDevSrc, ph = message().data, k = ph / 2;
        try {
            if (k >= T.SCALES.len()) { T.Restore(); T.Log("done"); return; }
            if (ph % 2 == 0) {
                T.Scale(T.SCALES[k]);
                T.Spawn(8.0, "FireArrowExplosion");
                T.Log("  servant before: " + T.State());
                SetOneShotTimer("TPDevSrc", 2.5, ph + 1); return;
            }
            T.Log("  fire at x" + T.SCALES[k] + ", after 2.5 s: " + T.State());
            if (T.z != 0 && Object.Exists(T.z)) Object.Destroy(T.z);
            T.Restore();
            SetOneShotTimer("TPDevSrc", 0.5, ph + 1);
        } catch (e) { T.Log("ERROR: " + e); T.Restore(); }
    }
}
