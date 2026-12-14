/*
 * Pinned-multiplier (unbounded squarefree d) multi-threaded Nagao scan:
 * By (U2), any non-cyclotomic twist F(x) = d * f(x) splitting at a rational
 * zero/pole r = rn/rd of t(x) satisfies d = rn_f * rd_f mod (Q^x)^2 where
 * f(r) = rn_f / rd_f. We evaluate legendre(d, p) directly without factoring d.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <pthread.h>

#define NP 64
#define MAXP 600
#define NTHREADS 12

static int PRIMES[NP];
static int8_t LEG[NP][MAXP];
static int8_t AP_T[NP][MAXP];
static int8_t AP_DP2S[NP][MAXP], AP_DP2S_INF[NP], AP_DP2SH[NP][MAXP], AP_DP2SH_INF[NP];
static int8_t AP_DP1S[NP][MAXP], AP_DP1S_INF[NP], AP_DP1SH[NP][MAXP], AP_DP1SH_INF[NP];
static int8_t AP_DP2K[NP][MAXP], AP_DP2K_INF[NP];
static int8_t AP_DP1K[NP][MAXP], AP_DP1K_INF[NP];
static int8_t AP_EROT[NP][MAXP], AP_EROT_INF[NP];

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

static void init_tables(void) {
    int cnt = 0;
    for (int p = 67; cnt < NP && p < MAXP; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PRIMES[cnt] = p;
        LEG[cnt][0] = 0;
        for (int x = 1; x < p; x++)
            LEG[cnt][x] = (modpow(x, (p - 1) / 2, p) == 1) ? 1 : -1;
        for (int t = 0; t < p; t++) {
            if (t == 0) { AP_T[cnt][t] = 1; continue; }
            int q = (t * t - 11 * t - 1) % p; if (q < 0) q += p;
            if (q == 0) { AP_T[cnt][t] = (p % 5 == 1) ? 1 : -1; continue; }
            int b2 = (t * t - 6 * t + 1) % p; if (b2 < 0) b2 += p;
            int b42 = (2 * t * (t - 1)) % p; if (b42 < 0) b42 += p;
            int b6 = (t * t) % p;
            int s = 0;
            for (int x = 0; x < p; x++) s += LEG[cnt][(((4*x + b2)*x + b42)*x + b6) % p];
            AP_T[cnt][t] = (int8_t)(-s);
        }
        /* DP2 over s */
        int t_inf_d2 = (int)((int64_t)(p - 1) * modpow(8, p - 2, p) % p);
        AP_DP2S_INF[cnt] = AP_T[cnt][t_inf_d2];
        AP_DP2SH_INF[cnt] = (int8_t)(LEG[cnt][5 % p] * AP_DP2S_INF[cnt]);
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A = -((s2 - 3*s - 9) % p) * ((s2 + 3*s - 9) % p) % p; if (A < 0) A += p;
            int64_t B = 2LL * ((s2 - 36) % p) % p * ((4*s2 - 9) % p) % p; if (B < 0) B += p;
            int8_t ap = (B == 0) ? 1 : AP_T[cnt][(int)(A * modpow(B, p - 2, p) % p)];
            AP_DP2S[cnt][s] = ap;
            AP_DP2SH[cnt][s] = (int8_t)(LEG[cnt][(int)(5LL * (s2 + 9) % p)] * ap);
        }
        /* DP1 over s */
        int t_inf_d1 = (int)(1600LL * modpow(4800 % p, p - 2, p) % p);
        AP_DP1S_INF[cnt] = AP_T[cnt][t_inf_d1];
        AP_DP1SH_INF[cnt] = (int8_t)(LEG[cnt][41 % p] * AP_DP1S_INF[cnt]);
        for (int s = 0; s < p; s++) {
            int64_t s2 = (int64_t)s * s % p;
            int64_t A = 4LL * ((16*s2 - 25) % p) % p * ((25*s2 - 16) % p) % p; if (A < 0) A += p;
            int64_t B = 3LL * ((40*s2 - 41*s + 40) % p) % p * ((40*s2 + 41*s + 40) % p) % p; if (B < 0) B += p;
            int8_t ap = (B == 0) ? 1 : AP_T[cnt][(int)(A * modpow(B, p - 2, p) % p)];
            AP_DP1S[cnt][s] = ap;
            AP_DP1SH[cnt][s] = (int8_t)(LEG[cnt][(int)(41LL * (s2 + 1) % p)] * ap);
        }
        /* DP2 over k */
        AP_DP2K_INF[cnt] = 1;
        for (int k = 0; k < p; k++) {
            int64_t k2 = (int64_t)k*k % p, k3 = k2*k % p, k4 = k3*k % p;
            int64_t A = -((k4 + 2*k3 - 6*k2 - 2*k + 1) % p) * ((k4 + 22*k3 - 6*k2 - 22*k + 1) % p) % p;
            if (A < 0) A += p;
            int64_t B = 40LL * k % p * (k-2) % p * (k-1) % p * (k+1) % p * (k+3) % p * (2*k+1) % p * (3*k-1) % p;
            if (B < 0) B += p;
            AP_DP2K[cnt][k] = (B == 0) ? 1 : AP_T[cnt][(int)(A * modpow(B, p - 2, p) % p)];
        }
        /* DP1 over k */
        AP_DP1K_INF[cnt] = 1;
        for (int k = 0; k < p; k++) {
            int64_t A = -4LL * k % p * (k-9) % p * (k-1) % p * (k+1) % p * (4*k+5) % p * (5*k-4) % p * (9*k+1) % p;
            if (A < 0) A += p;
            int64_t k2 = (int64_t)k * k % p;
            int64_t B = 3LL * ((k2 - k + 10) % p) % p * ((5*k2 + 9*k + 6) % p) % p
                      * ((6*k2 - 9*k + 5) % p) % p * ((10*k2 + k + 1) % p) % p;
            if (B < 0) B += p;
            AP_DP1K[cnt][k] = (B == 0) ? 1 : AP_T[cnt][(int)(A * modpow(B, p - 2, p) % p)];
        }
        /* Eroshkin 2020 over T */
        int t_inf_e = (int)((int64_t)(p - 1) * modpow(12, p - 2, p) % p);
        AP_EROT_INF[cnt] = AP_T[cnt][t_inf_e];
        for (int T = 0; T < p; T++) {
            int64_t T2 = (int64_t)T*T % p, T3 = T2*T % p;
            int64_t A = -((T3 + 2*T2 - 4) % p) * ((T3 - 2*T2 + 4) % p) % p
                      * ((T3 - 2*T - 2) % p) % p * ((T3 - 2*T + 2) % p) % p;
            if (A < 0) A += p;
            int64_t B = 12LL * T2 % p * ((T2 - 4) % p) % p * ((T2 - 1) % p) % p
                      * ((T2 + 2*T + 2) % p) % p * ((T2 - 2*T + 2) % p) % p;
            if (B < 0) B += p;
            AP_EROT[cnt][T] = (B == 0) ? 1 : AP_T[cnt][(int)(A * modpow(B, p - 2, p) % p)];
        }
        cnt++;
    }
}

typedef struct { int64_t n, d; } Rat;
typedef struct {
    const char *name;
    int is_s; /* 1 for s-level (check rD and rDh), 0 for k/T-level (check G>=5) */
    int is_lin;
    int LA, LB;
    int8_t (*ap)[MAXP];
    int8_t *ap_inf;
    int8_t (*aph)[MAXP];
    int8_t *aph_inf;
    int nr;
    Rat roots[8];
} Job;

typedef struct { const Job *job; int tid; } Arg;
static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;

static inline int64_t sqfree64(int64_t x) {
    if (x == 0) return 0;
    int neg = (x < 0);
    if (neg) x = -x;
    int64_t out = 1;
    for (int64_t d = 2; d * d <= x; d++) {
        int c = 0;
        while (x % d == 0) { x /= d; c ^= 1; }
        if (c) out *= d;
    }
    if (x > 1) out *= x;
    return neg ? -out : out;
}

static void *worker(void *vp) {
    Arg *ag = (Arg *)vp;
    const Job *jb = ag->job;
    int tid = ag->tid;
    if (jb->is_lin) {
        int LA = jb->LA, LB = jb->LB;
        for (int a = 1 + tid; a <= LA; a += NTHREADS) {
            for (int b = -LB; b <= LB; b++) {
                if (b == 0 || gcd_i(a, b) != 1) continue;
                /* Precompute raw signed sums sum_x leg(a*x+b)*ap[x] / (-p) */
                double raw14[14];
                for (int i = 0; i < 14; i++) {
                    int p = PRIMES[i];
                    int a0 = a % p, b0 = b % p; if (b0 < 0) b0 += p;
                    const int8_t *lg = LEG[i], *av = jb->ap[i];
                    int s = 0, val = b0;
                    for (int x = 0; x < p; x++) { s += lg[val] * av[x]; val += a0; if (val >= p) val -= p; }
                    raw14[i] = -(double)s / (double)p;
                }
                for (int ri = 0; ri < jb->nr; ri++) {
                    int64_t rn = jb->roots[ri].n, rd = jb->roots[ri].d;
                    int64_t dv = ((int64_t)a * rn + (int64_t)b * rd) * rd;
                    if (dv == 0) continue;
                    double s1 = 0.0; int u1 = 0;
                    for (int i = 0; i < 14; i++) {
                        int p = PRIMES[i];
                        int dm = (int)(dv % p); if (dm < 0) dm += p;
                        if (dm == 0) continue;
                        s1 += LEG[i][dm] * raw14[i];
                        u1++;
                    }
                    if (u1 >= 10 && s1 / u1 > 0.42) {
                        double s2 = 0.0; int u2 = 0;
                        for (int i = 0; i < NP; i++) {
                            int p = PRIMES[i];
                            int dm = (int)(dv % p); if (dm < 0) dm += p;
                            if (dm == 0) continue;
                            int a0 = a % p, b0 = b % p; if (b0 < 0) b0 += p;
                            const int8_t *lg = LEG[i], *av = jb->ap[i];
                            int s = 0, val = b0;
                            for (int x = 0; x < p; x++) { s += lg[val] * av[x]; val += a0; if (val >= p) val -= p; }
                            s2 += -LEG[i][dm] * (double)s / (double)p;
                            u2++;
                        }
                        if (u2 >= 45 && s2 / u2 > 0.65) {
                            pthread_mutex_lock(&PMUX);
                            printf("[%s] d=%lld * (%d*x + %d) [r=%lld/%lld] : nag64=%.3f (u=%d)\n",
                                   jb->name, (long long)sqfree64(dv), a, b, (long long)rn, (long long)rd, s2 / u2, u2);
                            fflush(stdout);
                            pthread_mutex_unlock(&PMUX);
                        }
                    }
                }
            }
        }
    } else {
        int LA = jb->LA, LB = jb->LB;
        for (int a = 1 + tid; a <= LA; a += NTHREADS) {
            for (int b = -LB; b <= LB; b++) {
                for (int c = -LB; c <= LB; c++) {
                    if ((int64_t)b * b - 4LL * a * c == 0) continue;
                    if (gcd_i(gcd_i(a, b), c) != 1) continue;
                    /* Skip known h(s) */
                    if (jb->is_s && b == 0 && ((jb->roots[0].n == -6 && a == 1 && c == 9) || (jb->roots[0].n == 5 && a == 1 && c == 1))) continue;
                    double raw14[14];
                    for (int i = 0; i < 14; i++) {
                        int p = PRIMES[i];
                        int a0 = a % p, b0 = b % p; if (b0 < 0) b0 += p;
                        int c0 = c % p; if (c0 < 0) c0 += p;
                        const int8_t *lg = LEG[i], *av = jb->ap[i];
                        int s = lg[a0] * jb->ap_inf[i];
                        int val = c0, step = (a0 + b0) % p, step2 = (2 * a0) % p;
                        for (int x = 0; x < p; x++) {
                            s += lg[val] * av[x];
                            val += step; if (val >= p) val -= p;
                            step += step2; if (step >= p) step -= p;
                        }
                        raw14[i] = -(double)s / (double)p;
                    }
                    for (int ri = 0; ri < jb->nr; ri++) {
                        int64_t rn = jb->roots[ri].n, rd = jb->roots[ri].d;
                        int64_t dv = (int64_t)a * rn * rn + (int64_t)b * rn * rd + (int64_t)c * rd * rd;
                        if (dv == 0) continue;
                        double s1 = 0.0; int u1 = 0;
                        for (int i = 0; i < 14; i++) {
                            int p = PRIMES[i];
                            int dm = (int)(dv % p); if (dm < 0) dm += p;
                            if (dm == 0) continue;
                            s1 += LEG[i][dm] * raw14[i];
                            u1++;
                        }
                        if (u1 >= 10 && s1 / u1 > 0.42) {
                            double s2 = 0.0, sh = 0.0; int u2 = 0;
                            for (int i = 0; i < NP; i++) {
                                int p = PRIMES[i];
                                int dm = (int)(dv % p); if (dm < 0) dm += p;
                                if (dm == 0) continue;
                                int ld = LEG[i][dm];
                                int a0 = a % p, b0 = b % p; if (b0 < 0) b0 += p;
                                int c0 = c % p; if (c0 < 0) c0 += p;
                                const int8_t *lg = LEG[i], *av = jb->ap[i];
                                int s = lg[a0] * jb->ap_inf[i];
                                int sh_i = jb->is_s ? lg[a0] * jb->aph_inf[i] : 0;
                                const int8_t *avh = jb->is_s ? jb->aph[i] : NULL;
                                int val = c0, step = (a0 + b0) % p, step2 = (2 * a0) % p;
                                for (int x = 0; x < p; x++) {
                                    int lv = lg[val];
                                    s += lv * av[x];
                                    if (jb->is_s) sh_i += lv * avh[x];
                                    val += step; if (val >= p) val -= p;
                                    step += step2; if (step >= p) step -= p;
                                }
                                s2 += -ld * (double)s / (double)p;
                                if (jb->is_s) sh += -ld * (double)sh_i / (double)p;
                                u2++;
                            }
                            if (u2 >= 45 && s2 / u2 > 0.70) {
                                double rD = s2 / u2, rDh = jb->is_s ? sh / u2 : 0.0;
                                if (!jb->is_s || rD > 1.25 || rD + rDh > 1.25 || (jb->is_s && a <= 3 && abs(b) <= 10 && abs(c) <= 50)) {
                                    pthread_mutex_lock(&PMUX);
                                    if (jb->is_s)
                                        printf("[%s] d=%lld * (%d*s^2 + %d*s + %d) [r=%lld/%lld] : rD=%.3f rDh=%.3f sum=%.3f\n",
                                               jb->name, (long long)sqfree64(dv), a, b, c, (long long)rn, (long long)rd, rD, rDh, rD + rDh);
                                    else
                                        printf("[%s] d=%lld * (%d*x^2 + %d*x + %d) [r=%lld/%lld] : nag64=%.3f\n",
                                               jb->name, (long long)sqfree64(dv), a, b, c, (long long)rn, (long long)rd, rD);
                                    fflush(stdout);
                                    pthread_mutex_unlock(&PMUX);
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    return NULL;
}

int main(void) {
    init_tables();
    {
        double s1 = 0, s2 = 0; int u1 = 0, u2 = 0;
        for (int i = 0; i < NP; i++) {
            int p = PRIMES[i], dm = (-15 % p + p) % p;
            int a0 = 1, b0 = 2, c0 = (-39 % p + p) % p;
            int s = LEG[i][a0] * AP_DP2S_INF[i];
            for (int x = 0; x < p; x++) s += LEG[i][((a0*x + b0)*x + c0) % p] * AP_DP2S[i][x];
            double t = -LEG[i][dm] * (double)s / (double)p;
            if (i < 14) { s1 += t; u1++; }
            s2 += t; u2++;
        }
        printf("Sanity DP2 D(s)=-15(s^2+2s-39): nag14=%.3f nag64=%.3f\n", s1/u1, s2/u2);
    }
    Job jobs[] = {
        {"DP2_S_QUAD", 1, 0, 20, 90, AP_DP2S, AP_DP2S_INF, AP_DP2SH, AP_DP2SH_INF, 2, {{-6,1},{3,2}}},
        {"DP1_S_QUAD", 1, 0, 20, 90, AP_DP1S, AP_DP1S_INF, AP_DP1SH, AP_DP1SH_INF, 2, {{5,4},{4,5}}},
        {"DP2_K_LIN",  0, 1, 500, 500, AP_DP2K, AP_DP2K_INF, NULL, NULL, 7, {{0,1},{1,1},{-1,1},{2,1},{-3,1},{-1,2},{1,3}}},
        {"DP1_K_LIN",  0, 1, 500, 500, AP_DP1K, AP_DP1K_INF, NULL, NULL, 7, {{0,1},{1,1},{-1,1},{9,1},{-1,9},{-5,4},{4,5}}},
        {"ERO_T_LIN",  0, 1, 500, 500, AP_EROT, AP_EROT_INF, NULL, NULL, 5, {{0,1},{1,1},{-1,1},{2,1},{-2,1}}},
        {"DP2_K_QUAD", 0, 0, 12, 65, AP_DP2K, AP_DP2K_INF, NULL, NULL, 7, {{0,1},{1,1},{-1,1},{2,1},{-3,1},{-1,2},{1,3}}},
        {"DP1_K_QUAD", 0, 0, 12, 65, AP_DP1K, AP_DP1K_INF, NULL, NULL, 7, {{0,1},{1,1},{-1,1},{9,1},{-1,9},{-5,4},{4,5}}},
        {"ERO_T_QUAD", 0, 0, 12, 55, AP_EROT, AP_EROT_INF, NULL, NULL, 5, {{0,1},{1,1},{-1,1},{2,1},{-2,1}}}
    };
    int nj = (int)(sizeof(jobs) / sizeof(jobs[0]));
    for (int j = 0; j < nj; j++) {
        printf("=== %s (LA=%d, LB=%d, nr=%d) ===\n", jobs[j].name, jobs[j].LA, jobs[j].LB, jobs[j].nr);
        fflush(stdout);
        pthread_t th[NTHREADS];
        Arg ag[NTHREADS];
        for (int t = 0; t < NTHREADS; t++) { ag[t] = (Arg){&jobs[j], t}; pthread_create(&th[t], NULL, worker, &ag[t]); }
        for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    }
    printf("=== ALL PINNED SCANS COMPLETE ===\n");
    return 0;
}
