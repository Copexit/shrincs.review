/* Scans a list of n transaction outputs whose only output for this recipient, at position pos, was sent to a labeled address.
 * Build in p521/: gcc -std=c89 -DECMULT_WINDOW_SIZE=13 -DSECP521R1_STATIC -DENABLE_MODULE_{ECDH,RECOVERY,EXTRAKEYS,HD,SCHNORRSIG,MUSIG,SILENTPAYMENTS,ELLSQ}
 *   -Iinclude -Isrc -I../src label_batch.c src/secp521r1.c build/precomputed_ecmult.o build/precomputed_ecmult_gen.o */
#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_silentpayments.h"
#define MAXN 20
#define CHECK(c) do { if (!(c)) { printf("setup failed at line %d\n", __LINE__); return 2; } } while (0)
typedef struct { unsigned char ser[66], tweak[66]; } entry;
static const unsigned char *lookup(const unsigned char *l, const void *c) { const entry *e = (const entry *)c; return memcmp(l, e->ser, 66) == 0 ? e->tweak : NULL; }
static void key(unsigned char *k, unsigned v) { memset(k, 0, 66); k[64] = (unsigned char)(v >> 8); k[65] = (unsigned char)v; }
int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char in[66], scan[66], spend[66], k[66], op[36];
    secp521r1_pubkey in_pk, scan_pk, spend_pk, lab_pk, out, decoy[MAXN], chk;
    secp521r1_silentpayments_label lbl; secp521r1_silentpayments_recipient r; secp521r1_silentpayments_prevouts_summary ps;
    const secp521r1_silentpayments_recipient *rs[1]; secp521r1_pubkey *outs[1]; const unsigned char *sks[1]; const secp521r1_pubkey *ins[1], *tx[MAXN];
    secp521r1_silentpayments_found_output fo[MAXN], *fos[MAXN]; entry e; int n, pos, bad = 0, total = 0;
    CHECK(ctx != NULL); key(in, 0x1111); key(scan, 0x3333); key(spend, 0x4444); memset(op, 0xab, 36);
    CHECK(secp521r1_ec_pubkey_create(ctx, &in_pk, in) && secp521r1_ec_pubkey_create(ctx, &scan_pk, scan) && secp521r1_ec_pubkey_create(ctx, &spend_pk, spend));
    CHECK(secp521r1_silentpayments_recipient_label_create(ctx, &lbl, e.tweak, scan, 1) && secp521r1_silentpayments_recipient_label_serialize(ctx, e.ser, &lbl));
    CHECK(secp521r1_silentpayments_recipient_create_labeled_spend_pubkey(ctx, &lab_pk, &spend_pk, &lbl));
    r.scan_pubkey = scan_pk; r.spend_pubkey = lab_pk; r.index = 0; rs[0] = &r; outs[0] = &out; sks[0] = in; ins[0] = &in_pk;
    CHECK(secp521r1_silentpayments_sender_create_outputs(ctx, outs, rs, 1, op, NULL, 0, sks, 1) && secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, &ps, op, ins, 1));
    for (n = 0; n < MAXN; n++) { key(k, 0x7000u + (unsigned)n); CHECK(secp521r1_ec_pubkey_create(ctx, &decoy[n], k)); fos[n] = &fo[n]; }
    for (n = 1; n <= MAXN; n++) {
        int first = -1, wrong = 0;
        for (pos = 0; pos < n; pos++) {
            unsigned found = 0; uint32_t nf = 0; int i, ok;
            for (i = 0; i < n; i++) tx[i] = i == pos ? &out : &decoy[i];
            memset(fo, 0, sizeof(fo));
            ok = secp521r1_silentpayments_recipient_scan_outputs(ctx, fos, &nf, tx, (size_t)n, scan, &ps, &spend_pk, lookup, &e);
            found = nf; total++;
            /* expected: one output, the one at pos, with the label, and spend key + tweak opens it */
            ok = ok && found == 1 && fo[0].found_with_label && secp521r1_ec_pubkey_cmp(ctx, &fo[0].output, &out) == 0;
            if (ok) { memcpy(k, spend, 66); ok = secp521r1_ec_seckey_tweak_add(ctx, k, fo[0].tweak) && secp521r1_ec_pubkey_create(ctx, &chk, k) && secp521r1_ec_pubkey_cmp(ctx, &chk, &out) == 0; }
            if (!ok) { wrong++; if (first < 0) { first = pos; printf("%d outputs, payment at position %d: found %u, reported output is %s\n", n, pos, found, found && secp521r1_ec_pubkey_cmp(ctx, &fo[0].output, &out) ? "a different one" : "the right one or none"); } }
        }
        bad += wrong; fflush(stdout);
    }
    printf("%d of %d scans wrong\n", bad, total); secp521r1_context_destroy(ctx); return bad != 0;
}
