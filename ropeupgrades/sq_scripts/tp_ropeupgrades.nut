// ============================================================================
//  Rope Upgrades  v1.1.3
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A one-time upgrade, bought in the shop and kept for the campaign:
//    Longer Ropes - rope arrows drop 45 ft of rope instead of 30.
//  The bought item is used up when the mission starts. (Ropes that catch on
//  stone, tile and metal: see Vine Arrows.)
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPRopes <- {

    VERSION = "1.1.3"
    TAG     = "RopeUpgrades"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_ropeupgrades.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        ropeLength       = ["LONG_LENGTH", "num", 1, 500]
        longerRopes      = ["CFG_LONG", "table"]
        debug            = ["DEBUG", "bool"]
    }

    // ---- Settings ----------------------------------------------------------
    LONG_LENGTH        = 45.0                    // vanilla rope arrow rope: 30.0
    DEBUG              = false

    UPGRADES = [
        { key = "long",    arch = "TP_LongerRopes",   qv = "tp_rope_long",    price = 600,  regularFrom = 4, bmTier = 1,
          name = "Rope Upgrade: Longer Ropes",
          desc = "Longer, lighter rope for your rope arrows: they drop 45 feet of rope instead of 30. Bought once, kept for the rest of the campaign.",
          msg  = "Longer Ropes: your rope arrows now drop 45 ft of rope" }
    ]

    // longerRopes settings: { "price": 600, "shopFrom": "Bonehoard", "blackMarketTier": 1 }
    UPGRADE_SETTINGS = {
        price           = ["price", "int", 0, 100000]
        shopFrom        = ["regularFrom", "mission"]
        blackMarketTier = ["bmTier", "int", 1, 99]
    }

    VANILLA_LENGTH = 30.0    // the game's own rope arrow rope
    QV_STOCKED = "tp_ropes_stocked"   // mission: regular shop stocked

    watching = false         // co-op: the rope watch timer runs

    // ---- Utilities (the shared ones are in tp_common.nut) ----
    function Owned(u) { return Q(u.qv) == 1; }

    // ---- Archetype setup (created by tp_ropeupgrades.dml) --------------------
    function EnsureArchetypes()
    {
        // (all of this every load too: a save made with an older version restores old values)
        local model = Object.Named("RopeArrow");
        foreach (u in UPGRADES) {
            local a = Object.Named(u.arch);
            if (a == 0) return false;
            try { Property.CopyFrom(a, "ModelName", model); } catch (e) { ::TPRopes.Quiet(e, __WHERE__); }
            Property.SetSimple(a, "SalePrice", u.price);
            Property.SetSimple(a, "GameName", "@tp: \"" + u.name + "\"");
            Property.SetSimple(a, "GameDesc", "@tp: \"" + u.desc + "  Cost: " + u.price + "\"");
        }
        return true;
    }

    // ---- Apply owned upgrades (every load: a saved game restores the rope as it was) ----
    // Switched off, ropes are the game's own length again, even in a save made with Longer Ropes.
    function SetRopeLength(len)
    {
        local rope = Object.Named("RopeArrowRope");
        if (rope == 0) return;
        local now = null;
        try { now = Property.Get(rope, "PhysRope", "Desired Length").tofloat(); } catch (e) { ::TPRopes.Quiet(e, __WHERE__); }
        if (now != null && fabs(now - len) < 0.01) return;
        Property.Set(rope, "PhysRope", "Desired Length", len);
        Dbg("RopeArrowRope desired length -> " + len);
    }
    function ApplyUpgrades()
    {
        if (Owned(UPGRADES[0])) SetRopeLength(LONG_LENGTH);   // Longer Ropes
    }

    // ---- Bought upgrades arrive in the player's inventory; use them up ------
    function ConsumeTokens(player)
    {
        foreach (o in Contents(player)) {
            foreach (u in UPGRADES) {
                local a = Object.Named(u.arch);
                if (a == 0 || !Object.InheritsFrom(o, a)) continue;
                Object.Destroy(o);
                if (!Owned(u)) {
                    SetCampaign(u.qv, 1);
                    DarkUI.TextMessage(u.msg, 0, 7000);
                    Log("Upgrade bought: " + u.name);
                }
            }
        }
    }

    // ---- Regular shop --------------------------------------------------------
    function StockRegular()
    {
        if (Q(QV_STOCKED) == 1) return;
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        local pos = MissionPos(), all = Dev("unlockAll");

        // already on sale (the Black Market got there first) - never sell a one-time upgrade twice
        local onSale = {};
        foreach (o in Contents(store)) onSale[Object.GetName(Object.Archetype(o))] <- true;

        foreach (u in UPGRADES) {
            if (Owned(u) || (u.arch in onSale)) continue;
            if (!all && pos < u.regularFrom) continue;
            local o = Object.Create(Object.Named(u.arch));
            Object.SetName(o, "TP_Ropes_Shop_" + u.key);
            PutIn(o, store);
            Log("Shop stocked: " + u.name + " @ " + u.price + "g");
        }
    }

    // ---- Co-op (Taffer's Co-op) ------------------------------------------------------------------
    // Each copy drops ropes at its own player's length, so the partner's rope would hang at ours here.
    // Each copy sends its length every 5 s (TPRopeLen); when the partner fires a rope (their shot's twin
    // arrives here), the rope it drops on this copy gets the partner's length.
    partnerLen = {}          // review 2: each other player's avatar -> their length (one value was the last sender's)
    pending = {}             // partner's shot id -> { t0, before (ropes that already existed) }
    function OwnLen()
    {
        local rope = Object.Named("RopeArrowRope");
        try { return Property.Get(rope, "PhysRope", "Desired Length").tofloat(); } catch (e) { ::TPRopes.Quiet(e, __WHERE__); }
        return null;
    }
    function RopeShot(arch)
    {
        foreach (n in ["RopeArrow", "TP_VineArrow"]) { local a = Object.Named(n); if (a != 0 && Object.InheritsFrom(arch, a)) return true; }
        return false;
    }
    // the partner fired (the co-op script's shot message, "<archetype> <pos> <facing> <velocity> <their id>")
    function NetShot(d, from = 0)   // from: the shooter's avatar (co-op 4 players: two players' shots can share an id)
    {
        local p = ::TPNet.Words(d);
        if (p.len() < 11 || !RopeShot(p[0].tointeger())) return;
        local id = p[10].tointeger();
        pending[from + ":" + id] <- { id = id, from = from, t0 = Engine.SimTime(), before = AllRopes() };   // (its rope isn't there yet)
    }
    function AllRopes()
    {
        local ra = Object.Named("RopeArrowRope"), out = {};
        if (ra != 0) for (local o = 1; o <= MAX_OBJ; o++) if (Object.Exists(o) && Object.InheritsFrom(o, ra)) out[o] <- true;
        return out;
    }
    // every 0.1 s while a partner's rope is on its way: true = keep watching
    function WatchRopes()
    {
        local now = Engine.SimTime(), done = [];
        foreach (id, w in pending) {
            local twin = ::TPNet.Twin(w.id, 0, w.from);
            if (now - w.t0 > 8000 || (twin == 0 && now - w.t0 > 1000)) { done.append(id); continue; }
            if (twin == 0) continue;
            local v = vector();
            try { Physics.GetVelocity(twin, v); } catch (e) { ::TPRopes.Quiet(e, __WHERE__); }
            if (v.Length() > 1.0) continue;                  // still flying
            local tp = Object.Position(twin);
            foreach (o, _ in AllRopes()) {
                if (o in w.before) continue;
                if ((Object.Position(o) - tp).Length() > 3.0) continue;
                w.before[o] <- true;
                local len = (w.from in partnerLen) ? partnerLen[w.from] : null;
                if (len != null) try {
                    Property.Set(o, "PhysRope", "Desired Length", len);
                    Dbg("co-op: the other player's rope " + o + " hangs at their length, " + len + " ft");
                } catch (e) { Log("ERROR (co-op): couldn't set rope length: " + e); }
                done.append(id);
                break;
            }
        }
        foreach (id in done) if (id in pending) delete pending[id];
        return pending.len() > 0;
    }

    function Update(player, stock)
    {
        if (!ENABLED) { SetRopeLength(VANILLA_LENGTH); return; }
        DbgOnce("controller", "controller running (stock=" + stock + ")");
        if (!EnsureArchetypes()) { Log("ERROR: upgrade archetypes missing - is tp_ropeupgrades.dml loaded?"); return; }
        ConsumeTokens(player);
        ApplyUpgrades();
        if (stock) StockRegular();
    }
};

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPRopes.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPRopes.TAG + "]", ::TPConfig.Root(), "tp_ropeupgrades.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPRopes.TAG + "]", ::TPRopes, ::TPRopes.SETTINGS, cfg.settings);
    local T = ::TPRopes, L = T.UPGRADES[0];        // Longer Ropes
    // bad values are reported and the defaults kept (the shared reader checks kind and range)
    if ("CFG_LONG" in T) ::TPConfig.Apply("[" + ::TPRopes.TAG + "] longerRopes", L, T.UPGRADE_SETTINGS, T.CFG_LONG);
    // its texts quote the rope length
    local ft = format("%d", T.LONG_LENGTH.tointeger());
    L.desc = "Longer, lighter rope for your rope arrows: they drop " + ft + " feet of rope instead of 30. Bought once, kept for the rest of the campaign.";
    L.msg  = "Longer Ropes: your rope arrows now drop " + ft + " ft of rope";
}

// Offer the upgrades on the Black Market too (only before they reach the regular shop).
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};
if (::TPRopes.ENABLED) foreach (u in ::TPRopes.UPGRADES) {
    local up = u;
    ::TPMarketRegistry[up.arch] <- {
        arch = up.arch, tier = up.bmTier, smin = 1, smax = 1, price = up.price,
        name = up.name, desc = up.desc, regularFrom = up.regularFrom,
        canOffer = function() { return !::TPRopes.Owned(up); }
    };
}

// On the player (set by tp_ropeupgrades.dml via metaproperty TP_RopesMP).
class TPRopesCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPRopes.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try { ::TPRopes.Update(self, true); }
        catch (e) { ::TPRopes.Log("ERROR: " + e); }
    }
    function Tick()
    {
        try { ::TPRopes.Update(self, false); }
        catch (e) { ::TPRopes.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        Tick(); SetOneShotTimer("TPRopesTick", 1.0);    // delay in SECONDS
        // co-op: our rope length to the other copy, every 5 s (one chain per load)
        if (::TPNet.On()) {
            local chain = (IsDataSet("ropeNetChain") ? GetData("ropeNetChain") : 0) + 1;
            SetData("ropeNetChain", chain);
            SetOneShotTimer("TPRopesNet", 2.0, chain);
        }
    }
    function OnTimer()
    {
        local n = message().name;
        if (n == "TPRopesTick") Tick();
        else if (n == "TPRopesNet" && message().data == GetData("ropeNetChain")) {
            local len = ::TPRopes.OwnLen();
            if (len != null && ::TPRopes.ENABLED) ::TPNet.Send("TPRopeLen", format("%.2f", len));
            SetOneShotTimer("TPRopesNet", 5.0, message().data);
        } else if (n == "TPRopesWatch") {
            local more = false;
            try { more = ::TPRopes.WatchRopes(); } catch (e) { ::TPRopes.Log("ERROR (co-op ropes): " + e); }
            if (more) SetOneShotTimer("TPRopesWatch", 0.1); else ::TPRopes.watching = false;
        }
    }
    function OnTPRopesWatchStart() { if (!::TPRopes.watching) { ::TPRopes.watching = true; SetOneShotTimer("TPRopesWatch", 0.1); } }
}

// On every avatar (tp_ropeupgrades.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here, the co-op script's shot message included.
class TPRopesNet extends SqRootScript
{
    function OnTPRopeLen()
    {
        try { local v = (message().data + "").tofloat(); if (v >= 1.0 && v <= 500.0) ::TPRopes.partnerLen[self] <- v; } catch (e) { ::TPRopes.Quiet(e, __WHERE__); }
    }
    function OnTfcShot()
    {
        try {
            ::TPRopes.NetShot(message().data, self);
            local me = ::TPNet.Me();
            if (::TPRopes.pending.len() > 0 && me) SendMessage(me, "TPRopesWatchStart");
        } catch (e) { ::TPRopes.Log("ERROR (co-op shot): " + e); }
    }
}

::TPRopes.Log("Rope Upgrades v" + ::TPRopes.VERSION + " loaded");
if (!::TPRopes.ENABLED) ::TPRopes.Log("switched off in the settings file");

// Weapon Wheel+ (optional): the upgrade token isn't a usable item - keep it off the items wheel.
if (!("TPWheelHidden" in getroottable())) ::TPWheelHidden <- {};
::TPWheelHidden["TP_LongerRopes"] <- true;
