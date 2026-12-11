// ============================================================================
//  Persistent Purse  v1.2.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Shop cash you don't spend is carried into the next mission's shop, added
//  as a Purse in your starting gear (the same way the game gives you 300g in
//  Lord Bafford's Manor). The shop's starting gear shows how much was saved.
//  (Unused items carry over with the Persistent Equipment part.)
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPPurse <- {

    VERSION = "1.2.2"
    TAG     = "ThiefPurse"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_purse.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled      = ["ENABLED", "bool"]
        carryPercent = ["CARRY_PCT", "int", 0, 100]   // over 100 would grow gold every mission
        debug        = ["DEBUG", "bool"]
    }

    // ---- Settings ----------------------------------------------------------
    CARRY_PCT   = 100     // % of unspent shop cash carried to the next shop
    DEBUG       = false   // verbose logging

    // Quest variables (names kept from v1.0 so existing campaigns carry on)
    QV_PURSE     = "tp_purse"      // campaign: gold carried to the next shop
    QV_PAID      = "tp_paid"       // mission:  purse already given
    QV_HASSHOP   = "tp_hasshop"    // mission:  this mission has a shop
    LABEL_NAME   = "TP_PurseLabel" // the "Saved gold" line in the shop's starting gear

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
        Dbg("controller running on " + player);
        if (store != 0) SetMission(QV_HASSHOP, 1);
        GiveCarryOver(store, player);
        // The player script is re-created when gameplay starts (after the shop):
        if (Quest.Exists("DrSMoneyStart")) RecordLeftover();
    }

    function GiveCarryOver(store, player)
    {
        if (Q(QV_PAID) == 1) return;                   // given already (or a save load)
        if (store == 0) {
            if (Q("tp_noshop") != 1) {
                SetMission("tp_noshop", 1);
                Log("No shop in this mission - saved gold (" + Q(QV_PURSE) + "g) kept for later");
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
        if (target == 0 || Quest.Exists("DrSMoneyStart")) target = player;

        local p = Object.Create(arch);
        Object.SetName(p, "TP_Purse");
        Property.Set(p, "Loot", "Gold", carry);
        Property.Set(p, "Loot", "Gems", 0);
        Property.Set(p, "Loot", "Art", 0);
        try { Property.SetSimple(p, "GameName", "@LOOT: \"Gold: " + carry + "\nGems: 0\nGoods: 0\""); } catch (e) {}
        PutIn(p, target);
        Log("Gave saved gold: " + carry + "g (obj " + p + " -> " + target + ")");

        // The shop adds purses straight to your cash, so a line in the starting gear says
        // where the extra came from. It's removed when the mission starts.
        if (target != player) {
            try {
                local tz = Object.Named("Tulz");
                if (tz != 0) {
                    local l = Object.Create(tz);
                    Object.SetName(l, LABEL_NAME);
                    try { Property.SetSimple(l, "ModelName", Property.Get(arch, "ModelName")); } catch (e) {}
                    Property.SetSimple(l, "GameName", "@tpp: \"Saved gold: " + carry + "\"");
                    Property.SetSimple(l, "GameDesc", "@tpp: \"Gold you didn't spend before your last mission. It's included in your Cash total.\"");
                    PutIn(l, target);
                }
            } catch (e) { Log("ERROR making the saved-gold line: " + e); }
        }
    }

    function RemoveLabel()
    {
        local l = Object.Named(LABEL_NAME);
        if (l > 0) { Object.Destroy(l); Dbg("saved-gold line removed"); }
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
    local cfg = ::TPConfig.Load("[ThiefPurse]", ::TPConfig.Root(), "tp_purse.json");
    if ("settings" in cfg) ::TPConfig.Apply("[ThiefPurse]", ::TPPurse, ::TPPurse.SETTINGS, cfg.settings);
}

// Attached to Garrett by dbmods/tp_purse.dml (metaproperty TP_PurseMP).
class TPPurseCtl extends SqRootScript
{
    constructor()
    {
        // Runs after the mission loads (before the shop) and again when gameplay starts.
        try { ::TPPurse.PreShop(self); }
        catch (e) { ::TPPurse.Log("ERROR in PreShop: " + e); }
    }

    function Rec()
    {
        try { ::TPPurse.RecordLeftover(); }
        catch (e) { ::TPPurse.Log("ERROR in RecordLeftover: " + e); }
    }
    function OnBeginScript() { Rec(); SetOneShotTimer("TPPurseRec", 1.0); }   // delay in SECONDS
    function OnSim()         { if (message().starting) Rec(); }
    function OnTimer()       { if (message().name == "TPPurseRec") Rec(); }
}

::TPPurse.Log("Persistent Purse v" + ::TPPurse.VERSION + " loaded");
if (!::TPPurse.ENABLED) ::TPPurse.Log("switched off in the settings file");
