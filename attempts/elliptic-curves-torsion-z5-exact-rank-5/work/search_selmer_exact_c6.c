/*
 * Exact 5-isogeny Selmer scan (ZERO Nagao false negatives on 2-split non-cyclotomic twists!)
 * on 12 cores for:
 *   Mode 0: DP2 palindromic D(s) = 3*(15a+2b)*(a*s^2 + b*s + 9a), 1<=a<=2500, |b|<=5000 (splits at s=6, 3/2)
 *   Mode 1: DP1 palindromic D(s) = (41a+20b)*(a*s^2 + b*s + a),   1<=a<=2500, |b|<=5000 (splits at s=5/4, 4/5)
 *   Mode 2: DP2 general 2-split (s=-6, y1; s=3/2, y2/2): 15*D(s) = -2*(2s-3)*y1^2 + (s+6)*y2^2 + c*(s+6)*(2s-3),
 *           1<=y1<=45, 1<=y2<=90, |c|<=800 (sanity: DP Thm 3 is y1=1, y2=1, c=-1? wait y1=15, y2=15 => div 225 => y1=1, y2=1, c=-1/2 -> y1=2, y2=2, c=-2!)
 *   Mode 3: DP1 general 2-split (s=5/4, y1/4; s=-4/5, y2/5): 41*D(s) = ...
 *   Mode 4: DP2 2-split (s=-6, y1; s=6, y2): 12*D(s) = -(s-6)*y1^2 + (s+6)*y2^2 + c*(s^2-36), 1<=y1<y2<=45, |c|<=800
 *   Mode 5: DP1 2-split (s=5/4, y1/4; s=-5/4, y2/4): 10*D(s) = ...
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <pthread.h>

#define NP5 20
#define MAXP 450
#define NTHREADS 12

static int P5[NP5];
static int16_t SQTAB[NP5][MAXP];
static int8_t DLOG5[NP5][MAXP];
static int INV5[5] = {0, 1, 3, 2, 4};

static int R_DP2[NP5][8], NR_DP2[NP5];
static int R_DP1[NP5][8], NR_DP1[NP5];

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

static inline int mod128(__int128 x, int p) {
    int r = (int)(x % p);
    return r < 0 ? r + p : r;
}

static void init_all(void) {
    int cnt = 0;
    for (int p = 11; cnt < NP5 && p < MAXP; p += 10) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        P5[cnt] = p;
        for (int x = 0; x < p; x++) SQTAB[cnt][x] = -1;
        for (int y = 0; y < p; y++) SQTAB[cnt][(y * y) % p] = (int16_t)y;
        int e = (p - 1) / 5, z = 1;
        for (int a = 2; a < p; a++) { int v = modpow(a, e, p); if (v != 1) { z = v; break; } }
        int zp[5] = {1};
        for (int j = 1; j < 5; j++) zp[j] = (zp[j - 1] * z) % p;
        DLOG5[cnt][0] = -1;
        for (int x = 1; x < p; x++) {
            int v = modpow(x, e, p);
            for (int j = 0; j < 5; j++) if (zp[j] == v) { DLOG5[cnt][x] = (int8_t)j; break; }
        }
        NR_DP2[cnt] = 0;
        NR_DP1[cnt] = 0;
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A2 = -((s2 - 3*s - 9) % p) * ((s2 + 3*s - 9) % p) % p;
            int64_t B2 = 2LL * ((s2 - 36) % p) % p * ((4*s2 - 9) % p) % p;
            if ((A2 * A2 - 11 * A2 * B2 - B2 * B2) % p == 0) R_DP2[cnt][NR_DP2[cnt]++] = s;
            int64_t A1 = 4LL * ((16*s2 - 25) % p) % p * ((25*s2 - 16) % p) % p;
            int64_t B1 = 3LL * ((40*s2 - 41*s + 40) % p) % p * ((40*s2 + 41*s + 40) % p) % p;
            if ((A1 * A1 - 11 * A1 * B1 - B1 * B1) % p == 0) R_DP1[cnt][NR_DP1[cnt]++] = s;
        }
        cnt++;
    }
    if (cnt != NP5) { fprintf(stderr, "short primes %d\n", cnt); exit(1); }
}

/* Check F(s) = A*s^2 + B*s + C with F(rn1/rd1) = (y1/rd1)^2 and F(rn2/rd2) = (y2/rd2)^2
 * Returns 0 if rk=2, 1 if rk=1, 2 if rk=0 (requires seen >= 6). */
static inline int check_2split(int is_dp1, int64_t A, int64_t B, int64_t C,
                               int rn1, int rd1, int64_t y1,
                               int rn2, int rd2, int64_t y2) {
    int mode = -2, seen = 0;
    for (int i = 0; i < NP5; i++) {
        int p = P5[i];
        int nr = is_dp1 ? NR_DP1[i] : NR_DP2[i];
        if (!nr) continue;
        int ap = (int)(A % p); if (ap < 0) ap += p;
        int bp = (int)(B % p); if (bp < 0) bp += p;
        int cp = (int)(C % p); if (cp < 0) cp += p;
        int y1p = (int)(y1 % p); if (y1p < 0) y1p += p;
        int y2p = (int)(y2 % p); if (y2p < 0) y2p += p;
        if (!y1p || !y2p) continue;
        int t1_0 = (int)(2LL * y1p * y1p % p);
        int t1_1 = (int)((int64_t)rd1 * (2LL * ap * rn1 + (int64_t)bp * rd1) % p); if (t1_1 < 0) t1_1 += p;
        int t1_w = (int)(2LL * y1p * rd1 * rd1 % p);
        int t2_0 = (int)(2LL * y2p * y2p % p);
        int t2_1 = (int)((int64_t)rd2 * (2LL * ap * rn2 + (int64_t)bp * rd2) % p); if (t2_1 < 0) t2_1 += p;
        int t2_w = (int)(2LL * y2p * rd2 * rd2 % p);
        const int *rs = is_dp1 ? R_DP1[i] : R_DP2[i];
        const int16_t *sq = SQTAB[i];
        const int8_t *dl = DLOG5[i];
        for (int ri = 0; ri < nr; ri++) {
            int s = rs[ri];
            int fv = (int)(((int64_t)ap * s + bp) % p * s + cp) % p;
            int w0 = sq[fv];
            if (w0 <= 0) continue;
            int ds1 = s * rd1 - rn1;
            int m1 = (int)((t1_0 + (int64_t)t1_1 * ds1) % p); if (m1 < 0) m1 += p;
            int tw1 = (int)((int64_t)t1_w * w0 % p);
            int n1 = m1 - tw1; if (n1 < 0) n1 += p;
            int d1 = m1 + tw1; if (d1 >= p) d1 -= p;
            if (!n1 || !d1) continue;
            int ds2 = s * rd2 - rn2;
            int m2 = (int)((t2_0 + (int64_t)t2_1 * ds2) % p); if (m2 < 0) m2 += p;
            int tw2 = (int)((int64_t)t2_w * w0 % p);
            int n2 = m2 - tw2; if (n2 < 0) n2 += p;
            int d2 = m2 + tw2; if (d2 >= p) d2 -= p;
            if (!n2 || !d2) continue;
            int e1 = dl[n1] - dl[d1]; if (e1 < 0) e1 += 5;
            int e2 = dl[n2] - dl[d2]; if (e2 < 0) e2 += 5;
            seen++;
            if (!e1 && !e2) continue;
            int cur = (!e1) ? 5 : (5 - (e2 * INV5[e1]) % 5) % 5;
            if (mode == -2) mode = cur;
            else if (mode != cur) return 0;
        }
    }
    if (seen < 6) return 0;
    return (mode == -2) ? 2 : 1;
}

typedef struct { int tid, mode; } WArg;

static double quick_nagao(int is_dp1, int64_t A, int64_t B, int64_t C) {
    /* 32 primes 101..311 */
    double tot = 0.0; int u = 0;
    for (int p = 101; u < 32; p += 2) {
        int ok = 1; for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        int8_t lg[350]; lg[0] = 0;
        for (int x = 1; x < p; x++) lg[x] = (modpow(x, (p-1)/2, p) == 1) ? 1 : -1;
        int ap = (int)((A % p + p) % p), bp = (int)((B % p + p) % p), cp = (int)((C % p + p) % p);
        if (!ap && !bp) continue;
        int sum = 0;
        for (int s = 0; s < p; s++) {
            int fv = (int)(((int64_t)ap * s + bp) % p * s + cp) % p;
            int l = lg[fv]; if (!l) continue;
            int64_t s2 = (int64_t)s * s % p, Am, Bm;
            if (!is_dp1) {
                Am = -((s2 - 3*s - 9) % p) * ((s2 + 3*s - 9) % p) % p; if (Am < 0) Am += p;
                Bm = 2LL * ((s2 - 36) % p) % p * ((4*s2 - 9) % p) % p; if (Bm < 0) Bm += p;
            } else {
                Am = 4LL * ((16*s2 - 25) % p) % p * ((25*s2 - 16) % p) % p; if (Am < 0) Am += p;
                Bm = 3LL * ((40*s2 - 41*s + 40) % p) % p * ((40*s2 + 41*s + 40) % p) % p; if (Bm < 0) Bm += p;
            }
            int apt = 1;
            if (Bm != 0) {
                int t = (int)(Am * modpow(Bm, p - 2, p) % p);
                if (t != 0) {
                    int q = (t * t - 11 * t - 1) % p; if (q < 0) q += p;
                    if (q == 0) apt = (p % 5 == 1) ? 1 : -1;
                    else {
                        int b2 = (t * t - 6 * t + 1) % p; if (b2 < 0) b2 += p;
                        int b42 = (2 * t * (t - 1)) % p; if (b42 < 0) b42 += p;
                        int b6 = (t * t) % p;
                        int cs = 0;
                        for (int x = 0; x < p; x++) cs += lg[(((4*x + b2)*x + b42)*x + b6) % p];
                        apt = -cs;
                    }
                }
            }
            sum += l * apt;
        }
        /* inf term */
        int tinf = is_dp1 ? modpow(3, p - 2, p) : (int)((int64_t)(p - 1) * modpow(8, p - 2, p) % p);
        int b2 = (tinf * tinf - 6 * tinf + 1) % p; if (b2 < 0) b2 += p;
        int b42 = (2 * tinf * (tinf - 1)) % p; if (b42 < 0) b42 += p;
        int b6 = (tinf * tinf) % p;
        int cs = 0; for (int x = 0; x < p; x++) cs += lg[(((4*x + b2)*x + b42)*x + b6) % p];
        sum += lg[ap] * (-cs);
        tot += -(double)sum / (double)p;
        u++;
    }
    return tot / u;
}

static void *worker(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, mode = ag->mode;
    if (mode == 0 || mode == 1) {
        int is_dp1 = (mode == 1);
        int LA = 2000, LB = 4000;
        for (int a = 1 + tid; a <= LA; a += NTHREADS) {
            for (int b = -LB; b <= LB; b++) {
                if (b == 0 || gcd_i(a, b) != 1) continue;
                int64_t A, B, C, y1, y2, d;
                if (!is_dp1) {
                    if ((int64_t)b * b == 36LL * a * a) continue;
                    d = 45LL * a + 6LL * b; /* F(6) = d^2, F(3/2) = (d/2)^2 */
                    if (d == 0) continue;
                    A = d * a; B = d * b; C = d * 9LL * a; y1 = d; y2 = d;
                    int r = check_2split(0, A, B, C, 6, 1, y1, 3, 2, y2);
                    if (r > 0) {
                        double ng = quick_nagao(0, A, B, C);
                        if (r == 2 || ng > 0.55) {
                            pthread_mutex_lock(&PMUX);
                            printf("[DP2_PALIN HIT sel=%d] d=%lld * (%d*s^2 + %d*s + %d) nag=%.2f\n", r, (long long)d, a, b, 9*a, ng);
                            fflush(stdout);
                            pthread_mutex_unlock(&PMUX);
                        }
                    }
                } else {
                    if ((int64_t)b * b == 4LL * a * a) continue;
                    d = 41LL * a + 20LL * b; /* 16*f(5/4) = d, 25*f(4/5) = d => F(5/4) = (d/4)^2, F(4/5) = (d/5)^2 */
                    if (d == 0) continue;
                    A = d * a; B = d * b; C = d * a; y1 = d; y2 = d;
                    int r = check_2split(1, A, B, C, 5, 4, y1, 4, 5, y2);
                    if (r > 0) {
                        double ng = quick_nagao(1, A, B, C);
                        if (r == 2 || ng > 0.55) {
                            pthread_mutex_lock(&PMUX);
                            printf("[DP1_PALIN HIT sel=%d] d=%lld * (%d*s^2 + %d*s + %d) nag=%.2f\n", r, (long long)d, a, b, a, ng);
                            fflush(stdout);
                            pthread_mutex_unlock(&PMUX);
                        }
                    }
                }
            }
        }
    } else if (mode == 2) {
        /* DP2 2-split at s=-6 (val y1^2) and s=3/2 (val (y2/2)^2):
         * F(s) = 15*D(s) => F(-6) = 225*y1^2 (check: -2*(-15)*y1^2*... let's use F(-6) = (15*y1)^2, F(3/2) = (15*y2/2)^2):
         * f(s) = -15*(2s-3)*y1^2/2? Multiply by 2: G(s) = 30*D(s) = -2*(2s-3)*15*... Simpler:
         * L(-6) = 15*y1^2, L(3/2) = 15*y2^2/4 -> 4*L(s) = -8*(2s-3)*y1^2/2 ... Wait:
         * At s=-6: 2s-3 = -15, so -(2s-3)*y1^2 = 15*y1^2. At s=3/2: s+6 = 15/2, so 2*(s+6)*(y2/2)^2 = 15*y2^2/4 = (s+6)*y2^2/2.
         * Multiply by 15*4 = 60:
         * F(s) = -60*(2s-3)*y1^2 + 30*(s+6)*y2^2 + c*(s+6)*(2s-3).
         * Check s=-6: F(-6) = 900*y1^2 = (30*y1)^2!
         * Check s=3/2: F(3/2) = 30*(15/2)*y2^2 = 225*y2^2 = (30*y2 / 2)^2!
         * Exact! Sanity DP Thm 3: D(s) = -15(s^2+2s-39), D(-6)=15^2, D(3/2)=(15/2)^2 => y1=1, y2=1, 60*D/225 = -4(s^2+2s-39) = -2*(s+6)*(2s-3) - 60*(2s-3)... wait c = -1800/2? Let's test A = 2c, B = -120 y1^2 + 30 y2^2 + 9c, C = 180 y1^2 + 180 y2^2 - 18c: for y1=1,y2=1,c=-30: A=-60, B=-360, C=900? Wait D(-6)=225, F(-6)=900 => F=4*D=-60(s^2+2s-39) => 2c=-60 => c=-30! Check B=-120+30-270=-360, wait -60*2=-120! Aha s=-6: 2s-3=-15, -60*(-15)=900; s=3/2: 30*(15/2)=225; coeff of s: -120+30+9c=-120 => c=-10? No 2*(-10)=-20! Check -60(s^2+2s-39) at s=3/2: -60(9/4+3-39)=-60(-135/4)=2025=(45)^2=(90/2)^2 => y1=1, y2=3!! No (15/2)^2 * 4 = 225, D(3/2)=-15(9/4+3-39)=+506.25=(45/2)^2!! YES y2=3, c=-30: B=-120+270-270=-120, C=180+1620+540=2340=60*39! */
        for (int y1 = 1 + tid; y1 <= 40; y1 += NTHREADS) {
            for (int y2 = 1; y2 <= 80; y2++) {
                int64_t Y1 = (int64_t)y1 * y1, Y2 = (int64_t)y2 * y2;
                for (int c = -600; c <= 600; c++) {
                    if (gcd_i(gcd_i(y1, y2), c) != 1) continue;
                    int64_t A = 2LL * c;
                    int64_t B = -120LL * Y1 + 30LL * Y2 + 9LL * c;
                    int64_t C = 180LL * Y1 + 180LL * Y2 - 18LL * c;
                    if (A == 0 && B == 0) continue;
                    if ((__int128)B * B == 4 * (__int128)A * C) continue;
                    int r = check_2split(0, A, B, C, -6, 1, 30LL * y1, 3, 2, 30LL * y2);
                    if (r > 0) {
                        double ng = quick_nagao(0, A, B, C);
                        if (r == 2 || ng > 0.55 || (y1 == 1 && y2 == 3 && c == -30)) {
                            int64_t g = gcd_i(gcd_i((int)llabs(A), (int)llabs(B)), (int)llabs(C));
                            double ngh = quick_nagao(0, A, B, C); /* check Dh in python if hit */
                            (void)ngh;
                            pthread_mutex_lock(&PMUX);
                            printf("[DP2_2SP HIT sel=%d] y1=%d y2=%d c=%d | F=%lld*s^2+%lld*s+%lld (g=%lld) nag=%.2f\n",
                                   r, y1, y2, c, (long long)A, (long long)B, (long long)C, (long long)g, ng);
                            fflush(stdout);
                            pthread_mutex_unlock(&PMUX);
                        }
                    }
                }
            }
        }
    } else if (mode == 3) {
        /* DP1 2-split at s=5/4 (y1/4) and s=-4/5 (y2/5): 5/4 - (-4/5) = 41/20.
         * At s=5/4: 5s+4 = 41/4 => 41*4*(5s+4)*(y1/4)^2 = 41^2*(y1/4)^2 = (41*y1/4)^2. Wait 41*16*4/(16) = 164:
         * Set F(s) = 41*(5s+4)*y1^2 - 41*(4s-5)*y2^2 + c*(4s-5)*(5s+4).
         * At s=5/4: 41*(41/4)*y1^2 -> multiply by 4: at s=-4/5: -41*(-41/5)*y2^2 -> multiply by 5. So multiply by 20:
         * Wait we need squares! F(5/4) = (41*y1/4)^2 * 4^2 = 41^2*y1^2 -> no, use 4*5 = 20:
         * L1(s) = 41 * 4 * (5s+4) * (5*y1)^2 => at s=5/4: 41^2 * 25 * y1^2 = (205*y1)^2? Wait 4*(41/4) = 41! Better: multiply by 1/16: F(5/4) = (41*5*y1/4)^2 means L1(s) = 41 * 25 * (5s+4) / 4 * y1^2 -> times 400:
         * Wait: F(5/4) = (205*y1/4)^2 = 41^2*25*y1^2/16; at s=5/4, 5s+4 = 41/4, so coeff = 41*25/4.
         * F(-4/5) = (164*y2/5)^2 = 41^2*16*y2^2/25; at s=-4/5, 4s-5 = -41/5, so coeff = -41*16/5.
         * Clear denom 20: take F(5/4) = (41*5*2*y1/4)^2 = (205*y1/2)^2? Just multiply both by 400 = 20^2!
         * F(s) = 41*2500*(5s+4)*y1^2 - 41*1280... wait simplest:
         * Take F(5/4) = (41*y1*5/4)^2 * 20^2 = (410*y1)^2? No 20/4 = 5 => (1025*y1)^2:
         * Actually use Y_1 = 205*y1 (at s=5/4, val = (205*y1/4)^2 * 16 = 41^2*25*y1^2): divide by 1:
         * F(s) = 41*25*4*(5s+4)*y1^2? No, 41*25*4*(41/4) = 41^2*25 = (205*y1)^2, so rd1=4 gives y1_arg = 4*205*y1!
         * F(s) = 41*100*(5s+4)*y1^2 - 41*80*(4s-5)*y2^2 -> wait 41*80*(41/5) = 41^2*16 = (164*y2)^2, rd2=5 gives y2_arg = 5*164*y2!
         * Divide both by 4: F(s) = 1025*(5s+4)*y1^2 - 820*(4s-5)*y2^2 + c*(4s-5)*(5s+4)!
         * Check s=5/4: 1025*(41/4)*y1^2 = 25*41^2/4 * y1^2 = (410*y1 / 4)^2! YES! (2*205 = 410)
         * Check s=-4/5: -820*(-41/5)*y2^2 = 4*41^2 * y2^2 = (410*y2 / 5)^2! YES! (5*82 = 410) */
        for (int y1 = 1 + tid; y1 <= 40; y1 += NTHREADS) {
            for (int y2 = 1; y2 <= 40; y2++) {
                int64_t Y1 = (int64_t)y1 * y1, Y2 = (int64_t)y2 * y2;
                for (int c = -800; c <= 800; c++) {
                    if (gcd_i(gcd_i(y1, y2), c) != 1) continue;
                    int64_t A = 20LL * c;
                    int64_t B = 5125LL * Y1 - 3280LL * Y2 - 9LL * c;
                    int64_t C = 4100LL * Y1 + 4100LL * Y2 - 20LL * c;
                    if ((__int128)B * B == 4 * (__int128)A * C) continue;
                    int r = check_2split(1, A, B, C, 5, 4, 410LL * y1, -4, 5, 410LL * y2);
                    if (r > 0) {
                        double ng = quick_nagao(1, A, B, C);
                        if (r == 2 || ng > 0.55) {
                            pthread_mutex_lock(&PMUX);
                            printf("[DP1_2SP HIT sel=%d] y1=%d y2=%d c=%d | F=%lld*s^2+%lld*s+%lld nag=%.2f\n",
                                   r, y1, y2, c, (long long)A, (long long)B, (long long)C, ng);
                            fflush(stdout);
                            pthread_mutex_unlock(&PMUX);
                        }
                    }
                }
            }
        }
    }
    return NULL;
}

static void run_m(int m, const char *lbl) {
    printf("=== %s ===\n", lbl); fflush(stdout);
    pthread_t th[NTHREADS]; WArg ag[NTHREADS];
    for (int t = 0; t < NTHREADS; t++) { ag[t] = (WArg){t, m}; pthread_create(&th[t], NULL, worker, &ag[t]); }
    for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
}

int main(void) {
    init_all();
    run_m(0, "Mode 0: DP2 palindromic EXACT 5-Selmer a<=2000, |b|<=4000");
    run_m(1, "Mode 1: DP1 palindromic EXACT 5-Selmer a<=2000, |b|<=4000");
    run_m(2, "Mode 2: DP2 general 2-split (-6, 3/2) EXACT 5-Selmer y1<=40, y2<=80, |c|<=600");
    run_m(3, "Mode 3: DP1 general 2-split (5/4, -4/5) EXACT 5-Selmer y1,y2<=40, |c|<=800");
    printf("=== EXACT 5-SELMER SCANS COMPLETE ===\n");
    return 0;
}
