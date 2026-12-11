// DEV PROBE (not shipped): Distant Art skyline + env map zone switch.
// Reads Saved Games/tp_probe.txt; re-runs it whenever its text changes.
//   tag BLOCK|Field|value     Engine.SetTagBlock, logs result + read-back
//   get BLOCK|Field           Engine.GetTagBlock
//   env ZONE|texture          Engine.SetEnvMapZone
//   cam HEADING|PITCH         camera on a marker at eye height, facing given
//   uncam                     camera back to Garrett
//   where                     log position + facing
// Lines starting # are ignored. tag/env lines also run at BeginScript (before the first frame).

if (!("TPProbeState" in getroottable())) ::TPProbeState <- { last = "", marker = 0 };

class TPSkyProbe extends SqRootScript
{
    function Log(s) { print("[PROBE] " + s); }

    function ReadCmds()
    {
        local t = "";
        try {
            local f = file("user:tp_probe.txt", "rb");
            for (local i = 0; i < f.len(); i++) t += f.readn('b').tochar();
            f.close();
        } catch (e) { return null; }
        return t;
    }

    function Split(s, sep)
    {
        local out = [], cur = "";
        foreach (c in s) { if (c == sep) { out.append(cur); cur = ""; } else cur += c.tochar(); }
        out.append(cur);
        return out;
    }

    function Trim(s)
    {
        local a = 0, b = s.len();
        while (a < b && s[a] <= 32) a++;
        while (b > a && s[b - 1] <= 32) b--;
        return s.slice(a, b);
    }

    function Run(text, early)
    {
        foreach (raw in Split(text, '\n')) {
            local line = Trim(raw);
            if (line == "" || line[0] == '#') continue;
            local sp = line.find(" ");
            local cmd = sp == null ? line : line.slice(0, sp);
            local arg = sp == null ? "" : Trim(line.slice(sp + 1));
            local a = Split(arg, '|');
            if (early && cmd != "tag" && cmd != "env") continue;
            try {
                if (cmd == "tag") {
                    local r = Engine.SetTagBlock(a[0], a[1], a[2]);
                    local back = "?";
                    try { back = Engine.GetTagBlock(a[0], a[1]); } catch (e2) { back = "get failed: " + e2; }
                    Log("tag " + a[0] + " \"" + a[1] + "\" = " + a[2] + " -> " + r + " (reads " + back + ")" + (early ? " [early]" : ""));
                } else if (cmd == "get") {
                    Log("get " + a[0] + " \"" + a[1] + "\" = " + Engine.GetTagBlock(a[0], a[1]));
                } else if (cmd == "env") {
                    local r = Engine.SetEnvMapZone(a[0].tointeger(), a[1]);
                    Log("env " + a[0] + " = " + a[1] + " -> " + r + (early ? " [early]" : ""));
                } else if (cmd == "cam") {
                    local st = ::TPProbeState;
                    if (!st.marker || !Object.Exists(st.marker)) st.marker = Object.Create(Object.Named("Marker"));
                    local p = Object.Position(self);
                    Object.Teleport(st.marker, vector(p.x, p.y, p.z + 2.0), vector(0, a[1].tofloat(), a[0].tofloat()));
                    Camera.StaticAttach(st.marker);
                    Log("cam heading " + a[0] + " pitch " + a[1]);
                } else if (cmd == "uncam") {
                    if (::TPProbeState.marker) Camera.CameraReturn(::TPProbeState.marker);
                    Log("uncam");
                } else if (cmd == "where") {
                    Log("where " + Object.Position(self) + " facing " + Camera.GetFacing());
                } else Log("unknown command: " + line);
            } catch (e) { Log("FAILED: " + line + " (" + e + ")"); }
        }
    }

    function OnBeginScript()
    {
        local t = ReadCmds();
        ::TPProbeState.last = "";
        if (t != null) Run(t, true);
        SetOneShotTimer("TPProbePoll", 0.5);
    }

    function OnTimer()
    {
        if (message().name != "TPProbePoll") return;
        local t = ReadCmds();
        if (t != null && t != ::TPProbeState.last) { ::TPProbeState.last = t; Log("-- running commands --"); Run(t, false); }
        SetOneShotTimer("TPProbePoll", 0.5);
    }
}
