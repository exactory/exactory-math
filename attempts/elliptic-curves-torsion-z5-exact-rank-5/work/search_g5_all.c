#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

/* Exact 5-isogeny Selmer + Nagao scanner for:
 * (1) Rank-2 conics F(t) = u^2 t^2 + b t + v^2 on X_1(5) (NP=28 primes == 1 mod 5).
 * (2) All rank-1 reducible conics c*(a1*t - b1)*(a2*t - b2) via exact 5-isogeny Selmer:
 *     - Type I (splits at inf): F(t) = (a1*t - b1)*(a2*t - b2) with a1*a2 = sq -> equivalently F(t) = (t - r1)*(t - r2) up to sq!
 *       So scale to F(t) = (p1*t - q1)*(p2*t - q2)*(p1*p2) -> wait! At t=inf, LC = (p1*p2)^2 = sq!
 *     - Type II (splits at 0): by t -> -1/t, equivalent to Type I!
 *     Then build the graph of rational roots r = q/p whose edge (r1, r2) gives rank >= 1 for (p1*t - q1)*(p2*t - q2)*(p1*p2) (Type I, c = sq)
 *     OR with twist at 0: F(t) = q1*q2*(p1*t - q1)*(p2*t - q2) (splits at 0, c = q1*q2*p1*p2 mod sq)!
 *     Find ALL triangles (r1, r2, r3) with compatible square classes c12 * c13 * c23 = sq!
 *     A triangle gives a GENUS-0 degree-4 family over X_1(5) of rank >= 3!
 *     A K4 (4 roots, 5 or 6 active edges) gives a GENUS-1 degree-8 family of rank >= 5 or 6!
 */

static inline int64_t modpow(int64_t a, int64_t e, int64_t m) {
    a %= m; if (a < 0) a += m;
    int64_t r = 1;
    while (e > 0) {
        if (e & 1) r = (r * a) % m;
        a = (a * a) % m;
        e >>= 1;
    }
    return r;
}

static int64_t gcd64(int64_t a, int64_t b) {
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b) { int64_t t = a % b; a = b; b = t; }
    return a;
}

static int64_t sqfree_part(int64_t n) {
    if (n == 0) return 0;
    int64_t s = (n < 0) ? -1 : 1;
    if (n < 0) n = -n;
    for (int64_t d = 2; d * d <= n; d++) {
        while (n % (d * d) == 0) n /= (d * d);
    }
    return s * n;
}

#define NP 28
static int PRIMES[NP];
static int T_ROOTS[NP][2];
static int16_t *SQRT_TAB[NP];
static int8_t *DLOG5_TAB[NP];
static int INV5[5] = {0, 1, 3, 2, 4};

static int NN = 45;
static int N_PRIMES[45];
static int8_t AP_TAB[45][400];
static int8_t LEG_TAB[45][400];

static void init_all(void) {
    int cnt = 0;
    for (int p = 11; cnt < NP; p += 10) {
        int ok = 1;
        for (int d = 2; d * d <= p; d++) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PRIMES[cnt] = p;
        int rc = 0;
        for (int t = 0; t < p; t++) if ((t * t - 11 * t - 1) % p == 0) T_ROOTS[cnt][rc++] = t;
        SQRT_TAB[cnt] = malloc(sizeof(int16_t) * p);
        DLOG5_TAB[cnt] = malloc(sizeof(int8_t) * p);
        for (int x = 0; x < p; x++) SQRT_TAB[cnt][x] = -1;
        for (int y = 0; y < p; y++) SQRT_TAB[cnt][(y * y) % p] = (int16_t)y;
        int exp = (p - 1) / 5, z5 = 1;
        for (int a = 2; a < p; a++) { int c = (int)modpow(a, exp, p); if (c != 1) { z5 = c; break; } }
        int zp[5] = {1};
        for (int j = 1; j < 5; j++) zp[j] = (zp[j - 1] * z5) % p;
        DLOG5_TAB[cnt][0] = -1;
        for (int x = 1; x < p; x++) {
            int c = (int)modpow(x, exp, p);
            for (int j = 0; j < 5; j++) if (zp[j] == c) { DLOG5_TAB[cnt][x] = (int8_t)j; break; }
        }
        cnt++;
    }
    int nc = 0;
    for (int p = 101; nc < NN; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        N_PRIMES[nc] = p;
        LEG_TAB[nc][0] = 0;
        for (int x = 1; x < p; x++) LEG_TAB[nc][x] = (modpow(x, (p - 1) / 2, p) == 1) ? 1 : -1;
        for (int t = 0; t < p; t++) {
            if (t == 0) { AP_TAB[nc][t] = 1; continue; }
            int q = (t * t - 11 * t - 1) % p; if (q < 0) q += p;
            if (q == 0) { AP_TAB[nc][t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = (t * t - 6 * t + 1) % p; if (b2 < 0) b2 += p;
            int b42 = (2 * t * (t - 1)) % p; if (b42 < 0) b42 += p;
            int b6 = (t * t) % p;
            int sum = 0;
            for (int x = 0; x < p; x++) {
                int fx = (((4 * x + b2) * x + b42) * x + b6) % p;
                sum += LEG_TAB[nc][fx];
            }
            AP_TAB[nc][t] = (int8_t)(-sum);
        }
        nc++;
    }
}

/* Nagao average estimate of rank for E_t^{a t^2 + b t + c} */
static double nagao_quad(int64_t a, int64_t b, int64_t c) {
    double tot = 0.0;
    for (int i = 0; i < NN; i++) {
        int p = N_PRIMES[i];
        int ap = (int)(a % p); if (ap < 0) ap += p;
        int bp = (int)(b % p); if (bp < 0) bp += p;
        int cp = (int)(c % p); if (cp < 0) cp += p;
        int s = LEG_TAB[i][ap]; /* t = inf */
        for (int t = 0; t < p; t++) {
            int fv = ((ap * t + bp) % p * t + cp) % p;
            s += LEG_TAB[i][fv] * AP_TAB[i][t];
        }
        tot += -(double)s / (double)p;
    }
    return tot / (double)NN;
}

/* Check exact 5-Selmer of F(t) = a t^2 + b t + c where:
 *  has_inf: a = u^2 is a square (u > 0)
 *  has_0:   c = v^2 is a square (v > 0)
 * Returns upper bound on dim Sel^{phihat} (0, 1, or 2). */
static int check_inf_only(int64_t u, int64_t b, int64_t c) {
    /* Wait: parametrize w^2 = u^2 t^2 + b t + c with w = u*t + m -> t = (m^2 - c) / (b - 2*u*m).
     * t = inf splits into m = b/(2u) and m = inf.
     * sigma(t, w) = (t, -w), sigma(m) = -w - u*t = -m - 2*u*t = (-b*m + 2*u*c) / (b - 2*u*m).
     * (b - 2*u*m)*(b - 2*u*sigma(m)) = b^2 - 4*u^2*c.
     * So g_inf = (b - 2*u*m) / (b - 2*u*sigma(m)) = (b - 2*u*(w - u*t)) / (b + 2*u*(w + u*t))
     *          = (2*u^2*t + b - 2*u*w) / (2*u^2*t + b + 2*u*w)! */
    int seen = 0;
    for (int i = 0; i < NP; i++) {
        int p = PRIMES[i];
        int up = (int)(u % p); if (up < 0) up += p;
        int bp = (int)(b % p); if (bp < 0) bp += p;
        int cp = (int)(c % p); if (cp < 0) cp += p;
        int u2 = (up * up) % p;
        for (int ri = 0; ri < 2; ri++) {
            int t0 = T_ROOTS[i][ri];
            int fv = ((u2 * t0 + bp) % p * t0 + cp) % p;
            int w0 = SQRT_TAB[i][fv];
            if (w0 <= 0) continue;
            int num = (2 * u2 * t0 + bp - 2 * up * w0) % p; if (num < 0) num += p;
            int den = (2 * u2 * t0 + bp + 2 * up * w0) % p; if (den < 0) den += p;
            if (!num || !den) continue;
            if (DLOG5_TAB[i][num] != DLOG5_TAB[i][den]) return 0;
            seen++;
        }
    }
    return seen >= 4 ? 1 : 0;
}

static int check_both(int64_t u, int64_t b, int64_t v) {
    /* Both a = u^2 and c = v^2 are squares! Use g0 and ginf! */
    int mode = -2;
    int seen = 0;
    for (int i = 0; i < NP; i++) {
        int p = PRIMES[i];
        int up = (int)(u % p), vp = (int)(v % p);
        int bp = (int)(b % p); if (bp < 0) bp += p;
        int u2 = (up * up) % p, v2 = (vp * vp) % p;
        for (int ri = 0; ri < 2; ri++) {
            int t0 = T_ROOTS[i][ri];
            int fv = ((u2 * t0 + bp) % p * t0 + v2) % p;
            int w0 = SQRT_TAB[i][fv];
            if (w0 <= 0) continue;
            int n0 = (2 * v2 + bp * t0 - 2 * vp * w0) % p; if (n0 < 0) n0 += p;
            int d0 = (2 * v2 + bp * t0 + 2 * vp * w0) % p; if (d0 < 0) d0 += p;
            int n1 = (2 * u2 * t0 + bp - 2 * up * w0) % p; if (n1 < 0) n1 += p;
            int d1 = (2 * u2 * t0 + bp + 2 * up * w0) % p; if (d1 < 0) d1 += p;
            if (!n0 || !d0 || !n1 || !d1) continue;
            int e0 = (DLOG5_TAB[i][n0] - DLOG5_TAB[i][d0] + 5) % 5;
            int e1 = (DLOG5_TAB[i][n1] - DLOG5_TAB[i][d1] + 5) % 5;
            seen++;
            if (e0 == 0 && e1 == 0) continue;
            int cur = (e0 == 0) ? 5 : (5 - (e1 * INV5[e0]) % 5) % 5;
            if (mode == -2) mode = cur;
            else if (mode != cur) return 0;
        }
    }
    if (seen < 4) return 0;
    return (mode == -2) ? 2 : 1;
}

typedef struct { int p, q; int64_t sf; } Rat; /* r = q/p, p > 0, gcd(|q|, p) = 1, q != 0; sf = sqfree(p*q) */
typedef struct { int i, j; int64_t c_sf; int sel; double nag; } Edge;

static Edge EDGES[200000];
static int NEDGES = 0;

int main(void) {
    init_all();
    printf("=== 1. Scan for RANK-2 conics F(t) = u^2 t^2 + b t + v^2 (1<=u<=v<=200, |b|<=12000) ===\n");
    int r2_hits = 0;
    for (int u = 1; u <= 200; u++) {
        for (int v = u; v <= 200; v++) {
            if (gcd64(u, v) != 1) continue;
            for (int64_t b = -12000; b <= 12000; b++) {
                if (b * b == 4LL * u * u * v * v) continue;
                int d = check_both(u, b, v);
                if (d == 2) {
                    double ng = nagao_quad((int64_t)u*u, b, (int64_t)v*v);
                    printf("  SEL5=2: %d t^2 + %lld t + %d (u=%d,v=%d) nagao=%.2f\n", u*u, b, v*v, u, v, ng);
                    r2_hits++;
                }
            }
        }
    }
    printf("Total SEL5=2 conics found: %d\n\n", r2_hits);

    printf("=== 2. Scan for rank-1 reducible conics c*(t - r1)*(t - r2), height(r) <= 45, and TRIANGLES! ===\n");
    Rat rats[4000];
    int nr = 0;
    /* Include r = inf as (p=0, q=1) */
    rats[nr++] = (Rat){0, 1, 1};
    int H = 45;
    for (int p = 1; p <= H; p++) {
        for (int q = -H; q <= H; q++) {
            if (q == 0) continue;
            if (gcd64(p, q) != 1) continue;
            rats[nr++] = (Rat){p, q, sqfree_part((int64_t)p * q)};
        }
    }
    printf("Generated %d rational branch points (height <= %d).\n", nr, H);

    /* Sanity check: DP Thm 2 delta = 5*(10t+1)*(18t+1) has r1=-1/10, r2=-1/18, p1*p2=180=5*36, so c_sf = 1 in (t-r1)(t-r2)!! */
    printf("Sanity check_inf_only for DP Thm2 delta (t+1/10)(t+1/18)*90^2 = 8100t^2 + 1260t + 45: sel=%d nag=%.2f\n",
           check_inf_only(90, 1260, 45), nagao_quad(8100, 1260, 45));
    printf("Sanity check_both for DP Thm2 p = 144t^2 + 26t + 1: sel=%d nag=%.2f\n",
           check_both(12, 26, 1), nagao_quad(144, 26, 1));
    /* Wait: for pair (r1, r2) with r1=q1/p1, r2=q2/p2 (both finite, nonzero):
     *   F_inf(t) = (p1*p2)^2 * (t - q1/p1)*(t - q2/p2) = (p1*p2)*(p1*t - q1)*(p2*t - q2)  [c_sf = sqfree(p1*p2) relative to (p1t-q1)(p2t-q2), i.e. c_sf = 1 relative to (t-r1)(t-r2)!]
     *   F_0(t)   = (q1*q2)*(p1*t - q1)*(p2*t - q2) = (p1*p2*q1*q2) * (t-r1)(t-r2)       [c_sf = sqfree(p1*q1*p2*q2) = sqfree(sf1*sf2) relative to (t-r1)(t-r2)!]
     *   (If sf1 == sf2, then F_inf and F_0 are the SAME quadratic twist, splitting at BOTH 0 and inf -> call check_both!)
     * For (r1 = inf, r2 = q2/p2):
     *   F(t) = -q2*(p2*t - q2) = -p2*q2*t + q2^2 (splits at 0! c_sf = sqfree(-p2*q2) relative to (t - r2)!)
     */
    for (int j = 1; j < nr; j++) {
        int64_t p2 = rats[j].p, q2 = rats[j].q;
        /* F(t) = -p2*q2*t + q2^2 -> via t -> -1/t: q2^2 s^2 + p2*q2 s -> check_inf_only(llabs(q2), p2*q2, 0) */
        int d = check_inf_only(llabs(q2), p2 * q2, 0);
        if (d > 0) {
            double ng = nagao_quad(0, -p2 * q2, q2 * q2);
            if (ng > 0.45) {
                EDGES[NEDGES++] = (Edge){0, j, sqfree_part(-p2 * q2), d, ng};
            }
        }
    }
    for (int i = 1; i < nr; i++) {
        int64_t p1 = rats[i].p, q1 = rats[i].q, sf1 = rats[i].sf;
        for (int j = i + 1; j < nr; j++) {
            int64_t p2 = rats[j].p, q2 = rats[j].q, sf2 = rats[j].sf;
            if (sf1 == sf2) {
                /* Both 0 and inf split! F = (p1*p2)*t^2 - (p1*q2 + p2*q1)*t + q1*q2, scaled by p1*p2 -> wait sqrt(p1*p2*q1*q2)! */
                int64_t a = p1 * p2;
                int64_t b = -(p1 * q2 + p2 * q1);
                int64_t c = q1 * q2;
                int64_t u = a;
                int64_t v = (int64_t)llround(sqrt((double)a * (double)c));
                int d = check_both(u, a * b, v);
                if (d > 0) {
                    double ng = nagao_quad(a, b, c);
                    if (ng > 0.45 && NEDGES < 200000) {
                        EDGES[NEDGES++] = (Edge){i, j, 1, d, ng};
                        if (d == 2 || ng > 1.45) {
                            printf("  HIGH RANK RED EDGE: (%lld/%lld, %lld/%lld) c=1 sel=%d nag=%.2f\n", q1, p1, q2, p2, d, ng);
                        }
                    }
                }
            } else {
                /* Type I: c = 1 relative to (t - r1)(t - r2), splits at inf */
                int64_t u = p1 * p2;
                int64_t b = -u * (p1 * q2 + p2 * q1);
                int64_t c = u * q1 * q2;
                if (check_inf_only(u, b, c)) {
                    double ng = nagao_quad(p1 * p2, -(p1 * q2 + p2 * q1), q1 * q2);
                    if (ng > 0.45 && NEDGES < 200000) {
                        EDGES[NEDGES++] = (Edge){i, j, 1, 1, ng};
                    }
                }
                /* Type II: c = sqfree(sf1*sf2) relative to (t - r1)(t - r2), splits at 0 */
                int64_t v = llabs(q1 * q2);
                /* Via t = -1/s: q1*q2*s^2 + (p1*q2+p2*q1)*s + p1*p2, multiply by q1*q2 -> v^2 s^2 + q1*q2*(p1*q2+p2*q1)*s + q1*q2*p1*p2 */
                int64_t qq = q1 * q2;
                if (check_inf_only(v, qq * (p1 * q2 + p2 * q1), qq * p1 * p2)) {
                    double ng = nagao_quad(qq * p1 * p2, -qq * (p1 * q2 + p2 * q1), qq * qq);
                    if (ng > 0.45 && NEDGES < 200000) {
                        EDGES[NEDGES++] = (Edge){i, j, sqfree_part(sf1 * sf2), 1, ng};
                    }
                }
            }
        }
    }
    printf("Found %d rank>=1 reducible edges!\n", NEDGES);
    /* Index adjacency list and look for compatible triangles c_ij * c_ik * c_jk = square! */
    int *head = malloc(sizeof(int) * nr);
    int *next = malloc(sizeof(int) * NEDGES);
    for (int i = 0; i < nr; i++) head[i] = -1;
    for (int e = 0; e < NEDGES; e++) {
        next[e] = head[EDGES[e].i];
        head[EDGES[e].i] = e;
    }
    int tri = 0;
    for (int e1 = 0; e1 < NEDGES; e1++) {
        int i = EDGES[e1].i, j = EDGES[e1].j;
        int64_t c1 = EDGES[e1].c_sf;
        for (int e2 = next[e1]; e2 != -1; e2 = next[e2]) {
            int k = EDGES[e2].j;
            int64_t c2 = EDGES[e2].c_sf;
            int a = (j < k) ? j : k, b = (j < k) ? k : j;
            int64_t need = sqfree_part(c1 * c2);
            for (int e3 = head[a]; e3 != -1; e3 = next[e3]) {
                if (EDGES[e3].j == b && EDGES[e3].c_sf == need) {
                    tri++;
                    if (tri <= 30) {
                        printf("  TRIANGLE #%d (RANK>=3, DEG 4, GENUS 0!!): r=(%d/%d, %d/%d, %d/%d) c=(%lld, %lld, %lld) nag=(%.2f, %.2f, %.2f)\n",
                               tri, rats[i].q, rats[i].p, rats[j].q, rats[j].p, rats[k].q, rats[k].p,
                               c1, c2, need, EDGES[e1].nag, EDGES[e2].nag, EDGES[e3].nag);
                    }
                }
            }
        }
    }
    printf("Total compatible rank>=3 triangles found (H=%d): %d\n", H, tri);
    return 0;
}
