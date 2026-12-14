#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <pthread.h>

/* Search for a 5th independent section over a GENUS-0 quadratic cover w^2 = F(k)
 * of Dujella-Peral Theorem 2 (giving G(Z/5Z) >= 5, world record!) using:
 *  - Exact 5-isogeny function-field Selmer screen at primes p == 1 (mod 5) dividing Q(k)
 *  - Nagao average confirmation over primes p in [101, 450]
 *
 * DP Thm 2:
 *   A(k) = -(k^4 + 2k^3 - 6k^2 - 2k + 1)(k^4 + 22k^3 - 6k^2 - 22k + 1)
 *   B(k) = 40 k (k-2)(k-1)(k+1)(k+3)(2k+1)(3k-1)
 *   8 rational places of AB: 0, 1, -1, 2, -3, -1/2, 1/3, oo.
 *   D_4 automorphisms k -> -1/k and k -> (k-1)/(k+1) preserve t(k) and have TWO orbits:
 *     Orbit 0: {0, oo, 1, -1}
 *     Orbit 1: {2, -1/2, -3, 1/3}
 *
 * Also check trivial twists to skip: delta, c, p, h, h~ are ALREADY squares in Q(k)!
 * Wait: on Q(k), t(k) already has degree 8, so Q(k) already absorbed delta, p, h, h~.
 * Any non-square F(k) of deg 1 or 2 with a rational point gives a GENUS-0 degree-16 curve!
 * Check if F(k) is already a square in Q(k): impossible unless disc(F) = 0 and LC = sq.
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

static inline int64_t modinv(int64_t a, int64_t m) {
    return modpow(a, m - 2, m);
}

static int64_t gcd64(int64_t a, int64_t b) {
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b) { int64_t t = a % b; a = b; b = t; }
    return a;
}

static const int64_t Q_COEFFS[17] = {
    1, 2688, 9480, 6720, -73780, -173376, 361592, 295680,
    -594330, -295680, 361592, 173376, -73780, -6720, 9480, -2688, 1
};

static int eval_Q(int k, int p) {
    int64_t v = 0;
    for (int i = 0; i <= 16; i++) {
        v = (v * k + Q_COEFFS[i]) % p;
    }
    if (v < 0) v += p;
    return (int)v;
}

static int eval_A_dp2(int k, int p) {
    int64_t k2 = (int64_t)k * k % p;
    int64_t k3 = k2 * k % p;
    int64_t k4 = k3 * k % p;
    int64_t f8 = (k4 + 2*k3 - 6*k2 - 2*k + 1) % p;
    int64_t f9 = (k4 + 22*k3 - 6*k2 - 22*k + 1) % p;
    int64_t v = -(f8 * f9) % p;
    if (v < 0) v += p;
    return (int)v;
}

static int eval_B_dp2(int k, int p) {
    int64_t v = 40;
    v = v * k % p;
    v = v * (k - 2) % p;
    v = v * (k - 1) % p;
    v = v * (k + 1) % p;
    v = v * (k + 3) % p;
    v = v * (2*k + 1) % p;
    v = v * (3*k - 1) % p;
    if (v < 0) v += p;
    return (int)v;
}

/* Store (p, k_root) pairs for primes p == 1 (mod 5) */
#define MAX_RP 48
typedef struct {
    int p;
    int nr;
    int roots[16];
    int16_t *sq;
    int8_t *dl;
} QPrime;

static QPrime QP[MAX_RP];
static int NQP = 0;

/* Nagao tables for DP Thm 2 */
#define NN_MAX 55
static int N_PRIMES[NN_MAX];
static int8_t AP_K[NN_MAX][450];
static int8_t LEG[NN_MAX][450];
static int NN = 0;

static void init_tables(void) {
    for (int p = 31; NQP < MAX_RP; p += 10) {
        int ok = 1;
        for (int d = 2; d * d <= p; d++) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        int roots[16], nr = 0;
        for (int k = 0; k < p; k++) {
            if (eval_Q(k, p) == 0) roots[nr++] = k;
        }
        if (nr == 0) continue;
        QPrime *qp = &QP[NQP++];
        qp->p = p;
        qp->nr = nr;
        memcpy(qp->roots, roots, sizeof(int) * nr);
        qp->sq = malloc(sizeof(int16_t) * p);
        qp->dl = malloc(sizeof(int8_t) * p);
        for (int x = 0; x < p; x++) qp->sq[x] = -1;
        for (int y = 0; y < p; y++) qp->sq[(y * y) % p] = (int16_t)y;
        int exp = (p - 1) / 5, z5 = 1;
        for (int a = 2; a < p; a++) { int c = (int)modpow(a, exp, p); if (c != 1) { z5 = c; break; } }
        int zp[5] = {1};
        for (int j = 1; j < 5; j++) zp[j] = (zp[j - 1] * z5) % p;
        qp->dl[0] = -1;
        for (int x = 1; x < p; x++) {
            int c = (int)modpow(x, exp, p);
            for (int j = 0; j < 5; j++) if (zp[j] == c) { qp->dl[x] = (int8_t)j; break; }
        }
    }
    for (int p = 101; NN < NN_MAX && p < 440; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        N_PRIMES[NN] = p;
        LEG[NN][0] = 0;
        for (int x = 1; x < p; x++) LEG[NN][x] = (modpow(x, (p - 1) / 2, p) == 1) ? 1 : -1;
        int8_t apt[450];
        for (int t = 0; t < p; t++) {
            if (t == 0) { apt[t] = 1; continue; }
            int q = (t * t - 11 * t - 1) % p; if (q < 0) q += p;
            if (q == 0) { apt[t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = (t * t - 6 * t + 1) % p; if (b2 < 0) b2 += p;
            int b42 = (2 * t * (t - 1)) % p; if (b42 < 0) b42 += p;
            int b6 = (t * t) % p;
            int sum = 0;
            for (int x = 0; x < p; x++) {
                int fx = (((4 * x + b2) * x + b42) * x + b6) % p;
                sum += LEG[NN][fx];
            }
            apt[t] = (int8_t)(-sum);
        }
        for (int k = 0; k < p; k++) {
            int ak = eval_A_dp2(k, p), bk = eval_B_dp2(k, p);
            if (bk == 0) AP_K[NN][k] = 1; /* t = inf, split I_5 */
            else {
                int tv = (int)((int64_t)ak * modinv(bk, p) % p);
                AP_K[NN][k] = apt[tv];
            }
        }
        NN++;
    }
}

static double nagao_dp2(int64_t a, int64_t b, int64_t c) {
    double tot = 0.0;
    for (int i = 0; i < NN; i++) {
        int p = N_PRIMES[i];
        int ap = (int)(a % p); if (ap < 0) ap += p;
        int bp = (int)(b % p); if (bp < 0) bp += p;
        int cp = (int)(c % p); if (cp < 0) cp += p;
        int s = LEG[i][ap]; /* k = inf -> t = inf, split I_5, a_inf = 1 */
        const int8_t *apk = AP_K[i];
        const int8_t *leg = LEG[i];
        for (int k = 0; k < p; k++) {
            int fv = ((ap * k + bp) % p * k + cp) % p;
            s += leg[fv] * apk[k];
        }
        tot += -(double)s / (double)p;
    }
    return tot / (double)NN;
}

static inline double nagao_dp2_fast(int64_t a, int64_t b, int64_t c, int nuse) {
    double tot = 0.0;
    for (int i = 0; i < nuse; i++) {
        int p = N_PRIMES[i];
        int ap = (int)(a % p); if (ap < 0) ap += p;
        int bp = (int)(b % p); if (bp < 0) bp += p;
        int cp = (int)(c % p); if (cp < 0) cp += p;
        int s = LEG[i][ap];
        const int8_t *apk = AP_K[i];
        const int8_t *leg = LEG[i];
        int fv = cp;
        int df = (ap + bp) % p;
        int d2f = (2 * ap) % p;
        for (int k = 0; k < p; k++) {
            s += leg[fv] * apk[k];
            fv += df; if (fv >= p) fv -= p;
            df += d2f; if (df >= p) df -= p;
        }
        tot += -(double)s / (double)p;
    }
    return tot / (double)nuse;
}

/* Sanity check 1: on DP Thm 2 intermediate, wait: F(k) = D(s(k)) up to sq = -5*(3k^4+116k^3-218k^2-116k+3) has nagao ~ 0.93-0.19 = 0.74! */
static void sanity_check(void) {
    double tot = 0.0;
    for (int i = 0; i < NN; i++) {
        int p = N_PRIMES[i];
        int s = LEG[i][((-15) % p + p) % p];
        for (int k = 0; k < p; k++) {
            int64_t k2 = (int64_t)k*k % p, k3 = k2*k % p, k4 = k3*k % p;
            int64_t fv = -5 * (3*k4 + 116*k3 - 218*k2 - 116*k + 3) % p;
            if (fv < 0) fv += p;
            s += LEG[i][fv] * AP_K[i][k];
        }
        tot += -(double)s / (double)p;
    }
    printf("Sanity DP Thm 3 (r_D + r_Dh = 1) nagao = %.3f (using %d primes, %d Q-primes loaded)\n", tot / NN, NN, NQP);
}

static const int8_t INV5[5] = {0, 1, 3, 2, 4};

/* Check if (a k^2 + b k + c) splitting at r_idx[0..ns-1] with rational values y[0..ns-1]
 * has nontrivial 5-Selmer kernel! Wait: r = rp/rq; for oo, rq=0, rp=1, y = sqrt(a).
 * For finite r = rp/rq, y = sqrt(rq^2 * F(rp/rq)).
 * g_r(k0, w0) = (2*y^2 + rq*(2*a*rp + b*rq)*(k0*rq - rp) - 2*y*rq^2*w0) / (+ 2*y*rq^2*w0).
 */
static const int RP[8] = {0, 1, -1, 2, -3, -1, 1, 1};
static const int RQ[8] = {1, 1,  1, 1,  1,  2, 3, 0};

static int has_sel5_kernel_3(int64_t a, int64_t b, int64_t c, const int ridx[3], const int64_t yv[3]) {
    int basis[3][3];
    int rk = 0;
    int seen = 0;
    for (int qi = 0; qi < NQP; qi++) {
        int p = QP[qi].p;
        int ap = (int)(a % p); if (ap < 0) ap += p;
        int bp = (int)(b % p); if (bp < 0) bp += p;
        int cp = (int)(c % p); if (cp < 0) cp += p;
        int64_t yp[3], fp[3], rq2y2[3], rqy2[3];
        for (int j = 0; j < 3; j++) {
            int y = (int)(yv[j] % p); if (y < 0) y += p;
            yp[j] = y;
            int rp = (RP[ridx[j]] % p + p) % p;
            int rq = RQ[ridx[j]];
            if (rq == 0) {
                fp[j] = bp;
                rq2y2[j] = (2LL * y * y) % p;
                rqy2[j] = (2LL * y) % p;
            } else {
                fp[j] = (int64_t)rq * ((2LL * ap * rp + (int64_t)bp * rq) % p) % p;
                rq2y2[j] = (2LL * y * y) % p;
                rqy2[j] = (2LL * y * rq * rq) % p;
            }
        }
        const int16_t *sq = QP[qi].sq;
        const int8_t *dl = QP[qi].dl;
        for (int ri = 0; ri < QP[qi].nr; ri++) {
            int k0 = QP[qi].roots[ri];
            int fv = ((ap * k0 + bp) % p * k0 + cp) % p;
            int w0 = sq[fv];
            if (w0 <= 0) continue;
            int row[3];
            int ok = 1;
            for (int j = 0; j < 3; j++) {
                int rq = RQ[ridx[j]];
                int64_t mid;
                if (rq == 0) {
                    mid = (rq2y2[j] * k0 + fp[j]) % p;
                } else {
                    int rp = (RP[ridx[j]] % p + p) % p;
                    int64_t diff = ((int64_t)k0 * rq - rp) % p; if (diff < 0) diff += p;
                    mid = (rq2y2[j] + fp[j] * diff) % p;
                }
                int64_t tail = (rqy2[j] * w0) % p;
                int num = (int)((mid - tail + p) % p);
                int den = (int)((mid + tail) % p);
                if (!num || !den) { ok = 0; break; }
                int e = dl[num] - dl[den]; if (e < 0) e += 5;
                row[j] = e;
            }
            if (!ok) continue;
            seen++;
            /* Gaussian elimination into basis */
            for (int r = 0; r < rk; r++) {
                int piv = (basis[r][0] ? 0 : (basis[r][1] ? 1 : 2));
                int f = row[piv];
                if (f) {
                    for (int j = piv; j < 3; j++) {
                        row[j] = (row[j] - f * basis[r][j]) % 5;
                        if (row[j] < 0) row[j] += 5;
                    }
                }
            }
            int piv = (row[0] ? 0 : (row[1] ? 1 : (row[2] ? 2 : -1)));
            if (piv >= 0) {
                int inv = INV5[row[piv]];
                for (int j = piv; j < 3; j++) basis[rk][j] = (row[j] * inv) % 5;
                for (int j = 0; j < piv; j++) basis[rk][j] = 0;
                rk++;
                if (rk == 3) return 0;
            }
        }
    }
    return (seen >= 8 && rk < 3) ? (3 - rk) : 0;
}

typedef struct {
    int tid, nthreads;
    int mode;
    int ridx[3];
    int ymax;
} Task;

static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;

static void *worker_linear(void *arg) {
    Task *tk = (Task *)arg;
    /* General linear twists F(k) = a k + b, 1 <= a <= 600, |b| <= 600, wait also negative a!
     * Fast Nagao over first 18 primes, confirm with 55 primes if > 0.55. */
    int AMAX = 500;
    for (int a = -AMAX + tk->tid; a <= AMAX; a += tk->nthreads) {
        if (a == 0) continue;
        for (int b = -AMAX; b <= AMAX; b++) {
            if (b == 0) continue;
            if (gcd64(a, b) != 1) continue;
            /* skip if a*k + b shares a square? already gcd=1 */
            double s1 = nagao_dp2_fast(0, a, b, 16);
            if (s1 > 0.65) {
                double s2 = nagao_dp2(0, a, b);
                if (s2 > 0.55) {
                    pthread_mutex_lock(&PMUX);
                    printf("  [LIN NAGAO] F(k) = %d k + %d : nag55 = %.3f (nag16 = %.3f)\n", a, b, s2, s1);
                    fflush(stdout);
                    pthread_mutex_unlock(&PMUX);
                }
            }
        }
    }
    return NULL;
}

static void *worker_quad_gen(void *arg) {
    Task *tk = (Task *)arg;
    /* General quadratic twists F(k) = a k^2 + b k + c, 1 <= |a| <= 20, |b| <= 120, |c| <= 120 */
    int AMAX = 20, BMAX = 120, CMAX = 120;
    for (int a = -AMAX + tk->tid; a <= AMAX; a += tk->nthreads) {
        if (a == 0) continue;
        for (int b = -BMAX; b <= BMAX; b++) {
            for (int c = -CMAX; c <= CMAX; c++) {
                if (c == 0) continue;
                if (b * b == 4 * a * c) continue;
                if (gcd64(gcd64(a, b), c) != 1) continue;
                double s1 = nagao_dp2_fast(a, b, c, 16);
                if (s1 > 0.72) {
                    double s2 = nagao_dp2(a, b, c);
                    if (s2 > 0.62) {
                        pthread_mutex_lock(&PMUX);
                        printf("  [QUAD NAGAO] F(k) = %d k^2 + %d k + %d : nag55 = %.3f (nag16 = %.3f)\n", a, b, c, s2, s1);
                        fflush(stdout);
                        pthread_mutex_unlock(&PMUX);
                    }
                }
            }
        }
    }
    return NULL;
}

static void *worker_quad_3split(void *arg) {
    Task *tk = (Task *)arg;
    /* Quadratic twists F(k) interpolating F(r_j) = (y_j / rq_j)^2 for 3 integer places r0, r1, r2! */
    int r0 = RP[tk->ridx[0]], r1 = RP[tk->ridx[1]], r2 = RP[tk->ridx[2]];
    int rq0 = RQ[tk->ridx[0]], rq1 = RQ[tk->ridx[1]], rq2 = RQ[tk->ridx[2]];
    int ymax = tk->ymax;
    for (int y0 = 1 + tk->tid; y0 <= ymax; y0 += tk->nthreads) {
        int64_t v0 = (int64_t)y0 * y0;
        for (int y1 = 1; y1 <= ymax; y1++) {
            int64_t v1 = (int64_t)y1 * y1;
            for (int y2 = 1; y2 <= ymax; y2++) {
                if (gcd64(gcd64(y0, y1), y2) != 1) continue;
                int64_t v2 = (int64_t)y2 * y2;
                int64_t a, b, c, scale;
                if (rq2 == 0) {
                    /* r0, r1 finite (rq0=rq1=1), r2 = oo: a = v2, F(r0)=v0, F(r1)=v1 */
                    int64_t d = r1 - r0; /* scale by d^2 so yj scales by |d|! */
                    a = v2 * d * d;
                    int64_t num_b = (v1 - v0) - v2 * (r1 * r1 - r0 * r0);
                    b = num_b * d;
                    c = v0 * d * d - a * r0 * r0 - b * r0;
                    scale = llabs(d);
                } else {
                    /* All 3 integer places (rq0=rq1=rq2=1) */
                    int64_t d0 = (r0 - r1) * (r0 - r2);
                    int64_t d1 = (r1 - r0) * (r1 - r2);
                    int64_t d2 = (r2 - r0) * (r2 - r1);
                    int64_t D = (r1 - r0) * (r2 - r0) * (r2 - r1);
                    /* Multiply by D^2 so square classes at r0, r1, r2 stay squares! */
                    int64_t m0 = D / d0, m1 = D / d1, m2 = D / d2;
                    int64_t a0 = v0 * m0 + v1 * m1 + v2 * m2;
                    int64_t b0 = -(v0 * m0 * (r1 + r2) + v1 * m1 * (r0 + r2) + v2 * m2 * (r0 + r1));
                    int64_t c0 = v0 * m0 * r1 * r2 + v1 * m1 * r0 * r2 + v2 * m2 * r0 * r1;
                    a = a0 * D; b = b0 * D; c = c0 * D;
                    scale = llabs(D);
                }
                if (a == 0 || b * b == 4 * a * c) continue;
                int64_t yv[3] = {y0 * scale, y1 * scale, y2 * scale};
                int kd = has_sel5_kernel_3(a, b, c, tk->ridx, yv);
                if (kd > 0) {
                    int64_t g = gcd64(gcd64(a, b), c);
                    double ng = nagao_dp2(a / g, b / g, c / g);
                    if (ng > 0.55) {
                        pthread_mutex_lock(&PMUX);
                        printf("  [3-SPLIT r=(%d,%d,%d) y=(%d,%d,%d)] F = %lld k^2 + %lld k + %lld | sel5=%d nag55=%.3f\n",
                               tk->ridx[0], tk->ridx[1], tk->ridx[2], y0, y1, y2, a/g, b/g, c/g, kd, ng);
                        fflush(stdout);
                        pthread_mutex_unlock(&PMUX);
                    }
                }
            }
        }
    }
    return NULL;
}

int main(void) {
    init_tables();
    sanity_check();
    int NT = 12;
    pthread_t th[12];
    Task tks[12];

    printf("\n=== Scan B1: General linear twists F(k) = a k + b (|a|,|b|<=500) of DP Thm 2 ===\n");
    fflush(stdout);
    for (int i = 0; i < NT; i++) { tks[i] = (Task){i, NT, 0, {0,0,0}, 0}; pthread_create(&th[i], NULL, worker_linear, &tks[i]); }
    for (int i = 0; i < NT; i++) pthread_join(th[i], NULL);

    printf("\n=== Scan B2: 2-split linear twists F(k) of DP Thm 2 (exact 5-Selmer, y1,y2 <= 2500) ===\n");
    fflush(stdout);
    int pairs[][2] = {{0,1},{0,2},{0,3},{0,4},{1,2},{3,4}};
    for (int pi = 0; pi < 6; pi++) {
        int r0 = RP[pairs[pi][0]], r1 = RP[pairs[pi][1]];
        int64_t d = r1 - r0;
        for (int y0 = 1; y0 <= 2000; y0++) {
            for (int y1 = 1; y1 <= 2000; y1++) {
                if (gcd64(y0, y1) != 1) continue;
                int64_t v0 = (int64_t)y0 * y0, v1 = (int64_t)y1 * y1;
                if (v0 == v1) continue;
                int64_t a = (v1 - v0) * d;
                int64_t b = v0 * d * d - a * r0;
                int mode = -2, seen = 0, alive = 1;
                for (int qi = 0; qi < NQP && alive; qi++) {
                    int p = QP[qi].p;
                    int ap = (int)(a % p); if (ap < 0) ap += p;
                    int bp = (int)(b % p); if (bp < 0) bp += p;
                    int64_t yp0 = (y0 * llabs(d)) % p, yp1 = (y1 * llabs(d)) % p;
                    int64_t y20 = 2 * yp0 * yp0 % p, y21 = 2 * yp1 * yp1 % p;
                    const int16_t *sq = QP[qi].sq;
                    const int8_t *dl = QP[qi].dl;
                    for (int ri = 0; ri < QP[qi].nr; ri++) {
                        int k0 = QP[qi].roots[ri];
                        int fv = (int)(((int64_t)ap * k0 + bp) % p);
                        int w0 = sq[fv];
                        if (w0 <= 0) continue;
                        int64_t m0 = (y20 + (int64_t)ap * ((k0 - r0 + p) % p)) % p;
                        int64_t t0 = (2 * yp0 * w0) % p;
                        int64_t m1 = (y21 + (int64_t)ap * ((k0 - r1 + p) % p)) % p;
                        int64_t t1 = (2 * yp1 * w0) % p;
                        int n0 = (int)((m0 - t0 + p) % p), d0 = (int)((m0 + t0) % p);
                        int n1 = (int)((m1 - t1 + p) % p), d1 = (int)((m1 + t1) % p);
                        if (!n0 || !d0 || !n1 || !d1) continue;
                        int e0 = dl[n0] - dl[d0]; if (e0 < 0) e0 += 5;
                        int e1 = dl[n1] - dl[d1]; if (e1 < 0) e1 += 5;
                        seen++;
                        if (!e0 && !e1) continue;
                        int cur = (!e0) ? 5 : (5 - (e1 * INV5[e0]) % 5) % 5;
                        if (mode == -2) mode = cur;
                        else if (mode != cur) { alive = 0; break; }
                    }
                }
                if (alive && seen >= 8) {
                    int64_t g = gcd64(a, b);
                    double ng = nagao_dp2(0, a/g, b/g);
                    if (ng > 0.5) {
                        printf("  [2-SPLIT LIN r=(%d,%d) y=(%d,%d)] F = %lld k + %lld | nag55=%.3f\n",
                               r0, r1, y0, y1, a/g, b/g, ng);
                        fflush(stdout);
                    }
                }
            }
        }
    }

    printf("\n=== Scan C1: General quadratic twists F(k) = a k^2 + b k + c (|a|<=20, |b|,|c|<=120) of DP Thm 2 ===\n");
    fflush(stdout);
    for (int i = 0; i < NT; i++) { tks[i] = (Task){i, NT, 1, {0,0,0}, 0}; pthread_create(&th[i], NULL, worker_quad_gen, &tks[i]); }
    for (int i = 0; i < NT; i++) pthread_join(th[i], NULL);

    printf("\n=== Scan C2: 3-split quadratic twists of DP Thm 2 (exact 5-Selmer, y <= 85) ===\n");
    fflush(stdout);
    int triples[][3] = {{0,1,2},{0,1,3},{0,1,4},{0,2,3},{0,2,4},{0,3,4},{0,1,7},{0,2,7},{0,3,7},{0,4,7},{1,3,4},{3,4,7}};
    int ntri = sizeof(triples) / sizeof(triples[0]);
    for (int ti = 0; ti < ntri; ti++) {
        for (int i = 0; i < NT; i++) {
            tks[i] = (Task){i, NT, 2, {triples[ti][0], triples[ti][1], triples[ti][2]}, 85};
            pthread_create(&th[i], NULL, worker_quad_3split, &tks[i]);
        }
        for (int i = 0; i < NT; i++) pthread_join(th[i], NULL);
    }
    printf("All DP Thm 2 scans done!\n");
    return 0;
}
