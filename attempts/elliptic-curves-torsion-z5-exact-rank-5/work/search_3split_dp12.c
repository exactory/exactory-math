/*
 * Algebraic-number-field 3-split and 4-split quadratic twist scanner on 12 cores:
 *  - DP2_M6: D(s) = a*s^2 + b*s + c splitting s^2 - 3s - 9 (over Q(sqrt(5))) AND s = -6,
 *    filtering for >= 1 additional split rational pole among {3/2, 6, -3/2} (catches DP Thm 3 at (-1,1,1)!).
 *  - DP2_P6: splitting s^2 - 3s - 9 AND s = 6, filtering for >= 1 additional split rational pole among {-3/2, -6, 3/2}.
 *  - DP1_54: splitting 40s^2 - 41s + 40 (over Q(sqrt(-39))) AND s = 5/4, filtering for >= 1 additional split pole among {-5/4, 4/5, -4/5}.
 *  - DP1_M54: splitting 40s^2 - 41s + 40 AND s = -5/4 (by replacing s -> -s? no, 40s^2+41s+40), so exact symmetry covers s = +-4/5 via s -> 1/s.
 * Evaluates 16-prime screen (> 0.50) and 64-prime Nagao for both r_D and r_{Dh}!
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <pthread.h>

#define NN 64
#define MAXP 600
#define NTHREADS 12

static int PN[NN];
static int8_t LEG[NN][MAXP];
static int8_t AP_T[NN][MAXP];
static int8_t AP_DP2S[2][NN][MAXP], AP_DP2S_INF[2][NN];
static int8_t AP_DP1S[2][NN][MAXP], AP_DP1S_INF[2][NN];
static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;

static int modpow(int64_t a, int64_t e, int m) {
    int64_t r = 1;
    a %= m; if (a < 0) a += m;
    while (e > 0) { if (e & 1) r = (r * a) % m; a = (a * a) % m; e >>= 1; }
    return (int)r;
}

static inline int gcd_i(int a, int b) {
    a = a < 0 ? -a : a; b = b < 0 ? -b : b;
    while (b) { int t = a % b; a = b; b = t; }
    return a;
}

static inline int64_t gcd128_small(__int128 a, __int128 b) {
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b) { __int128 t = a % b; a = b; b = t; }
    return (int64_t)a;
}

static inline int is_sq128(__int128 n) {
    if (n <= 0) return 0;
    /* Quick mod 64/63/65 filter */
    unsigned m64 = (unsigned)(n & 63);
    if (!((0x0202021202030213ULL >> m64) & 1ULL)) return 0;
    double d = sqrt((double)n);
    __int128 r = (__int128)d;
    while (r * r > n) r--;
    while ((r + 1) * (r + 1) <= n) r++;
    return r * r == n;
}

static inline int mod128(__int128 x, int p) {
    int r = (int)(x % p);
    return r < 0 ? r + p : r;
}

static void init_all(void) {
    int nc = 0;
    for (int p = 67; nc < NN && p < MAXP; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PN[nc] = p;
        LEG[nc][0] = 0;
        for (int x = 1; x < p; x++) LEG[nc][x] = (modpow(x, (p - 1) / 2, p) == 1) ? 1 : -1;
        for (int t = 0; t < p; t++) {
            if (t == 0) { AP_T[nc][t] = 1; continue; }
            int q = (t * t - 11 * t - 1) % p; if (q < 0) q += p;
            if (q == 0) { AP_T[nc][t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = (t * t - 6 * t + 1) % p; if (b2 < 0) b2 += p;
            int b42 = (2 * t * (t - 1)) % p; if (b42 < 0) b42 += p;
            int b6 = (t * t) % p;
            int s = 0;
            for (int x = 0; x < p; x++) s += LEG[nc][(((4*x + b2)*x + b42)*x + b6) % p];
            AP_T[nc][t] = (int8_t)(-s);
        }
        int8_t ap_d2si = AP_T[nc][(int)((int64_t)(p - 1) * modpow(8, p - 2, p) % p)];
        AP_DP2S_INF[0][nc] = ap_d2si;
        AP_DP2S_INF[1][nc] = (int8_t)(LEG[nc][5] * ap_d2si);
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A = -((s2 - 3*s - 9) % p) * ((s2 + 3*s - 9) % p) % p; if (A < 0) A += p;
            int64_t B = 2LL * ((s2 - 36) % p) % p * ((4*s2 - 9) % p) % p; if (B < 0) B += p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_DP2S[0][nc][s] = ap;
            AP_DP2S[1][nc][s] = (int8_t)(LEG[nc][(int)(5LL * (s2 + 9) % p)] * ap);
        }
        int8_t ap_d1si = AP_T[nc][modpow(3, p - 2, p)];
        AP_DP1S_INF[0][nc] = ap_d1si;
        AP_DP1S_INF[1][nc] = (int8_t)(LEG[nc][41 % p] * ap_d1si);
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A = 4LL * ((16*s2 - 25) % p) % p * ((25*s2 - 16) % p) % p; if (A < 0) A += p;
            int64_t B = 3LL * ((40*s2 - 41*s + 40) % p) % p * ((40*s2 + 41*s + 40) % p) % p; if (B < 0) B += p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_DP1S[0][nc][s] = ap;
            AP_DP1S[1][nc][s] = (int8_t)(LEG[nc][(int)(41LL * (s2 + 1) % p)] * ap);
        }
        nc++;
    }
}

static void eval_cand(const char *tag, int is_dp1, __int128 A, __int128 B, __int128 C, int x, int y, int z, int nsp) {
    if (A == 0 && B == 0) return;
    if (B * B == 4 * A * C) return;
    /* Skip constant * h(s) */
    if (!is_dp1 && B == 0 && C == 9 * A) return;
    if (is_dp1 && B == 0 && C == A) return;
    int8_t (*arr)[NN][MAXP] = is_dp1 ? AP_DP1S : AP_DP2S;
    int8_t (*ainf)[NN] = is_dp1 ? AP_DP1S_INF : AP_DP2S_INF;
    double s0 = 0.0, s1 = 0.0; int u = 0;
    for (int i = 0; i < 16; i++) {
        int p = PN[i];
        int a0 = mod128(A, p), b0 = mod128(B, p), c0 = mod128(C, p);
        if (!a0 && !b0 && !c0) continue;
        const int8_t *lg = LEG[i], *v0 = arr[0][i], *v1 = arr[1][i];
        int t0 = lg[a0] * ainf[0][i], t1 = lg[a0] * ainf[1][i];
        int val = c0, step = (a0 + b0) % p, step2 = (2 * a0) % p;
        for (int s = 0; s < p; s++) {
            int8_t lv = lg[val];
            t0 += lv * v0[s]; t1 += lv * v1[s];
            val += step; if (val >= p) val -= p;
            step += step2; if (step >= p) step -= p;
        }
        s0 += -(double)t0 / p; s1 += -(double)t1 / p; u++;
    }
    if (u < 12) return;
    if (nsp < 4 && s0 / u < 0.45 && s1 / u < 0.55) return;
    for (int i = 16; i < NN; i++) {
        int p = PN[i];
        int a0 = mod128(A, p), b0 = mod128(B, p), c0 = mod128(C, p);
        if (!a0 && !b0 && !c0) continue;
        const int8_t *lg = LEG[i], *v0 = arr[0][i], *v1 = arr[1][i];
        int t0 = lg[a0] * ainf[0][i], t1 = lg[a0] * ainf[1][i];
        int val = c0, step = (a0 + b0) % p, step2 = (2 * a0) % p;
        for (int s = 0; s < p; s++) {
            int8_t lv = lg[val];
            t0 += lv * v0[s]; t1 += lv * v1[s];
            val += step; if (val >= p) val -= p;
            step += step2; if (step >= p) step -= p;
        }
        s0 += -(double)t0 / p; s1 += -(double)t1 / p; u++;
    }
    double rD = s0 / u, rDh = s1 / u;
    if (rD > 0.72 || rDh > 0.72 || rD + rDh > 1.15 || (nsp >= 4 && rD > 0.55)) {
        int64_t g = gcd128_small(gcd128_small(A, B), C);
        if (g > 0) { A /= g; B /= g; C /= g; }
        /* Multiply back by squarefree part of multiplier so sign & class are clear! Wait A,B,C already scaled by 1/g -> print g too! */
        pthread_mutex_lock(&PMUX);
        printf("[%s nsp=%d] (%d,%d,%d) g=%lld | A=%lld B=%lld C=%lld | rD=%.3f rDh=%.3f sum=%.3f\n",
               tag, nsp, x, y, z, (long long)g, (long long)A, (long long)B, (long long)C, rD, rDh, rD + rDh);
        fflush(stdout);
        pthread_mutex_unlock(&PMUX);
    }
}

typedef struct { int tid, mode; } WArg;
static long long CNT_FOUND = 0, CNT_4 = 0;

static void *worker(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, mode = ag->mode;
    int L = (mode <= 1) ? 180 : 140;
    long long lf = 0, l4 = 0;
    for (int z = 1 + tid; z <= L; z += NTHREADS) {
        __int128 z2 = (__int128)z * z;
        for (int y = 0; y <= L; y++) { /* (x,y) -> (-x,-y) gives same square! */
            __int128 y2 = (__int128)y * y;
            for (int x = -L; x <= L; x++) {
                if (y == 0 && x < 0) continue;
                if (gcd_i(gcd_i(x, y), z) != 1) continue;
                __int128 x2 = (__int128)x * x, xy = (__int128)x * y;
                if (mode == 0) {
                    /* DP2 (s^2-3s-9, s=-6): 180*D = (-x^2+10xy-5y^2+4z^2)s^2 + (3x^2+30xy+15y^2-12z^2)s + (54x^2-180xy+270y^2-36z^2)
                     * Note scale D*180 = 36*(5*D), so mult by 5 gives 900*D = (30)^2 * D -> same square class as 5*(180*D)!
                     * D(3/2) ~ 5*x^2 - 10*xy + 25*y^2 - 4*z^2
                     * D(6)   ~ 5*(x^2 + 10*xy + 5*y^2 + z^2)
                     * D(-3/2)~ 5*(21*x^2 - 90*xy + 105*y^2 - 4*z^2) */
                    __int128 q1 = 5*x2 - 10*xy + 25*y2 - 4*z2;
                    __int128 q2 = 5*(x2 + 10*xy + 5*y2 + z2);
                    __int128 q3 = 5*(21*x2 - 90*xy + 105*y2 - 4*z2);
                    int nsp = 2 + is_sq128(q1) + is_sq128(q2) + is_sq128(q3);
                    if (nsp >= 3) {
                        lf++; if (nsp >= 4) l4++;
                        __int128 A = 5*(-x2 + 10*xy - 5*y2 + 4*z2);
                        __int128 B = 5*(3*x2 + 30*xy + 15*y2 - 12*z2);
                        __int128 C = 5*(54*x2 - 180*xy + 270*y2 - 36*z2);
                        eval_cand("DP2_M6", 0, A, B, C, x, y, z, nsp);
                    }
                } else if (mode == 1) {
                    /* DP2 (s^2-3s-9, s=6): 36*D = (-x^2-6xy-5y^2+4z^2)s^2 + (3x^2+30xy+15y^2-12z^2)s + (18x^2+36xy+90y^2-36z^2)
                     * 36 = 6^2! Already exact square class of D! */
                    __int128 A = -x2 - 6*xy - 5*y2 + 4*z2;
                    __int128 B = 3*x2 + 30*xy + 15*y2 - 12*z2;
                    __int128 C = 18*x2 + 36*xy + 90*y2 - 36*z2;
                    __int128 q1 = 36*A - 6*B + C;
                    __int128 q2 = 9*A + 6*B + 4*C;
                    __int128 q3 = 9*A - 6*B + 4*C;
                    int nsp = 2 + is_sq128(q1) + is_sq128(q2) + is_sq128(q3);
                    if (nsp >= 3) {
                        lf++; if (nsp >= 4) l4++;
                        eval_cand("DP2_P6", 0, A, B, C, x, y, z, nsp);
                    }
                } else if (mode == 2) {
                    /* DP1 (40s^2-41s+40, s=5/4): 2255*D, scale by 2255 => 2255^2 * D (exact square class!) */
                    __int128 A0 = -1760*x2 - 18880*xy + 68640*y2 + 1760*z2;
                    __int128 B0 = 1804*x2 + 52152*xy - 70356*y2 - 1804*z2;
                    __int128 C0 = 495*x2 - 35690*xy - 19305*y2 + 1760*z2;
                    /* Check 2255 * 16 * D(-5/4), 2255 * 25 * D(4/5), 2255 * 25 * D(-4/5) */
                    __int128 q1 = 2255 * (25*A0 - 20*B0 + 16*C0);
                    __int128 q2 = 2255 * (16*A0 + 20*B0 + 25*C0);
                    __int128 q3 = 2255 * (16*A0 - 20*B0 + 25*C0);
                    int nsp = 2 + is_sq128(q1) + is_sq128(q2) + is_sq128(q3);
                    if (nsp >= 3) {
                        lf++; if (nsp >= 4) l4++;
                        eval_cand("DP1_54", 1, 2255 * A0, 2255 * B0, 2255 * C0, x, y, z, nsp);
                    }
                }
            }
        }
    }
    pthread_mutex_lock(&PMUX);
    CNT_FOUND += lf; CNT_4 += l4;
    pthread_mutex_unlock(&PMUX);
    return NULL;
}

static void run_m(int m, const char *lbl) {
    CNT_FOUND = 0; CNT_4 = 0;
    printf("=== %s ===\n", lbl); fflush(stdout);
    pthread_t th[NTHREADS]; WArg ag[NTHREADS];
    for (int t = 0; t < NTHREADS; t++) { ag[t] = (WArg){t, m}; pthread_create(&th[t], NULL, worker, &ag[t]); }
    for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    printf("  (evaluated %lld 3+-split twists, of which %lld were 4+-split)\n", CNT_FOUND, CNT_4);
    fflush(stdout);
}

int main(void) {
    init_all();
    run_m(0, "DP2_M6: (s^2-3s-9, s=-6) + >=1 extra rational pole, L=180");
    run_m(1, "DP2_P6: (s^2-3s-9, s=6)  + >=1 extra rational pole, L=180");
    run_m(2, "DP1_54: (40s^2-41s+40, s=5/4) + >=1 extra rational pole, L=140");
    printf("=== ALL 3-SPLIT / 4-SPLIT SCANS COMPLETE ===\n");
    return 0;
}
