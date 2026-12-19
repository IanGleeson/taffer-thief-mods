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

#define TWK_VERSION "0.3.0"

static const TfeApi *api;
static TfePlugin *me;
#define LOG(...) api->Log(me, __FILE__, __LINE__, __VA_ARGS__)
#define AT(rva) (api->exe + (rva))

static void GemLog(const char *fmt, ...);
#include "tftweaks_gem.c"   // the gem's frames, built on the player's PC from the remaster's own gem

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
    "    \"help\": \"The company logos, and the intro movie before the main menu. From the next time the game starts.\" }"
    "] }";

static volatile int g_gemOn, g_walkOn, g_ladderOn;
static void ReadSettings(void)
{
    g_gemOn = api->SettingInt(me, "lightGem", 1);
    g_ladderOn = api->SettingInt(me, "ladderUp", 1);
    g_walkOn = api->SettingInt(me, "walkDefault", 0);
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

// ---- the plugin --------------------------------------------------------------------------------------------------------
static void OnSetting(int event, void *data, void *user)
{
    (void)event; (void)user;
    ReadSettings();
    if (data && _stricmp((const char *)data, "walkDefault") == 0) CreepApply();
}

static const TfeSigTable g_twkTable = { "tftweaks", g_twkSigDefs, TWK_SIG_COUNT, g_twkSigRva, NULL, NULL, NULL };

TFE_PLUGIN_EXPORT int TfePluginLoad(const TfeApi *a, TfePlugin *self)
{
    if (a->version < TFE_API_VERSION) return 0;   // an older engine: change nothing
    api = a; me = self;
    api->SetInfo(me, "Taffer's Tweaks", TWK_VERSION);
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
    LOG("loaded (Taffer's Engine %s)", api->engineVersion);
    return 1;
}
