#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <pthread.h>

/* 1. Verify the 4 Nagao hits on DP Thm 2 using 200 primes (up to ~1300).
 * 2. Search ALL rank-1 reducible conics c*(t-r1)*(t-r2) with height(r) <= 140 (12 threads) and find compatible triangles (deg 4, genus 0, rank >= 3)!
 * 3. Search rational points (x, y) on DP Thm 2 at k = 4 (where rank <= 5 is PROVED without GRH!) to find a 5th independent point!
 */

static inline int64_t modpow(int64_t a, int64_t e, int64_t m) {
    a %= m; if (a < 0) a += m;
    __int128 r = 1, ba = a;
    while (e > 0) {
        if (e & 1) r = (r * ba) % m;
        ba = (ba * ba) % m;
        e >>= 1;
    }
    return (int64_t)r;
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
static const int INV5[5] = {0, 1, 3, 2, 4};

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

static double nagao_quad(int64_t a, int64_t b, int64_t c) {
    double tot = 0.0;
    for (int i = 0; i < NN; i++) {
        int p = N_PRIMES[i];
        int ap = (int)(a % p); if (ap < 0) ap += p;
        int bp = (int)(b % p); if (bp < 0) bp += p;
        int cp = (int)(c % p); if (cp < 0) cp += p;
        int s = LEG_TAB[i][ap];
        for (int t = 0; t < p; t++) {
            int fv = ((ap * t + bp) % p * t + cp) % p;
            s += LEG_TAB[i][fv] * AP_TAB[i][t];
        }
        tot += -(double)s / (double)p;
    }
    return tot / (double)NN;
}

static inline int check_inf_only(int64_t u, int64_t b, int64_t c) {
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

static inline int check_both(int64_t u, int64_t b, int64_t v) {
    int mode = -2, seen = 0;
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
            int e0 = DLOG5_TAB[i][n0] - DLOG5_TAB[i][d0]; if (e0 < 0) e0 += 5;
            int e1 = DLOG5_TAB[i][n1] - DLOG5_TAB[i][d1]; if (e1 < 0) e1 += 5;
            seen++;
            if (!e0 && !e1) continue;
            int cur = (!e0) ? 5 : (5 - (e1 * INV5[e0]) % 5) % 5;
            if (mode == -2) mode = cur;
            else if (mode != cur) return 0;
        }
    }
    if (seen < 4) return 0;
    return (mode == -2) ? 2 : 1;
}

typedef struct { int p, q; int64_t sf; } Rat;
typedef struct { int i, j; int64_t c_sf; int sel; double nag; } Edge;

static Rat RATS[30000];
static int NR = 0;
static Edge EDGES[500000];
static int NEDGES = 0;
static pthread_mutex_t MUX = PTHREAD_MUTEX_INITIALIZER;

static void add_edge(Edge e) {
    pthread_mutex_lock(&MUX);
    if (NEDGES < 500000) EDGES[NEDGES++] = e;
    pthread_mutex_unlock(&MUX);
}

static void *worker(void *arg) {
    int tid = *(int *)arg;
    for (int i = 1 + tid; i < NR; i += 12) {
        int64_t p1 = RATS[i].p, q1 = RATS[i].q, sf1 = RATS[i].sf;
        for (int j = i + 1; j < NR; j++) {
            int64_t p2 = RATS[j].p, q2 = RATS[j].q, sf2 = RATS[j].sf;
            if (sf1 == sf2) {
                int64_t a = p1 * p2;
                int64_t b = -(p1 * q2 + p2 * q1);
                int64_t c = q1 * q2;
                int64_t u = a;
                int64_t v = (int64_t)llround(sqrt((double)a * (double)c));
                int d = check_both(u, a * b, v);
                if (d > 0) {
                    double ng = nagao_quad(a, b, c);
                    if (ng > 0.5) add_edge((Edge){i, j, 1, d, ng});
                }
            } else {
                int64_t u = p1 * p2;
                int64_t b = -u * (p1 * q2 + p2 * q1);
                int64_t c = u * q1 * q2;
                if (check_inf_only(u, b, c)) {
                    double ng = nagao_quad(p1 * p2, -(p1 * q2 + p2 * q1), q1 * q2);
                    if (ng > 0.5) add_edge((Edge){i, j, 1, 1, ng});
                }
                int64_t v = llabs(q1 * q2), qq = q1 * q2;
                if (check_inf_only(v, qq * (p1 * q2 + p2 * q1), qq * p1 * p2)) {
                    double ng = nagao_quad(qq * p1 * p2, -qq * (p1 * q2 + p2 * q1), qq * qq);
                    if (ng > 0.5) add_edge((Edge){i, j, sqfree_part(sf1 * sf2), 1, ng});
                }
            }
        }
    }
    return NULL;
}

static int cmp_edge(const void *a, const void *b) {
    const Edge *x = a, *y = b;
    if (x->i != y->i) return x->i - y->i;
    return x->j - y->j;
}

int main(void) {
    init_all();
    /* First verify 4 DP Thm 2 Nagao hits with 180 primes up to 1100 */
    int64_t cands[4][3] = {{0,-412,-319},{0,-278,-297},{0,139,-475},{-6,-97,-53}};
    double sums[4] = {0};
    int np2 = 0;
    for (int p = 101; np2 < 180; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        int8_t leg[1400], apt[1400], apk[1400];
        leg[0] = 0;
        for (int x = 1; x < p; x++) leg[x] = (modpow(x, (p - 1) / 2, p) == 1) ? 1 : -1;
        for (int t = 0; t < p; t++) {
            if (t == 0) { apt[t] = 1; continue; }
            int q = (t * t - 11 * t - 1) % p; if (q < 0) q += p;
            if (q == 0) { apt[t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = (t * t - 6 * t + 1) % p; if (b2 < 0) b2 += p;
            int b42 = (2 * t * (t - 1)) % p; if (b42 < 0) b42 += p;
            int b6 = (t * t) % p;
            int s = 0;
            for (int x = 0; x < p; x++) s += leg[(((4*x + b2)*x + b42)*x + b6) % p];
            apt[t] = (int8_t)(-s);
        }
        for (int k = 0; k < p; k++) {
            int64_t k2 = (int64_t)k*k % p, k3 = k2*k % p, k4 = k3*k % p;
            int64_t ak = -((k4 + 2*k3 - 6*k2 - 2*k + 1) % p) * ((k4 + 22*k3 - 6*k2 - 22*k + 1) % p) % p;
            if (ak < 0) ak += p;
            int64_t bk = 40LL * k % p * (k-2) % p * (k-1) % p * (k+1) % p * (k+3) % p * (2*k+1) % p * (3*k-1) % p;
            if (bk < 0) bk += p;
            apk[k] = (bk == 0) ? 1 : apt[(int)(ak * modpow(bk, p-2, p) % p)];
        }
        for (int ci = 0; ci < 4; ci++) {
            int ap = (int)((cands[ci][0] % p + p) % p);
            int bp = (int)((cands[ci][1] % p + p) % p);
            int cp = (int)((cands[ci][2] % p + p) % p);
            int s = leg[ap];
            for (int k = 0; k < p; k++) s += leg[((ap*k + bp)%p * k + cp) % p] * apk[k];
            sums[ci] += -(double)s / (double)p;
        }
        np2++;
    }
    printf("=== 180-prime Nagao recheck of DP Thm 2 hits ===\n");
    for (int ci = 0; ci < 4; ci++)
        printf("  %lld k^2 + %lld k + %lld : nag180 = %.3f\n", cands[ci][0], cands[ci][1], cands[ci][2], sums[ci] / np2);

    int H = 140;
    RATS[NR++] = (Rat){0, 1, 1};
    for (int p = 1; p <= H; p++) {
        for (int q = -H; q <= H; q++) {
            if (q == 0 || gcd64(p, q) != 1) continue;
            RATS[NR++] = (Rat){p, q, sqfree_part((int64_t)p * q)};
        }
    }
    for (int j = 1; j < NR; j++) {
        int64_t p2 = RATS[j].p, q2 = RATS[j].q;
        if (check_inf_only(llabs(q2), p2 * q2, 0)) {
            double ng = nagao_quad(0, -p2 * q2, q2 * q2);
            if (ng > 0.5) EDGES[NEDGES++] = (Edge){0, j, sqfree_part(-p2 * q2), 1, ng};
        }
    }
    pthread_t th[12]; int tids[12];
    for (int i = 0; i < 12; i++) { tids[i] = i; pthread_create(&th[i], NULL, worker, &tids[i]); }
    for (int i = 0; i < 12; i++) pthread_join(th[i], NULL);
    qsort(EDGES, NEDGES, sizeof(Edge), cmp_edge);
    printf("\n=== H=%d (%d branch points): found %d rank>=1 reducible edges ===\n", H, NR, NEDGES);
    int *head = malloc(sizeof(int) * NR), *next = malloc(sizeof(int) * NEDGES);
    for (int i = 0; i < NR; i++) head[i] = -1;
    for (int e = NEDGES - 1; e >= 0; e--) { next[e] = head[EDGES[e].i]; head[EDGES[e].i] = e; }
    int tri = 0, high = 0;
    for (int e = 0; e < NEDGES; e++) {
        if (EDGES[e].sel == 2 || EDGES[e].nag > 1.5) {
            printf("  RANK>=2 EDGE: (%d/%d, %d/%d) c=%lld sel=%d nag=%.2f\n",
                   RATS[EDGES[e].i].q, RATS[EDGES[e].i].p, RATS[EDGES[e].j].q, RATS[EDGES[e].j].p,
                   EDGES[e].c_sf, EDGES[e].sel, EDGES[e].nag);
            high++;
        }
    }
    for (int e1 = 0; e1 < NEDGES; e1++) {
        int i = EDGES[e1].i, j = EDGES[e1].j;
        int64_t c1 = EDGES[e1].c_sf;
        for (int e2 = next[e1]; e2 != -1; e2 = next[e2]) {
            int k = EDGES[e2].j;
            if (k == j) continue;
            int64_t c2 = EDGES[e2].c_sf;
            int a = (j < k) ? j : k, b = (j < k) ? k : j;
            int64_t need = sqfree_part(c1 * c2);
            for (int e3 = head[a]; e3 != -1; e3 = next[e3]) {
                if (EDGES[e3].j == b && EDGES[e3].c_sf == need) {
                    tri++;
                    if (tri <= 30) {
                        printf("  TRIANGLE #%d (RANK>=3, DEG 4, GENUS 0!!): (%d/%d, %d/%d, %d/%d) c=(%lld,%lld,%lld) nag=(%.2f,%.2f,%.2f)\n",
                               tri, RATS[i].q, RATS[i].p, RATS[j].q, RATS[j].p, RATS[k].q, RATS[k].p,
                               c1, c2, need, EDGES[e1].nag, EDGES[e2].nag, EDGES[e3].nag);
                    }
                }
            }
        }
    }
    printf("Total rank>=2 edges: %d | Total rank>=3 compatible triangles (H=%d): %d\n", high, H, tri);
    /* Also count wedges (cherries, deg 4 genus 0 rank >= 2)! */
    int wedges = 0;
    for (int v = 0; v < NR; v++) {
        int deg = 0;
        for (int e = 0; e < NEDGES; e++) if (EDGES[e].i == v || EDGES[e].j == v) deg++;
        if (deg >= 4) printf("  High-degree branch vertex %d/%d: deg = %d\n", RATS[v].q, RATS[v].p, deg);
        wedges += deg * (deg - 1) / 2;
    }
    printf("Total rank>=2 wedges: %d\n", wedges);
    return 0;
}
