// ============================================================================
//  Flares  v1.0.3
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A short red flare. Use one and it lights in your hand: it lights the room
//  round you (and you, so the light gem shows it). Use it again to throw it,
//  and it lights wherever it lands. It burns for 20 seconds either way, and a
//  thrown one can be picked up again while it burns. (From Thief II.)
//
//  How: a burning flare is a grenade of our own, thrown by the game. In your
//  hand, a light with no body rides along with you; thrown, the flare is the
//  light itself, with sparks and the hiss of a torch.
//
//  Co-op (Taffer's Co-op): a thrown flare reaches the other player's game (the
//  co-op mod relays it) and burns there too. While you hold one, your avatar
//  on the other game carries the same light, so the host's guards see you by
//  it.
//
//  Sold in the regular shop from Lord Bafford's Manor. With the Black Market
//  mod they can be offered earlier.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPHFlare <- {

    VERSION = "1.0.3"
    TAG     = "Flares"     // log prefix
    ENABLED = true         // false: this part is switched off (settings file)

    // ---- settings file (config/tp_flares.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled         = ["ENABLED", "bool"]
        price           = ["PRICE", "int", 0, 100000]
        shopFrom        = ["REGULAR_FROM", "mission"]
        shopStack       = ["REGULAR_STACK", "int", 0, 99]
        seconds         = ["SECONDS", "num", 1, 600]
        heldBrightness  = ["HELD_LIT", "int", 0, 2000]
        heldRadius      = ["HELD_RAD", "num", 1, 100]
        thrownBrightness = ["WORLD_LIT", "int", 0, 2000]
        thrownRadius    = ["WORLD_RAD", "num", 1, 100]
        flicker         = ["FLICKER", "num", 0, 1]
        lightHue        = ["HUE", "num", 0, 1]
        lightSaturation = ["SAT", "num", 0, 1]
        sparks          = ["SPARKS", "text"]
        sound           = ["SOUND", "text"]
        lightSound      = ["LIGHT_SOUND", "text"]
        name            = ["NAME", "text"]
        description     = ["DESC", "text"]
        blackMarket     = ["CFG_BM", "table"]
        debug           = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 25
    REGULAR_FROM  = 2        // campaign position: Lord Bafford's Manor
    REGULAR_STACK = 4
    SECONDS       = 20.0     // how long one burns (Thief II: about 17)
    HELD_LIT      = 500      // light of a flare in your hand (SelfLit) ...
    HELD_RAD      = 20.0     // ... and how far it reaches (ft)
    WORLD_LIT     = 500      // light of a thrown flare ...
    WORLD_RAD     = 24.0     // ... and its reach (ft)
    FLICKER       = 0.12     // how much the light wavers (0 = steady)
    HUE           = 0.05     // light colour: 0 red, 0.08 orange, 0.17 yellow, 0.33 green, 0.67 blue ...
    SAT           = 0.8      // ... and how strong the colour is (0 = white)
    SPARKS        = "SparkShower"   // sparks from a thrown flare ("" = none)
    SOUND         = "torch_flame"   // the hiss of a thrown flare ("" = none)
    LIGHT_SOUND   = "garfire_sm"    // played as you light one ("" = none)
    BM_TIER = 1, BM_MIN = 2, BM_MAX = 4   // Black Market offer: tier, flares per offer
    DEBUG         = false

    ARCH      = "TP_Flare"
    LIT_ARCH  = "TP_LitFlare"
    GLOW_ARCH = "TP_FlareGlow"
    MODEL     = "tphflare"   // obj/tphflare.bin (+ obj/txt16/TPhflare.png)
    NAME      = "Flare"
    DESC      = "A short red flare. Use it to light it: it lights the room round you, and you with it. Use it again to throw it. It burns for {time}."
    // the description's {time}, from the settings (Fill in tp_common.nut)
    function TextValues() { return { time = TimeWords(SECONDS) }; }
    LIT_NAME  = "Burning Flare"
    LIT_DESC  = "Use it to throw it. It lights wherever it lands until it burns out, and you can pick it up again."

    QV_STOCKED = "tp_hflare_stocked"   // mission: regular shop stocked
    SHOP_NAME  = "TP_HFlare_Shop"   // the regular shop's object
    SHOP_NOUN  = "flares"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")
    TICK       = 0.1
    GUTTER     = 1.5         // seconds it dims over before going out
    GLOW_AT    = [0.9, -0.5, 0.4]       // the light in your hand: ft ahead, to the right, up (from your middle)

    player = 0

    // ---- Archetype setup (the archetypes themselves are created by tp_flares.dml) ----
    function EnsureArchetypes()
    {
        local a = Object.Named(ARCH), l = Object.Named(LIT_ARCH);
        if (a == 0 || l == 0) return false;
        // every load: a saved game restores the archetypes as they were when saved
        Property.SetSimple(a, "ModelName", MODEL);
        SetShopProps(a);                   // name, description (with its price) and price
        Property.SetSimple(a, "CombineType", "TPFlare");
        try { Property.Set(a, "FrobInfo", "World Action", 1); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); }
        try { Property.Set(a, "FrobInfo", "Inv Action", 2); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); }
        Property.SetSimple(l, "ModelName", MODEL);
        Property.SetSimple(l, "GameName", "@tp: \"" + Quote(LIT_NAME) + "\"");
        Property.SetSimple(l, "GameDesc", "@tp: \"" + Quote(LIT_DESC) + "\"");
        local fb = Object.Named("Flashbomb");     // thrown like a Flash Bomb
        try { if (fb != 0 && Property.Possessed(fb, "PhysAttr")) Property.CopyFrom(l, "PhysAttr", fb); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); }
        try { Property.Set(l, "PhysAttr", "Elasticity", 0.25); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); }
        Property.SetSimple(l, "CollisionType", 1);
        DbgOnce("archetype", "archetypes configured");
        return true;
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- Lighting one ------------------------------------------------------------
    function Light(flare)
    {
        local p = player;
        if (p == 0 || !Object.Exists(p)) p = Object.Named("Player");
        if (p == 0) { Log("ERROR: no player"); return; }
        local la = Object.Named(LIT_ARCH);
        if (la == 0) { Log("ERROR: no " + LIT_ARCH + " archetype"); return; }
        local lit = Object.Create(la);          // (it starts burning as its script starts)
        PutIn(lit, p);
        try { DarkUI.InvSelect(lit); } catch (e) { Dbg("select: " + e); }
        TakeOne(flare);
        if (LIGHT_SOUND != "") try { Sound.PlaySchemaAmbient(p, LIGHT_SOUND); } catch (e) { Dbg("light sound: " + e); }
        Dbg("lit flare " + lit);
    }

    // A light with no body, carried with the player (the engine moves it every frame).
    function MakeGlow(p)
    {
        local a = Object.Named(GLOW_ARCH);
        if (a == 0) return 0;
        local g = CreateAt(a, Object.Position(p));
        if (!Glow(g, 0, HELD_RAD, HUE, SAT)) Log("ERROR: couldn't give the flare's light its brightness and colour");
        if (Attach(g, p, vector(GLOW_AT[0], -GLOW_AT[1], GLOW_AT[2])) == 0) Log("ERROR: couldn't attach the flare's light to " + p + ": " + ::TPCommon.attachWhy);
        return g;
    }
    // What a held flare's light rides (0: nothing).
    function GlowRides(g)
    {
        local l = 0;
        try { l = Link.GetOne(LinkTools.LinkKindNamed("DetailAttachement"), g, 0); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); }
        return l == 0 ? 0 : sLink(l).dest;
    }
    // g, if it is still a held flare's light riding o (an id kept in script data may since have gone,
    // or been given to something else); 0 if not.
    function GlowOn(g, o)
    {
        local a = Object.Named(GLOW_ARCH);
        if (g == 0 || a == 0 || !Object.Exists(g) || !Object.InheritsFrom(g, a)) return 0;
        return GlowRides(g) == o ? g : 0;
    }
    // A saved game was loaded: lights left from before go. Our own stays while we hold a burning
    // flare; the partner's avatar gets a new one from their next message (a co-op load can make
    // their avatar again, leaving the old light on nothing).
    function SweepGlows()
    {
        local holding = Holding(), n = 0;
        foreach (g in Objects(GLOW_ARCH)) {
            if (!Object.Exists(g) || (holding && GlowRides(g) == player)) continue;
            try { Object.Destroy(g); n++; } catch (e) { Log("ERROR: couldn't remove an old flare light: " + e); }
        }
        if (n > 0) Dbg("removed " + n + " flare light(s) left from before the load");
    }
    // Its light the colour of a flare (red-orange) rather than white.
    function Tint(o)
    {
        try {
            if (!Property.Possessed(o, "LightColor")) Property.Add(o, "LightColor");
            Property.Set(o, "LightColor", "hue", HUE.tofloat());
            Property.Set(o, "LightColor", "saturation", SAT.tofloat());
        } catch (e) { Log("ERROR: couldn't colour the flare's light: " + e); }
    }
    function Holder(o)
    {
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), 0, o)) return sLink(l).source;
        return 0;
    }
    function Wobble() { return 1.0 + FLICKER * (Data.RandFlt0to1() * 2.0 - 1.0); }

    // ---- Co-op -------------------------------------------------------------------------
    // Every second: whether we hold a burning flare ("TPFlareHeld 1"; "0" for a few seconds after).
    // The other game lights our avatar while "1" keeps coming (and puts it out 3 s after it stops).
    netOff = 0
    function Holding()
    {
        local la = Object.Named(LIT_ARCH);
        if (la == 0 || player == 0) return false;
        foreach (l in Link.GetAll(LinkTools.LinkKindNamed("Contains"), player, 0)) if (Object.InheritsFrom(sLink(l).dest, la)) return true;
        return false;
    }
    function NetReport()
    {
        if (!::TPNet.On()) return;
        if (Holding()) { ::TPNet.Send("TPFlareHeld", "1"); netOff = 3; }
        else if (netOff > 0) { ::TPNet.Send("TPFlareHeld", "0"); netOff--; }
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPHFlare.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
{
    local cfg = ::TPConfig.Load("[" + ::TPHFlare.TAG + "]", ::TPConfig.Root(), "tp_flares.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPHFlare.TAG + "]", ::TPHFlare, ::TPHFlare.SETTINGS, cfg.settings);
    ::TPHFlare.ApplyMarket();
}

// The family's lists: Black Market offers, Persistent Equipment (carries 4), Found in the Levels
// (weight 2, 2 to 4 at a time), and Weapon Wheel+'s tools wheel next to the Flash Bomb (a burning
// one in your hand is picked first, so the wheel throws it).
::TPHFlare.RegisterTool(4, [2, 2, 4], { wheel = "tools", after = ["flashbomb"], key = "tp_flare",
    arch = [::TPHFlare.LIT_ARCH, ::TPHFlare.ARCH],
    desc = "Use it to light it, and again to throw it. It burns for {time}." });

// On a flare in your pack (set by tp_flares.dml): using it lights one.
class TPFlareScript extends ::TPItemScript
{
    function OnFrobInvEnd() { try { ::TPHFlare.Light(self); } catch (e) { ::TPHFlare.Log("ERROR: " + e); } }
}

// On a burning flare. Script data: lfUntil (sim ms it goes out), lfGlow (the light in your hand),
// lfSparks, lfSound (1 while its hiss plays), lfGen (timer chain).
class TPLitFlareScript extends ::TPItemScript
{
    // every burning flare burns from when it's made (and on after a saved game is loaded)
    function OnBeginScript()
    {
        if (!IsDataSet("lfUntil")) SetData("lfUntil", Engine.SimTime() + (::TPHFlare.SECONDS * 1000).tointeger());
        if (IsDataSet("lfSound")) ClearData("lfSound");     // a saved game keeps the mark but not the sound: the next tick starts it again
        StartChain("lfGen", "TPLitFlareTick", ::TPHFlare.TICK);
    }
    // taken away any other way than burning out: its light and sparks go with it
    function OnDestroy()
    {
        try { Glow(false, 0); Own(false, 0); } catch (e) { ::TPHFlare.Log("ERROR: " + e); }
        base.OnDestroy();
    }
    function OnTimer()
    {
        local m = message();
        if (m.name != "TPLitFlareTick" || !ChainOK("lfGen", m.data)) return;
        local more = false;
        try { more = Tick(); } catch (e) { ::TPHFlare.Log("ERROR: " + e); }
        if (more) SetOneShotTimer("TPLitFlareTick", ::TPHFlare.TICK, m.data);
    }

    function Glow(on, lit)
    {
        local T = ::TPHFlare, g = Get("lfGlow", 0);
        if (g != 0 && !Object.Exists(g)) g = 0;
        if (!on) { if (g != 0) Object.Destroy(g); if (IsDataSet("lfGlow")) ClearData("lfGlow"); return; }
        if (g == 0) { g = T.MakeGlow(T.player); SetData("lfGlow", g.tointeger()); }
        if (g != 0) { Property.SetSimple(g, "SelfLit", lit); Property.SetSimple(g, "SelfLitRad", T.HELD_RAD); }
    }
    function Own(on, lit)
    {
        local T = ::TPHFlare;
        if (!on) {
            if (Property.Possessed(self, "SelfLit")) Property.Remove(self, "SelfLit");
            local sp = Get("lfSparks", 0);
            if (sp != 0 && Object.Exists(sp)) Object.Destroy(sp);
            if (IsDataSet("lfSparks")) ClearData("lfSparks");
            if (IsDataSet("lfSound")) { try { Sound.HaltSchema(self, T.SOUND); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); } ClearData("lfSound"); }
            return;
        }
        if (!Property.Possessed(self, "SelfLit")) { Property.Add(self, "SelfLit"); T.Tint(self); }
        if (!Property.Possessed(self, "SelfLitRad")) Property.Add(self, "SelfLitRad");
        Property.SetSimple(self, "SelfLit", lit);
        Property.SetSimple(self, "SelfLitRad", T.WORLD_RAD);
        if (T.SPARKS != "" && Get("lfSparks", 0) == 0) {
            local a = Object.Named(T.SPARKS);
            if (a != 0) {
                local sp = T.CreateAt(a, Object.Position(self));
                SetData("lfSparks", sp.tointeger());
                T.Attach(sp, self, vector(0.33, 0, 0));
            }
        }
        if (T.SOUND != "" && !IsDataSet("lfSound")) {
            local s = Object.Named(T.SOUND);
            if (s != 0) try { Sound.PlaySchemaAtObject(self, s, self); SetData("lfSound", 1); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); }
        }
    }

    function Tick()
    {
        local T = ::TPHFlare, now = Engine.SimTime();
        local left = (GetData("lfUntil") - now) / 1000.0;
        if (left <= 0) { BurnOut(); return false; }
        local k = (left < T.GUTTER) ? (left / T.GUTTER) * (left / T.GUTTER) : 1.0;
        local h = T.Holder(self);
        if (h != 0 && h == T.player) {                       // in your hand
            Own(false, 0);
            Glow(true, (T.HELD_LIT * k * T.Wobble()).tointeger());
        } else if (h != 0) {                                 // put away somewhere: dark
            Own(false, 0);
            Glow(false, 0);
        } else {                                             // lying (or flying) in the world
            Glow(false, 0);
            Own(true, (T.WORLD_LIT * k * T.Wobble()).tointeger());
        }
        return true;
    }

    function BurnOut()
    {
        Glow(false, 0);
        Own(false, 0);
        local h = ::TPHFlare.Holder(self);
        if (h != 0) try { Container.Remove(self, h); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); }
        ::TPHFlare.Dbg("flare " + self + " burnt out");
        Object.Destroy(self);
    }
}

// On the player (set by tp_flares.dml via metaproperty TP_HFlareMP).
class TPHFlareCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPHFlare.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPHFlare.player = self;
            if (!::TPHFlare.EnsureArchetypes()) ::TPHFlare.Log("ERROR: archetypes missing - is tp_flares.dml loaded?");
            ::TPHFlare.StockRegular();
        } catch (e) { ::TPHFlare.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();
        ::TPHFlare.player = self;
        try { ::TPHFlare.SweepGlows(); } catch (e) { ::TPHFlare.Log("ERROR: " + e); }
        // (the chain's timers carry a generation: the one a saved game brings back stops here)
        if (::TPNet.On()) ::TPCommon.StartChain(this, "netGen", "TPHFlareNet", 1.0);
    }
    function OnTimer()
    {
        local m = message();
        if (m.name != "TPHFlareNet" || !::TPCommon.ChainOK(this, "netGen", m.data)) return;
        try { ::TPHFlare.NetReport(); } catch (e) { ::TPHFlare.Log("ERROR (co-op): " + e); }
        SetOneShotTimer("TPHFlareNet", 1.0, m.data);
    }
}

// On every avatar (tp_flares.dml puts it on the "Avatar" archetype): the other player holds a burning
// flare, so their avatar here carries its light. Script data: hfGlow (the light), hfLast (sim ms of
// the last "1"), hfGen (the check's timer chain).
class TPHFlareNet extends SqRootScript
{
    function MyGlow() { return ::TPHFlare.GlowOn(IsDataSet("hfGlow") ? GetData("hfGlow") : 0, self); }
    function OnTPFlareHeld()
    {
        try {
            if (message().data + "" == "1") {
                SetData("hfLast", Engine.SimTime());
                if (MyGlow() == 0) {
                    local g = ::TPHFlare.MakeGlow(self);
                    if (g != 0) { Property.SetSimple(g, "SelfLit", ::TPHFlare.HELD_LIT); SetData("hfGlow", g.tointeger()); }
                    ::TPCommon.StartChain(this, "hfGen", "TPHFlareNetCheck", 1.0);
                    ::TPHFlare.Dbg("co-op: the other player lit a flare");
                }
            } else Out();
        } catch (e) { ::TPHFlare.Log("ERROR (co-op): " + e); }
    }
    function OnTimer()
    {
        local m = message();
        if (m.name != "TPHFlareNetCheck" || !IsDataSet("hfGlow") || !::TPCommon.ChainOK(this, "hfGen", m.data)) return;
        if (Engine.SimTime() - (IsDataSet("hfLast") ? GetData("hfLast") : 0) > 3000) { Out(); return; }
        local g = MyGlow();
        if (g != 0) Property.SetSimple(g, "SelfLit", (::TPHFlare.HELD_LIT * ::TPHFlare.Wobble()).tointeger());
        SetOneShotTimer("TPHFlareNetCheck", 1.0, m.data);
    }
    function Out()
    {
        if (!IsDataSet("hfGlow")) return;
        local g = MyGlow();
        if (g != 0) Object.Destroy(g);
        ClearData("hfGlow");
        ::TPHFlare.Dbg("co-op: the other player's flare is out");
    }
}

try { ::TPHFlare.EnsureArchetypes(); } catch (e) { ::TPHFlare.Quiet(e, __WHERE__); }
::TPHFlare.Log("Flares v" + ::TPHFlare.VERSION + " loaded");
if (!::TPHFlare.ENABLED) ::TPHFlare.Log("switched off in the settings file");
