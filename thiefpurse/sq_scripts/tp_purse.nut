// ============================================================================
//  Persistent Purse  v1.4.5
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Shop cash you don't spend is carried into the next mission's shop, added
//  as a Purse in your starting gear (the same way the game gives you 300g in
//  Lord Bafford's Manor). The shop's starting gear shows how much was saved.
//  The fence's cut (fenceCut %) comes off the loot you brought out of the last
//  mission before the shop opens (saved gold is coin already: never cut).
//  (Unused items carry over with the Persistent Equipment part.)
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPPurse <- {

    VERSION = "1.4.5"
    TAG     = "PersistentPurse"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_purse.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled      = ["ENABLED", "bool"]
        carryPercent = ["CARRY_PCT", "int", 0, 100]   // over 100 would grow gold every mission
        fenceCut     = ["FENCE_CUT", "int", 0, 100]
        debug        = ["DEBUG", "bool"]
    }

    // ---- Settings ----------------------------------------------------------
    CARRY_PCT   = 100     // % of unspent shop cash carried to the next shop
    FENCE_CUT   = 40      // % of the loot carried out of the last mission the fence keeps (rounded in your favour)
    DEBUG       = false   // verbose logging

    // Quest variables (names kept from v1.0 so existing campaigns carry on)
    QV_PURSE     = "tp_purse"      // campaign: gold carried to the next shop
    QV_PAID      = "tp_paid"       // mission:  purse already given
    QV_HASSHOP   = "tp_hasshop"    // mission:  this mission has a shop
    LABEL_NAME   = "TP_PurseLabel" // the "Saved gold" line in the shop's starting gear
    FENCE_NAME   = "TP_FenceLabel" // the "Fence's cut" line under it
    QV_FENCED    = "tp_fenced"     // mission:  the fence's cut is taken (once per mission start)

    lastLogged = -1

    // ---- Utilities (the shared ones are in tp_common.nut) ----

    // ---- Mission load (before the shop) and again when gameplay starts ------
    function PreShop(player)
    {
        local store = FindStore();
        if (!ENABLED) {
            // switched off: unspent gold is lost at a shop, as in the original game (so none
            // turns up later if it's switched back on)
            if (store != 0 && Q(QV_PURSE) != 0) {
                Log("switched off: saved gold (" + Q(QV_PURSE) + "g) dropped");
                SetCampaign(QV_PURSE, 0);
            }
            return;
        }
        DbgOnce("controller", "controller running on " + player);
        // Whether the mission has a shop is settled before the shop screen: once gameplay starts
        // Escape! has an object with a store (none before), which must not count as a shop there.
        if (store != 0 && !Quest.Exists("DrSMoneyStart") && Q("tp_noshop") != 1) SetMission(QV_HASSHOP, 1);
        GiveCarryOver(store, player);
        Fence(store);
        // The player script is re-created when gameplay starts (after the shop):
        if (Quest.Exists("DrSMoneyStart")) RecordLeftover();
    }

    function GiveCarryOver(store, player)
    {
        if (Q(QV_PAID) == 1 || Q("tp_noshop") == 1) return;   // given already (or a save load), or no shop here
        if (store == 0) {
            if (Q("tp_noshop") != 1) {
                SetMission("tp_noshop", 1);
                KeepLootForLater(player);
            }
            return;
        }
        SetMission(QV_PAID, 1);

        local carry = Q(QV_PURSE);
        if (carry <= 0) return;

        local arch = Object.Named("Purse");
        if (arch == 0) { Log("ERROR: no 'Purse' archetype"); return; }

        // Vanilla puts starting cash in the start point's inventory (even an empty one: another
        // part may have taken the mission's own gear out). Only once the shop is over (the game
        // has set DrSMoneyStart and handed the start point's things to Garrett) does it go to him.
        local target = FindStartPoint();
        if (Quest.Exists("DrSMoneyStart")) target = player;
        else if (target == 0) {
            // No start point to hold a purse (a fan mission): Garrett's inventory would make it loot,
            // which the fence cuts at the mission's end. The shop takes its cash from TOTAL_LOOT when
            // it opens, so the gold goes there, after the fence's cut of the loot (never cut).
            Fence(store);
            SetCampaign("TOTAL_LOOT", Q("TOTAL_LOOT") + carry);
            Log("Gave saved gold: " + carry + "g (no start point: added to the shop's cash)");
            return;
        }

        local p = Object.Create(arch);
        Object.SetName(p, "TP_Purse");
        Property.Set(p, "Loot", "Gold", carry);
        Property.Set(p, "Loot", "Gems", 0);
        Property.Set(p, "Loot", "Art", 0);
        try { Property.SetSimple(p, "GameName", "@LOOT: \"Gold: " + carry + "\nGems: 0\nGoods: 0\""); } catch (e) { ::TPPurse.Quiet(e, __WHERE__); }
        PutIn(p, target);
        Log("Gave saved gold: " + carry + "g (obj " + p + " -> " + target + ")");

        // The shop adds purses straight to your cash, so a line in the starting gear says
        // where the extra came from. It's removed when the mission starts.
        if (target != player)
            MakeLine(LABEL_NAME, "Saved gold: " + carry + "g", "Gold you didn't spend before your last mission. It's included in your Cash total.", target);
    }

    // A mission with no shop (Escape!): the game still opens the shop screen with the loot of the
    // last mission as cash, but there's nothing to buy and the cash would be gone by the next shop.
    // The fence's cut comes off now, as at any shop, and the rest joins the saved gold, so it turns
    // up in the next shop. Cash shows 0 here, and lines in the starting gear say where it went.
    // Once per mission start (a restart rolls the campaign values back; a saved game is past it).
    function KeepLootForLater(player)
    {
        if (Quest.Exists("DrSMoneyStart")) return;        // past the shop screen
        if ("TfcShopMoney" in getroottable()) {           // co-op: each player's own loot first (as Fence)
            try { ::TfcShopMoney(); } catch (e) { Log("ERROR in co-op shop money: " + e); }
        }
        SetMission(QV_FENCED, 1);
        local loot = Q("TOTAL_LOOT"), kept = Keep(loot), saved = Q(QV_PURSE);
        if (loot > 0) {
            SetCampaign(QV_PURSE, saved + kept);
            SetCampaign("TOTAL_LOOT", 0);
        }
        Log("No shop in this mission: " + kept + "g of " + loot + "g loot kept for the next shop (fence's cut "
            + FENCE_CUT + "%), saved gold now " + (saved + kept) + "g");
        local sp = FindStartPoint();
        if (sp == 0 || saved + kept <= 0) return;
        MakeLine(LABEL_NAME, "Saved gold: " + (saved + kept) + "g", "No one sells anything here. Your gold, less the fence's cut, is kept for the next shop.", sp);
        if (loot - kept > 0)
            MakeLine(FENCE_NAME, "Fence's cut: " + (loot - kept) + "g (" + FENCE_CUT + "%)", "The fence keeps " + FENCE_CUT
                + "% of the loot you brought out of your last mission, for turning it into coin.", sp);
    }

    // What's left after the fence's cut, rounded in your favour.
    function Keep(v) { return (v * (100 - FENCE_CUT) + 50) / 100; }

    // The fence's cut of the loot brought out of the last mission, before the shop opens. The shop
    // takes its cash from the quest value TOTAL_LOOT when it opens (the engine adds Garrett's loot to
    // it at mission end), so the cut comes off that. Once per mission start: a restart rolls the
    // campaign values back, and a saved game is past the shop.
    function Fence(store)
    {
        if (store == 0 || Quest.Exists("DrSMoneyStart") || Q(QV_FENCED) == 1) return;
        SetMission(QV_FENCED, 1);
        // Co-op works out each player's own loot in TOTAL_LOOT first (once per mission start, so
        // its own call after this does nothing).
        if ("TfcShopMoney" in getroottable()) {
            try { ::TfcShopMoney(); } catch (e) { Log("ERROR in co-op shop money: " + e); }
        }
        local loot = Q("TOTAL_LOOT"), kept = Keep(loot);
        if (kept != loot) SetCampaign("TOTAL_LOOT", kept);
        local taken = loot - kept;
        Log("Fence's cut (" + FENCE_CUT + "%): " + taken + "g of " + loot + "g loot");
        local sp = FindStartPoint();
        if (taken > 0 && sp != 0)
            MakeLine(FENCE_NAME, "Fence's cut: " + taken + "g (" + FENCE_CUT + "%)", "The fence keeps " + FENCE_CUT
                + "% of the loot you brought out of your last mission, for turning it into coin. The rest is"
                + " in your Cash.", sp);
    }

    // A line in the shop's starting gear: a label-only object in the start point (the shop lists its
    // name and shows its description). Removed when the mission starts.
    function MakeLine(name, title, desc, target)
    {
        try {
            local tz = Object.Named("Tulz");
            if (tz == 0 || Object.Named(name) != 0) return;
            local l = Object.Create(tz);
            Object.SetName(l, name);
            try { Property.SetSimple(l, "ModelName", Property.Get(Object.Named("Purse"), "ModelName")); } catch (e) { ::TPPurse.Quiet(e, __WHERE__); }
            Property.SetSimple(l, "GameName", "@tpp: \"" + title + "\"");
            Property.SetSimple(l, "GameDesc", "@tpp: \"" + desc + "\"");
            PutIn(l, target);
        } catch (e) { Log("ERROR making the line '" + title + "': " + e); }
    }

    function RemoveLabel()
    {
        foreach (n in [LABEL_NAME, FENCE_NAME]) {
            local l = Object.Named(n);
            if (l > 0) { Object.Destroy(l); Dbg(n + " removed"); }
        }
    }

    // ---- After the shop ------------------------------------------------------
    function RecordLeftover()
    {
        if (!ENABLED) return;
        RemoveLabel();
        if (Q(QV_HASSHOP) != 1) return;
        if (!Quest.Exists("DrSMoneyStart")) return;

        local start = Quest.Get("DrSMoneyStart");
        local spent = Q("DrSMoneySpent");
        local left  = start - spent;
        if (left < 0) left = 0;
        local carry = left * CARRY_PCT / 100;

        SetCampaign(QV_PURSE, carry);
        if (carry != lastLogged) {
            lastLogged = carry;
            Log("Shop: started with " + start + "g, spent " + spent + "g -> saving " + carry + "g for the next shop");
        }
    }
};

//@include tp_config.nut
//@include tp_common.nut
::TPPurse.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPPurse.TAG + "]", ::TPConfig.Root(), "tp_purse.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPPurse.TAG + "]", ::TPPurse, ::TPPurse.SETTINGS, cfg.settings);
}

// Attached to Garrett by dbmods/tp_purse.dml (metaproperty TP_PurseMP).
class TPPurseCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPPurse.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        // Runs after the mission loads (before the shop) and again when gameplay starts.
        try { ::TPPurse.PreShop(self); }
        catch (e) { ::TPPurse.Log("ERROR in PreShop: " + e); }
    }

    function Rec()
    {
        try { ::TPPurse.RecordLeftover(); }
        catch (e) { ::TPPurse.Log("ERROR in RecordLeftover: " + e); }
    }
    function OnBeginScript() { ::TPCommon.MissionLine(); Rec(); SetOneShotTimer("TPPurseRec", 1.0); }   // delay in SECONDS
    function OnSim()         { if (message().starting) Rec(); }
    function OnTimer()       { if (message().name == "TPPurseRec") Rec(); }
}

::TPPurse.Log("Persistent Purse v" + ::TPPurse.VERSION + " loaded");
if (!::TPPurse.ENABLED) ::TPPurse.Log("switched off in the settings file");
