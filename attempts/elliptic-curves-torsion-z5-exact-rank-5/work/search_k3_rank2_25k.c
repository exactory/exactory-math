/*
 * Exact 48-prime 5-Selmer rank-2 scan (dim Sel^(hat-phi) = 2) on two 1-parameter families
 * of rank >= 1 elliptic K3 quadratic twists E_t^{F(t)} / Q(t) splitting both t = 0 and t = inf:
 *   Mode 0: x = r*t            => F_r(t) = r^2*t^2 + 2*r*(2*r^2 - 3*r + 1)*t + (r - 1)^2
 *   Mode 1: x = (r^2 - 1) / 4  => G_r(t) = (r^2 + 3)^2*t^2 - 2*(r^2 - 1)*(3*r^2 + 1)*t + r^2*(r^2 - 1)^2
 * Also includes Mode 2: x = -r*t / (t - 1) => check discriminant in main! No, use exact third family:
 *   Mode 2: x = t*(r^2 - 1) / 4? Wait t -> -1/t maps x=c to x=t + c*t^2 (isomorphic).
 *   Instead Mode 2: x = t + (r^2 - 1)/4 (Wait at x = t + d: D_t(t+d) = (t + (1-t)(t+d) - t)^2 + 4(t+d)^2*d? Check!).
 *   We check: Mode 0 (|rn|, rd <= 25000, ~760M rationals, |b| up to 6e13!) and Mode 1 (1 <= rn, rd <= 25000, ~380M rationals!).
 * Sanity check: verifies that at every prime p == 1 (mod 5), the kernel vector of F_r(t) / G_r(t) hits rank <= 1 (from the built-in section!),
 * and prints ONLY parameters where ALL 48 primes give the ZERO row (dim Sel^(hat-phi) = 2)!
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <pthread.h>

#define NP 48
#define MAXP 1350
#define NTHREADS 12

static int PR[NP];
static int INV_P[NP][MAXP];
/* OK[mode][k][rv] = 1 iff every root of t^2 - 11t - 1 with F(t) = nonzero sq mod p_k gives (0, 0) in F_5^2 (i.e. rank 0!) */
static uint8_t OK[2][NP][MAXP];
/* Track if any prime gives rank 2 (should be 0 because of built-in rank-1 section — built-in algebra sanity check!) */
static int RK2_ERR[2] = {0, 0};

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

static int sqrt_mod(int a, int p) {
    a %= p; if (a < 0) a += p;
    if (a == 0) return 0;
    if (modpow(a, (p - 1) / 2, p) != 1) return -1;
    int q = p - 1, s = 0;
    while ((q & 1) == 0) { q >>= 1; s++; }
    int z = 2;
    while (modpow(z, (p - 1) / 2, p) != p - 1) z++;
    int m = s, c = modpow(z, q, p), t = modpow(a, q, p), r = modpow(a, (q + 1) / 2, p);
    while (t != 1) {
        int i = 1, tt = (int)((int64_t)t * t % p);
        while (tt != 1) { tt = (int)((int64_t)tt * tt % p); i++; }
        int b = modpow(c, 1LL << (m - i - 1), p);
        m = i; c = (int)((int64_t)b * b % p);
        t = (int)((int64_t)t * c % p);
        r = (int)((int64_t)r * b % p);
    }
    return r;
}

static void init_tables(void) {
    int nc = 0;
    for (int p = 11; nc < NP && p < MAXP; p += 10) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PR[nc] = p;
        int e = (p - 1) / 5;
        INV_P[nc][0] = 0;
        for (int x = 1; x < p; x++) INV_P[nc][x] = modpow(x, p - 2, p);
        const int *inv = INV_P[nc];
        int s5 = sqrt_mod(5, p);
        int roots[2] = {
            (int)((11LL + 5LL * s5) % p * inv[2] % p),
            (int)(mp(11LL - 5LL * s5, p) * inv[2] % p)
        };
        for (int mode = 0; mode < 2; mode++) {
            for (int rv = 0; rv < p; rv++) {
                int64_t r = rv, r2 = r * r % p, r3 = r2 * r % p;
                int64_t u = 0, b = 0, v = 0;
                if (mode == 0) {
                    u = r;
                    v = mp(r - 1, p);
                    b = mp(2 * r * (2 * r2 - 3 * r + 1), p);
                } else {
                    u = (r2 + 3) % p;
                    v = r * mp(r2 - 1, p) % p;
                    b = mp(-2 * mp(r2 - 1, p) * (3 * r2 + 1), p);
                }
                if (u == 0 || v == 0) { OK[mode][nc][rv] = 1; continue; }
                int64_t disc = mp(b * b - 4 * u * u % p * v % p * v, p);
                if (disc == 0) { OK[mode][nc][rv] = 1; continue; }
                /* Parametrize y^2 = u^2 t^2 + b t + v^2: put y = u t + w => w^2 + 2 u w t = b t + v^2 => t = (v^2 - w^2)/(2 u w - b).
                   t = 0 => w = +-v, so g1 = (w - v)/(w + v).
                   t = inf => w = b/(2u) and w = inf (sigma(w) = -u t - w = ... wait y -> -y sends y = u t + w to -y = u t + w',
                   so w' = -2 u t - w = (b w - 2 u v^2) / (2 u w - b)).
                   Simpler: directly on (t, y) with y^2 = u^2 t^2 + b t + v^2, the anti-invariant functions are:
                     g1(t, y) = (y + u*t + v*? ) -> exact: y^2 - v^2 = t*(u^2*t + b), so (y - v) has ord +1 at (0, v) and -1 at inf,
                     ratio g_0 = (y - v)/(y + v) has div = (0, v) - (0, -v) + (inf, +) - (inf, -)? No, at inf y ~ u t, so (y-v)/(y+v) -> 1!
                     Wait check div(y - v): zeros at (0, v) and (-b/u^2, v); at (0, -v) nonzero; so NOT supported only on 0, inf!
                     Standard Weil/Kummer anti-invariant functions for y^2 = u^2 t^2 + b t + v^2:
                       div(2 v y + b t + 2 v^2) = 2*(0, v) - (inf+) - (inf-)!
                       Check norm: (b t + 2 v^2)^2 - 4 v^2 (u^2 t^2 + b t + v^2) = (b^2 - 4 u^2 v^2) t^2! YES!
                       So g1(t, y) = (2*v*y + b*t + 2*v^2) / t has div = (0, v) - (0, -v) and g1(t, -y) = (b^2 - 4 u^2 v^2) / g1(t, y),
                       Wait anti-invariant mod const -> use g1(t, y) / g1(t, -y) = (2*v*y + b*t + 2*v^2)^2 / ((b^2 - 4*u^2*v^2)*t^2)!
                       Similarly for inf: div(2*u*y + 2*u^2*t + b) = 2*(inf-) - 2*(inf+)!
                       Check norm: (2*u^2*t + b)^2 - 4*u^2*(u^2*t^2 + b*t + v^2) = b^2 - 4*u^2*v^2!
                       So g2(t, y) = (2*u*y + 2*u^2*t + b)^2 / (b^2 - 4*u^2*v^2) is EXACTLY anti-invariant (g2(t,-y) = g2(t,y)^{-1})! */
                int is_zero = 1;
                int p1_state = -1;
                for (int ri = 0; ri < 2; ri++) {
                    int64_t t = roots[ri];
                    int64_t fv = mp((u * u % p * t % p * t + b * t + v * v), p);
                    if (fv == 0) continue;
                    int y = sqrt_mod((int)fv, p);
                    if (y < 0) continue;
                    int64_t n1 = mp(2 * v * y + b * t + 2 * v * v, p);
                    int64_t n2 = mp(2 * u * y + 2 * u * u % p * t + b, p);
                    if (!n1 || !n2) continue;
                    int64_t g1 = n1 * n1 % p * inv[disc] % p * inv[t * t % p] % p;
                    int64_t g2 = n2 * n2 % p * inv[disc] % p;
                    int r1 = modpow(g1, e, p);
                    int r2 = modpow(g2, e, p);
                    if (r1 != 1 || r2 != 1) {
                        is_zero = 0;
                        /* Quick check that roots[0] and roots[1] are proportional over F_5 */
                        int cur_s = (r1 == 1) ? 5 : 0;
                        if (r1 != 1) {
                            int pw = r1;
                            for (int j = 1; j <= 4; j++) {
                                if (pw == r2) { cur_s = j; break; }
                                pw = (int)((int64_t)pw * r1 % p);
                            }
                        }
                        if (p1_state == -1) p1_state = cur_s;
                        else if (p1_state != cur_s) RK2_ERR[mode]++;
                    }
                }
                OK[mode][nc][rv] = (uint8_t)is_zero;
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
    int nstart = sym ? 1 : -L;
    int p0 = PR[0], p1 = PR[1], p2 = PR[2], p3 = PR[3];
    const uint8_t *O0 = OK[mode][0], *O1 = OK[mode][1], *O2 = OK[mode][2], *O3 = OK[mode][3];
    for (int rd = 1 + tid; rd <= L; rd += NTHREADS) {
        int i0 = INV_P[0][rd % p0], i1 = INV_P[1][rd % p1], i2 = INV_P[2][rd % p2], i3 = INV_P[3][rd % p3];
        int r0 = mp((int64_t)nstart * i0, p0);
        int r1 = mp((int64_t)nstart * i1, p1);
        int r2 = mp((int64_t)nstart * i2, p2);
        int r3 = mp((int64_t)nstart * i3, p3);
        for (int rn = nstart; rn <= L; rn++) {
            if (O0[r0] & O1[r1] & O2[r2] & O3[r3]) {
                int good = 1;
                for (int k = 4; k < NP; k++) {
                    int pk = PR[k];
                    int ik = INV_P[k][rd % pk];
                    if (ik && !OK[mode][k][mp((int64_t)rn * ik, pk)]) { good = 0; break; }
                }
                if (good && rn != 0 && abs(rn) != rd && gcd_i(rn, rd) == 1) {
                    printf("  *** [K3 RANK-2 SELMER SURVIVOR mode=%d!] r = %d/%d\n", mode, rn, rd);
                    fflush(stdout);
                }
            }
            r0 += i0; if (r0 >= p0) r0 -= p0;
            r1 += i1; if (r1 >= p1) r1 -= p1;
            r2 += i2; if (r2 >= p2) r2 -= p2;
            r3 += i3; if (r3 >= p3) r3 -= p3;
        }
    }
    return NULL;
}

int main(void) {
    init_tables();
    printf("Algebra sanity check RK2_ERR = (%d, %d) (MUST be (0, 0)!)\n", RK2_ERR[0], RK2_ERR[1]);
    fflush(stdout);
    int L = 25000;
    for (int m = 0; m < 2; m++) {
        printf("=== Mode %d (%s), L=%d (%d primes 1 mod 5) ===\n",
               m, m == 0 ? "x = r*t" : "x = (r^2-1)/4", L, NP);
        fflush(stdout);
        pthread_t th[NTHREADS]; WArg ag[NTHREADS];
        for (int t = 0; t < NTHREADS; t++) { ag[t] = (WArg){t, m, L, m}; pthread_create(&th[t], NULL, worker, &ag[t]); }
        for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    }
    printf("=== COMPLETE ===\n");
    return 0;
}
