// ---- Guard markers (shared by Taffer's mods; pasted in by build.py) ---------------
// ::TPMarks draws markers on the HUD where chosen creatures are, through walls, coloured by how
// alert they are: pale blue calm, yellow uneasy, orange searching, red hunting, grey down.
//   - A glowing ring (pictures in intrface/TPmk_*.png, drawn scaled so they stay sharp): solid when
//     you can see the creature, dashed when something is in between.
//   - Bigger and brighter near, smaller and fainter far off.
//   - Fades slowly over a mark's last FADE_LAST seconds, then goes.
//   - Pulses once when the creature grows more alert.
//   - Off screen: a chevron at the edge of the view pointing its way (pointers that would overlap
//     stack inward). Optional: the distance in feet; a range beyond which marks fade out.
// Without the pictures it falls back to plain line drawings.
//   ::TPMarks.Set(source, obj, seconds)   show obj for that long (replaces source's earlier time)
//   ::TPMarks.Clear(source, obj) / ClearSource(source)
//   ::TPMarks.Remaining(source)           [[obj, ms left], ...] (for saving)
//   ::TPMarks.Free()                      give back its pictures (when the scripts end)
// Several mods can include this: the newest copy loaded is used (build.py stamps VERSION). The look
// (SIZE ... RANGE) is set by the Marking Darts script after it includes this file.
//
// Overlay layers are scarce (64 per game session for every mod, never given back until the game
// quits), so the markers use at most MAX_LAYERS of them: one layer per picture in use, kept for the
// rest of the run. When that's used up, a picture without a layer is drawn with a near one of the
// same colour (a pointer one step round, the other ring), or else as a plain line drawing. A layer
// copies its picture, so the picture's bitmap is given back half a second after its layer is made.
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
if (!("TPMarks" in getroottable()) || ::TPMarks.VERSION < __SHARED_VERSION__) ::TPShare("TPMarks", {
    VERSION = __SHARED_VERSION__
    TAG = "MarkingDarts"        // log prefix (Marking Darts draws the marks)
    marks = {}          // "source:obj" -> { obj, src, until (ms of game time), start, lv, pulse, clear, clearAt }
    HEIGHT = 0.7        // ft above a creature's origin (its middle) to put its marker: on the chest
    FADE = 1500.0       // ms over which a marker goes at the very end
    EDGE = 34           // canvas units from the edge for off-screen pointers...
    EDGE_BOTTOM = 72    // ...and from the bottom (clear of the HUD)

    // the look (the Marking Darts settings file sets these)
    SIZE      = 28.0    // marker size, canvas units (the HUD is 480 tall), for a creature NEAR or closer
    SIZE_FAR  = 13.0    // ...and FAR or further
    NEAR      = 12.0    // ft
    FAR       = 90.0    // ft
    OPACITY   = 1.0     // 0..1
    FADE_LAST = 30.0    // seconds: over a mark's last this many seconds it fades to a third
    PULSE     = true    // pulse when the creature grows more alert
    POINTERS  = true    // edge pointers for creatures off screen
    DISTANCE  = false   // the distance in feet under each marker
    RANGE     = 0.0     // ft: beyond this a mark fades out (0 = no limit)
    PTR_SIZE  = 26.0    // edge pointer size
    SIGHT_MS  = 250     // how often each mark checks whether it can be seen
    ART       = "TPmk_" // intrface/TPmk_s<c>.png, TPmk_h<c>.png, TPmk_p<c>_<d>.png

    MAX_LAYERS = 20     // overlay layers the markers may use in all (see the top)
    GRACE = 120         // frames a layer no longer used is still drawn invisibly (a layer left undrawn
                        // comes back once at its picture's own size: one that has been is first
                        // drawn invisibly for a frame)
    FLUSH_SOURCES = true   // give a picture's bitmap back once its layer has copied it

    pools = {}          // picture name -> { bm, missing, layers, used, flushAt }
    order = []          // every layer made, oldest first
    layersFull = false  // the engine refused a layer: no more tries this run
    seenAt = {}         // layer -> frame it was last drawn (at any alpha)
    usedAt = {}         // layer -> frame it last showed a marker
    frame = 0
    planned = {}        // this frame's plan: picture name -> layers it takes
    planNew = 0         // ...and how many new layers that needs
    artOK = null        // null: not tried yet this run
    texts = []          // distances to draw this frame: [text, x, y, rgb, strength]
    ops = []            // pictures to draw this frame: [name, x, y, size, alpha] (worked out in DrawHUD:
                        // the screen projection only works there; drawn as overlay layers in DrawTOverlay)

    function Log(msg) { print("[" + TAG + "] " + msg); }

    function Now() { return Engine.SimTime(); }
    function Key(src, obj) { return src + ":" + obj; }

    function Set(src, obj, seconds)
    {
        local k = Key(src, obj);
        local now = Now();
        if (k in marks) marks[k].until = now + (seconds * 1000).tointeger();
        else marks[k] <- { obj = obj, src = src, until = now + (seconds * 1000).tointeger(), start = now,
                           lv = null, pulse = -100000, clear = true, clearAt = -100000 };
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

    // alertness as a colour index (0 calm .. 3 hunting, 4 dead or knocked out) and its colour
    function Level(o)
    {
        if (!::TPCommon.Awake(o)) return 4;
        local lv = 0;
        try { lv = Property.Get(o, "AI_Alertness", "Level"); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        return (lv >= 3) ? 3 : ((lv < 0) ? 0 : lv);
    }
    COLOURS = [[150, 200, 235], [235, 210, 90], [240, 150, 50], [235, 70, 55], [120, 120, 120]]
    function Colour(o) { return COLOURS[Level(o)]; }

    // ---- pictures: one overlay layer per picture in use, within MAX_LAYERS ----------------
    function Pool(name)
    {
        if (!(name in pools)) pools[name] <- { bm = -1, missing = false, layers = [], used = 0, flushAt = 0 };
        return pools[name];
    }
    // For the plan (DrawHUD): can this picture be drawn once more this frame? take: count it.
    function Avail(name, take)
    {
        local P = (name in pools) ? pools[name] : null;
        if (P != null && P.missing) return false;
        local have = (P == null) ? 0 : P.layers.len(), used = (name in planned) ? planned[name] : 0;
        local fresh = used >= have;
        if (fresh && (layersFull || order.len() + planNew >= MAX_LAYERS)) return false;
        if (take) { planned[name] <- used + 1; if (fresh) planNew++; }
        return true;
    }
    // the first of these pictures that can be drawn (counted in the plan), or null
    function Pick(names)
    {
        foreach (n in names) if (Avail(n, true)) return n;
        return null;
    }
    // DrawTOverlay: the next layer of this picture this frame, made if needed (-1: none)
    function Layer(name)
    {
        local P = Pool(name);
        if (P.missing) return -1;
        if (P.used < P.layers.len()) return P.layers[P.used++];
        if (layersFull || order.len() >= MAX_LAYERS) return -1;
        if (P.bm < 0) {
            try { P.bm = DarkOverlay.GetBitmap(name, "intrface\\"); } catch (e) { P.bm = -1; }
            if (P.bm < 0) { P.missing = true; Log("ERROR: marker picture " + name + " not found: drawn plain"); return -1; }
        }
        local h = -1;
        try { h = DarkOverlay.CreateTOverlayItemFromBitmap(0, 0, 255, P.bm, true); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        if (h < 0) {
            layersFull = true;
            Log("ERROR: no overlay layer left for the markers (" + order.len() + " made): the rest are drawn plain");
            return -1;
        }
        P.layers.append(h); P.used++;
        order.append(h);
        if (FLUSH_SOURCES) P.flushAt = Now() + 500;
        return h;
    }
    function Put(name, x, y, size, alpha) { ops.append([name, x, y, size, alpha]); }
    // a layer shown this frame; one not drawn in the last frame is drawn invisibly first
    function PutNow(h, x, y, size, alpha)
    {
        local s = size.tointeger(), warm = (h in seenAt) && seenAt[h] == frame - 1;
        DarkOverlay.UpdateTOverlaySize(h, s, s);
        DarkOverlay.UpdateTOverlayPosition(h, (x - s / 2.0).tointeger(), (y - s / 2.0).tointeger());
        DarkOverlay.UpdateTOverlayAlpha(h, (!warm || alpha < 0) ? 0 : (alpha > 255 ? 255 : alpha.tointeger()));
        DarkOverlay.DrawTOverlayItem(h);
        seenAt[h] <- frame;
        usedAt[h] <- frame;
    }
    function Hide(h)
    {
        DarkOverlay.UpdateTOverlayAlpha(h, 0);
        DarkOverlay.DrawTOverlayItem(h);
        seenAt[h] <- frame;
    }
    // bitmaps whose layers have copied them, given back half a second later (the engine may
    // still be drawing from one in the frame its layer was made)
    function FlushCopied()
    {
        local now = Now();
        foreach (P in pools) {
            if (P.bm < 0 || P.flushAt == 0 || (now < P.flushAt && now >= P.flushAt - 1000)) continue;
            try { DarkOverlay.FlushBitmap(P.bm); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            P.bm = -1; P.flushAt = 0;
        }
    }
    function Free()
    {
        for (local i = order.len() - 1; i >= 0; i--)               // newest first
            try { DarkOverlay.DestroyTOverlayItem(order[i]); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        foreach (P in pools) if (P.bm >= 0) try { DarkOverlay.FlushBitmap(P.bm); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        pools = {}; order = []; layersFull = false; seenAt = {}; usedAt = {}; frame = 0;
        planned = {}; planNew = 0; ops = []; texts = [];
        artOK = null;
    }

    // Can the player see it? (a clear line from the view to its chest; checked every SIGHT_MS)
    function Clear2(m, w, now)
    {
        if (now - m.clearAt < SIGHT_MS && now >= m.clearAt) return m.clear;
        m.clearAt = now;
        local clear = true;
        try {
            local hit = vector(), obj = object(), me = ::TPCommon.Id("Player");
            clear = Engine.ObjRaycast(Camera.GetPosition(), w, hit, obj, 0, 0, me, m.obj) == 0;
        } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        m.clear = clear;
        return clear;
    }

    // ---- every frame ---------------------------------------------------------------
    function Canvas()
    {
        local cw = 853, ch = 480;
        try { local w = int_ref(), h = int_ref(); Engine.GetCanvasSize(w, h); cw = w.tointeger(); ch = h.tointeger(); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
        return [cw, ch];
    }
    // how strong a mark is now (0..1): fade in, slow fade at the end, distance, range
    function Strength(m, now, dist)
    {
        local left = m.until - now, f = 1.0;
        local last = FADE_LAST * 1000.0;
        if (last > 0 && left < last) f *= 0.35 + 0.65 * (left / last);
        if (left < FADE) f *= left / FADE;
        if (now - m.start < 250) f *= (now - m.start) / 250.0;
        if (RANGE > 0 && dist > RANGE) f *= 1.0 - ((dist - RANGE) / 10.0 > 1.0 ? 1.0 : (dist - RANGE) / 10.0);
        return f * OPACITY;
    }
    // where the pictures go this frame (from DrawHUD)
    function Plan()
    {
        texts = []; ops = []; planned = {}; planNew = 0;
        if (marks.len() == 0) return;
        local now = Now(), gone = [], cv = Canvas(), cw = cv[0], ch = cv[1], cam = Camera.GetPosition();
        local placed = [];
        foreach (k, m in marks) {
            if (now >= m.until || !Object.Exists(m.obj)) { gone.append(k); continue; }
            local c = Level(m.obj);
            if (m.lv != null && c > m.lv && c < 4 && PULSE) m.pulse = now;
            m.lv = c;
            local p = Object.Position(m.obj), w = vector(p.x, p.y, p.z + HEIGHT);
            local dist = (w - cam).Length();
            local f = Strength(m, now, dist);
            if (f <= 0.01) continue;
            local x = int_ref(), y = int_ref(), on = false;
            try { on = DarkOverlay.WorldToScreen(w, x, y); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            local pulse = (now - m.pulse < 700) ? 1.0 - (now - m.pulse) / 700.0 : 0.0;
            if (on) {
                local k2 = (dist - NEAR) / (FAR - NEAR);
                k2 = (k2 < 0) ? 0.0 : (k2 > 1 ? 1.0 : k2);
                local size = (SIZE + (SIZE_FAR - SIZE) * k2) * (1.0 + 0.8 * pulse * pulse);
                local alpha = 255.0 * f * (1.0 - 0.4 * k2);
                if (pulse > 0) alpha = alpha + (255.0 * f - alpha) * pulse;
                local seen = Clear2(m, w, now);
                local pic = Pick([ART + (seen ? "s" : "h") + c, ART + (seen ? "h" : "s") + c]);
                if (pic != null) Put(pic, x.tointeger(), y.tointeger(), size, alpha);
                else { PlainColour(c, f); Diamond(x.tointeger(), y.tointeger(), 9); }   // (no layer to spare)
                if (DISTANCE) texts.append([format("%d ft", dist.tointeger()), x.tointeger(), (y.tointeger() + size / 2 + 1).tointeger(), COLOURS[c], f]);
                continue;
            }
            if (!POINTERS) continue;
            local cc = vector(1, 0, 0);
            try { cc = Camera.WorldToCamera(w); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            local ang = atan2(-cc.z, -cc.y);                   // screen: +x right (= -left), +y down (= -up)
            if (cc.x < 0 && fabs(cc.y) < 0.01 && fabs(cc.z) < 0.01) ang = PI / 2;
            local rx = cw / 2 - EDGE, ry = ch / 2 - ((sin(ang) > 0) ? EDGE_BOTTOM : EDGE);
            local px = cw / 2 + cos(ang) * rx, py = ch / 2 + sin(ang) * ry;
            // one already there: this one goes a step further in
            for (local tries = 0; tries < 6; tries++) {
                local hit = false;
                foreach (q in placed) if ((q[0] - px) * (q[0] - px) + (q[1] - py) * (q[1] - py) < PTR_SIZE * PTR_SIZE * 0.6) { hit = true; break; }
                if (!hit) break;
                px -= cos(ang) * PTR_SIZE * 0.8; py -= sin(ang) * PTR_SIZE * 0.8;
            }
            placed.append([px, py]);
            local d = ((ang / (PI / 8.0)) + 0.5).tointeger();
            d = ((d % 16) + 16) % 16;
            local pic = Pick([ART + "p" + c + "_" + d, ART + "p" + c + "_" + ((d + 1) % 16), ART + "p" + c + "_" + ((d + 15) % 16)]);
            if (pic != null) Put(pic, px, py, PTR_SIZE * (1.0 + 0.6 * pulse), 255.0 * f);
            else { PlainColour(c, f); Pointer(px, py, ang); Pointer(px - cos(ang) * 3, py - sin(ang) * 3, ang); }
            if (DISTANCE) texts.append([format("%d ft", dist.tointeger()), px.tointeger(), (py + PTR_SIZE / 2 + 1).tointeger(), COLOURS[c], f]);
        }
        foreach (k in gone) delete marks[k];
    }

    // ---- the plain line drawings (no pictures) and the distance text: from DrawHUD ----
    function PlainColour(c, f) { local col = COLOURS[c]; DarkOverlay.SetTextColor((col[0] * f).tointeger(), (col[1] * f).tointeger(), (col[2] * f).tointeger()); }
    function Line(x0, y0, x1, y1) { DarkOverlay.DrawLine(x0.tointeger(), y0.tointeger(), x1.tointeger(), y1.tointeger()); }
    function Diamond(x, y, r)
    {
        foreach (d in [0, 1, 2]) {
            local s = r - d;
            Line(x, y - s, x + s, y); Line(x + s, y, x, y + s);
            Line(x, y + s, x - s, y); Line(x - s, y, x, y - s);
        }
        for (local k = -2; k <= 2; k++) Line(x - 2 + abs(k), y + k, x + 2 - abs(k), y + k);
    }
    function Pointer(x, y, ang)
    {
        local c = cos(ang), s = sin(ang), L = 12.0, W = 8.0;
        local tx = x + c * L, ty = y + s * L;
        local lx = x - s * W, ly = y + c * W, rx = x + s * W, ry = y - c * W;
        Line(tx, ty, lx, ly); Line(tx, ty, rx, ry); Line(lx, ly, rx, ry);
    }
    function DrawPlain()
    {
        if (marks.len() == 0) return;
        local now = Now(), cv = Canvas(), cw = cv[0], ch = cv[1];
        foreach (k, m in marks) {
            if (now >= m.until || !Object.Exists(m.obj)) continue;
            local col = Colour(m.obj);
            local p = Object.Position(m.obj), w = vector(p.x, p.y, p.z + HEIGHT);
            local f = Strength(m, now, (w - Camera.GetPosition()).Length());
            DarkOverlay.SetTextColor((col[0] * f).tointeger(), (col[1] * f).tointeger(), (col[2] * f).tointeger());
            local x = int_ref(), y = int_ref(), on = false;
            try { on = DarkOverlay.WorldToScreen(w, x, y); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            if (on) { Diamond(x.tointeger(), y.tointeger(), 9); continue; }
            if (!POINTERS) continue;
            local c = vector(1, 0, 0);
            try { c = Camera.WorldToCamera(w); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            local ang = atan2(-c.z, -c.y);
            if (c.x < 0 && fabs(c.y) < 0.01 && fabs(c.z) < 0.01) ang = PI / 2;
            local rx = cw / 2 - EDGE, ry = ch / 2 - ((sin(ang) > 0) ? EDGE_BOTTOM : EDGE);
            local px = cw / 2 + cos(ang) * rx, py = ch / 2 + sin(ang) * ry;
            Pointer(px, py, ang); Pointer(px - cos(ang) * 3, py - sin(ang) * 3, ang);
        }
    }
    function DrawHUD()
    {
        if (artOK == false) { DrawPlain(); return; }
        if (artOK == null) return;
        Plan();
        foreach (t in texts) {
            local sw = int_ref(), sh = int_ref();
            try { DarkOverlay.GetStringSize(t[0], sw, sh); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            local col = t[3], f = t[4];
            DarkOverlay.SetTextColor((col[0] * f).tointeger(), (col[1] * f).tointeger(), (col[2] * f).tointeger());
            DarkOverlay.DrawString(t[0], t[1] - sw.tointeger() / 2, t[2]);
        }
    }
    function DrawTOverlay()
    {
        if (artOK == null) {           // the pictures there? (one try per run)
            local bm = -1;
            try { bm = DarkOverlay.GetBitmap(ART + "s0", "intrface\\"); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); }
            artOK = bm >= 0;
            if (bm >= 0) { local P = Pool(ART + "s0"); P.bm = bm; if (FLUSH_SOURCES) P.flushAt = Now() + 500; }
            else Log("ERROR: marker pictures not found: plain markers");
        }
        if (!artOK) return;
        frame++;
        foreach (P in pools) P.used = 0;
        foreach (o in ops) { local h = Layer(o[0]); if (h >= 0) PutNow(h, o[1], o[2], o[3], o[4]); }
        // the layers not showing a marker: drawn invisibly while recently used
        foreach (P in pools)
            for (local i = P.used; i < P.layers.len(); i++) {
                local h = P.layers[i];
                if ((h in usedAt) && frame - usedAt[h] <= GRACE) Hide(h);
            }
        if (FLUSH_SOURCES) FlushCopied();
    }
});

// The overlay handler: one per run of the scripts (it calls the newest copy's code).
if (!("g_TPMarksOverlay" in getroottable())) {
    ::TPMarksOverlay <- class extends IDarkOverlayHandler
    {
        function DrawHUD() { try { ::TPMarks.DrawHUD(); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); } }
        function DrawTOverlay() { try { ::TPMarks.DrawTOverlay(); } catch (e) { ::TPCommon.Quiet(e, __WHERE__); } }
    };
    ::g_TPMarksOverlay <- ::TPMarksOverlay();
    DarkOverlay.AddHandler(::g_TPMarksOverlay);
}
