#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <pthread.h>

/* Check ALL wedges (edge1=(r1,r2,c1), edge2=(r1,r3,c2)) among ALL rank>=1 reducible conics up to H=180
 * with NO height bound on the derived Jaswal parameter a/b!
 * Also compute the EXACT 5-isogeny rank bound for h(u) when u0 = a/b is rational!
 * Any hit with r_h >= 1 gives a degree-8 genus-0 family of rank >= 4 (new if branch locus != {1/3,4/3,-36/1573} or {-1/10,-1/18,-1/8});
 * any hit with r_h >= 2 gives a WORLD-RECORD G(Z/5Z) >= 6!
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

static __int128 gcd128(__int128 a, __int128 b) {
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b) { __int128 t = a % b; a = b; b = t; }
    return a;
}

static int64_t gcd64(int64_t a, int64_t b) { return (int64_t)gcd128(a, b); }

static int64_t sqfree_part(int64_t n) {
    if (n == 0) return 0;
    int64_t s = (n < 0) ? -1 : 1;
    if (n < 0) n = -n;
    for (int64_t d = 2; d * d <= n; d++) {
        while (n % (d * d) == 0) n /= (d * d);
    }
    return s * n;
}

static int is_sq128(__int128 x, int64_t *root_out) {
    if (x < 0) return 0;
    if (x == 0) { *root_out = 0; return 1; }
    long double ld = sqrtl((long double)x);
    __int128 r = (__int128)ld;
    while (r * r > x) r--;
    while ((r + 1) * (r + 1) <= x) r++;
    if (r * r == x) { *root_out = (int64_t)r; return 1; }
    return 0;
}

#define NP 26
static int PRIMES[NP];
static int T_ROOTS[NP][2];
static int16_t *SQRT_TAB[NP];
static int8_t *DLOG5_TAB[NP];
static const int INV5[5] = {0, 1, 3, 2, 4};

#define NN 70
static int N_PRIMES[NN];
static int8_t AP_TAB[NN][600];
static int8_t LEG_TAB[NN][600];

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
    for (int p = 101; nc < NN && p < 590; p += 2) {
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
            for (int x = 0; x < p; x++) sum += LEG_TAB[nc][(((4*x + b2)*x + b42)*x + b6) % p];
            AP_TAB[nc][t] = (int8_t)(-sum);
        }
        nc++;
    }
}

static double nagao_quad(int64_t a, int64_t b, int64_t c) {
    double tot = 0.0;
    for (int i = 0; i < 45; i++) {
        int p = N_PRIMES[i];
        int ap = (int)((a % p + p) % p), bp = (int)((b % p + p) % p), cp = (int)((c % p + p) % p);
        int s = LEG_TAB[i][ap];
        for (int t = 0; t < p; t++) s += LEG_TAB[i][((ap*t + bp)%p * t + cp) % p] * AP_TAB[i][t];
        tot += -(double)s / (double)p;
    }
    return tot / 45.0;
}

static inline int check_inf_only(int64_t u, int64_t b, int64_t c) {
    int seen = 0;
    for (int i = 0; i < NP; i++) {
        int p = PRIMES[i];
        int up = (int)((u % p + p) % p), bp = (int)((b % p + p) % p), cp = (int)((c % p + p) % p);
        int u2 = (up * up) % p;
        for (int ri = 0; ri < 2; ri++) {
            int t0 = T_ROOTS[i][ri];
            int w0 = SQRT_TAB[i][((u2*t0 + bp)%p * t0 + cp) % p];
            if (w0 <= 0) continue;
            int num = (2*u2*t0 + bp - 2*up*w0) % p; if (num < 0) num += p;
            int den = (2*u2*t0 + bp + 2*up*w0) % p; if (den < 0) den += p;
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
        int up = (int)(u % p), vp = (int)(v % p), bp = (int)((b % p + p) % p);
        int u2 = (up * up) % p, v2 = (vp * vp) % p;
        for (int ri = 0; ri < 2; ri++) {
            int t0 = T_ROOTS[i][ri];
            int w0 = SQRT_TAB[i][((u2*t0 + bp)%p * t0 + v2) % p];
            if (w0 <= 0) continue;
            int n0 = (2*v2 + bp*t0 - 2*vp*w0) % p; if (n0 < 0) n0 += p;
            int d0 = (2*v2 + bp*t0 + 2*vp*w0) % p; if (d0 < 0) d0 += p;
            int n1 = (2*u2*t0 + bp - 2*up*w0) % p; if (n1 < 0) n1 += p;
            int d1 = (2*u2*t0 + bp + 2*up*w0) % p; if (d1 < 0) d1 += p;
            if (!n0 || !d0 || !n1 || !d1) continue;
            int e0 = (DLOG5_TAB[i][n0] - DLOG5_TAB[i][d0] + 5) % 5;
            int e1 = (DLOG5_TAB[i][n1] - DLOG5_TAB[i][d1] + 5) % 5;
            seen++;
            if (!e0 && !e1) continue;
            int cur = (!e0) ? 5 : (5 - (e1 * INV5[e0]) % 5) % 5;
            if (mode == -2) mode = cur;
            else if (mode != cur) return 0;
        }
    }
    return (seen >= 4) ? ((mode == -2) ? 2 : 1) : 0;
}

typedef struct { int p, q; int64_t sf; } Rat;
typedef struct { int i, j; int64_t d; } Edge; /* d*(pi*t - qi)*(pj*t - qj) */

static Rat RATS[50000];
static int NR = 0;
static Edge EDGES[100000];
static int NEDGES = 0;
static pthread_mutex_t MUX = PTHREAD_MUTEX_INITIALIZER;

static void add_edge(int i, int j, int64_t d) {
    pthread_mutex_lock(&MUX);
    if (NEDGES < 100000) EDGES[NEDGES++] = (Edge){i, j, d};
    pthread_mutex_unlock(&MUX);
}

static void *w_edges(void *arg) {
    int tid = *(int *)arg;
    for (int i = tid; i < NR; i += 12) {
        int64_t p1 = RATS[i].p, q1 = RATS[i].q, sf1 = RATS[i].sf;
        for (int j = i + 1; j < NR; j++) {
            int64_t p2 = RATS[j].p, q2 = RATS[j].q, sf2 = RATS[j].sf;
            if (sf1 == sf2) {
                int64_t a = p1 * p2, b = -(p1*q2 + p2*q1), c = q1 * q2;
                int64_t v = (int64_t)llround(sqrt((double)a * (double)c));
                if (check_both(a, a*b, v) > 0 && nagao_quad(a, b, c) > 0.5)
                    add_edge(i, j, sqfree_part(p1 * p2));
            } else {
                int64_t u = p1 * p2;
                if (check_inf_only(u, -u*(p1*q2 + p2*q1), u*q1*q2) && nagao_quad(p1*p2, -(p1*q2+p2*q1), q1*q2) > 0.5)
                    add_edge(i, j, sqfree_part(p1 * p2));
                int64_t v = llabs(q1 * q2), qq = q1 * q2;
                if (check_inf_only(v, qq*(p1*q2 + p2*q1), qq*p1*p2) && nagao_quad(qq*p1*p2, -qq*(p1*q2+p2*q1), qq*qq) > 0.5)
                    add_edge(i, j, sqfree_part(q1 * q2));
            }
        }
    }
    return NULL;
}

static void test_wedge(int i1, int i2, int64_t d1, int i3, int64_t d2) {
    /* edge1: d1*(p1*t-q1)*(p2*t-q2) = sq  => t(u) = (d1*q2*u^2 - q1) / (d1*p2*u^2 - p1)
     * edge2: d2*(p1*t-q1)*(p3*t-q3) = sq. Pull back to u-line:
     *   p1*t - q1 = d1*u^2*(p2*q1 - p1*q2) / (d1*p2*u^2 - p1)
     *   p3*t - q3 = (d1*(p3*q2 - p2*q3)*u^2 - (p3*q1 - p1*q3)) / (d1*p2*u^2 - p1)
     * So q(t(u)) ~ d1*d2*(p2*q1 - p1*q2) * [d1*(p3*q2 - p2*q3)*u^2 - (p3*q1 - p1*q3)]!
     * It factors over Q[u] as const * (b*u - a)*(b*u + a) iff d1*(p3*q2 - p2*q3)*(p3*q1 - p1*q3) is a square! */
    __int128 p1 = RATS[i1].p, q1 = RATS[i1].q;
    __int128 p2 = RATS[i2].p, q2 = RATS[i2].q;
    __int128 p3 = RATS[i3].p, q3 = RATS[i3].q;
    __int128 C2 = (__int128)d1 * (p3*q2 - p2*q3);
    __int128 C0 = (p3*q1 - p1*q3);
    __int128 g = gcd128(C2, C0);
    if (g == 0) return;
    C2 /= g; C0 /= g;
    if (C2 < 0) { C2 = -C2; C0 = -C0; }
    int64_t b, a;
    if (!is_sq128(C2, &b) || !is_sq128(C0, &a)) return;
    /* Great! Now check sign of h(u)*h(-u):
     * type 0: h(u) = c_h * (b*u - a), h(u)*h(-u) = -c_h^2 * (b^2*u^2 - a^2)
     * type 1: h(u) = c_h * u * (b*u - a), h(u)*h(-u) = +c_h^2 * u^2 * (b^2*u^2 - a^2)
     * Require sign match with q(t(u)) = [d1*d2*(p2*q1 - p1*q2) * sign_orig_C2 * g] * (b^2*u^2 - a^2)
     * (Wait: for type 0 need -q0 = sq; for type 1 need +q0 = sq; ACTUALLY h(u) also covers q*delta when we swap sign!)
     * Check Nagao of BOTH type 0 and type 1, up to any constant c_h making h split at a place of t(u) = 0, oo!
     * Just compute the unsigned sum S(p) = sum_u leg(lin(u))*apu(u) and check |avg(-S(p)/p * leg(c_h, p))|!
     * Better: find the exact 2 or 4 split constants c_h at t(u)=0, oo! */
    __int128 A2 = (__int128)d1 * q2, A0 = -q1, B2 = (__int128)d1 * p2, B0 = -p1;
    __int128 c0_q = (__int128)d1 * d2 * (p1*q2 - p2*q1) * (((__int128)d1*(p3*q2-p2*q3) < 0) ? -g : g);
    int64_t c0_r_neg, c0_r_pos;
    int ok0 = is_sq128(-c0_q, &c0_r_neg);
    int ok1 = is_sq128(c0_q, &c0_r_pos);
    if (!ok0 && !ok1) return; /* Neither q nor ... wait could match with quadratic c_h! Actually check factor of c_h^2! c_h^2 is ALWAYS sq! */
    /* Compute u_roots of t(u)=0 and t(u)=oo (mod p doesn't matter; take exact roots) */
    int64_t rn[2] = {(int64_t)(-A0), (int64_t)(-B0)}, rd[2] = {(int64_t)A2, (int64_t)B2};
    for (int s = 0; s < 2; s++) {
        int64_t gr = gcd64(rn[s], rd[s]);
        int64_t n0 = rn[s]/gr, d0 = rd[s]/gr;
        if (d0 < 0) { n0 = -n0; d0 = -d0; }
        int64_t up, uq;
        if (!is_sq128(n0, &up) || !is_sq128(d0, &uq)) continue;
        for (int sgn_u = -1; sgn_u <= 1; sgn_u += 2) {
            int64_t ur = sgn_u * up;
            __int128 val = (__int128)b * ur - (__int128)a * uq;
            if (val == 0) continue;
            for (int type = 0; type < 2; type++) {
                if (type == 0 && !ok0) continue;
                if (type == 1 && !ok1) continue;
                /* Compute legendre(ch, p) directly from val * (type ? ur : uq) without factoring 128-bit! */
                __int128 ch128 = val * (type ? ur : uq);
                double sum_nag = 0.0;
                int used = 0;
                for (int i = 0; i < NN; i++) {
                    int p = N_PRIMES[i];
                    int chp = (int)(ch128 % p); if (chp < 0) chp += p;
                    if (chp == 0) continue;
                    int lc = LEG_TAB[i][chp];
                    int a2p = (int)((A2 % p + p) % p), a0p = (int)((A0 % p + p) % p);
                    int b2p = (int)((B2 % p + p) % p), b0p = (int)((B0 % p + p) % p);
                    int bp = (int)(b % p), ap = (int)(a % p);
                    int ainf = (b2p == 0) ? 1 : AP_TAB[i][(int)((int64_t)a2p * modpow(b2p, p-2, p) % p)];
                    int sm = (type == 1) ? LEG_TAB[i][bp] * ainf : 0;
                    for (int u = 0; u < p; u++) {
                        int u2 = (u * u) % p;
                        int num = (a2p * u2 + a0p) % p, den = (b2p * u2 + b0p) % p;
                        int au = (den == 0) ? 1 : AP_TAB[i][(int)((int64_t)num * modpow(den, p-2, p) % p)];
                        int lin = (bp * u - ap) % p; if (lin < 0) lin += p;
                        int fv = (type == 0) ? lin : (u * lin) % p;
                        sm += LEG_TAB[i][fv] * au;
                    }
                    sum_nag += -(double)(lc * sm) / (double)p;
                    used++;
                }
                double avg = sum_nag / (double)used;
                if (avg > 0.65) {
                    printf("FAMILY (type=%d): branch={%lld/%lld, %lld/%lld, %lld/%lld} d1=%lld d2=%lld | b=%lld a=%lld | r_h=%.3f (ch sign=%d)\n",
                           type, (long long)q1,(long long)p1,(long long)q2,(long long)p2,(long long)q3,(long long)p3,
                           d1, d2, b, a, avg, ch128 > 0 ? 1 : -1);
                    fflush(stdout);
                }
            }
        }
    }
}

int main(void) {
    init_all();
    int H = 180;
    for (int p = 1; p <= H; p++) {
        for (int q = -H; q <= H; q++) {
            if (q == 0 || gcd64(p, q) != 1) continue;
            RATS[NR++] = (Rat){p, q, sqfree_part((int64_t)p * q)};
        }
    }
    pthread_t th[12]; int tids[12];
    for (int i = 0; i < 12; i++) { tids[i] = i; pthread_create(&th[i], NULL, w_edges, &tids[i]); }
    for (int i = 0; i < 12; i++) pthread_join(th[i], NULL);
    printf("H=%d: %d rank>=1 reducible edges found. Checking all wedges (unbounded a/b)...\n", H, NEDGES);
    int wcnt = 0;
    for (int e1 = 0; e1 < NEDGES; e1++) {
        for (int e2 = 0; e2 < NEDGES; e2++) {
            if (e1 == e2) continue;
            int a1 = EDGES[e1].i, b1 = EDGES[e1].j;
            int a2 = EDGES[e2].i, b2 = EDGES[e2].j;
            if (a1 == a2) { wcnt++; test_wedge(a1, b1, EDGES[e1].d, b2, EDGES[e2].d); }
            else if (a1 == b2) { wcnt++; test_wedge(a1, b1, EDGES[e1].d, a2, EDGES[e2].d); }
            else if (b1 == a2) { wcnt++; test_wedge(b1, a1, EDGES[e1].d, b2, EDGES[e2].d); }
            else if (b1 == b2) { wcnt++; test_wedge(b1, a1, EDGES[e1].d, a2, EDGES[e2].d); }
        }
    }
    printf("Checked %d directed wedges total!\n", wcnt);
    return 0;
}
