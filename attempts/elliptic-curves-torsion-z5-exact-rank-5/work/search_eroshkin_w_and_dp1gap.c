/*
 * Targeted multi-threaded scans for G(Z/5Z) >= 5 and C(Z/5Z) >= 6:
 *  Mode 0: DP1_54  odd-parity complement (x != y mod 2, gcd(x,y,z)=1), L=220
 *  Mode 1: DP1_M54 odd-parity complement (x != y mod 2, gcd(x,y,z)=1), L=220
 *          (closes the x != y mod 2 Z[sqrt(-39)] / 2 subcase vs search_3split_dp1_full.c)
 *  Mode 2: Eroshkin w-line (w = T + 2/T) ALL 3+-split d=1 quadratics D(2)=u^2, D(-2)=v^2, D(3)=r^2, L=110
 *  Mode 3: Eroshkin w-line 3+-split sign-flipped D(2)=-u^2, D(-2)=-v^2, D(3)=r^2 (splits D*(w^2-8)), L=110
 *  Mode 4: Eroshkin w-line 4-split quadratics D(+-2), D(+-3) squares, L=320 (plus sign-flipped)
 *  Mode 5: Eroshkin w-line cubic-field-split D(theta) = (x + y*theta + z*theta^2)^2
 *          for theta^3 - 2*theta^2 - 8*theta + 18 = 0, requiring >=2 of {D(+-2), D(+-3)} squares, L=150
 *  Mode 6: Eroshkin v-line (v = T - 2/T) cubic-field-split D(theta) = (x + y*theta + z*theta^2)^2
 *          for theta^3 - 2*theta^2 + 4*theta - 2 = 0, requiring D(1), D(-1) squares, L=180
 *  Mode 7: Eroshkin u-line (z = 4(u^2+1)/(u^2-1)) cubic-field-split D(theta) = (x + y*theta + z*theta^2)^2
 *          for theta^3 - 3*theta^2 - 5*theta - 9 = 0, requiring >=2 of {D(+-1), D(+-3)} squares, L=150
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
/* 0: DP1 s-line, 1: Eroshkin w-line, 2: Eroshkin v-line, 3: Eroshkin u-line */
static int8_t AP_F[4][2][NN][MAXP];
static int8_t AP_INF[4][2][NN];

static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;
static long long CNT_EVAL = 0, CNT_EXTRA = 0;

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

static inline int is_sq128(__int128 n) {
    if (n <= 0) return 0;
    unsigned m64 = (unsigned)(n & 63);
    if (!((0x0202021202030213ULL >> m64) & 1ULL)) return 0;
    unsigned m45 = (unsigned)(n % 45);
    static const uint8_t ok45[45] = {
        1,1,0,0,1,0,0,0,0,1,1,0,0,0,0,
        0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,
        0,1,0,0,1,0,1,0,0,0,1,0,0,0,0
    };
    if (!ok45[m45]) return 0;
    unsigned m7 = (unsigned)(n % 7);
    if (m7 != 0 && m7 != 1 && m7 != 2 && m7 != 4) return 0;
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

static inline int mp(int64_t x, int p) {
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
            int q = mp((int64_t)t * t - 11 * t - 1, p);
            if (q == 0) { AP_T[nc][t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = mp((int64_t)t * t - 6 * t + 1, p);
            int b42 = mp(2LL * t * (t - 1), p);
            int b6 = (int)((int64_t)t * t % p);
            int s = 0;
            for (int x = 0; x < p; x++) s += LEG[nc][(((4 * x + b2) * x + b42) * x + b6) % p];
            AP_T[nc][t] = (int8_t)(-s);
        }
        /* Family 0: DP1 s-line, h = 41(s^2+1), t(inf) = 1/3 */
        int8_t a0i = AP_T[nc][modpow(3, p - 2, p)];
        AP_INF[0][0][nc] = a0i;
        AP_INF[0][1][nc] = (int8_t)(LEG[nc][41 % p] * a0i);
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A = mp(4LL * mp(16 * s2 - 25, p) * mp(25 * s2 - 16, p), p);
            int64_t B = mp(3LL * mp(40 * s2 - 41 * s + 40, p) * mp(40 * s2 + 41 * s + 40, p), p);
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_F[0][0][nc][s] = ap;
            AP_F[0][1][nc][s] = (int8_t)(LEG[nc][mp(41LL * (s2 + 1), p)] * ap);
        }
        /* Family 1: Eroshkin w-line (z = w^2 - 4), h = w^2 - 8, t(inf) = inf (split mult, a_p = 1) */
        AP_INF[1][0][nc] = 1;
        AP_INF[1][1][nc] = 1;
        for (int w = 0; w < p; w++) {
            int64_t z = mp((int64_t)w * w - 4, p);
            int64_t A = mp(-(z * z % p * z - 8 * z * z + 24 * z - 36), p);
            int64_t B = mp(12LL * z * (z - 5), p);
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_F[1][0][nc][w] = ap;
            AP_F[1][1][nc][w] = (int8_t)(LEG[nc][mp((int64_t)w * w - 8, p)] * ap);
        }
        /* Family 2: Eroshkin v-line (z = v^2 + 4), h = v^2 + 8, t(inf) = inf (a_p = 1) */
        AP_INF[2][0][nc] = 1;
        AP_INF[2][1][nc] = 1;
        for (int v = 0; v < p; v++) {
            int64_t z = mp((int64_t)v * v + 4, p);
            int64_t A = mp(-(z * z % p * z - 8 * z * z + 24 * z - 36), p);
            int64_t B = mp(12LL * z * (z - 5), p);
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_F[2][0][nc][v] = ap;
            AP_F[2][1][nc][v] = (int8_t)(LEG[nc][mp((int64_t)v * v + 8, p)] * ap);
        }
        /* Family 3: Eroshkin u-line (z = 4(u^2+1)/(u^2-1)), h = 2(u^2-1), t(inf) = t(z=4) = -(-4)/(-48) = -1/12 */
        int64_t a_z4 = mp(-(64 - 128 + 96 - 36), p); /* 4 */
        int64_t b_z4 = mp(12 * 4 * (-1), p);         /* -48 */
        int8_t a3i = AP_T[nc][(int)(a_z4 * modpow(b_z4, p - 2, p) % p)];
        AP_INF[3][0][nc] = a3i;
        AP_INF[3][1][nc] = (int8_t)(LEG[nc][2] * a3i);
        for (int u = 0; u < p; u++) {
            int64_t u2 = (int64_t)u * u % p;
            int64_t den = mp(u2 - 1, p);
            int8_t ap;
            if (den == 0) {
                ap = 1; /* z = inf -> t = inf */
            } else {
                int64_t z = 4LL * (u2 + 1) % p * modpow(den, p - 2, p) % p;
                int64_t A = mp(-(z * z % p * z - 8 * z * z + 24 * z - 36), p);
                int64_t B = mp(12LL * z * (z - 5), p);
                ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            }
            AP_F[3][0][nc][u] = ap;
            AP_F[3][1][nc][u] = (int8_t)(LEG[nc][mp(2LL * den, p)] * ap);
        }
        nc++;
    }
}

static void eval_q(const char *tag, int fam, __int128 A, __int128 B, __int128 C, int x, int y, int z, int nsp) {
    if (A == 0 && B == 0) return;
    if (B * B == 4 * A * C) return; /* square quadratic = trivial twist */
    /* Exclude known base quadratic h(s) for each family */
    if (B == 0) {
        if (fam == 0 && C == A) return;
        if (fam == 1 && C == -8 * A) return;
        if (fam == 2 && C == 8 * A) return;
        if (fam == 3 && C == -A) return;
    }
    int8_t (*arr)[NN][MAXP] = AP_F[fam];
    int8_t (*ainf)[NN] = AP_INF[fam];
    double s0 = 0.0, s1 = 0.0;
    int u = 0;
    for (int i = 0; i < 16; i++) {
        int p = PN[i];
        int a0 = mod128(A, p), b0 = mod128(B, p), c0 = mod128(C, p);
        if (!a0 && !b0 && !c0) continue;
        const int8_t *lg = LEG[i], *v0 = arr[0][i], *v1 = arr[1][i];
        int t0 = lg[a0] * ainf[0][i], t1 = lg[a0] * ainf[1][i];
        int val = c0, step = a0 + b0, step2 = a0 + a0;
        if (step >= p) step -= p;
        if (step2 >= p) step2 -= p;
        for (int s = 0; s < p; s++) {
            int8_t lv = lg[val];
            t0 += lv * v0[s];
            t1 += lv * v1[s];
            val += step; if (val >= p) val -= p;
            step += step2; if (step >= p) step -= p;
        }
        s0 += -(double)t0 / p;
        s1 += -(double)t1 / p;
        u++;
    }
    if (u < 12) return;
    if (s0 / u < 0.48 && s1 / u < 0.48 && (s0 + s1) / u < 0.78) return;
    for (int i = 16; i < NN; i++) {
        int p = PN[i];
        int a0 = mod128(A, p), b0 = mod128(B, p), c0 = mod128(C, p);
        if (!a0 && !b0 && !c0) continue;
        const int8_t *lg = LEG[i], *v0 = arr[0][i], *v1 = arr[1][i];
        int t0 = lg[a0] * ainf[0][i], t1 = lg[a0] * ainf[1][i];
        int val = c0, step = a0 + b0, step2 = a0 + a0;
        if (step >= p) step -= p;
        if (step2 >= p) step2 -= p;
        for (int s = 0; s < p; s++) {
            int8_t lv = lg[val];
            t0 += lv * v0[s];
            t1 += lv * v1[s];
            val += step; if (val >= p) val -= p;
            step += step2; if (step >= p) step -= p;
        }
        s0 += -(double)t0 / p;
        s1 += -(double)t1 / p;
        u++;
    }
    double r0 = s0 / u, r1 = s1 / u;
    if (r0 > 0.70 || r1 > 0.70 || r0 + r1 > 1.15) {
        pthread_mutex_lock(&PMUX);
        printf("[%s nsp=%d] (%d,%d,%d) | A=%lld B=%lld C=%lld | rD=%.3f rDh=%.3f sum=%.3f\n",
               tag, nsp, x, y, z, (long long)A, (long long)B, (long long)C, r0, r1, r0 + r1);
        fflush(stdout);
        pthread_mutex_unlock(&PMUX);
    }
}

typedef struct { int tid, mode; } WArg;

static void *worker(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, mode = ag->mode;
    long long le = 0, lx = 0;
    if (mode == 0 || mode == 1) {
        int L = 220;
        for (int z = 1 + tid; z <= L; z += NTHREADS) {
            __int128 z2 = (__int128)z * z;
            for (int y = 0; y <= L; y++) {
                __int128 y2 = (__int128)y * y;
                int xstart = -L;
                if (((xstart ^ y) & 1) == 0) xstart++; /* x != y mod 2 */
                for (int x = xstart; x <= L; x += 2) {
                    if (y == 0 && x < 0) continue;
                    if (gcd_i(gcd_i(x, y), z) != 1) continue;
                    __int128 x2 = (__int128)x * x, xy = (__int128)x * y;
                    if (mode == 0) {
                        __int128 A0 = -1760*x2 - 18880*xy + 68640*y2 + 7040*z2;
                        __int128 B0 = 1804*x2 + 52152*xy - 70356*y2 - 7216*z2;
                        __int128 C0 = 495*x2 - 35690*xy - 19305*y2 + 7040*z2;
                        int nsp = 2 + is_sq128(2255*(25*A0 - 20*B0 + 16*C0))
                                    + is_sq128(2255*(16*A0 + 20*B0 + 25*C0))
                                    + is_sq128(2255*(16*A0 - 20*B0 + 25*C0));
                        if (nsp >= 3) { le++; if (nsp >= 4) lx++; eval_q("DP1_54_odd", 0, 2255*A0, 2255*B0, 2255*C0, x, y, z, nsp); }
                    } else {
                        __int128 A0 = -1760*x2 + 45120*xy + 68640*y2 + 7040*z2;
                        __int128 B0 = 1804*x2 + 52152*xy - 70356*y2 - 7216*z2;
                        __int128 C0 = 5005*x2 - 5310*xy - 195195*y2 + 7040*z2;
                        int nsp = 2 + is_sq128(6765*(25*A0 + 20*B0 + 16*C0))
                                    + is_sq128(6765*(16*A0 + 20*B0 + 25*C0))
                                    + is_sq128(6765*(16*A0 - 20*B0 + 25*C0));
                        if (nsp >= 3) { le++; if (nsp >= 4) lx++; eval_q("DP1_M54_odd", 0, 6765*A0, 6765*B0, 6765*C0, x, y, z, nsp); }
                    }
                }
            }
        }
    } else if (mode == 2 || mode == 3) {
        int L = 110;
        int sgn = (mode == 2) ? 1 : -1;
        for (int r = 1 + tid; r <= L; r += NTHREADS) {
            __int128 r2 = (__int128)r * r;
            for (int u = 1; u <= L; u++) {
                __int128 u2 = (__int128)sgn * u * u;
                for (int v = 1; v <= u; v++) {
                    if (gcd_i(gcd_i(u, v), r) != 1) continue;
                    __int128 v2 = (__int128)sgn * v * v;
                    __int128 A = 5 * (4 * r2 - 5 * u2 + v2);
                    __int128 B = 25 * (u2 - v2);
                    __int128 C = 5 * (-16 * r2 + 30 * u2 + 6 * v2);
                    int nsp = 3 + is_sq128(9 * A - 3 * B + C);
                    le++; if (nsp >= 4) lx++;
                    eval_q(mode == 2 ? "ERO_w_3sp" : "ERO_w_3sp_h", 1, A, B, C, u, v, r, nsp);
                }
            }
        }
    } else if (mode == 4) {
        int L = 340;
        for (int sgn = -1; sgn <= 1; sgn += 2) {
            for (int r = 1 + tid; r <= L; r += NTHREADS) {
                __int128 r2 = (__int128)r * r;
                for (int u = 1; u <= L; u++) {
                    __int128 u2 = (__int128)sgn * u * u;
                    for (int v = 1; v <= u; v++) {
                        __int128 v2 = (__int128)sgn * v * v;
                        __int128 dm3 = 10 * (2 * r2 - 3 * u2 + 3 * v2); /* (9A0 - 3B0 + C0) */
                        if (!is_sq128(5 * dm3)) continue;
                        if (gcd_i(gcd_i(u, v), r) != 1) continue;
                        __int128 A = 5 * (4 * r2 - 5 * u2 + v2);
                        __int128 B = 25 * (u2 - v2);
                        __int128 C = 5 * (-16 * r2 + 30 * u2 + 6 * v2);
                        le++;
                        eval_q(sgn == 1 ? "ERO_w_4sp" : "ERO_w_4sp_h", 1, A, B, C, u, v, r, 4);
                    }
                }
            }
        }
    } else if (mode == 5) {
        /* Eroshkin w-line cubic field theta^3 - 2*theta^2 - 8*theta + 18 = 0 */
        int L = 160;
        for (int z = 0 + tid; z <= L; z += NTHREADS) {
            __int128 z2 = (__int128)z * z;
            for (int y = -L; y <= L; y++) {
                if (z == 0 && y < 0) continue;
                __int128 y2 = (__int128)y * y, yz = (__int128)y * z;
                for (int x = -L; x <= L; x++) {
                    if (z == 0 && y == 0 && x <= 0) continue;
                    __int128 x2 = (__int128)x * x, xy = (__int128)x * y, xz = (__int128)x * z;
                    __int128 A = y2 + 2 * xz + 4 * yz + 12 * z2;
                    __int128 B = 2 * xy + 16 * yz - 2 * z2;
                    __int128 C = x2 - 36 * yz - 36 * z2;
                    int c = is_sq128(4*A + 2*B + C) + is_sq128(4*A - 2*B + C)
                          + is_sq128(9*A + 3*B + C) + is_sq128(9*A - 3*B + C);
                    if (c >= 2) {
                        if (gcd_i(gcd_i(x, y), z) != 1) continue;
                        le++; if (c >= 3) lx++;
                        eval_q("ERO_w_cub", 1, A, B, C, x, y, z, 1 + c);
                    }
                }
            }
        }
    } else if (mode == 6) {
        /* Eroshkin v-line cubic field theta^3 - 2*theta^2 + 4*theta - 2 = 0 */
        int L = 180;
        for (int z = 0 + tid; z <= L; z += NTHREADS) {
            __int128 z2 = (__int128)z * z;
            for (int y = -L; y <= L; y++) {
                if (z == 0 && y < 0) continue;
                __int128 y2 = (__int128)y * y, yz = (__int128)y * z;
                for (int x = -L; x <= L; x++) {
                    if (z == 0 && y == 0 && x <= 0) continue;
                    __int128 x2 = (__int128)x * x, xy = (__int128)x * y, xz = (__int128)x * z;
                    __int128 A = y2 + 2 * xz + 4 * yz;
                    __int128 B = 2 * xy - 8 * yz - 6 * z2;
                    __int128 C = x2 + 4 * yz + 4 * z2;
                    if (is_sq128(A + B + C) && is_sq128(A - B + C)) {
                        if (gcd_i(gcd_i(x, y), z) != 1) continue;
                        le++;
                        eval_q("ERO_v_cub", 2, A, B, C, x, y, z, 3);
                    }
                }
            }
        }
    } else if (mode == 7) {
        /* Eroshkin u-line cubic field theta^3 - 3*theta^2 - 5*theta - 9 = 0 */
        int L = 160;
        for (int z = 0 + tid; z <= L; z += NTHREADS) {
            __int128 z2 = (__int128)z * z;
            for (int y = -L; y <= L; y++) {
                if (z == 0 && y < 0) continue;
                __int128 y2 = (__int128)y * y, yz = (__int128)y * z;
                for (int x = -L; x <= L; x++) {
                    if (z == 0 && y == 0 && x <= 0) continue;
                    __int128 x2 = (__int128)x * x, xy = (__int128)x * y, xz = (__int128)x * z;
                    __int128 A = y2 + 2 * xz + 6 * yz + 14 * z2;
                    __int128 B = 2 * xy + 10 * yz + 24 * z2;
                    __int128 C = x2 + 18 * yz + 27 * z2;
                    int c = is_sq128(A + B + C) + is_sq128(A - B + C)
                          + is_sq128(9*A + 3*B + C) + is_sq128(9*A - 3*B + C);
                    if (c >= 2) {
                        if (gcd_i(gcd_i(x, y), z) != 1) continue;
                        le++; if (c >= 3) lx++;
                        eval_q("ERO_u_cub", 3, A, B, C, x, y, z, 1 + c);
                    }
                }
            }
        }
    }
    pthread_mutex_lock(&PMUX);
    CNT_EVAL += le;
    CNT_EXTRA += lx;
    pthread_mutex_unlock(&PMUX);
    return NULL;
}

static void run_m(int m, const char *lbl) {
    CNT_EVAL = 0; CNT_EXTRA = 0;
    printf("=== %s ===\n", lbl); fflush(stdout);
    pthread_t th[NTHREADS]; WArg ag[NTHREADS];
    for (int t = 0; t < NTHREADS; t++) { ag[t] = (WArg){t, m}; pthread_create(&th[t], NULL, worker, &ag[t]); }
    for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    printf("  (evaluated %lld twists, %lld higher-split)\n", CNT_EVAL, CNT_EXTRA); fflush(stdout);
}

int main(void) {
    init_all();
    /* Sanity check: Eroshkin baseline Nagao average on w-line for D=1 and D=w^2-8 */
    double sw0 = 0, sw1 = 0;
    for (int i = 0; i < NN; i++) {
        int p = PN[i], t0 = AP_INF[1][0][i], t1 = AP_INF[1][1][i];
        for (int w = 0; w < p; w++) { t0 += AP_F[1][0][i][w]; t1 += AP_F[1][1][i][w]; }
        sw0 += -(double)t0 / p; sw1 += -(double)t1 / p;
    }
    printf("Sanity Eroshkin w-line base (64 primes): Q(w) rk~%.3f, twist(w^2-8) rk~%.3f (expect ~2.0, ~2.0)\n", sw0/NN, sw1/NN);
    run_m(0, "DP1_54  odd-parity x!=y (mod 2) L=220");
    run_m(1, "DP1_M54 odd-parity x!=y (mod 2) L=220");
    run_m(2, "ERO_w   3+-split d=1 (2,-2,3) L=110");
    run_m(3, "ERO_w   3+-split sign-flipped (-2,-2,3) L=110");
    run_m(4, "ERO_w   4-split (2,-2,3,-3) both signs L=340");
    run_m(5, "ERO_w   cubic-field split + >=2 rational poles L=160");
    run_m(6, "ERO_v   cubic-field split + poles (+-1) L=180");
    run_m(7, "ERO_u   cubic-field split + >=2 rational poles L=160");
    printf("=== ALL DONE ===\n");
    return 0;
}
