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
if (!("TPShare" in getroottable())) ::TPShare <- function(name, t) {   // a newer copy fills in the table already there
    local rt = getroottable();
    if (name in rt) foreach (k, v in t) rt[name][k] <- v;
    else rt[name] <- t;
};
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
    // A one-off event: sent now and again 0.5 and 1.5 s later by timers named msg on `script`'s
    // object. That script's OnTimer must pass them on: if (name == msg) ::TPNet.Send(name, data).
    // Put something unique in data (the sender's object id and game time) for Fresh.
    function SendEvent(script, msg, data)
    {
        if (!Send(msg, data)) return;
        try { script.SetOneShotTimer(msg, 0.5, data + ""); script.SetOneShotTimer(msg, 1.5, data + ""); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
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

    function Words(d) { return split(d + "", " "); }
    function Vec(p, i) { return vector(p[i].tofloat(), p[i + 1].tofloat(), p[i + 2].tofloat()); }
    function VecText(v) { return format("%.3f %.3f %.3f", v.x, v.y, v.z); }
});
// ---- end of co-op helpers ------------------------------------------------------------------------
