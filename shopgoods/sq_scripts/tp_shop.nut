// ============================================================================
//  Shop Goods  v1.0.0
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  The game's own shop goods (arrows, potions, bombs and mines) get the same
//  settings as Taffer's Tools: price, stock, the first mission whose shop sells
//  each, name and description, the Black Market's offer, or switched off.
//  Anything not set stays as in the original game, each mission's shop with
//  its own stock.
//
//  The Black Market (same pack) calls StockShop() before it rolls its offers,
//  so it always sees the shop as this part leaves it. Weapon Wheel+ shows the
//  names and descriptions set here (::TPItemNames).
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPShop <- {

    VERSION = "1.0.0"
    TAG     = "ShopGoods"   // log prefix
    ENABLED = true          // false: the goods are as in the original game (the Black Market still offers them)

    // ---- settings file (config/tp_shop.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled = ["ENABLED", "bool"]
        items   = ["CFG_ITEMS", "table"]
        debug   = ["DEBUG", "bool"]
    }
    DEBUG = false

    // Per item in "items", by the game's name for it.
    ITEM_SETTINGS = {
        enabled     = ["enabled", "bool"]
        price       = ["price", "int", 0, 100000]
        shopFrom    = ["shopFrom", "mission"]
        shopStack   = ["shopStack", "int", 0, 99]
        name        = ["name", "text"]
        description = ["desc", "text"]
        blackMarket = ["bm", "table"]
    }

    // The game's own goods: their name and description in the string tables (objnames /
    // objdescs), price, the stock a shop gets when it doesn't sell one in the original game
    // (shopFrom without shopStack), the Black Market's offer (tier 0 = never offered), and the
    // English text for when the string tables can't be read.
    GOODS = {
        Broadhead     = { nameKey = "Name_broadhead",     descKey = "use_broadhead",  price = 25,  stack = 20, tier = 0, smin = 5, smax = 10, name = "Broadhead Arrow",  desc = "This is a sharp arrow." }
        Water         = { nameKey = "Name_water",         descKey = "use_water",      price = 50,  stack = 10, tier = 1, smin = 2, smax = 4,  name = "Water Arrow",      desc = "The water arrow does not do any damage, but it douses torches and other burning objects." }
        EarthArrow    = { nameKey = "Name_EarthArrow",    descKey = "use_moss",       price = 125, stack = 5,  tier = 1, smin = 1, smax = 2,  name = "Moss Arrow",       desc = "This arrow sends out a cloud of moss upon impact, which settles into a soft and silent carpet." }
        AirPotion     = { nameKey = "Name_AirPotion",     descKey = "use_breath",     price = 125, stack = 2,  tier = 1, smin = 1, smax = 1,  name = "Breath Potion",    desc = "This potion will provide you an extra few seconds of air when swimming underwater." }
        Noise         = { nameKey = "Name_noise",         descKey = "use_noisemaker", price = 250, stack = 5,  tier = 1, smin = 1, smax = 2,  name = "Noisemaker Arrow", desc = "The mechanism in this arrow produces a strange noise upon impact, useful as a distraction." }
        HealingPotion = { nameKey = "Name_HealingPotion", descKey = "use_healing",    price = 250, stack = 2,  tier = 1, smin = 1, smax = 1,  name = "Healing Potion",   desc = "This potion restores lost health." }
        RopeArrow     = { nameKey = "Name_RopeArrow",     descKey = "use_rope",       price = 200, stack = 5,  tier = 1, smin = 1, smax = 2,  name = "Rope Arrow",       desc = "This arrow will stick into wooden surfaces and deploy a hanging rope." }
        Flashbomb     = { nameKey = "Name_Flashbomb",     descKey = "use_flash",      price = 200, stack = 3,  tier = 2, smin = 1, smax = 2,  name = "Flash Bomb",       desc = "This grenade will produce a bright flash of light, blinding enemies who are looking at it - or the unwary thief." }
        HolyH2O       = { nameKey = "Name_HolyH2O",       descKey = "use_holywater",  price = 200, stack = 2,  tier = 2, smin = 1, smax = 1,  name = "Holy Water",       desc = "This vial of Hammer-sanctified liquid is potent protection against the undead when used on your water arrows." }
        FireArr       = { nameKey = "Name_firearr",       descKey = "use_fire",       price = 300, stack = 4,  tier = 2, smin = 1, smax = 2,  name = "Fire Arrow",       desc = "This arrow will explode on impact, damaging its target and setting burnables such as torches on fire. It does not arc in flight, so aim on the top of the bow sight." }
        Mine          = { nameKey = "Name_Mine",          descKey = "use_mine",       price = 350, stack = 3,  tier = 2, smin = 1, smax = 1,  name = "Mine",             desc = "This grenade will produce a fiery explosion when touched." }
        GasArrow      = { nameKey = "Name_GasArrow",      descKey = "use_gasarrow",   price = 500, stack = 2,  tier = 3, smin = 1, smax = 1,  name = "Gas Arrow",        desc = "This arrow explodes on impact into a cloud of knockout gas, putting most living creatures inside its area to sleep. It does not arc in flight, so aim on the top of the bow sight." }
        SpeedPotion   = { nameKey = "Name_SpeedPotion",   descKey = "use_speed",      price = 500, stack = 1,  tier = 3, smin = 1, smax = 1,  name = "Speed Potion",     desc = "This potion will greatly increase your speed for a little while." }
        GasMine       = { nameKey = "Name_GasMine",       descKey = "use_gasmine",    price = 650, stack = 1,  tier = 3, smin = 1, smax = 1,  name = "Gas Mine",         desc = "This grenade will explode when touched into a cloud of knockout gas, putting most living creatures inside its area to sleep." }
    }

    QV_STOCKED = "tp_shop_stocked"   // mission: the shop's goods are set

    items = {}      // item -> its checked settings (made from CFG_ITEMS on load)

    // ---- Settings of one item ----------------------------------------------------------------
    function Item(a) { return (ENABLED && (a in items)) ? items[a] : {}; }
    // Taken out of the shops, the Black Market and the finds.
    function Off(a)
    {
        foreach (k, g in GOODS) if (k.tolower() == a.tolower()) { local c = Item(k); return ("enabled" in c) && !c.enabled; }
        return false;
    }
    function Price(a) { local c = Item(a); return ("price" in c) ? c.price : GOODS[a].price; }

    // The game's own text from its string tables (fallback: the English text kept here).
    function GameText(table, key, fallback)
    {
        try {
            local s = Data.GetString(table, key, "");
            if (typeof s == "string" && s != "" && s != key) return s;
        } catch (e) {}
        return fallback;
    }
    function Name(a)
    {
        local c = Item(a);
        return ("name" in c) ? c.name : GameText("objnames", GOODS[a].nameKey, GOODS[a].name);
    }
    // The description without its "Cost: N" (the game's own end with one)
    function Desc(a)
    {
        local c = Item(a);
        if ("desc" in c) return c.desc;
        local d = GameText("objdescs", GOODS[a].descKey, GOODS[a].desc), k = d.find("Cost:");
        return strip((k != null) ? d.slice(0, k) : d);
    }

    // ---- The archetypes: every load (a saved game restores them as they were when saved) ------
    // Unchanged ones get the game's own values back, so a setting taken out undoes itself.
    function ApplyArchetypes()
    {
        foreach (a, g in GOODS) {
            local o = Object.Named(a);
            if (o == 0) { Dbg("no archetype " + a); continue; }
            local c = Item(a), price = Price(a);
            try {
                Property.SetSimple(o, "SalePrice", price);
                Property.SetSimple(o, "GameName", ("name" in c) ? "@tp: \"" + Quote(c.name) + "\"" : g.nameKey);
                if (("desc" in c) || price != g.price)
                    Property.SetSimple(o, "GameDesc", "@tp: \"" + Quote(Desc(a)) + "  Cost: " + price + "\"");
                else
                    Property.SetSimple(o, "GameDesc", g.descKey);
            } catch (e) { Log("ERROR setting up " + a + ": " + e); }
        }
    }

    // ---- The other mods' lists: the Black Market's offers, Weapon Wheel+'s names --------------
    // warn: report bad blackMarket settings (once, at load; not again from the constructor)
    function Register(warn = false)
    {
        local rt = getroottable();
        foreach (r in ["TPMarketRegistry", "TPItemNames"]) if (!(r in rt)) rt[r] <- {};
        foreach (a, g in GOODS) {
            if (a in ::TPMarketRegistry) delete ::TPMarketRegistry[a];
            local k = a.tolower();
            if (k in ::TPItemNames) delete ::TPItemNames[k];
            local c = Item(a);
            local n = {};
            if ("name" in c) n.name <- c.name;
            if ("desc" in c) n.desc <- c.desc;
            if (n.len() > 0) ::TPItemNames[k] <- n;
            if (Off(a)) continue;
            local m = { tier = g.tier, smin = g.smin, smax = g.smax };
            if ((a in items) && ("bm" in items[a])) Market(a, items[a].bm, m, warn);   // (the offer is set even with the part off)
            if (m.tier <= 0) continue;
            ::TPMarketRegistry[a] <- { arch = a, tier = m.tier, smin = m.smin, smax = m.smax, price = Price(a),
                                       name = Name(a), desc = Desc(a) };
        }
    }
    // "blackMarket": { "tier": 1, "min": 1, "max": 2 } (tier 0 = never offered)
    function Market(a, c, m, warn)
    {
        local tag = "[" + TAG + "] settings: " + a + " blackMarket";
        foreach (k, lo in { tier = 0, smin = 1, smax = 1 }) {
            local key = (k == "tier") ? k : k.slice(1);
            if (!(key in c)) continue;
            local v = c[key];
            if (typeof v != "integer" && typeof v != "float") { if (warn) print(tag + " \"" + key + "\" needs a whole number - ignored"); continue; }
            v = v.tointeger();
            if (v < lo) { if (warn) print(tag + " \"" + key + "\" " + v + " is below " + lo + " - ignored"); continue; }
            m[k] = v;
        }
        if (warn) foreach (key, _ in c) if (key != "tier" && key != "min" && key != "max" && key.len() > 0 && key[0] != '_')
            print(tag + ": unknown setting \"" + key + "\" - ignored");
        if (m.smax < m.smin) m.smax = m.smin;
    }

    // ---- The shop ------------------------------------------------------------------------------
    function Count(o) { return Property.Possessed(o, "StackCount") ? Property.Get(o, "StackCount") : 1; }

    // How many of an item this mission's shop sells: -1 = as the mission has it.
    function Wanted(a, pos, has)
    {
        local c = Item(a);
        if (Off(a)) return 0;
        if ("shopFrom" in c) {
            if (pos < c.shopFrom) return 0;
            if ("shopStack" in c) return c.shopStack;
            return has ? -1 : GOODS[a].stack;
        }
        return (("shopStack" in c) && has) ? c.shopStack : -1;
    }

    // Everything before the shop opens: the archetypes (a saved game may have restored them), the
    // lists (the string tables can be read by now) and the shop. Called by this part's script and
    // by the Black Market's (which must see the shop, prices and names as they will be), whichever
    // runs first.
    function Prepare()
    {
        ApplyArchetypes();
        Register();
        StockShop();
    }

    // Once per mission.
    function StockShop()
    {
        if (Q(QV_STOCKED) == 1) return;                // done already (or a save load)
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (!ENABLED) return;
        local pos = MissionPos(), rows = {};
        foreach (o in Contents(store)) {
            local an = Object.GetName(Object.Archetype(o));
            if (!(an in GOODS)) continue;
            if (!(an in rows)) rows[an] <- [];
            rows[an].append(o);
        }
        foreach (a, g in GOODS) {
            local have = (a in rows) ? rows[a] : [];
            local want = Wanted(a, pos, have.len() > 0);
            if (want < 0) continue;
            local now = 0;
            foreach (o in have) now += Count(o);
            if (now == want) continue;
            try { SetStock(a, store, have, want); Log("Shop: " + a + " " + now + " -> " + want); }
            catch (e) { Log("ERROR stocking " + a + ": " + e); }
        }
    }

    // The shop shows one row per kind of item, so the mission's own (sometimes several) become one.
    // All of these goods stack (the missions' own shops give each row a StackCount, arrows too).
    function SetStock(a, store, have, want)
    {
        local keep = (want > 0 && have.len() > 0) ? have[0] : 0;
        foreach (o in have) {
            if (o == keep) continue;
            Container.Remove(o, store);                // out of the container first (as the start point needs)
            Object.Destroy(o);
        }
        if (want <= 0) return;
        if (keep == 0) {
            keep = Object.Create(Object.Named(a));
            PutIn(keep, store);
        }
        Property.SetSimple(keep, "StackCount", want);
    }
};

//@include tp_config.nut
//@include tp_common.nut
::TPShop.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[ShopGoods]", ::TPConfig.Root(), "tp_shop.json");
    if ("settings" in cfg) ::TPConfig.Apply("[ShopGoods]", ::TPShop, ::TPShop.SETTINGS, cfg.settings);
    local T = ::TPShop;
    // Names are the same in any case. The settings files are merged name by name as written, so
    // "ropearrow" in a player's file sits beside the mod's own "RopeArrow": names spelled as the
    // game spells them are read first, any other spelling after, so the player's wins.
    if ("CFG_ITEMS" in T) foreach (exact in [true, false]) foreach (k, c in T.CFG_ITEMS) {   // bad entries are reported and skipped
        if (k.len() > 0 && k[0] == '_') continue;
        local a = null;
        foreach (g, _ in T.GOODS) if (g.tolower() == k.tolower()) a = g;
        if (a == null) {
            if (exact) print("[ShopGoods] settings: items \"" + k + "\" isn't one of the game's shop goods"
                  + (k.tolower().find("tp_") == 0 ? " (Taffer's Tools items have their own settings files)" : "") + " - ignored");
            continue;
        }
        if ((a == k) != exact) continue;
        if (typeof c != "table") { print("[ShopGoods] settings: items \"" + k + "\" needs { \"price\": 30 } or the like - ignored"); continue; }
        if (!(a in T.items)) T.items[a] <- {};
        ::TPConfig.Apply("[ShopGoods] items \"" + k + "\"", T.items[a], T.ITEM_SETTINGS, c);
    }
    T.Register(true);
    try { T.ApplyArchetypes(); } catch (e) {}
}

// On the player (set by tp_shop.dml via metaproperty TP_ShopMP).
class TPShopCtl extends SqRootScript
{
    constructor()
    {
        // Runs after the mission (or saved game) loads, before the shop opens.
        try { ::TPShop.Prepare(); } catch (e) { ::TPShop.Log("ERROR: " + e); }
    }
}

::TPShop.Log("Shop Goods v" + ::TPShop.VERSION + " loaded");
if (!::TPShop.ENABLED) ::TPShop.Log("switched off in the settings file: the game's own prices, stock and names");
