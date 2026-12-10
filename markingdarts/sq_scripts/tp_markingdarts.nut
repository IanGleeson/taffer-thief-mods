// ============================================================================
//  Marking Darts  v1.0.3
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

    VERSION = "1.0.3"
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
    BM_TIER = 1, BM_MIN = 2, BM_MAX = 4   // Black Market offer: tier, darts per offer
    DEBUG         = false

    ARCH  = "TP_MarkDart"
    MODEL = "tpmdart"         // obj/tpmdart.bin (+ obj/txt16/TPmdart.png)
    NAME  = "Marking Dart"
    DESC  = "A pen-nib dart dipped in purple phosphor paste. Hit a guard and for three minutes you can see where he is, even through walls. He feels the sting, though."
    SOURCE = "markdart"       // our marks in ::TPMarks
    MARK_HEIGHT = 0.7         // ft above a guard's middle: on his chest (where a dart lands), not over his head

    QV_STOCKED = "tp_mark_stocked"   // mission: regular shop stocked

    configured = false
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
        Property.SetSimple(a, "GameName", "@tp: \"" + Quote(NAME) + "\"");
        Property.SetSimple(a, "GameDesc", "@tp: \"" + Quote(DESC) + "  Cost: " + PRICE + "\"");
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
        Property.SetSimple(a, "SalePrice", PRICE);
        configured = true;
        Dbg("archetype " + ARCH + " [" + a + "] configured");
        return true;
    }

    // ---- Regular shop --------------------------------------------------------
    function StockRegular()
    {
        if (!ENABLED) return;
        if (Q(QV_STOCKED) == 1 || Object.Named("TP_Mark_Shop") > 0) return;   // save load
        local store = FindStore();
        if (store == 0) return;
        SetMission(QV_STOCKED, 1);
        if (MissionPos() < REGULAR_FROM && !Dev("unlockAll")) return;
        local o = Object.Create(Object.Named(ARCH));
        Object.SetName(o, "TP_Mark_Shop");
        Property.SetSimple(o, "StackCount", REGULAR_STACK);
        PutIn(o, store);
        Log("Shop stocked: " + REGULAR_STACK + " marking darts @ " + PRICE + "g");
    }

    // ---- The dart hits something ------------------------------------------
    // (at: where the dart struck. Co-op: called with the dart's spot from the shooter's copy.)
    function OnHit(dart, hit, at = null)
    {
        if (hit <= 0 || !Object.Exists(hit)) return;
        if (!Property.Possessed(hit, "AI")) { Dbg("dart hit non-AI " + hit); return; }
        ::TPMarks.Set(SOURCE, hit, MARK_SECONDS, MARK_HEIGHT);
        if (player > 0) try { SendMessage(player, "TPMarkPersist"); } catch (e) {}
        local before = -1, sting = "off";
        try { before = Property.Get(hit, "AI_Alertness", "Level"); } catch (e) {}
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
                try { ok = Sound.PlaySchemaAtLocation(cb, s, at); } catch (e) {}
                if (!STING_AUDIBLE) try { Sound.HaltSchema(cb, STING_SCHEMA); } catch (e) {}
                sting = STING_SCHEMA + " -> " + ok;
            } else sting = "schema " + STING_SCHEMA + " not found";
        }
        Log("Marked " + Object.GetName(Object.Archetype(hit)) + " [" + hit + "] for " + MARK_SECONDS + " s (alert " + before + ", sting " + sting + ")");
    }

    // ---- Co-op (Taffer's Co-op) ----------------------------------------------------------------
    // Each copy flies its own twin of a shot, so the shooter's own dart decides. It marks the guard on
    // its copy and sends "<dart> <time> <guard> <where it struck>" (guards from the saved game have
    // the same number on both copies): the other copy marks him too, so both players see him, and the
    // host's copy plays the sting (its guards are the ones that hear). Twins never act on their own.
    function NetHit(d)
    {
        local p = ::TPNet.Words(d);
        if (p.len() < 6 || !::TPNet.Fresh("mark " + p[0] + " " + p[1])) return;
        local hit = p[2].tointeger();
        if (!Object.Exists(hit)) return;
        Log("co-op: the other player's dart marked [" + hit + "]");
        OnHit(0, hit, ::TPNet.Vec(p, 3));
    }
}

//@include tp_config.nut
//@include tp_common.nut
//@include tp_net.nut
::TPMarkDart.setdelegate(::TPCommon);   // shared helpers (Log, Q, PutIn, MissionPos...)
//@include tp_marks.nut
{
    local cfg = ::TPConfig.Load("[MarkingDarts]", ::TPConfig.Root(), "tp_markingdarts.json");
    if ("settings" in cfg) ::TPConfig.Apply("[MarkingDarts]", ::TPMarkDart, ::TPMarkDart.SETTINGS, cfg.settings);
    local T = ::TPMarkDart;
    T.ApplyMarket();
}

// Offer them on the Black Market too (only before they reach the regular shop).
if (!("TPMarketRegistry" in getroottable())) ::TPMarketRegistry <- {};
if (::TPMarkDart.ENABLED) ::TPMarketRegistry[::TPMarkDart.ARCH] <- {
    arch = ::TPMarkDart.ARCH, tier = ::TPMarkDart.BM_TIER, smin = ::TPMarkDart.BM_MIN, smax = ::TPMarkDart.BM_MAX, price = ::TPMarkDart.PRICE,
    name = ::TPMarkDart.NAME, desc = ::TPMarkDart.DESC, regularFrom = ::TPMarkDart.REGULAR_FROM
};

// Carried to the next mission by Persistent Equipment (Taffer's Economy): at most 8 with its limit on.
// Registered even when switched off, so its count is kept for when it's back on.
if (!("TPItemRegistry" in getroottable())) ::TPItemRegistry <- {};
::TPItemRegistry[::TPMarkDart.ARCH] <- { arch = ::TPMarkDart.ARCH, enabled = ::TPMarkDart.ENABLED, carry = 8 };

// Found in the levels (Taffer's Tools "Found in the Levels" part): now and then one turns up in a
// chest or beside loot. weight = how often, compared with the other tools; smin/smax = how many.
if (!("TPFindRegistry" in getroottable())) ::TPFindRegistry <- {};
if (::TPMarkDart.ENABLED) ::TPFindRegistry[::TPMarkDart.ARCH] <- { arch = ::TPMarkDart.ARCH, name = ::TPMarkDart.NAME, weight = 2, smin = 2, smax = 3 };

// A slot on the Weapon Wheel+ mod's weapons wheel, if installed (beside the Sleep Dart).
if (!("TPWheelRegistry" in getroottable())) ::TPWheelRegistry <- {};
if (::TPMarkDart.ENABLED) ::TPWheelRegistry["tp_markdart"] <- {
    key = "tp_markdart", arch = ::TPMarkDart.ARCH, angle = 162,
    label = ::TPMarkDart.NAME, desc = ::TPMarkDart.DESC
};

// On the dart itself (set by tp_markingdarts.dml).
class TPMarkDartScript extends SqRootScript
{
    function OnBeginScript() { try { Physics.SubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {} }
    function OnEndScript() { try { Physics.UnsubscribeMsg(self, ePhysScriptMsgType.kCollisionMsg); } catch (e) {} }
    function OnPhysCollision()
    {
        if (IsDataSet("hit") || ::TPMarkDart.IsPlaced(self)) return;   // one mark per dart (and none for one left lying in the mission)
        local other = message().collObj;
        if (other > 0 && Object.InheritsFrom(other, Object.Named("Garrett"))) return;   // leaving the bow
        SetData("hit", 1);
        if (::TPNet.IsTwin(self)) return;       // co-op: the other player's dart; their own copy decides
        local at = Object.Position(self);
        try { ::TPMarkDart.OnHit(self, other); } catch (e) { ::TPMarkDart.Log("ERROR in OnHit: " + e); }
        if (::TPNet.On() && other > 0 && Object.Exists(other) && Property.Possessed(other, "AI")) try {
            local d = self + " " + Engine.SimTime() + " " + other + " " + ::TPNet.VecText(at);
            if (::TPNet.Send("TPMarkHit", d)) SendMessage(::TPNet.Me(), "TPMarkNetRepeat", d);
        } catch (e) { ::TPMarkDart.Log("ERROR (co-op): " + e); }
    }
    function OnContained() { ::TPMarkDart.ContainedMsg(self, message()); if (IsDataSet("hit")) ClearData("hit"); }
    function OnDestroy() { ::TPMarkDart.Forget(self); }   // gone without being picked up
    function OnCombine() { try { ::TPMarkDart.Unplace(message().combiner); } catch (e) {} }   // a found one added to this stack
}

// On the player (set by tp_markingdarts.dml via metaproperty TP_MarkMP).
// Marks live in ::TPMarks (script memory); they're kept here too so a saved game keeps them.
class TPMarkCtl extends SqRootScript
{
    constructor()
    {
        try {
            ::TPMarkDart.player = self;
            if (!::TPMarkDart.EnsureArchetype()) ::TPMarkDart.Log("ERROR: archetype " + ::TPMarkDart.ARCH + " missing - is tp_markingdarts.dml loaded?");
            ::TPMarkDart.StockRegular();
        } catch (e) { ::TPMarkDart.Log("ERROR: " + e); }
    }
    function OnBeginScript()
    {
        ::TPMarkDart.player = self;
        // a saved game: put its marks back (stored as "obj,msLeft;obj,msLeft")
        if (IsDataSet("marks") && !::TPMarks.Remaining(::TPMarkDart.SOURCE).len()) {
            foreach (part in ::TPMarkDart.Split(GetData("marks"), ";")) {
                local f = ::TPMarkDart.Split(part, ",");
                if (f.len() == 2 && Object.Exists(f[0].tointeger()))
                    ::TPMarks.Set(::TPMarkDart.SOURCE, f[0].tointeger(), f[1].tointeger() / 1000.0, ::TPMarkDart.MARK_HEIGHT);
            }
            ::TPMarkDart.Dbg("restored marks: " + GetData("marks"));
        }
        // one save timer chain per load (BeginScript can run more than once)
        local chain = (IsDataSet("markChain") ? GetData("markChain") : 0) + 1;
        SetData("markChain", chain);
        SetOneShotTimer("TPMarkSave", 2.0, chain);
    }
    function Persist()
    {
        local s = "";
        foreach (m in ::TPMarks.Remaining(::TPMarkDart.SOURCE)) s += (s.len() ? ";" : "") + m[0] + "," + m[1];
        if (s.len()) SetData("marks", s); else if (IsDataSet("marks")) ClearData("marks");
    }
    function OnTPMarkPersist() { try { Persist(); } catch (e) {} }
    // co-op: repeats of our dart's report (a single one can be lost; the other copy drops repeats)
    function OnTPMarkNetRepeat() { SetOneShotTimer("TPMarkHit", 0.5, message().data + ""); SetOneShotTimer("TPMarkHit", 1.5, message().data + ""); }
    function OnTimer()
    {
        if (message().name == "TPMarkHit") { ::TPNet.Send("TPMarkHit", message().data); return; }
        if (message().name != "TPMarkSave" || message().data != GetData("markChain")) return;
        try { Persist(); } catch (e) {}
        SetOneShotTimer("TPMarkSave", 2.0, message().data);
    }
}

// On every avatar (tp_markingdarts.dml puts it on the "Avatar" archetype): in a co-op game the other
// player's messages arrive at their avatar here.
class TPMarkNet extends SqRootScript
{
    function OnTPMarkHit() { try { ::TPMarkDart.NetHit(message().data); } catch (e) { ::TPMarkDart.Log("ERROR (co-op mark): " + e); } }
}

try { ::TPMarkDart.EnsureArchetype(); } catch (e) {}
::TPMarkDart.Log("Marking Darts v" + ::TPMarkDart.VERSION + " loaded");
if (!::TPMarkDart.ENABLED) ::TPMarkDart.Log("switched off in the settings file");
