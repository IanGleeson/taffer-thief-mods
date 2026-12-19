// tftweaks.c: Taffer's Tweaks' plugin for Taffer's Engine (plugin interface 3, Taffer's Engine 1.8.0).
//
// The tweaks that need the game's own code changed; the rest of Taffer's Tweaks is script and menu work in
// tftweaks.kpf. A plugin and a mod of the same name share their settings and their heading on the Mods tab, so
// these rows sit under "Taffer's Tweaks" with the kpf's own.
//
//  - Light gem: 32 frames instead of 16 (tfgem01..32, made on the player's PC from the remaster's own gem into their
//    tftweaks.kpf: tftweaks_gem.c), each as bright as the game's gem at the visibility it stands for. Below Low light: the darkest frame, as before; Low to
//    High light: 22 even steps (the game: 10); High light to 100: 9 even steps (the game: 4), so with the default
//    13/44 two step edges land at 62.7 and 93.8, where guards 22 ft and 35 ft away first see the player fully.
//    The edges still come from the player's AI_VisCtrl, so the Smoke Bomb (which raises it) still darkens the gem.
//  - Walk by default: the Creep key's meaning turned round. The game's creep (half speed, quiet) is on unless the
//    key is held, so holding it runs. The kpf's "Run / walk (toggle)" key flips it either way.
//  - Ladders and ropes: forward climbs up without looking up. On a ladder or rope the game moves the player along
//    the view direction, so the climbing speed is the speed times the sine of how far up the player looks (looking
//    level: no climbing at all). While climbing, a view that isn't clearly down counts as at least 60 degrees up;
//    looking clearly down still climbs down with forward, and back still climbs down.
//  - Start-up movies: the logos (Atari, Kex, NightDive) and the "intro" movie, skipped as -skipmovies would.
//  - Subtitles: the speaker's name before a line ("GUARD: ") and the loudness marks left of it, each on or off (the
//    game turns both on in its own cam_ext.cfg and reads them every frame); the lines' size, 50 to 150%: in a
//    mission the game's font file is swapped for one of tftweaks.kpf's (intrface/TFSUBnnn.FON, the remaster's own
//    TEXTFONT.FON at another size), in cutscenes the captions' font is made at that share of cc_size. Sound
//    captions off: the sounds the original missions write into spoken lines ("(Coughing)") taken out, and a line
//    that is only a sound not shown (tftweaks_subs.c); the game's own closed-captions switch never catches these.
//    Speaker names off also takes "Garrett: " off cutscene captions, where the movies' .srt files write it into
//    the text. The background strip behind the lines: off, faint, the game's or solid (its colour flag, also read
//    every frame).
//  - Main menu sound: off turns the main menu's (and Extras') background loop into the "none" the credits use.
//
// Stays out (changes nothing) while tftweaks.kpf is off in Extras > Mods, and each part on its own when the game's
// code isn't what it expects.
//
// Build (x64 Native Tools / vcvars64), from this folder:
//   cl /nologo /O2 /W4 /LD /I<engine repo> tftweaks.c /Fe:tftweaks.dll /link /NOLOGO
// Install: <game>\tfengine\plugins\tftweaks.dll. Log: Saved Games\...\tfengine_<pid>.log, lines "[tftweaks] ...".
#include <windows.h>
#include <stdio.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#include "tfe_api.h"
#include "twk_sigs.h"
#include <math.h>

#define TWK_VERSION "0.5.0"

static const TfeApi *api;
static TfePlugin *me;
#define LOG(...) api->Log(me, __FILE__, __LINE__, __VA_ARGS__)
#define AT(rva) (api->exe + (rva))

static void GemLog(const char *fmt, ...);
#include "tftweaks_gem.c"   // the gem's frames, built on the player's PC from the remaster's own gem
#include "tftweaks_subs.c"  // sounds taken out of subtitle lines

// ---- settings ----------------------------------------------------------------------------------------------------
static const char SETTINGS[] =
    "{ \"title\": \"Taffer's Tweaks\", \"settings\": ["
    "  { \"heading\": \"Light gem\" },"
    "  { \"key\": \"lightGem\", \"label\": \"Smoother light gem\", \"type\": \"onoff\", \"default\": true,"
    "    \"help\": \"32 steps instead of 16, as bright as the game's at each light level, with more of them where guards' sight changes. Needs the remaster's own look (thiefee) on.\" },"
    "  { \"heading\": \"Moving\" },"
    "  { \"key\": \"ladderUp\", \"label\": \"Climb without looking up\", \"type\": \"onoff\", \"default\": true,"
    "    \"help\": \"On a ladder or rope, forward climbs up unless you look clearly down. Back climbs down.\" },"
    "  { \"key\": \"walkDefault\", \"label\": \"Walk by default\", \"type\": \"onoff\", \"default\": false,"
    "    \"help\": \"You creep (walk quietly) unless the Creep key is held: holding it runs. The Run / walk key under Controls flips it.\" },"
    "  { \"heading\": \"Starting the game\" },"
    "  { \"key\": \"startMovies\", \"label\": \"Start-up movies\", \"type\": \"choice\", \"default\": \"logos\","
    "    \"choices\": [ { \"value\": \"all\", \"label\": \"Play them all\" }, { \"value\": \"logos\", \"label\": \"Skip the logos\" },"
    "                   { \"value\": \"none\", \"label\": \"Skip logos and intro\" } ],"
    "    \"help\": \"The company logos, and the intro movie before the main menu. From the next time the game starts.\" },"
    "  { \"key\": \"menuSound\", \"label\": \"Main menu sound\", \"type\": \"onoff\", \"default\": true,"
    "    \"help\": \"The background sound on the main menu and Extras. Off keeps them quiet.\" },"
    "  { \"heading\": \"Subtitles\" },"
    "  { \"key\": \"subNames\", \"label\": \"Speaker names\", \"type\": \"onoff\", \"default\": true,"
    "    \"help\": \"Who is talking, before each line (GUARD:, HAMMERITE:), in missions and in cutscenes. Off leaves only the words.\" },"
    "  { \"key\": \"subMarks\", \"label\": \"Loudness marks\", \"type\": \"onoff\", \"default\": true,"
    "    \"help\": \"The one to three marks before a line: three when the speaker is close, one when far off.\" },"
    "  { \"key\": \"subSounds\", \"label\": \"Sound captions\", \"type\": \"onoff\", \"default\": true,"
    "    \"help\": \"Sounds written into spoken lines, such as (Coughing) or (Humming). Off hides a line that is only a sound and keeps the words of the rest.\" },"
    "  { \"key\": \"subStrip\", \"label\": \"Background strip\", \"type\": \"choice\", \"default\": \"game\","
    "    \"choices\": [ { \"value\": \"off\", \"label\": \"Off\" }, { \"value\": \"faint\", \"label\": \"Faint\" },"
    "                   { \"value\": \"game\", \"label\": \"Normal\" }, { \"value\": \"solid\", \"label\": \"Solid\" } ],"
    "    \"help\": \"The dark band behind mission subtitles. Normal is the game's.\" },"
    "  { \"key\": \"subSize\", \"label\": \"Subtitle size\", \"type\": \"choice\", \"default\": \"100\","
    "    \"choices\": [ { \"value\": \"50\", \"label\": \"50%\" }, { \"value\": \"60\", \"label\": \"60%\" }, { \"value\": \"70\", \"label\": \"70%\" },"
    "                   { \"value\": \"80\", \"label\": \"80%\" }, { \"value\": \"90\", \"label\": \"90%\" }, { \"value\": \"100\", \"label\": \"100%\" },"
    "                   { \"value\": \"110\", \"label\": \"110%\" }, { \"value\": \"120\", \"label\": \"120%\" }, { \"value\": \"130\", \"label\": \"130%\" },"
    "                   { \"value\": \"140\", \"label\": \"140%\" }, { \"value\": \"150\", \"label\": \"150%\" } ],"
    "    \"help\": \"How big subtitles are, in missions and in cutscenes. In missions it needs the remaster's own look (thiefee) on.\" }"
    "] }";

static volatile int g_gemOn, g_walkOn, g_ladderOn, g_subNames, g_subMarks, g_subSounds, g_subSize, g_subStrip, g_menuSound;
static void ReadSettings(void)
{
    g_gemOn = api->SettingInt(me, "lightGem", 1);
    g_ladderOn = api->SettingInt(me, "ladderUp", 1);
    g_walkOn = api->SettingInt(me, "walkDefault", 0);
    g_subNames = api->SettingInt(me, "subNames", 1);
    g_subMarks = api->SettingInt(me, "subMarks", 1);
    g_subSounds = api->SettingInt(me, "subSounds", 1);
    g_menuSound = api->SettingInt(me, "menuSound", 1);
    char strip[16];
    api->Setting(me, "subStrip", strip, sizeof strip, "game");
    g_subStrip = !_stricmp(strip, "off") ? 0 : !_stricmp(strip, "faint") ? 1 : !_stricmp(strip, "solid") ? 3 : 2;
    int size = api->SettingInt(me, "subSize", 100);
    if (size < 50) size = 50; else if (size > 150) size = 150;
    g_subSize = (size + 5) / 10 * 10;   // the font files come in steps of 10
}

// ---- the mod list --------------------------------------------------------------------------------------------------
// 1 when cam_mod.ini's mod_path (Saved Games) lists kpf:/mods/<name>
static int ModListed(const char *name)
{
    char path[MAX_PATH], want[64];
    if (!api->saveDir || !api->saveDir[0]) return 0;
    _snprintf_s(path, sizeof path, _TRUNCATE, "%s\\cam_mod.ini", api->saveDir);
    _snprintf_s(want, sizeof want, _TRUNCATE, "kpf:/mods/%s", name);
    FILE *f = NULL;
    if (fopen_s(&f, path, "rb") || !f) return 0;
    static char line[16384];   // the game thread only
    int on = 0;
    while (!on && fgets(line, sizeof line, f)) {
        char *p = line;
        while (*p == ' ' || *p == '\t') p++;
        if (_strnicmp(p, "mod_path", 8) || (p[8] != ' ' && p[8] != '\t')) continue;
        p += 8;
        for (char *ctx = NULL, *tok = strtok_s(p, "+ \t\r\n", &ctx); tok; tok = strtok_s(NULL, "+ \t\r\n", &ctx))
            if (_stricmp(tok, want) == 0) on = 1;
    }
    fclose(f);
    return on;
}

// ---- the light gem ---------------------------------------------------------------------------------------------------
#define GEM_FRAMES 32
#define GEM_FINE   22   // steps from Low to High light
#define GEM_HIGH   9    // steps from High light to 100
typedef void (*VoidFn)(void);
typedef void (*ObjFn)(void *obj);
typedef int (*LoadFn)(const char *name);
typedef void (*LedFn)(int frame);
typedef int (*PropGetFn)(void *prop, int obj, void *out, void *def);

static VoidFn volatile gemInitNext, gemUpdateNext;
static ObjFn modelRef, modelUnref;
static LoadFn modelLoad;
static LedFn gemLed;
static int g_gemReady;      // the 32 models loaded at the gem's setup (else the game's 16 are used)
static int g_gemFrame = -1; // 0 darkest .. GEM_FRAMES - 1, as shown

static int PlayerObj(void)
{
    static unsigned rva;
    if (!rva) rva = api->EngineAddr("RVA_PLAYER_OBJ");
    return rva ? *(int *)AT(rva) : 0;
}

// the frame for a Level, from the player's AI_VisCtrl Low (lo) and High (hi) light
static int GemFrame(int lvl, int lo, int hi)
{
    if (lvl < lo) return 0;
    if (lvl < hi) return 1 + (lvl - lo) * GEM_FINE / (hi - lo);   // lo <= lvl < hi: 1 .. GEM_FINE
    if (hi >= 100) return GEM_FRAMES - 1;
    int k = (lvl - hi) * GEM_HIGH / (100 - hi);
    if (k > GEM_HIGH - 1) k = GEM_HIGH - 1;
    return 1 + GEM_FINE + k;
}

static void GemInitWrap(void)
{
    gemInitNext();
    g_gemFrame = -1;
    g_gemReady = 0;
    // the frames are made from the remaster's own gem: without it (thiefee off), the game's classic one stays
    if (!ModListed("thiefee")) { LOG("light gem: the remaster's look (thiefee) is off, the game's gem is kept"); return; }
    char name[16];
    for (int i = 1; i <= GEM_FRAMES; i++) {
        _snprintf_s(name, sizeof name, _TRUNCATE, "tfgem%02d", i);
        if (modelLoad(name) == -1) { LOG("light gem: model %s not found (tftweaks.kpf?), the game's gem is kept", name); return; }
    }
    g_gemReady = 1;
}

static void GemUpdateWrap(void)
{
    int player = PlayerObj();
    unsigned char *gem = *(unsigned char **)AT(RVA_GEM_OBJ);
    if (!g_gemOn || !g_gemReady || !player || !gem) { g_gemFrame = -1; gemUpdateNext(); return; }

    void *ctrlProp = *(void **)AT(RVA_PROP_VISCTRL), *visProp = *(void **)AT(RVA_PROP_VIS);
    int *ctrl = NULL, *vis = NULL;
    ((PropGetFn)(*(void ***)ctrlProp)[0xB8 / 8])(ctrlProp, player, &ctrl, AT(RVA_VISCTRL_DEF));
    ((PropGetFn)(*(void ***)visProp)[0xB8 / 8])(visProp, player, &vis, NULL);
    int lvl = vis ? vis[0] : 100;
    int lo = ctrl ? ctrl[0] : 13, hi = ctrl ? ctrl[2] : 44;
    if (hi < lo) hi = lo;
    int want = GemFrame(lvl, lo, hi);

    // the game's smoothing: at most vismeter_frame_skip frames per update, doubled for twice the frames
    if (g_gemFrame < 0) g_gemFrame = want;
    else {
        int step = *(int *)AT(RVA_GEM_SKIP) * 2, d = want - g_gemFrame;
        if (step < 1) step = 1;
        if (d > step) d = step; else if (d < -step) d = -step;
        g_gemFrame += d;
    }

    char name[16] = { 0 };
    _snprintf_s(name, sizeof name, _TRUNCATE, "tfgem%02d", GEM_FRAMES - g_gemFrame);   // tfgem01 is the brightest
    if (*(int *)(gem + 0xF0) != 1 || strncmp((char *)gem + 0xF4, name, 16)) {
        modelUnref(gem);
        *(int *)(gem + 0xF0) = 1;
        memcpy(gem + 0xF4, name, 16);
        modelRef(gem);
    }
    gemLed(16 - g_gemFrame * 16 / GEM_FRAMES);   // the LED keeps the game's 16 steps (1 brightest .. 16)
}

static const unsigned char GEM_INIT_BYTES[5] = { 0x48, 0x89, 0x5C, 0x24, 0x20 };     // mov [rsp+20h], rbx
static const unsigned char GEM_UPDATE_BYTES[5] = { 0x48, 0x89, 0x5C, 0x24, 0x10 };   // mov [rsp+10h], rbx

static void GemLog(const char *fmt, ...)
{
    char line[400];
    va_list ap;
    va_start(ap, fmt);
    _vsnprintf_s(line, sizeof line, _TRUNCATE, fmt, ap);
    va_end(ap);
    LOG("%s", line);
}

static void GemInstall(void)
{
    unsigned char *call = AT(RVA_GEM_LED_CALL);
    if (call[0] != 0xE8) { LOG("light gem: the gem's LED call isn't where it was, left out"); return; }
    gemLed = (LedFn)(call + 5 + *(int *)(call + 1));
    modelRef = (ObjFn)AT(RVA_MODEL_REF);
    modelUnref = (ObjFn)AT(RVA_MODEL_UNREF);
    modelLoad = (LoadFn)AT(RVA_MODEL_LOAD);
    if (!api->Wrap(me, AT(RVA_GEM_INIT), GEM_INIT_BYTES, sizeof GEM_INIT_BYTES, (void *)GemInitWrap, (void *volatile *)&gemInitNext, "tftweaks (light gem setup)"))
        { LOG("light gem: the gem's setup couldn't be wrapped, left out"); return; }
    if (!api->Wrap(me, AT(RVA_GEM_UPDATE), GEM_UPDATE_BYTES, sizeof GEM_UPDATE_BYTES, (void *)GemUpdateWrap, (void *volatile *)&gemUpdateNext, "tftweaks (light gem frames)"))
        { LOG("light gem: the gem's update couldn't be wrapped, left out"); return; }
    LOG("light gem: in (%d frames)", GEM_FRAMES);
}

// ---- walk by default ---------------------------------------------------------------------------------------------------
// The game's "creepon" command (+creepon = the Creep key: "creepon 1" on press, "creepon 0" on release) sets creep:
// half speed on every axis, the quiet way of moving. Here the key's state (held) and the toggle make the value the
// game gets: walk by default = creep unless held; off = the game's (creep while held); the toggle flips either.
typedef unsigned long long (*CmdFn)(void *, const char *);
static CmdFn volatile creepNext;
static int g_creepHeld, g_runToggled;

static const char *CreepValue(void)
{
    int creep = g_creepHeld ^ g_runToggled;
    if (g_walkOn) creep = !creep;
    return creep ? "1" : "0";
}
static unsigned long long CreepWrap(void *a, const char *arg)
{
    g_creepHeld = arg && atof(arg) == 1.0;   // as the game reads it
    return creepNext(a, CreepValue());
}
// the creep state again, as the key and the settings say (the movement state exists only in a mission)
static void CreepApply(void)
{
    if (!creepNext || !PlayerObj() || !*(void **)AT(RVA_PLAYER_CTRL)) return;
    creepNext(NULL, CreepValue());
}
// Dark command for the kpf's script: "tftweaks_run toggle" (the Run / walk key), "tftweaks_run sync" (a mission or
// saved game has just loaded: the game starts it without creep)
static void RunCmd(const char *arg)
{
    if (arg && _stricmp(arg, "toggle") == 0) g_runToggled = !g_runToggled;
    else if (!g_walkOn && !g_runToggled) return;   // a reminder while the game's own creep key rules: nothing to do
    CreepApply();
}
static TfeDarkCmd darkCmds[] = { { "tftweaks_run", 5, 0, (void *)RunCmd, "tftweaks_run toggle|sync: Taffer's Tweaks' walk / run", 0xFFFFFFFFull } };

static const unsigned char CREEP_BYTES[7] = { 0x48, 0x83, 0xEC, 0x28, 0x48, 0x8B, 0xCA };   // sub rsp,28h; mov rcx,rdx

static void WalkInstall(void)
{
    if (!api->Wrap(me, AT(RVA_CREEPON), CREEP_BYTES, sizeof CREEP_BYTES, (void *)CreepWrap, (void *volatile *)&creepNext, "tftweaks (creep key)"))
        { LOG("walk by default: the creepon command couldn't be wrapped, left out"); return; }
    api->AddDarkCmds(me, darkCmds, 1);
    LOG("walk by default: in");
}

// ---- ladders and ropes ----------------------------------------------------------------------------------------------
// The control step (RVA_CLIMB_CTL, ctl[0] = the physics model) builds the player's matrix from the facing pitch (model
// OFF_PITCH + the head submodel's OFF_HEAD_PITCH; + is down) only while swimming, flying or climbing, and doesn't flatten
// the result. Here, while the player climbs (model OFF_CLIMB_OBJ set), the pitch is raised to at least CLIMB_UP for that
// one call unless the view is clearly down (past CLIMB_DOWN), then put back.
#define ANG(deg) ((int)((deg) * 65536.0 / 360.0))
#define CLIMB_UP   ANG(60)    // forward on a ladder: at least this far up (sin 60 = 0.87 of the speed upwards)
#define CLIMB_DOWN ANG(35)    // looking further down than this: the game's own climbing (forward goes down)
typedef void (*CtlFn)(long long *ctl);
static CtlFn volatile climbNext;

static void ClimbWrap(long long *ctl)
{
    unsigned char *m = ctl ? (unsigned char *)ctl[0] : NULL;
    if (g_ladderOn && m && (*(unsigned *)(m + OFF_PHYS_FLAGS) & 0x800) && *(int *)(m + OFF_CLIMB_OBJ) != 0) {
        unsigned char *sub = *(unsigned char **)(m + OFF_SUBMODELS);
        short own = *(short *)(m + OFF_PITCH), head = sub ? *(short *)(sub + OFF_HEAD_PITCH) : 0;
        int p = (short)(own + head), want = p;
        if (p <= CLIMB_DOWN && p > -CLIMB_UP) want = -CLIMB_UP;
        if (want != p) {
            *(short *)(m + OFF_PITCH) = (short)(want - head);
            climbNext(ctl);
            *(short *)(m + OFF_PITCH) = own;
            return;
        }
    }
    climbNext(ctl);
}

static const unsigned char CLIMB_BYTES[7] = { 0x48, 0x8B, 0xC4, 0x48, 0x89, 0x58, 0x18 };   // mov rax,rsp; mov [rax+18h],rbx

static void LadderInstall(void)
{
    if (!api->Wrap(me, AT(RVA_CLIMB_CTL), CLIMB_BYTES, sizeof CLIMB_BYTES, (void *)ClimbWrap, (void *volatile *)&climbNext, "tftweaks (climbing controls)"))
        { LOG("ladders: the control step couldn't be wrapped, left out"); return; }
    LOG("ladders: in");
}

// ---- start-up movies ---------------------------------------------------------------------------------------------------
static void MoviesInstall(void)
{
    char v[16];
    api->Setting(me, "startMovies", v, sizeof v, "logos");
    int logos = _stricmp(v, "all") != 0, intro = _stricmp(v, "none") == 0;
    if (logos) {
        unsigned char *at = AT(RVA_LOGO_JE);
        static const unsigned char nop2[2] = { 0x90, 0x90 };   // je <play the logos>: never taken
        if (at[0] == 0x74 && api->WriteCode(me, at, nop2, 2, "tftweaks (skip the logos)")) LOG("start-up: the logos are skipped");
        else LOG("start-up: the logos' check isn't what it was, left out");
    }
    if (intro) {
        unsigned char *at = AT(RVA_INTRO_JNE);
        static const unsigned char jmp[1] = { 0xEB };          // jne <no intro>: always taken
        if (at[0] == 0x75 && api->WriteCode(me, at, jmp, 1, "tftweaks (skip the intro)")) LOG("start-up: the intro movie is skipped");
        else LOG("start-up: the intro's check isn't what it was, left out");
    }
}

// ---- subtitles ---------------------------------------------------------------------------------------------------------
// The subtitles' start-up (RVA_SUB_INIT, once as the game starts) reads subtitles_show_descr and subtitles_show_volume
// into two flags the drawing reads every frame: kept here as the game had them, and cleared while the setting is off.
// The size: the start-up (and the game's font reload) asks LoadSubtitleFontResource for "textfont" in intrface/;
// the remaster's is a VFONT text file (Podkova, size=17), and tftweaks.kpf carries the same at 50..150% as
// TFSUB050..TFSUB150 (also in ja/, zh-Hans/, zh-Hant/ with those languages' typefaces). Without the remaster's look
// (thiefee) the game's textfont is a bitmap font: left as it is. A subtitles_font_name in the player's cam_ext.cfg
// wins over both. Cutscene captions are a Kex font made at cc_size times a scale float: raised for that one call.
typedef void (*SubInitFn)(void *, void *, void *);
typedef void *(*FontLoadFn)(const char *dir, const char *name);
typedef void (*CcFontFn)(unsigned char *cc);
typedef const char *(*SubTextFn)(void *loc, const char *key);
typedef void (*CcAddFn)(void *cc, unsigned char *line, unsigned long long left, float f);
static CcAddFn volatile ccAddNext;
static SubTextFn volatile subTextNext;
static SubInitFn volatile subInitNext;
static FontLoadFn volatile subFontNext;
static CcFontFn volatile ccFontNext;
static int g_subDescr = -1, g_subVol = -1;   // the game's own flags after its start-up (-1: not run yet)
static unsigned g_subBg;                     // the game's strip colour after its start-up
static int g_subVector;                      // the remaster's look is on: its textfont is the VFONT the files copy
static unsigned char *g_cc;                  // the captions' object, once its font has been made

static void SubFlagsApply(void)
{
    if (g_subDescr < 0) return;
    *(int *)AT(RVA_SUB_SHOW_DESCR) = g_subNames ? g_subDescr : 0;
    *(int *)AT(RVA_SUB_SHOW_VOL) = g_subMarks ? g_subVol : 0;
    if (RVA_SUB_BG_COLOR) {   // 0xAABBGGRR, bit 24 = a strip at all (the game keeps alpha's low bit for it)
        unsigned rgb = g_subBg & 0x00FFFFFFu, v = g_subBg;
        if (g_subStrip == 0) v = 0;
        else if (g_subStrip == 1) v = rgb | 0x41000000u;
        else if (g_subStrip == 3) v = rgb | 0xFF000000u;
        *(unsigned *)AT(RVA_SUB_BG_COLOR) = v;
    }
}

static void SubInitWrap(void *a, void *b, void *c)
{
    subInitNext(a, b, c);
    g_subDescr = *(int *)AT(RVA_SUB_SHOW_DESCR);
    g_subVol = *(int *)AT(RVA_SUB_SHOW_VOL);
    if (RVA_SUB_BG_COLOR) g_subBg = *(unsigned *)AT(RVA_SUB_BG_COLOR);
    LOG("subtitles: the game's speaker names %s, loudness marks %s", g_subDescr ? "on" : "off", g_subVol ? "on" : "off");
    SubFlagsApply();
}

static void *SubFontWrap(const char *dir, const char *name)
{
    if (g_subSize != 100 && g_subVector && name && _stricmp(name, "textfont") == 0) {
        char mine[16];
        _snprintf_s(mine, sizeof mine, _TRUNCATE, "tfsub%03d", g_subSize);
        void *font = subFontNext(dir, mine);
        if (font) { LOG("subtitles: font %s (%d%%)", mine, g_subSize); return font; }
        LOG("subtitles: font %s not found (tftweaks.kpf?), the game's size is kept", mine);
    }
    return subFontNext(dir, name);
}

static void CcFontWrap(unsigned char *cc)
{
    if (cc) g_cc = cc;
    if (!cc || g_subSize == 100) { ccFontNext(cc); return; }
    float *scale = (float *)(cc + OFF_CC_SCALE), keep = *scale;
    *scale = keep * (float)g_subSize / 100.0f;
    ccFontNext(cc);
    *scale = keep;
}

// a line's text, read each time it is drawn: without its sounds while Sound captions is off
static const char *SubTextWrap(void *loc, const char *key)
{
    const char *text = subTextNext(loc, key);
    if (g_subSounds || !text) return text;
    static char bufs[4][SUB_TEXT_MAX];   // the game copies the text at once; a few in turn to be safe
    static int next;
    next = (next + 1) & 3;
    return SubSoundsOut(text, bufs[next], SUB_TEXT_MAX);
}

// a cutscene caption line (a kexStr: +0x10 the text, +0x18 its length): without "Garrett: " while Speaker names is
// off. The game only reads the line here, so a copy that starts after the name is passed; nothing of the game's changes.
static void CcAddWrap(void *cc, unsigned char *line, unsigned long long left, float f)
{
    if (!g_subNames && line) {
        const char *text = *(const char **)(line + 0x10);
        size_t len = *(size_t *)(line + 0x18);
        int skip = text && len < 4096 ? SubNameSkip(text, len) : 0;
        if (skip) {
            unsigned char copy[0x28];
            memcpy(copy, line, sizeof copy);
            *(const char **)(copy + 0x10) = text + skip;
            *(size_t *)(copy + 0x18) = len - (size_t)skip;
            ccAddNext(cc, copy, left, f);
            return;
        }
    }
    ccAddNext(cc, line, left, f);
}

// ---- main menu sound -----------------------------------------------------------------------------------------------------
// The menus play a page's shock2-ambient (main.rml, main_extras.rml: "main") through this lookup each time the page on
// top changes; "main" is 1, "none" (the credits') 7.
typedef int (*AmbientFn)(void *name, char *loop);
static AmbientFn volatile ambientNext;
static int AmbientWrap(void *name, char *loop)
{
    int snd = ambientNext(name, loop);
    return (snd == 1 && !g_menuSound) ? 7 : snd;
}
static const unsigned char AMBIENT_BYTES[5] = { 0x48, 0x83, 0x79, 0x18, 0x0F };   // cmp qword [rcx+18h], 0Fh

// a new size from the settings page: both fonts made again, as the game does when the screen size changes
static void SubSizeApply(void)
{
    if (g_subDescr >= 0 && g_subVector && subFontNext) ((VoidFn)AT(RVA_SUB_FONT_RELOAD))();
    if (g_cc && ccFontNext) CcFontWrap(g_cc);
}

static const unsigned char SUB_INIT_BYTES[5] = { 0x4C, 0x89, 0x44, 0x24, 0x18 };   // mov [rsp+18h], r8
static const unsigned char SUB_FONT_BYTES[5] = { 0x48, 0x89, 0x5C, 0x24, 0x08 };   // mov [rsp+8], rbx
static const unsigned char CC_FONT_BYTES[5] = { 0x48, 0x89, 0x5C, 0x24, 0x08 };    // mov [rsp+8], rbx
static const unsigned char CC_ADD_BYTES[7] = { 0x48, 0x8B, 0xC4, 0x48, 0x89, 0x58, 0x08 };   // mov rax,rsp; mov [rax+8],rbx
static const unsigned char SUB_TEXT_BYTES[9] = { 0x40, 0x53, 0x48, 0x83, 0xEC, 0x30, 0x48, 0x8B, 0xDA };   // push rbx; sub rsp,30h; mov rbx,rdx

static void SubInstall(void)
{
    if (RVA_SUB_INIT && RVA_SUB_SHOW_DESCR && RVA_SUB_SHOW_VOL &&
        api->Wrap(me, AT(RVA_SUB_INIT), SUB_INIT_BYTES, sizeof SUB_INIT_BYTES, (void *)SubInitWrap, (void *volatile *)&subInitNext, "tftweaks (subtitles' start-up)"))
        LOG("subtitles: names and marks in");
    else LOG("subtitles: the start-up couldn't be wrapped, names and marks left out");
    g_subVector = ModListed("thiefee");
    if (!g_subVector) LOG("subtitles: the remaster's look (thiefee) is off, the mission subtitles keep the game's size");
    else if (RVA_SUB_FONT_LOAD && RVA_SUB_FONT_RELOAD &&
        api->Wrap(me, AT(RVA_SUB_FONT_LOAD), SUB_FONT_BYTES, sizeof SUB_FONT_BYTES, (void *)SubFontWrap, (void *volatile *)&subFontNext, "tftweaks (subtitles' font)"))
        LOG("subtitles: size in");
    else LOG("subtitles: the font loader couldn't be wrapped, the mission subtitles keep the game's size");
    if (RVA_CC_FONT && OFF_CC_SCALE &&
        api->Wrap(me, AT(RVA_CC_FONT), CC_FONT_BYTES, sizeof CC_FONT_BYTES, (void *)CcFontWrap, (void *volatile *)&ccFontNext, "tftweaks (cutscene captions' font)"))
        LOG("subtitles: cutscene size in");
    else LOG("subtitles: the captions' font couldn't be wrapped, cutscenes keep the game's size");
    if (RVA_SUB_TEXT &&
        api->Wrap(me, AT(RVA_SUB_TEXT), SUB_TEXT_BYTES, sizeof SUB_TEXT_BYTES, (void *)SubTextWrap, (void *volatile *)&subTextNext, "tftweaks (subtitle lines' text)"))
        LOG("subtitles: sound captions in");
    else LOG("subtitles: the lines' text couldn't be wrapped, sound captions left out");
    if (RVA_CC_ADD &&
        api->Wrap(me, AT(RVA_CC_ADD), CC_ADD_BYTES, sizeof CC_ADD_BYTES, (void *)CcAddWrap, (void *volatile *)&ccAddNext, "tftweaks (cutscene caption lines)"))
        LOG("subtitles: cutscene speaker names in");
    else LOG("subtitles: the captions' lines couldn't be wrapped, cutscenes keep their speaker names");
}

// ---- the plugin --------------------------------------------------------------------------------------------------------
static void OnSetting(int event, void *data, void *user)
{
    (void)event; (void)user;
    int oldSize = g_subSize;
    ReadSettings();
    const char *key = (const char *)data;
    if (key && _stricmp(key, "walkDefault") == 0) CreepApply();
    if (key && (_stricmp(key, "subNames") == 0 || _stricmp(key, "subMarks") == 0 || _stricmp(key, "subStrip") == 0)) SubFlagsApply();
    if (key && _stricmp(key, "subSize") == 0 && g_subSize != oldSize) SubSizeApply();
}

static const TfeSigTable g_twkTable = { "tftweaks", g_twkSigDefs, TWK_SIG_COUNT, g_twkSigRva, NULL, NULL, NULL };

TFE_PLUGIN_EXPORT int TfePluginLoad(const TfeApi *a, TfePlugin *self)
{
    if (a->version < 4) return 0;   // an engine before 1.9.0 (plugin interface 4, MenuDeclare): change nothing
    api = a; me = self;
    api->SetInfo(me, "Taffer's Tweaks", TWK_VERSION);
    // every tweak is the player's own: in co-op it never stops anyone joining (Taffer's Engine 1.10.0, interface 5)
    if (TFE_API_HAS(api, SetCoop)) api->SetCoop(me, TFE_COOP_LOCAL);
    if (!ModListed("tftweaks")) { LOG("Taffer's Tweaks is off in Extras > Mods: changing nothing"); return 0; }
    int missing = api->SigResolve(me, &g_twkTable, api->exe, 0);
    if (missing) LOG("%d of the game's addresses not found: the parts that need them are left out", missing);
    ReadSettings();
    api->SettingsDeclare(me, SETTINGS);
    api->On(me, TFE_EV_SETTING, OnSetting, NULL);
    // the frames go into tftweaks.kpf now, before the game mounts it (the gem's setup checks they're there)
    if (ModListed("thiefee")) GemBuild(api->gameDir, GemLog);
    if (RVA_GEM_INIT && RVA_GEM_UPDATE && RVA_GEM_LED_CALL && RVA_MODEL_REF && RVA_MODEL_UNREF && RVA_MODEL_LOAD &&
        RVA_GEM_OBJ && RVA_GEM_SKIP && RVA_PROP_VIS && RVA_PROP_VISCTRL && RVA_VISCTRL_DEF) GemInstall();
    else LOG("light gem: left out (addresses)");
    if (RVA_CLIMB_CTL && OFF_PHYS_FLAGS && OFF_CLIMB_OBJ && OFF_SUBMODELS && OFF_PITCH && OFF_HEAD_PITCH) LadderInstall();
    else LOG("ladders: left out (addresses)");
    if (RVA_CREEPON && RVA_PLAYER_CTRL) WalkInstall(); else LOG("walk by default: left out (addresses)");
    if (RVA_LOGO_JE && RVA_INTRO_JNE) MoviesInstall(); else LOG("start-up movies: left out (addresses)");
    if (RVA_MENU_AMBIENT &&
        api->Wrap(me, AT(RVA_MENU_AMBIENT), AMBIENT_BYTES, sizeof AMBIENT_BYTES, (void *)AmbientWrap, (void *volatile *)&ambientNext, "tftweaks (menu sound)"))
        LOG("main menu sound: in");
    else LOG("main menu sound: the menus' sound lookup isn't where expected (or couldn't be wrapped), left out");
    SubInstall();
    LOG("loaded (Taffer's Engine %s)", api->engineVersion);
    return 1;
}
