// ---- Taffer's mods: co-op helpers (mods-src/_shared/sq/tp_net.nut) -------------------------
// Pasted into a mod's script by mods-src/build.py (//@include tp_net.nut). Only matters while
// Taffer's Co-op runs a network game; in single player On() is false and nothing is sent.
//
// How the two copies talk: Networking.Broadcast from our own player object (the only object
// marked Hosted that every copy has) arrives at the partner's avatar on the other copy. Each mod
// that listens puts a small receiver script on the "Avatar" archetype (its dbmods file), so the
// avatar runs it. A single broadcast can be lost on the internet: one-off events go out three
// times (SendEvent) and the receiver drops repeats (Fresh); settings are re-sent every few seconds.
// Shots: the co-op script gives each other player's shot a local "twin" (::TfcNet.remote) and maps the shooter's
// object id of that shot to it (::TfcNet.twins[id] = [twin, archetype]; by shooter too: ::TfcNet.twinsBy["<num>:<id>"]).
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
    // Up to four players (co-op 4-player phase 2b): every other player's avatar on this copy - the co-op script's
    // records (::TfcPeers, those still in the mission) when it runs, else the engine's player list
    function Others()
    {
        local out = [];
        if (!On()) return out;
        if ("TfcPeers" in getroottable()) {   // by player number (review 2: a table's own order is no order)
            for (local n = 1; n <= 16; n++) {
                if (!(n in ::TfcPeers)) continue;
                local P = ::TfcPeers[n];
                if (!P.away && P.av && Object.Exists(P.av)) out.append(P.av);
            }
            return out;
        }
        local me = 1;
        try { me = Networking.MyPlayerNum(); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        for (local n = 1; n <= 8; n++) {
            if (n == me) continue;
            local av = 0;
            try { av = Networking.PlayerNumToObj(n); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            if (av && Object.Exists(av)) out.append(av);
        }
        return out;
    }
    function IsOther(o) { if (!o) return false; foreach (a in Others()) if (a == o) return true; return false; }
    // one other player's avatar (0 = none): with two players, the partner
    function Partner() { local o = Others(); return o.len() ? o[0] : 0; }
    // the engine player number of another player's avatar (0 unknown): the same on every copy
    function Num(av)
    {
        if (!av || !("TfcPeerOf" in getroottable())) return 0;
        local P = null;
        try { P = ::TfcPeerOf(av); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        return (P != null) ? P.num : 0;
    }

    // a copy of another player's shot, made here by the co-op script
    function IsTwin(o) { return ("TfcNet" in getroottable()) && ("remote" in ::TfcNet) && (o in ::TfcNet.remote); }
    // this copy's twin of the shot <id> (the shooter's object id), if it is still that kind of object. from = the
    // shooter's avatar (the receiver's self): each player's ids are their own, so the same id can be two players'
    // shots (every client's first arrow was 1166 in the tests); without it, the last shot with that id
    function Twin(id, arch = 0, from = 0)
    {
        if (!("TfcNet" in getroottable())) return 0;
        local t = null, n = Num(from);
        if (n) { if (("twinsBy" in ::TfcNet) && ((n + ":" + id) in ::TfcNet.twinsBy)) t = ::TfcNet.twinsBy[n + ":" + id]; }
        else if (from && Others().len() > 1) return 0;   // review 2: a sender not known yet, with several others: it could be anyone's
        else if (("twins" in ::TfcNet) && (id in ::TfcNet.twins)) t = ::TfcNet.twins[id];   // shooter unknown: the newest with that id
        if (t == null) return 0;
        local o = t[0];
        if (!Object.Exists(o) || Object.Archetype(o) != t[1]) return 0;
        if (arch != 0 && !Object.InheritsFrom(o, arch)) return 0;
        return o;
    }
    // a twin this mod made itself (not the co-op script): known under the shooter's number too when from is given
    // the shooter's player number of twin o (0 not known)
    function TwinNum(o)
    {
        if (!o || !("TfcNet" in getroottable()) || !("twinsBy" in ::TfcNet)) return 0;
        foreach (k, tw in ::TfcNet.twinsBy) if (tw[0] == o) return tw[2];
        return 0;
    }
    // num: the shooter's player number, when it is known instead of their avatar (a twin fired again for another)
    function TwinSet(id, o, arch, from = 0, num = 0)
    {
        if (!("TfcNet" in getroottable())) return;
        if ("remote" in ::TfcNet) ::TfcNet.remote[o] <- true;
        if (!("twins" in ::TfcNet)) ::TfcNet.twins <- {};
        ::TfcNet.twins[id] <- [o, arch];
        local n = num ? num : Num(from);
        if (n) { if (!("twinsBy" in ::TfcNet)) ::TfcNet.twinsBy <- {}; ::TfcNet.twinsBy[n + ":" + id] <- [o, arch, n, id]; }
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
