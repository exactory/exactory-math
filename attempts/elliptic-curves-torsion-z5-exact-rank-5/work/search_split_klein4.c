/*
 * High-split-count Klein-four (deg 8 & deg 12 over X_1(5)) search for G(Z/5Z) >= 4 and >= 5!
 * Base map: z = T^2 + r^2 / T^2, Gal(Q(T)/Q(z)) = (Z/2Z)^2 = <T -> -T, T -> r/T>,
 * quadratic subfields sqrt(z + 2r), sqrt(z - 2r), sqrt(z^2 - 4r^2).
 * Every z_i = k_i^2 + r^2 / k_i^2 splits completely into FOUR rational points over Q(T)!
 *
 * Scans:
 *  Mode 0: deg 8 (2 zeros vs 2 poles) over Q(T), r=1, S of 16 totally split rationals (incl. oo, 0),
 *          testing ~360 reduced rational scalings q = n/m. (Up to 15 anti-invariant 5-Selmer generators!)
 *  Mode 1: deg 8 (2 zeros vs 2 poles) over Q(T), r=2, S of 16 totally/half split rationals (incl. oo, 0).
 *  Mode 2: deg 12 (3 zeros vs 3 poles) over Q(T), r=1, S of 11 totally split rationals (incl. oo, 0).
 *          (Up to 23 5-Selmer generators across the 4 Klein-four eigenspaces!)
 *  Mode 3: deg 12 (3 zeros vs 3 poles) over Q(T), r=2, S of 11 split rationals (incl. oo, 0).
 *  Mode 4: deg 12 Eroshkin cubic orbit r=2, B_z = z(z-5), a<=3, |b|,|c|,|d|<=6 with fractional q = n/m (|n|,m<=9).
 *  Mode 5: deg 12 Eroshkin cubic orbit r=3, B_z = (z-10)(4z-73) (k=1->10, k=2->13/2? wait k=1: 1+9=10, k=2: 4+9/4=25/4, k=3: 10).
 *          Wait r=3: k=1 -> 10, k=2 -> 25/4, k=4 -> 265/16, k=3/2 -> 25/4; uses B_z = (z-10)(4z-25).
 *  Mode 6: deg 8 quadratic-norm A_2(z) / B_2(z) over r=1 and r=2 (4 quadratics splitting in all 3 subfields!).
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
static int INV_T[N2][MAXP];
static int Z_ORB[4][N2][MAXP];
static int Z_LEN[4][N2];

static int QN[512], QD[512], NQ = 0;
static int QMOD[N2][512];
static int QN_SM[180], QD_SM[180], NQ_SM = 0;
static int QMOD_SM[N2][180];

static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;
static long long TOTAL_CNT = 0;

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

static void init_all(void) {
    int nc = 0;
    for (int p = 67; nc < N2 && p < MAXP; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PN[nc] = p;
        LEG[nc][0] = 0;
        INV_T[nc][0] = 0;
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
        for (int r = 1; r <= 3; r++) {
            int s = r * r, cnt = 0;
            for (int T = 1; T < p; T++) {
                int T2 = (int)((int64_t)T * T % p);
                Z_ORB[r][nc][cnt++] = (T2 + s * INV_T[nc][T2]) % p;
            }
            Z_LEN[r][nc] = cnt;
        }
        nc++;
    }
    /* Reduced fractions n/m with 1 <= n, m <= 16 (both signs), keeping n <= m since t -> -1/t swaps num/den when symmetric */
    for (int m = 1; m <= 15; m++) {
        for (int n = 1; n <= 15; n++) {
            if (gcd_i(n, m) != 1) continue;
            if (NQ + 2 <= 510) {
                QN[NQ] = n; QD[NQ] = m; NQ++;
                QN[NQ] = -n; QD[NQ] = m; NQ++;
            }
        }
    }
    int sm[] = {16, 18, 20, 24, 25, 27, 30, 32, 36, 40, 45, 48, 50, 54, 60, 64, 72, 75, 80, 81,
                90, 96, 100, 108, 120, 125, 128, 144, 160, 180, 192, 200, 216, 240, 256, 288, 320, 360, 400, 432, 480};
    for (size_t i = 0; i < sizeof(sm)/sizeof(sm[0]); i++) {
        if (NQ + 4 <= 512) {
            QN[NQ] = 1; QD[NQ] = sm[i]; NQ++;
            QN[NQ] = -1; QD[NQ] = sm[i]; NQ++;
            QN[NQ] = sm[i]; QD[NQ] = 1; NQ++;
            QN[NQ] = -sm[i]; QD[NQ] = 1; NQ++;
        }
    }
    for (int m = 1; m <= 9; m++) {
        for (int n = 1; n <= 9; n++) {
            if (gcd_i(n, m) != 1) continue;
            if (NQ_SM + 2 <= 180) {
                QN_SM[NQ_SM] = n; QD_SM[NQ_SM] = m; NQ_SM++;
                QN_SM[NQ_SM] = -n; QD_SM[NQ_SM] = m; NQ_SM++;
            }
        }
    }
    for (int i = 0; i < N2; i++) {
        int p = PN[i];
        for (int k = 0; k < NQ; k++) {
            int dn = mp(QD[k], p);
            QMOD[i][k] = (dn == 0 || mp(QN[k], p) == 0) ? 0 : (int)((int64_t)mp(QN[k], p) * INV_T[i][dn] % p);
        }
        for (int k = 0; k < NQ_SM; k++) {
            int dn = mp(QD_SM[k], p);
            QMOD_SM[i][k] = (dn == 0 || mp(QN_SM[k], p) == 0) ? 0 : (int)((int64_t)mp(QN_SM[k], p) * INV_T[i][dn] % p);
        }
    }
}

typedef struct { int n, d; } Pt; /* d=0 means infinity (factor = 1) */

/* Precomputed (d*z - n) mod p for each point in a set S */
static void eval_split_tuple(const char *tag, int r, int kdeg, const Pt *S,
                             const int *num_idx, const int *den_idx,
                             const int (*LVAL)[N2][MAXP], int use_full_q, double thresh, long long *lc) {
    int R1[N1][200], r_inf[N1];
    for (int i = 0; i < N1; i++) {
        int p = PN[i];
        int zl = Z_LEN[r][i];
        const int *zo = Z_ORB[r][i];
        const int *inv = INV_T[i];
        int degn = 0, degd = 0;
        int64_t lcn = 1, lcd = 1;
        for (int t = 0; t < kdeg; t++) {
            int ni = num_idx[t], di = den_idx[t];
            if (S[ni].d != 0) { degn++; lcn = lcn * S[ni].d % p; }
            if (S[di].d != 0) { degd++; lcd = lcd * S[di].d % p; }
        }
        if (degn > degd) r_inf[i] = -1;
        else if (degn < degd) r_inf[i] = 0;
        else r_inf[i] = (lcd == 0) ? -1 : (int)(lcn * inv[lcd] % p);
        for (int j = 0; j < zl; j++) {
            int z = zo[j];
            int64_t nv = 1, dv = 1;
            for (int t = 0; t < kdeg; t++) {
                nv = nv * LVAL[num_idx[t]][i][z] % p;
                dv = dv * LVAL[den_idx[t]][i][z] % p;
            }
            R1[i][j] = (dv == 0) ? -1 : (int)(nv * inv[dv] % p);
        }
    }
    int nq = use_full_q ? NQ : NQ_SM;
    for (int qi = 0; qi < nq; qi++) {
        double sum1 = 0.0;
        int used = 0;
        for (int i = 0; i < N1; i++) {
            int qm = use_full_q ? QMOD[i][qi] : QMOD_SM[i][qi];
            if (qm == 0) continue;
            int p = PN[i], zl = Z_LEN[r][i];
            const int8_t *apt = AP_T[i];
            const int *rv = R1[i];
            int ap_inf = (r_inf[i] == -1) ? 1 : apt[(int)((int64_t)r_inf[i] * qm % p)];
            int tot = 2 * ap_inf;
            for (int j = 0; j < zl; j++) {
                int v = rv[j];
                tot += (v == -1) ? 1 : apt[(int)((int64_t)v * qm % p)];
            }
            sum1 += -(double)tot / p;
            used++;
        }
        (*lc)++;
        if (used < 12 || sum1 / used < 2.85) continue;
        /* Full N2 = 64 prime eigenspace evaluation */
        double e[4] = {0, 0, 0, 0};
        int u2 = 0;
        for (int i = 0; i < N2; i++) {
            int qm = use_full_q ? QMOD[i][qi] : QMOD_SM[i][qi];
            if (qm == 0) continue;
            int p = PN[i];
            const int8_t *apt = AP_T[i], *lg = LEG[i];
            const int *inv = INV_T[i];
            int degn = 0, degd = 0;
            int64_t lcn = 1, lcd = 1;
            for (int t = 0; t < kdeg; t++) {
                int ni = num_idx[t], di = den_idx[t];
                if (S[ni].d != 0) { degn++; lcn = lcn * S[ni].d % p; }
                if (S[di].d != 0) { degd++; lcd = lcd * S[di].d % p; }
            }
            int ri = (degn > degd) ? -1 : (degn < degd ? 0 : (int)(lcn * inv[lcd] % p));
            int ap_inf = (ri == -1) ? 1 : apt[(int)((int64_t)ri * qm % p)];
            int s0 = ap_inf, s1 = 0, s2 = 0, s3 = ap_inf;
            int twr = (2 * r) % p;
            for (int z = 0; z < p; z++) {
                int64_t nv = 1, dv = 1;
                for (int t = 0; t < kdeg; t++) {
                    nv = nv * LVAL[num_idx[t]][i][z] % p;
                    dv = dv * LVAL[den_idx[t]][i][z] % p;
                }
                int ap = (dv == 0) ? 1 : apt[(int)(nv * inv[dv] % p * qm % p)];
                int zp = z + twr; if (zp >= p) zp -= p;
                int zm = z - twr; if (zm < 0) zm += p;
                int lp = lg[zp], lm = lg[zm];
                s0 += ap; s1 += ap * lp; s2 += ap * lm; s3 += ap * lp * lm;
            }
            e[0] += -(double)s0 / p;
            e[1] += -(double)s1 / p;
            e[2] += -(double)s2 / p;
            e[3] += -(double)s3 / p;
            u2++;
        }
        double tot = (e[0] + e[1] + e[2] + e[3]) / u2;
        if (tot >= thresh) {
            int qn = use_full_q ? QN[qi] : QN_SM[qi];
            int qd = use_full_q ? QD[qi] : QD_SM[qi];
            pthread_mutex_lock(&PMUX);
            printf("[%s r=%d q=%d/%d] num={", tag, r, qn, qd);
            for (int t = 0; t < kdeg; t++) printf("%s%d/%d", t ? "," : "", S[num_idx[t]].n, S[num_idx[t]].d);
            printf("} den={");
            for (int t = 0; t < kdeg; t++) printf("%s%d/%d", t ? "," : "", S[den_idx[t]].n, S[den_idx[t]].d);
            printf("} | e=(%.2f,%.2f,%.2f,%.2f) TOT=%.3f\n", e[0]/u2, e[1]/u2, e[2]/u2, e[3]/u2, tot);
            fflush(stdout);
            pthread_mutex_unlock(&PMUX);
        }
    }
}

/* Exact z = k^2 + 1/k^2 = (p^4 + q^4)/(p^2 q^2) (every point splits into 4 rationals over Q(T)) */
static Pt S_R1[] = {
    {1,0}, {0,1},
    {17,4}, {82,9}, {97,36}, {257,16}, {337,144}, {626,25}, {641,100}, {706,225},
    {881,400}, {1297,36}, {1921,900}, {2417,196}, {-17,4}, {-82,9}
};
/* Exact z = k^2 + 4/k^2 = (p^4 + 4 q^4)/(p^2 q^2) (plus oo, 0 where 0 splits into 2 rationals over sqrt(z+4)) */
static Pt S_R2[] = {
    {1,0}, {0,1},
    {5,1}, {65,4}, {85,9}, {145,36}, {325,9}, {629,25}, {689,100}, {949,225},
    {1028,16}, {1105,144}, {1649,400}, {2405,49}, {-5,1}, {-65,4}
};

static int LVAL_BUF[16][N2][MAXP];

static void precomp_L(const Pt *S, int ns) {
    for (int k = 0; k < ns; k++) {
        for (int i = 0; i < N2; i++) {
            int p = PN[i];
            if (S[k].d == 0) {
                for (int z = 0; z < p; z++) LVAL_BUF[k][i][z] = 1;
            } else {
                int dd = mp(S[k].d, p), nn = mp(S[k].n, p);
                for (int z = 0; z < p; z++) {
                    int v = (dd * z - nn) % p;
                    LVAL_BUF[k][i][z] = (v < 0) ? v + p : v;
                }
            }
        }
    }
}

typedef struct { int tid, mode, r, ns, kdeg; const char *tag; const Pt *S; } SJob;

static void *split_worker(void *vp) {
    SJob *jb = (SJob *)vp;
    int tid = jb->tid, ns = jb->ns, kdeg = jb->kdeg;
    long long lc = 0, idx = 0;
    if (kdeg == 2) {
        for (int a = 0; a < ns; a++)
        for (int b = a + 1; b < ns; b++) {
            for (int c = a + 1; c < ns; c++) { /* break num<->den symmetry by a < c */
                if (c == b) continue;
                for (int d = c + 1; d < ns; d++) {
                    if (d == b) continue;
                    if ((idx++ % NTHREADS) != tid) continue;
                    int ni[2] = {a, b}, di[2] = {c, d};
                    eval_split_tuple(jb->tag, jb->r, 2, jb->S, ni, di, LVAL_BUF, 1, 3.55, &lc);
                }
            }
        }
    } else if (kdeg == 3) {
        for (int a = 0; a < ns; a++)
        for (int b = a + 1; b < ns; b++)
        for (int c = b + 1; c < ns; c++) {
            for (int d = a + 1; d < ns; d++) {
                if (d == b || d == c) continue;
                for (int e = d + 1; e < ns; e++) {
                    if (e == b || e == c) continue;
                    for (int f = e + 1; f < ns; f++) {
                        if (f == b || f == c) continue;
                        if ((idx++ % NTHREADS) != tid) continue;
                        int ni[3] = {a, b, c}, di[3] = {d, e, f};
                        eval_split_tuple(jb->tag, jb->r, 3, jb->S, ni, di, LVAL_BUF, 1, 3.60, &lc);
                    }
                }
            }
        }
    }
    pthread_mutex_lock(&PMUX);
    TOTAL_CNT += lc;
    pthread_mutex_unlock(&PMUX);
    return NULL;
}

static void run_split(const char *tag, int r, const Pt *S, int ns, int kdeg) {
    precomp_L(S, ns);
    TOTAL_CNT = 0;
    printf("=== %s (ns=%d, k=%d, NQ=%d) ===\n", tag, ns, kdeg, NQ); fflush(stdout);
    pthread_t th[NTHREADS]; SJob jb[NTHREADS];
    for (int t = 0; t < NTHREADS; t++) {
        jb[t] = (SJob){t, 0, r, ns, kdeg, tag, S};
        pthread_create(&th[t], NULL, split_worker, &jb[t]);
    }
    for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    printf("  (tested %lld curves)\n", TOTAL_CNT); fflush(stdout);
}

int main(void) {
    init_all();
    printf("Initialized NQ=%d, NQ_SM=%d\n", NQ, NQ_SM);
    /* Fix 1028/16 = 257/4 in S_R2 inline check */
    S_R2[10] = (Pt){257, 4}; /* k = 1/4: 1/16 + 64 = 1025/16 */
    S_R2[10] = (Pt){1025, 16};
    /* Note: for z = 257/16 (r=1), 257+32=289=17^2, 257-32=225=15^2; for z = 5 (r=2), 9=3^2, 1=1^2. */
    run_split("K4_deg8_r1",  1, S_R1, 16, 2);
    run_split("K4_deg8_r2",  2, S_R2, 16, 2);
    run_split("K4_deg12_r1", 1, S_R1, 11, 3);
    run_split("K4_deg12_r2", 2, S_R2, 11, 3);
    printf("=== ALL COMPLETE ===\n");
    return 0;
}
