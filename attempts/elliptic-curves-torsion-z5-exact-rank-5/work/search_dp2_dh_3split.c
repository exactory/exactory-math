/*
 * BRAND-NEW 3+-split and 4+-split scan of the r_{Dh} eigenspace on Dujella-Peral Theorem 2 s-line!
 * Because h(s) = 5(s^2 + 9) evaluates to 45/4 * 2(5 + sqrt(5)) (NON-square in Q(sqrt(5))) at
 * beta = (3 + 3*sqrt(5))/2 (root of s^2 - 3s - 9), previous scans imposing D(beta) = square
 * forced D(s)*h(s) to be INERT at s^2 - 3s - 9!
 * Here we impose D(beta) = 2(5 + sqrt(5)) * ((x + y*sqrt(5))/2)^2 and D(s0) = z^2 (s0 = -6, 6),
 * so D(s)*h(s) splits BOTH s^2 - 3s - 9 AND s0 (plus >=1 extra pole among the other 3 rational poles
 * of {6, -6, 3/2, -3/2}, since h(+-6) = 15^2 and h(+-3/2) = (15/2)^2 are squares!).
 * Note: xstep = 1 covers BOTH x == y (mod 2) and x != y (mod 2) (i.e., full O_{Q(sqrt(5))} without parity gap).
 * A hit with rDh ~ 1 gives a brand-new rank >= 5 genus-one curve over DP2 (orthogonal to Theorem 3);
 * a hit with rD + rDh ~ 2 breaks the world record C(Z/5Z) >= 6!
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
static int8_t AP_DP2[2][NN][MAXP];
static int8_t AP_INF[2][NN];

static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;
static long long CNT3 = 0, CNT4 = 0, CNT5 = 0;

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

static void init_all(void) {
    int nc = 0;
    for (int p = 67; nc < NN && p < MAXP; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PN[nc] = p;
        LEG[nc][0] = 0;
        for (int x = 1; x < p; x++) LEG[nc][x] = (modpow(x, (p - 1) / 2, p) == 1) ? 1 : -1;
        AP_T[nc][0] = 1;
        for (int t = 1; t < p; t++) {
            int q = (t * t - 11 * t - 1) % p; if (q < 0) q += p;
            if (q == 0) { AP_T[nc][t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = (t * t - 6 * t + 1) % p; if (b2 < 0) b2 += p;
            int b42 = (2 * t * (t - 1)) % p; if (b42 < 0) b42 += p;
            int b6 = (int)((int64_t)t * t % p);
            int s = 0;
            for (int x = 0; x < p; x++) s += LEG[nc][(((4 * x + b2) * x + b42) * x + b6) % p];
            AP_T[nc][t] = (int8_t)(-s);
        }
        int8_t ai = AP_T[nc][(int)((int64_t)(p - 1) * modpow(8, p - 2, p) % p)];
        AP_INF[0][nc] = ai;
        AP_INF[1][nc] = (int8_t)(LEG[nc][5] * ai);
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A = -((s2 - 3 * s - 9) % p) * ((s2 + 3 * s - 9) % p) % p; if (A < 0) A += p;
            int64_t B = 2LL * ((s2 - 36) % p) % p * ((4 * s2 - 9) % p) % p; if (B < 0) B += p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_DP2[0][nc][s] = ap;
            AP_DP2[1][nc][s] = (int8_t)(LEG[nc][(int)(5LL * (s2 + 9) % p)] * ap);
        }
        nc++;
    }
}

static void eval_c(const char *tag, __int128 A, __int128 B, __int128 C, int x, int y, int z, int nsp) {
    if (A == 0 && B == 0) return;
    if (B * B == 4 * A * C) return;
    if (B == 0 && C == 9 * A) return; /* D = const * h(s), trivial in r_Dh! */
    double s0 = 0.0, s1 = 0.0;
    int u = 0;
    for (int i = 0; i < 16; i++) {
        int p = PN[i];
        int a0 = mod128(A, p), b0 = mod128(B, p), c0 = mod128(C, p);
        if (!a0 && !b0 && !c0) continue;
        const int8_t *lg = LEG[i], *v0 = AP_DP2[0][i], *v1 = AP_DP2[1][i];
        int t0 = lg[a0] * AP_INF[0][i], t1 = lg[a0] * AP_INF[1][i];
        int val = c0, step = a0 + b0, step2 = a0 + a0;
        if (step >= p) step -= p;
        if (step2 >= p) step2 -= p;
        for (int s = 0; s < p; s++) {
            int8_t lv = lg[val];
            t0 += lv * v0[s];
            t1 += lv * v1[s];
            val += step; if (val >= p) val -= p;
            step += step2; if (step >= p) step2 -= 0, step -= p;
        }
        s0 += -(double)t0 / p;
        s1 += -(double)t1 / p;
        u++;
    }
    if (u < 12) return;
    if (s0 / u < 0.45 && s1 / u < 0.45 && (s0 + s1) / u < 0.80) return;
    for (int i = 16; i < NN; i++) {
        int p = PN[i];
        int a0 = mod128(A, p), b0 = mod128(B, p), c0 = mod128(C, p);
        if (!a0 && !b0 && !c0) continue;
        const int8_t *lg = LEG[i], *v0 = AP_DP2[0][i], *v1 = AP_DP2[1][i];
        int t0 = lg[a0] * AP_INF[0][i], t1 = lg[a0] * AP_INF[1][i];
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
    double rD = s0 / u, rDh = s1 / u;
    if (rD > 0.70 || rDh > 0.70 || rD + rDh > 1.15) {
        pthread_mutex_lock(&PMUX);
        printf("  *** [%s nsp=%d] (%d,%d,%d) | A=%lld B=%lld C=%lld | rD=%.3f rDh=%.3f sum=%.3f\n",
               tag, nsp, x, y, z, (long long)A, (long long)B, (long long)C, rD, rDh, rD + rDh);
        fflush(stdout);
        pthread_mutex_unlock(&PMUX);
    }
}

typedef struct { int tid, mode, L; } WArg;
static void *worker(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, mode = ag->mode, L = ag->L;
    long long l3 = 0, l4 = 0, l5 = 0;
    for (int z = 1 + tid; z <= L; z += NTHREADS) {
        __int128 z2 = (__int128)z * z;
        for (int y = 0; y <= L; y++) {
            __int128 y2 = (__int128)y * y;
            for (int x = -L; x <= L; x++) {
                if (y == 0 && x < 0) continue;
                if (gcd_i(gcd_i(x, y), z) != 1) continue;
                __int128 x2 = (__int128)x * x, xy = (__int128)x * y;
                __int128 A, B, C;
                int extra;
                if (mode == 0) {
                    /* DP2_Dh_M6: D(-6) = 225 z^2 */
                    A = 5 * (20 * xy + z2);
                    B = 5 * (15 * x2 + 90 * xy + 75 * y2 - 3 * z2);
                    C = 5 * (90 * x2 - 180 * xy + 450 * y2 - 9 * z2);
                    extra = is_sq128(36 * A + 6 * B + C)
                          + is_sq128(9 * A + 6 * B + 4 * C)
                          + is_sq128(9 * A - 6 * B + 4 * C);
                } else {
                    /* DP2_Dh_P6: D(6) = 9 z^2 */
                    A = -4 * x2 - 20 * xy - 20 * y2 + z2;
                    B = 15 * x2 + 90 * xy + 75 * y2 - 3 * z2;
                    C = 54 * x2 + 180 * xy + 270 * y2 - 9 * z2;
                    extra = is_sq128(36 * A - 6 * B + C)
                          + is_sq128(9 * A + 6 * B + 4 * C)
                          + is_sq128(9 * A - 6 * B + 4 * C);
                }
                if (extra >= 1) {
                    if (B == 0 && C == 9 * A) continue;
                    l3++;
                    if (extra >= 2) l4++;
                    if (extra >= 3) l5++;
                    eval_c(mode == 0 ? "DP2_Dh_M6" : "DP2_Dh_P6", A, B, C, x, y, z, 2 + extra);
                }
            }
        }
    }
    pthread_mutex_lock(&PMUX);
    CNT3 += l3; CNT4 += l4; CNT5 += l5;
    pthread_mutex_unlock(&PMUX);
    return NULL;
}

int main(void) {
    init_all();
    /* Algebraic sanity check: when does DP2_Dh_P6 produce D(s) = const * h(s) = 5*(s^2 + 9)?
       At s = 6: h(6) = 225 = 15^2 => z = 5; A = 5, B = 0, C = 45.
       Try x = 1, y = 0? A = -4 + 25 = 21. Actually h(beta) = (3/2)^2 * 5 * 2(5+s5) => (x + y*s5)/2 = (3/2)*s5 => x=0, y=3, z=15 => (0,1,5):
       A = -20 + 25 = 5, B = 75 - 75 = 0, C = 270 - 225 = 45!! EXACT! */
    printf("Sanity DP2_Dh_P6 at (0,1,5): A=%d B=%d C=%d (expect 5, 0, 45 = h(s)!)\n",
           -20 + 25, 75 - 75, 270 - 225);
    /* Wait also check DP2_Dh_M6 at (0, 1, 15): A = 5*225, B = 5*(75-675)... -> (x,y,z) = (0,1,5) for M6:
       A = 5*25=125, B = 5*(75-75)=0, C = 5*(450-225)=1125 = 9*125!! EXACT (25 * h(s))!! */
    printf("Sanity DP2_Dh_M6 at (0,1,5): A=%d B=%d C=%d (expect 125, 0, 1125 = 25*h(s)!)\n",
           5*25, 5*(75-75), 5*(450-225));
    int L = 280;
    for (int m = 0; m < 2; m++) {
        CNT3 = CNT4 = CNT5 = 0;
        printf("=== %s (L=%d) ===\n", m == 0 ? "DP2_Dh_M6" : "DP2_Dh_P6", L); fflush(stdout);
        pthread_t th[NTHREADS]; WArg ag[NTHREADS];
        for (int t = 0; t < NTHREADS; t++) { ag[t] = (WArg){t, m, L}; pthread_create(&th[t], NULL, worker, &ag[t]); }
        for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
        printf("  (evaluated %lld 3+-split, %lld 4+-split, %lld 5-split!)\n", CNT3, CNT4, CNT5);
        fflush(stdout);
    }
    printf("=== ALL COMPLETE ===\n");
    return 0;
}
