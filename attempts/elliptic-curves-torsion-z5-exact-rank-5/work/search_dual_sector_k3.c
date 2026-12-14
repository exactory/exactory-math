#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <pthread.h>

/* Scan ALL quadratic twists F(t) = A t^2 + B t + C in the cyclotomic sector
 *   F(alpha) = (-5 - sqrt(5))/2 * 5 * ((x + y*sqrt(5))/2)^2
 * i.e. 4*(11A + B) = -(x^2 + 5y^2) - 10xy,  4*(A + C) = -12*(x^2 + 5y^2) - 20xy  (x = y mod 2),
 * OR without factor 5 (since 5 is NOT a square in Q, wait 5 = sqrt(5)^2 IS a square in Q(sqrt(5)),
 * so (-5 - sqrt(5))/2 * (x + y*sqrt(5))^2 with x, y in Z[1/2] covers ALL of it!).
 * Wait: check F(alpha) = (-5 - sqrt(5))/2 * 5 * (x + y*sqrt(5))^2 / 4:
 *   Let c_scale = 4: F4(t) = A4 t^2 + B4 t + C4 with C4 = v^2 (so t = 0 splits!).
 *   A4 + C4 = -12*(x^2 + 5y^2) - 20xy  => A4 = -12*x^2 - 20*x*y - 60*y^2 - v^2
 *   11*A4 + B4 = -(x^2 + 5y^2) - 10xy  => B4 = -11*A4 - x^2 - 10*x*y - 5*y^2
 *   Wait: ALSO check DP Thm 1 q(t) = -4719 t^2 + 1465 t + 36:
 *     (x, y) = (385/2, 181/2)? Let's check scale!
 *     q(alpha) = (-5 - sqrt(5))/2 * 4 * (385 + 181*sqrt(5))^2 / 16 = (-5 - sqrt(5))/2 * (385 + 181*sqrt(5))^2 / 4!
 *     Multiply q by 5: 5*q(t) has A4 = 5*(-4719), C4 = 5*36 (not sq!).
 *     So multiplying by 5 DOES change whether C is a square in Q!! We MUST check BOTH s=1 and s=5!!
 *     WAIT: for ANY squarefree positive rational s in Q>0, s * (-5 - sqrt(5))/2 is STILL a square times (-5-sqrt(5))/2 in Q(sqrt(5)) ONLY IF s = 1 or s = 5!!
 *     Wait no! If F(alpha) = s * (-5-sqrt(5))/2 * sq, then Q(sqrt(F(alpha))) = Q(sqrt(s * (-5-sqrt(5))/2)), which equals Q(zeta_5) ONLY IF s is a square in Q(sqrt(5)), i.e. s in {1, 5} mod (Q^x)^2!
 *   Case s = 5: A + C = -12 U - 10 V, 11 A + B = -U - 5 V  (where U = x^2 + 5 y^2, V = 2 x y, x = y mod 2 -> scale by 4).
 *   Case s = 1: F(alpha) = (-5 - sqrt(5))/2 * (U + V*sqrt(5)) = (-5U - 25V)/2 + (-U - 5V)/2 * sqrt(5).
 *     Match (5/2)(11A+B) = -(U+5V)/2 => 5(11A+B) = -U - 5V (so 5 | x, let x = 5x' => 11A+B = -5x'^2 - 2x'y - y^2).
 *     Match (13A+B+2C)/2 = (-5U-25V)/2 => 2(A+C) = -5U - 25V - (11A+B) = -120x'^2 - 98x'y - 24y^2
 *     => A + C = -60 x'^2 - 49 x' y - 12 y^2? Wait check norm: 49^2 - 4*60*12 = 2401 - 2880 = -479 < 0 (Wait check: 120*4*24? At x'=0,y=1: U=5,V=0, 11A+B=-1, 2(A+C)=-25+1=-24 => A+C=-12! Wait check x'=1,y=0: U=25,V=0, 11A+B=-5, 2(A+C)=-125+5=-120 => A+C=-60! Check x'=1,y=1: U=30,V=10, 5(11A+B)=-80 => 11A+B=-16 (NOT -8!), 2*5*1*1=10 -> 5*V/5 = V = 10x'y, so 11A+B = -5x'^2 - 10x'y - y^2! 2(A+C) = -5(25x'^2+5y^2) - 250x'y + 5x'^2 + 10x'y + y^2 = -120x'^2 - 240x'y - 24y^2 => A+C = -60x'^2 - 120x'y - 12y^2!).
 *     Check DP Thm 1 q: 385 = 5*77, so x' = 77, y = 181!
 *     A+C = (-60*77^2 - 120*77*181 - 12*181^2)/4... wait y = -181? 60*5929 - 120*77*181 + 12*32761 = 355740 - 1672440 + 393132 = -923568; wait check sign of alpha = (11 - 5*sqrt(5))/2: V -> -V!
 *     And for s=1, ALSO check g0 is 5th power mod t^2-11t-1 -> that gives DUAL-SECTOR Sel^(phihat)>=1 AND Sel^(phi)>=1 => POTENTIAL RANK 2 K3!!
 */

static inline int64_t modpow(int64_t a, int64_t e, int64_t m) {
    a %= m; if (a < 0) a += m;
    __int128 r = 1, ba = a;
    while (e > 0) { if (e & 1) r = (r * ba) % m; ba = (ba * ba) % m; e >>= 1; }
    return (int64_t)r;
}

static int64_t gcd64(int64_t a, int64_t b) {
    if (a < 0) a = -a; if (b < 0) b = -b;
    while (b) { int64_t t = a % b; a = b; b = t; }
    return a;
}

#define NP 20
static const int PRIMES[NP] = {11,31,41,61,71,101,131,151,181,191,211,241,251,271,281,311,331,401,421,431};
static int TR[NP][2];
static int16_t SQ[NP][440];
static int8_t DL[NP][440];

#define NN 45
static int N_PRIMES[NN];
static int8_t AP_TAB[NN][400], LEG[NN][400];

static void init(void) {
    for (int i = 0; i < NP; i++) {
        int p = PRIMES[i], rc = 0;
        for (int t = 0; t < p; t++) if ((t*t - 11*t - 1) % p == 0) TR[i][rc++] = t;
        for (int x = 0; x < p; x++) SQ[i][x] = -1;
        for (int y = 0; y < p; y++) SQ[i][(y*y) % p] = (int16_t)y;
        int exp = (p - 1) / 5, z5 = 2;
        while (modpow(z5, exp, p) == 1) z5++;
        z5 = (int)modpow(z5, exp, p);
        int zp[5] = {1}; for (int j = 1; j < 5; j++) zp[j] = (zp[j-1]*z5) % p;
        DL[i][0] = -1;
        for (int x = 1; x < p; x++) {
            int c = (int)modpow(x, exp, p);
            for (int j = 0; j < 5; j++) if (zp[j] == c) { DL[i][x] = (int8_t)j; break; }
        }
    }
    int nc = 0;
    for (int p = 101; nc < NN; p += 2) {
        int ok = 1; for (int d = 3; d*d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        N_PRIMES[nc] = p; LEG[nc][0] = 0;
        for (int x = 1; x < p; x++) LEG[nc][x] = (modpow(x, (p-1)/2, p) == 1) ? 1 : -1;
        for (int t = 0; t < p; t++) {
            if (t == 0) { AP_TAB[nc][t] = 1; continue; }
            int q = (t*t - 11*t - 1) % p; if (q < 0) q += p;
            if (q == 0) { AP_TAB[nc][t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = (t*t - 6*t + 1) % p; if (b2 < 0) b2 += p;
            int b42 = (2*t*(t-1)) % p; if (b42 < 0) b42 += p;
            int b6 = (t*t) % p, s = 0;
            for (int x = 0; x < p; x++) s += LEG[nc][(((4*x+b2)*x+b42)*x+b6) % p];
            AP_TAB[nc][t] = (int8_t)(-s);
        }
        nc++;
    }
}

static double nagao(int64_t A, int64_t B, int64_t C) {
    double tot = 0.0;
    for (int i = 0; i < NN; i++) {
        int p = N_PRIMES[i];
        int ap = (int)((A % p + p) % p), bp = (int)((B % p + p) % p), cp = (int)((C % p + p) % p);
        int s = LEG[i][ap];
        for (int t = 0; t < p; t++) s += LEG[i][((ap*t + bp)%p * t + cp) % p] * AP_TAB[i][t];
        tot += -(double)s / (double)p;
    }
    return tot / NN;
}

static int check_g0(int64_t A, int64_t B, int64_t v) {
    int64_t C = v * v;
    int seen = 0;
    for (int i = 0; i < NP; i++) {
        int p = PRIMES[i];
        int ap = (int)((A % p + p) % p), bp = (int)((B % p + p) % p), vp = (int)(v % p), cp = (int)(C % p);
        for (int ri = 0; ri < 2; ri++) {
            int t0 = TR[i][ri];
            int w0 = SQ[i][((ap*t0 + bp)%p * t0 + cp) % p];
            if (w0 <= 0) continue;
            int num = (2*cp + (int64_t)bp*t0 - 2*vp*w0) % p; if (num < 0) num += p;
            int den = (2*cp + (int64_t)bp*t0 + 2*vp*w0) % p; if (den < 0) den += p;
            if (!num || !den) continue;
            if (DL[i][num] != DL[i][den]) return 0;
            seen++;
        }
    }
    return seen >= 6;
}

static pthread_mutex_t MUX = PTHREAD_MUTEX_INITIALIZER;
static int HITS = 0;

static void *worker(void *arg) {
    int tid = *(int *)arg;
    int L = 40, VMAX = 250;
    for (int mode = 0; mode < 2; mode++) {
        for (int x = tid; x <= L; x += 12) {
            for (int y = -L; y <= L; y++) {
                if (x == 0 && y <= 0) continue;
                int64_t AC, S1;
                if (mode == 0) {
                    /* s = 5, x, y in Z (factor 4 covered by even v) */
                    int64_t U = (int64_t)x*x + 5LL*y*y, V = 2LL*x*y;
                    AC = -12*U - 10*V;
                    S1 = -U - 5*V;
                } else {
                    /* s = 1, x = x' */
                    AC = -60LL*x*x - 120LL*x*y - 12LL*y*y;
                    S1 = -5LL*x*x - 10LL*x*y - (int64_t)y*y;
                }
                for (int v = 1; v <= VMAX; v++) {
                    if (gcd64(gcd64(x, y), v) != 1) continue;
                    int64_t C = (int64_t)v * v;
                    int64_t A = AC - C;
                    int64_t B = -11*A + S1;
                    if (check_g0(A, B, v)) {
                        int64_t g = gcd64(gcd64(A, B), C);
                        double ng = nagao(A/g, B/g, C/g);
                        if (ng > 1.2) {
                            pthread_mutex_lock(&MUX);
                            printf("DUAL-SECTOR RANK>=2 K3!! mode=%d (x,y,v)=(%d,%d,%d) F = %lld t^2 + %lld t + %lld | nag=%.3f\n",
                                   mode, x, y, v, A/g, B/g, C/g, ng);
                            fflush(stdout);
                            HITS++;
                            pthread_mutex_unlock(&MUX);
                        }
                    }
                }
            }
        }
    }
    return NULL;
}

int main(void) {
    init();
    pthread_t th[12]; int tids[12];
    for (int i = 0; i < 12; i++) { tids[i] = i; pthread_create(&th[i], NULL, worker, &tids[i]); }
    for (int i = 0; i < 12; i++) pthread_join(th[i], NULL);
    printf("Done dual-sector cyclotomic scan! Hits with nag > 1.2: %d\n", HITS);
    /* Wait: also check 10 small pure cyclotomic twists (arbitrary C, not even requiring C = sq) for rank >= 2! */
    int r2c = 0;
    for (int x = 0; x <= 6; x++) {
        for (int y = -6; y <= 6; y++) {
            if (x == 0 && y <= 0) continue;
            int64_t U = x*x + 5*y*y, V = 2*x*y;
            int64_t AC = -12*U - 10*V, S1 = -U - 5*V;
            for (int C = -200; C <= 200; C++) {
                int64_t A = AC - C, B = -11*A + S1;
                if (A == 0 || B*B == 4*A*C) continue;
                int64_t g = gcd64(gcd64(A, B), C);
                double ng = nagao(A/g, B/g, C/g);
                if (ng > 1.55) {
                    printf("PURE CYC RANK>=2 CAND: (x,y,C)=(%d,%d,%d) F = %lld t^2 + %lld t + %lld | nag=%.3f\n",
                           x, y, C, A/g, B/g, C/g, ng);
                    r2c++;
                }
            }
        }
    }
    printf("Pure cyclotomic rank>=2 candidates (nag > 1.55): %d\n", r2c);
    return 0;
}
