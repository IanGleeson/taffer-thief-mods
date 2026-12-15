// ============================================================================
//  Flash Mines  v1.1.3
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A brass mine with a frosted glass dome over a charge of flash powder. Throw
//  it like the game's own mine; once it comes to rest it ticks as it arms
//  (2 seconds), and after that anyone who comes within a few feet of it sets it
//  off: it goes up as a Flash Bomb, blinding everyone looking at it. Once
//  armed it can't be picked up again. It goes off for you too, once you've
//  stepped clear of it. (From Thief II.)
//
//  How: the mine itself only waits and watches. When someone comes near, it
//  drops a Flash Bomb on the spot, so the flash, its sound and the blinding are
//  the game's own.
//
//  Co-op (Taffer's Co-op): a thrown mine reaches the other player's game (the
//  co-op mod relays it). The host's game decides when any mine goes off (its
//  guards are the real ones, and both players set mines off); it tells the
//  other game, which flashes at the same spot and removes its copy.
//
//  Sold in the regular shop from Undercover (Thief II never sells them; they lie
//  in its last missions). With the Black Market mod it can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPFMine <- {

    VERSION = "1.1.3"
    TAG     = "FlashMines"   // log prefix
    ENABLED = true          // false: this part is switched off (settings file)

    // ---- settings file (config/tp_flashmines.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        armSeconds     = ["ARM", "num", 0, 60]
        triggerRadius  = ["RADIUS", "num", 0.5, 30]
        triggerHeight  = ["HEIGHT", "num", 0.5, 30]
        triggersOnYou  = ["ON_YOU", "bool"]
        armSound       = ["ARM_SOUND", "text"]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 175
    REGULAR_FROM  = 12       // campaign position: Undercover
    REGULAR_STACK = 2
    ARM           = 2.0      // seconds from coming to rest to armed
    RADIUS        = 4.0      // ft (across the floor): anyone this close sets it off...
    HEIGHT        = 4.0      // ...if no further than this above or below it
    ON_YOU        = true     // you set it off too, as the game's mines do
    ARM_SOUND     = "mine_arming"   // game sound as it arms ("" = none)
    BM_TIER = 3, BM_MIN = 1, BM_MAX = 2   // Black Market offer: tier, mines per offer
    DEBUG         = false

    ARCH  = "TP_FlashMine"
    MODEL = "tpfmine"        // obj/tpfmine.bin (+ obj/txt16/TPfmine.png)
    NAME  = "Flash Mine"
    DESC  = "A mine packed with flash powder. Once it has armed, anyone who comes near sets it off, and it blinds everyone looking at it, you included. It can't be picked up again once armed."

    QV_STOCKED = "tp_fmine_stocked"    // mission: regular shop stocked
    SHOP_NAME  = "TP_FMine_Shop"   // the regular shop's object
    SHOP_NOUN  = "flash mines"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    TICK       = 0.1
    REST_SPEED = 0.6         // ft/s: slower than this counts as at rest

    player = 0

    // ---- Archetype setup (the archetype itself is created by tp_flashmines.dml) --
    function EnsureArchetype()
    {
        // every load (SetupArch in tp_common.nut): model, shop entry, and thrown and landing like the game's mine
        local a = SetupArch("TPFlashMine", "Mine", ["PhysAttr", "PhysDims", "Class Tags", "FrobInfo", "InvType"]);
        if (a == 0) return false;
        Property.SetSimple(a, "CollisionType", 1);
        return true;
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- Watching --------------------------------------------------------------------
    // Who sets it off: anyone awake (people, beasts, the undead...) close enough, and you, once
    // you've been out of its reach since it armed (so your own mine doesn't go off at your feet).
    // Co-op: only the host's game decides, and the other player counts the same way you do.
    function Inside(o, mp)
    {
        local p = Object.Position(o), dx = p.x - mp.x, dy = p.y - mp.y;
        return dx * dx + dy * dy <= RADIUS * RADIUS && fabs(p.z - mp.z) <= HEIGHT;
    }
    function Near(mine, script)
    {
        if (::TPNet.Client()) return 0;
        local mp = Object.Position(mine), pairs = [[player, "fmClear"]];
        foreach (av in ::TPNet.Others()) pairs.append([av, "fmClearP" + av]);   // every other player (co-op, up to four)
        if (ON_YOU) foreach (pair in pairs) {
            local o = pair[0];
            if (o == 0 || !Object.Exists(o)) continue;
            local inside = Inside(o, mp);
            if (!script.IsDataSet(pair[1])) {
                if (!inside) { script.SetData(pair[1], 1); Dbg("mine " + mine + ": " + (o == player ? "you're" : "your partner is") + " clear of it"); }
                continue;
            }
            if (inside) return o;
        }
        // (the shared list, read as it is: distance first, and only one inside is asked whether it's awake)
        foreach (o in Objects("AI")) {
            if (o == mine || o == player || ::TPNet.IsOther(o) || !Object.Exists(o) || !Inside(o, mp)) continue;
            if (Awake(o)) return o;
        }
        return 0;
    }

    // A Flash Bomb dropped onto the spot bursts as the game's own does. (Dropped slowly: the co-op
    // mod only relays things moving faster than 8 ft/s, and each game makes its own flash.)
    function Flash(p)
    {
        local fa = Object.Named("Flashbomb");
        if (fa == 0) { Log("ERROR: no Flashbomb archetype"); return 0; }
        local fb = CreateAt(fa, vector(p.x, p.y, p.z + 0.4));
        try { Physics.SetVelocity(fb, vector(0, 0, -6)); } catch (e) { ::TPFMine.Quiet(e, __WHERE__); }
        return fb;
    }
    // Off it goes (and, in co-op, on the other player's game too: TPFMineBurst via the controller).
    function Burst(mine, who, script)
    {
        local p = Object.Position(mine);
        local fb = Flash(p);
        Dbg("mine " + mine + " set off by " + who + " (" + (who == player ? "you" : Object.GetName(Object.Archetype(who))) + "): flash bomb " + fb);
        if (::TPNet.On() && player != 0) script.SendMessage(player, "TPFMineNet", format("%d %.2f %.2f %.2f %d", mine, p.x, p.y, p.z, Engine.SimTime()));
        Object.Destroy(mine);
    }
    // Co-op: a mine went off on the host's game: flash here too, and take this game's copy away.
    function NetBurst(d)
    {
        local w = ::TPNet.Words(d);
        if (w.len() < 5 || !::TPNet.Fresh("fmine " + d)) return;
        local p = ::TPNet.Vec(w, 1), best = ::TPNet.NearestCopy(ARCH, p, 9.0);
        Flash(p);
        // (a client's own thrown mine can be a network copy the game won't destroy: then it's hidden)
        local gone = best == 0 || ::TPNet.RemoveCopy(best);
        Dbg("co-op: a mine went off on the host's game" + (best != 0 ? " (our copy " + best + (gone ? " gone)" : " hidden)") : ""));
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPFMine.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPFMine.TAG + "]", ::TPConfig.Root(), "tp_flashmines.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPFMine.TAG + "]", ::TPFMine, ::TPFMine.SETTINGS, cfg.settings);
    ::TPFMine.ApplyMarket();
}

// The family's lists: Black Market offers, Persistent Equipment (carries 2), Found in the Levels
// (weight 2, 1 or 2 at a time), and Weapon Wheel+'s tools wheel next to the Mine.
::TPFMine.RegisterTool(2, [2, 1, 2], { wheel = "tools", after = ["mine", "gasmine"], key = "tp_flashmine", works = [2, 2, 2],
    desc = "Once armed, anyone who comes near sets it off, and it blinds everyone looking at it." });

// On the mine (set by tp_flashmines.dml). State in its script data: fmState 0 carried or
// lying unused, 1 thrown and settling, 2 arming (fmArmAt = sim ms), 3 armed.
class TPFlashMineScript extends ::TPItemScript
{
    function OnBeginScript()
    {
        HearCollisions(true);
        if (Get("fmState", 0) > 0 && !InInventory()) StartChain("fmGen", "TPFMineTick", ::TPFMine.TICK);   // a saved game: carry on
    }
    function OnEndScript() { HearCollisions(false); }

    function OnPhysCollision()
    {
        if (Get("fmState", 0) != 0 || InInventory() || ::TPFMine.IsPlaced(self)) return;   // a find lying in the mission isn't thrown
        local other = message().collObj;
        if (::TPFMine.IsThrower(other)) return;   // leaving the thrower's hand (ours, or the partner's for their copy)
        SetData("fmState", 1);
        SetData("fmRest", 0);
        StartChain("fmGen", "TPFMineTick", ::TPFMine.TICK);
        ::TPFMine.Dbg("mine " + self + " landed");
    }

    // picked up again before it armed (or never thrown): back to a plain mine
    function OnContained()
    {
        base.OnContained();
        if (InInventory()) {
            foreach (k in ["fmState", "fmRest", "fmArmAt", "fmClear"]) if (IsDataSet(k)) ClearData(k);
            foreach (av in ::TPNet.Others()) if (IsDataSet("fmClearP" + av)) ClearData("fmClearP" + av);   // each other player's (review)
        }
    }

    function OnTimer()
    {
        local m = message();
        if (m.name != "TPFMineTick" || !ChainOK("fmGen", m.data)) return;
        local more = false;
        try { more = Tick(); } catch (e) { ::TPFMine.Log("ERROR: " + e); }
        if (more) SetOneShotTimer("TPFMineTick", ::TPFMine.TICK, m.data);
    }

    function Tick()
    {
        local T = ::TPFMine, state = Get("fmState", 0), now = Engine.SimTime();
        if (state == 0 || InInventory()) return false;
        if (state == 1) {                                     // settling
            local v = vector();
            try { Physics.GetVelocity(self, v); } catch (e) { ::TPFMine.Quiet(e, __WHERE__); }
            local n = (v.Length() < T.REST_SPEED) ? Get("fmRest", 0) + 1 : 0;
            SetData("fmRest", n);
            if (n < 3) return true;
            SetData("fmState", 2);
            SetData("fmArmAt", now + (T.ARM * 1000).tointeger());
            if (T.ARM_SOUND != "") try { Sound.PlaySchemaAtObject(self, Object.Named(T.ARM_SOUND), self); } catch (e) { T.Dbg("arm sound: " + e); }
            T.Dbg("mine " + self + " at rest: arming");
            return true;
        }
        if (state == 2) {
            if (now < Get("fmArmAt", now)) return true;
            SetData("fmState", 3);
            try { Property.Set(self, "FrobInfo", "World Action", 0); } catch (e) { ::TPFMine.Quiet(e, __WHERE__); }   // armed: can't be picked up
            T.Dbg("mine " + self + " armed");
            return true;
        }
        local who = T.Near(self, this);
        if (who == 0) return true;
        T.Burst(self, who, this);
        return false;
    }
}

// On the player (set by tp_flashmines.dml via metaproperty TP_FMineMP).
class TPFlashMineCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPFMine.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPFMine.player = self;
            if (!::TPFMine.EnsureArchetype()) ::TPFMine.Log("ERROR: archetype " + ::TPFMine.ARCH + " missing - is tp_flashmines.dml loaded?");
            ::TPFMine.StockRegular();
        } catch (e) { ::TPFMine.Log("ERROR: " + e); }
    }
    function OnBeginScript() { ::TPCommon.MissionLine(); ::TPFMine.player = self; }
    // co-op: tell the other game a mine went off (three times: a single message can be lost)
    function OnTPFMineNet() { ::TPNet.SendEvent(this, "TPFMineBurst", message().data); }
    function OnTimer() { if (message().name == "TPFMineBurst") ::TPNet.Send("TPFMineBurst", message().data); }
}

// On every avatar (tp_flashmines.dml puts it on the "Avatar" archetype): a mine went off on the host's game.
class TPFMineNet extends SqRootScript
{
    function OnTPFMineBurst() { try { ::TPFMine.NetBurst(message().data); } catch (e) { ::TPFMine.Log("ERROR (co-op burst): " + e); } }
}

try { ::TPFMine.EnsureArchetype(); } catch (e) { ::TPFMine.Quiet(e, __WHERE__); }
::TPFMine.Log("Flash Mines v" + ::TPFMine.VERSION + " loaded");
if (!::TPFMine.ENABLED) ::TPFMine.Log("switched off in the settings file");
