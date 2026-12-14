/*
 * Exact 5-Selmer survivor scan (48 primes p == 1 mod 5, O(1) lookup per rational)
 * across all FIVE explicit 1-parameter [3,3]-split degree-3 curves t(w) lifted by F1 = -(w - 1):
 *   Mode 0: k = 1/(1-r^2), c = 1/(r^2-1)                 [1 <= rn, rd <= 12000; Eroshkin at r=2/1]
 *   Mode 1: k = 1/(1-r^2), c = r^2/(r^2-1)               [1 <= rn, rd <= 12000]
 *   Mode 2: k = 1/(1-r^2), c = r^2/((r^2-1)(r^2-4))      [1 <= rn, rd <= 12000]
 *   Mode 3: k = 1/(1-r^2), c = (r^2-2)^2/((r^2-1)(r^2-4))[1 <= rn, rd <= 12000]
 *   Mode 4: r = 2 (k = -1/3), c = (2t^2+1)^2/(3(t-1)^2(t^2+1)) [|tn|, td <= 10000; Eroshkin at t=0, oo]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <pthread.h>

#define NP 48
#define MAXP 1350
#define NTHREADS 12

static int PR[NP];
static uint8_t DIR[5][NP][MAXP];
static int INV_P[NP][MAXP];

static int modpow(int64_t a, int64_t e, int m) {
    int64_t r = 1;
    a %= m; if (a < 0) a += m;
    while (e > 0) { if (e & 1) r = (r * a) % m; a = (a * a) % m; e >>= 1; }
    return (int)r;
}

static inline int mp(int64_t x, int p) {
    int r = (int)(x % p);
    return r < 0 ? r + p : r;
}

static inline int dir_p1(int v1, int v2) {
    if (v1 == 0 && v2 == 0) return 6;
    if (v1 == 0) return 5;
    static const int inv5[5] = {0, 1, 3, 2, 4};
    return (v2 * inv5[v1]) % 5;
}

static void init_tables(void) {
    int nc = 0;
    for (int p = 11; nc < NP && p < MAXP; p += 10) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PR[nc] = p;
        int e = (p - 1) / 5, z5 = 1;
        for (int g = 2; g < p; g++) { int t = modpow(g, e, p); if (t != 1) { z5 = t; break; } }
        int dl[MAXP];
        int cur = 1;
        for (int j = 0; j < 5; j++) { dl[cur] = j; cur = (int)((int64_t)cur * z5 % p); }
        INV_P[nc][0] = 0;
        for (int x = 1; x < p; x++) INV_P[nc][x] = modpow(x, p - 2, p);
        const int *inv = INV_P[nc];
        for (int mode = 0; mode < 5; mode++) {
            for (int rv = 0; rv < p; rv++) {
                int64_t r = rv, r2 = r * r % p, r3 = r2 * r % p, r4 = r2 * r2 % p, r5 = r4 * r % p, r6 = r3 * r3 % p;
                int bad = 0;
                if (mode <= 1 && (r == 0 || r2 == 1)) bad = 1;
                if (mode == 1 && r2 == 2) bad = 1;
                if (mode >= 2 && mode <= 3 && (r == 0 || r2 == 1 || r2 == 4)) bad = 1;
                if (mode == 3 && r2 == 2) bad = 1;
                if (mode == 4 && (r == 1 || (r2 + 1) % p == 0)) bad = 1;
                if (bad) { DIR[mode][nc][rv] = 8; continue; }
                int state = 6;
                for (int uv = 2; uv < p - 1; uv++) {
                    int64_t u = uv, u2 = u * u % p, u3 = u2 * u % p;
                    int64_t f1 = 0, f2 = 0, A = 0, B = 0;
                    if (mode == 0) {
                        f1 = mp(r*u3 + r2*u2 + r*u + 1, p);
                        f2 = mp(-r*u3 + r2*u2 - r*u + 1, p);
                        A = f1 * f2 % p;
                        B = r2 * mp(r2 - 1, p) % p * u2 % p * mp(u2 - 1, p) % p * mp(r2*u2 + 1, p) % p;
                    } else if (mode == 1) {
                        f1 = mp(r3*u3 + r2*u2 + (2*r - r3)*u + 1, p);
                        f2 = mp(r3*u3 - r2*u2 + (2*r - r3)*u - 1, p);
                        A = mp(-f1 * f2, p);
                        B = r4 * u2 % p * mp(r2 - 1, p) % p * mp(u2 - 1, p) % p * mp(r2*u2 - r2 + 2, p) % p;
                    } else if (mode == 2) {
                        f1 = mp(r3*u3 + (r4 - 2*r2)*u2 + (r3 - 4*r)*u - r2 + 4, p);
                        f2 = mp(-r3*u3 + (r4 - 2*r2)*u2 - (r3 - 4*r)*u - r2 + 4, p);
                        A = f1 * f2 % p;
                        B = r4 * u2 % p * mp(r2 - 4, p) % p * mp(r2 - 1, p) % p * mp(u2 - 1, p) % p * mp(r2*u2 - 3, p) % p;
                    } else if (mode == 3) {
                        int64_t c3 = mp(r5 - 4*r3 + 4*r, p);
                        int64_t c2 = mp(r4 - 2*r2, p);
                        int64_t c1 = mp(-r5 + 6*r3 - 8*r, p);
                        int64_t c0 = mp(-r2 + 4, p);
                        f1 = mp(c3*u3 + c2*u2 + c1*u + c0, p);
                        f2 = mp(c3*u3 - c2*u2 + c1*u - c0, p);
                        A = mp(-f1 * f2, p);
                        int64_t fac = mp((r6 - 4*r4 + 4*r2)*u2 - r6 + 6*r4 - 12*r2 + 4, p);
                        B = r2 * u2 % p * mp(r2 - 4, p) % p * mp(r2 - 1, p) % p * mp(u2 - 1, p) % p * fac % p;
                    } else {
                        /* mode 4: r is t */
                        int64_t c3 = mp(8*r4 + 8*r2 + 2, p);
                        int64_t c2 = mp(4*r4 + 10*r2 + 4, p);
                        int64_t c1 = mp(-4*r4 + 2*r3 - 2*r2 + 2*r + 2, p);
                        int64_t c0 = mp(r4 - 2*r3 + 2*r2 - 2*r + 1, p);
                        f1 = mp(c3*u3 + c2*u2 + c1*u + c0, p);
                        f2 = mp(c3*u3 - c2*u2 + c1*u - c0, p);
                        A = mp(-f1 * f2, p);
                        int64_t fac = mp((16*r4 + 16*r2 + 4)*u2 - 8*r4 - 8*r3 - 4*r2 - 8*r + 1, p);
                        B = 12LL * u2 % p * mp((r - 1)*(r - 1), p) % p * mp(r2 + 1, p) % p * mp(u2 - 1, p) % p * fac % p;
                    }
                    if (!f1 || !f2 || !B) continue;
                    if ((A * A - 11 * A * B - B * B) % p != 0) continue;
                    int v1 = dl[modpow((u - 1) * inv[u + 1] % p, e, p)];
                    int v2 = dl[modpow(f1 * inv[f2] % p, e, p)];
                    int d = dir_p1(v1, v2);
                    if (d == 6) continue;
                    if (state == 6) state = d;
                    else if (state != d) { state = 7; break; }
                }
                DIR[mode][nc][rv] = (uint8_t)state;
            }
        }
        nc++;
    }
}

static inline int gcd_i(int a, int b) {
    a = a < 0 ? -a : a;
    while (b) { int t = a % b; a = b; b = t; }
    return a;
}

typedef struct { int tid, mode, L, sym; } WArg;
static void *worker(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, mode = ag->mode, L = ag->L, sym = ag->sym;
    int p0 = PR[0], p1 = PR[1], p2 = PR[2];
    const uint8_t *D0 = DIR[mode][0], *D1 = DIR[mode][1], *D2 = DIR[mode][2];
    int nstart = sym ? 1 : -L;
    for (int rd = 1 + tid; rd <= L; rd += NTHREADS) {
        int i0 = INV_P[0][rd % p0];
        int i1 = INV_P[1][rd % p1];
        int i2 = INV_P[2][rd % p2];
        int r0 = mp((int64_t)nstart * i0, p0);
        int r1 = mp((int64_t)nstart * i1, p1);
        int r2 = mp((int64_t)nstart * i2, p2);
        for (int rn = nstart; rn <= L; rn++) {
            uint8_t s = 6;
            if (i0) { uint8_t d = D0[r0]; if (d == 7) goto next; if (d < 6) s = d; }
            if (i1) { uint8_t d = D1[r1]; if (d == 7) goto next; if (d < 6) { if (s == 6) s = d; else if (s != d) goto next; } }
            if (i2) { uint8_t d = D2[r2]; if (d == 7) goto next; if (d < 6) { if (s == 6) s = d; else if (s != d) goto next; } }
            for (int k = 3; k < NP; k++) {
                int pk = PR[k];
                int ik = INV_P[k][rd % pk];
                if (!ik) continue;
                uint8_t d = DIR[mode][k][mp((int64_t)rn * ik, pk)];
                if (d == 7) goto next;
                if (d < 6) { if (s == 6) s = d; else if (s != d) goto next; }
            }
            if (gcd_i(rn, rd) == 1) {
                if (mode <= 3 && (rn == 0 || rn == rd)) goto next;
                if ((mode == 2 || mode == 3) && rn == 2 * rd) goto next;
                if (mode == 4 && rn == rd) goto next;
                printf("  *** [EXACT 48-PRIME SURVIVOR mode=%d] param = %d/%d | dir=%d\n", mode, rn, rd, s);
                fflush(stdout);
            }
        next:
            r0 += i0; if (r0 >= p0) r0 -= p0;
            r1 += i1; if (r1 >= p1) r1 -= p1;
            r2 += i2; if (r2 >= p2) r2 -= p2;
        }
    }
    return NULL;
}

int main(void) {
    init_tables();
    printf("Loaded NP=%d primes 1 mod 5 (from %d to %d)\n", NP, PR[0], PR[NP - 1]);
    const char *names[5] = {
        "c = 1/(r^2-1)  [r=2 is Eroshkin]",
        "c = r^2/(r^2-1)",
        "c = r^2/((r^2-1)(r^2-4))",
        "c = (r^2-2)^2/((r^2-1)(r^2-4))",
        "r = 2 full [3,3] curve c(t)  [t=0 is Eroshkin]"
    };
    int Ls[5] = {12000, 12000, 12000, 12000, 10000};
    int syms[5] = {1, 1, 1, 1, 0};
    for (int m = 0; m < 5; m++) {
        printf("=== Mode %d: %s (L=%d) ===\n", m, names[m], Ls[m]); fflush(stdout);
        pthread_t th[NTHREADS]; WArg ag[NTHREADS];
        for (int t = 0; t < NTHREADS; t++) { ag[t] = (WArg){t, m, Ls[m], syms[m]}; pthread_create(&th[t], NULL, worker, &ag[t]); }
        for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    }
    printf("=== ALL 5 BRANCHES COMPLETE ===\n");
    return 0;
}
