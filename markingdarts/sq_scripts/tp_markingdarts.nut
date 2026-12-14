// ============================================================================
//  Marking Darts  v1.1.2
//  for Thief: The Dark Project Remastered (Nightdive KEX engine)
//
//  A dart tipped with phosphor paste. Hit a guard (or any creature) and for
//  three minutes a small marker shows where he is - through walls - coloured by
//  how alert he is. He feels the sting: a moment's suspicion ("what was that?")
//  but no search. The dart itself lands without a sound guards would notice.
//  Selecting it: Weapon Wheel+ gives it a slot; otherwise next/prev weapon.
//  Own model: obj/tpmdart.bin.
//
//  Sold in the regular shop from Lord Bafford's Manor. With the Black Market
//  mod it can be offered there too.
//
//  Log: %USERPROFILE%\Saved Games\Nightdive Studios\Thief Remastered\darkscript.log
// ============================================================================

::TPMarkDart <- {

    VERSION = "1.1.2"
    TAG     = "MarkingDarts"   // log prefix
    ENABLED = true            // false: this part is switched off (settings file)

    // ---- settings file (config/tp_markingdarts.json; a copy in Saved Games overrides it) ----
    SETTINGS = {
        enabled        = ["ENABLED", "bool"]
        price          = ["PRICE", "int", 0, 100000]
        shopFrom       = ["REGULAR_FROM", "mission"]
        shopStack      = ["REGULAR_STACK", "int", 0, 99]
        markSeconds    = ["MARK_SECONDS", "num", 5, 3600]
        sting          = ["STING", "bool"]
        stingSound     = ["STING_SCHEMA", "text"]
        stingAudible   = ["STING_AUDIBLE", "bool"]
        markerSize     = ["MK_SIZE", "num", 4, 120]
        markerSizeFar  = ["MK_SIZE_FAR", "num", 4, 120]
        markerOpacity  = ["MK_OPACITY", "num", 0.05, 1]
        fadeSeconds    = ["MK_FADE", "num", 0, 3600]
        alertPulse     = ["MK_PULSE", "bool"]
        edgePointers   = ["MK_POINTERS", "bool"]
        showDistance   = ["MK_DISTANCE", "bool"]
        maxRange       = ["MK_RANGE", "num", 0, 1000]
        name           = ["NAME", "text"]
        description    = ["DESC", "text"]
        blackMarket    = ["CFG_BM", "table"]
        debug          = ["DEBUG", "bool"]
    }

    // ---- Settings (defaults) -----------------------------------------------
    PRICE         = 40
    REGULAR_FROM  = 2        // campaign position: Lord Bafford's Manor
    REGULAR_STACK = 5
    MARK_SECONDS  = 180.0    // how long a marked creature shows
    STING         = true     // the hit makes him briefly suspicious
    STING_SCHEMA  = "arrow_body"   // the game sound he "hears" (a minor anomaly: suspicious, no search)
    STING_AUDIBLE = true     // you hear it too (a soft thud); false = only he does
    MK_SIZE       = 28.0     // marker size near (HUD units: the HUD is 480 tall) ...
    MK_SIZE_FAR   = 13.0     // ... and far off
    MK_OPACITY    = 1.0      // 0..1
    MK_FADE       = 30.0     // seconds: over a mark's last this many seconds it fades
    MK_PULSE      = true     // the marker pulses when he grows more alert
    MK_POINTERS   = true     // pointers at the edge of the view for marked guards off screen
    MK_DISTANCE   = false    // his distance in feet under the marker
    MK_RANGE      = 0.0      // ft: marks further away than this fade out (0 = no limit)
    BM_TIER = 1, BM_MIN = 2, BM_MAX = 4   // Black Market offer: tier, darts per offer
    DEBUG         = false

    ARCH  = "TP_MarkDart"
    MODEL = "tpmdart"         // obj/tpmdart.bin (+ obj/txt16/TPmdart.png)
    NAME  = "Marking Dart"
    DESC  = "A pen-nib dart dipped in purple phosphor paste. Hit a guard and for {time} you can see where he is, even through walls. He feels the sting, though."
    // the description's {time}, from the settings (Fill in tp_common.nut)
    function TextValues() { return { time = TimeWords(MARK_SECONDS) }; }
    SOURCE = "markdart"       // our marks in ::TPMarks

    QV_STOCKED = "tp_mark_stocked"   // mission: regular shop stocked
    SHOP_NAME  = "TP_Mark_Shop"   // the regular shop's object
    SHOP_NOUN  = "marking darts"   // ...and the tool in the log ("Shop stocked: 4 sleep darts")

    player = 0

    // ---- Utilities ---------------------------------------------------------
    function Split(s, sep)   // sep: single character; skips empty parts
    {
        local out = [], cur = "";
        foreach (c in s) { if (c == sep[0]) { if (cur.len()) out.append(cur); cur = ""; } else cur += c.tochar(); }
        if (cur.len()) out.append(cur);
        return out;
    }




    // ---- Archetype setup (the archetype itself is created by tp_markingdarts.dml)
    function EnsureArchetype()
    {
        local a = Object.Named(ARCH);
        if (a == 0) return false;
        // every load: a saved game restores the archetype as it was when saved
        Property.SetSimple(a, "ModelName", MODEL);
        SetShopProps(a);                   // name, description (with its price) and price
        // (all of this every load too: a save made with an older version restores old values)
        // A plain projectile that sticks like a broadhead and sits in the weapon cycle...
        local src = Object.Named("Broadhead");
        foreach (p in ["CollisionType", "InvCycleOrder"]) {
            try { if (Property.Possessed(src, p)) Property.CopyFrom(a, p, src); }
            catch (e) { Dbg("copy " + p + " failed: " + e); }
        }
        // ...but makes no impact sound guards react to (they hear every collision sound
        // the game has; none is made for the "Flesh" material). The sting is our own.
        Property.SetSimple(a, "Class Tags", "Material Flesh");
        Property.SetSimple(a, "CombineType", "TPMarkDart");
        Property.SetSimple(a, "StackCount", 1);
        DbgOnce("archetype", "archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // (the regular shop: StockRegular in tp_common.nut, from SHOP_NAME / SHOP_NOUN)

    // ---- The dart hits something ------------------------------------------
    // (at: where the dart struck. Co-op: called with the dart's spot from the shooter's copy.)
    // Returns true if it marked him: the calling script then has the mark saved at once (Persist).
    function OnHit(dart, hit, at = null)
    {
        if (hit <= 0 || !Object.Exists(hit)) return false;
        if (!Property.Possessed(hit, "AI")) { Dbg("dart hit non-AI " + hit); return false; }
        ::TPMarks.Set(SOURCE, hit, MARK_SECONDS);
        local before = -1, sting = "off";
        try { before = Property.Get(hit, "AI_Alertness", "Level"); } catch (e) { ::TPMarkDart.Quiet(e, __WHERE__); }
        if (at == null) at = Object.Position(dart);
        if (STING && !::TPNet.Host()) sting = "on the host's copy";   // co-op: the guards hear it there
        else if (STING) {
            // the game tells the guard about a sound right where he stands: a minor
            // anomaly, so he looks round, suspicious, but doesn't search
            // (played where the dart struck, just off him: a guard ignores sounds made on his own body)
            local s = Object.Named(STING_SCHEMA), cb = (player > 0) ? player : hit;
            if (s != 0) {
                local ok = false, gp = Object.Position(hit);
                local dx = at.x - gp.x, dy = at.y - gp.y, d = sqrt(dx * dx + dy * dy);
                if (d < 1.5) {                                   // at least 1.5 ft out from his centre
                    if (d < 0.01) { dx = 1.0; dy = 0.0; d = 1.0; }
                    at = vector(gp.x + dx / d * 1.5, gp.y + dy / d * 1.5, at.z);
                }
                try { ok = Sound.PlaySchemaAtLocation(cb, s, at); } catch (e) { ::TPMarkDart.Quiet(e, __WHERE__); }
                if (!STING_AUDIBLE) try { Sound.HaltSchema(cb, STING_SCHEMA); } catch (e) { ::TPMarkDart.Quiet(e, __WHERE__); }
                sting = STING_SCHEMA + " -> " + ok;
            } else sting = "schema " + STING_SCHEMA + " not found";
        }
        Log("Marked " + Object.GetName(Object.Archetype(hit)) + " [" + hit + "] for " + MARK_SECONDS + " s (alert " + before + ", sting " + sting + ")");
        return true;
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // Each copy flies its own twin of a shot, so the shooter's own dart decides. It marks the guard on
    // its copy and sends "<dart> <time> <guard> <where it struck>" (guards from the saved game have
    // the same number on both copies): the other copy marks him too, so both players see him, and the
    // host's copy plays the sting (its guards are the ones that hear). Twins never act on their own.
    function NetHit(d)
    {
        local p = ::TPNet.Words(d);
        if (p.len() < 6 || !::TPNet.Fresh("mark " + p[0] + " " + p[1])) return false;
        local hit = p[2].tointeger();
        if (!Object.Exists(hit)) return false;
        Log("co-op: the other player's dart marked [" + hit + "]");
        return OnHit(0, hit, ::TPNet.Vec(p, 3));
    }
    // A new mark into the saved game now, not at the next 2-second save (a quicksave in between
    // would lose it). SendMessage only works from a script: script = the caller's.
    function Persist(script)
    {
        if (player > 0) try { script.SendMessage(player, "TPMarkPersist"); } catch (e) { Dbg("persist: " + e); }
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPMarkDart.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
//@include tp_marks.nut
{
    local cfg = ::TPConfig.Load("[" + ::TPMarkDart.TAG + "]", ::TPConfig.Root(), "tp_markingdarts.json");
    if ("settings" in cfg) ::TPConfig.Apply("[" + ::TPMarkDart.TAG + "]", ::TPMarkDart, ::TPMarkDart.SETTINGS, cfg.settings);
    local T = ::TPMarkDart;
    T.ApplyMarket();
    // the markers' look
    local M = ::TPMarks;
    M.SIZE = T.MK_SIZE; M.SIZE_FAR = T.MK_SIZE_FAR; M.OPACITY = T.MK_OPACITY; M.FADE_LAST = T.MK_FADE;
    M.PULSE = T.MK_PULSE; M.POINTERS = T.MK_POINTERS; M.DISTANCE = T.MK_DISTANCE; M.RANGE = T.MK_RANGE;
}

// The family's lists: Black Market offers (cheaper once the regular shop sells them), carried to the next
// mission by Persistent Equipment (at most 8), found in the levels (weight 2, two or three), and a slot
// on Weapon Wheel+'s weapons wheel beside the Sleep Dart.
::TPMarkDart.RegisterTool(8, [2, 2, 3], { key = "tp_markdart", works = [2, 2, 2], angle = 162 });

// On the dart itself (set by tp_markingdarts.dml).
class TPMarkDartScript extends ::TPItemScript
{
    function OnBeginScript() { HearCollisions(true); }
    function OnEndScript() { HearCollisions(false); }
    function OnPhysCollision()
    {
        if (IsDataSet("hit") || ::TPMarkDart.IsPlaced(self)) return;   // one mark per dart (and none for one left lying in the mission)
        local other = message().collObj;
        if (other > 0 && Object.InheritsFrom(other, Object.Named("Garrett"))) return;   // leaving the bow
        SetData("hit", 1);
        if (::TPNet.IsTwin(self)) return;       // co-op: the other player's dart; their own copy decides
        local at = Object.Position(self);
        try { if (::TPMarkDart.OnHit(self, other)) ::TPMarkDart.Persist(this); } catch (e) { ::TPMarkDart.Log("ERROR in OnHit: " + e); }
        if (::TPNet.On() && other > 0 && Object.Exists(other) && Property.Possessed(other, "AI")) try {
            local d = self + " " + Engine.SimTime() + " " + other + " " + ::TPNet.VecText(at);
            if (::TPNet.Send("TPMarkHit", d)) SendMessage(::TPNet.Me(), "TPMarkNetRepeat", d);
        } catch (e) { ::TPMarkDart.Log("ERROR (co-op): " + e); }
    }
    // Picked back up (or fired again from the stack): a fresh dart.
    function OnContained() { ::TPCommon.ContainedMsg(self, message()); if (IsDataSet("hit")) ClearData("hit"); }
}

// On the player (set by tp_markingdarts.dml via metaproperty TP_MarkMP).
// Marks live in ::TPMarks (script memory); they're kept here too so a saved game keeps them.
class TPMarkCtl extends SqRootScript
{
    constructor()
    {
        if (!::TPMarkDart.FirstOfBurst("ctor")) return;   // the engine builds this ~94 times per load: work once
        try {
            ::TPMarkDart.player = self;
            if (!::TPMarkDart.EnsureArchetype()) ::TPMarkDart.Log("ERROR: archetype " + ::TPMarkDart.ARCH + " missing - is tp_markingdarts.dml loaded?");
            ::TPMarkDart.StockRegular();
        } catch (e) { ::TPMarkDart.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPCommon.MissionLine();   // the first mod to start writes which mission was loaded
        ::TPMarkDart.player = self;
        // a saved game: put its marks back (stored as "obj,msLeft;obj,msLeft")
        if (IsDataSet("marks") && !::TPMarks.Remaining(::TPMarkDart.SOURCE).len()) {
            foreach (part in ::TPMarkDart.Split(GetData("marks"), ";")) {
                local f = ::TPMarkDart.Split(part, ",");
                if (f.len() == 2 && Object.Exists(f[0].tointeger()))
                    ::TPMarks.Set(::TPMarkDart.SOURCE, f[0].tointeger(), f[1].tointeger() / 1000.0);
            }
            ::TPMarkDart.Dbg("restored marks: " + GetData("marks"));
        }
        // one save timer chain per load (BeginScript can run more than once)
        local chain = (IsDataSet("markChain") ? GetData("markChain") : 0) + 1;
        SetData("markChain", chain);
        SetOneShotTimer("TPMarkSave", 2.0, chain);
    }
    function OnEndScript() { try { ::TPMarks.Free(); } catch (e) { ::TPMarkDart.Quiet(e, __WHERE__); } }   // (overlay pictures outlive the scripts)
    function Persist()
    {
        local s = "";
        foreach (m in ::TPMarks.Remaining(::TPMarkDart.SOURCE)) s += (s.len() ? ";" : "") + m[0] + "," + m[1];
        if (s.len()) SetData("marks", s); else if (IsDataSet("marks")) ClearData("marks");
    }
    function OnTPMarkPersist() { try { Persist(); } catch (e) { ::TPMarkDart.Quiet(e, __WHERE__); } }
    // co-op: repeats of our dart's report (a single one can be lost; the other copy drops repeats)
    function OnTPMarkNetRepeat() { SetOneShotTimer("TPMarkHit", 0.5, message().data + ""); SetOneShotTimer("TPMarkHit", 1.5, message().data + ""); }
    function OnTimer()
    {
        if (message().name == "TPMarkHit") { ::TPNet.Send("TPMarkHit", message().data); return; }
        if (message().name != "TPMarkSave" || message().data != GetData("markChain")) return;
        try { Persist(); } catch (e) { ::TPMarkDart.Quiet(e, __WHERE__); }
        SetOneShotTimer("TPMarkSave", 2.0, message().data);
    }
}

// On every avatar (tp_markingdarts.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPMarkNet extends SqRootScript
{
    function OnTPMarkHit() { try { if (::TPMarkDart.NetHit(message().data)) ::TPMarkDart.Persist(this); } catch (e) { ::TPMarkDart.Log("ERROR (co-op mark): " + e); } }
}

try { ::TPMarkDart.EnsureArchetype(); } catch (e) { ::TPMarkDart.Quiet(e, __WHERE__); }
::TPMarkDart.Log("Marking Darts v" + ::TPMarkDart.VERSION + " loaded");
if (!::TPMarkDart.ENABLED) ::TPMarkDart.Log("switched off in the settings file");
