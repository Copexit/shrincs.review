/* Probe 2: is the comb-entry residue at gcc -O3 -mgeneral-regs-only the same words,
 * word-at-a-time, or nothing at all?
 *
 * For each call: paint 192 KiB below main with 0xA5, call, copy, then for
 *   - the entry the last comb step selects (expected from scalar + scalar_offset), and
 *   - three control entries in the same block,
 * count how many of that entry's stored 64-bit words appear in the copy, using only words
 * whose value is unique among the 352 entries (so a hit is not a coincidence of zeros or a
 * repeated low-entropy word). Also runs a no-call pass for the background rate.
 */
#include "secp521r1.c"
#include <stdio.h>

#define DEPTH (192 * 1024)
static unsigned char g_copy[DEPTH];
static uintptr_t g_poison_buf, g_capture_buf, g_callee_sp;
static void opaque(void *p) { __asm__ __volatile__("" : : "r"(p) : "memory"); }
__attribute__((noinline)) static void poison(void) { volatile unsigned char buf[DEPTH]; size_t i; for (i = 0; i < DEPTH; i++) buf[i] = 0xA5; g_poison_buf = (uintptr_t)buf; opaque((void *)buf); }
__attribute__((noinline)) static void capture(void) { unsigned char buf[DEPTH]; opaque(buf); g_capture_buf = (uintptr_t)buf; memcpy(g_copy, buf, DEPTH); opaque(g_copy); }
__attribute__((noinline)) static void direct_gen(const p521_ecmult_gen_context *g, p521_gej *r, const p521_scalar *k) {
    uintptr_t sp; __asm__ __volatile__("mov %%rsp,%0" : "=r"(sp)); g_callee_sp = sp;
    p521_ecmult_gen(g, r, k);
}

static int expected_last_index(const secp521r1_context *ctx, const p521_scalar *gn) {
    p521_scalar d; uint32_t recoded[(COMB_BITS + 31) >> 5]; int i; uint32_t bits = 0, sign, tooth, bit_pos;
    memset(recoded, 0, sizeof(recoded));
    p521_scalar_add(&d, &ctx->ecmult_gen_ctx.scalar_offset, gn);
    for (i = 0; i < 2 * P521_SC_WORDS && i < ((COMB_BITS + 31) >> 5); ++i) recoded[i] = p521_scalar_get_bits_limb32(&d, (unsigned int)(32 * i), 32);
    bit_pos = (COMB_BLOCKS - 1) * COMB_TEETH * COMB_SPACING;
    for (tooth = 0; tooth < COMB_TEETH; ++tooth) { bits ^= ((recoded[bit_pos >> 5] >> (bit_pos & 31)) & 1U) << tooth; bit_pos += COMB_SPACING; }
    sign = (bits >> (COMB_TEETH - 1)) & 1;
    return (int)((bits ^ ((uint32_t)0 - sign)) & (COMB_POINTS - 1));
}

/* uniqueness census of the 352 * 18 stored words */
static uint64_t word_of[COMB_BLOCKS][COMB_POINTS][2 * P521_FE_WORDS];
static int unique_word[COMB_BLOCKS][COMB_POINTS][2 * P521_FE_WORDS];
static void census_words(void) {
    uint64_t all[COMB_BLOCKS * COMB_POINTS * 2 * P521_FE_WORDS]; int n = 0, bl, ix, w, k, j;
    for (bl = 0; bl < COMB_BLOCKS; bl++) for (ix = 0; ix < COMB_POINTS; ix++)
        for (w = 0; w < 2 * P521_FE_WORDS; w++) { memcpy(&word_of[bl][ix][w], (const unsigned char *)&p521_ecmult_gen_prec_table[bl][ix] + 8 * w, 8); all[n++] = word_of[bl][ix][w]; }
    for (bl = 0; bl < COMB_BLOCKS; bl++) for (ix = 0; ix < COMB_POINTS; ix++) for (w = 0; w < 2 * P521_FE_WORDS; w++) {
        int dup = 0; for (j = 0; j < n; j++) if (all[j] == word_of[bl][ix][w]) dup++;
        unique_word[bl][ix][w] = (dup == 1);
    }
}

/* returns number of unique words of this entry found; fills offsets */
static int probe_entry(int bl, int ix, size_t *offs, int *which) {
    int w, cnt = 0; size_t off;
    for (w = 0; w < 2 * P521_FE_WORDS; w++) {
        const unsigned char *kw = (const unsigned char *)&word_of[bl][ix][w];
        if (!unique_word[bl][ix][w]) continue;
        for (off = 0; off + 8 <= DEPTH; off++) if (g_copy[off] == kw[0] && memcmp(g_copy + off, kw, 8) == 0) { offs[cnt] = off; which[cnt] = w; cnt++; break; }
    }
    return cnt;
}

int main(int argc, char **argv) {
    int verbose = (argc > 1);
    secp521r1_context *ctx; static unsigned char sk66[66], seed[32], tweak[66];
    static secp521r1_pubkey pub; static secp521r1_keypair kp; static secp521r1_hd_xpriv xm;
    static p521_scalar sk, tw; static p521_gej r;
    size_t offs[32]; int which[32];
    int kv, i, cnt, exp, c1, c2, c3;

    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    census_words();
    printf("PROBE2 comb %dx%dx%d P521_FE_WORDS=%d sizeof(ge_storage)=%d region=%dKiB\n", COMB_BLOCKS, COMB_TEETH, COMB_SPACING,
           (int)P521_FE_WORDS, (int)sizeof(p521_ge_storage), DEPTH / 1024);

    /* background: paint, copy, no call at all */
    poison(); capture();
    printf("no-call control: cached_base poison=%#lx capture=%#lx delta=%#lx\n",
           (unsigned long)g_poison_buf, (unsigned long)g_capture_buf, (unsigned long)(g_poison_buf - g_capture_buf));
    for (kv = 0; kv < 3; kv++) {
        int e0, e1, e2, e3;
        for (i = 0; i < 66; i++) { sk66[i] = (unsigned char)(0x11 + 3 * i + 29 * kv * (i + 1)); tweak[i] = (unsigned char)(0x77 ^ (5 * i)); }
        sk66[0] = 0; tweak[0] = 0;
        for (i = 0; i < 32; i++) seed[i] = (unsigned char)(0x51 + 7 * i + kv);
        p521_scalar_set_b66(&sk, sk66, NULL); p521_scalar_set_b66(&tw, tweak, NULL);
        if (!secp521r1_hd_master(ctx, &xm, seed, 32)) return 2;
        exp = expected_last_index(ctx, &sk);
        c1 = (exp + 1) % COMB_POINTS; c2 = (exp + 13) % COMB_POINTS; c3 = (exp + 27) % COMB_POINTS;
        e0 = 0; poison(); capture(); e0 = probe_entry(COMB_BLOCKS - 1, exp, offs, which);
        printf("key %d no-call-background: expected-entry words=%d\n", kv, e0);

#define RUN(label, call) do { poison(); g_callee_sp = 0; (call); capture(); \
        cnt = probe_entry(COMB_BLOCKS - 1, exp, offs, which); \
        printf("  key %d %-20s EXPECTED idx=%2d words=%2d/18", kv, label, exp, cnt); \
        if (verbose && cnt) { int q; printf(" ["); for (q = 0; q < cnt; q++) { \
            long rel = (long)((intptr_t)(g_capture_buf + offs[q]) - (intptr_t)g_callee_sp); \
            if (g_callee_sp) printf("%s%s[%d]@rsp%+ld", q ? " " : "", which[q] < P521_FE_WORDS ? "x" : "y", which[q] % P521_FE_WORDS, rel); \
            else printf("%s%s[%d]@region+0x%zx", q ? " " : "", which[q] < P521_FE_WORDS ? "x" : "y", which[q] % P521_FE_WORDS, offs[q]); } printf("]"); } \
        printf("  ctl%d=%d ctl%d=%d ctl%d=%d\n", c1, probe_entry(COMB_BLOCKS - 1, c1, offs + 20, which + 20), \
               c2, probe_entry(COMB_BLOCKS - 1, c2, offs + 24, which + 24), c3, probe_entry(COMB_BLOCKS - 1, c3, offs + 28, which + 28)); } while (0)
        RUN("direct_ecmult_gen", direct_gen(&ctx->ecmult_gen_ctx, &r, &sk));
        RUN("ec_pubkey_create", secp521r1_ec_pubkey_create(ctx, &pub, sk66));
        RUN("keypair_create", secp521r1_keypair_create(ctx, &kp, sk66));
    }
    (void)tw; (void)xm; (void)i;
    return 0;
}
