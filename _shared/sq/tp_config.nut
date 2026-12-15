// ---- Taffer's mods: shared settings reader (mods-src/_shared/sq/tp_config.nut) --------
// Pasted into each mod's script by mods-src/build.py (//@include tp_config.nut), so every mod
// works on its own. Whichever mod loads first defines ::TPConfig; newer copies replace older
// (build.py stamps VERSION from this file's last change).
//
// Each mod ships config/<name>.json. A file of the same name in the game's Saved Games folder
// (Saved Games/Nightdive Studios/Thief Remastered) is laid over it key by key, so it only
// needs the settings you want to change, e.g. { "settings": { "price": 50 } }.
// (Scripts can read that folder but not write to it.)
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
if (!("TPConfig" in getroottable()) || ::TPConfig.VERSION < __SHARED_VERSION__) ::TPShare("TPConfig", {
    VERSION = __SHARED_VERSION__

    // campaign position (as used by the shops) -> names a player might write (build.py and
    // tools/make_readmes.py read this list from here)
    MISSIONS = ["training", "bafford", "cragscleft", "bonehoard", "assassins", "guild", "sword",
                "haunted", "mage", "lost city", "caverns", "undercover", "return", "escape",
                "bedfellows", "maw", "blooper"]

    // ---- a small JSON reader (also accepts // comments and trailing commas) ----
    Json = {
        function Parse(s)
        {
            local p = { s = s, i = 0 };
            // a UTF-8 BOM (Notepad's "UTF-8 with BOM", PowerShell's Out-File) is skipped; text
            // characters are signed here, so they're masked to bytes
            if (s.len() >= 3 && (s[0] & 0xFF) == 0xEF && (s[1] & 0xFF) == 0xBB && (s[2] & 0xFF) == 0xBF) p.i = 3;
            local v = Value(p);
            Ws(p);
            if (p.i < s.len()) Err(p, "unexpected text after the end");
            return v;
        }
        function Err(p, msg)
        {
            local line = 1;
            for (local k = 0; k < p.i && k < p.s.len(); k++) if (p.s[k] == '\n') line++;
            throw "line " + line + ": " + msg;
        }
        function Peek(p) { if (p.i >= p.s.len()) Err(p, "unexpected end of file"); return p.s[p.i]; }
        function Ws(p)
        {
            local s = p.s, n = s.len();
            while (p.i < n) {
                local c = s[p.i];
                if (c == ' ' || c == '\t' || c == '\n' || c == '\r') p.i++;
                else if (c == '/' && p.i + 1 < n && s[p.i + 1] == '/') { while (p.i < n && s[p.i] != '\n') p.i++; }
                else break;
            }
        }
        function Value(p)
        {
            Ws(p);
            local c = Peek(p);
            if (c == '{') return Obj(p);
            if (c == '[') return Arr(p);
            if (c == '"') return Str(p);
            if (c == 't') { Lit(p, "true"); return true; }
            if (c == 'f') { Lit(p, "false"); return false; }
            if (c == 'n') { Lit(p, "null"); return null; }
            return Num(p);
        }
        function Lit(p, w)
        {
            if (p.i + w.len() > p.s.len() || p.s.slice(p.i, p.i + w.len()) != w) Err(p, "expected " + w);
            p.i += w.len();
        }
        function Num(p)
        {
            local s = p.s, n = s.len(), st = p.i, isF = false;
            while (p.i < n) {
                local c = s[p.i];
                if ((c >= '0' && c <= '9') || c == '-' || c == '+') p.i++;
                else if (c == '.' || c == 'e' || c == 'E') { isF = true; p.i++; }
                else break;
            }
            if (p.i == st) Err(p, "unexpected character '" + s.slice(st, st + 1) + "'");
            local t = s.slice(st, p.i);
            try { return isF ? t.tofloat() : t.tointeger(); } catch (e) { Err(p, "bad number " + t); }
        }
        function Str(p)
        {
            local s = p.s, n = s.len(), out = "";
            p.i++;
            local st = p.i;
            while (true) {
                if (p.i >= n) Err(p, "unterminated string");
                local c = s[p.i];
                if (c == '"') { out += s.slice(st, p.i); p.i++; return out; }
                if (c == '\\' && p.i + 1 < n) {
                    out += s.slice(st, p.i);
                    local e = s[p.i + 1];
                    if (e == 'n') out += "\n";
                    else if (e == 't') out += "\t";
                    else if (e == 'u') { out += "?"; p.i += 4; }
                    else out += s.slice(p.i + 1, p.i + 2);
                    p.i += 2; st = p.i;
                    continue;
                }
                p.i++;
            }
        }
        function Arr(p)
        {
            p.i++;
            local a = [];
            while (true) {
                Ws(p);
                if (Peek(p) == ']') { p.i++; return a; }
                a.append(Value(p));
                Ws(p);
                local c = Peek(p);
                if (c == ',') { p.i++; continue; }
                if (c != ']') Err(p, "expected , or ] in a list");
            }
        }
        function Obj(p)
        {
            p.i++;
            local t = {};
            while (true) {
                Ws(p);
                if (Peek(p) == '}') { p.i++; return t; }
                if (Peek(p) != '"') Err(p, "expected a \"name\"");
                local k = Str(p);
                Ws(p);
                if (Peek(p) != ':') Err(p, "expected : after \"" + k + "\"");
                p.i++;
                t[k] <- Value(p);
                Ws(p);
                local c = Peek(p);
                if (c == ',') { p.i++; continue; }
                if (c != '}') Err(p, "expected , or } after \"" + k + "\"");
            }
        }
    }

    // A file's bytes as text. Squirrel can't turn a blob into a string, so it's read in one go and
    // turned into text 16 bytes per format() call, the pieces joined pairwise.
    function ReadText(path)
    {
        local f = file(path, "rb");
        local n = f.len(), b = null;
        if (n == 0) { f.close(); return ""; }
        try { b = f.readblob(n); } catch (e) { f.close(); throw e; }
        f.close();
        local parts = [], i = 0, tail = "";
        for (; i + 16 <= n; i += 16)
            parts.append(format("%c%c%c%c%c%c%c%c%c%c%c%c%c%c%c%c", b[i], b[i + 1], b[i + 2], b[i + 3], b[i + 4], b[i + 5], b[i + 6], b[i + 7],
                                b[i + 8], b[i + 9], b[i + 10], b[i + 11], b[i + 12], b[i + 13], b[i + 14], b[i + 15]));
        for (; i < n; i++) tail += format("%c", b[i]);
        while (parts.len() > 1) {
            local next = [];
            for (local j = 0; j < parts.len(); j += 2) next.append(j + 1 < parts.len() ? parts[j] + parts[j + 1] : parts[j]);
            parts = next;
        }
        return (parts.len() > 0 ? parts[0] : "") + tail;
    }

    // The folder of the mod whose top-level code calls this (kpf:/mods/<mod>/ or res/).
    function Root()
    {
        local src = getstackinfos(2).src;
        local k = src.find("sq_scripts");
        return (k != null) ? src.slice(0, k) : "";
    }

    // Tables are merged key by key; anything else (numbers, text, lists) is replaced.
    function Merge(under, over)
    {
        if (typeof under != "table" || typeof over != "table") return over;
        local out = clone under;
        foreach (k, v in over) out[k] <- (k in out) ? Merge(out[k], v) : v;
        return out;
    }

    // The mod's config/<name> with the player's Saved Games/<name> laid over it.
    // quiet: don't log that the Saved Games copy is used (for a file many mods read, like
    // tp_tools.json, so the log doesn't say it once per tool).
    hostUnread = {}       // the host's copies that couldn't be read (reported once per run)
    function Load(tag, root, name, quiet = false)
    {
        local cfg = {};
        try { cfg = Json.Parse(ReadText(root + "config/" + name)); }
        catch (e) { print(tag + " ERROR: can't read the mod's settings (" + root + "config/" + name + "): " + e); }
        // In a co-op game the client uses the host's files (so both shops and items match), not its own
        local src = "user:" + name, whose = "your " + name + " (Saved Games)", co = (name in PERSONAL) ? null : CoopSet();
        if (co != null) { src = (name in co) ? "user:tfcoop_cfg_" + name : null; whose = "the host's " + name + " (co-op copy tfcoop_cfg_" + name + ")"; }
        local text = null;
        if (src != null) try { text = ReadText(src); } catch (e) {
            text = null;                                  // (no file of the player's own: nothing to lay over)
            if (co != null && !(name in ::TPConfig.hostUnread)) {
                ::TPConfig.hostUnread[name] <- true;
                print(tag + " ERROR: can't read " + whose + ": " + e + " - using the mod's own settings");
            }
        }
        if (text != null) {
            try { cfg = Merge(cfg, Json.Parse(text)); if (!quiet) print(tag + " using " + whose); }
            catch (e) { print(tag + " settings: " + whose + " has a mistake, " + e + " - it is ignored"); }
        }
        return cfg;
    }

    // Taffer's Co-op: while a client is in a session, its co-op proxy keeps the host's settings files as
    // tfcoop_cfg_<name>, listed in tfcoop_cfg.txt (line 1: when the list was last written, rewritten every
    // minute while connected). The names in it, or null when there's no live session (no list, or one too old:
    // a set left by a crash is ignored). Files that are each player's own choice aren't taken from the host.
    PERSONAL = { ["tp_coop.json"] = 1, ["tp_weaponwheel.json"] = 1, ["tp_nightsky.json"] = 1, ["tp_ambientfx.json"] = 1, ["tp_itemlooks.json"] = 1 }
    // Read once per run of the scripts (every settings file asks; a session can't start or end
    // within a run: both load a mission or saved game).
    coopSet = null        // [the set or null] once read
    function CoopSet()
    {
        if (::TPConfig.coopSet == null) ::TPConfig.coopSet = [CoopRead()];
        return ::TPConfig.coopSet[0];
    }
    function CoopRead()
    {
        local t = null;
        try { t = ReadText("user:tfcoop_cfg.txt"); } catch (e) { return null; }   // no list: no session
        local lines = split(t, "\r\n");
        if (lines.len() == 0) return null;
        local age = 0;
        try { age = time() - strip(lines[0]).tointeger(); } catch (e) { return null; }   // a broken list counts as none
        if (age < -60 || age > 150) return null;     // (the proxy rewrites it every minute while connected)
        local set = {};
        for (local i = 1; i < lines.len(); i++) { local n = strip(lines[i]); if (n != "") set[n] <- true; }
        return set;
    }

    // Copies settings into a mod's table. spec: "jsonName": [field, kind, min, max]
    // kinds: "int", "num", "bool", "text", "list", "table", "mission" (campaign position:
    // a number, or a name such as "Bafford" or "Thieves' Guild"). Names starting "_" are notes.
    function Apply(tag, target, spec, settings)
    {
        if (typeof settings != "table") return;
        foreach (key, val in settings) {
            if (key.len() == 0 || key[0] == '_') continue;
            if (!(key in spec)) { print(tag + " settings: unknown setting \"" + key + "\" - ignored"); continue; }
            local sp = spec[key], kind = sp[1], v = val, ok = true;
            switch (kind) {
                case "int":
                case "num":
                    if (typeof v != "integer" && typeof v != "float") { ok = false; break; }
                    v = (kind == "int") ? v.tointeger() : v.tofloat();
                    if (sp.len() > 2 && v < sp[2]) { print(tag + " settings: \"" + key + "\" " + v + " is below " + sp[2] + " - using " + sp[2]); v = sp[2]; }
                    if (sp.len() > 3 && v > sp[3]) { print(tag + " settings: \"" + key + "\" " + v + " is above " + sp[3] + " - using " + sp[3]); v = sp[3]; }
                    break;
                case "bool":  ok = typeof v == "bool"; break;
                case "text":  ok = typeof v == "string"; break;
                case "list":  ok = typeof v == "array"; break;
                case "table": ok = typeof v == "table"; break;
                case "mission":
                    v = Mission(v);
                    if (v <= 0 && typeof val == "string") { print(tag + " settings: \"" + key + "\" \"" + val + "\" is an unknown mission - ignored"); continue; }
                    ok = v > 0;
                    break;
            }
            if (!ok) { print(tag + " settings: \"" + key + "\" has the wrong kind of value - ignored"); continue; }
            // a value that differs from the script's own default is noted (target.CHANGED), e.g. so a
            // player's own description can be used where the mod has shorter text of its own
            if ((sp[0] in target) && typeof v != "table" && typeof v != "array" && target[sp[0]] != v) {
                if (!("CHANGED" in target)) target.CHANGED <- {};
                target.CHANGED[sp[0]] <- true;
            }
            target[sp[0]] <- v;
        }
    }

    // A campaign position, or a mission's name: the name in MISSIONS found earliest in the text
    // wins, the longer one if two start at the same place ("Return to the Haunted Cathedral" is
    // "return", 13, not "haunted"). 0: not a mission.
    function Mission(v)
    {
        if (typeof v == "integer" || typeof v == "float") return v.tointeger();
        if (typeof v != "string") return 0;
        local s = v.tolower(), best = 0, at = -1, len = 0;
        foreach (i, m in MISSIONS) {
            local k = s.find(m);
            if (k != null && (at < 0 || k < at || (k == at && m.len() > len))) { best = i + 1; at = k; len = m.len(); }
        }
        return best;
    }
});
// ---- end of shared settings reader ------------------------------------------------------------
