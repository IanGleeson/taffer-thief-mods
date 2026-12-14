// ============================================================================
//  Item Looks  v1.0.1   (part of Taffer's Visuals)
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  The Rope Arrow gets a coil of rope round its shaft (obj/tpropear.bin, made by
//  tools/make_rope_arrow.py from the remaster's own arrow model), the way
//  Weapon Wheel+ draws it. The arrow part keeps the remaster's material by name
//  (ND-arrow, from its built-in ThiefEE package): without that package loaded
//  the game's plain arrow is kept.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPLooks <- {

    VERSION = "1.0.1"
    TAG     = "ItemLooks"
    ENABLED = true

    // ---- settings file (config/tp_itemlooks.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled   = ["ENABLED", "bool"]
        ropeArrow = ["ROPE_ARROW", "bool"]
        debug     = ["DEBUG", "bool"]
    }
    ROPE_ARROW = true
    DEBUG      = false

    ROPE_ARCH  = "RopeArrow"
    ROPE_MODEL = "tpropear"     // obj/tpropear.bin
    GAME_MODEL = "arrow"        // the game's own (the Rope Arrow's ModelName)

    function IsFanMission()
    {
        try { local s = string(); Version.GetCurrentFM(s); return s.tostring() != ""; } catch (e) { ::TPLooks.Quiet(e, __WHERE__); }
        return false;
    }

    // Every load: a saved game restores the archetype as it was when saved. The coil goes on only in
    // the original missions; the game's model is put back only where the coil was ours, so a fan
    // mission's own Rope Arrow model (or another mod's) is left as it is.
    function Apply()
    {
        local a = Object.Named(ROPE_ARCH);
        if (a == 0) return;
        local remastered = "ND" in getroottable();             // the remaster's ThiefEE models are loaded
        local fm = IsFanMission(), now = "";
        try { now = Property.Get(a, "ModelName"); } catch (e) { ::TPLooks.Quiet(e, __WHERE__); }
        local want = (ENABLED && ROPE_ARROW && remastered && !fm) ? ROPE_MODEL : GAME_MODEL;
        if (now == want || (want == GAME_MODEL && now != ROPE_MODEL)) return;
        Property.SetSimple(a, "ModelName", want);
        Dbg("Rope Arrow model " + now + " -> " + want + (fm ? " (a fan mission)" : remastered ? "" : " (the remaster's models aren't loaded)"));
    }
    applied = false
};

//@include tp_config.nut
//@include tp_common.nut
::TPLooks.setdelegate(::TPCommon);   // shared helpers (Log, Dbg...)
{
    local cfg = ::TPConfig.Load("[" + ::TPLooks.TAG + "]", ::TPConfig.Root(), "tp_itemlooks.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPLooks.TAG + "]", ::TPLooks, ::TPLooks.SETTINGS, cfg.settings);
}

// On the player (tp_itemlooks.dml): after the mission or saved game has loaded (every script is in
// by then, so the remaster's package can be seen). The player's constructors run many times while a
// mission starts; once is enough.
class TPLooksCtl extends SqRootScript
{
    constructor()
    {
        if (::TPLooks.applied) return;
        ::TPLooks.applied = true;
        try { ::TPLooks.Apply(); } catch (e) { ::TPLooks.Log("ERROR: " + e); }
    }
}

::TPLooks.Log("Item Looks v" + ::TPLooks.VERSION + " loaded");
if (!::TPLooks.ENABLED) ::TPLooks.Log("switched off in the settings file");
