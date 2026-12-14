/*
 * Wide Jaswal D_4 scan over rank >= 1 reducible conics d1*(p1*t-q1)*(p2*t-q2) (H <= 30),
 * scanning h(u) = c_h * (b*u - a) and c_h * u * (b*u - a) for 1 <= a <= 200, 1 <= b <= 140
 * with c_h pinned at every rational zero/pole of t(u) (no non-cyclotomic filter on q(t)!).
 * Sanity target: recovers BOTH Dujella-Peral Thm 2 AND Dujella-Peral Thm 1 (b=41, a=80).
 * Target: ANY family with total Nagao sum r_delta + r_q + r_{q*delta} + 2*r_h > 4.1 (G(Z/5Z) >= 5)!
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <pthread.h>

#define NP5 24
#define NN 48
#define MAXP 500
#define NTHREADS 12

static int P5[NP5], TROOTS[NP5][2];
static int16_t SQTAB[NP5][MAXP];
static int8_t DLOG5[NP5][MAXP];
static int INV5[5] = {0, 1, 3, 2, 4};

static int PN[NN];
static int8_t LEG[NN][MAXP];
static int8_t AP_T[NN][MAXP];

static int modpow(int64_t a, int64_t e, int m) {
    int64_t r = 1;
    a %= m; if (a < 0) a += m;
    while (e > 0) { if (e & 1) r = (r * a) % m; a = (a * a) % m; e >>= 1; }
    return (int)r;
}

static inline int64_t gcd64(int64_t a, int64_t b) {
    a = a < 0 ? -a : a; b = b < 0 ? -b : b;
    while (b) { int64_t t = a % b; a = b; b = t; }
    return a;
}

static int64_t sqfree64(int64_t x) {
    if (x == 0) return 0;
    int neg = (x < 0); if (neg) x = -x;
    int64_t o = 1;
    for (int64_t d = 2; d * d <= x; d++) {
        int c = 0; while (x % d == 0) { x /= d; c ^= 1; }
        if (c) o *= d;
    }
    if (x > 1) o *= x;
    return neg ? -o : o;
}

static int is_sq64(int64_t x, int64_t *r) {
    if (x < 0) return 0;
    int64_t s = (int64_t)llround(sqrt((double)x));
    for (int64_t t = s - 1; t <= s + 1; t++) if (t >= 0 && t * t == x) { *r = t; return 1; }
    return 0;
}

static void init_all(void) {
    int c = 0;
    for (int p = 11; c < NP5 && p < MAXP; p += 10) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        P5[c] = p;
        int rc = 0;
        for (int t = 0; t < p; t++) if ((t * t - 11 * t - 1) % p == 0) TROOTS[c][rc++] = t;
        for (int x = 0; x < p; x++) SQTAB[c][x] = -1;
        for (int y = 0; y < p; y++) SQTAB[c][(y * y) % p] = (int16_t)y;
        int e = (p - 1) / 5, z = 1;
        for (int a = 2; a < p; a++) { int v = modpow(a, e, p); if (v != 1) { z = v; break; } }
        int zp[5] = {1};
        for (int j = 1; j < 5; j++) zp[j] = (zp[j - 1] * z) % p;
        DLOG5[c][0] = -1;
        for (int x = 1; x < p; x++) {
            int v = modpow(x, e, p);
            for (int j = 0; j < 5; j++) if (zp[j] == v) { DLOG5[c][x] = (int8_t)j; break; }
        }
        c++;
    }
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
        nc++;
    }
}

static double nagao_t_quad(__int128 a, __int128 b, __int128 c, int n) {
    double tot = 0.0; int u = 0;
    for (int i = 0; i < n; i++) {
        int p = PN[i];
        int ap = (int)((a % p + p) % p), bp = (int)((b % p + p) % p), cp = (int)((c % p + p) % p);
        if (ap == 0 && bp == 0) continue;
        int64_t disc = ((int64_t)bp * bp - 4LL * ap * cp) % p;
        if (disc == 0) continue;
        int s = LEG[i][ap];
        for (int t = 0; t < p; t++) s += LEG[i][((ap*t + bp)%p * t + cp) % p] * AP_T[i][t];
        tot += -(double)s / (double)p;
        u++;
    }
    return u ? tot / u : 0.0;
}

static int check_inf_only(__int128 u, __int128 b, __int128 c) {
    int seen = 0;
    for (int i = 0; i < NP5; i++) {
        int p = P5[i];
        int up = (int)((u % p + p) % p), bp = (int)((b % p + p) % p), cp = (int)((c % p + p) % p);
        int64_t u2 = (int64_t)up * up % p;
        for (int ri = 0; ri < 2; ri++) {
            int t0 = TROOTS[i][ri];
            int idx = (int)(((u2 * t0 + bp) % p * t0 + cp) % p);
            int w0 = SQTAB[i][idx];
            if (w0 <= 0) continue;
            int num = (int)((2 * u2 * t0 + bp - 2LL * up * w0) % p); if (num < 0) num += p;
            int den = (int)((2 * u2 * t0 + bp + 2LL * up * w0) % p); if (den < 0) den += p;
            if (!num || !den) continue;
            if (DLOG5[i][num] != DLOG5[i][den]) return 0;
            seen++;
        }
    }
    return seen >= 4;
}

static int check_both(__int128 u, __int128 b, __int128 v) {
    int mode = -2, seen = 0;
    for (int i = 0; i < NP5; i++) {
        int p = P5[i];
        int up = (int)((u % p + p) % p), vp = (int)((v % p + p) % p), bp = (int)((b % p + p) % p);
        int64_t u2 = (int64_t)up * up % p, v2 = (int64_t)vp * vp % p;
        for (int ri = 0; ri < 2; ri++) {
            int t0 = TROOTS[i][ri];
            int idx = (int)(((u2 * t0 + bp) % p * t0 + v2) % p);
            int w0 = SQTAB[i][idx];
            if (w0 <= 0) continue;
            int n0 = (int)((2 * v2 + (int64_t)bp * t0 - 2LL * vp * w0) % p); if (n0 < 0) n0 += p;
            int d0 = (int)((2 * v2 + (int64_t)bp * t0 + 2LL * vp * w0) % p); if (d0 < 0) d0 += p;
            int n1 = (int)((2 * u2 * t0 + bp - 2LL * up * w0) % p); if (n1 < 0) n1 += p;
            int d1 = (int)((2 * u2 * t0 + bp + 2LL * up * w0) % p); if (d1 < 0) d1 += p;
            if (!n0 || !d0 || !n1 || !d1) continue;
            int e0 = (DLOG5[i][n0] - DLOG5[i][d0] + 5) % 5;
            int e1 = (DLOG5[i][n1] - DLOG5[i][d1] + 5) % 5;
            seen++;
            if (!e0 && !e1) continue;
            int cur = (!e0) ? 5 : (5 - (e1 * INV5[e0]) % 5) % 5;
            if (mode == -2) mode = cur;
            else if (mode != cur) return 0;
        }
    }
    return (seen >= 4);
}

typedef struct { int64_t p, q, sf; } Rat;
typedef struct {
    int64_t p1, q1, p2, q2, d;
    int64_t A2, A0, B2, B0; /* t(u) = (A2*u^2 + A0) / (B2*u^2 + B0) */
    int nrt;
    int64_t rn[4], rd[4]; /* rational roots of t(u)=0, oo */
    double r_delta;
} Conic;

static Conic CONICS[200];
static int NC = 0;
static int CUR_CI = 0;
static int8_t AP_U[NN][MAXP], AP_U_INF[NN];
static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;

static void *scan_conic(void *arg) {
    int tid = *(int *)arg;
    const Conic *co = &CONICS[CUR_CI];
    int LB = 160, LA = 220;
    for (int b = 1 + tid; b <= LB; b += NTHREADS) {
        for (int a = 1; a <= LA; a++) {
            if (gcd64(a, b) != 1) continue;
            double raw0[14], raw1[14];
            for (int i = 0; i < 14; i++) {
                int p = PN[i];
                int bp = b % p, ap = a % p;
                const int8_t *lg = LEG[i], *av = AP_U[i];
                int s0 = 0, s1 = lg[bp] * AP_U_INF[i];
                int lin = p - ap; if (lin == p) lin = 0;
                for (int u = 0; u < p; u++) {
                    int ll = lg[lin] * av[u];
                    s0 += ll;
                    s1 += lg[u] * ll;
                    lin += bp; if (lin >= p) lin -= p;
                }
                raw0[i] = -(double)s0 / (double)p;
                raw1[i] = -(double)s1 / (double)p;
            }
            for (int ri = 0; ri < co->nrt; ri++) {
                int64_t un = co->rn[ri], ud = co->rd[ri];
                int64_t v = b * un - a * ud;
                if (v == 0) continue;
                for (int tp = 0; tp < 2; tp++) {
                    int64_t dv = v * (tp ? un : ud);
                    double s1 = 0.0; int u1 = 0;
                    const double *rw = tp ? raw1 : raw0;
                    for (int i = 0; i < 14; i++) {
                        int p = PN[i];
                        int dm = (int)(dv % p); if (dm < 0) dm += p;
                        if (dm == 0) continue;
                        s1 += LEG[i][dm] * rw[i];
                        u1++;
                    }
                    if (u1 >= 10 && s1 / u1 > 0.45) {
                        double s2 = 0.0; int u2 = 0;
                        for (int i = 0; i < NN; i++) {
                            int p = PN[i];
                            int dm = (int)(dv % p); if (dm < 0) dm += p;
                            if (dm == 0) continue;
                            int bp = b % p, ap = a % p;
                            const int8_t *lg = LEG[i], *av = AP_U[i];
                            int sm = tp ? lg[bp] * AP_U_INF[i] : 0;
                            int lin = p - ap; if (lin == p) lin = 0;
                            for (int u = 0; u < p; u++) {
                                int ll = lg[lin] * av[u];
                                sm += tp ? lg[u] * ll : ll;
                                lin += bp; if (lin >= p) lin -= p;
                            }
                            s2 += -LEG[i][dm] * (double)sm / (double)p;
                            u2++;
                        }
                        double rh = (u2 >= 35) ? s2 / u2 : 0.0;
                        if (rh > 0.72) {
                            /* Compute q(t) corresponding to h(u)*h(-u) = (tp ? +1 : -1) * (b^2*u^2 - a^2)
                             * u^2 = -(A0 - B0*t) / (A2 - B2*t), so b^2*u^2 - a^2 = ((b^2*B0 + a^2*B2)*t - (b^2*A0 + a^2*A2)) / (A2 - B2*t) */
                            int64_t sgn = tp ? 1 : -1;
                            int64_t c1 = (int64_t)b * b * co->B0 + (int64_t)a * a * co->B2;
                            int64_t c0 = -((int64_t)b * b * co->A0 + (int64_t)a * a * co->A2);
                            int64_t e1 = -co->B2, e0 = co->A2;
                            int64_t g1 = gcd64(c1, c0), g2 = gcd64(e1, e0);
                            if (g1 == 0 || g2 == 0) continue;
                            int64_t s2f = sqfree64(sgn * g1 * g2);
                            int64_t c1r = c1 / g1, c0r = c0 / g1, e1r = e1 / g2, e0r = e0 / g2;
                            __int128 qa = (__int128)s2f * c1r * e1r, qb = (__int128)s2f * ((__int128)c1r * e0r + (__int128)c0r * e1r), qc = (__int128)s2f * c0r * e0r;
                            double rq = nagao_t_quad(qa, qb, qc, NN);
                            /* e1*t + e0 = -d*(p2*t - q2), so (e1*t+e0) * d*(p1*t-q1)*(p2*t-q2) = -(d*(p2*t-q2))^2 * (p1*t-q1) */
                            int64_t f1 = co->p1, f0 = -co->q1;
                            int64_t s3f = sqfree64(-sgn * g1);
                            __int128 q2a = (__int128)s3f * c1r * f1, q2b = (__int128)s3f * ((__int128)c1r * f0 + (__int128)c0r * f1), q2c = (__int128)s3f * c0r * f0;
                            double rqd = nagao_t_quad(q2a, q2b, q2c, NN);
                            double tot = co->r_delta + rq + rqd + 2.0 * rh;
                            if (tot > 3.15 || rh > 1.35 || (rq > 0.55 && rqd > 0.55)) {
                                pthread_mutex_lock(&PMUX);
                                printf("HIT ci=%d {%lld/%lld,%lld/%lld} d=%lld | tp=%d b=%d a=%d ch=%lld | rd=%.2f rq=%.2f rqd=%.2f rh=%.2f | TOT=%.2f\n",
                                       CUR_CI, co->q1, co->p1, co->q2, co->p2, co->d, tp, b, a, sqfree64(dv),
                                       co->r_delta, rq, rqd, rh, tot);
                                fflush(stdout);
                                pthread_mutex_unlock(&PMUX);
                            }
                        }
                    }
                }
            }
        }
    }
    return NULL;
}

static void add_conic(int64_t p1, int64_t q1, int64_t p2, int64_t q2, int64_t d, double rd) {
    if (NC >= 200) return;
    Conic co = {0};
    co.p1 = p1; co.q1 = q1; co.p2 = p2; co.q2 = q2; co.d = d; co.r_delta = rd;
    co.A2 = d * q2; co.A0 = -q1; co.B2 = d * p2; co.B0 = -p1;
    int64_t rn[2] = {-co.A0, -co.B0}, rdv[2] = {co.A2, co.B2};
    for (int s = 0; s < 2; s++) {
        if (rdv[s] == 0) continue;
        int64_t g = gcd64(rn[s], rdv[s]);
        int64_t n0 = rn[s] / g, d0 = rdv[s] / g;
        if (d0 < 0) { n0 = -n0; d0 = -d0; }
        int64_t un, ud;
        if (is_sq64(n0, &un) && is_sq64(d0, &ud) && un > 0) {
            co.rn[co.nrt] = un; co.rd[co.nrt] = ud; co.nrt++;
            co.rn[co.nrt] = -un; co.rd[co.nrt] = ud; co.nrt++;
        }
    }
    if (co.nrt > 0) CONICS[NC++] = co;
}

int main(void) {
    init_all();
    static Rat rats[4000]; int nr = 0;
    int H = 35;
    for (int p = 1; p <= H; p++) {
        for (int q = -H; q <= H; q++) {
            if (q == 0 || gcd64(p, q) != 1) continue;
            rats[nr++] = (Rat){p, q, sqfree64((int64_t)p * q)};
        }
    }
    for (int i = 0; i < nr; i++) {
        for (int j = i + 1; j < nr; j++) {
            int64_t p1 = rats[i].p, q1 = rats[i].q, p2 = rats[j].p, q2 = rats[j].q;
            int64_t d_cands[2]; int nd = 0;
            if (rats[i].sf == rats[j].sf) {
                int64_t a = p1 * p2, b = -(p1*q2 + p2*q1), c = q1 * q2, v;
                if (is_sq64(a * c, &v) && check_both(a, a * b, v)) d_cands[nd++] = sqfree64(p1 * p2);
            } else {
                int64_t u = p1 * p2, qq = q1 * q2;
                if (check_inf_only(u, -u*(p1*q2 + p2*q1), u*qq)) d_cands[nd++] = sqfree64(p1 * p2);
                if (check_inf_only(llabs(qq), qq*(p1*q2 + p2*q1), qq*u)) d_cands[nd++] = sqfree64(q1 * q2);
            }
            for (int k = 0; k < nd; k++) {
                int64_t d = d_cands[k];
                double rd = nagao_t_quad(d * p1 * p2, -d * (p1*q2 + p2*q1), d * q1 * q2, 32);
                if (rd > 0.55) {
                    add_conic(p1, q1, p2, q2, d, rd);
                    add_conic(p2, q2, p1, q1, d, rd);
                }
            }
        }
    }
    printf("H=%d: scanning %d oriented rank>=1 conics (b<=160, a<=220)...\n", H, NC);
    fflush(stdout);
    for (int ci = 0; ci < NC; ci++) {
        CUR_CI = ci;
        const Conic *co = &CONICS[ci];
        for (int i = 0; i < NN; i++) {
            int p = PN[i];
            int a2 = (int)((co->A2 % p + p) % p), a0 = (int)((co->A0 % p + p) % p);
            int b2 = (int)((co->B2 % p + p) % p), b0 = (int)((co->B0 % p + p) % p);
            AP_U_INF[i] = (b2 == 0) ? 1 : AP_T[i][(int)((int64_t)a2 * modpow(b2, p - 2, p) % p)];
            for (int u = 0; u < p; u++) {
                int u2 = (u * u) % p;
                int num = (a2 * u2 + a0) % p, den = (b2 * u2 + b0) % p;
                AP_U[i][u] = (den == 0) ? 1 : AP_T[i][(int)((int64_t)num * modpow(den, p - 2, p) % p)];
            }
        }
        pthread_t th[NTHREADS]; int tids[NTHREADS];
        for (int t = 0; t < NTHREADS; t++) { tids[t] = t; pthread_create(&th[t], NULL, scan_conic, &tids[t]); }
        for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    }
    printf("=== WIDE JASWAL SCAN COMPLETE ===\n");
    return 0;
}
