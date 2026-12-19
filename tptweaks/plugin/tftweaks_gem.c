// tftweaks_gem.c: the light gem's 32 frames, built on the player's PC (included by tftweaks.c).
//
// The frames are made from the remaster's own gem (its built-in mods/thiefee.kpf: obj/txt16/ND-lightgem.dds, a BC7 sheet
// of 16 cells 249 x 98 in 512 x 1024, and obj/UICRY01.bin, the gem's mesh), so none of its art is in Taffer's Tweaks.
// At the plugin's load, before the game mounts any mod, GemBuild writes into the player's own mods/tftweaks.kpf:
//   obj/txt16/tf-gematlas.dds   32 cells in a 4 x 8 sheet (1024 x 1024, 32-bit: Taffer's Engine loads its colours right),
//                               each as bright as the game's gem at the visibility it stands for, blended from the two
//                               originals around it; the side light (red, yellow, off) copied from the original of its
//                               kind, never blended, its kind following the visibility the frame stands for
//   obj/tfgem01..32.bin / .txt  UICRY01's mesh with its UVs moved to each cell, its materials renamed (TF-gematlas)
//   obj/tfgem_source.txt        what they were made from: they're made again only when that (or this code) changes
// The bytes depend only on the source, so every player's copy is the same (Taffer's Co-op compares mods' files).
// The kpf is written aside and then put in place: a failed build leaves it as it was.
#define BCDEC_IMPLEMENTATION
#pragma warning(push, 1)   // the vendored decoder (bcdec.h, MIT / Unlicense), as it comes
#include "bcdec.h"
#pragma warning(pop)

#define GEM_GEN_VERSION 1
#define GEM_FRAMES_N 32
#define CELL_W 249
#define CELL_H 98
#define SRC_W 512
#define SRC_H 1024
#define OUT_W 1024
#define OUT_H 1024
#define ATLAS_ROWS 8

typedef void (*GemLogFn)(const char *fmt, ...);

// ---- files and zips ---------------------------------------------------------------------------------------------------
static unsigned char *GemRead(const char *path, size_t *n)
{
    FILE *f = NULL;
    if (fopen_s(&f, path, "rb") || !f) return NULL;
    fseek(f, 0, SEEK_END);
    long len = ftell(f);
    fseek(f, 0, SEEK_SET);
    unsigned char *b = len > 0 ? (unsigned char *)malloc((size_t)len) : NULL;
    if (b && fread(b, 1, (size_t)len, f) != (size_t)len) { free(b); b = NULL; }
    fclose(f);
    if (b) *n = (size_t)len;
    return b;
}
static unsigned U16(const unsigned char *p) { return p[0] | (p[1] << 8); }
static unsigned U32(const unsigned char *p) { return p[0] | (p[1] << 8) | (p[2] << 16) | ((unsigned)p[3] << 24); }
static void P16(unsigned char *p, unsigned v) { p[0] = (unsigned char)v; p[1] = (unsigned char)(v >> 8); }
static void P32(unsigned char *p, unsigned v) { p[0] = (unsigned char)v; p[1] = (unsigned char)(v >> 8); p[2] = (unsigned char)(v >> 16); p[3] = (unsigned char)(v >> 24); }

static unsigned g_crcTab[256];
static unsigned Crc32(const unsigned char *p, size_t n)
{
    if (!g_crcTab[1]) for (unsigned i = 0; i < 256; i++) { unsigned c = i; for (int k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320u ^ (c >> 1) : c >> 1; g_crcTab[i] = c; }
    unsigned c = 0xFFFFFFFFu;
    while (n--) c = g_crcTab[(c ^ *p++) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

// one entry of a zip's central directory
typedef struct { const unsigned char *cen; unsigned method, crc, csize, usize, local; char name[260]; } ZipEnt;
// the entries of a central directory held in memory (cd .. cd + cdn); 0 when broken
static int ZipParse(const unsigned char *cdp, size_t cdn, unsigned total, ZipEnt **out, int *count)
{
    ZipEnt *list = (ZipEnt *)calloc(total ? total : 1, sizeof *list);
    if (!list) return 0;
    size_t p = 0;
    for (unsigned i = 0; i < total; i++) {
        if (p + 46 > cdn || U32(cdp + p) != 0x02014b50) { free(list); return 0; }
        unsigned nl = U16(cdp + p + 28), xl = U16(cdp + p + 30), cl = U16(cdp + p + 32);
        if (p + 46 + nl + xl + cl > cdn || nl >= sizeof list[i].name) { free(list); return 0; }
        ZipEnt *t = &list[i];
        t->cen = cdp + p; t->method = U16(cdp + p + 10); t->crc = U32(cdp + p + 16); t->csize = U32(cdp + p + 20);
        t->usize = U32(cdp + p + 24); t->local = U32(cdp + p + 42);
        memcpy(t->name, cdp + p + 46, nl); t->name[nl] = 0;
        p += 46 + nl + xl + cl;
    }
    *out = list; *count = (int)total;
    return 1;
}
// the end record of a zip whose last tail bytes are in buf (n of them, ending at the file's end): its entry count, the
// directory's size and offset; 0 when there is none
static int ZipEnd(const unsigned char *buf, size_t n, unsigned *total, unsigned *cdSize, unsigned *cdOff)
{
    if (n < 22) return 0;
    for (size_t e = n - 22; ; e--) {
        if (U32(buf + e) == 0x06054b50) { *total = U16(buf + e + 10); *cdSize = U32(buf + e + 12); *cdOff = U32(buf + e + 16); return 1; }
        if (e == 0) return 0;
    }
}
// a whole zip in memory: its entries (the directory is inside z)
static int ZipList(const unsigned char *z, size_t n, ZipEnt **out, int *count, size_t *cdOff)
{
    unsigned total, cs, co;
    size_t tail = n > 65557 ? 65557 : n;
    if (!ZipEnd(z + n - tail, tail, &total, &cs, &co) || (size_t)co + cs > n) return 0;
    *cdOff = co;
    return ZipParse(z + co, cs, total, out, count);
}
// a big zip on disk (thiefee.kpf is over 1 GB): only its directory read (*cdBuf, to free) and its entries listed
static int ZipListFile(FILE *f, unsigned char **cdBuf, ZipEnt **out, int *count)
{
    unsigned char tail[65557];
    if (_fseeki64(f, 0, SEEK_END)) return 0;
    long long len = _ftelli64(f), tn = len < (long long)sizeof tail ? len : (long long)sizeof tail;
    if (len < 22 || _fseeki64(f, len - tn, SEEK_SET) || fread(tail, 1, (size_t)tn, f) != (size_t)tn) return 0;
    unsigned total, cs, co;
    if (!ZipEnd(tail, (size_t)tn, &total, &cs, &co) || (long long)co + cs > len) return 0;
    unsigned char *cd = (unsigned char *)malloc(cs ? cs : 1);
    if (!cd || _fseeki64(f, co, SEEK_SET) || fread(cd, 1, cs, f) != cs) { free(cd); return 0; }
    if (!ZipParse(cd, cs, total, out, count)) { free(cd); return 0; }
    *cdBuf = cd;
    return 1;
}
static const ZipEnt *ZipFind(const ZipEnt *list, int count, const char *name)
{
    for (int i = 0; i < count; i++) if (!_stricmp(list[i].name, name)) return &list[i];
    return NULL;
}
// a stored entry's bytes in a zip in memory (NULL: compressed, or broken)
static const unsigned char *ZipData(const unsigned char *z, size_t n, const ZipEnt *t)
{
    if (!t || t->method != 0 || (size_t)t->local + 30 > n || U32(z + t->local) != 0x04034b50) return NULL;
    size_t d = (size_t)t->local + 30 + U16(z + t->local + 26) + U16(z + t->local + 28);
    return d + t->usize <= n ? z + d : NULL;
}
// a stored entry of a zip on disk, read (to free); NULL: compressed, or broken
static unsigned char *ZipReadFile(FILE *f, const ZipEnt *t)
{
    unsigned char lh[30];
    if (!t || t->method != 0 || _fseeki64(f, t->local, SEEK_SET) || fread(lh, 1, 30, f) != 30 || U32(lh) != 0x04034b50) return NULL;
    if (_fseeki64(f, (long long)t->local + 30 + U16(lh + 26) + U16(lh + 28), SEEK_SET)) return NULL;
    unsigned char *b = (unsigned char *)malloc(t->usize ? t->usize : 1);
    if (b && fread(b, 1, t->usize, f) != t->usize) { free(b); b = NULL; }
    return b;
}

// a growing buffer
typedef struct { unsigned char *p; size_t n, cap; int bad; } GBuf;
static void GPut(GBuf *b, const void *s, size_t n)
{
    if (b->bad || !n) return;
    if (b->n + n > b->cap) {
        size_t c = b->cap ? b->cap * 2 : 1 << 20;
        while (c < b->n + n) c *= 2;
        unsigned char *q = (unsigned char *)realloc(b->p, c);
        if (!q) { b->bad = 1; return; }
        b->p = q; b->cap = c;
    }
    memcpy(b->p + b->n, s, n); b->n += n;
}

// ---- the frames ---------------------------------------------------------------------------------------------------------
static float CellLum(const float *cell)   // the crystal's face (30-195 x 22-72): its average brightness
{
    double s = 0; int k = 0;
    for (int y = 22; y < 72; y++) for (int x = 30; x < 195; x++) {
        const float *p = cell + ((size_t)y * CELL_W + x) * 4;
        s += p[0] * 0.299 + p[1] * 0.587 + p[2] * 0.114; k++;
    }
    return (float)(s / k);
}
// the game's brightness at visibility level m: its 16 frames' centres (default Low/High light 13/44), lum[1..16]
static float GameLum(const float *lum, double m)
{
    double edges[15], px[17], py[17];
    for (int i = 0; i < 11; i++) edges[i] = 13 + 3.1 * i;
    edges[11] = 55.2; edges[12] = 66.4; edges[13] = 77.6; edges[14] = 88.8;
    int np = 0;
    px[np] = 13.0; py[np++] = lum[16];
    for (int j = 1; j < 16; j++) { double a = edges[j - 1], b = j < 15 ? edges[j] : 100.0; px[np] = (a + b) / 2; py[np++] = lum[16 - j]; }
    px[np] = 100.0; py[np++] = lum[1];
    if (m <= px[0]) return (float)py[0];
    for (int i = 0; i + 1 < np; i++) if (m <= px[i + 1]) return (float)(py[i] + (py[i + 1] - py[i]) * (m - px[i]) / (px[i + 1] - px[i]));
    return (float)py[np - 1];
}
static float GemTarget(const float *lum, int k)   // new frame k: 1 brightest .. 32 darkest (tftweaks.c GemFrame's steps)
{
    int f = GEM_FRAMES_N - k;
    if (f == 0) return lum[16];
    double a, b;
    if (f <= 22) { a = 13 + (f - 1) * 31.0 / 22; b = 13 + f * 31.0 / 22; }
    else { a = 44 + (f - 23) * 56.0 / 9; b = 44 + (f - 22) * 56.0 / 9; }
    return GameLum(lum, (a + b) / 2);
}

// The atlas (OUT_W x OUT_H RGBA bytes) from the decoded sheet (SRC_W x SRC_H RGBA bytes)
static int GemAtlas(const unsigned char *sheet, unsigned char *atlas)
{
    static float cells[17][CELL_H * CELL_W * 4];
    float lum[17];
    for (int f = 1; f <= 16; f++) {
        int col = f <= 10 ? 0 : 1, row = f <= 10 ? f - 1 : f - 11;
        for (int y = 0; y < CELL_H; y++) for (int x = 0; x < CELL_W; x++) for (int c = 0; c < 4; c++)
            cells[f][((size_t)y * CELL_W + x) * 4 + c] = sheet[(((size_t)(row * CELL_H + y)) * SRC_W + col * CELL_W + x) * 4 + c];
        lum[f] = CellLum(cells[f]);
    }
    int order[16];   // brightest first
    for (int i = 0; i < 16; i++) order[i] = i + 1;
    for (int i = 0; i < 16; i++) for (int j = i + 1; j < 16; j++) if (lum[order[j]] > lum[order[i]]) { int t = order[i]; order[i] = order[j]; order[j] = t; }
    for (size_t i = 0; i < (size_t)OUT_W * OUT_H; i++) memcpy(atlas + i * 4, sheet, 4);   // the sheet's own background
    static float cell[CELL_H * CELL_W * 4];
    for (int k = 1; k <= GEM_FRAMES_N; k++) {
        float want = GemTarget(lum, k);
        int ia = 0;
        for (int i = 0; i < 15; i++) { ia = i; if (lum[order[i]] >= want && want >= lum[order[i + 1]]) break; }
        int a = order[ia], b = order[ia + 1];
        float span = lum[a] - lum[b], t = span <= 0 ? 0.0f : (lum[a] - want) / span;
        for (size_t i = 0; i < (size_t)CELL_H * CELL_W * 4; i++) cell[i] = cells[a][i] * (1 - t) + cells[b][i] * t;
        // the side light's kind: red on tfgem01-04, off on 30-32, yellow between (from originals 1-2, 15-16, 3-14)
        int lo = k <= 4 ? 1 : k >= 30 ? 15 : 3, hi = k <= 4 ? 2 : k >= 30 ? 16 : 14, pick = lo;
        for (int f = lo; f <= hi; f++) if (fabsf(lum[f] - want) < fabsf(lum[pick] - want)) pick = f;
        // the crystal's right end (x 150-198, y 12-86) carries the side light's glow: faded over to that original there,
        // scaled to this frame's brightness; the side light and the frame beside it (x 198-249, y 6-92) copied whole
        float scale = lum[pick] > 0 ? want / lum[pick] : 1.0f;
        if (scale < 0.7f) scale = 0.7f; else if (scale > 1.4f) scale = 1.4f;
        for (int y = 12; y < 86; y++) for (int x = 150; x < 198; x++) {
            float w = (x - 150) / 48.0f;
            float *p = cell + ((size_t)y * CELL_W + x) * 4;
            const float *q = cells[pick] + ((size_t)y * CELL_W + x) * 4;
            for (int c = 0; c < 4; c++) {
                float lit = c < 3 ? q[c] * scale : q[c];
                if (lit > 255) lit = 255;
                p[c] = p[c] * (1 - w) + lit * w;
            }
        }
        for (int y = 6; y < 92; y++) for (int x = 198; x < CELL_W; x++)
            memcpy(cell + ((size_t)y * CELL_W + x) * 4, cells[pick] + ((size_t)y * CELL_W + x) * 4, 4 * sizeof(float));
        int ox = ((k - 1) / ATLAS_ROWS) * CELL_W, oy = ((k - 1) % ATLAS_ROWS) * CELL_H;
        for (int y = 0; y < CELL_H; y++) for (int x = 0; x < CELL_W; x++) for (int c = 0; c < 4; c++) {
            float v = cell[((size_t)y * CELL_W + x) * 4 + c] + 0.5f;
            atlas[(((size_t)(oy + y)) * OUT_W + ox + x) * 4 + c] = (unsigned char)(v < 0 ? 0 : v > 255 ? 255 : v);
        }
    }
    return 1;
}

// a 32-bit uncompressed DDS (A8R8G8B8: B, G, R, A in memory) of the RGBA atlas
static void GemDds(GBuf *b, const unsigned char *rgba, int w, int h)
{
    unsigned char hd[128];
    memset(hd, 0, sizeof hd);
    memcpy(hd, "DDS ", 4);
    P32(hd + 4, 124); P32(hd + 8, 0x1 | 0x2 | 0x4 | 0x8 | 0x1000);   // caps, height, width, pitch, pixel format
    P32(hd + 12, (unsigned)h); P32(hd + 16, (unsigned)w); P32(hd + 20, (unsigned)w * 4); P32(hd + 28, 1);
    P32(hd + 76, 32); P32(hd + 80, 0x41);   // pixel format: RGB + alpha
    P32(hd + 88, 32); P32(hd + 92, 0x00FF0000); P32(hd + 96, 0x0000FF00); P32(hd + 100, 0x000000FF); P32(hd + 104, 0xFF000000);
    P32(hd + 108, 0x1000);   // texture
    GPut(b, hd, sizeof hd);
    unsigned char *row = (unsigned char *)malloc((size_t)w * 4);
    if (!row) { b->bad = 1; return; }
    for (int y = 0; y < h; y++) {
        for (int x = 0; x < w; x++) {
            const unsigned char *s = rgba + ((size_t)y * w + x) * 4;
            unsigned char *d = row + (size_t)x * 4;
            d[0] = s[2]; d[1] = s[1]; d[2] = s[0]; d[3] = s[3];
        }
        GPut(b, row, (size_t)w * 4);
    }
    free(row);
}

// ---- the kpf ------------------------------------------------------------------------------------------------------------
typedef struct { char name[64]; GBuf data; } GemFile;
static int GemOurs(const char *name)   // the files this builds (taken out before they're written again)
{
    return (_strnicmp(name, "obj/tfgem", 9) == 0 && !strchr(name + 4, '/')) || _strnicmp(name, "obj/txt16/tf-gematlas.", 22) == 0;
}
// kpf with ours replaced by files[0..nf), written aside then put in place
static int GemWriteKpf(const char *path, const unsigned char *z, size_t n, const ZipEnt *ents, int count, size_t cdOff, GemFile *files, int nf, GemLogFn log)
{
    // the kept entries' records, in the order they're stored
    int *idx = (int *)malloc(sizeof(int) * (count ? count : 1));
    if (!idx) return 0;
    int kept = 0;
    for (int i = 0; i < count; i++) if (!GemOurs(ents[i].name)) idx[kept++] = i;
    for (int i = 0; i < kept; i++) for (int j = i + 1; j < kept; j++) if (ents[idx[j]].local < ents[idx[i]].local) { int t = idx[i]; idx[i] = idx[j]; idx[j] = t; }
    GBuf out = { 0 }, cen = { 0 };
    for (int i = 0; i < kept; i++) {
        const ZipEnt *t = &ents[idx[i]];
        size_t start = t->local, end = cdOff;   // the record runs to the next record (any entry's) or the directory
        for (int j = 0; j < count; j++) if (ents[j].local > start && ents[j].local < end) end = ents[j].local;
        if (end <= start || end > n) { free(idx); free(out.p); free(cen.p); log("light gem: tftweaks.kpf has a broken entry (%s)", t->name); return 0; }
        unsigned at = (unsigned)out.n;
        GPut(&out, z + start, end - start);
        unsigned nl = U16(t->cen + 28), xl = U16(t->cen + 30), cl = U16(t->cen + 32);
        unsigned char rec[46];
        memcpy(rec, t->cen, 46);
        P32(rec + 42, at);
        GPut(&cen, rec, 46);
        GPut(&cen, t->cen + 46, nl + xl + cl);
    }
    free(idx);
    const unsigned DOS_DATE = ((2026 - 1980) << 9) | (12 << 5) | 5;   // as build.py's entries: 5 December 2026, 00:00
    for (int i = 0; i < nf; i++) {
        unsigned nl = (unsigned)strlen(files[i].name), crc = Crc32(files[i].data.p, files[i].data.n), sz = (unsigned)files[i].data.n;
        unsigned at = (unsigned)out.n;
        unsigned char lh[30], ch[46];
        memset(lh, 0, sizeof lh); memset(ch, 0, sizeof ch);
        P32(lh, 0x04034b50); P16(lh + 4, 20); P16(lh + 10, 0); P16(lh + 12, DOS_DATE); P32(lh + 14, crc); P32(lh + 18, sz); P32(lh + 22, sz); P16(lh + 26, nl);
        GPut(&out, lh, 30); GPut(&out, files[i].name, nl); GPut(&out, files[i].data.p, sz);
        P32(ch, 0x02014b50); P16(ch + 4, 20); P16(ch + 6, 20); P16(ch + 12, 0); P16(ch + 14, DOS_DATE); P32(ch + 16, crc); P32(ch + 20, sz); P32(ch + 24, sz);
        P16(ch + 28, nl); P32(ch + 42, at);
        GPut(&cen, ch, 46); GPut(&cen, files[i].name, nl);
    }
    unsigned cdAt = (unsigned)out.n, total = (unsigned)(kept + nf);
    GPut(&out, cen.p, cen.n);
    unsigned char eocd[22];
    memset(eocd, 0, sizeof eocd);
    P32(eocd, 0x06054b50); P16(eocd + 8, total); P16(eocd + 10, total); P32(eocd + 12, (unsigned)cen.n); P32(eocd + 16, cdAt);
    GPut(&out, eocd, sizeof eocd);
    int cenBad = cen.bad;
    free(cen.p);
    if (out.bad || cenBad) { free(out.p); log("light gem: out of memory writing tftweaks.kpf"); return 0; }
    char tmp[MAX_PATH];
    if (_snprintf_s(tmp, sizeof tmp, _TRUNCATE, "%s.tmp", path) < 0) { free(out.p); log("light gem: the game folder's path is too long - the game's gem is kept"); return 0; }   // (review) a cut name could be the kpf itself
    FILE *f = NULL;
    int ok = !fopen_s(&f, tmp, "wb") && f && fwrite(out.p, 1, out.n, f) == out.n;
    if (f && fclose(f)) ok = 0;
    free(out.p);
    if (!ok || !MoveFileExA(tmp, path, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)) {
        DWORD err = GetLastError();
        DeleteFileA(tmp);
        log("light gem: tftweaks.kpf couldn't be written (%lu) - the game's gem is kept", err);
        return 0;
    }
    return 1;
}

// 1: the frames are in tftweaks.kpf (made now or already there); 0: they couldn't be made (logged)
static int GemBuild(const char *gameDir, GemLogFn log)
{
    char srcPath[MAX_PATH], kpfPath[MAX_PATH];
    _snprintf_s(srcPath, sizeof srcPath, _TRUNCATE, "%s\\mods\\thiefee.kpf", gameDir);
    _snprintf_s(kpfPath, sizeof kpfPath, _TRUNCATE, "%s\\mods\\tftweaks.kpf", gameDir);
    size_t kn = 0;
    FILE *sf = NULL;
    unsigned char *scd = NULL, *kpf = NULL, *dd = NULL, *md = NULL, *mt = NULL, *sheet = NULL, *atlas = NULL;
    ZipEnt *se = NULL, *ke = NULL; int sc = 0, kc = 0; size_t kcd = 0;
    int ok = 0;
    GemFile *files = NULL;
    if (fopen_s(&sf, srcPath, "rb") || !sf || !ZipListFile(sf, &scd, &se, &sc)) { log("light gem: %s couldn't be read - the game's gem is kept", srcPath); goto done; }
    const ZipEnt *dds = ZipFind(se, sc, "obj/txt16/ND-lightgem.dds"), *mesh = ZipFind(se, sc, "obj/UICRY01.bin"), *meta = ZipFind(se, sc, "obj/UICRY01.txt");
    if (!dds || !mesh) { log("light gem: thiefee.kpf hasn't the gem's sheet and mesh - the game's gem is kept"); goto done; }
    char marker[200];
    _snprintf_s(marker, sizeof marker, _TRUNCATE, "tfgem %d\r\nsheet %08x %u\r\nmesh %08x %u\r\n", GEM_GEN_VERSION, dds->crc, dds->usize, mesh->crc, mesh->usize);
    kpf = GemRead(kpfPath, &kn);
    if (!kpf || !ZipList(kpf, kn, &ke, &kc, &kcd)) { log("light gem: %s couldn't be read - the game's gem is kept", kpfPath); goto done; }
    const ZipEnt *om = ZipFind(ke, kc, "obj/tfgem_source.txt");
    const unsigned char *old = ZipData(kpf, kn, om);
    if (old && om->usize == strlen(marker) && !memcmp(old, marker, om->usize)) { ok = 1; goto done; }   // made already

    dd = ZipReadFile(sf, dds); md = ZipReadFile(sf, mesh); mt = meta ? ZipReadFile(sf, meta) : NULL;
    if (!dd || !md) { log("light gem: thiefee.kpf's gem files couldn't be read (stored as they were?) - the game's gem is kept"); goto done; }
    // the sheet: DDS with a DX10 header, BC7 (DXGI 98), 512 x 1024, the first level
    if (dds->usize < 148 + (size_t)(SRC_W / 4) * (SRC_H / 4) * 16 || memcmp(dd, "DDS ", 4) || memcmp(dd + 84, "DX10", 4) || U32(dd + 128) != 98
        || U32(dd + 12) != SRC_H || U32(dd + 16) != SRC_W) { log("light gem: ND-lightgem.dds isn't the 512 x 1024 BC7 sheet it was - the game's gem is kept"); goto done; }
    sheet = (unsigned char *)malloc((size_t)SRC_W * SRC_H * 4);
    atlas = (unsigned char *)malloc((size_t)OUT_W * OUT_H * 4);
    files = (GemFile *)calloc(2 * GEM_FRAMES_N + 2, sizeof *files);
    if (!sheet || !atlas || !files) { log("light gem: out of memory"); goto done; }
    const unsigned char *blk = dd + 148;
    for (int by = 0; by < SRC_H / 4; by++) for (int bx = 0; bx < SRC_W / 4; bx++, blk += 16)
        bcdec_bc7(blk, sheet + ((size_t)by * 4 * SRC_W + bx * 4) * 4, SRC_W * 4);
    GemAtlas(sheet, atlas);
    int nf = 0;
    strcpy_s(files[nf].name, sizeof files[nf].name, "obj/txt16/tf-gematlas.dds");
    GemDds(&files[nf++].data, atlas, OUT_W, OUT_H);
    // the mesh: its UVs (in frame 1's cell, the sheet's top left) moved to each cell; "ND-lightgem" (twice) renamed
    if (mesh->usize < 110 || memcmp(md, "LGMD", 4)) { log("light gem: UICRY01.bin isn't a model - the game's gem is kept"); goto done; }
    unsigned uvOff = U32(md + 78), uvEnd = mesh->usize;
    for (int s = 0; s < 7; s++) { unsigned o = U32(md + 82 + 4 * s); if (o > uvOff && o < uvEnd) uvEnd = o; }   // the next section
    int stems = 0;
    for (size_t i = 0; i + 11 <= mesh->usize; i++) if (!memcmp(md + i, "ND-lightgem", 11)) stems++;
    if (stems != 2 || uvOff < 110 || uvEnd > mesh->usize || uvOff >= uvEnd || uvEnd - uvOff < 8) { log("light gem: UICRY01.bin isn't laid out as it was - the game's gem is kept"); goto done; }
    for (int k = 1; k <= GEM_FRAMES_N; k++) {
        GBuf *b = &files[nf].data;
        _snprintf_s(files[nf].name, sizeof files[nf].name, _TRUNCATE, "obj/tfgem%02d.bin", k);
        GPut(b, md, mesh->usize);
        if (b->bad) { log("light gem: out of memory"); goto done; }
        for (size_t i = 0; i + 11 <= b->n; i++) if (!memcmp(b->p + i, "ND-lightgem", 11)) memcpy(b->p + i, "TF-gematlas", 11);
        int ox = ((k - 1) / ATLAS_ROWS) * CELL_W, oy = ((k - 1) % ATLAS_ROWS) * CELL_H;
        for (unsigned o = uvOff; o + 8 <= uvEnd; o += 8) {
            float u, v;
            memcpy(&u, b->p + o, 4); memcpy(&v, b->p + o + 4, 4);
            u = (u * SRC_W + ox) / OUT_W; v = (v * SRC_H + oy) / OUT_H;
            memcpy(b->p + o, &u, 4); memcpy(b->p + o + 4, &v, 4);
        }
        nf++;
        if (mt) {   // the remaster's model info beside it, with this model's name
            _snprintf_s(files[nf].name, sizeof files[nf].name, _TRUNCATE, "obj/tfgem%02d.txt", k);
            char nm[16];
            _snprintf_s(nm, sizeof nm, _TRUNCATE, "TFGEM%02d", k);
            for (size_t i = 0; i < meta->usize; ) {
                if (i + 9 <= meta->usize && !memcmp(mt + i, "\"UICRY01\"", 9)) { GPut(&files[nf].data, "\"", 1); GPut(&files[nf].data, nm, strlen(nm)); GPut(&files[nf].data, "\"", 1); i += 9; }
                else GPut(&files[nf].data, mt + i++, 1);
            }
            nf++;
        }
    }
    strcpy_s(files[nf].name, sizeof files[nf].name, "obj/tfgem_source.txt");
    GPut(&files[nf++].data, marker, strlen(marker));
    for (int i = 0; i < nf; i++) if (files[i].data.bad) { log("light gem: out of memory"); goto done; }
    ok = GemWriteKpf(kpfPath, kpf, kn, ke, kc, kcd, files, nf, log);
    if (ok) log("light gem: %d frames made from thiefee.kpf into tftweaks.kpf", GEM_FRAMES_N);
done:
    if (sf) fclose(sf);
    if (files) { for (int i = 0; i < 2 * GEM_FRAMES_N + 2; i++) free(files[i].data.p); free(files); }
    free(sheet); free(atlas); free(se); free(ke); free(scd); free(kpf); free(dd); free(md); free(mt);
    return ok;
}
