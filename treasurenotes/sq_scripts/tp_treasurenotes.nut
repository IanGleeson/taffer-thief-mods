// ============================================================================
//  Treasure Notes  v1.1.0
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Notes that point at loot nobody tells you about: a guard's grumble, a dead
//  robber's scribble, a fence's tip. Each note carries a small sketch of the
//  spot. About two thirds of them lie somewhere in the levels; the rest are
//  sold by your fence before the mission.
//
//  How it works: a mission has up to four notes (archetypes TP_TNote1..4).
//  Their names, prices, texts (books/english/tpnXX.str) and art (books/tpnXX/)
//  are set from the NOTES table below every time a mission or save loads.
//  "found" notes are put in the level once, at the start of the mission;
//  "bought" notes are put in the shop.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPTNotes <- {

    VERSION = "1.1.0"
    TAG     = "TreasureNotes"   // log prefix
    ENABLED = true

    // ---- settings file (config/tp_treasurenotes.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled      = ["ENABLED", "bool"]
        sellInShop   = ["SHOP", "bool"]
        placeInLevel = ["FOUND", "bool"]
        priceScale   = ["PRICE_PCT", "int", 0, 1000]
        debug        = ["DEBUG", "bool"]
    }

    SHOP      = true    // sell the "bought" notes in the shop before the mission
    FOUND     = true    // put the "found" notes in the level
    PRICE_PCT = 100     // shop prices, in percent of the prices below
    DEBUG     = false

    ARCH       = "TP_TNote"            // + slot number 1..SLOTS
    SLOTS      = 4                     // archetypes TP_TNote1..4 in tp_treasurenotes.dml
    QV_PLACED  = "tp_tnotes_placed"    // mission: the found notes were put in the level
    QV_STOCKED = "tp_tnotes_stocked"   // mission: the shop was stocked

    // key = mission file. Per note: id (book + art name = "tpn" + id), how ("found"/"bought"),
    // title (inventory name), and either spot (found: x, y, z of the surface top, heading
    // in degrees[, "floor" = drop onto the floor below]) or price + desc (bought: shop text).
//@@NOTES
    NOTES = {
        miss2 = [
            { id = "2a", how = "found", model = "tpfold", title = "Guard's Note", spot = [88.00, -13.70, 9.08, 315.00, "wall"] },
            { id = "2b", how = "bought", model = "scroll", title = "Tip: Bafford's Sewers", price = 40,
              desc = "Directions to a flooded room in the sewers by Lord Bafford's manor, with a rough plan." },
        ]
        miss3 = [
            { id = "3c", how = "bought", model = "scroll", title = "Tip: The Lamp Ladder", price = 30,
              desc = "Something a miner left at the top of a ladder in the first level of the Cragscleft mines." },
            { id = "3d", how = "found", model = "tpfold", title = "Withheld Letter", spot = [45.00, 91.60, 14.54, 90.00] },
        ]
        miss4 = [
            { id = "4a", how = "found", model = "tpnbook", title = "Felix's Notebook", spot = [-86.00, -15.50, 0.00, 0.00, "floor"] },
            { id = "4b", how = "bought", model = "tpfold", title = "Tip: The Face Below", price = 60,
              desc = "Advice on a dangerous chamber deep in the Bonehoard." },
            { id = "4c", how = "found", model = "tpfold", title = "Cather's Notes", spot = [259.00, 48.00, 70.00, 270.00, "floor"] },
        ]
        miss5 = [
            { id = "5a", how = "found", model = "tpfold", title = "Maid's Note", spot = [-8.00, -401.90, 42.58, 0.00] },
            { id = "5b", how = "bought", model = "tpfold", title = "Tip: The Lower Docks", price = 30,
              desc = "About a footlocker on the waterfront below the street." },
        ]
        miss6 = [
            { id = "6a", how = "bought", model = "tpfold", title = "Tip: The Stone Faces", price = 50,
              desc = "A story about Constantine's gardens, from a fence whose cousin worked there." },
            { id = "6b", how = "found", model = "tpfold", title = "Guard's Note", spot = [289.30, 72.00, -69.42, 90.00, "wall"] },
            { id = "6c", how = "found", model = "tpcrump", title = "Servant's Note", spot = [301.60, -23.70, -53.42, 119.00] },
        ]
        miss7 = [
            { id = "7a", how = "found", model = "tpfold", title = "Note to Tam", spot = [247.10, -560.80, -44.48, 270.00] },
            { id = "7b", how = "bought", model = "scroll", title = "Tip: Over De Perrin Street", price = 40,
              desc = "Where somebody hid a gold vase above De Perrin Street before the quarter was shut." },
            { id = "7c", how = "found", model = "tpcrump", title = "Scrawled Note", spot = [179.60, -304.50, -53.42, 334.00] },
            { id = "7d", how = "found", model = "tpcrump", title = "Torn Note", spot = [218.50, -476.00, -74.00, 0.00, "floor"] },
        ]
        miss9 = [
            { id = "9a", how = "bought", model = "tpseal", title = "Tip: The Dark Gate", price = 30,
              desc = "Bram Gervaisius writes about the dark gate above the river." },
            { id = "9b", how = "found", model = "keepbook", title = "Journal Page", spot = [180.20, -78.20, -3.99, 0.00] },
            { id = "9c", how = "found", model = "lcscroll", title = "Sangar's Notes", spot = [274.50, -71.00, -6.00, 0.00, "floor"] },
        ]
        miss10 = [
            { id = "10a", how = "found", model = "hamscrol", title = "Novice's Letter", spot = [-190.50, -53.40, -44.00, 90.00, "floor"] },
        ]
        miss11 = [
            { id = "11a", how = "found", model = "scrollop", title = "Cook's Note", spot = [-74.90, -93.90, 2.58, 62.00, "wall"] },
            { id = "11b", how = "bought", model = "scroll", title = "Tip: The Roof of the Nave", price = 60,
              desc = "A roofer's directions to the beams over the cathedral nave." },
            { id = "11c", how = "found", model = "hamscrol", title = "Gravedigger's Note", spot = [-136.40, 21.40, -11.51, 315.00] },
            { id = "11d", how = "found", model = "hamscrol", title = "Brother's Note", spot = [24.00, 4.70, 3.00, 90.00, "floor"] },
        ]
        miss12 = [
            { id = "12a", how = "found", model = "tpcrump", title = "Scratched Note", spot = [62.00, 193.00, -91.00, 90.00, "floor"] },
            { id = "12b", how = "found", model = "tpfold", title = "Scrap of Paper", spot = [142.00, 218.00, -106.25, 0.00, "floor"] },
            { id = "12c", how = "found", model = "tpfold", title = "Maid's Note", spot = [248.00, 0.00, -70.00, 0.00, "floor"] },
        ]
        miss13 = [
            { id = "13a", how = "found", model = "hamscrol", title = "Hammerite Memo", spot = [-147.80, -41.60, -32.42, 90.00] },
        ]
        miss15 = [
            { id = "15a", how = "bought", model = "tpfold", title = "Tip: The South Cellar Hearth", price = 40,
              desc = "About a fireplace in the Downwinders' south cellars, next door to Magrin." },
            { id = "15b", how = "found", model = "tpcrump", title = "Note to Davey", spot = [29.00, -135.00, -9.50, 0.00] },
            { id = "15c", how = "found", model = "tpfold", title = "Grumbling Note", spot = [-179.50, -79.80, -16.42, 0.00] },
        ]
        miss16 = [
            { id = "16a", how = "bought", model = "tpnbook", title = "Tip: Verlin's Study", price = 50,
              desc = "Where Mage Verlin keeps a private study off the Central Library." },
            { id = "16b", how = "found", model = "scrollop", title = "Turnkey's Note", spot = [10.80, -27.80, -71.42, 344.00, "wall"] },
            { id = "16c", how = "found", model = "tpfold", title = "Servant's Note", spot = [-4.90, -17.80, -7.42, 0.00] },
        ]
        miss17 = [
            { id = "17a", how = "found", model = "playbill", title = "Usher's Note", spot = [41.50, -7.50, 21.73, 0.00] },
            { id = "17b", how = "bought", model = "scroll", title = "Tip: The Old Master's Wine", price = 50,
              desc = "Where four bottles of good wine are hidden in the Opera House cellar." },
            { id = "17c", how = "found", model = "tpfold", title = "Giry's Note", spot = [-382.50, -381.00, 72.00, 0.00, "floor"] },
        ]
    }
//@@END

    player = 0

    // ---- utilities -----------------------------------------------------------

    function IsFanMission()
    {
        try { local s = string(); Version.GetCurrentFM(s); return s.tostring() != ""; } catch (e) { ::TPTNotes.Quiet(e, __WHERE__); }
        return false;
    }
    // This mission's notes (none in a fan mission: its missN files aren't the original missions).
    function Notes()
    {
        local k = MissionKey();
        return ((k in NOTES) && !IsFanMission()) ? NOTES[k] : [];
    }
    function Price(n) { return (n.price * PRICE_PCT + 50) / 100; }

    function Carries(container, arch)
    {
        local a = Object.Named(arch);
        if (a == 0) return false;
        foreach (o in Contents(container)) if (Object.InheritsFrom(o, a)) return true;
        return false;
    }

    // ---- the archetypes: this mission's names, texts, art and prices (every load: saves restore archetypes)
    function EnsureArchetypes()
    {
        local notes = Notes();
        for (local i = 0; i < notes.len() && i < SLOTS; i++) {
            local n = notes[i], a = Object.Named(ARCH + (i + 1));
            if (a == 0) { Log("ERROR: archetype " + ARCH + (i + 1) + " missing - is tp_treasurenotes.dml loaded?"); return false; }
            Property.SetSimple(a, "GameName", "@tp: \"" + n.title + "\"");
            if (n.how == "bought") {
                Property.SetSimple(a, "GameDesc", "@tp: \"" + n.desc + "  Cost: " + Price(n) + "\"");
                Property.SetSimple(a, "SalePrice", Price(n));
            }
            try { Property.SetSimple(a, "Book", "tpn" + n.id); } catch (e) { Log("ERROR setting Book: " + e); }
            if ("model" in n) { try { Property.SetSimple(a, "ModelName", n.model); } catch (e) { Log("ERROR setting ModelName: " + e); } }
            try { Property.SetSimple(a, "BookArt", "tpn" + n.id); } catch (e) { Log("ERROR setting BookArt: " + e); }
        }
        return true;
    }

    // ---- shop ----------------------------------------------------------------
    function StockShop()
    {
        if (!ENABLED || !SHOP) return;
        if (Q(QV_STOCKED) == 1) return;
        local store = FindStore();
        if (store == 0) return;                    // no shop before this mission
        SetMission(QV_STOCKED, 1);
        local notes = Notes();
        for (local i = 0; i < notes.len() && i < SLOTS; i++) {
            if (notes[i].how != "bought") continue;
            local o = Object.Create(Object.Named(ARCH + (i + 1)));
            PutIn(o, store);
            Log("Shop stocked: " + notes[i].title + " @ " + Price(notes[i]) + "g");
        }
    }

    // half the thickness of each model lying flat (the model is centred on its origin)
    ZOFF = { scroll = 0.20, hamscrol = 0.16, scrollop = 0.12, lcscroll = 0.10, lcscrosp = 0.09, keepbook = 0.04,
             playbill = 0.03, tpfold = 0.04, tpseal = 0.04, tpcrump = 0.32, tpnbook = 0.08 }

    // nearest flat wall within 12 ft of p (16 directions): [position just off the wall, facing upright against it]
    function Ray(a, b)
    {
        local hit = vector();
        try { if (Engine.PortalRaycast(a, b, hit)) return hit; } catch (e) { ::TPTNotes.Quiet(e, __WHERE__); }     // true = hit the level
        return null;
    }
    function WallSpot(p, model)
    {
        local hits = [];
        for (local k = 0; k < 16; k++) {
            local a = k * 3.14159265 / 8.0, d = vector(cos(a), sin(a), 0);
            local h = Ray(p, vector(p.x + d.x * 12.0, p.y + d.y * 12.0, p.z));
            if (h != null) hits.append([sqrt((h.x - p.x) * (h.x - p.x) + (h.y - p.y) * (h.y - p.y)), h, d]);
        }
        hits.sort(@(x, y) x[0] <=> y[0]);
        foreach (c in hits) {
            local h = c[1], d = c[2], sx = -d.y * 0.6, sy = d.x * 0.6;
            // two more rays, parallel, 0.6 ft to either side: all three must land on one flat wall
            local h1 = Ray(vector(p.x + sx, p.y + sy, p.z), vector(p.x + sx + d.x * 14.0, p.y + sy + d.y * 14.0, p.z));
            local h2 = Ray(vector(p.x - sx, p.y - sy, p.z), vector(p.x - sx + d.x * 14.0, p.y - sy + d.y * 14.0, p.z));
            if (h1 == null || h2 == null) continue;
            local tx = h1.x - h2.x, ty = h1.y - h2.y, l = sqrt(tx * tx + ty * ty);
            local mx = (h1.x + h2.x) / 2 - h.x, my = (h1.y + h2.y) / 2 - h.y;
            if (l < 0.3 || l > 6.0 || sqrt(mx * mx + my * my) > 0.15) continue;     // a corner or an edge
            local nx = -ty / l, ny = tx / l;
            if (nx * d.x + ny * d.y > 0) { nx = -nx; ny = -ny; }                  // pointing back into the room
            // the model's flat face (+z) turned to face the room: bank 90, heading from the wall normal
            local hdg = atan2(nx, -ny) * 180.0 / 3.14159265;
            // the unrolled scroll's sheet is one-sided and faces -z: roll it the other way (as the game's own notices are)
            if (model == "scrollop") { hdg += 180.0; return [vector(h.x + nx * 0.26, h.y + ny * 0.26, h.z), vector(270, 0, hdg)]; }
            return [vector(h.x + nx * 0.06, h.y + ny * 0.06, h.z), vector(90, 0, hdg)];
        }
        return null;
    }

    // ---- the found notes in the level -------------------------------------------
    function PlaceNotes()
    {
        if (Q(QV_PLACED) == 1) return;
        SetMission(QV_PLACED, 1);
        if (!ENABLED || !FOUND) return;
        local notes = Notes();
        for (local i = 0; i < notes.len() && i < SLOTS; i++) {
            local n = notes[i];
            if (n.how != "found") continue;
            if (player > 0 && Carries(player, ARCH + (i + 1))) continue;
            // spot: x, y, z, heading[, "floor"]. A table top is given exactly (the engine's ray
            // test only sees the level, not furniture); "floor" = drop onto the floor below z.
            local s = n.spot, hit = vector(), inside = false;
            try { inside = Engine.PortalRaycast(vector(s[0], s[1], s[2] + 1.0), vector(s[0], s[1], s[2] - 30.0), hit); } catch (e) { ::TPTNotes.Quiet(e, __WHERE__); }
            if (!inside) { Log("ERROR: note " + n.id + " spot is outside the level - not placed"); continue; }
            local kind = s.len() > 4 ? s[4] : "";
            local mdl = ("model" in n) ? n.model : "scroll";
            local zoff = (mdl in ZOFF) ? ZOFF[mdl] : 0.15;
            local p = vector(s[0], s[1], (kind == "floor") ? hit.z + zoff + 0.01 : s[2] + zoff + 0.01);
            local face = vector(0, 0, s[3]);
            if (kind == "wall") {
                // pinned to the nearest wall: 2.6 ft above the given surface, flat against the wall
                local w = WallSpot(vector(s[0], s[1], s[2] + 2.6), mdl);
                if (w != null) { p = w[0]; face = w[1]; }
                else { kind = ""; Log("note " + n.id + ": no wall within reach, left on the surface"); }
            }
            local o = Object.BeginCreate(Object.Named(ARCH + (i + 1)));
            Object.SetName(o, "TP_TNote_L" + n.id);
            Object.Teleport(o, p, face);
            Object.EndCreate(o);
            // hold it where it was put (it would slide off tables / fall off walls); picking it up still works
            try { Physics.ControlCurrentPosition(o); Physics.ControlCurrentRotation(o); } catch (e) { Dbg("pin failed: " + e); }
            ::TPNet.HostPickup(o);   // co-op: a network pickup on the host's copy too, before the client joins
            Log("note " + n.id + " (" + mdl + ") placed at " + p.x + ", " + p.y + ", " + p.z + (kind == "wall" ? " on the wall" : ""));
        }
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPTNotes.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPTNotes.TAG + "]", ::TPConfig.Root(), "tp_treasurenotes.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPTNotes.TAG + "]", ::TPTNotes, ::TPTNotes.SETTINGS, cfg.settings);
}


// On the player (tp_treasurenotes.dml, metaproperty TP_TNotesMP).
class TPTNotesCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPTNotes.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPTNotes.player = self;
            ::TPTNotes.EnsureArchetypes();
            if (::TPTNotes.ENABLED) ::TPTNotes.StockShop();
        } catch (e) { ::TPTNotes.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        ::TPTNotes.player = self;
        SetOneShotTimer("TPTNotesStart", 0.6);
    }
    function OnTimer()
    {
        if (message().name != "TPTNotesStart") return;
        try { ::TPTNotes.PlaceNotes(); } catch (e) { ::TPTNotes.Log("ERROR: " + e); }
    }
}

try { ::TPTNotes.EnsureArchetypes(); } catch (e) { ::TPTNotes.Quiet(e, __WHERE__); }
::TPTNotes.Log("Treasure Notes v" + ::TPTNotes.VERSION + " loaded");
if (!::TPTNotes.ENABLED) ::TPTNotes.Log("switched off in the settings file");
