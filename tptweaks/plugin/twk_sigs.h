// twk_sigs.h - written by make_sigs.py (twk_sigs.txt): do not edit. Patterns made from Thief1Remastered.exe 6B10AA78,
// checked against 6B1C7F6F (hints = the addresses in that build, tried first).
// kind 0: code, address = match + off. kind 1: data, address = match + end + disp32 at match + dispOff (+ addend);
// kind 2: data read image-base-relative ([reg+reg*4+disp32]), address = disp32 at match + dispOff (+ addend);
// kind 3: a structure offset, the signed disp8/disp32/imm32 at match + dispOff (end = its size, 1 or 4), hint =
// its value in the checked build; the proxy uses the value read from the code;
// pat2 (when present) is a second reference that has to agree. at/at2 = where the pattern starts and hint =
// the address, both in the checked build: tried first, the code is scanned only when they do not match.

enum {
    TWK_SIG_RVA_GEM_INIT,
    TWK_SIG_RVA_GEM_UPDATE,
    TWK_SIG_RVA_GEM_LED_CALL,
    TWK_SIG_RVA_MODEL_REF,
    TWK_SIG_RVA_MODEL_UNREF,
    TWK_SIG_RVA_MODEL_LOAD,
    TWK_SIG_RVA_GEM_OBJ,
    TWK_SIG_RVA_GEM_SKIP,
    TWK_SIG_RVA_PROP_VIS,
    TWK_SIG_RVA_PROP_VISCTRL,
    TWK_SIG_RVA_VISCTRL_DEF,
    TWK_SIG_RVA_LOGO_JE,
    TWK_SIG_RVA_INTRO_JNE,
    TWK_SIG_RVA_CREEPON,
    TWK_SIG_RVA_PLAYER_CTRL,
    TWK_SIG_RVA_CLIMB_CTL,
    TWK_SIG_OFF_PHYS_FLAGS,
    TWK_SIG_OFF_CLIMB_OBJ,
    TWK_SIG_OFF_SUBMODELS,
    TWK_SIG_OFF_PITCH,
    TWK_SIG_OFF_HEAD_PITCH,
    TWK_SIG_RVA_SUB_INIT,
    TWK_SIG_RVA_SUB_FONT_LOAD,
    TWK_SIG_RVA_SUB_FONT_RELOAD,
    TWK_SIG_RVA_SUB_SHOW_DESCR,
    TWK_SIG_RVA_SUB_SHOW_VOL,
    TWK_SIG_RVA_CC_FONT,
    TWK_SIG_OFF_CC_SCALE,
    TWK_SIG_RVA_SUB_TEXT,
    TWK_SIG_RVA_CC_ADD,
    TWK_SIG_RVA_SUB_BG_COLOR,
    TWK_SIG_RVA_MENU_AMBIENT,
    TWK_SIG_COUNT
};

#ifndef SIGDEF_DEFINED
#define SIGDEF_DEFINED
typedef struct { const char *name; unsigned char mod, kind; int off; const char *pat;
                 int dispOff, end, addend; const char *pat2; int dispOff2, end2; unsigned at, at2, hint; } SigDef;
#endif

static const SigDef g_twkSigDefs[TWK_SIG_COUNT] = {
    { "RVA_GEM_INIT", 0, 0, 0, "48 89 5C 24 20 55 56 57 41 54 41 55 41 56 41 57 48 8D 6C 24 D9 48 81 EC B0 00 00 00 48 8B 05 ?? ?? ?? ??", 0, 0, 0, 0, 0, 0, 0x44F8C0u, 0, 0x44F8C0u },
    { "RVA_GEM_UPDATE", 0, 0, 0, "48 89 5C 24 10 57 48 83 EC 40 48 8B 0D ?? ?? ?? ??", 0, 0, 0, 0, 0, 0, 0x44FEC0u, 0, 0x44FEC0u },
    { "RVA_GEM_LED_CALL", 0, 0, 7, "E8 ?? ?? ?? ?? 8B CF E8 ?? ?? ?? ?? 48 8B 5C 24 58", 0, 0, 0, 0, 0, 0, 0x4501DBu, 0, 0x4501E2u },
    { "RVA_MODEL_REF", 0, 0, 0, "48 89 5C 24 20 55 56 57 48 83 EC 30 8B 3D ?? ?? ?? ??", 0, 0, 0, 0, 0, 0, 0x465800u, 0, 0x465800u },
    { "RVA_MODEL_UNREF", 0, 0, 0, "40 53 48 83 EC 20 48 8B D9 8B 89 F0 00 00 00 83 E9 01", 0, 0, 0, 0, 0, 0, 0x4659E0u, 0, 0x4659E0u },
    { "RVA_MODEL_LOAD", 0, 0, 0, "40 56 48 83 EC 20 48 8B F1 E8 ?? ?? ?? ?? 83 F8 FF", 0, 0, 0, 0, 0, 0, 0x546700u, 0, 0x546700u },
    { "RVA_GEM_OBJ", 0, 1, 0, "48 8B 0D ?? ?? ?? ?? 48 8B F0 48 8B E8 48 C1 EE 20", 3, 7, 0, "48 89 35 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? C7 45 67 64 00 00 00", 3, 7, 0x423E65u, 0x44F9DAu, 0xF723AE8u },
    { "RVA_GEM_SKIP", 0, 1, 0, "4C 8D 05 ?? ?? ?? ?? 41 8B D6 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 0F 10 45 B7", 3, 7, 0, "3B 0D ?? ?? ?? ?? 0F 4D 0D ?? ?? ?? ?? 0F AF D1", 2, 6, 0x44FABFu, 0x450142u, 0xF676ECu },
    { "RVA_PROP_VIS", 0, 1, 0, "48 8B 0D ?? ?? ?? ?? 4C 8D 84 24 A8 00 00 00 45 33 C9", 3, 7, 0, "48 8B 0D ?? ?? ?? ?? 48 8B 01 45 33 C9 4C 8D 45 77 8B D7", 3, 7, 0x3C1D47u, 0x3C3278u, 0x157BE18u },
    { "RVA_PROP_VISCTRL", 0, 1, 0, "48 8B 0D ?? ?? ?? ?? 4C 8D 0D ?? ?? ?? ?? 49 8B F8", 3, 7, 0, "48 8B 0D ?? ?? ?? ?? 48 8B 01 4C 8D 0D ?? ?? ?? ?? 4C 8D 45 7F", 3, 7, 0x3C1D0Au, 0x3C32AEu, 0x157BE20u },
    { "RVA_VISCTRL_DEF", 0, 1, 0, "C7 05 ?? ?? ?? ?? 0D 00 00 00 C7 05 ?? ?? ?? ?? 13 00 00 00", 2, 10, 0, "4C 8D 0D ?? ?? ?? ?? 49 8B F8 0F 29 7C 24 60 48 8B DA", 3, 7, 0x3BF606u, 0x3C1D11u, 0x157BC28u },
    { "RVA_LOGO_JE", 0, 0, 0, "74 12 48 8B 5C 24 50 48 83 C4 20 41 5E 5F 5E E9 ?? ?? ?? ??", 0, 0, 0, 0, 0, 0, 0x15F58Fu, 0, 0x15F58Fu },
    { "RVA_INTRO_JNE", 0, 0, 0, "75 0C 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 33 FF", 0, 0, 0, 0, 0, 0, 0x4380DBu, 0, 0x4380DBu },
    { "RVA_CREEPON", 0, 0, 0, "48 83 EC 28 48 8B CA E8 ?? ?? ?? ?? 48 8B 0D ?? ?? ?? ?? 0F 57 C9 66 0F 2E C1 7A 02 74 17", 0, 0, 0, 0, 0, 0, 0x499070u, 0, 0x499070u },
    { "RVA_PLAYER_CTRL", 0, 1, 0, "48 8B 0D ?? ?? ?? ?? F3 0F 58 C0 48 8B 5C 24 30", 3, 7, 0, "48 8B 05 ?? ?? ?? ?? 83 78 24 07 75 23 66 0F 1F 84 00 00 00 00 00", 3, 7, 0x160DF2u, 0x16DB0Au, 0xF721D00u },
    { "RVA_CLIMB_CTL", 0, 0, 0, "48 8B C4 48 89 58 18 57 48 81 EC A0 00 00 00 83 79 10 00", 0, 0, 0, 0, 0, 0, 0x4F9DC0u, 0, 0x4F9DC0u },
    { "OFF_PHYS_FLAGS", 0, 3, 0, "F7 47 ?? 00 08 00 00 74 68 F3 0F 10 05 ?? ?? ?? ??", 2, 1, 0, 0, 0, 0, 0x4F9E0Fu, 0, 0x30u },
    { "OFF_CLIMB_OBJ", 0, 3, 0, "39 B7 ?? ?? ?? ?? 75 0A 66 89 B4 24 B2 00 00 00", 2, 4, 0, 0, 0, 0, 0x4F9E36u, 0, 0xC4u },
    { "OFF_SUBMODELS", 0, 3, 0, "48 8B 87 ?? ?? ?? ?? 0F B7 4F 56 66 03 48 12 66 89 8C 24 B2 00 00 00", 3, 4, 0, "48 8B 87 ?? ?? ?? ?? 48 8D 94 24 B0 00 00 00 0F B7 4F 58", 3, 4, 0x4F9E48u, 0x4F9E5Fu, 0x11Cu },
    { "OFF_PITCH", 0, 3, 0, "0F B7 4F ?? 66 03 48 12 66 89 8C 24 B2 00 00 00", 3, 1, 0, 0, 0, 0, 0x4F9E4Fu, 0, 0x56u },
    { "OFF_HEAD_PITCH", 0, 3, 0, "66 03 48 ?? 66 89 8C 24 B2 00 00 00 48 8B 87 1C 01 00 00", 3, 1, 0, 0, 0, 0, 0x4F9E53u, 0, 0x12u },
    { "RVA_SUB_INIT", 0, 0, 0, "4C 89 44 24 18 48 89 54 24 10 48 89 4C 24 08 55 53 56 57 48 8B EC", 0, 0, 0, 0, 0, 0, 0x4BA3D0u, 0, 0x4BA3D0u },
    { "RVA_SUB_FONT_LOAD", 0, 0, 0, "48 89 5C 24 08 48 89 74 24 10 55 57 41 56 48 8D AC 24 70 FE FF FF", 0, 0, 0, 0, 0, 0, 0x4B9010u, 0, 0x4B9010u },
    { "RVA_SUB_FONT_RELOAD", 0, 0, 0, "48 83 EC 28 48 8B 15 ?? ?? ?? ?? 48 85 D2 74 17", 0, 0, 0, 0, 0, 0, 0x4BA8E0u, 0, 0x4BA8E0u },
    { "RVA_SUB_SHOW_DESCR", 0, 1, 0, "83 3D ?? ?? ?? ?? 00 0F 84 ?? ?? ?? ?? 48 83 7F 10 00", 2, 7, 0, "83 3D ?? ?? ?? ?? 00 0F 95 44 24 38 8B 05 ?? ?? ?? ??", 2, 7, 0x4B87BBu, 0x4B8DBBu, 0xF725C04u },
    { "RVA_SUB_SHOW_VOL", 0, 1, 0, "83 3D ?? ?? ?? ?? 00 74 0E 83 3D ?? ?? ?? ?? 00 C6 44 24 41 01", 2, 7, 0, "89 05 ?? ?? ?? ?? C7 45 30 14 00 00 00 C7 45 34 28 00 00 00", 2, 6, 0x4B8DDDu, 0x4BA69Du, 0xF725BF8u },
    { "RVA_CC_FONT", 0, 0, 0, "48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 55 41 56 41 57 48 83 EC 50", 0, 0, 0, 0, 0, 0, 0x64980u, 0, 0x64980u },
    { "OFF_CC_SCALE", 0, 3, 0, "F3 0F 59 85 ?? ?? ?? ?? F3 0F 2C C0 89 44 24 20", 4, 4, 0, 0, 0, 0, 0x64AD2u, 0, 0xB4u },
    { "RVA_SUB_TEXT", 0, 0, 0, "40 53 48 83 EC 30 48 8B DA 48 85 D2 75 08 33 C0 48 83 C4 30 5B C3 80 3A 24 75 73 E8 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 89 4C 24 20 48 C7 44 24 28 09 00 00 00", 0, 0, 0, 0, 0, 0, 0x3819D0u, 0, 0x3819D0u },
    { "RVA_CC_ADD", 0, 0, 0, "48 8B C4 48 89 58 08 48 89 70 10 48 89 78 18 55 41 54 41 55 41 56 41 57 48 8D 68 88", 0, 0, 0, 0, 0, 0, 0x64B60u, 0, 0x64B60u },
    { "RVA_SUB_BG_COLOR", 0, 1, 0, "8B 05 ?? ?? ?? ?? 89 44 24 3C 83 3D ?? ?? ?? ?? 00", 2, 6, 0, "89 05 ?? ?? ?? ?? 75 07 EB 0F B8 00 00 00 7E 0F BA E8 18", 2, 6, 0x4B8DC7u, 0x4BA75Cu, 0xF725C00u },
    { "RVA_MENU_AMBIENT", 0, 0, 0, "48 83 79 18 0F 76 03 48 8B 09 0F B6 01 49 B8 25 23 22 84 E4 9C F2 CB", 0, 0, 0, 0, 0, 0, 0x27F260u, 0, 0x27F260u },
};

static unsigned g_twkSigRva[TWK_SIG_COUNT];

#define RVA_GEM_INIT (g_twkSigRva[TWK_SIG_RVA_GEM_INIT])
#define RVA_GEM_UPDATE (g_twkSigRva[TWK_SIG_RVA_GEM_UPDATE])
#define RVA_GEM_LED_CALL (g_twkSigRva[TWK_SIG_RVA_GEM_LED_CALL])
#define RVA_MODEL_REF (g_twkSigRva[TWK_SIG_RVA_MODEL_REF])
#define RVA_MODEL_UNREF (g_twkSigRva[TWK_SIG_RVA_MODEL_UNREF])
#define RVA_MODEL_LOAD (g_twkSigRva[TWK_SIG_RVA_MODEL_LOAD])
#define RVA_GEM_OBJ (g_twkSigRva[TWK_SIG_RVA_GEM_OBJ])
#define RVA_GEM_SKIP (g_twkSigRva[TWK_SIG_RVA_GEM_SKIP])
#define RVA_PROP_VIS (g_twkSigRva[TWK_SIG_RVA_PROP_VIS])
#define RVA_PROP_VISCTRL (g_twkSigRva[TWK_SIG_RVA_PROP_VISCTRL])
#define RVA_VISCTRL_DEF (g_twkSigRva[TWK_SIG_RVA_VISCTRL_DEF])
#define RVA_LOGO_JE (g_twkSigRva[TWK_SIG_RVA_LOGO_JE])
#define RVA_INTRO_JNE (g_twkSigRva[TWK_SIG_RVA_INTRO_JNE])
#define RVA_CREEPON (g_twkSigRva[TWK_SIG_RVA_CREEPON])
#define RVA_PLAYER_CTRL (g_twkSigRva[TWK_SIG_RVA_PLAYER_CTRL])
#define RVA_CLIMB_CTL (g_twkSigRva[TWK_SIG_RVA_CLIMB_CTL])
#define OFF_PHYS_FLAGS (g_twkSigRva[TWK_SIG_OFF_PHYS_FLAGS])
#define OFF_CLIMB_OBJ (g_twkSigRva[TWK_SIG_OFF_CLIMB_OBJ])
#define OFF_SUBMODELS (g_twkSigRva[TWK_SIG_OFF_SUBMODELS])
#define OFF_PITCH (g_twkSigRva[TWK_SIG_OFF_PITCH])
#define OFF_HEAD_PITCH (g_twkSigRva[TWK_SIG_OFF_HEAD_PITCH])
#define RVA_SUB_INIT (g_twkSigRva[TWK_SIG_RVA_SUB_INIT])
#define RVA_SUB_FONT_LOAD (g_twkSigRva[TWK_SIG_RVA_SUB_FONT_LOAD])
#define RVA_SUB_FONT_RELOAD (g_twkSigRva[TWK_SIG_RVA_SUB_FONT_RELOAD])
#define RVA_SUB_SHOW_DESCR (g_twkSigRva[TWK_SIG_RVA_SUB_SHOW_DESCR])
#define RVA_SUB_SHOW_VOL (g_twkSigRva[TWK_SIG_RVA_SUB_SHOW_VOL])
#define RVA_CC_FONT (g_twkSigRva[TWK_SIG_RVA_CC_FONT])
#define OFF_CC_SCALE (g_twkSigRva[TWK_SIG_OFF_CC_SCALE])
#define RVA_SUB_TEXT (g_twkSigRva[TWK_SIG_RVA_SUB_TEXT])
#define RVA_CC_ADD (g_twkSigRva[TWK_SIG_RVA_CC_ADD])
#define RVA_SUB_BG_COLOR (g_twkSigRva[TWK_SIG_RVA_SUB_BG_COLOR])
#define RVA_MENU_AMBIENT (g_twkSigRva[TWK_SIG_RVA_MENU_AMBIENT])
