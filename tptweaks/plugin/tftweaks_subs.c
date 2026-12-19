// tftweaks_subs.c: sounds taken out of subtitle lines (included by tftweaks.c; on its own in the offline test).
//
// The original missions write sounds into the spoken lines themselves: "(Coughing)", "(Muttering) Ahh, it's
// wet...", "*imitates bowstring*", in Japanese and Chinese "（咳き込む）". The game's "Enable Closed Captions" only
// hides lines whose subtitle type is non-verbal, and none of these is. SubSoundsOut drops each ( ), （ ） or * *
// part unless it holds a sentence (a . … ? ! 。？！ inside: "(May the Trickster find you in the dark...)" is
// whispered speech), then tidies the spaces. A line left with only punctuation becomes "" (the game then draws
// nothing for it).
#include <string.h>

#define SUB_TEXT_MAX 2048

// the length of a sentence mark at p (0: none)
static int SubSentenceMark(const unsigned char *p)
{
    if (*p == '.' || *p == '?' || *p == '!') return 1;
    if (p[0] == 0xE2 && p[1] == 0x80 && p[2] == 0xA6) return 3;   // …
    if (p[0] == 0xE3 && p[1] == 0x80 && p[2] == 0x82) return 3;   // 。
    if (p[0] == 0xEF && p[1] == 0xBC && (p[2] == 0x9F || p[2] == 0x81)) return 3;   // ？ ！
    return 0;
}

// the length of punctuation at p that doesn't count as words (0: a word character or the end)
static int SubPunct(const unsigned char *p)
{
    if (!*p) return 0;
    if (*p < 0x80) return (*p >= 'a' && *p <= 'z') || (*p >= 'A' && *p <= 'Z') || (*p >= '0' && *p <= '9') ? 0 : 1;
    int n = SubSentenceMark(p);
    if (n) return n;
    if (p[0] == 0xE3 && p[1] == 0x80 && (p[2] == 0x81 || p[2] == 0x8C || p[2] == 0x8D)) return 3;   // 、「」
    if (p[0] == 0xE2 && p[1] == 0x80 && (p[2] == 0x94 || p[2] == 0x93)) return 3;                   // — –
    if (p[0] == 0xC2 && p[1] == 0xA0) return 2;                                                      // no-break space
    return 0;
}

// an opening mark at p: its length, and the closing mark it wants
static int SubOpen(const unsigned char *p, const char **close)
{
    if (*p == '(') { *close = ")"; return 1; }
    if (*p == '*') { *close = "*"; return 1; }
    if (p[0] == 0xEF && p[1] == 0xBC && p[2] == 0x88) { *close = "\xEF\xBC\x89"; return 3; }   // （ ）
    return 0;
}

// text without its sounds: text itself when there's nothing to take out, else buf (n bytes), or "" for nothing left
static const char *SubSoundsOut(const char *text, char *buf, size_t n)
{
    if (!text || (!strchr(text, '(') && !strchr(text, '*') && !strstr(text, "\xEF\xBC\x88"))) return text;
    if (strlen(text) >= n) return text;
    const unsigned char *s = (const unsigned char *)text;
    size_t o = 0;
    int took = 0;
    while (*s) {
        const char *close;
        int open = SubOpen(s, &close);
        const char *end = open ? strstr((const char *)s + open, close) : NULL;
        if (!end) { buf[o++] = (char)*s++; continue; }
        int sentence = 0;
        for (const unsigned char *q = s + open; q < (const unsigned char *)end; q++) if (SubSentenceMark(q)) { sentence = 1; break; }
        size_t len = (size_t)((const unsigned char *)end - s) + strlen(close);
        if (sentence) { memcpy(buf + o, s, len); o += len; }
        else { took = 1; buf[o++] = '\x01'; }   // a gap where it was
        s += len;
    }
    buf[o] = 0;
    if (!took) return text;
    // each run of spaces and gaps: nothing at the ends, nothing before , . ! ? when a gap is in it ("Hey (cough), you"),
    // else one space (a space the line had before ! or ? stays: French writes "poussière !"); a gap alone next to a
// character outside ASCII ("だ！（咳）だが") leaves no space
    size_t w = 0;
    for (size_t r = 0; r < o; ) {
        if (buf[r] != ' ' && buf[r] != '\x01') { buf[w++] = buf[r++]; continue; }
        int gap = 0, space = 0;
        for (; r < o && (buf[r] == ' ' || buf[r] == '\x01'); r++) { if (buf[r] == ' ') space = 1; else gap = 1; }
        char next = r < o ? buf[r] : 0;
        if (w == 0 || !next || (gap && (next == ',' || next == '!' || next == '?' || (next == '.' && (r + 1 >= o || buf[r + 1] != '.'))))) continue;
        if (!space && ((unsigned char)next >= 0x80 || (unsigned char)buf[w - 1] >= 0x80)) continue;   // Japanese, Chinese: no spaces
        buf[w++] = ' ';
    }
    buf[w] = 0;
    for (const unsigned char *p = (const unsigned char *)buf; *p; ) {
        int k = SubPunct(p);
        if (!k) return *p ? buf : "";
        p += k;
    }
    return "";
}

// Cutscene captions (movies\*.srt) carry the speaker in the text: "Garrett: ", "Garrett : " (French), "少年： ".
// SubNameSkip gives how many bytes of line to skip for that name, 0 when the line doesn't start with one. A name:
// at most 24 characters (8 when it has Chinese or Japanese ones), no , ， 、 ! in it ("???" is a name), then : or ： and spaces, then more text
// that doesn't open with a quote ("Y dijo: «...»" and "他于是说道：“...”" are narration, kept whole).
static int SubNameSkip(const char *line, size_t len)
{
    const unsigned char *s = (const unsigned char *)line, *end = s + len;
    int chars = 0, wide = 0;
    const unsigned char *p = s;
    while (p < end && chars <= 24) {
        if (*p == ':') break;
        if (p + 2 < end && p[0] == 0xEF && p[1] == 0xBC && p[2] == 0x9A) break;   // ：
        if (*p == ',' || *p == '!' || *p == '\n' || *p == '"') return 0;
        if (p + 2 < end && ((p[0] == 0xEF && p[1] == 0xBC && p[2] == 0x8C) || (p[0] == 0xE3 && p[1] == 0x80 && p[2] == 0x81))) return 0;   // ， 、
        if (*p >= 0xE0) wide = 1;   // a 3-byte character: Chinese, Japanese (not é, ä, º)
        p++;
        while (p < end && (*p & 0xC0) == 0x80) p++;   // the rest of a UTF-8 character
        chars++;
    }
    if (p >= end || chars == 0 || chars > (wide ? 8 : 24)) return 0;
    p += *p == ':' ? 1 : 3;
    while (p < end && (*p == ' ' || (p + 2 < end && p[0] == 0xE3 && p[1] == 0x80 && p[2] == 0x80))) p += *p == ' ' ? 1 : 3;   // spaces, 　
    if (p >= end) return 0;
    if (*p == '"' || *p == '\'') return 0;
    if (p + 1 < end && p[0] == 0xC2 && p[1] == 0xAB) return 0;                                   // «
    if (p + 2 < end && p[0] == 0xE2 && p[1] == 0x80 && (p[2] == 0x9C || p[2] == 0x98 || p[2] == 0x9E)) return 0;   // “ ‘ „
    if (p + 2 < end && p[0] == 0xE3 && p[1] == 0x80 && (p[2] == 0x8C || p[2] == 0x8E)) return 0;  // 「 『
    return (int)(p - s);
}
