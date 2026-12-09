// DEV ONLY (never packaged). Two tools, picked by ::TPProbe.MODE:
//  "books": opens each book in BOOKS with DarkUI.ReadBook (name, art = same name), one at a time,
//           1 s after load and then every STEP seconds; the harness screenshots and closes each.
//  "cam":   camera stand for pictures/placement checks: SHOTS[missN] = [name, x, y, z, dist, dz(, heading)].
//           Without a heading the 2 clearest directions (Engine.PortalRaycast) are used.
//           ["@notes"] = look down at every treasure note placed in this mission (TP_TNote_L<id>).
::TPProbe <- {
    MODE = "pickup"
    STEP = 4.0
    BOOKS = [
//@@BOOKS
        "tpn2a", "tpn4a"
//@@END
    ]
    DELAY = {miss12 = 9.0}
    SHOTS = {
//@@SHOTS
        miss2 = [["@notes"]]
        miss3 = [["@notes"]]
        miss4 = [["@notes"]]
        miss5 = [["@notes"]]
        miss6 = [["@notes"]]
        miss7 = [["@notes"]]
        miss9 = [["@notes"]]
        miss10 = [["@notes"]]
        miss11 = [["@notes"]]
        miss12 = [["@notes"]]
        miss13 = [["@notes"]]
        miss15 = [["@notes"]]
        miss16 = [["@notes"]]
        miss17 = [["@notes"]]
//@@END
    }
}

class TPMapProbe extends SqRootScript
{
    function Key()
    {
        local s = string(); Version.GetMap(s);
        local m = s.tostring().tolower(), i = m.find("miss");
        if (i == null) return "";
        local j = i + 4, d = "";
        while (j < m.len() && m[j] >= '0' && m[j] <= '9') { d += m[j].tochar(); j++; }
        return "miss" + d.tointeger();
    }
    function Clear(t, h, dist, dz)
    {
        local a = h * 3.14159265 / 180.0;
        local from = vector(t.x, t.y, t.z + dz * 0.5);
        local to = vector(t.x + cos(a) * dist, t.y + sin(a) * dist, t.z + dz);
        local hit = vector(), blocked = false;
        try { blocked = Engine.PortalRaycast(from, to, hit); } catch (e) { return 0.0; }   // true = hit the level
        if (!blocked) return dist;
        local dx = hit.x - t.x, dy = hit.y - t.y;
        return sqrt(dx * dx + dy * dy);
    }
    function Views()
    {
        local out = [], k = Key();
        if (!(k in ::TPProbe.SHOTS)) return out;
        foreach (s in ::TPProbe.SHOTS[k]) {
            if (s[0] == "@notes") {
                if (!("TPTNotes" in getroottable()) || !(k in ::TPTNotes.NOTES)) continue;
                foreach (n in ::TPTNotes.NOTES[k]) {
                    local o = Object.Named("TP_TNote_L" + n.id);
                    print("[CAM] note " + n.id + " obj " + o + (o > 0 ? " at " + Object.Position(o) : ""));
                    if (o > 0 && n.spot.len() > 4 && n.spot[4] == "wall") {     // wall notes: level views from 4 sides
                        foreach (h in [0.0, 90.0, 180.0, 270.0]) out.append(["wall" + n.id, Object.Position(o), h, 4.0, 0.3]);
                    } else if (o > 0) {
                        local t = Object.Position(o), best = [-1.0, 0.0];
                        for (local i = 0; i < 16; i++) { local c = Clear(t, i * 22.5, 5.0, 3.0); if (c > best[0]) best = [c, i * 22.5]; }
                        out.append(["note" + n.id, t, best[1], (best[0] - 0.8 < 4.5 ? best[0] - 0.8 : 4.5), 3.0]);
                    }
                }
                continue;
            }
            local t = vector(s[1], s[2], s[3]), dist = s[4], dz = s[5];
            if (s.len() > 6) { out.append([s[0], t, s[6], dist, dz]); continue; }
            local best = [];
            for (local i = 0; i < 16; i++) { local h = i * 22.5; best.append([Clear(t, h, dist, dz), h]); }
            best.sort(@(a, b) b[0] <=> a[0]);
            out.append([s[0] + "_a", t, best[0][1], (best[0][0] - 1.5 < dist ? best[0][0] - 1.5 : dist), dz]);
            foreach (b in best) {
                local dh = fabs(b[1] - best[0][1]); if (dh > 180) dh = 360 - dh;
                if (dh >= 60) { out.append([s[0] + "_b", t, b[1], (b[0] - 1.5 < dist ? b[0] - 1.5 : dist), dz]); break; }
            }
        }
        return out;
    }
    // "pickup": stand Garrett in front of the wall note TP_TNote_L2a (Bafford), facing it; the harness presses Enter (use)
    function Pickup(step)
    {
        local o = Object.Named("TP_TNote_L2a");
        if (step == 0) {
            if (o == 0) { print("[PICK] no note"); return; }
            local p = Object.Position(o), f = Object.Facing(o), h = f.z * 3.14159265 / 180.0;
            local nx = sin(h), ny = -cos(h);
            local stand = vector(p.x + nx * 2.4, p.y + ny * 2.4, p.z - 2.2);
            local yaw = atan2(-ny, -nx) * 180.0 / 3.14159265;
            Object.Teleport(self, stand, vector(0, 0, yaw));
            print("[PICK] note " + o + " at " + p + " facing " + f + " -> Garrett at " + stand + " yaw " + yaw);
            SetOneShotTimer("TPPick", 4.0);
        } else {
            local inv = false;
            foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), self, 0)) if (sLink(l).dest == o) inv = true;
            print("[PICK] in inventory: " + inv + " model " + Property.Get(o, "ModelName") + " name " + Property.Get(o, "GameName"));
            if (inv) { try { DarkUI.InvSelect(o); print("[PICK] selected"); } catch (e) { print("[PICK] select failed " + e); } }
        }
    }
    function OnBeginScript()
    {
        if (::TPProbe.MODE == "pickup") { SetOneShotTimer("TPPick0", 2.0); return; }
        SetData("tpcam_i", 0);
        local k = Key();
        SetOneShotTimer("TPCam", (k in ::TPProbe.DELAY) ? ::TPProbe.DELAY[k] : (::TPProbe.MODE == "books" ? 1.0 : 2.0));
    }
    function OnTimer()
    {
        if (message().name == "TPPick0") { Pickup(0); return; }
        if (message().name == "TPPick") { Pickup(1); return; }
        if (message().name != "TPCam") return;
        local i = GetData("tpcam_i");
        SetData("tpcam_i", i + 1);
        if (::TPProbe.MODE == "books") {
            if (i >= ::TPProbe.BOOKS.len()) { print("[BOOK] done"); return; }
            local b = ::TPProbe.BOOKS[i];
            print("[BOOK] " + i + " " + b);
            DarkUI.ReadBook(b, b);
            SetOneShotTimer("TPCam", ::TPProbe.STEP);
            return;
        }
        local v = Views();
        if (i == 0) print("[CAM] " + Key() + ": " + v.len() + " views");
        if (i >= v.len()) { Camera.ForceCameraReturn(); print("[CAM] done"); return; }
        local name = v[i][0], t = v[i][1], h = v[i][2], d = v[i][3], dz = v[i][4];
        if (d < 2.0) d = 2.0;
        local a = h * 3.14159265 / 180.0;
        local cam = vector(t.x + cos(a) * d, t.y + sin(a) * d, t.z + dz);
        local yaw = h + 180.0; if (yaw >= 360) yaw -= 360;
        local pitch = atan2(dz, d) * 180.0 / 3.14159265;
        local m = Object.BeginCreate(Object.Named("Marker"));
        Object.Teleport(m, cam, vector(0, pitch, yaw));
        Object.EndCreate(m);
        Camera.StaticAttach(m);
        print(format("[CAM] %d %s cam %.1f,%.1f,%.1f yaw %.0f pitch %.0f dist %.1f", i, name, cam.x, cam.y, cam.z, yaw, pitch, d));
        SetOneShotTimer("TPCam", ::TPProbe.STEP + 0.5);
    }
}
