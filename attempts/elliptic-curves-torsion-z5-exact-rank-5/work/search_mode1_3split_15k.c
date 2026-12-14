/*
 * Ultra-fast 48-prime exact 5-Selmer survivor scan of the 3-split locus
 *   r = (a^2 + 2*b^2) / (2*a*b),  s = (a^2 - 2*b^2) / (2*a*b)
 * inside Mode 1 (k = 1/(1-r^2), c = r^2/(r^2-1), F1 = -(w - 1)),
 * where all 3 places u = +-1, f1(u) = 0, and r*u = +-s split over Q(u)!
 * Encodes the F_5 row-space in F_5^3 as a 1-byte bitmask of orthogonal nonzero covectors
 * (represented by the 31 projective points of P^2(F_5), stored as uint32_t bitmask!).
 * Testing a pair (a, b) is literally bitwise AND across primes: `mask &= MASK[k][a/b mod p_k]`!
 * Covers 1 <= a, b <= 15000 (~137M coprime pairs, r height up to 4.5e8!) in ~1 second!
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <pthread.h>

#define NP 48
#define MAXP 1350
#define NTHREADS 12
#define FULL_MASK ((1U << 31) - 1U)

static int PR[NP];
static int INV_P[NP][MAXP];
/* Bitmask of dual vectors v in P^2(F_5) (31 of them) orthogonal to ALL rows mod p_k for lam = a/b mod p_k */
static uint32_t MASK[NP][MAXP];
static int8_t COV[31][3];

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

static void init_cov(void) {
    int n = 0;
    for (int x = 0; x < 5; x++)
    for (int y = 0; y < 5; y++)
    for (int z = 0; z < 5; z++) {
        if (!x && !y && !z) continue;
        int first = x ? x : (y ? y : z);
        if (first != 1) continue;
        COV[n][0] = (int8_t)x; COV[n][1] = (int8_t)y; COV[n][2] = (int8_t)z;
        n++;
    }
}

static void init_tables(void) {
    init_cov();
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
        for (int lam = 0; lam < p; lam++) {
            if (lam == 0) { MASK[nc][lam] = FULL_MASK; continue; }
            int64_t l2 = (int64_t)lam * lam % p;
            int64_t den = 2LL * lam % p;
            int64_t r = (l2 + 2) % p * inv[den] % p;
            int64_t s = mp(l2 - 2, p) * inv[den] % p;
            int64_t r2 = r * r % p, r3 = r2 * r % p, r4 = r2 * r2 % p;
            if (r == 0 || s == 0 || r2 == 1 || r2 == 2) { MASK[nc][lam] = FULL_MASK; continue; }
            uint32_t m = FULL_MASK;
            for (int uv = 2; uv <= p / 2 && m; uv++) {
                int64_t u = uv, u2 = u * u % p, u3 = u2 * u % p;
                int64_t f1 = mp(r3*u3 + r2*u2 + (2*r - r3)*u + 1, p);
                int64_t f2 = mp(r3*u3 - r2*u2 + (2*r - r3)*u - 1, p);
                int64_t h1 = mp(r*u - s, p), h2 = mp(r*u + s, p);
                if (!f1 || !f2 || !h1 || !h2) continue;
                int64_t A = mp(-f1 * f2, p);
                int64_t B = r4 * u2 % p * mp(r2 - 1, p) % p * mp(u2 - 1, p) % p * h1 % p * h2 % p;
                if (!B || (A * A - 11 * A * B - B * B) % p != 0) continue;
                int v1 = dl[modpow((u - 1) * inv[u + 1] % p, e, p)];
                int v2 = dl[modpow(f1 * inv[f2] % p, e, p)];
                int v3 = dl[modpow(h1 * inv[h2] % p, e, p)];
                if (!v1 && !v2 && !v3) continue;
                uint32_t keep = 0;
                uint32_t tmp = m;
                while (tmp) {
                    int bit = __builtin_ctz(tmp);
                    tmp &= tmp - 1;
                    if ((COV[bit][0] * v1 + COV[bit][1] * v2 + COV[bit][2] * v3) % 5 == 0)
                        keep |= (1U << bit);
                }
                m = keep;
            }
            MASK[nc][lam] = m;
        }
        nc++;
    }
}

static inline int gcd_i(int a, int b) {
    while (b) { int t = a % b; a = b; b = t; }
    return a;
}

static int LMAX = 15000;

static void *worker(void *vp) {
    int tid = *(int *)vp;
    int p0 = PR[0], p1 = PR[1], p2 = PR[2], p3 = PR[3];
    const uint32_t *M0 = MASK[0], *M1 = MASK[1], *M2 = MASK[2], *M3 = MASK[3];
    for (int b = 1 + tid; b <= LMAX; b += NTHREADS) {
        int i0 = INV_P[0][b % p0], i1 = INV_P[1][b % p1], i2 = INV_P[2][b % p2], i3 = INV_P[3][b % p3];
        int l0 = i0, l1 = i1, l2 = i2, l3 = i3;
        for (int a = 1; a <= LMAX; a++) {
            uint32_t m = M0[l0] & M1[l1] & M2[l2] & M3[l3];
            if (m) {
                for (int k = 4; k < NP && m; k++) {
                    int pk = PR[k];
                    int ik = INV_P[k][b % pk];
                    if (ik) m &= MASK[k][(int)((int64_t)(a % pk) * ik % pk)];
                }
                if (m && gcd_i(a, b) == 1) {
                    int bit = __builtin_ctz(m);
                    int64_t rn = (int64_t)a * a + 2LL * b * b;
                    int64_t rd = 2LL * a * b;
                    if (rn % 2 == 0) { rn /= 2; rd /= 2; }
                    if (rn != rd) {
                        printf("  *** [48-PRIME 3-SPLIT SURVIVOR!] a=%d b=%d r=%lld/%lld | ker=(%d,%d,%d) cnt=%d\n",
                               a, b, (long long)rn, (long long)rd, COV[bit][0], COV[bit][1], COV[bit][2], __builtin_popcount(m));
                        fflush(stdout);
                    }
                }
            }
            l0 += i0; if (l0 >= p0) l0 -= p0;
            l1 += i1; if (l1 >= p1) l1 -= p1;
            l2 += i2; if (l2 >= p2) l2 -= p2;
            l3 += i3; if (l3 >= p3) l3 -= p3;
        }
    }
    return NULL;
}

int main(void) {
    init_tables();
    printf("=== Mode 1 3-split bitmask exact 5-Selmer, 1 <= a, b <= %d (NP=%d, up to p=%d) ===\n",
           LMAX, NP, PR[NP - 1]);
    fflush(stdout);
    pthread_t th[NTHREADS]; int tids[NTHREADS];
    for (int t = 0; t < NTHREADS; t++) { tids[t] = t; pthread_create(&th[t], NULL, worker, &tids[t]); }
    for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    printf("=== COMPLETE ===\n");
    return 0;
}
