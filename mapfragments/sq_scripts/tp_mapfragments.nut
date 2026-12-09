// ============================================================================
//  Map Fragments  v1.0.1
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

    VERSION = "1.0.1"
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
                  desc = "A grave robber's sketch of the burrick tunnels under the Halls of Echoing Repose." }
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
                  desc = "A few sketches of places in the Maw, from someone who came back." }
        miss15 = { title = "Reuben's and Donal's", spot = [9.6, 8.6, -8.03, 0],
                  desc = "The insides of Reuben's and Donal's houses, as far as anyone in the Guild has seen them." }
        miss16 = { title = "The Gardens and the Water Tower", spot = [84.8, 0.6, -46.97, 90],
                  desc = "The gardens between the towers, and the Water Tower that the other maps leave out." }
        miss17 = { title = "The Caves", spot = [47.1, -46.2, -5.75, 0],
                  desc = "The caves between the Opera House and Giry's home." }
    }

    player = 0
    configured = false

    // ---- utilities -----------------------------------------------------------

    function Key()
    {
        try {
            local s = string(); Version.GetMap(s);
            local m = s.tostring().tolower();
            local i = m.find("miss");
            if (i == null) return "";
            local j = i + 4, d = "";
            while (j < m.len() && m[j] >= '0' && m[j] <= '9') { d += m[j].tochar(); j++; }
            return d.len() ? "miss" + d.tointeger() : "";
        } catch (e) { return ""; }
    }
    function Frag() { local k = Key(); return (k in FRAGMENTS) ? FRAGMENTS[k] : null; }
    function BookName() { local k = Key(); return "tpmf" + k.slice(4); }     // books/english/tpmfN.str

    function Contents(container)
    {
        local out = [];
        if (container == 0) return out;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), container, 0)) out.append(sLink(l).dest);
        return out;
    }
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
            DarkUI.TextMessage("Map fragment: " + f.title + " - added to your map.", 0, 6000);
            Log("unlocked (" + why + ") " + Key());
        }
        Quest.Set("map_min_page", 0, eQuestDataType.kQuestDataMission);
    }

    // ---- shop ----------------------------------------------------------------
    function StockShop()
    {
        if (!ENABLED || !SHOP || Frag() == null) return;
        if (Q(QV_STOCKED) == 1 || Object.Named("TP_MapScrap_Shop") > 0) return;
        local store = FindStore();
        if (store == 0) return;                    // no shop before this mission
        SetMission(QV_STOCKED, 1);
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_MapScrap_Shop");
        PutIn(o, store);
        Log("shop stocked: map fragment for " + Key() + " @ " + PRICE + "g");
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
        try { inside = Engine.PortalRaycast(top, vector(s[0], s[1], s[2] - 30.0), hit); } catch (e) {}
        if (!inside) { Log("WARNING: scrap spot " + s[0] + ", " + s[1] + ", " + s[2] + " is outside the level - not placed"); return; }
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
    local cfg = ::TPConfig.Load("[MapFragments]", ::TPConfig.Root(), "tp_mapfragments.json");
    if ("settings" in cfg) ::TPConfig.Apply("[MapFragments]", ::TPMapFrag, ::TPMapFrag.SETTINGS, cfg.settings);
}


// The scrap itself (also the shop item): reaching Garrett's inventory adds the page.
class TPMapScrap extends SqRootScript
{
    function OnBeginScript() { try { ::TPMapFrag.EnsureArchetype(); } catch (e) {} }
    function OnContained()
    {
        try {
            local m = message();
            if (m.container > 0 && Object.InheritsFrom(m.container, Object.Named("Garrett")))
                ::TPMapFrag.Unlock("in inventory");
        } catch (e) { ::TPMapFrag.Log("ERROR: " + e); }
    }
}


// On the player (tp_mapfragments.dml, metaproperty TP_MapFragMP).
class TPMapFragCtl extends SqRootScript
{
    constructor()
    {
        try {
            ::TPMapFrag.player = self;
            if (!::TPMapFrag.EnsureArchetype()) ::TPMapFrag.Log("ERROR: archetype " + ::TPMapFrag.ARCH + " missing - is tp_mapfragments.dml loaded?");
            if (::TPMapFrag.ENABLED) ::TPMapFrag.StockShop();
        } catch (e) { ::TPMapFrag.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPMapFrag.player = self;
        SetOneShotTimer("TPMapFragStart", 0.5);
    }
    function OnTimer()
    {
        if (message().name != "TPMapFragStart") return;
        try {
            local T = ::TPMapFrag;
            if (!T.ENABLED || T.Frag() == null) return;
            if (T.HasScrap(self)) T.Unlock("carried at start");      // bought in the shop
            if (T.Q(T.QV_DONE) == 1) Quest.Set("map_min_page", 0, eQuestDataType.kQuestDataMission);
            T.PlaceScrap();
        } catch (e) { ::TPMapFrag.Log("ERROR: " + e); }
    }
}

try { ::TPMapFrag.EnsureArchetype(); } catch (e) {}
::TPMapFrag.Log("Map Fragments v" + ::TPMapFrag.VERSION + " loaded");
if (!::TPMapFrag.ENABLED) ::TPMapFrag.Log("switched off in the settings file");
