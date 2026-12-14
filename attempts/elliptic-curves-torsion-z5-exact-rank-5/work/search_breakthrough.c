/*
 * Targeted breakthrough scan on 12 cores:
 *  Mode 0: Exact 5-Selmer scan of x = r*t K3 twists F_r(t) = r^2*t^2 + 2r(2r^2-3r+1)t + (r-1)^2
 *          for r = rn/rd (|rn|, rd <= 500, gcd=1), reaching |b| ~ 5e8, searching for rank >= 2 K3!
 *  Mode 1: Eroshkin (2020) (Z/2Z)^3 4-twist genus-1 scan Y^2 = d*(T^4 - r*T^2 + 4), r = rn/rd (|rn|,rd <= 280),
 *          checking r_{d(z-r)} + r_{d(z+4)(z-r)} + r_{d(z-4)(z-r)} + r_{d(z^2-16)(z-r)} (hit >= 2 => C(Z/5Z) >= 6!).
 *  Mode 2: DP Thm 2 (Z/2Z)^3 4-twist genus-1 scan adjoining sqrt(d*(u - r)), |rn|,rd <= 280 (hit >= 2 => C(Z/5Z) >= 6!).
 *  Mode 3: DP Thm 1 (Z/2Z)^3 4-twist genus-1 scan adjoining sqrt(d*(u - r)), |rn|,rd <= 280 (hit >= 2 => C(Z/5Z) >= 6!).
 *  Mode 4: Palindromic s-line twists d*(a*s^2 + b*s + 9*a) on DP2 (s -> 9/s invariance), 1<=a<=250, 1<=b<=1000.
 *  Mode 5: Palindromic s-line twists d*(a*s^2 + b*s + a) on DP1 (s -> 1/s invariance), 1<=a<=250, 1<=b<=1000.
 *  Mode 6: DP2 h=sq m-line (u=(m^2-10)/6, h~ = 2*(5-3u) = 20 - m^2) pinned twists d*(a*m^2 + b*m + c), 1<=a<=20, |b|,|c|<=85.
 *  Mode 7: DP1 h=sq m-line (u=80/(41-m^2), h~ = u(41u+80)) pinned twists d*(a*m^2 + b*m + c), 1<=a<=20, |b|,|c|<=85.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <pthread.h>

#define NP5 24
#define NN 64
#define MAXP 600
#define NTHREADS 12

static int P5[NP5], TROOTS[NP5][2];
static int16_t SQTAB[NP5][MAXP];
static int8_t DLOG5[NP5][MAXP];

static int PN[NN];
static int8_t LEG[NN][MAXP];
static int8_t AP_T[NN][MAXP];

/* 4-twist arrays: index k in 0..3 */
static int8_t AP_ERO4[4][NN][MAXP], AP_ERO4_INF[4][NN];
static int8_t AP_DP2U4[4][NN][MAXP], AP_DP2U4_INF[4][NN];
static int8_t AP_DP1U4[4][NN][MAXP], AP_DP1U4_INF[4][NN];

/* s-line and m-line arrays (pair: twist and twist*htilde) */
static int8_t AP_DP2S[2][NN][MAXP], AP_DP2S_INF[2][NN];
static int8_t AP_DP1S[2][NN][MAXP], AP_DP1S_INF[2][NN];
static int8_t AP_DP2M[2][NN][MAXP], AP_DP2M_INF[2][NN];
static int8_t AP_DP1M[2][NN][MAXP], AP_DP1M_INF[2][NN];

static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;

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

static int64_t sqfree128(__int128 x) {
    if (x == 0) return 0;
    int neg = (x < 0); if (neg) x = -x;
    if (x > ((__int128)1 << 60)) return neg ? -999999999LL : 999999999LL;
    int64_t v = (int64_t)x, o = 1;
    for (int64_t d = 2; d * d <= v; d++) {
        int c = 0; while (v % d == 0) { v /= d; c ^= 1; }
        if (c) o *= d;
    }
    if (v > 1) o *= v;
    return neg ? -o : o;
}

static inline int mod128(__int128 x, int p) {
    int r = (int)(x % p);
    return r < 0 ? r + p : r;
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
        /* 1. Eroshkin z-line: t = -(z^3 - 8z^2 + 24z - 36) / (12 z (z - 5)), mults {1, z+4, z-4, z^2-16} */
        /* At z=oo: t=oo => ap=1. Degs of mult*(z-r): {1, 2, 2, 3}. Even deg contributes lc*ap_inf. */
        AP_ERO4_INF[0][nc] = 0; AP_ERO4_INF[1][nc] = 1; AP_ERO4_INF[2][nc] = 1; AP_ERO4_INF[3][nc] = 0;
        for (int z = 0; z < p; z++) {
            int64_t A = -((int64_t)z*z*z - 8LL*z*z + 24LL*z - 36) % p; if (A < 0) A += p;
            int64_t B = 12LL * z % p * (z - 5 + p) % p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            int8_t lp = LEG[nc][(z + 4) % p], lm = LEG[nc][(z - 4 + p) % p];
            AP_ERO4[0][nc][z] = ap;
            AP_ERO4[1][nc][z] = (int8_t)(ap * lp);
            AP_ERO4[2][nc][z] = (int8_t)(ap * lm);
            AP_ERO4[3][nc][z] = (int8_t)(ap * lp * lm);
        }
        /* 2. DP2 u-line: t = (5 - 9u^2)/(90(u^2 - 1)), mults {1, 2(3u+5), 2(5-3u), (3u+5)(5-3u)} */
        int t_inf_2u = (int)((int64_t)(p - 1) * modpow(10, p - 2, p) % p);
        int8_t ap_2ui = AP_T[nc][t_inf_2u];
        AP_DP2U4_INF[0][nc] = 0;
        AP_DP2U4_INF[1][nc] = (int8_t)(LEG[nc][6 % p] * ap_2ui);
        AP_DP2U4_INF[2][nc] = (int8_t)(LEG[nc][p - 6] * ap_2ui);
        AP_DP2U4_INF[3][nc] = 0;
        for (int u = 0; u < p; u++) {
            int64_t u2 = (int64_t)u * u % p;
            int64_t A = (5 - 9 * u2) % p; if (A < 0) A += p;
            int64_t B = 90LL * (u2 - 1 + p) % p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            int8_t l1 = LEG[nc][(6 * u + 10) % p];
            int8_t l2 = LEG[nc][((10 - 6 * u) % p + p) % p];
            AP_DP2U4[0][nc][u] = ap;
            AP_DP2U4[1][nc][u] = (int8_t)(ap * l1);
            AP_DP2U4[2][nc][u] = (int8_t)(ap * l2);
            AP_DP2U4[3][nc][u] = (int8_t)(ap * l1 * l2);
        }
        /* 3. DP1 u-line: t = (u^2 - 4)/(3(u^2 - 1)), mults {1, u(41u-80), u(41u+80), (41u-80)(41u+80)} */
        int t_inf_1u = modpow(3, p - 2, p);
        int8_t ap_1ui = AP_T[nc][t_inf_1u];
        /* Degs of mult*(u-r): {1, 3, 3, 3} -> all odd! */
        for (int k = 0; k < 4; k++) AP_DP1U4_INF[k][nc] = 0;
        (void)ap_1ui;
        for (int u = 0; u < p; u++) {
            int64_t u2 = (int64_t)u * u % p;
            int64_t A = (u2 - 4 + p) % p;
            int64_t B = 3LL * (u2 - 1 + p) % p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            int8_t lu = LEG[nc][u];
            int8_t lm = LEG[nc][((41 * u - 80) % p + p) % p];
            int8_t lp = LEG[nc][(41 * u + 80) % p];
            AP_DP1U4[0][nc][u] = ap;
            AP_DP1U4[1][nc][u] = (int8_t)(ap * lu * lm);
            AP_DP1U4[2][nc][u] = (int8_t)(ap * lu * lp);
            AP_DP1U4[3][nc][u] = (int8_t)(ap * lm * lp);
        }
        /* 4. DP2 s-line */
        int8_t ap_d2si = AP_T[nc][(int)((int64_t)(p - 1) * modpow(8, p - 2, p) % p)];
        AP_DP2S_INF[0][nc] = ap_d2si;
        AP_DP2S_INF[1][nc] = (int8_t)(LEG[nc][5] * ap_d2si);
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A = -((s2 - 3*s - 9) % p) * ((s2 + 3*s - 9) % p) % p; if (A < 0) A += p;
            int64_t B = 2LL * ((s2 - 36) % p) % p * ((4*s2 - 9) % p) % p; if (B < 0) B += p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_DP2S[0][nc][s] = ap;
            AP_DP2S[1][nc][s] = (int8_t)(LEG[nc][(int)(5LL * (s2 + 9) % p)] * ap);
        }
        /* 5. DP1 s-line */
        int8_t ap_d1si = AP_T[nc][modpow(3, p - 2, p)];
        AP_DP1S_INF[0][nc] = ap_d1si;
        AP_DP1S_INF[1][nc] = (int8_t)(LEG[nc][41 % p] * ap_d1si);
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A = 4LL * ((16*s2 - 25) % p) % p * ((25*s2 - 16) % p) % p; if (A < 0) A += p;
            int64_t B = 3LL * ((40*s2 - 41*s + 40) % p) % p * ((40*s2 + 41*s + 40) % p) % p; if (B < 0) B += p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_DP1S[0][nc][s] = ap;
            AP_DP1S[1][nc][s] = (int8_t)(LEG[nc][(int)(41LL * (s2 + 1) % p)] * ap);
        }
        /* 6. DP2 m-line (h = 2(3u+5) = m^2 => u = (m^2 - 10)/6, h~ = 20 - m^2) */
        int8_t ap_d2mi = ap_2ui;
        AP_DP2M_INF[0][nc] = ap_d2mi;
        AP_DP2M_INF[1][nc] = (int8_t)(LEG[nc][p - 1] * ap_d2mi);
        int inv6 = modpow(6, p - 2, p);
        for (int m = 0; m < p; m++) {
            int64_t m2 = (int64_t)m * m % p;
            int64_t u = (m2 - 10 + p) * inv6 % p;
            int64_t u2 = u * u % p;
            int64_t A = (5 - 9 * u2) % p; if (A < 0) A += p;
            int64_t B = 90LL * (u2 - 1 + p) % p;
            int8_t ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            AP_DP2M[0][nc][m] = ap;
            AP_DP2M[1][nc][m] = (int8_t)(LEG[nc][(20 - m2 + p) % p] * ap);
        }
        /* 7. DP1 m-line (h = u(41u-80) = (m*u)^2 => u = 80/(41 - m^2), h~ = 41*u^2 + 80*u ~ 82 - m^2) */
        int8_t ap_d1mi = AP_T[nc][(int)(4LL * modpow(3, p - 2, p) % p)]; /* m=oo => u=0 => t=4/3 */
        AP_DP1M_INF[0][nc] = ap_d1mi;
        AP_DP1M_INF[1][nc] = (int8_t)(LEG[nc][p - 1] * ap_d1mi);
        for (int m = 0; m < p; m++) {
            int64_t m2 = (int64_t)m * m % p;
            int64_t denm = (41 - m2 + p) % p;
            int8_t ap;
            if (denm == 0) ap = AP_T[nc][modpow(3, p - 2, p)];
            else {
                int64_t u = 80LL * modpow(denm, p - 2, p) % p;
                int64_t u2 = u * u % p;
                int64_t A = (u2 - 4 + p) % p;
                int64_t B = 3LL * (u2 - 1 + p) % p;
                ap = (B == 0) ? 1 : AP_T[nc][(int)(A * modpow(B, p - 2, p) % p)];
            }
            AP_DP1M[0][nc][m] = ap;
            AP_DP1M[1][nc][m] = (int8_t)(LEG[nc][(82 - m2 + 2 * p) % p] * ap);
        }
        nc++;
    }
}

/* Mode 0: F_r(t) for r = rn/rd */
static void *w_mode0(void *arg) {
    int tid = *(int *)arg;
    int R = 500;
    for (int rd = 1 + tid; rd <= R; rd += NTHREADS) {
        for (int rn = -R; rn <= R; rn++) {
            if (rn == 0 || rn == rd || gcd64(rn, rd) != 1) continue;
            /* Clear rd^3: multiply by rd^4 => u = rn*rd, v = (rn - rd)*rd,
             * b = 2*rn*(2*rn^2 - 3*rn*rd + rd^2)*rd */
            __int128 u = (__int128)rn * rd;
            __int128 v = (__int128)(rn - rd) * rd;
            __int128 b = 2 * (__int128)rn * (2 * (__int128)rn * rn - 3 * (__int128)rn * rd + (__int128)rd * rd) * rd;
            int seen = 0, ok = 1;
            for (int i = 0; i < NP5; i++) {
                int p = P5[i];
                int up = mod128(u, p), vp = mod128(v, p), bp = mod128(b, p);
                if (!up || !vp) continue;
                int64_t u2 = (int64_t)up * up % p, v2 = (int64_t)vp * vp % p;
                for (int ri = 0; ri < 2; ri++) {
                    int t0 = TROOTS[i][ri];
                    int w0 = SQTAB[i][(int)(((u2 * t0 + bp) % p * t0 + v2) % p)];
                    if (w0 <= 0) continue;
                    int n0 = (int)((2 * v2 + (int64_t)bp * t0 - 2LL * vp * w0) % p); if (n0 < 0) n0 += p;
                    int d0 = (int)((2 * v2 + (int64_t)bp * t0 + 2LL * vp * w0) % p); if (d0 < 0) d0 += p;
                    int n1 = (int)((2 * u2 * t0 + bp - 2LL * up * w0) % p); if (n1 < 0) n1 += p;
                    int d1 = (int)((2 * u2 * t0 + bp + 2LL * up * w0) % p); if (d1 < 0) d1 += p;
                    if (!n0 || !d0 || !n1 || !d1) continue;
                    if (DLOG5[i][n0] != DLOG5[i][d0] || DLOG5[i][n1] != DLOG5[i][d1]) { ok = 0; break; }
                    seen++;
                }
                if (!ok) break;
            }
            if (ok && seen >= 4) {
                pthread_mutex_lock(&PMUX);
                printf("[MODE0 SEL5=2 K3!!] r = %d/%d (seen=%d)\n", rn, rd, seen);
                fflush(stdout);
                pthread_mutex_unlock(&PMUX);
            }
        }
    }
    return NULL;
}

typedef struct { int tid, which; } WArg;

/* Modes 1, 2, 3: 4-twist (Z/2Z)^3 genus-1 scan on r = rn/rd */
static void *w_4twist(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, which = ag->which;
    const char *nm = (which == 1) ? "ERO_4TW" : (which == 2) ? "DP2U_4TW" : "DP1U_4TW";
    int8_t (*arr)[NN][MAXP] = (which == 1) ? AP_ERO4 : (which == 2) ? AP_DP2U4 : AP_DP1U4;
    int8_t (*ainf)[NN] = (which == 1) ? AP_ERO4_INF : (which == 2) ? AP_DP2U4_INF : AP_DP1U4_INF;
    int roots[4], nr;
    if (which == 1) { roots[0] = 0; roots[1] = 5; nr = 2; }
    else if (which == 2) { roots[0] = 1; roots[1] = -1; nr = 2; }
    else { roots[0] = 2; roots[1] = -2; roots[2] = 1; roots[3] = -1; nr = 4; }
    int R = 260;
    for (int rd = 1 + tid; rd <= R; rd += NTHREADS) {
        int start_rn = (which == 1) ? -R : 0; /* u -> -u symmetry on DP2 and DP1! */
        for (int rn = start_rn; rn <= R; rn++) {
            if (gcd64(rn, rd) != 1) continue;
            if (which == 1 && rd == 1 && (rn == 0 || rn == 4 || rn == -4 || rn == 5)) continue;
            if (which == 2 && ((rd == 1 && rn == 1) || (rd == 3 && rn == 5))) continue;
            if (which == 3 && ((rd == 1 && (rn == 0 || rn == 1 || rn == 2)) || (rd == 41 && rn == 80))) continue;
            /* Collect candidate squarefree-equiv multipliers d from pinning each of the 4 twists at each root (plus oo for deg-even) */
            __int128 dcands[20]; int nd = 0;
            if (which == 1) {
                dcands[nd++] = rd; /* z-r or (z+-4)(z-r) at z=oo */
                for (int ri = 0; ri < nr; ri++) {
                    int64_t z0 = roots[ri];
                    __int128 lin = ((__int128)z0 * rd - rn) * rd;
                    if (lin == 0) continue;
                    dcands[nd++] = lin;
                    dcands[nd++] = lin * (z0 + 4);
                    dcands[nd++] = lin * (z0 - 4);
                    dcands[nd++] = lin * (z0 * z0 - 16);
                }
            } else if (which == 2) {
                dcands[nd++] = 6 * rd;
                dcands[nd++] = -6 * rd;
                for (int ri = 0; ri < nr; ri++) {
                    int64_t u0 = roots[ri];
                    __int128 lin = ((__int128)u0 * rd - rn) * rd;
                    if (lin == 0) continue;
                    dcands[nd++] = lin;
                    dcands[nd++] = lin * (6 * u0 + 10);
                    dcands[nd++] = lin * (10 - 6 * u0);
                    dcands[nd++] = lin * (6 * u0 + 10) * (10 - 6 * u0);
                }
            } else {
                for (int ri = 0; ri < nr; ri++) {
                    int64_t u0 = roots[ri];
                    __int128 lin = ((__int128)u0 * rd - rn) * rd;
                    if (lin == 0) continue;
                    dcands[nd++] = lin;
                    dcands[nd++] = lin * u0 * (41 * u0 - 80);
                    dcands[nd++] = lin * u0 * (41 * u0 + 80);
                    dcands[nd++] = lin * (41 * u0 - 80) * (41 * u0 + 80);
                }
            }
            /* Compute raw 16-prime sums for all 4 twists of (rd*x - rn) */
            double raw[4][16];
            for (int i = 0; i < 16; i++) {
                int p = PN[i];
                int a0 = rd % p, b0 = mod128(-rn, p);
                const int8_t *lg = LEG[i];
                int s0 = lg[a0] * ainf[0][i], s1 = lg[a0] * ainf[1][i];
                int s2 = lg[a0] * ainf[2][i], s3 = lg[a0] * ainf[3][i];
                const int8_t *v0 = arr[0][i], *v1 = arr[1][i], *v2 = arr[2][i], *v3 = arr[3][i];
                int val = b0;
                for (int x = 0; x < p; x++) {
                    int8_t lv = lg[val];
                    s0 += lv * v0[x]; s1 += lv * v1[x]; s2 += lv * v2[x]; s3 += lv * v3[x];
                    val += a0; if (val >= p) val -= p;
                }
                double invp = -1.0 / (double)p;
                raw[0][i] = s0 * invp; raw[1][i] = s1 * invp; raw[2][i] = s2 * invp; raw[3][i] = s3 * invp;
            }
            /* Test each candidate d */
            int64_t seen_d[20]; int nseen = 0;
            for (int di = 0; di < nd; di++) {
                int64_t ds = sqfree128(dcands[di]);
                if (ds != 999999999LL && ds != -999999999LL) {
                    int dup = 0;
                    for (int si = 0; si < nseen; si++) if (seen_d[si] == ds) { dup = 1; break; }
                    if (dup) continue;
                    seen_d[nseen++] = ds;
                }
                double t1 = 0.0; int u1 = 0;
                double mx1 = -9.0;
                double part1[4] = {0};
                for (int i = 0; i < 16; i++) {
                    int p = PN[i];
                    int dm = mod128(dcands[di], p);
                    if (!dm) continue;
                    int ld = LEG[i][dm];
                    for (int k = 0; k < 4; k++) part1[k] += ld * raw[k][i];
                    u1++;
                }
                if (u1 < 12) continue;
                for (int k = 0; k < 4; k++) { part1[k] /= u1; t1 += part1[k]; if (part1[k] > mx1) mx1 = part1[k]; }
                if (t1 > 1.35 || mx1 > 0.72) {
                    double part2[4] = {0}; int u2 = 0;
                    for (int i = 0; i < NN; i++) {
                        int p = PN[i];
                        int dm = mod128(dcands[di], p);
                        if (!dm) continue;
                        int ld = LEG[i][dm];
                        int a0 = rd % p, b0 = mod128(-rn, p);
                        const int8_t *lg = LEG[i];
                        int s0 = lg[a0] * ainf[0][i], s1 = lg[a0] * ainf[1][i];
                        int s2 = lg[a0] * ainf[2][i], s3 = lg[a0] * ainf[3][i];
                        const int8_t *v0 = arr[0][i], *v1 = arr[1][i], *v2 = arr[2][i], *v3 = arr[3][i];
                        int val = b0;
                        for (int x = 0; x < p; x++) {
                            int8_t lv = lg[val];
                            s0 += lv * v0[x]; s1 += lv * v1[x]; s2 += lv * v2[x]; s3 += lv * v3[x];
                            val += a0; if (val >= p) val -= p;
                        }
                        double invp = -(double)ld / (double)p;
                        part2[0] += s0 * invp; part2[1] += s1 * invp; part2[2] += s2 * invp; part2[3] += s3 * invp;
                        u2++;
                    }
                    if (u2 < 45) continue;
                    double tot2 = 0.0; int hi = 0;
                    for (int k = 0; k < 4; k++) { part2[k] /= u2; tot2 += part2[k]; if (part2[k] > 0.65) hi++; }
                    if (tot2 > 1.55 || hi >= 2) {
                        pthread_mutex_lock(&PMUX);
                        printf("[%s] r=%d/%d d=%lld | parts=(%.2f, %.2f, %.2f, %.2f) | SUM=%.2f (hi=%d)\n",
                               nm, rn, rd, (long long)ds, part2[0], part2[1], part2[2], part2[3], tot2, hi);
                        fflush(stdout);
                        pthread_mutex_unlock(&PMUX);
                    }
                }
            }
        }
    }
    return NULL;
}

/* Modes 4, 5: Palindromic s-line twists */
static void *w_palin(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, which = ag->which;
    const char *nm = (which == 4) ? "DP2_PALIN" : "DP1_PALIN";
    int8_t (*arr)[NN][MAXP] = (which == 4) ? AP_DP2S : AP_DP1S;
    int8_t (*ainf)[NN] = (which == 4) ? AP_DP2S_INF : AP_DP1S_INF;
    int cfac = (which == 4) ? 9 : 1;
    int64_t rn[2] = { (which == 4) ? -6 : 5, (which == 4) ? 3 : 4 };
    int64_t rd[2] = { (which == 4) ? 1 : 4, (which == 4) ? 2 : 5 };
    int LA = 220, LB = 900;
    for (int a = 1 + tid; a <= LA; a += NTHREADS) {
        int c = cfac * a;
        for (int b = 1; b <= LB; b++) {
            if (gcd64(a, b) != 1) continue;
            if ((int64_t)b * b == 4LL * a * c) continue;
            double raw0[14], raw1[14];
            for (int i = 0; i < 14; i++) {
                int p = PN[i];
                int a0 = a % p, b0 = b % p, c0 = c % p;
                const int8_t *lg = LEG[i], *v0 = arr[0][i], *v1 = arr[1][i];
                int s0 = lg[a0] * ainf[0][i], s1 = lg[a0] * ainf[1][i];
                int val = c0, step = (a0 + b0) % p, step2 = (2 * a0) % p;
                for (int x = 0; x < p; x++) {
                    int8_t lv = lg[val];
                    s0 += lv * v0[x]; s1 += lv * v1[x];
                    val += step; if (val >= p) val -= p;
                    step += step2; if (step >= p) step -= p;
                }
                raw0[i] = -(double)s0 / p; raw1[i] = -(double)s1 / p;
            }
            for (int ri = 0; ri < 2; ri++) {
                int64_t dv = (int64_t)a * rn[ri] * rn[ri] + (int64_t)b * rn[ri] * rd[ri] + (int64_t)c * rd[ri] * rd[ri];
                if (dv == 0) continue;
                int64_t dlist[2] = { dv, dv * ((which == 4) ? 5 * (rn[ri]*rn[ri] + 9*rd[ri]*rd[ri]) : 41 * (rn[ri]*rn[ri] + rd[ri]*rd[ri])) };
                for (int di = 0; di < 2; di++) {
                    double t0 = 0, t1 = 0; int u1 = 0;
                    for (int i = 0; i < 14; i++) {
                        int p = PN[i], dm = mod128(dlist[di], p);
                        if (!dm) continue;
                        int ld = LEG[i][dm];
                        t0 += ld * raw0[i]; t1 += ld * raw1[i]; u1++;
                    }
                    if (u1 >= 10 && (t0 / u1 > 0.72 || t1 / u1 > 0.72 || (t0 + t1) / u1 > 1.1)) {
                        double p0 = 0, p1 = 0; int u2 = 0;
                        for (int i = 0; i < NN; i++) {
                            int p = PN[i], dm = mod128(dlist[di], p);
                            if (!dm) continue;
                            int ld = LEG[i][dm];
                            int a0 = a % p, b0 = b % p, c0 = c % p;
                            const int8_t *lg = LEG[i], *v0 = arr[0][i], *v1 = arr[1][i];
                            int s0 = lg[a0] * ainf[0][i], s1 = lg[a0] * ainf[1][i];
                            int val = c0, step = (a0 + b0) % p, step2 = (2 * a0) % p;
                            for (int x = 0; x < p; x++) {
                                int8_t lv = lg[val];
                                s0 += lv * v0[x]; s1 += lv * v1[x];
                                val += step; if (val >= p) val -= p;
                                step += step2; if (step >= p) step -= p;
                            }
                            p0 += -ld * (double)s0 / p; p1 += -ld * (double)s1 / p; u2++;
                        }
                        if (u2 >= 45 && (p0/u2 > 0.75 || p1/u2 > 0.75 || (p0+p1)/u2 > 1.25)) {
                            pthread_mutex_lock(&PMUX);
                            printf("[%s] d=%lld * (%d*s^2 + %d*s + %d) [ri=%d,di=%d] : rD=%.3f rDh=%.3f sum=%.3f\n",
                                   nm, (long long)sqfree128(dlist[di]), a, b, c, ri, di, p0/u2, p1/u2, (p0+p1)/u2);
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

/* Modes 6, 7: h = sq m-line pinned quadratic twists */
static void *w_mline(void *vp) {
    WArg *ag = (WArg *)vp;
    int tid = ag->tid, which = ag->which;
    const char *nm = (which == 6) ? "DP2_M_QUAD" : "DP1_M_QUAD";
    int8_t (*arr)[NN][MAXP] = (which == 6) ? AP_DP2M : AP_DP1M;
    int8_t (*ainf)[NN] = (which == 6) ? AP_DP2M_INF : AP_DP1M_INF;
    /* DP2 m-line poles (u=+-1 => m^2=16, 4): m = 4, -4, 2, -2 (up to m->-m: m=4, 2)
     * DP1 m-line zeros (u=+-2,-1 => m^2=1, 81, 121): m = 1, 9, 11 */
    int roots[3] = { (which == 6) ? 4 : 1, (which == 6) ? 2 : 9, 11 };
    int nr = (which == 6) ? 2 : 3;
    int LA = 18, LB = 75;
    for (int a = 1 + tid; a <= LA; a += NTHREADS) {
        for (int b = 1; b <= LB; b++) { /* b=0 is pulled back from u-line */
            for (int c = -LB; c <= LB; c++) {
                if ((int64_t)b * b == 4LL * a * c) continue;
                if (gcd64(gcd64(a, b), c) != 1) continue;
                double raw0[14];
                for (int i = 0; i < 14; i++) {
                    int p = PN[i];
                    int a0 = a % p, b0 = b % p, c0 = (c % p + p) % p;
                    const int8_t *lg = LEG[i], *v0 = arr[0][i];
                    int s0 = lg[a0] * ainf[0][i];
                    int val = c0, step = (a0 + b0) % p, step2 = (2 * a0) % p;
                    for (int x = 0; x < p; x++) {
                        s0 += lg[val] * v0[x];
                        val += step; if (val >= p) val -= p;
                        step += step2; if (step >= p) step -= p;
                    }
                    raw0[i] = -(double)s0 / p;
                }
                for (int ri = 0; ri < nr; ri++) {
                    int r = roots[ri];
                    int64_t dv = (int64_t)a * r * r + (int64_t)b * r + c;
                    if (dv == 0) continue;
                    double t0 = 0; int u1 = 0;
                    for (int i = 0; i < 14; i++) {
                        int p = PN[i], dm = mod128(dv, p);
                        if (!dm) continue;
                        t0 += LEG[i][dm] * raw0[i]; u1++;
                    }
                    if (u1 >= 10 && t0 / u1 > 0.55) {
                        double p0 = 0, p1 = 0; int u2 = 0;
                        for (int i = 0; i < NN; i++) {
                            int p = PN[i], dm = mod128(dv, p);
                            if (!dm) continue;
                            int ld = LEG[i][dm];
                            int a0 = a % p, b0 = b % p, c0 = (c % p + p) % p;
                            const int8_t *lg = LEG[i], *v0 = arr[0][i], *v1 = arr[1][i];
                            int s0 = lg[a0] * ainf[0][i], s1 = lg[a0] * ainf[1][i];
                            int val = c0, step = (a0 + b0) % p, step2 = (2 * a0) % p;
                            for (int x = 0; x < p; x++) {
                                int8_t lv = lg[val];
                                s0 += lv * v0[x]; s1 += lv * v1[x];
                                val += step; if (val >= p) val -= p;
                                step += step2; if (step >= p) step -= p;
                            }
                            p0 += -ld * (double)s0 / p; p1 += -ld * (double)s1 / p; u2++;
                        }
                        if (u2 >= 45 && p0 / u2 > 0.72 && (p0 / u2 > 1.2 || (p0 + p1) / u2 > 1.25 || p0 / u2 > 0.78)) {
                            pthread_mutex_lock(&PMUX);
                            printf("[%s] d=%lld * (%d*m^2 + %d*m + %d) [r=%d] : rD=%.3f rDh=%.3f sum=%.3f\n",
                                   nm, (long long)sqfree128(dv), a, b, c, r, p0/u2, p1/u2, (p0+p1)/u2);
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

static void run_pool(void *(*fn)(void *), int which, const char *label) {
    printf("=== %s ===\n", label);
    fflush(stdout);
    pthread_t th[NTHREADS];
    WArg ag[NTHREADS];
    int tids[NTHREADS];
    for (int t = 0; t < NTHREADS; t++) {
        tids[t] = t; ag[t] = (WArg){t, which};
        pthread_create(&th[t], NULL, fn, (which == 0) ? (void *)&tids[t] : (void *)&ag[t]);
    }
    for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
}

int main(void) {
    init_all();
    run_pool(w_mode0, 0, "Mode 0: x=r*t K3 twists |rn|,rd<=500 (exact 5-Selmer rank 2)");
    run_pool(w_4twist, 1, "Mode 1: Eroshkin (Z/2Z)^3 4-twist genus-1 |rn|,rd<=260");
    run_pool(w_4twist, 2, "Mode 2: DP2 u-line (Z/2Z)^3 4-twist genus-1 0<=rn<=260, rd<=260");
    run_pool(w_4twist, 3, "Mode 3: DP1 u-line (Z/2Z)^3 4-twist genus-1 0<=rn<=260, rd<=260");
    run_pool(w_palin, 4, "Mode 4: DP2 palindromic s-line d*(a*s^2 + b*s + 9*a), a<=220, b<=900");
    run_pool(w_palin, 5, "Mode 5: DP1 palindromic s-line d*(a*s^2 + b*s + a), a<=220, b<=900");
    run_pool(w_mline, 6, "Mode 6: DP2 m-line (h=sq) pinned quad a<=18, 1<=b<=75, |c|<=75");
    run_pool(w_mline, 7, "Mode 7: DP1 m-line (h=sq) pinned quad a<=18, 1<=b<=75, |c|<=75");
    printf("=== ALL BREAKTHROUGH SCANS COMPLETE ===\n");
    return 0;
}
