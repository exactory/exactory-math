/*
 * Generalized Eroshkin (2020) degree-12 Klein-four search over X_1(5) for G(Z/5Z) >= 4 and >= 5.
 * For z = T^2 + s/T^2 (s = r^2), Q(T) = Q(z)(sqrt(z + 2r), sqrt(z - 2r)).
 * Every cubic f(T) = a T^3 + b T^2 + c T + d has 4-conjugate product A_z(z) of degree 3 in z
 * splitting into two cubics over all three quadratic subfields of Q(T)/Q(z).
 * Also checks A_z(z) = (z - z0) * A_2(z) where A_2(z) is the norm of a quadratic a T^2 + b T + c.
 * Sanity check recovers Eroshkin (2020) at r=2, (a,b,c,d)=(1,2,0,-4), B_z = z(z-5), m=12.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <pthread.h>

#define N1 16
#define N2 64
#define MAXP 600
#define NTHREADS 12

static int PN[N2];
static int8_t LEG[N2][MAXP];
static int8_t AP_T[N2][MAXP];
/* For each r in {1, 2}, precompute the orbit list of z = T^2 + r^2/T^2 mod p (with multiplicity 1 per T in F_p^*) */
static int Z_ORB[3][N2][MAXP];
static int Z_LEN[3][N2];
static int INV_TABLE[N2][MAXP];

static int MVALS[260];
static int NM = 0;
static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;
static long long TOTAL_TESTED = 0;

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

static inline int mod128(__int128 x, int p) {
    int r = (int)(x % p);
    return r < 0 ? r + p : r;
}

static void init_tables(void) {
    int nc = 0;
    for (int p = 67; nc < N2 && p < MAXP; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PN[nc] = p;
        LEG[nc][0] = 0;
        INV_TABLE[nc][0] = 0;
        for (int x = 1; x < p; x++) {
            LEG[nc][x] = (modpow(x, (p - 1) / 2, p) == 1) ? 1 : -1;
            INV_TABLE[nc][x] = modpow(x, p - 2, p);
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
        for (int r = 1; r <= 2; r++) {
            int s = r * r;
            int cnt = 0;
            for (int T = 1; T < p; T++) {
                int T2 = (int)((int64_t)T * T % p);
                int z = (T2 + s * INV_TABLE[nc][T2]) % p;
                Z_ORB[r][nc][cnt++] = z;
            }
            Z_LEN[r][nc] = cnt;
        }
        nc++;
    }
    /* Scaling factors m in t(z) = A_z(z) / (m * B_z(z)), including smooth multiples up to 432 */
    for (int m = 1; m <= 60; m++) { MVALS[NM++] = m; MVALS[NM++] = -m; }
    int extra[] = {64, 72, 75, 80, 81, 84, 90, 96, 100, 108, 120, 125, 128, 135, 144,
                   150, 160, 162, 168, 180, 192, 200, 216, 225, 240, 250, 256, 270, 288,
                   300, 320, 324, 360, 384, 400, 432, 480, 540, 576, 600, 720};
    for (size_t i = 0; i < sizeof(extra) / sizeof(extra[0]); i++) {
        MVALS[NM++] = extra[i];
        MVALS[NM++] = -extra[i];
    }
}

/* Reduce A_z (deg <= 3) primitive; test all m in MVALS for B_z(z) = b3 z^3 + b2 z^2 + b1 z + b0 */
static void test_family(const char *tag, int r, __int128 a3, __int128 a2, __int128 a1, __int128 a0,
                        int64_t b3, int64_t b2, int64_t b1, int64_t b0,
                        int pa, int pb, int pc, int pd, double thresh, long long *loc_cnt) {
    /* Make A_z primitive with respect to small primes 2,3,5,7,11,13 */
    if (a3 == 0 && a2 == 0) return;
    static const int sp[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31};
    for (int k = 0; k < 11; k++) {
        int q = sp[k];
        while (a3 % q == 0 && a2 % q == 0 && a1 % q == 0 && a0 % q == 0) {
            a3 /= q; a2 /= q; a1 /= q; a0 /= q;
        }
    }
    /* Compute base ratio R[i][idx] = A_z(z) / B_z(z) mod p_i (or -1 if pole/const) for first N1 primes */
    int R1[N1][200];
    int A_inf_zero = (a3 == 0), B_inf_zero = (b3 == 0);
    int r_inf[N1];
    for (int i = 0; i < N1; i++) {
        int p = PN[i];
        int c3 = mod128(a3, p), c2 = mod128(a2, p), c1 = mod128(a1, p), c0 = mod128(a0, p);
        int d3 = mp(b3, p), d2 = mp(b2, p), d1 = mp(b1, p), d0 = mp(b0, p);
        int zl = Z_LEN[r][i];
        const int *zo = Z_ORB[r][i];
        const int *inv = INV_TABLE[i];
        int first = -2, varies = 0;
        for (int j = 0; j < zl; j++) {
            int z = zo[j];
            int num = (((c3 * z + c2) % p * z + c1) % p * z + c0) % p;
            int den = (((d3 * z + d2) % p * z + d1) % p * z + d0) % p;
            int val = (den == 0) ? -1 : (int)((int64_t)num * inv[den] % p);
            R1[i][j] = val;
            if (val != -1) {
                if (first == -2) first = val;
                else if (val != first) varies = 1;
            }
        }
        if (!varies) return; /* degenerate constant map */
        r_inf[i] = (A_inf_zero && !B_inf_zero) ? 0 : ((!A_inf_zero && B_inf_zero) ? -1 :
                   (d3 == 0 ? -1 : (int)((int64_t)c3 * inv[d3] % p)));
    }
    int8_t seen_inv[N1][MAXP];
    (void)seen_inv;
    for (int mi = 0; mi < NM; mi++) {
        int m = MVALS[mi];
        double sum1 = 0.0;
        int used = 0;
        for (int i = 0; i < N1; i++) {
            int p = PN[i];
            int mm = mp(m, p);
            if (mm == 0) continue;
            int minv = INV_TABLE[i][mm];
            const int8_t *apt = AP_T[i];
            const int *rv = R1[i];
            int zl = Z_LEN[r][i];
            /* T = 0 and T = inf map to z = inf */
            int ap_inf = (r_inf[i] == -1) ? 1 : apt[(int)((int64_t)r_inf[i] * minv % p)];
            int tot = 2 * ap_inf;
            for (int j = 0; j < zl; j++) {
                int v = rv[j];
                tot += (v == -1) ? 1 : apt[(int)((int64_t)v * minv % p)];
            }
            sum1 += -(double)tot / p;
            used++;
        }
        (*loc_cnt)++;
        if (used < 12 || sum1 / used < 2.65) continue;
        /* Full N2 = 64 prime check with eigenspace breakdown */
        double e[4] = {0, 0, 0, 0};
        int u2 = 0;
        for (int i = 0; i < N2; i++) {
            int p = PN[i];
            int mm = mp(m, p);
            if (mm == 0) continue;
            int minv = INV_TABLE[i][mm];
            int c3 = mod128(a3, p), c2 = mod128(a2, p), c1 = mod128(a1, p), c0 = mod128(a0, p);
            int d3 = mp(b3, p), d2 = mp(b2, p), d1 = mp(b1, p), d0 = mp(b0, p);
            const int8_t *apt = AP_T[i], *lg = LEG[i];
            const int *inv = INV_TABLE[i];
            int ap_inf = (d3 == 0) ? (c3 == 0 ? 1 : 1) : apt[(int)((int64_t)c3 * inv[d3] % p * minv % p)];
            int s0 = ap_inf, s1 = 0, s2 = 0, s3 = ap_inf;
            int twr = (2 * r) % p;
            for (int z = 0; z < p; z++) {
                int num = (((c3 * z + c2) % p * z + c1) % p * z + c0) % p;
                int den = (((d3 * z + d2) % p * z + d1) % p * z + d0) % p;
                int ap = (den == 0) ? 1 : apt[(int)((int64_t)num * inv[den] % p * minv % p)];
                int zp = z + twr; if (zp >= p) zp -= p;
                int zm = z - twr; if (zm < 0) zm += p;
                int lp = lg[zp], lm = lg[zm];
                s0 += ap;
                s1 += ap * lp;
                s2 += ap * lm;
                s3 += ap * lp * lm;
            }
            e[0] += -(double)s0 / p;
            e[1] += -(double)s1 / p;
            e[2] += -(double)s2 / p;
            e[3] += -(double)s3 / p;
            u2++;
        }
        double tot = (e[0] + e[1] + e[2] + e[3]) / u2;
        if (tot >= thresh) {
            pthread_mutex_lock(&PMUX);
            printf("[%s r=%d] (%d,%d,%d,%d) m=%d | A=[%lld,%lld,%lld,%lld] | e=(%.2f,%.2f,%.2f,%.2f) TOT=%.3f\n",
                   tag, r, pa, pb, pc, pd, m,
                   (long long)a3, (long long)a2, (long long)a1, (long long)a0,
                   e[0]/u2, e[1]/u2, e[2]/u2, e[3]/u2, tot);
            fflush(stdout);
            pthread_mutex_unlock(&PMUX);
        }
    }
}

typedef struct {
    int tid;
    const char *tag;
    int r, kind;
    int64_t b3, b2, b1, b0;
    int64_t z0n, z0d;
    int Amax, Bmax;
} Job;

static void *worker(void *vp) {
    Job *jb = (Job *)vp;
    int r = jb->r, s = r * r;
    long long lc = 0;
    if (jb->kind == 0) {
        /* Cubic f(T) = a T^3 + b T^2 + c T + d */
        int Am = jb->Amax, Bm = jb->Bmax;
        for (int a = 1; a <= Am; a++) {
            for (int b = jb->tid; b <= Bm; b += NTHREADS) {
                for (int c = -Bm; c <= Bm; c++) {
                    for (int d = -Bm; d <= Bm; d++) {
                        if (d == 0) continue;
                        if (b == 0 && c < 0) continue;
                        if (b == 0 && c == 0 && d < 0) continue;
                        if (gcd_i(gcd_i(a, b), gcd_i(c, d)) != 1) continue;
                        __int128 p3 = -(__int128)a * a;
                        __int128 p2 = (__int128)b * b - 2 * (__int128)a * c;
                        __int128 p1 = 2 * (__int128)b * d - (__int128)c * c;
                        __int128 p0 = (__int128)d * d;
                        __int128 k3 = p3 * p0;
                        __int128 k2 = p3 * p1 * s + p2 * p0;
                        __int128 k1 = p3 * p2 * s * s + p2 * p1 * s + p1 * p0;
                        __int128 k0 = p3 * p3 * s * s * s + p2 * p2 * s * s + p1 * p1 * s + p0 * p0;
                        __int128 a3 = k3;
                        __int128 a2 = k2;
                        __int128 a1 = k1 - 3 * s * k3;
                        __int128 a0 = k0 - 2 * s * k2;
                        test_family(jb->tag, r, a3, a2, a1, a0, jb->b3, jb->b2, jb->b1, jb->b0,
                                    a, b, c, d, 3.45, &lc);
                    }
                }
            }
        }
    } else if (jb->kind == 1) {
        /* A_z(z) = (z0d*z - z0n) * A_2(z), A_2 = norm of quadratic a T^2 + b T + c */
        int Bm = jb->Bmax;
        for (int a = 1 + jb->tid; a <= Bm; a += NTHREADS) {
            for (int b = 0; b <= Bm; b++) {
                for (int c = -Bm; c <= Bm; c++) {
                    if (c == 0) continue;
                    if (gcd_i(gcd_i(a, b), c) != 1) continue;
                    /* f(T) f(-T) = (a u + c)^2 - b^2 u = a^2 u^2 + (2ac - b^2) u + c^2 */
                    __int128 q2 = (__int128)a * a;
                    __int128 q1 = 2 * (__int128)a * c - (__int128)b * b;
                    __int128 q0 = (__int128)c * c;
                    /* q(u) q(s/u) = q2*q0*(z^2 - 2s) + (q2*q1*s + q1*q0)*z + (q2^2*s^2 + q1^2*s + q0^2) */
                    __int128 u2 = q2 * q0;
                    __int128 u1 = q1 * (q2 * s + q0);
                    __int128 u0 = q2 * q2 * s * s + q1 * q1 * s + q0 * q0 - 2 * s * u2;
                    __int128 zd = jb->z0d, zn = jb->z0n;
                    __int128 a3 = zd * u2;
                    __int128 a2 = zd * u1 - zn * u2;
                    __int128 a1 = zd * u0 - zn * u1;
                    __int128 a0 = -zn * u0;
                    test_family(jb->tag, r, a3, a2, a1, a0, jb->b3, jb->b2, jb->b1, jb->b0,
                                a, b, c, 0, 3.45, &lc);
                }
            }
        }
    }
    pthread_mutex_lock(&PMUX);
    TOTAL_TESTED += lc;
    pthread_mutex_unlock(&PMUX);
    return NULL;
}

static void run_job(const char *tag, int r, int kind, int64_t b3, int64_t b2, int64_t b1, int64_t b0,
                    int64_t z0n, int64_t z0d, int Am, int Bm) {
    TOTAL_TESTED = 0;
    printf("=== %s ===\n", tag); fflush(stdout);
    pthread_t th[NTHREADS];
    Job jb[NTHREADS];
    for (int t = 0; t < NTHREADS; t++) {
        jb[t] = (Job){t, tag, r, kind, b3, b2, b1, b0, z0n, z0d, Am, Bm};
        pthread_create(&th[t], NULL, worker, &jb[t]);
    }
    for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    printf("  (tested %lld (A_z, m) pairs)\n", TOTAL_TESTED); fflush(stdout);
}

int main(void) {
    init_tables();
    long long dummy = 0;
    printf("Sanity Eroshkin (2020):\n");
    test_family("SANITY", 2, -1, 8, -24, 36, 0, 1, -5, 0, 1, 2, 0, -4, 3.0, &dummy);

    /* Cubic A_z scans */
    run_job("r2_B=z(z-5)",       2, 0, 0, 1, -5, 0,       0, 1, 3, 6);
    run_job("r2_B=(z-5)(9z-85)", 2, 0, 0, 9, -130, 425,   0, 1, 3, 5);
    run_job("r2_B=z(z-5)(9z-85)",2, 0, 9, -130, 425, 0,   0, 1, 3, 5);
    run_job("r1_B=(4z-17)(9z-82)",1,0, 0, 36, -481, 1394, 0, 1, 3, 5);

    /* Split (z - z0) * A_2(z) scans (up to 4-5 split places in EVERY eigenspace!) */
    run_job("r2_lin0_B=(z-5)(9z-85)",   2, 1, 0, 9, -130, 425,    0, 1, 0, 14);
    run_job("r2_lin5_B=z(9z-85)",       2, 1, 0, 9, -85, 0,       5, 1, 0, 14);
    run_job("r2_lin85_B=z(z-5)",        2, 1, 0, 1, -5, 0,       85, 9, 0, 14);
    run_job("r2_lin65_B=z(z-5)",        2, 1, 0, 1, -5, 0,       65, 4, 0, 14);
    run_job("r2_lin145_B=z(z-5)",       2, 1, 0, 1, -5, 0,      145, 36, 0, 14);
    run_job("r2_lin5_B=z(9z-85)(4z-65)",2, 1, 36, -925, 5525, 0,  5, 1, 0, 14);
    run_job("r1_lin17_B=(9z-82)(16z-257)",1,1, 0, 144, -3625, 21074, 17, 4, 0, 14);
    run_job("r1_lin17_B=z(9z-82)",      1, 1, 0, 9, -82, 0,      17, 4, 0, 14);
    printf("=== COMPLETE ===\n");
    return 0;
}
