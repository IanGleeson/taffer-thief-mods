// ---- Taffer's mods: co-op helpers (mods-src/_shared/sq/tp_net.nut) -------------------------
// Pasted into a mod's script by mods-src/build.py (//@include tp_net.nut). Only matters while
// Taffer's Co-op runs a network game; in single player On() is false and nothing is sent.
//
// How the two copies talk: Networking.Broadcast from our own player object (the only object
// marked Hosted that every copy has) arrives at the partner's avatar on the other copy. Each mod
// that listens puts a small receiver script on the "Avatar" archetype (its dbmods file), so the
// avatar runs it. A single broadcast can be lost on the internet: one-off events go out three
// times (SendEvent) and the receiver drops repeats (Fresh); settings are re-sent every few seconds.
// Shots: the co-op script gives each shot of the partner a local "twin" (::TfcNet.remote) and maps
// the partner's object id of that shot to it (::TfcNet.twins[id] = [twin, archetype]).
if (!("TPShareV" in getroottable()) || ::TPShareV < 2) {   // a newer copy fills in the table already there (rules: tp_common.nut)
    ::TPShareV <- 2;
    ::TPShare <- function(name, t) {
        local rt = getroottable();
        if (!(name in rt)) { rt[name] <- t; return; }
        local old = rt[name];
        foreach (k, v in t) {
            local f = typeof v == "function" || typeof v == "native function";
            if ((k in old) && !f && typeof k == "string" && k.len() > 0 && k[0] >= 'a' && k[0] <= 'z') continue;   // state: kept
            old[k] <- v;
        }
    };
}
if (!("TPNet" in getroottable()) || ::TPNet.VERSION < __SHARED_VERSION__) ::TPShare("TPNet", {
    VERSION = __SHARED_VERSION__

    seen = {}             // event key -> game time it arrived (Fresh)

    function On() { try { return Networking.IsMultiplayer(); } catch (e) { return false; } }
    // the copy whose AIs think (single player counts as the host)
    function Host() { return !On() || Networking.MyPlayerNum() == 1; }
    function Client() { return On() && Networking.MyPlayerNum() != 1; }

    // our own player object
    function Me()
    {
        if (("TfcNet" in getroottable()) && ("player" in ::TfcNet) && ::TfcNet.player && Object.Exists(::TfcNet.player)) return ::TfcNet.player;
        local p = 0;
        try { p = Networking.PlayerNumToObj(Networking.MyPlayerNum()); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        if (p && Object.Exists(p)) return p;
        return Object.Named("Player");
    }
    // the other player's avatar on this copy (0 = none)
    function Partner()
    {
        if (!On()) return 0;
        local av = 0;
        try { av = Networking.PlayerNumToObj((Networking.MyPlayerNum() == 1) ? 2 : 1); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        return (av && Object.Exists(av)) ? av : 0;
    }

    // a copy of the partner's shot, made here by the co-op script
    function IsTwin(o) { return ("TfcNet" in getroottable()) && ("remote" in ::TfcNet) && (o in ::TfcNet.remote); }
    // this copy's twin of the partner's shot <id> (their object id), if it is still that kind of object
    function Twin(id, arch = 0)
    {
        if (!("TfcNet" in getroottable()) || !("twins" in ::TfcNet) || !(id in ::TfcNet.twins)) return 0;
        local t = ::TfcNet.twins[id], o = t[0];
        if (!Object.Exists(o) || Object.Archetype(o) != t[1]) return 0;
        if (arch != 0 && !Object.InheritsFrom(o, arch)) return 0;
        return o;
    }

    function Send(msg, data)
    {
        if (!On()) return false;
        local me = Me();
        if (!me) return false;
        try { Networking.Broadcast(me, msg, false, data + ""); } catch (e) { return false; }
        return true;
    }
    // A one-off event: sent now and again 0.5 and 1.5 s later. Put something unique in data (the
    // sender's object id and game time) for the receiver's Fresh.
    //  - script is a controller on our own player (it lives all mission): the repeats are timers
    //    named msg on it, and its OnTimer passes them on: if (name == msg) ::TPNet.Send(name, data).
    //  - anything else (the script of an item, which may be destroyed right after sending): the
    //    repeats wait in ::TPNet.later and go out from our player when they're due (checked every
    //    frame by a HUD handler of this file). Such a script needs no OnTimer for them.
    later = []            // repeats waiting: [msg, data, game time (ms) due]
    function SendEvent(script, msg, data)
    {
        if (!Send(msg, data)) return;
        local d = data + "", onPlayer = false;
        try { onPlayer = script.self == Me(); } catch (e) { onPlayer = false; }   // (a script without self: queued)
        if (onPlayer) {
            try { script.SetOneShotTimer(msg, 0.5, d); script.SetOneShotTimer(msg, 1.5, d); return; } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        }
        local now = Engine.SimTime();
        ::TPNet.later.append([msg, d, now + 500]);
        ::TPNet.later.append([msg, d, now + 1500]);
    }
    // the queued repeats that are due (from the HUD handler below, every frame)
    function SendLater()
    {
        local q = ::TPNet.later;
        if (q.len() == 0) return;
        local now = Engine.SimTime(), keep = [];
        foreach (r in q) {
            if (now < r[2] - 60000) continue;          // game time went back (an earlier save loaded): dropped
            if (now >= r[2]) Send(r[0], r[1]);
            else keep.append(r);
        }
        ::TPNet.later = keep;
    }
    // true the first time an event arrives, false for its repeats
    function Fresh(key)
    {
        local now = Engine.SimTime();
        if ((key in seen) && now >= seen[key] && now - seen[key] < 60000) return false;
        seen[key] <- now;
        if (seen.len() > 300) {
            local old = [];
            foreach (k, t in seen) if (now < t || now - t >= 60000) old.append(k);
            foreach (k in old) delete seen[k];
        }
        return true;
    }

    // A pickup a mod puts in the level after load, on the host's copy: hosted at once, as the co-op
    // script's marking pass would do. Its first pass runs before such items exist and the next one
    // about 10 s later; meanwhile the client, which loads them with the host's saved game, already
    // treats them as hosted.
    function HostPickup(o)
    {
        if (!On() || Networking.MyPlayerNum() != 1 || !Object.Exists(o) || Object.Named("TFC_NetHosted") == 0) return;
        if (Object.HasMetaProperty(o, "TFC_NetHosted") || Link.AnyExist(LinkTools.LinkKindNamed("Contains"), 0, o)) return;
        local wa = 0;   // only what the pass marks: things picked up (World Action has Move)
        try { wa = Property.Get(o, "FrobInfo", "World Action"); wa = (wa == null) ? 0 : wa.tointeger(); } catch (e) { wa = 0; }
        if ((wa & 1) == 0) return;
        Object.AddMetaProperty(o, "TFC_NetHosted");
        if (("TfcNet" in getroottable()) && ("watch" in ::TfcNet)) ::TfcNet.watch[o] <- "";   // its pickup log
    }

    // This copy's object of kind arch (archetype name or id) lying nearest pos, not carried, within
    // maxFt (0 if none): the copy of an object the partner's game told us about. Scans the mission
    // afresh (a copy may be seconds old), so it's for messages, not for every frame.
    function NearestCopy(arch, pos, maxFt = 6.0)
    {
        local a = (typeof arch == "string") ? Object.Named(arch) : arch;
        if (a == 0) return 0;
        local best = 0, bd = maxFt, contains = LinkTools.LinkKindNamed("Contains");
        foreach (o in ::TPCommon.Objects(Object.GetName(a), 0.0)) {
            if (!Object.Exists(o) || !Object.InheritsFrom(o, a) || Link.AnyExist(contains, 0, o)) continue;
            local d = (Object.Position(o) - pos).Length();
            if (d < bd) { bd = d; best = o; }
        }
        return best;
    }
    // Takes this copy's object away. A client's own thrown grenade-like object becomes a network
    // copy that the game won't destroy: that one is hidden and can't be picked up instead (as the
    // Meat Bait does). true: destroyed, false: kept by the game and hidden.
    function RemoveCopy(o)
    {
        if (!Object.Exists(o)) return true;
        try { Object.Destroy(o); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        if (!Object.Exists(o)) return true;
        try { Property.SetSimple(o, "RenderType", 1); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        try { Property.Set(o, "FrobInfo", "World Action", 0); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        return false;
    }

    function Words(d) { return split(d + "", " "); }
    function Vec(p, i) { return vector(p[i].tofloat(), p[i + 1].tofloat(), p[i + 2].tofloat()); }
    function VecText(v) { return format("%.3f %.3f %.3f", v.x, v.y, v.z); }
});
// The handler that sends SendEvent's queued repeats: one per run of the scripts.
if (!("g_TPNetLater" in getroottable())) {
    ::TPNetLater <- class extends IDarkOverlayHandler
    {
        function DrawHUD() { try { ::TPNet.SendLater(); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); } }
    };
    ::g_TPNetLater <- ::TPNetLater();
    DarkOverlay.AddHandler(::g_TPNetLater);
}
// ---- end of co-op helpers ------------------------------------------------------------------------
