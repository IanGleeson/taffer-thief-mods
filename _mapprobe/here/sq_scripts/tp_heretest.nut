// DEV ONLY (never packaged): Haunted Cathedral 'you are here' check. Phases advance 1 s after each
// return from a menu (the harness opens and closes the map between phases).
// spot: [x, y, floor z, expected piece (-1 = off our page), label]
class TPHereTest extends SqRootScript
{
    // per mission; first entry = where the mission starts (expected piece null = just report)
    ALL = {
        miss7 = [
            [null, null, null, -1, "start (off the page)"],
            [97.0, -469.5, -54.0, 0, "Torc's house, ground floor"],
            [201.0, -531.5, -46.0, 7, "De Perrin St."],
        ],
        miss16 = [
            [null, null, null, null, "start"],
            [37.0, 60.0, -50.0, 9, "SE grounds"],
            [-73.0, 1.0, -50.0, 2, "Great Hall"],
            [122.0, 138.0, -48.0, 10, "Water Tower floor 1 (octagon on the plan)"],
            [120.0, 135.0, -25.0, 12, "Water Tower floor 2"],
            [135.0, 134.0, 16.0, 14, "Water Tower floor 4"],
            [86.0, 129.0, 44.0, 16, "Water Tower floor 6"],
        ],
    }
    BOOK = { miss7 = "tpn7a", miss16 = "tpn16a" }
    SPOTS = null
    function L(s) { print("[HERE] " + s); }
    function State()
    {
        local T = ::TPMapFrag, p = Object.Position(self), s = "pos " + p + " | ";
        if (T.here == null) return s + "tracker idle (here null)";
        s += "room " + T.hereRoom + " piece " + T.herePiece;
        if (T.hereRoom >= 0) {
            local oid = T.here.rooms[T.hereRoom][0];
            s += " (obj " + oid + " " + Object.GetName(oid) + " Automap " + Property.Get(oid, "Automap", "Page") + "," + Property.Get(oid, "Automap", "Location") + ")";
        }
        if (T.hereBox != null) { local b = T.hereBox; s += " box z " + b[4] + ".." + b[5] + " -> origin " + (p.z - b[5]) + " ft above"; }
        return s + " | min page " + Quest.Get("map_min_page");
    }
    function Quiet()
    {
        local n = 0;
        for (local o = 1; o < 8192; o++) {
            if (!Object.Exists(o) || o == self || !Property.Possessed(o, "AI")) continue;
            try { Property.SetSimple(o, "AI_Vision", 0); Property.SetSimple(o, "AI_Hearing", 0); } catch (e) {}
            try { AI.ClearAlertness(o); } catch (e) {}
            n++;
        }
        L(n + " AIs blind and deaf");
    }
    function Phase()
    {
        if (!IsDataSet("ph")) SetData("ph", 0);
        local ph = GetData("ph");
        SetData("ph", ph + 1);
        local mk = ::TPMapFrag.MissionKey();
        SPOTS = (mk in ALL) ? ALL[mk] : [[null, null, null, null, "start"]];
        if (ph == 0) {
            L("mission " + mk);
            SetData("sx", Object.Position(self).x); SetData("sy", Object.Position(self).y); SetData("sz", Object.Position(self).z);
            Quiet();
            local sc = Object.Named("TP_MapScrap_Level");
            L("scrap in the level: " + (sc != 0 ? Object.Position(sc) + "" : "none"));
            ::TPMapFrag.Unlock("here test");
        }
        if (ph < SPOTS.len()) {
            local s = SPOTS[ph];
            if (s[0] != null) Object.Teleport(self, vector(s[0], s[1], s[2] + 3.5), vector(0, 0, 0));
            else if (ph > 0) Object.Teleport(self, vector(GetData("sx"), GetData("sy"), GetData("sz")), vector(0, 0, 0));
            Physics.SetVelocity(self, vector(0, 0, 0));
            SetData("expect", s[3] == null ? -9 : s[3]); SetData("label", s[4]);
            SetOneShotTimer("report", 1.5);
            return;
        }
        if (ph == SPOTS.len()) {        // a treasure note, opened from the compressed pack
            local k = ::TPMapFrag.MissionKey();
            if (k in BOOK) { DarkUI.ReadBook(BOOK[k], BOOK[k]); L("BOOK opened: " + BOOK[k]); }
            return;
        }
        L("done");
    }
    function OnBeginScript() { L("loaded on " + self); SetOneShotTimer("phase", 2.0); }
    function OnTimer()
    {
        local n = message().name;
        if (n == "phase") Phase();
        else if (n == "report") {
            local T = ::TPMapFrag, got = T.here == null ? -2 : (T.hereRoom >= 0 ? T.herePiece : -1), want = GetData("expect");
            L((want == -9 ? "--  " : got == want ? "OK  " : "BAD ") + GetData("label") + ": expected piece " + want + ", got " + got + " | " + State());
        }
    }
    function OnDarkGameModeChange() { if (message().resuming) SetOneShotTimer("phase", 1.0); }
}
