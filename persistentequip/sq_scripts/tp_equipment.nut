// ============================================================================
//  Persistent Equipment  v1.1.4
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  Most (all but the fence's cut, fenceCut) of the arrows, potions and tools you finish a mission with are in the next
//  mission's starting gear, in place of the mission's own (or, with
//  missionGear on, added to them).
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPEquip <- {

    VERSION = "1.1.4"
    TAG     = "PersistentEquipment"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_equipment.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled     = ["ENABLED", "bool"]
        fenceCut    = ["FENCE_CUT", "int", 0, 100]
        capItems    = ["CAP_ITEMS", "bool"]
        missionGear = ["MISSION_GEAR", "bool"]
        itemCaps    = ["CFG_CAPS", "table"]
        holdItemsIn = ["CFG_HOLD", "list"]
        noItemsFrom = ["CFG_SKIP", "list"]
        debug       = ["DEBUG", "bool"]
    }

    // ---- Settings ----------------------------------------------------------
    FENCE_CUT = 40      // % of each item the fence keeps, rounded in your favour (a single one is always returned at 50 or less)
    CAP_ITEMS = false   // true: at most Caps()[arch] of each item carries over
    MISSION_GEAR = false // false: the mission's own listed items are taken out of the starting
                         // gear once the counts come from a mission played with this part
                         // (even if you used everything up); true: kept
    DEBUG     = false   // verbose logging

    // The items that carry over (archetype names) and the most of each that does when
    // CAP_ITEMS is on. Every Taffer's Tools item is listed here so the settings file shows them
    // all; a tool missing from the list still carries, with the limit it registers (Caps()).
    // Anything else (keys, quest items, loot, the sword...) never does.
    ITEM_CAPS = {
        Broadhead = 20, Water = 8, FireArr = 4, EarthArrow = 4, GasArrow = 2, Noise = 3,
        RopeArrow = 4, Flashbomb = 4, Mine = 3, GasMine = 2, HealingPotion = 3,
        AirPotion = 2, SpeedPotion = 2, HolyH2O = 2,
        TP_SleepDart = 6, TP_SmokeBomb = 3, TP_FlareArrow = 4, TP_DecoyBell = 3,
        TP_MarkDart = 8, TP_SlowFall = 2, TP_VineArrow = 4, TP_GlassEye = 1,
        TP_FlashMine = 2, TP_Flare = 4, TP_InvisPotion = 1, TP_ScoutOrb = 2,
        TP_GraveDust = 2, TP_BlessedOil = 3, TP_Votive = 2, TP_Bait = 3
    }
    // Missions (campaign positions) where carried items aren't given: they wait for the next
    // mission, and whatever you finish this one with is added to them.
    HOLD_POS = [14]      // Escape! (you start it with nothing)
    // Missions whose leftovers aren't carried (Training's practice kit).
    SKIP_POS = [1]       // A Keeper's Training

    QV_ITEMS = "tp_ic_"     // campaign: + archetype = how many carry to the next mission
    QV_BASE  = "tp_ib_"     // mission:  + archetype = held over from before (HOLD missions)
    QV_GIVEN = "tp_igiven"  // mission:  carried items handled (given or held)
    QV_REC   = "tp_irec"    // campaign: 1 = the counts come from a mission played with this part
    QV_IN    = "tp_iin_"    // mission:  + archetype = brought into a noItemsFrom mission (for Owned)
    LABEL_NAME = "TP_EquipLabel"   // the "Fence's cut of gear: N%" line in the shop's starting gear

    KNOWN = []           // every item name ever listed (defaults + settings), for resetting counts

    // ---- Utilities (the shared ones are in tp_common.nut) ----
    function In(list, v) { foreach (x in list) if (x == v) return true; return false; }
    function Holding()  { return In(HOLD_POS, MissionPos()); }
    function Skipping() { return In(SKIP_POS, MissionPos()); }

    function Count(o) { return Property.Possessed(o, "StackCount") ? Property.Get(o, "StackCount") : 1; }

    // Which listed item an object is (its archetype, or the nearest listed one it inherits
    // from), or null. Worked out once per archetype (itemOf: archetype id -> name or null),
    // until the list changes (a tool registering).
    itemOf = {}
    function ItemOf(o)
    {
        local arch = Object.Archetype(o), list = Caps();
        if (arch in itemOf) return itemOf[arch];
        local n = Object.GetName(arch), best = null, bestObj = 0;
        if (n in list) best = n;
        else foreach (a, _ in list) {
            local ao = Id(a);
            if (ao == 0 || !Object.InheritsFrom(arch, ao)) continue;
            if (best == null || Object.InheritsFrom(ao, bestObj)) { best = a; bestObj = ao; }
        }
        itemOf[arch] <- best;
        return best;
    }

    // The items that carry over: ITEM_CAPS (defaults + settings) plus any tool that registers
    // itself in ::TPItemRegistry with a carry limit (so a new tool needs no change here).
    // Names set to 0 in itemCaps (NO_CARRY) never carry.
    NO_CARRY = {}
    caps = null
    capsFrom = -1
    function Caps()
    {
        local reg = ("TPItemRegistry" in getroottable()) ? ::TPItemRegistry : {};
        if (caps != null && capsFrom == reg.len()) return caps;
        caps = clone ITEM_CAPS; capsFrom = reg.len(); itemOf = {};
        foreach (a, r in reg) {
            if ((a in caps) || (a in NO_CARRY)) continue;
            // the settings file may spell a tool's name in another case: the tool's own spelling counts
            local other = null, low = a.tolower();
            foreach (k, _ in caps) if (k.tolower() == low) { other = k; break; }
            if (other != null) { caps[a] <- caps[other]; delete caps[other]; continue; }
            foreach (k, _ in NO_CARRY) if (k.tolower() == low) { other = k; break; }
            if (other != null || !("carry" in r) || r.carry <= 0) continue;
            caps[a] <- r.carry;
            if (KNOWN.find(a) == null) KNOWN.append(a);
        }
        return caps;
    }

    // A tool whose part is switched off in its settings file: its count is kept, as for a
    // missing mod. Every tool says so in ::TPItemRegistry (it registers even when off).
    function SwitchedOff(a)
    {
        return ("TPItemRegistry" in getroottable()) && (a in ::TPItemRegistry)
            && ("enabled" in ::TPItemRegistry[a]) && !::TPItemRegistry[a].enabled;
    }

    function ZeroAll()
    {
        Caps();                                       // (adds registered tools to KNOWN)
        foreach (a in KNOWN) if (Q(QV_ITEMS + a) != 0) SetCampaign(QV_ITEMS + a, 0);
        if (Q(QV_REC) != 0) SetCampaign(QV_REC, 0);
    }

    // How many of an item come into this mission: what you finished the last one with, less the
    // fence's cut (rounded in your favour), then the cap. Worked out from the stored count every time, never
    // written back, so a save load or restart can't take the share twice.
    function Incoming(a)
    {
        local n = (Q(QV_ITEMS + a) * (100 - FENCE_CUT) + 50) / 100;
        if (CAP_ITEMS && n > Caps()[a]) n = Caps()[a];
        return n;
    }

    // The "Fence's cut of gear" line: a label-only object in the start point (the shop lists its name).
    function MakeLabel(target)
    {
        try {
            local tz = Object.Named("Tulz");
            if (tz == 0 || Object.Named(LABEL_NAME) != 0) return;
            local l = Object.Create(tz);
            Object.SetName(l, LABEL_NAME);
            try { Property.SetSimple(l, "ModelName", Property.Get(Object.Named("Broadhead"), "ModelName")); } catch (e) { ::TPEquip.Quiet(e, __WHERE__); }
            Property.SetSimple(l, "GameName", "@tpe: \"Fence's cut of gear: " + FENCE_CUT + "%\"");
            Property.SetSimple(l, "GameDesc", "@tpe: \"The fence keeps " + FENCE_CUT + "% of the arrows, potions"
                + " and tools you finished your last mission with, for holding them between jobs. Each count is"
                + " rounded in your favour, so a single one comes back. Your starting gear is what's left.\"");
            PutIn(l, target);
        } catch (e) { Log("ERROR making the fence's-cut line: " + e); }
    }

    function RemoveLabel()
    {
        local l = Object.Named(LABEL_NAME);   // in Garrett's inventory by now (as the purse's line)
        if (l == 0) return;
        Object.Destroy(l);
        Dbg("fence's-cut line removed");
    }

    // ---- Mission load (before the shop) ----------------------------------------
    function GiveItems(player)
    {
        if (Q(QV_GIVEN) == 1) return;                  // given already (or a save load)
        SetMission(QV_GIVEN, 1);
        if (!ENABLED) { ZeroAll(); return; }          // switched off: items reset, as in the original game
        if (Holding()) {
            local held = "";
            foreach (a, _ in Caps()) {
                local n = Q(QV_ITEMS + a);
                if (n > 0) { SetMission(QV_BASE + a, n); held += " " + n + "x " + a; }
            }
            Log("Carried items wait for the next mission:" + (held == "" ? " none" : held));
            return;
        }

        // Into the start point, beside the mission's own gear, so the shop shows them. Only once
        // the shop is over (the game has set DrSMoneyStart and handed the start point's things to
        // Garrett) do they go to him.
        local target = FindStartPoint();
        if (target == 0 || Quest.Exists("DrSMoneyStart")) target = player;

        // missionGear off: the mission's own arrows, potions and tools go, so you have only what
        // you brought (and what you buy). Not when nothing was brought from a mission played with
        // this part (a new campaign's first mission, or after Training / a noItemsFrom mission),
        // and only from the start point: gear already in Garrett's hands is never touched.
        if (!MISSION_GEAR && target != player && Q(QV_REC) == 1) {
            local removed = "";
            foreach (o in Contents(target)) {
                local a = ItemOf(o);
                if (a == null) continue;
                removed += " " + Count(o) + "x " + a;
                try { Container.Remove(o, target); Object.Destroy(o); }   // out of the container first
                catch (e) { Log("ERROR removing " + a + ": " + e); }
            }
            Log("Mission's own gear removed:" + (removed == "" ? " none" : removed));
        }

        local have = {};                              // stacks already there, by item
        foreach (o in Contents(target)) {
            local a = ItemOf(o);
            if (a != null && !(a in have) && (Property.Possessed(o, "StackCount") || Stacks(Object.Archetype(o)))) have[a] <- o;
        }
        local given = "";
        foreach (a, _ in Caps()) {
            local n = Incoming(a);
            if (n <= 0) continue;
            local ao = Id(a);
            if (ao == 0) { Log(n + "x " + a + " kept for later (that mod isn't loaded)"); continue; }
            if (SwitchedOff(a)) { Log(n + "x " + a + " kept for later (switched off in its settings)"); continue; }
            try {
                if (a in have) {
                    Property.SetSimple(have[a], "StackCount", Count(have[a]) + n);
                } else if (Stacks(ao)) {                      // (arrows: StackCount set on the object)
                    local o = Object.Create(ao);
                    Property.SetSimple(o, "StackCount", n);
                    PutIn(o, target);
                } else {
                    for (local i = 0; i < n; i++) PutIn(Object.Create(ao), target);
                }
                given += " " + n + "x " + a;
            } catch (e) { Log("ERROR giving " + a + ": " + e); }
        }
        if (given != "") Log("Carried items (fence's cut " + FENCE_CUT + "%):" + given + " (-> " + target + ")");
        // A line in the shop's starting gear gives the share kept, when the counts come from
        // a mission played with this part. It's removed when the mission starts.
        if (target != player && Q(QV_REC) == 1 && !Skipping() && FindStore() != 0) MakeLabel(target);
        // This mission's leftovers don't carry over (what you brought is used up here).
        if (Skipping()) {
            foreach (a, _ in Caps()) { local n = Incoming(a); if (n > 0) SetMission(QV_IN + a, n); }
            ZeroAll();
            Log("Nothing from this mission carries over");
        }
    }

    // How many of an item the player brings into this mission from the last one (other mods
    // use this before the shop, e.g. the Glass Eye isn't sold or found while you have one).
    // In a holdItemsIn mission: how many are held for the next one.
    function Owned(a)
    {
        if (!ENABLED || !(a in Caps())) return 0;
        if (Holding()) return Q(QV_GIVEN) == 1 ? Q(QV_BASE + a) : Q(QV_ITEMS + a);
        if (Skipping()) return (Q(QV_GIVEN) == 1) ? Q(QV_IN + a) : Incoming(a);   // zeroed once given
        return Incoming(a);
    }

    // ---- During the mission: whatever the player holds now (plus anything held over) ----
    function RecordItems(player)
    {
        if (!ENABLED || Skipping() || player == 0) return;
        local now = {};
        foreach (o in Contents(player)) {
            local a = ItemOf(o);
            if (a != null) now[a] <- ((a in now) ? now[a] : 0) + Count(o);
        }
        local changed = "";
        foreach (a, _ in Caps()) {
            if (Id(a) == 0 || SwitchedOff(a)) continue;   // mod not loaded or switched off: keep its count
            local v = Q(QV_BASE + a) + ((a in now) ? now[a] : 0);
            if (Q(QV_ITEMS + a) != v) { SetCampaign(QV_ITEMS + a, v); changed += " " + a + "=" + v; }
        }
        if (Q(QV_REC) != 1) SetCampaign(QV_REC, 1);
        if (changed != "") Dbg("items carried:" + changed);
    }
};

//@include tp_config.nut
//@include tp_common.nut
::TPEquip.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPEquip.TAG + "]", ::TPConfig.Root(), "tp_equipment.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPEquip.TAG + "]", ::TPEquip, ::TPEquip.SETTINGS, cfg.settings);
    local T = ::TPEquip;
    foreach (a, _ in T.ITEM_CAPS) T.KNOWN.append(a);
    if ("CFG_CAPS" in T) {                         // { "Water": 8, ... } (0 = never carried)
        // Names spelt as listed first, then those in another case ("water"): the player's own
        // file is laid over the mod's, so a name in another case is theirs, and it wins.
        foreach (exact in [true, false]) foreach (a, n in T.CFG_CAPS) {
            if (typeof a != "string" || a.len() == 0 || a[0] == '_') continue;
            if ((T.KNOWN.find(a) != null) != exact) continue;
            if (typeof n != "integer" || n < 0) { T.Log("settings: itemCaps \"" + a + "\" needs a whole number, 0 or more - ignored"); continue; }
            local name = a;                        // use the listed spelling whatever the case
            if (!exact) foreach (k in T.KNOWN) if (k.tolower() == a.tolower()) { name = k; break; }
            if (name == a && T.KNOWN.find(a) == null) {
                T.Log("settings: itemCaps \"" + a + "\" isn't one of the listed items - added as a new one (check the spelling)");
                T.KNOWN.append(a);
            }
            if (n == 0) { if (name in T.ITEM_CAPS) delete T.ITEM_CAPS[name]; T.NO_CARRY[name] <- true; }
            else { T.ITEM_CAPS[name] <- n; if (name in T.NO_CARRY) delete T.NO_CARRY[name]; }
        }
    }
    foreach (pair in [["CFG_HOLD", "HOLD_POS", "holdItemsIn"], ["CFG_SKIP", "SKIP_POS", "noItemsFrom"]]) {
        if (!(pair[0] in T)) continue;
        local out = [];
        foreach (m in T[pair[0]]) {
            local p = ::TPConfig.Mission(m);
            if (p > 0) out.append(p); else T.Log("settings: " + pair[2] + " - unknown mission " + m + " - ignored");
        }
        T[pair[1]] = out;
    }
}

// Attached to Garrett by dbmods/tp_equipment.dml (metaproperty TP_EquipMP).
class TPEquipCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPEquip.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        // Runs after the mission loads (before the shop) and again when gameplay starts.
        try { ::TPEquip.GiveItems(self); }
        catch (e) { ::TPEquip.Log("ERROR giving items: " + e); }
        if (Quest.Exists("DrSMoneyStart")) {                     // the shop is over
            try { ::TPEquip.RemoveLabel(); }
            catch (e) { ::TPEquip.Log("ERROR removing the fence's-cut line: " + e); }
        }
    }

    function RecItems()
    {
        try { ::TPEquip.RecordItems(self); }
        catch (e) { ::TPEquip.Log("ERROR in RecordItems: " + e); }
    }

    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        if (Quest.Exists("DrSMoneyStart")) {                     // the shop is over
            try { ::TPEquip.RemoveLabel(); }
            catch (e) { ::TPEquip.Log("ERROR removing the fence's-cut line: " + e); }
        }
        local chain = (IsDataSet("itemChain") ? GetData("itemChain") : 0) + 1;
        SetData("itemChain", chain);
        SetOneShotTimer("TPEquipRec", 1.0, chain);                // delay in SECONDS
    }
    function OnSim()
    {
        if (!message().starting) RecItems();                      // the mission is ending
    }
    function OnTimer()
    {
        local m = message();
        if (m.name == "TPEquipRec" && m.data == GetData("itemChain")) {
            RecItems();
            SetOneShotTimer("TPEquipRec", 1.0, m.data);
        }
    }
}

::TPEquip.Log("Persistent Equipment v" + ::TPEquip.VERSION + " loaded");
if (!::TPEquip.ENABLED) ::TPEquip.Log("switched off in the settings file");
