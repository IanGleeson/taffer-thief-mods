// ---- Guard markers (shared by Taffer's mods; pasted in by build.py) ---------------
// ::TPMarks draws small markers on the HUD where chosen creatures are, through walls,
// coloured by how alert they are: pale blue calm, yellow uneasy, orange searching, red
// hunting. Off-screen ones get a pointer at the edge of the view.
//   ::TPMarks.Set(source, obj, seconds[, h]) show obj for that long (replaces source's earlier time);
//                                          h = ft above its origin (default HEAD; the origin is its middle)
//   ::TPMarks.Clear(source, obj) / ClearSource(source)
//   ::TPMarks.Remaining(source)           [[obj, ms left], ...] (for saving)
// Several mods can include this: the first one to load creates it, the rest share it.
if (!("TPMarks" in getroottable())) {
    ::TPMarks <- {
        marks = {}          // "source:obj" -> { obj, src, until (ms of game time), start }
        HEAD = 2.4          // ft above a creature's origin to put its marker
        FADE = 1500.0       // ms over which a marker fades out at the end
        EDGE = 34           // canvas units from the edge for off-screen pointers...
        EDGE_BOTTOM = 72    // ...and from the bottom (clear of the HUD)

        function Now() { return Engine.SimTime(); }
        function Key(src, obj) { return src + ":" + obj; }

        function Set(src, obj, seconds, h = null)
        {
            local k = Key(src, obj);
            local now = Now();
            if (k in marks) marks[k].until = now + (seconds * 1000).tointeger();
            else marks[k] <- { obj = obj, src = src, until = now + (seconds * 1000).tointeger(), start = now, h = (h != null) ? h : HEAD };
        }
        function Clear(src, obj) { local k = Key(src, obj); if (k in marks) delete marks[k]; }
        function ClearSource(src)
        {
            local gone = [];
            foreach (k, m in marks) if (m.src == src) gone.append(k);
            foreach (k in gone) delete marks[k];
        }
        function Remaining(src)
        {
            local out = [], now = Now();
            foreach (m in marks) if (m.src == src && m.until > now) out.append([m.obj.tointeger(), m.until - now]);
            return out;
        }
        function Active() { return marks.len() > 0; }

        // colour for the creature's alertness (0 calm .. 3 hunting); dead or knocked out: grey
        function Colour(o)
        {
            local lv = 0;
            try { lv = Property.Get(o, "AI_Alertness", "Level"); } catch (e) {}
            local mode = 0;
            try { mode = Property.Get(o, "AI_Mode"); } catch (e) {}
            if (mode == 5) return [120, 120, 120];               // dead / unconscious
            if (lv >= 3) return [235, 70, 55];
            if (lv == 2) return [240, 150, 50];
            if (lv == 1) return [235, 210, 90];
            return [150, 200, 235];
        }

        function Line(x0, y0, x1, y1) { DarkOverlay.DrawLine(x0.tointeger(), y0.tointeger(), x1.tointeger(), y1.tointeger()); }

        // a diamond (outline drawn three times for weight) round a small solid centre
        function Diamond(x, y, r)
        {
            foreach (d in [0, 1, 2]) {
                local s = r - d;
                Line(x, y - s, x + s, y); Line(x + s, y, x, y + s);
                Line(x, y + s, x - s, y); Line(x - s, y, x, y - s);
            }
            for (local k = -2; k <= 2; k++) Line(x - 2 + abs(k), y + k, x + 2 - abs(k), y + k);
        }
        // an arrowhead at the edge of the view pointing toward an off-screen creature
        function Pointer(x, y, ang)
        {
            local c = cos(ang), s = sin(ang), L = 12.0, W = 8.0;
            local tx = x + c * L, ty = y + s * L;
            local lx = x - s * W, ly = y + c * W, rx = x + s * W, ry = y - c * W;
            Line(tx, ty, lx, ly); Line(tx, ty, rx, ry); Line(lx, ly, rx, ry);
        }

        function Draw()
        {
            if (marks.len() == 0) return;
            local now = Now(), gone = [];
            local cw = 853, ch = 480;
            try { local w = int_ref(), h = int_ref(); Engine.GetCanvasSize(w, h); cw = w.tointeger(); ch = h.tointeger(); } catch (e) {}
            foreach (k, m in marks) {
                if (now >= m.until || !Object.Exists(m.obj)) { gone.append(k); continue; }
                local col = Colour(m.obj);
                local left = m.until - now;
                local f = (left < FADE) ? left / FADE : 1.0;
                if (now - m.start < 250) f = f * (now - m.start) / 250.0;       // fade in
                DarkOverlay.SetTextColor((col[0] * f).tointeger(), (col[1] * f).tointeger(), (col[2] * f).tointeger());
                local p = Object.Position(m.obj);
                local w = vector(p.x, p.y, p.z + m.h);
                local x = int_ref(), y = int_ref(), on = false;
                try { on = DarkOverlay.WorldToScreen(w, x, y); } catch (e) {}
                if (on) { Diamond(x.tointeger(), y.tointeger(), 9); continue; }
                // off screen (or behind): point from the centre toward it, at the edge
                local c = vector(1, 0, 0);
                try { c = Camera.WorldToCamera(w); } catch (e) {}
                local ang = atan2(-c.z, -c.y);                   // screen: +x right (= -left), +y down (= -up)
                if (c.x < 0 && fabs(c.y) < 0.01 && fabs(c.z) < 0.01) ang = PI / 2;
                local rx = cw / 2 - EDGE, ry = ch / 2 - ((sin(ang) > 0) ? EDGE_BOTTOM : EDGE);
                local px = cw / 2 + cos(ang) * rx, py = ch / 2 + sin(ang) * ry;
                Pointer(px, py, ang); Pointer(px - cos(ang) * 3, py - sin(ang) * 3, ang);
            }
            foreach (k in gone) delete marks[k];
        }
    };

    ::TPMarksOverlay <- class extends IDarkOverlayHandler
    {
        function DrawHUD() { try { ::TPMarks.Draw(); } catch (e) {} }
    };
    ::g_TPMarksOverlay <- ::TPMarksOverlay();
    DarkOverlay.AddHandler(::g_TPMarksOverlay);
}
