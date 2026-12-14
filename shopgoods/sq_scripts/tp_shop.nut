// ============================================================================
//  Shop Goods  v1.2.0
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  The game's own shop goods (arrows, potions, bombs and mines) get the same
//  settings as Taffer's Tools: price, stock, the first mission whose shop sells
//  each, name and description, the Black Market's offer, or switched off.
//  Anything not set stays as in the original game, each mission's shop with
//  its own stock.
//
//  Some also get settings for what they do (fire arrow and mine damage, the
//  gas cloud's reach, heal amount, rope length, the potions...). The game's own
//  data is changed only while such a setting differs from the game's value,
//  and put back on the next load when it doesn't.
//
//  The Black Market (same pack) calls StockShop() before it rolls its offers,
//  so it always sees the shop as this part leaves it. Weapon Wheel+ shows the
//  names and descriptions set here (::TPItemNames).
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPShop <- {

    VERSION = "1.2.0"
    TAG     = "ShopGoods"   // log prefix
    ENABLED = true          // false: the goods are as in the original game (the Black Market still offers them)

    // ---- settings file (config/tp_shop.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled  = ["ENABLED", "bool"]
        allItems = ["CFG_ALL", "table"]
        items    = ["CFG_ITEMS", "table"]
        debug    = ["DEBUG", "bool"]
    }
    DEBUG = false

    // "allItems": settings for every item at once (an item's own win).
    ALL_SETTINGS = {
        enabled    = ["enabled", "bool"]
        shopFrom   = ["shopFrom", "mission"]
        shopStack  = ["shopStack", "int", 0, 99]
        priceScale = ["scale", "int", 1, 1000]
    }

    // Per item in "items", by the game's name for it.
    ITEM_SETTINGS = {
        enabled     = ["enabled", "bool"]
        price       = ["price", "int", 0, 100000]
        shopFrom    = ["shopFrom", "mission"]
        shopStack   = ["shopStack", "int", 0, 99]
        name        = ["name", "text"]
        description = ["desc", "text"]
        priceScale  = ["scale", "int", 1, 1000]
        blackMarket = ["bm", "table"]
        // what the item does (only the items in BEHAVIOUR take each one)
        damage       = ["damage", "int", 0, 1000]
        undeadDamage = ["undead", "int", 0, 1000]
        heal         = ["heal", "num", 0, 100]
        gasRadius    = ["gas", "num", 0.5, 60]
        triggerSize  = ["trigger", "num", 0.5, 50]
        ropeLength   = ["rope", "num", 1, 500]
        speed        = ["speed", "num", 0.1, 10]
        seconds      = ["secs", "num", 0.5, 3600]
        air          = ["air", "int", 0, 100]
    }

    // Which item takes which of those, and the game's own value of each (= no change).
    BEHAVIOUR = {
        FireArr       = { damage = 100 }
        Mine          = { damage = 100, triggerSize = 4.5 }
        GasArrow      = { gasRadius = 6.5 }
        GasMine       = { gasRadius = 6.5, triggerSize = 4.5 }
        Flashbomb     = { undeadDamage = 100 }
        HealingPotion = { heal = 4.0 }
        RopeArrow     = { ropeLength = 30.0 }
        SpeedPotion   = { speed = 1.75, seconds = 8.6 }
        HolyH2O       = { seconds = 30.0 }
        AirPotion     = { air = 100 }
    }
    // setting name -> its field in an item's checked settings
    FIELD = { damage = "damage", undeadDamage = "undead", heal = "heal", gasRadius = "gas", triggerSize = "trigger",
              ropeLength = "rope", speed = "speed", seconds = "secs", air = "air" }

    // The game's own stimulus strengths the damage and heal settings scale (link "Intensity"):
    // archetype, stimulus, values. An archetype with two sources of one stimulus has both scaled
    // by the same factor, so sorting them by strength tells which is which.
    SOURCES = {
        FireArr       = [["FireArrowExplosion", "FireStim", [3.0, 12.0]], ["firearr", "FireStim", [0.5]]]
        Mine          = [["LandMineExplosion", "FireStim", [6.0, 20.0]]]
        Flashbomb     = [["FlashSource", "LightBright", [800.0]]]
        HealingPotion = [["HealingPotion", "RestoreStim", [1.0]]]
    }
    GAS_PUFF   = "GasArrPuff"                    // the game's gas cloud (KO gas 3 within 6.5 ft, once)
    GAS_CLOUDS = { GasArrow = "TP_GasArrowCloud", GasMine = "TP_GasMineCloud" }   // ours (tp_shop.dml)
    GAS_FROM   = { GasArrow = ["GasArrow"], GasMine = ["GasMine", "ActiveGasMine"] }   // their Corpse links
    GAS_KO     = 3.0
    GAS_SPREAD = 10.0                            // the game cloud's particle speed (ft/s): its size
    BOUNDS_HIGH = 6.0                            // MineBounds: 4.5 x 4.5 x 6 ft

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

    all   = {}      // the checked allItems settings
    items = {}      // item -> its checked settings (made from CFG_ITEMS on load)

    // ---- Settings of one item ----------------------------------------------------------------
    function Item(a)
    {
        if (!ENABLED) return {};
        local c = clone all;
        if (a in items) foreach (k, v in items[a]) c[k] <- v;
        return c;
    }
    // Taken out of the shops, the Black Market and the finds.
    function Off(a)
    {
        foreach (k, g in GOODS) if (k.tolower() == a.tolower()) { local c = Item(k); return ("enabled" in c) && !c.enabled; }
        return false;
    }
    // The price, then priceScale (percent, rounded; never under 1)
    function Price(a)
    {
        local c = Item(a), p = ("price" in c) ? c.price : GOODS[a].price;
        if ("scale" in c) { p = (p * c.scale + 50) / 100; if (p < 1) p = 1; }
        return p;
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
        return StripCost(GameText("objdescs", GOODS[a].descKey, GOODS[a].desc));
    }

    // ---- What the items do --------------------------------------------------------------------
    // An item's behaviour setting, or the game's own value.
    function B(a, key)
    {
        local c = Item(a), f = FIELD[key];
        return (f in c) ? c[f] : BEHAVIOUR[a][key];
    }
    function Differs(a, key) { return fabs(B(a, key).tofloat() - BEHAVIOUR[a][key].tofloat()) > 0.0001; }

    // Stimulus strengths: factor 1 puts the game's own back (only where they differ).
    function ScaleSources(arch, stim, vals, f)
    {
        local a = Object.Named(arch), st = Object.Named(stim);
        if (a == 0 || st == 0) { Dbg("no " + arch + " / " + stim); return; }
        local cur = [];
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("arSrcDesc"), a, 0))
            if (sLink(l).dest == st) cur.append([LinkTools.LinkGetData(l, "Intensity").tofloat(), l]);
        if (cur.len() != vals.len()) { Log(arch + ": expected " + vals.len() + " " + stim + " source(s), found " + cur.len() + " - left alone"); return; }
        cur.sort(@(x, y) x[0] <=> y[0]);
        local nat = clone vals;
        nat.sort(@(x, y) x <=> y);
        if (f < 0.0001) f = 0.0001;               // (never 0: the order must still tell the sources apart)
        foreach (i, c in cur) {
            local want = nat[i] * f;
            if (fabs(c[0] - want) < 0.00001) continue;
            LinkTools.LinkSetData(c[1], "Intensity", want);
            Dbg(arch + " " + stim + " " + c[0] + " -> " + want);
        }
    }

    // A native script swapped for ours (same behaviour, with the settings) only while a setting
    // differs; the game's own otherwise.
    function SetScript(arch, native, mine, use)
    {
        local a = Object.Named(arch);
        if (a == 0) return;
        local cur = "", want = use ? mine : native;
        try { cur = Property.Get(a, "Scripts", "Script 0"); } catch (e) {}
        if (cur == want) return;
        Property.Set(a, "Scripts", "Script 0", want);
        Log(arch + ": script " + cur + " -> " + want);
    }

    function ApplyBehaviour()
    {
        foreach (a, list in SOURCES) {
            local f = (a == "Flashbomb") ? B(a, "undeadDamage") / 100.0
                    : (a == "HealingPotion") ? B(a, "heal") / BEHAVIOUR[a].heal
                    : B(a, "damage") / 100.0;
            foreach (s in list) ScaleSources(s[0], s[1], s[2], f);
        }
        SetRope();
        foreach (a, cn in GAS_CLOUDS) SetGas(a, cn);
        SetBounds(BEHAVIOUR.Mine.triggerSize);     // the game's own; each mine sets its own as it arms
        SetScript("M-SpeedyPlayer", "SpeedyPlayer", "TPSpeedyPlayer", Differs("SpeedPotion", "speed") || Differs("SpeedPotion", "seconds"));
        SetScript("Garrett", "Sanctifier", "TPSanctifier", Differs("HolyH2O", "seconds"));
        SetScript("AirPotion", "AirPotion", "TPAirPotion", Differs("AirPotion", "air"));
    }

    // The rope arrow's rope length (on the rope's archetype; the game's 30 ft when not set).
    function SetRope()
    {
        local rope = Object.Named("RopeArrowRope");
        if (rope == 0) return;
        local want = B("RopeArrow", "ropeLength").tofloat(), now = -1.0;
        try { now = Property.Get(rope, "PhysRope", "Desired Length").tofloat(); } catch (e) {}
        if (fabs(now - want) > 0.001) { Property.Set(rope, "PhysRope", "Desired Length", want); Dbg("rope " + now + " -> " + want); }
    }

    // Gas: with a reach of its own, the item's corpse is our cloud (the game's look, scaled; our
    // script gives the KO gas), else the game's own cloud.
    function SetGas(a, cloudName)
    {
        local use = Differs(a, "gasRadius"), puff = Object.Named(GAS_PUFF), cloud = Object.Named(cloudName);
        if (puff == 0 || cloud == 0) { Dbg("no gas cloud archetypes"); return; }
        if (use) {
            foreach (p in ["CfgTweqEmit", "StTweqEmit", "PGLaunchInfo", "ParticleGroup"])
                try { if (Property.Possessed(puff, p)) Property.CopyFrom(cloud, p, puff); } catch (e) { Dbg("copy " + p + ": " + e); }
            local v = GAS_SPREAD * B(a, "gasRadius") / BEHAVIOUR[a].gasRadius;
            Property.Set(cloud, "PGLaunchInfo", "Velocity Min", vector(-v, -v, -v));
            Property.Set(cloud, "PGLaunchInfo", "Velocity Max", vector(v, v, v));
        }
        local want = use ? cloud : puff, kind = LinkTools.LinkKindNamed("Corpse");
        foreach (n in GAS_FROM[a]) {
            local o = Object.Named(n);
            if (o == 0) continue;
            foreach (l in Link.GetAll(kind, o, 0)) {
                local d = sLink(l).dest;
                if (d == want || (d != puff && d != cloud)) continue;
                Link.Destroy(l);
                Link.Create(kind, o, want);
                Log(n + ": gas cloud -> " + Object.GetName(want));
            }
        }
    }
    // The gas: every object within reach of the cloud's middle gets the game's KO gas, once (as
    // the game's cloud does: no line of sight needed). Their own reactions do the rest.
    function GasBurst(cloud)
    {
        local a = Object.InheritsFrom(cloud, Object.Named(GAS_CLOUDS.GasMine)) ? "GasMine" : "GasArrow";
        local r = B(a, "gasRadius").tofloat(), r2 = r * r, c = Object.Position(cloud), stim = Object.Named("KOGas"), n = 0;
        local cont = LinkTools.LinkKindNamed("Contains");
        for (local o = 1; o <= MAX_OBJ; o++) {
            if (o == cloud || !Object.Exists(o) || Link.AnyExist(cont, 0, o)) continue;
            local p = Object.Position(o), dx = p.x - c.x, dy = p.y - c.y, dz = p.z - c.z;
            if (dx * dx + dy * dy + dz * dz > r2) continue;
            ActReact.Stimulate(o, stim, GAS_KO, cloud);
            n++;
        }
        Dbg(a + " gas, " + r + " ft: " + n + " object(s)");
    }

    // Mines: the trigger box (MineBounds) is made just after the armed mine, so the armed mine's
    // script sets the box's size for its kind first.
    function SetBounds(size)
    {
        local mb = Object.Named("MineBounds");
        if (mb == 0) return;
        local want = vector(size.tofloat(), size.tofloat(), BOUNDS_HIGH), now = null;
        try { now = Property.Get(mb, "PhysDims", "Size"); } catch (e) {}
        if (now != null && fabs(now.x - want.x) < 0.001 && fabs(now.y - want.y) < 0.001 && fabs(now.z - want.z) < 0.001) return;
        Property.Set(mb, "PhysDims", "Size", want);
        Dbg("mine trigger box -> " + want.x + " ft");
    }

    // Holy water (the game's Sanctifier, with the time a setting): the first water arrow stack.
    function WaterStack(player)
    {
        local w = Object.Named("water");
        foreach (o in Contents(player)) if (Object.InheritsFrom(o, w)) return o;
        return 0;
    }
    function Holy(script, player, on)
    {
        local stack = WaterStack(player), mp = Object.Named("ArrowIsHoly");
        if (on) {
            if (stack == 0) return;
            if (!Object.HasMetaProperty(stack, mp)) Object.AddMetaProperty(stack, mp);
            Debug.Command("clear_weapon");
            script.SetOneShotTimer("RefreshWaterHUD", 0.05);
            return;
        }
        if (stack != 0) {
            if (Object.HasMetaProperty(stack, mp)) Object.RemoveMetaProperty(stack, mp);
            try { Property.Remove(stack, "GameName"); } catch (e) {}
        }
        local wpn = 0;
        try { wpn = DarkUI.InvWeapon(); } catch (e) {}
        if (wpn != 0 && Object.InheritsFrom(wpn, Object.Named("water"))) Debug.Command("clear_weapon");
    }

    // The potion's "use" sound, as the game's own potions play it.
    function UseSound(item, user)
    {
        try { Object.Teleport(item, Object.Position(user), vector(0, 0, 0)); } catch (e) {}
        try { Sound.PlayEnvSchema(item, "Event Activate", item, 0, (user == Object.Named("Player")) ? eEnvSoundLoc.kEnvSoundAmbient : eEnvSoundLoc.kEnvSoundOnObj); }
        catch (e) { try { Sound.PlayEnvSchema(item, "Event Activate", item); } catch (e2) {} }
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
        try { ApplyBehaviour(); } catch (e) { Log("ERROR (what the items do): " + e); }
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
            if ((a in items) && ("bm" in items[a]))   // (the offer is set even with the part off)
                MarketParse("[" + TAG + "] settings: " + a, items[a].bm, m, warn);
            if (m.tier <= 0) continue;
            ::TPMarketRegistry[a] <- { arch = a, tier = m.tier, smin = m.smin, smax = m.smax, price = Price(a),
                                       name = Name(a), desc = Desc(a) };
        }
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
    if ("CFG_ALL" in T) ::TPConfig.Apply("[ShopGoods] allItems", T.all, T.ALL_SETTINGS, T.CFG_ALL);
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
        local own = clone c;
        foreach (key, f in T.FIELD)
            if ((key in own) && !((a in T.BEHAVIOUR) && (key in T.BEHAVIOUR[a]))) {
                print("[ShopGoods] settings: items \"" + k + "\": \"" + key + "\" isn't a setting for " + a + " - ignored");
                delete own[key];
            }
        ::TPConfig.Apply("[ShopGoods] items \"" + k + "\"", T.items[a], T.ITEM_SETTINGS, own);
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

// ---- Our copies of the game's scripts, used only while a setting differs from the game's ----

// The gas cloud of a Gas Arrow or Gas Mine with a reach of its own (tp_shop.dml: TP_GasArrowCloud,
// TP_GasMineCloud). Gives its gas once, just after it appears (not again when a game is loaded).
class TPGasCloud extends SqRootScript
{
    function OnBeginScript() { if (!IsDataSet("tpGas")) SetOneShotTimer("TPGasKO", 0.01); }
    function OnTimer()
    {
        if (message().name != "TPGasKO" || IsDataSet("tpGas")) return;
        SetData("tpGas", 1);
        try { ::TPShop.GasBurst(self); } catch (e) { ::TPShop.Log("ERROR (gas): " + e); }
    }
}

// On an armed mine (tp_shop.dml: ActiveMine, ActiveGasMine): its kind's trigger box size, before
// the box is made.
class TPMineArm extends SqRootScript
{
    function OnBeginScript()
    {
        if (IsDataSet("tpArm")) return;
        SetData("tpArm", 1);
        local a = Object.InheritsFrom(self, Object.Named("ActiveGasMine")) ? "GasMine" : "Mine";
        try { ::TPShop.SetBounds(::TPShop.B(a, "triggerSize")); } catch (e) { ::TPShop.Log("ERROR (mine): " + e); }
    }
}

// The Speed Potion's effect (the game's SpeedyPlayer, on the player through M-SpeedyPlayer):
// faster movement until the time runs out, checked every second; another potion starts the time
// again. The game's: 1.75 x speed, 1.25 x turning, 8.6 s.
class TPSpeedyPlayer extends SqRootScript
{
    function Until() { return Engine.SimTime() + (::TPShop.B("SpeedPotion", "seconds") * 1000).tointeger(); }
    function OnBeginScript()
    {
        // (the game's own script may have started it before a game was loaded with the setting)
        if (!IsDataSet("Timeout")) { SetData("Timeout", Until()); SetOneShotTimer("Pokey", 1.0); }
    }
    function OnSpeedy()
    {
        try { DrkInv.RemoveSpeedControl("Speedy"); } catch (e) {}
        try { DrkInv.AddSpeedControl("Speedy", ::TPShop.B("SpeedPotion", "speed").tofloat(), 1.25); }
        catch (e) { ::TPShop.Log("ERROR (speed): " + e); }
        if (!IsDataSet("Timeout")) SetOneShotTimer("Pokey", 1.0);
        SetData("Timeout", Until());
    }
    function OnTimer()
    {
        if (message().name != "Pokey") return;
        if (IsDataSet("Timeout") && Engine.SimTime() < GetData("Timeout")) { SetOneShotTimer("Pokey", 1.0); return; }
        ClearData("Timeout");
        try { DrkInv.RemoveSpeedControl("Speedy"); } catch (e) {}
        Object.RemoveMetaProperty(self, Object.Named("M-SpeedyPlayer"));
    }
}

// Holy water's effect (the game's Sanctifier, on Garrett): the water arrows are holy for a time,
// counted down on their name each second; another flask starts the time again. The game's: 30 s.
class TPSanctifier extends SqRootScript
{
    function OnSim() { try { if (message().starting) SetData("Ticks", 0); } catch (e) {} }
    function OnSanctify()
    {
        ::TPShop.Holy(this, self, true);
        local was = IsDataSet("Ticks") ? GetData("Ticks") : 0;
        SetData("Ticks", ceil(::TPShop.B("HolyH2O", "seconds")).tointeger());
        if (was < 1) Tick();
    }
    function Tick()
    {
        local t = IsDataSet("Ticks") ? GetData("Ticks") : 0;
        if (t <= 0) { ::TPShop.Holy(this, self, false); return; }
        local stack = ::TPShop.WaterStack(self);
        if (stack != 0) Property.SetSimple(stack, "GameName", format("@hack: \"%s %d:%02d\"", ::TPShop.Quote(::TPShop.Name("Water")), t / 60, t % 60));
        SetData("Ticks", t - 1);
        SetOneShotTimer("Defile", 1.0);
    }
    function OnTimer()
    {
        local n = message().name;
        if (n == "Defile") Tick();
        else if (n == "RefreshWaterHUD") Debug.Command("inv_select", "water");
    }
}

// The Breath Potion (the game's AirPotion fills your air): a share of a full breath, up to full.
class TPAirPotion extends SqRootScript
{
    function OnFrobInvEnd()
    {
        local who = message().Frobber;
        try {
            if (Property.Possessed(who, "BreathConfig")) {
                local most = Property.Get(who, "BreathConfig", "Max Air (ms)").tointeger(), now = 0;
                try { now = Property.Get(who, "AirSupply").tointeger(); } catch (e) {}
                local air = now + most * ::TPShop.B("AirPotion", "air") / 100;
                Property.SetSimple(who, "AirSupply", (air > most) ? most : air);
            }
        } catch (e) { ::TPShop.Log("ERROR (breath): " + e); }
        ::TPShop.UseSound(self, who);
    }
}

::TPShop.Log("Shop Goods v" + ::TPShop.VERSION + " loaded");
if (!::TPShop.ENABLED) ::TPShop.Log("switched off in the settings file: the game's own prices, stock and names");
