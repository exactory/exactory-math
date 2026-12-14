/*
 * Systematic Galois-cover scan t = (a*X(u) + b) / (c*X(u) + d) over X_1(5)
 * for non-abelian and cyclic rational maps X: P^1_Q -> P^1_Q:
 *  0: I_3(u)  = (u^3 - 3u + 1) / (u*(u - 1))            [C_3, deg 3]
 *  1: J_6(u)  = (2*u^3 - 3*u^2 - 3*u + 2)^2 / (4*u^2*(u-1)^2)  [S_3 = D_3, deg 6]
 *  2: I_4(u)  = (u^4 - 6*u^2 + 1) / (u*(u^2 - 1))       [C_4, deg 4]
 *  3: J_8(u)  = (u^4 - 6*u^2 + 1)^2 / (u^2*(u^2 - 1)^2) [D_4, deg 8]
 *  4: C_3c(u) = (u^6 + 1) / u^3                         [S_3 twisted, deg 6]
 *  5: C_4c(u) = (u^8 + 1) / u^4                         [D_4 twisted, deg 8]
 *  6: C_6c(u) = (u^12 + 1) / u^6                        [D_6 twisted, deg 12]
 *  7: C_5c(u) = (u^5)                                   [C_5 Kummer, deg 5]
 *  8: S_4(u)  = (u^8 + 14*u^4 + 1)^3 / (108*u^4*(u^4 - 1)^4) [S_4, deg 24]
 *  9: C_3d2(u)= (u^6 + 4) / u^3                         [S_3 d=2, deg 6]
 * 10: C_3d3(u)= (u^6 + 9) / u^3                         [S_3 d=3, deg 6]
 * 11: D_4i(u) = (u^8 + 14*u^4 + 1) / (u^2*(u^4 - 1))    [no, A_4/D_4 deg 8]
 * Also checks quadratic twists y^2 = (c*X + d) on I_3 (deg 6) and I_4 (deg 8),
 * and remembers each X(u) histogram H[i][x] collapses the inner sum to ONLY the image of X mod p!
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <pthread.h>

#define N1 16
#define N2 64
#define MAXP 600
#define NTHREADS 12
#define NFAM 12

static int PN[N2];
static int8_t LEG[N2][MAXP];
static int8_t AP_T[N2][MAXP];
static int INV_T[N2][MAXP];

/* Compressed multiset of X(u) values over u in P^1(F_p): vals[k] with weight wts[k]; w_inf for X(u) = inf */
static int XVAL[NFAM][N2][MAXP];
static uint8_t XWT[NFAM][N2][MAXP];
static int XLEN[NFAM][N2];
static int XWINF[NFAM][N2];

static const char *FNAME[NFAM] = {
    "C3_deg3", "S3_deg6", "C4_deg4", "D4_deg8",
    "D3t1_deg6", "D4t1_deg8", "D6t1_deg12", "C5_deg5",
    "S4_deg24", "D3t2_deg6", "D3t3_deg6", "D4oct_deg8"
};
static const double FTHRESH[NFAM] = {
    2.25, 3.25, 2.55, 3.45,
    3.25, 3.45, 3.55, 2.85,
    4.25, 3.25, 3.25, 3.45
};

static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;
static long long CNT = 0;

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

static inline int mp(int64_t x, int p) {
    int r = (int)(x % p);
    return r < 0 ? r + p : r;
}

/* Returns -1 for infinity */
static int eval_X(int fam, int u, int is_inf, int p, const int *inv) {
    if (is_inf) {
        if (fam == 8) return -1; /* deg 24 > deg 20 */
        return -1; /* all 12 maps have deg(num) > deg(den) */
    }
    int64_t u2 = (int64_t)u * u % p;
    int64_t u3 = u2 * u % p;
    int64_t u4 = u2 * u2 % p;
    int64_t num = 0, den = 1;
    switch (fam) {
        case 0: num = mp(u3 - 3 * u + 1, p); den = mp(u * (u - 1), p); break;
        case 1: {
            int64_t t = mp(2 * u3 - 3 * u2 - 3 * u + 2, p);
            num = t * t % p;
            int64_t d = mp(2 * u * (u - 1), p);
            den = d * d % p;
            break;
        }
        case 2: num = mp(u4 - 6 * u2 + 1, p); den = mp(u * (u2 - 1), p); break;
        case 3: {
            int64_t t = mp(u4 - 6 * u2 + 1, p);
            num = t * t % p;
            int64_t d = mp(u * (u2 - 1), p);
            den = d * d % p;
            break;
        }
        case 4: num = (u3 * u3 + 1) % p; den = u3; break;
        case 5: num = (u4 * u4 + 1) % p; den = u4; break;
        case 6: { int64_t u6 = u3 * u3 % p; num = (u6 * u6 + 1) % p; den = u6; break; }
        case 7: num = u4 * u % p; den = 1; break;
        case 8: {
            int64_t b = mp(u4 * u4 + 14 * u4 + 1, p);
            num = b * b % p * b % p;
            int64_t w = mp(u4 - 1, p);
            int64_t w2 = w * w % p;
            den = 108LL * u4 % p * w2 % p * w2 % p;
            break;
        }
        case 9: num = (u3 * u3 + 4) % p; den = u3; break;
        case 10: num = (u3 * u3 + 9) % p; den = u3; break;
        case 11: num = mp(u4 * u4 + 14 * u4 + 1, p); den = mp(u2 * (u4 - 1), p); break;
    }
    if (den == 0) return -1;
    return (int)(num * inv[den] % p);
}

static void init_all(void) {
    int nc = 0;
    for (int p = 67; nc < N2 && p < MAXP; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PN[nc] = p; LEG[nc][0] = 0; INV_T[nc][0] = 0;
        for (int x = 1; x < p; x++) {
            LEG[nc][x] = (modpow(x, (p - 1) / 2, p) == 1) ? 1 : -1;
            INV_T[nc][x] = modpow(x, p - 2, p);
        }
        AP_T[nc][0] = 1;
        for (int t = 1; t < p; t++) {
            int q = mp((int64_t)t * t - 11 * t - 1, p);
            if (q == 0) { AP_T[nc][t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = mp((int64_t)t * t - 6 * t + 1, p);
            int b42 = mp(2LL * t * (t - 1), p);
            int b6 = (int)((int64_t)t * t % p);
            int s = 0;
            for (int x = 0; x < p; x++) s += LEG[nc][(((4 * x + b2) * x + b42) * x + b6) % p];
            AP_T[nc][t] = (int8_t)(-s);
        }
        for (int f = 0; f < NFAM; f++) {
            uint8_t hist[MAXP] = {0};
            int winf = 0;
            int vi = eval_X(f, 0, 1, p, INV_T[nc]);
            if (vi == -1) winf++; else hist[vi]++;
            for (int u = 0; u < p; u++) {
                int v = eval_X(f, u, 0, p, INV_T[nc]);
                if (v == -1) winf++; else hist[v]++;
            }
            int len = 0;
            for (int x = 0; x < p; x++) {
                if (hist[x]) { XVAL[f][nc][len] = x; XWT[f][nc][len] = hist[x]; len++; }
            }
            XLEN[f][nc] = len;
            XWINF[f][nc] = winf;
        }
        nc++;
    }
}

typedef struct { int a, b, c, d; } Mob;
static Mob *MOBS;
static int NMOB = 0;

static void build_mobs(int H) {
    int cap = 1;
    for (int i = 0; i < 4; i++) cap *= (2 * H + 1);
    MOBS = malloc((size_t)cap * sizeof(Mob));
    for (int a = 0; a <= H; a++) {
        for (int b = -H; b <= H; b++) {
            if (a == 0 && b <= 0) continue;
            for (int c = -H; c <= H; c++) {
                for (int d = -H; d <= H; d++) {
                    int det = a * d - b * c;
                    if (det == 0) continue;
                    if (gcd_i(gcd_i(a, b), gcd_i(c, d)) != 1) continue;
                    /* Break t -> -1/t roughly by |a|+|b| <= |c|+|d| (tie-break) */
                    int s1 = a + abs(b), s2 = abs(c) + abs(d);
                    if (s1 > s2) continue;
                    MOBS[NMOB++] = (Mob){a, b, c, d};
                }
            }
        }
    }
}

typedef struct { int tid, fam; } WArg;
static void *worker(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, f = ag->fam;
    double th = FTHRESH[f];
    long long lc = 0;
    for (int mi = tid; mi < NMOB; mi += NTHREADS) {
        int a = MOBS[mi].a, b = MOBS[mi].b, c = MOBS[mi].c, d = MOBS[mi].d;
        int det = a * d - b * c;
        double s1 = 0.0; int u1 = 0;
        for (int i = 0; i < N1; i++) {
            int p = PN[i];
            if (det % p == 0) continue;
            int am = mp(a, p), bm = mp(b, p), cm = mp(c, p), dm = mp(d, p);
            const int *xv = XVAL[f][i], *inv = INV_T[i];
            const uint8_t *xw = XWT[f][i];
            const int8_t *apt = AP_T[i];
            int len = XLEN[f][i];
            int ap_inf = (cm == 0) ? 1 : apt[(int)((int64_t)am * inv[cm] % p)];
            int tot = XWINF[f][i] * ap_inf;
            for (int k = 0; k < len; k++) {
                int x = xv[k];
                int den = (cm * x + dm) % p;
                int ap = (den == 0) ? 1 : apt[(int)((int64_t)((am * x + bm) % p) * inv[den] % p)];
                tot += xw[k] * ap;
            }
            s1 += -(double)tot / p; u1++;
        }
        lc++;
        if (u1 < 12 || s1 / u1 < th - 0.65) continue;
        for (int i = N1; i < N2; i++) {
            int p = PN[i];
            if (det % p == 0) continue;
            int am = mp(a, p), bm = mp(b, p), cm = mp(c, p), dm = mp(d, p);
            const int *xv = XVAL[f][i], *inv = INV_T[i];
            const uint8_t *xw = XWT[f][i];
            const int8_t *apt = AP_T[i];
            int len = XLEN[f][i];
            int ap_inf = (cm == 0) ? 1 : apt[(int)((int64_t)am * inv[cm] % p)];
            int tot = XWINF[f][i] * ap_inf;
            for (int k = 0; k < len; k++) {
                int x = xv[k];
                int den = (cm * x + dm) % p;
                int ap = (den == 0) ? 1 : apt[(int)((int64_t)((am * x + bm) % p) * inv[den] % p)];
                tot += xw[k] * ap;
            }
            s1 += -(double)tot / p; u1++;
        }
        double rk = s1 / u1;
        if (rk >= th) {
            pthread_mutex_lock(&PMUX);
            printf("[%s] t=(%d*X+%d)/(%d*X+%d) | nag64=%.3f\n", FNAME[f], a, b, c, d, rk);
            fflush(stdout);
            pthread_mutex_unlock(&PMUX);
        }
    }
    pthread_mutex_lock(&PMUX);
    CNT += lc;
    pthread_mutex_unlock(&PMUX);
    return NULL;
}

int main(void) {
    init_all();
    build_mobs(10);
    printf("NMOB = %d (testing across %d Galois families, total %lld curves)\n",
           NMOB, NFAM, (long long)NMOB * NFAM);
    fflush(stdout);
    for (int f = 0; f < NFAM; f++) {
        CNT = 0;
        printf("=== %s (thresh=%.2f) ===\n", FNAME[f], FTHRESH[f]); fflush(stdout);
        pthread_t th[NTHREADS]; WArg ag[NTHREADS];
        for (int t = 0; t < NTHREADS; t++) { ag[t] = (WArg){t, f}; pthread_create(&th[t], NULL, worker, &ag[t]); }
        for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    }
    printf("=== ALL COMPLETE ===\n");
    free(MOBS);
    return 0;
}
