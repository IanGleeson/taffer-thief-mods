// ============================================================================
//  Black Market  v1.3.0
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Each mission's shop gets a few extra, randomly rolled offers with
//  fluctuating prices, marked "(Black Market)". Rolls are seeded per
//  campaign + mission, so reloading never rerolls them.
//
//  Other mods can add offers by registering in ::TPMarketRegistry (see the
//  bottom of this file for the format). An item the regular shop already sells
//  is only offered below its normal price (discountRegular; off = never offered
//  then). The shop shows one row per kind of item, so such an offer is sold as a
//  stand-in of its own kind (TP_BMSlot1..10, made to look like the item) and
//  turned into the real item when the mission starts.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPMarket <- {

    VERSION = "1.3.1"
    TAG     = "BlackMarket"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_blackmarket.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        chancePercent    = ["BM_CHANCE_PCT", "int", 0, 100]
        minOffers        = ["BM_MIN_OFFERS", "int", 0, 20]
        maxOffers        = ["BM_MAX_OFFERS", "int", 0, 20]
        priceMinPercent  = ["BM_PRICE_MIN_PCT", "int", 1, 1000]
        priceMaxPercent  = ["BM_PRICE_MAX_PCT", "int", 1, 1000]
        luckyDealPercent = ["BM_LUCKY_PCT", "int", 0, 100]
        discountRegular  = ["DISCOUNT_REGULAR", "bool"]
        discountMinPercent = ["DISC_MIN_PCT", "int", 1, 99]
        discountMaxPercent = ["DISC_MAX_PCT", "int", 1, 99]
        label            = ["BM_LABEL", "text"]
        dealLabel        = ["BM_LABEL_DEAL", "text"]
        tierFrom         = ["CFG_TIER_FROM", "list"]
        tierWeights      = ["CFG_TIER_WEIGHT", "list"]
        items            = ["CFG_ITEMS", "list"]
        debug            = ["DEBUG", "bool"]
    }

    // ---- Settings ----------------------------------------------------------
    BM_CHANCE_PCT    = 100   // chance the black market shows up in a mission
    BM_MIN_OFFERS    = 3     // offers per shop: from...
    BM_MAX_OFFERS    = 3     // ...to
    BM_PRICE_MIN_PCT = 80    // offer price range, as % of the item's normal price
    BM_PRICE_MAX_PCT = 140
    BM_LUCKY_PCT     = 10    // chance that one offer is a half-price deal
    DISCOUNT_REGULAR = true  // items the regular shop sells too can be offered, only cheaper...
    DISC_MIN_PCT     = 50    // ...at this % of the normal price...
    DISC_MAX_PCT     = 90    // ...to this
    DEBUG            = false

    // Tier N unlocks at campaign position BM_TIER_FROM[N] and is drawn with weight
    // BM_TIER_WEIGHT[N] (index 0 unused). By default every tier is open from the first shop
    // and equally likely; the settings file can hold tiers back or make them rarer.
    BM_TIER_FROM   = [0, 2, 2, 2]
    BM_TIER_WEIGHT = [0, 1, 1, 1]

    BM_LABEL      = "Black Market"
    BM_LABEL_DEAL = "Black Market Deal"

    // arch = archetype; price/name/desc = fallbacks if the game's data can't be read
    BM_POOL = [
        { arch = "Water",         tier = 1, smin = 2, smax = 4, price = 50,  name = "Water Arrow",      desc = "Douses torches and washes away blood." }
        { arch = "EarthArrow",    tier = 1, smin = 1, smax = 2, price = 125, name = "Moss Arrow",       desc = "Grows a patch of moss on impact that muffles your footsteps." }
        { arch = "AirPotion",     tier = 1, smin = 1, smax = 1, price = 125, name = "Breath Potion",    desc = "Gives you an extra few seconds of air underwater." }
        { arch = "Noise",         tier = 1, smin = 1, smax = 2, price = 250, name = "Noisemaker Arrow", desc = "Makes a racket on impact, drawing guards away." }
        { arch = "HealingPotion", tier = 1, smin = 1, smax = 1, price = 250, name = "Healing Potion",   desc = "Restores lost health." }
        { arch = "RopeArrow",     tier = 1, smin = 1, smax = 2, price = 200, name = "Rope Arrow",       desc = "Fires a climbable rope into wood or other soft surfaces." }
        { arch = "Flashbomb",     tier = 2, smin = 1, smax = 2, price = 200, name = "Flash Bomb",       desc = "Blinds enemies who are looking at the flash." }
        { arch = "HolyH2O",       tier = 2, smin = 1, smax = 1, price = 200, name = "Holy Water",       desc = "Blessed water, deadly to the undead." }
        { arch = "FireArr",       tier = 2, smin = 1, smax = 2, price = 300, name = "Fire Arrow",       desc = "Explodes on impact, damaging its target and lighting torches." }
        { arch = "Mine",          tier = 2, smin = 1, smax = 1, price = 350, name = "Mine",             desc = "Explodes when something walks over it." }
        { arch = "GasArrow",      tier = 3, smin = 1, smax = 1, price = 500, name = "Gas Arrow",        desc = "Bursts into a cloud of knockout gas on impact." }
        { arch = "SpeedPotion",   tier = 3, smin = 1, smax = 1, price = 500, name = "Speed Potion",     desc = "Lets you move much faster for a short time." }
        { arch = "GasMine",       tier = 3, smin = 1, smax = 1, price = 650, name = "Gas Mine",         desc = "Releases knockout gas when something walks over it." }
    ]

    QV_SEED = "tp_seed"   // campaign: black market seed
    QV_BM   = "tp_bm"     // mission:  already stocked
    QV_SLOT = "tp_bm_s"   // mission:  tp_bm_s<N> = the archetype stand-in slot N is sold for
    SLOT    = "TP_BMSlot" // the stand-ins' archetypes: TP_BMSlot1..SLOTS
    SLOTS   = 10

    rngState = 1

    // ---- Utilities (the shared ones are in tp_common.nut) ----
    function ArchName(obj) { return Object.GetName((obj < 0) ? obj : Object.Archetype(obj)); }

    // ---- Text --------------------------------------------------------------
    function LocString(table, key, fallback)
    {
        // Property.Get returns 0 (not text) when an item has no name/description set.
        if (typeof key != "string" || key.len() == 0 || key[0] == '@') return fallback;
        try {
            local s = Data.GetString(table, key, "");
            if (s != null && s != "" && s != key) return s;
        } catch (e) {}
        return fallback;
    }

    function LabelOffer(obj, arch, e, price, normal, lucky)
    {
        local key = "", dkey = "";
        try { key  = Property.Get(arch, "GameName"); } catch (ex) {}
        try { dkey = Property.Get(arch, "GameDesc"); } catch (ex) {}

        local name = LocString("objnames", key, e.name);
        local desc = LocString("objdescs", dkey, e.desc);
        local c = desc.find("Cost:");          // vanilla descriptions end in "Cost: N"
        if (c != null) desc = desc.slice(0, c);
        desc = strip(desc);

        local tag = lucky ? BM_LABEL_DEAL : BM_LABEL;
        local priceLine = (lucky ? "Black market deal: " : "Black market price: ") + price + " (normally " + normal + ")";
        local shownName = Quote(name + " (" + tag + ")");
        local shownDesc = Quote(desc + "  " + priceLine);
        try {
            Property.SetSimple(obj, "GameName", "@tpbm: \"" + shownName + "\"");
            Property.SetSimple(obj, "GameDesc", "@tpbm: \"" + shownDesc + "\"");
        } catch (ex) { Log("Could not label offer " + obj + ": " + ex); }
        return shownName;
    }

    // ---- Random numbers (own LCG so rolls are reproducible) ----------------
    function Seed(s) { rngState = s & 0x7FFFFFFF; if (rngState == 0) rngState = 1; }
    function Rand()  { rngState = (rngState * 1103515245 + 12345) & 0x7FFFFFFF; return rngState >> 8; }
    function RandRange(lo, hi) { return (hi <= lo) ? lo : lo + (Rand() % (hi - lo + 1)); }

    // ---- Stocking ------------------------------------------------------------
    // How likely an entry is to be picked (0 = never: no such tier, or the tier is switched off).
    function Weight(e)
    {
        local t = ("tier" in e && typeof e.tier == "integer") ? e.tier : -1;
        return (t >= 1 && t < BM_TIER_WEIGHT.len()) ? BM_TIER_WEIGHT[t] : 0;
    }

    function Pool()
    {
        local pool = [];
        foreach (e in BM_POOL) pool.append(e);
        if ("TPMarketRegistry" in getroottable())
            foreach (k, e in ::TPMarketRegistry) pool.append(e);
        return pool;
    }

    // Co-op New Game: both players start the same new campaign on their own copies, before the network game
    // runs, so the host's seed can't come by message yet. The co-op proxy picks one for the session and leaves
    // it in Saved Games (tfcoop_bmseed.txt) on both computers. Only read with Taffer's Co-op loaded, so a
    // file left behind (a crash, then co-op removed) can't give every new campaign the same offers; the
    // co-op proxy itself clears old ones when the game starts.
    function CoopSeed()
    {
        if (!("TfcNet" in getroottable())) return 0;
        local v = 0;
        try { v = strip(::TPConfig.ReadText("user:tfcoop_bmseed.txt")).tointeger(); } catch (e) { return 0; }
        if (v > 0) Log("co-op: using the session's black market seed");
        return v;
    }

    // Mission start: each stand-in Garrett bought becomes the real item, as many as it counted.
    function SwapStandIns(player)
    {
        foreach (o in Contents(player)) {
            local an = ArchName(o);
            if (an.find(SLOT) != 0) continue;
            local n = 1, a = Q(QV_SLOT + an.slice(SLOT.len()));
            try { if (Property.Possessed(o, "StackCount")) n = Property.Get(o, "StackCount"); } catch (e) {}
            Object.Destroy(o);
            if (a >= 0 || Object.GetName(a) == "") { Log("ERROR: bought " + an + " but don't know what it stood for"); continue; }
            local stacks = Property.Possessed(a, "StackCount");
            for (local k = 0; k < (stacks ? 1 : n); k++) {
                local x = Object.Create(a);
                if (stacks) Property.SetSimple(x, "StackCount", n);
                try { Container.Add(x, player, 0, 1); } catch (e) { PutIn(x, player); }
            }
            Log("bought: " + n + " x " + Object.GetName(a) + " (" + an + ")");
        }
    }

    function StockBlackMarket()
    {
        if (!ENABLED) return;
        Dbg("controller running");
        if (Q(QV_BM) == 1) return;                     // stocked already (or a save load)

        // The campaign's random seed. Restarting a mission rolls campaign values back to
        // how they were when it began, so if the seed is made in a shop mission, restarting
        // that mission makes a new one (new offers there; every later shop is fixed). It's
        // made in missions without a shop too, so playing Training fixes Bafford's as well.
        if (!Quest.Exists(QV_SEED)) {
            local s = CoopSeed();
            if (s <= 0) try { s = Data.RandInt(1, 0x7FFFFFF0); } catch (e) { s = (Engine.SimTime() + 7777) & 0x7FFFFFFF; }
            SetCampaign(QV_SEED, s);
        }

        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_BM, 1);

        local num = MapNum(), pos = MissionPos();
        local unlockAll = Dev("unlockAll");
        Seed(Q(QV_SEED) ^ ((num + 1) * 2654435) ^ (pos * 40503));

        if (RandRange(1, 100) > BM_CHANCE_PCT) { Log("No contact this mission"); return; }

        local maxTier = 0;
        for (local t = 1; t < BM_TIER_FROM.len(); t++) if (pos >= BM_TIER_FROM[t]) maxTier = t;
        if (unlockAll) maxTier = BM_TIER_FROM.len() - 1;
        if (maxTier == 0) return;

        local regular = {};
        foreach (o in Contents(store)) regular[ArchName(o).tolower()] <- true;

        local cand = [];
        foreach (e in Pool()) {
            if (Weight(e) <= 0) { Dbg("'" + (("arch" in e) ? e.arch : "?") + "' has tier " + (("tier" in e) ? e.tier : "none") + " with no weight - skipped"); continue; }
            if (e.tier > maxTier) continue;
            // sold in the regular shop here (or from now on): only cheaper, as a stand-in of its own
            local sold = (e.arch.tolower() in regular) || (("regularFrom" in e) && pos >= e.regularFrom);
            if (sold && !DISCOUNT_REGULAR) continue;
            // an item you may only have one of (a one-time upgrade, the Glass Eye) never gets a
            // second row beside the shop's own: you could buy it twice
            if (sold && ("canOffer" in e)) continue;
            if (("canOffer" in e) && !e.canOffer()) continue;
            if (Object.Named(e.arch) == 0) { Dbg("'" + e.arch + "' has no archetype - skipped"); continue; }
            local c = clone e;
            c.cheaper <- sold;
            cand.append(c);
        }

        local n = RandRange(BM_MIN_OFFERS, BM_MAX_OFFERS);
        if (n > cand.len()) n = cand.len();

        local picks = [];
        while (picks.len() < n && cand.len() > 0) {
            local total = 0;
            foreach (e in cand) total += Weight(e);
            if (total <= 0) break;
            local r = RandRange(1, total);
            for (local i = 0; i < cand.len(); i++) {
                r -= Weight(cand[i]);
                if (r <= 0) { picks.append(cand[i]); cand.remove(i); break; }
            }
        }

        local lucky = -1, slot = 0;
        if (picks.len() > 0 && RandRange(1, 100) <= BM_LUCKY_PCT) lucky = RandRange(0, picks.len() - 1);

        Log("Mission " + pos + " (" + MapName() + "), tier<=" + maxTier + ": " + picks.len() + " offer(s)");
        foreach (i, e in picks) {
            // Roll every number first so one failed offer doesn't shift the others.
            local pct = (i == lucky) ? 50 : e.cheaper ? RandRange(DISC_MIN_PCT, DISC_MAX_PCT)
                                                     : RandRange(BM_PRICE_MIN_PCT, BM_PRICE_MAX_PCT);
            local stack = RandRange(e.smin, e.smax);
            local obj = 0;
            try {
                local arch = Object.Named(e.arch);
                local normal = e.price;
                try { if (Property.Possessed(arch, "SalePrice")) normal = Property.Get(arch, "SalePrice"); } catch (ex) {}
                local price = ((normal * pct / 100) + 2) / 5 * 5;
                if (price < 5) price = 5;
                if (e.cheaper && price >= normal) price = (normal - 1) / 5 * 5;   // rounding mustn't undo the discount
                if (price < 5) { Log("  '" + e.arch + "' is too cheap to offer for less - skipped"); continue; }

                if (e.cheaper) {
                    // a stand-in of its own kind, so the shop gives it a row of its own
                    if (slot >= SLOTS) { Log("  '" + e.arch + "': no stand-in left (" + SLOTS + " at most) - skipped"); continue; }
                    slot++;
                    if (!Property.Possessed(arch, "StackCount")) stack = 1;   // the real item doesn't stack
                    obj = Object.Create(Object.Named(SLOT + slot));
                    Object.SetName(obj, "TP_BM_" + (i + 1));
                    try { Property.SetSimple(obj, "ModelName", Property.Get(arch, "ModelName")); } catch (ex) {}
                    // the shop draws weapons (arrows, darts) lying flat and items standing: copy the kind
                    try { Property.SetSimple(obj, "InvType", Property.Get(arch, "InvType")); } catch (ex) {}
                    Property.SetSimple(obj, "StackCount", stack);
                    Property.SetSimple(obj, "SalePrice", price);
                    local shown = LabelOffer(obj, arch, e, price, normal, i == lucky);
                    PutIn(obj, store);
                    SetMission(QV_SLOT + slot, arch);
                    Log("  '" + shown + "' x" + stack + " @ " + price + "g (normally " + normal + "g): also in the shop, sold as " + SLOT + slot);
                    continue;
                }
                obj = Object.Create(arch);
                Object.SetName(obj, "TP_BM_" + (i + 1));
                if (Property.Possessed(arch, "StackCount")) Property.SetSimple(obj, "StackCount", stack);
                else stack = 1;
                Property.SetSimple(obj, "SalePrice", price);
                local shown = LabelOffer(obj, arch, e, price, normal, i == lucky);
                PutIn(obj, store);
                Log("  '" + shown + "' x" + stack + " @ " + price + "g (normally " + normal + "g)");
            } catch (ex) {
                Log("ERROR stocking " + e.arch + ": " + ex);
                if (obj > 0 && Object.Exists(obj)) Object.Destroy(obj);   // don't leave it lying in the world
            }
        }
    }
};

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPMarket.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[BlackMarket]", ::TPConfig.Root(), "tp_blackmarket.json");
    if ("settings" in cfg) ::TPConfig.Apply("[BlackMarket]", ::TPMarket, ::TPMarket.SETTINGS, cfg.settings);
    local T = ::TPMarket, tag = "[BlackMarket]";
    if (T.BM_MAX_OFFERS < T.BM_MIN_OFFERS) T.BM_MAX_OFFERS = T.BM_MIN_OFFERS;
    if (T.BM_PRICE_MAX_PCT < T.BM_PRICE_MIN_PCT) T.BM_PRICE_MAX_PCT = T.BM_PRICE_MIN_PCT;
    if (T.DISC_MAX_PCT < T.DISC_MIN_PCT) T.DISC_MAX_PCT = T.DISC_MIN_PCT;
    if ("CFG_TIER_FROM" in T) {                // [tier 1, tier 2, tier 3] -> missions
        local a = [0];
        foreach (m in T.CFG_TIER_FROM) { local n = ::TPConfig.Mission(m); a.append(n > 0 ? n : 99); }
        T.BM_TIER_FROM = a;
    }
    if ("CFG_TIER_WEIGHT" in T) {
        local a = [0];
        foreach (w in T.CFG_TIER_WEIGHT) {
            local v = (typeof w == "integer" || typeof w == "float") ? w.tointeger() : -1;
            if (v < 0) { print(tag + " settings: tierWeights needs whole numbers, 0 or more - " + w + " counted as 0"); v = 0; }
            a.append(v);
        }
        T.BM_TIER_WEIGHT = a;
    }
    while (T.BM_TIER_WEIGHT.len() < T.BM_TIER_FROM.len()) T.BM_TIER_WEIGHT.append(0);
    if ("CFG_ITEMS" in T) {                    // the vanilla items the market can offer
        local pool = [];
        foreach (i, it in T.CFG_ITEMS) {
            try {
                local smin = ("min" in it) ? it.min.tointeger() : 1;
                pool.append({ arch = it.item, tier = ("tier" in it) ? it.tier.tointeger() : 1,
                              smin = smin, smax = ("max" in it) ? it.max.tointeger() : smin,
                              price = ("price" in it) ? it.price.tointeger() : 100,
                              name = ("name" in it) ? it.name : it.item, desc = ("desc" in it) ? it.desc : "" });
            } catch (e) { print(tag + " settings: item " + (i + 1) + " needs at least an \"item\" (archetype name) - " + e); }
        }
        T.BM_POOL = pool;
    }
}

// Shared registry other mods add offers to. Entry format:
//   ::TPMarketRegistry["MyArch"] <- { arch = "MyArch", tier = 1, smin = 1, smax = 2,
//       price = 100, name = "Shown Name", desc = "Description.",
//       regularFrom = 4,                       // optional: sold in the regular shop from campaign position 4
//                                              // (from then on only offered cheaper, if discountRegular)
//       canOffer = function() { return true; } // optional extra condition
//   };
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};

// Attached to Garrett by dbmods/tp_blackmarket.dml (metaproperty TP_MarketMP).
class TPMarketCtl extends SqRootScript
{
    constructor()
    {
        // Runs after the mission loads, before the shop opens.
        try { ::TPMarket.StockBlackMarket(); }
        catch (e) { ::TPMarket.Log("ERROR: " + e); }
    }

    // Gameplay starts (after the shop): bought offers lose their "(Black Market)" label, and
    // bought stand-ins become the real items (on a timer: creating scripted items while the
    // player's own scripts are starting re-enters them).
    function OnBeginScript()
    {
        SetOneShotTimer("TPMarketSwap", 0.05);
        // co-op: the host sends its campaign seed every 10 s (see TPMarketNet)
        if (::TPNet.On() && ::TPNet.Host()) {
            local chain = (IsDataSet("seedChain") ? GetData("seedChain") : 0) + 1;
            SetData("seedChain", chain);
            SetOneShotTimer("TPMarketSeed", 3.0, chain);
        }
        try {
            foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), self, 0)) {
                local o = sLink(l).dest;
                local n = Property.Get(o, "GameName");
                if (typeof n == "string" && n.find("@tpbm") == 0) {
                    Property.Remove(o, "GameName");
                    Property.Remove(o, "GameDesc");
                    Property.Remove(o, "SalePrice");
                    ::TPMarket.Dbg("bought offer [" + o + "] back to its normal name");
                }
            }
        } catch (e) { ::TPMarket.Log("ERROR relabelling: " + e); }
    }

    function OnTimer()
    {
        if (message().name == "TPMarketSwap") {
            try { ::TPMarket.SwapStandIns(self); } catch (e) { ::TPMarket.Log("ERROR swapping stand-ins: " + e); }
            return;
        }
        if (message().name != "TPMarketSeed" || message().data != GetData("seedChain")) return;
        if (Quest.Exists(::TPMarket.QV_SEED)) ::TPNet.Send("TPMarketSeed", ::TPMarket.Q(::TPMarket.QV_SEED) + "");
        SetOneShotTimer("TPMarketSeed", 10.0, message().data);
    }
}

// On every avatar (tp_blackmarket.dml puts it on the "Avatar" archetype). Co-op: each player's
// tp_ values stay on their own copy, so each rolled their own seed and the two shops offered
// different goods (the shared shop matches rows by name and price). The client takes the host's
// seed, so its next shops roll the same offers as the host's.
class TPMarketNet extends SqRootScript
{
    function OnTPMarketSeed()
    {
        if (!::TPNet.Client()) return;
        local T = ::TPMarket, v = 0;
        try { v = (message().data + "").tointeger(); } catch (e) { return; }
        if (v <= 0 || (Quest.Exists(T.QV_SEED) && T.Q(T.QV_SEED) == v)) return;
        T.SetCampaign(T.QV_SEED, v);
        T.Log("co-op: using the host's black market seed from the next shop on");
    }
}

::TPMarket.Log("Black Market v" + ::TPMarket.VERSION + " loaded");
if (!::TPMarket.ENABLED) ::TPMarket.Log("switched off in the settings file");
