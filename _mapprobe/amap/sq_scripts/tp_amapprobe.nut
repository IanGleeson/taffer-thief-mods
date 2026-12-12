// DEV ONLY (never packaged): can a script move a room's map location to page 0 at runtime?
// Bafford room object 667 "Basement" = Automap (1, 2); room 843 centre (-24, 0, -10.2).
// Phases advance 1 s after each return from a menu (the harness opens the map between phases).
class TPAmapProbe extends SqRootScript
{
    ROOM = 667
    IN = vector(-24.0, 0.0, -10.2)
    function L(s) { print("[AMAP] " + s); }
    function Amap() {
        local p = null, l = null;
        try { p = Property.Get(ROOM, "Automap", "Page"); } catch (e) { p = "ERR " + e; }
        try { l = Property.Get(ROOM, "Automap", "Location"); } catch (e) { l = "ERR " + e; }
        return "room " + ROOM + " (" + Object.GetName(ROOM) + ") possessed " + Property.Possessed(ROOM, "Automap") + " page " + p + " loc " + l
            + " | min " + Quest.Get("map_min_page") + " max " + Quest.Get("map_max_page");
    }
    function SetAm(pg, loc) {
        local r1 = Property.Set(ROOM, "Automap", "Page", pg);
        local r2 = Property.Set(ROOM, "Automap", "Location", loc);
        L("set Automap " + pg + "," + loc + " -> " + r1 + "/" + r2 + " now " + Amap());
    }
    function Go(v, why) {
        Object.Teleport(self, v, vector(0, 0, 0));
        L("teleport " + why + " -> " + Object.Position(self));
    }
    function Phase() {
        if (!IsDataSet("ph")) SetData("ph", 0);
        local ph = GetData("ph");
        L("phase " + ph + " | " + Amap());
        switch (ph) {
        case 0:
            SetData("start", Object.Position(self));
            Quest.Set("map_min_page", 0, eQuestDataType.kQuestDataMission);
            Go(IN, "into Basement");
            L("expect shot1: vanilla page 1, region 2 lit");
            break;
        case 1:
            SetAm(0, 0);
            L("expect shot2: page 0 + R0 if read live, else still page 1");
            break;
        case 2:
            Go(GetData("start"), "out");
            SetOneShotTimer("back", 0.5);
            L("expect shot3: page 0 + R0 after a fresh transit");
            break;
        case 3:
            Quest.Set("map_min_page", 1, eQuestDataType.kQuestDataMission);
            Go(GetData("start"), "out");
            SetOneShotTimer("back", 0.5);
            L("expect shot4: locked (min 1) while room points at page 0");
            break;
        case 4:
            SetAm(1, 2);
            Quest.Set("map_min_page", 0, eQuestDataType.kQuestDataMission);
            Go(GetData("start"), "out");
            SetOneShotTimer("back", 0.5);
            L("expect shot5: back to vanilla page 1 region 2");
            break;
        default:
            L("done");
        }
        SetData("ph", ph + 1);
    }
    function OnBeginScript() { L("loaded on " + self); SetOneShotTimer("phase", 1.5); }
    function OnTimer() {
        local n = message().name;
        if (n == "phase") Phase();
        else if (n == "back") { Go(IN, "back into Basement"); L("after transit: " + Amap()); }
    }
    function OnDarkGameModeChange() {
        L("mode change resuming " + message().resuming + " suspending " + message().suspending);
        if (message().resuming) SetOneShotTimer("phase", 1.0);
    }
    function OnObjRoomTransit() {
        local m = message();
        L("room transit " + m.FromObjId + " -> " + m.ToObjId + " (" + Object.GetName(m.ToObjId) + ")");
    }
}
