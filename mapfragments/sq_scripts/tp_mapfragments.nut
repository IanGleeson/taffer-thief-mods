// ============================================================================
//  Map Fragments  v1.1.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  The maps you get before a job often leave whole areas out ("INSIDE ?",
//  "LOCATION UNKNOWN"). This mod adds one hand-drawn map page per mission for
//  such an area, in the style of that mission's own map, with notes in the
//  margins. You get it by buying the fragment in the shop before the mission,
//  or by finding the scrap of map somewhere in the level.
//
//  How it works: each fragment is map page 0 of its mission (vanilla maps start
//  at page 1). Owning the scrap sets the quest variable map_min_page to 0, so the
//  map shows the extra page.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPMapFrag <- {

    VERSION = "1.1.2"
    TAG     = "MapFragments"   // log prefix
    ENABLED = true

    // ---- settings file (config/tp_mapfragments.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled      = ["ENABLED", "bool"]
        price        = ["PRICE", "int", 0, 100000]
        sellInShop   = ["SHOP", "bool"]
        placeInLevel = ["FOUND", "bool"]
        debug        = ["DEBUG", "bool"]
    }

    PRICE = 60          // gold, in the shop
    SHOP  = true        // sell the mission's fragment in the shop before the mission
    FOUND = true        // put the scrap somewhere in the level (unless you bought it)
    DEBUG = false

    ARCH       = "TP_MapScrap"
    QV_DONE    = "tp_mapfrag"          // mission: the page is on the map
    QV_PLACED  = "tp_mapfrag_placed"   // mission: the scrap was put in the level (or skipped)
    QV_STOCKED = "tp_mapfrag_stocked"  // mission: the shop was stocked

    // One fragment per mission (key = mission file). spot = where the scrap lies in the
    // level: x, y, z (top of the surface), heading in degrees.
    FRAGMENTS = {
        miss1  = { title = "The Sparring Yard", spot = [-122.2, 197.6, 10.58, 0],
                  desc = "A novice's sketch of the sparring yard and the rooms past the portcullis." }
        miss2  = { title = "Bafford's Cellars", spot = [54.9, 41.6, 2.58, 0],
                  desc = "A plan of the cellars under Lord Bafford's manor, drawn by a former servant." }
        miss3  = { title = "The Barracks", spot = [72.2, -32.1, -14.50, 90],
                  desc = "The barracks, chapel and officers' quarters above the prison, drawn by a former prisoner." }
        miss4  = { title = "The Burrick Tunnels", spot = [110.4, 44.6, 35.52, 0],
                  desc = "The grave robber Adolpho's sketch of the burrick tunnels under the Halls of Echoing Repose." }
        miss5  = { title = "Ramirez's Mansion", spot = [105.0, -307.2, 56.58, 92],
                  desc = "A servant's plan of Ramirez's mansion from the inside: both floors, the basement and a few remarks." }
        miss6  = { title = "Constantine's Mansion", spot = [309.8, -85.8, -69.42, 0],
                  desc = "A rough plan of Constantine's house from the inside, as far as anyone could follow it." }
        miss7  = { title = "The Cathedral", spot = [316.6, -69.8, -43.99, 180],
                  desc = "A copy of the builders' plan of the cathedral, with notes added by a frightened thief." }
        miss9  = { title = "The Way Down", spot = [-156.5, 129.0, 172.5, 0, "floor"],
                  desc = "The way down from the ruins to the old library, sketched on the back of an old glyph map." }
        miss10 = { title = "The Temple Crypts", spot = [-150.6, -36.2, -32.42, 0],
                  desc = "The missing page of the temple map: the crypts below, drawn by the same hand as the rest." }
        miss11 = { title = "The Winter Tunnels", spot = [-75.4, 40.2, -9.42, 90],
                  desc = "The tunnels under the cloister that the brothers used when the snow was deep." }
        miss12 = { title = "Under the Mansion", spot = [49.0, 121.0, -62.0, 0, "floor"],
                  desc = "The caves under Constantine's mansion, where the beasts live." }
        miss13 = { title = "The West Streets", spot = [-137.5, -33.2, -32.43, 0],
                  desc = "The streets west of the temple and the brothers' graveyard, in the same neat hand as the temple maps." }
        miss14 = { title = "The Maw", spot = [-397.0, 154.0, 171.0, 0, "floor"],
                  desc = "A few sketches of places in the Maw, each on a different scrap of paper." }
        miss15 = { title = "Reuben's and Donal's", spot = [9.6, 8.6, -8.03, 0],
                  desc = "The insides of Reuben's and Donal's houses, as far as anyone in the Guild has seen them." }
        miss16 = { title = "The Gardens and the Water Tower", spot = [84.8, 0.6, -46.97, 90],
                  desc = "The gardens between the towers, and the Water Tower that the other maps leave out." }
        miss17 = { title = "The Caves", spot = [47.1, -46.2, -5.75, 0],
                  desc = "The caves between the Opera House and Giry's home." }
    }

    // 'You are here' on the fragment page: the room objects our page draws (ones the vanilla map
    // leaves out, and ones it draws better): [object id, its name, region on page 0].
    // Generated by art_src/herezones.py.
    HERE = {
        //@@HERE
        miss1 = [[46, "PorchDoorTrigger", 0], [27, "ShootingArea", 1], [28, "SparringArea", 2], [79, "PartnerRooms", 3], [25, "Porch", 4], [26, "TableArea", 5], [24, "Combat", 6], [29, "PortArea", 7]]
        miss2 = [[667, "Basement", 0], [1244, "ConversationTrigger", 0], [460, "EnterBasement", 0], [569, "ActuallyBasement", 1]]
        miss3 = [[38, "Upper", 0], [299, "Quarters", 0], [298, "Messhall", 0], [1212, "TithesVO", 0], [300, "Barracks", 0], [45, "HolyPlace", 0], [301, "Shrine", 0], [1215, "PrisonKitchenVO", 0], [76, "Foyer", 0], [11, "PriestTalkTrigger", 0], [43, "GoingUp", 0], [274, "Entrance", 0], [44, "Fancy", 0]]
        miss4 = [[797, "BurrickTunnels", 0]]
        miss5 = [[819, "Yard (NW)", 0], [821, "Yard (NE)", 1], [836, "L2 (NW)", 2], [1848, "TopGard3", 2], [837, "L2 (SW)", 3], [1849, "TopGard4", 3], [838, "L2 (NE)", 4], [1846, "TopGardTrig", 4], [839, "L2 (SE)", 5], [1765, "ServantTrig", 5], [1847, "TopGardTrig2", 5], [1676, "WorkTrig2", 5], [831, "L1 (NW)", 6], [1855, "JoeTrigger1", 6], [1677, "ServTrigger", 6], [1844, "GardenTrigger", 6], [1683, "TrophyTrig2", 6], [1856, "JoeTrigger2", 6], [832, "L1 (SW)", 7], [1681, "TrophyTrigger", 7], [1760, "FrontHallConvTrig", 7], [1845, "GardTrig2", 7], [1678, "ServTrigger2", 7], [225, "Garden", 8], [833, "L1 (NE)", 9], [1843, "L1SETrig", 9], [834, "L1 (SE)", 10], [1675, "TrigWorkConv", 11], [820, "Yard (SW)", 12], [828, "Front Gate", 13], [495, "FrontTrig", 13], [822, "Yard (SE)", 14], [228, "Basement", 15], [324, "Burrick Pit", 15], [327, "Counting Room", 15], [1857, "JoeTrigger3", 15], [1854, "ObserveRamirez", 15]]
        miss6 = [[373, "SecondFloor", 0], [910, "TrapRoom1", 0], [336, "FirstFloor", 1], [1186, "FrontRooms", 2], [1168, "InsideFrontDoor", 2], [375, "ThirdFloor", 3], [172, "TunnelNearConv", 3], [529, "SwordRoom", 4], [933, "AlcoveDoorTrigger", 4], [230, "HallsNearAlcove", 5]]
        miss7 = [[334, "CathedralArea", 0], [1175, "Cath_Grounds_Entrance", 1]]
        miss9 = [[1133, "UpperCity", 0], [1183, "Caverns", 1], [68, "Library L05", 1], [65, "Library L04", 2], [73, "Library L10", 3], [76, "Library L13", 4], [1166, "Library", 5], [62, "Library L01", 5], [63, "Library L02", 5], [80, "Library L17", 5], [87, "Library L19", 5], [72, "Library L09", 5], [86, "Library L18", 5], [75, "Library L12", 5], [74, "Library L11", 5], [79, "Library L16", 5], [78, "Library L15", 5], [77, "Library L14", 5], [71, "Library L08", 6], [70, "Library L07", 7], [69, "Library L06", 8], [64, "Library L03", 9]]
        miss10 = [[605, "Crypts", 0]]
        miss11 = [[266, "Tunnels", 0]]
        miss12 = [[274, "Lair", 0], [799, "Lair-EAX=Hallway", 0], [989, "Lair-EAX=Tunnel", 0], [805, "Lair-EAX=Space", 0], [983, "Lair-EAX=Room", 0], [1002, "CueRoom", 0]]
        miss13 = [[914, "Graveyard", 0], [1023, "WestStreets", 1], [1218, "NearBody", 2]]
        miss14 = [[750, "Stairway", 0], [758, "IceSlides", 1], [617, "BottomOfSlope", 1], [819, "The Maw of ", 2], [759, "TreeLand", 3], [574, "ByTheTree", 3], [1015, "RitualPit", 4], [225, "StartRitual", 4], [622, "ByBadPortal", 4], [619, "ByBridge", 4]]
        miss15 = [[1895, "R1stFlr", 0], [704, "DonalFirstFlr", 1], [1896, "R2ndFloor", 2], [1894, "RBasement", 3], [705, "DonalSecondFlr", 4], [703, "DonalBasement", 5], [1851, "TrigSutter", 5]]
        miss16 = [[1809, "NW grounds", 0], [234, "North grounds", 1], [225, "Great Hall", 2], [235, "NE grounds", 3], [1553, "1st floor", 4], [1569, "LibraryVO", 4], [1637, "West Wall", 5], [1636, "East Wall", 5], [534, "SW grounds", 6], [535, "SE grounds", 7], [1173, "Water Trig", 7], [203, "South Wall", 7]]
        miss17 = [[914, "CavernsOutside", 0], [915, "GiryCavern", 1], [1009, "GiryHome", 1], [917, "CraymanCavern", 2], [918, "TalismanCavern", 3], [919, "HermitCavern", 4], [920, "Sewer", 4], [1619, "HermitVoiceOver", 4], [418, "HermitConversation", 4], [1011, "HermitHome", 4]]
        //@@END HERE
    }

    player = 0

    // ---- utilities -----------------------------------------------------------

    function IsFanMission()
    {
        try { local s = string(); Version.GetCurrentFM(s); return s.tostring() != ""; } catch (e) { ::TPMapFrag.Quiet(e, __WHERE__); }
        return false;
    }
    // This mission's fragment (null in a fan mission: its missN files aren't the original missions).
    function Frag()
    {
        local k = MissionKey();
        return ((k in FRAGMENTS) && !IsFanMission()) ? FRAGMENTS[k] : null;
    }
    function BookName() { return "tpmf" + MissionKey().slice(4); }     // books/english/tpmfN.str
    function HasScrap(container)
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        foreach (o in Contents(container)) if (Object.InheritsFrom(o, a)) return true;
        return false;
    }

    // ---- the archetype: this mission's name, text and price (every load: saves restore archetypes)
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        local f = Frag();
        if (f == null) return true;
        Property.SetSimple(a, "GameName", "@tp: \"Map Fragment: " + f.title + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + f.desc + " Adds a page to your map.  Cost: " + PRICE + "\"");
        Property.SetSimple(a, "SalePrice", PRICE);
        try { Property.SetSimple(a, "Book", BookName()); } catch (e) { Log("ERROR setting Book: " + e); }
        return true;
    }

    // ---- unlocking the page --------------------------------------------------
    function Unlock(why)
    {
        local f = Frag();
        if (f == null) return;
        if (Q(QV_DONE) != 1) {
            SetMission(QV_DONE, 1);
            DarkUI.TextMessage("Map fragment added to your map: " + f.title + ".", 0, 6000);
            Log("unlocked (" + why + ") " + MissionKey());
        }
        Quest.Set("map_min_page", 0, eQuestDataType.kQuestDataMission);
        PointRooms();
    }

    // The map reads a room's Automap (page, location) each time it opens: point the rooms our
    // page draws at their region on page 0. Again on every load (saves restore room properties).
    function PointRooms()
    {
        local k = MissionKey();
        if (!(k in HERE)) return;
        local n = 0;
        foreach (e in HERE[k]) {
            local name = Object.GetName(e[0]);
            if (name.tolower().find(e[1].tolower()) != 0) {
                Log("ERROR: room object " + e[0] + " is '" + name + "', expected '" + e[1] + "' - skipped");
                continue;
            }
            Property.Set(e[0], "Automap", "Page", 0);
            Property.Set(e[0], "Automap", "Location", e[2]);
            n++;
        }
        Dbg("rooms pointed at page 0: " + n);
    }

    // ---- shop ----------------------------------------------------------------
    function StockShop()
    {
        if (!ENABLED || !SHOP || Frag() == null) return;
        if (Q(QV_STOCKED) == 1) return;
        local store = FindStore();
        if (store == 0) return;                    // no shop before this mission
        SetMission(QV_STOCKED, 1);
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_MapScrap_Shop");
        PutIn(o, store);
        Log("Shop stocked: map fragment for " + MissionKey() + " @ " + PRICE + "g");
    }

    // ---- the scrap in the level ------------------------------------------------
    function PlaceScrap()
    {
        if (Q(QV_PLACED) == 1) return;
        SetMission(QV_PLACED, 1);
        local f = Frag();
        if (!ENABLED || !FOUND || f == null) return;
        if (Q(QV_DONE) == 1 || (player > 0 && HasScrap(player))) { Log("bought - no scrap placed"); return; }
        // spot: x, y, z, heading[, "floor"]. A table top is given exactly (the engine's ray test
        // only sees the level, not furniture); "floor" = drop straight down onto the floor below z.
        local s = f.spot, top = vector(s[0], s[1], s[2] + 1.0), hit = vector();
        local inside = false;
        try { inside = Engine.PortalRaycast(top, vector(s[0], s[1], s[2] - 30.0), hit); } catch (e) { ::TPMapFrag.Quiet(e, __WHERE__); }
        if (!inside) { Log("ERROR: scrap spot " + s[0] + ", " + s[1] + ", " + s[2] + " is outside the level - not placed"); return; }
        local z = (s.len() > 4 && s[4] == "floor") ? hit.z : s[2];
        local o = Object.BeginCreate(Object.Named(ARCH));
        Object.SetName(o, "TP_MapScrap_Level");
        Object.Teleport(o, vector(s[0], s[1], z + 0.15), vector(0, 0, s[3]));
        Object.EndCreate(o);
        // hold it where it was put (lying on a table it would otherwise slide or drop through);
        // picking it up still works
        try { Physics.ControlCurrentPosition(o); Physics.ControlCurrentRotation(o); } catch (e) { Dbg("pin failed: " + e); }
        ::TPNet.HostPickup(o);   // co-op: a network pickup on the host's copy too, before the client joins
        Log("scrap placed at " + s[0] + ", " + s[1] + ", " + z);
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPMapFrag.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPMapFrag.TAG + "]", ::TPConfig.Root(), "tp_mapfragments.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPMapFrag.TAG + "]", ::TPMapFrag, ::TPMapFrag.SETTINGS, cfg.settings);
}


// The scrap itself (also the shop item): reaching Garrett's inventory adds the page.
class TPMapScrap extends SqRootScript
{
    function OnBeginScript() { try { ::TPMapFrag.EnsureArchetype(); } catch (e) { ::TPMapFrag.Quiet(e, __WHERE__); } }
    // Only a real arrival counts, not the "may it be taken?" queries or a removal. In the shop
    // before the mission nothing is unlocked (it could still be sold back): the controller's
    // first pass when play starts looks at what Garrett really carries.
    function OnContained()
    {
        try {
            local m = message(), T = ::TPMapFrag;
            try { if (m.event != eContainsEvent.kContainAdd && m.event != eContainsEvent.kContainCombine) return; } catch (e) { T.Quiet(e, __WHERE__); }
            if (T.Q(T.QV_PLACED) != 1) return;
            if (m.container > 0 && Object.InheritsFrom(m.container, Object.Named("Garrett")))
                T.Unlock("in inventory");
        } catch (e) { ::TPMapFrag.Log("ERROR: " + e); }
    }
}


// On the player (tp_mapfragments.dml, metaproperty TP_MapFragMP).
class TPMapFragCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPMapFrag.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPMapFrag.player = self;
            if (!::TPMapFrag.EnsureArchetype()) ::TPMapFrag.Log("ERROR: archetype " + ::TPMapFrag.ARCH + " missing - is tp_mapfragments.dml loaded?");
            if (::TPMapFrag.ENABLED) ::TPMapFrag.StockShop();
        } catch (e) { ::TPMapFrag.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        ::TPMapFrag.player = self;
        SetOneShotTimer("TPMapFragStart", 0.5);
    }
    function OnTimer()
    {
        if (message().name != "TPMapFragStart") return;
        try {
            local T = ::TPMapFrag;
            if (!T.ENABLED || T.Frag() == null) return;
            local has = T.HasScrap(self);
            // first pass of the mission: the page is owned only if the scrap is really carried
            // (bought, then sold back in the shop: not owned)
            if (T.Q(T.QV_PLACED) != 1 && !has && Quest.Exists(T.QV_DONE)) T.QDel(T.QV_DONE);
            if (has) T.Unlock("carried at start");                   // bought in the shop
            if (T.Q(T.QV_DONE) == 1) T.Unlock("owned");               // map page + rooms, every load
            T.PlaceScrap();
        } catch (e) { ::TPMapFrag.Log("ERROR: " + e); }
    }
}

try { ::TPMapFrag.EnsureArchetype(); } catch (e) { ::TPMapFrag.Quiet(e, __WHERE__); }
::TPMapFrag.Log("Map Fragments v" + ::TPMapFrag.VERSION + " loaded");
if (!::TPMapFrag.ENABLED) ::TPMapFrag.Log("switched off in the settings file");
