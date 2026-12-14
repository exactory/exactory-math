#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <pthread.h>

/* Find rank-4 (and search for rank-5 or rank-6!) dihedral families over Q(k) with torsion Z/5Z:
 * 1. Collect all rank>=1 reducible conics delta(t) = c*(t - r1)*(t - r2) with height(r) <= 80.
 * 2. Parametrize delta(t) = w^2 by u (with r1 <-> u=oo, r2 <-> u=0, deck involution u -> -u):
 *    t(u) = (c * r1 * u^2 - r2) / (c * u^2 - 1) ... wait:
 *    Write delta(t) = c*(p1*t - q1)*(p2*t - q2)*(p1*p2) with c = 1 (splits at inf) or c = sqfree(p1*q1*p2*q2) (splits at 0).
 *    Set (p1*t - q1)/(p2*t - q2) = c * p1 * p2 * u^2 => wait:
 *    delta(t) = c*p1*p2*(p2*t - q2)^2 * [(p1*t - q1)/(p2*t - q2)] = (c*p1*p2*u*(p2*t-q2))^2!
 *    Solve for t(u): p1*t - q1 = d * u^2 * (p2*t - q2), where d = sqfree(c * p1 * p2) (so d*(p1t-q1)(p2t-q2) = (d*u*(p2t-q2))^2):
 *      t(u) = (d * q2 * u^2 - q1) / (d * p2 * u^2 - p1)
 *    Check: deck involution is u -> -u, fixed points u = 0 (t = q1/p1 = r1) and u = oo (t = q2/p2 = r2)!
 * 3. For every wedge (edge1=(r1,r2), edge2=(r1,r3)) sharing r1, find u0^2 such that t(u0) = r3:
 *      (d*q2*u0^2 - q1) / (d*p2*u0^2 - p1) = q3/p3
 *      => u0^2 = (p3*q1 - p1*q3) / (d * (p3*q2 - p2*q3))!
 *    If u0 = a/b is rational (i.e. (p3*q1-p1*q3)*d*(p3*q2-p2*q3) is a square!), then:
 *      h(u) = c_h * (b*u - a)   or   h(u) = c_h * u * (b*u - a)
 *    satisfies h(u)*h(-u) = +- (b^2*u^2 - a^2) ~ q(t(u)) mod sq (where q = c2*(t - r1)*(t - r3) or c1*c2*(t - r2)*(t - r3))!
 *    Compute exact Nagao average of E_{t(u)}^{h(u)} for every squarefree c_h making h(u) split at a place of t(u)=0 or oo!
 *    Also scan ALL rational u0 = a/b (1 <= a, b <= 60) even WITHOUT edge2 being rank 1, looking for r_h >= 2 (which gives rank >= 1 + 0 + 0 + 4 = 5 over Q(k)!!)!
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

#define NP 26
static int PRIMES[NP];
static int T_ROOTS[NP][2];
static int16_t *SQRT_TAB[NP];
static int8_t *DLOG5_TAB[NP];
static const int INV5[5] = {0, 1, 3, 2, 4};

#define NN 60
static int N_PRIMES[NN];
static int8_t AP_TAB[NN][500];
static int8_t LEG_TAB[NN][500];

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
    for (int p = 101; nc < NN && p < 490; p += 2) {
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
    for (int i = 0; i < 40; i++) {
        int p = N_PRIMES[i];
        int ap = (int)((a % p + p) % p), bp = (int)((b % p + p) % p), cp = (int)((c % p + p) % p);
        int s = LEG_TAB[i][ap];
        for (int t = 0; t < p; t++) s += LEG_TAB[i][((ap*t + bp)%p * t + cp) % p] * AP_TAB[i][t];
        tot += -(double)s / (double)p;
    }
    return tot / 40.0;
}

static int check_inf_only(int64_t u, int64_t b, int64_t c) {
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

static int check_both(int64_t u, int64_t b, int64_t v) {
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

typedef struct { int64_t p1, q1, p2, q2, d; double nag; } Conic;
static Conic CONICS[2000];
static int NC = 0;

/* Canonical t -> -1/t check: keep lexicographically smaller */
static void scan_conic_h(const Conic *cn) {
    /* t(u) = (d*q2*u^2 - q1) / (d*p2*u^2 - p1) */
    int64_t A2 = cn->d * cn->q2, A0 = -cn->q1;
    int64_t B2 = cn->d * cn->p2, B0 = -cn->p1;
    /* Reduce content */
    int64_t g = gcd64(gcd64(A2, A0), gcd64(B2, B0));
    A2 /= g; A0 /= g; B2 /= g; B0 /= g;
    /* Check if u^2 = -A0/A2 is a square (say alpha = sqrt(-A0/A2)) or u^2 = -B0/B2 is a square! */
    int64_t r_num[2] = {-A0, -B0}, r_den[2] = {A2, B2};
    int64_t u_p[4], u_q[4]; int nu = 0;
    for (int s = 0; s < 2; s++) {
        int64_t rn = r_num[s], rd = r_den[s];
        if (rd < 0) { rn = -rn; rd = -rd; }
        int64_t gr = gcd64(rn, rd); rn /= gr; rd /= gr;
        if (rn > 0 && rd > 0) {
            int64_t sn = (int64_t)llround(sqrt((double)rn));
            int64_t sd = (int64_t)llround(sqrt((double)rd));
            if (sn * sn == rn && sd * sd == rd) {
                u_p[nu] = sn; u_q[nu] = sd; nu++;
                u_p[nu] = -sn; u_q[nu] = sd; nu++;
            }
        }
    }
    if (nu == 0) return;
    /* Precompute AP_U[i][u] for NN primes */
    int8_t apu[NN][500];
    for (int i = 0; i < NN; i++) {
        int p = N_PRIMES[i];
        int a2 = (int)((A2 % p + p) % p), a0 = (int)((A0 % p + p) % p);
        int b2 = (int)((B2 % p + p) % p), b0 = (int)((B0 % p + p) % p);
        for (int u = 0; u < p; u++) {
            int u2 = (u * u) % p;
            int num = (a2 * u2 + a0) % p;
            int den = (b2 * u2 + b0) % p;
            if (den == 0) apu[i][u] = 1;
            else apu[i][u] = AP_TAB[i][(int)((int64_t)num * modpow(den, p - 2, p) % p)];
        }
    }
    int ainf[NN];
    for (int i = 0; i < NN; i++) {
        int p = N_PRIMES[i];
        int a2 = (int)((A2 % p + p) % p), b2 = (int)((B2 % p + p) % p);
        ainf[i] = (b2 == 0) ? 1 : AP_TAB[i][(int)((int64_t)a2 * modpow(b2, p - 2, p) % p)];
    }
    /* For each split place u = up/uq, loop over linear h(u) = c_h * (b*u - a) and u-anchored h(u) = c_h * u * (b*u - a)
     * with 1 <= a <= 80, 1 <= b <= 40, where c_h = sqfree(uq*(b*up - a*uq)) or sqfree(up*(b*up - a*uq))! */
    for (int type = 0; type < 2; type++) {
        for (int b = 1; b <= 35; b++) {
            for (int a = 1; a <= 70; a++) {
                if (gcd64(a, b) != 1) continue;
                int64_t ch_seen[4]; int nch = 0;
                for (int ui = 0; ui < nu; ui++) {
                    int64_t val = b * u_p[ui] - a * u_q[ui];
                    if (val == 0) continue;
                    int64_t ch = (type == 0) ? sqfree_part(val * u_q[ui]) : sqfree_part(val * u_p[ui]);
                    int dup = 0;
                    for (int k = 0; k < nch; k++) if (ch_seen[k] == ch) dup = 1;
                    if (dup) continue;
                    ch_seen[nch++] = ch;
                    /* Quick 18-prime Nagao */
                    double s1 = 0.0;
                    for (int i = 0; i < 18; i++) {
                        int p = N_PRIMES[i];
                        int cp = (int)((ch % p + p) % p);
                        int lc = LEG_TAB[i][cp];
                        if (!lc) continue;
                        int sum = (type == 1) ? LEG_TAB[i][b % p] * ainf[i] : 0;
                        const int8_t *leg = LEG_TAB[i], *au = apu[i];
                        for (int u = 0; u < p; u++) {
                            int lin = (b * u - a) % p; if (lin < 0) lin += p;
                            int fv = (type == 0) ? lin : (u * lin) % p;
                            sum += leg[fv] * au[u];
                        }
                        s1 += -(double)(lc * sum) / (double)p;
                    }
                    s1 /= 18.0;
                    if (s1 > 0.72) {
                        double s2 = 0.0;
                        for (int i = 0; i < NN; i++) {
                            int p = N_PRIMES[i];
                            int cp = (int)((ch % p + p) % p);
                            int lc = LEG_TAB[i][cp];
                            if (!lc) continue;
                            int sum = (type == 1) ? LEG_TAB[i][b % p] * ainf[i] : 0;
                            const int8_t *leg = LEG_TAB[i], *au = apu[i];
                            for (int u = 0; u < p; u++) {
                                int lin = (b * u - a) % p; if (lin < 0) lin += p;
                                int fv = (type == 0) ? lin : (u * lin) % p;
                                sum += leg[fv] * au[u];
                            }
                            s2 += -(double)(lc * sum) / (double)p;
                        }
                        s2 /= (double)NN;
                        if (s2 > 0.78) {
                            /* Check r_{h*h~} on the t-line! h*h~ = (-1)^? * (b^2*u^2 - a^2) = c_prod * (t - r3) * (t - r1 or r2) */
                            /* Substitute u^2 = (p1*t - q1) / (d*(p2*t - q2)):
                             * b^2*(p1*t - q1) - a^2*d*(p2*t - q2) = (b^2*p1 - a^2*d*p2)*t - (b^2*q1 - a^2*d*q2) */
                            int64_t P3 = b*b*cn->p1 - a*a*cn->d*cn->p2;
                            int64_t Q3 = b*b*cn->q1 - a*a*cn->d*cn->q2;
                            int64_t sgn = (type == 0) ? -1 : 1;
                            /* h(u)*h(-u) = sgn * (b^2 u^2 - a^2) * u^(2*type) ~ sgn * d * (p2*t - q2) * (P3*t - Q3) */
                            int64_t qa = sgn * cn->d * cn->p2 * P3;
                            int64_t qb = -sgn * cn->d * (cn->p2 * Q3 + cn->q2 * P3);
                            int64_t qc = sgn * cn->d * cn->q2 * Q3;
                            double nq = nagao_quad(qa, qb, qc);
                            /* Also q*delta = sgn * (p1*t - q1) * (P3*t - Q3) */
                            int64_t ra = sgn * cn->p1 * P3;
                            int64_t rb = -sgn * (cn->p1 * Q3 + cn->q1 * P3);
                            int64_t rc = sgn * cn->q1 * Q3;
                            double nr = nagao_quad(ra, rb, rc);
                            double est_total = 1.0 + nq + nr + 2.0 * s2;
                            if (est_total > 3.4 || s2 > 1.35) {
                                printf("HIT! r1=%lld/%lld r2=%lld/%lld d=%lld | h=%lld*%s(%du-%d) | r_h=%.2f r_q=%.2f r_qd=%.2f | TOTAL=%.2f\n",
                                       cn->q1, cn->p1, cn->q2, cn->p2, cn->d, ch, type ? "u*" : "", b, a, s2, nq, nr, est_total);
                                fflush(stdout);
                            }
                        }
                    }
                }
            }
        }
    }
}

typedef struct { int p, q; int64_t sf; } Rat;
static pthread_mutex_t MUX = PTHREAD_MUTEX_INITIALIZER;
static int NEXT_C = 0;

static void *w_jaswal(void *arg) {
    (void)arg;
    while (1) {
        pthread_mutex_lock(&MUX);
        int idx = NEXT_C++;
        pthread_mutex_unlock(&MUX);
        if (idx >= NC) break;
        scan_conic_h(&CONICS[idx]);
    }
    return NULL;
}

int main(void) {
    init_all();
    Rat rats[6000]; int nr = 0;
    int H = 60;
    for (int p = 1; p <= H; p++) {
        for (int q = -H; q <= H; q++) {
            if (q == 0 || gcd64(p, q) != 1) continue;
            rats[nr++] = (Rat){p, q, sqfree_part((int64_t)p * q)};
        }
    }
    for (int i = 0; i < nr; i++) {
        int64_t p1 = rats[i].p, q1 = rats[i].q, sf1 = rats[i].sf;
        for (int j = i + 1; j < nr; j++) {
            int64_t p2 = rats[j].p, q2 = rats[j].q, sf2 = rats[j].sf;
            /* Symmetry t -> -1/t? Keep p1*p2 <= |q1*q2| to roughly halve duplicates */
            if (sf1 == sf2) {
                int64_t a = p1 * p2, b = -(p1*q2 + p2*q1), c = q1 * q2;
                int64_t v = (int64_t)llround(sqrt((double)a * (double)c));
                if (check_both(a, a*b, v) > 0) {
                    double ng = nagao_quad(a, b, c);
                    if (ng > 0.5 && NC < 2000) {
                        int64_t d = sqfree_part(p1 * p2);
                        CONICS[NC++] = (Conic){p1, q1, p2, q2, d, ng};
                        CONICS[NC++] = (Conic){p2, q2, p1, q1, d, ng};
                    }
                }
            } else {
                int64_t u = p1 * p2;
                if (check_inf_only(u, -u*(p1*q2 + p2*q1), u*q1*q2)) {
                    double ng = nagao_quad(p1*p2, -(p1*q2 + p2*q1), q1*q2);
                    if (ng > 0.5 && NC < 2000) {
                        int64_t d = sqfree_part(p1 * p2);
                        CONICS[NC++] = (Conic){p1, q1, p2, q2, d, ng};
                        CONICS[NC++] = (Conic){p2, q2, p1, q1, d, ng};
                    }
                }
                int64_t v = llabs(q1 * q2), qq = q1 * q2;
                if (check_inf_only(v, qq*(p1*q2 + p2*q1), qq*p1*p2)) {
                    double ng = nagao_quad(qq*p1*p2, -qq*(p1*q2 + p2*q1), qq*qq);
                    if (ng > 0.5 && NC < 2000) {
                        int64_t d = sqfree_part(q1 * q2);
                        CONICS[NC++] = (Conic){p1, q1, p2, q2, d, ng};
                        CONICS[NC++] = (Conic){p2, q2, p1, q1, d, ng};
                    }
                }
            }
        }
    }
    printf("Scanning %d oriented rank>=1 conics (H=%d) for Jaswal-doubling rank>=4/5/6 families...\n", NC, H);
    fflush(stdout);
    pthread_t th[12];
    for (int i = 0; i < 12; i++) pthread_create(&th[i], NULL, w_jaswal, NULL);
    for (int i = 0; i < 12; i++) pthread_join(th[i], NULL);
    printf("Done!\n");
    return 0;
}
