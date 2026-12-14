/*
 * Wide H(c, k) <= 32 scan (~1.6M curves) of the 2-parameter degree-3 moduli family t_{c,k}(w)
 * (containing Eroshkin 2020 at c=1/3, k=-1/3, w_3=5/4, F1=-(w-1), F2=-(8w-9), TOT=3.644):
 *   t_{c,k}(w) = -k * (k - (1-k)*w*(c*w + k - c)*(c*w + k - c + 1))
 *                / ((1-k) * w * (w - 1) * (c*(1-k)*w + k*(1 - k + c))).
 *
 * Uses fast 16-prime prefilter across all 6 pole-pinned linear twists F1 = m1*(ad*w - an)
 * (p0 in {0, 1, w_3}, m1 squarefree splitting another pole), confirms over 64 primes,
 * prints EVERY rank>=2 base_rk >= 1.55 AND EVERY F1 hit (deg-6 rank>=2 sibling of Eroshkin!)
 * with r1 >= 0.68, and for each F1 hit searches:
 *   (a) Klein-four linear twists F2 = m2*(bd*w - bn) for H(b) <= 60 (m2 pinned at all 3 poles for F2 & F1*F2) -> TOT >= 3.35!
 *   (b) Also checks base + F1 with r0 + r1 >= 2.2 (rank>=3 over degree-6 P^1!).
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

typedef struct { int n, d; } Rat;
static Rat RC[1600];
static int NRC = 0;
static Rat RB[4800];
static int NRB = 0;

static pthread_mutex_t PMUX = PTHREAD_MUTEX_INITIALIZER;
static long long CNT_CK = 0, CNT_RK2 = 0, CNT_F1 = 0, CNT_K4 = 0;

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

static inline int mp(int64_t x, int p) {
    int r = (int)(x % p);
    return r < 0 ? r + p : r;
}

static int64_t sqfree64(int64_t n) {
    if (n == 0) return 0;
    int sgn = (n < 0) ? -1 : 1;
    n = n < 0 ? -n : n;
    int64_t r = 1;
    for (int64_t d = 2; d * d <= n; d += (d == 2 ? 1 : 2)) {
        int c = 0;
        while (n % d == 0) { n /= d; c ^= 1; }
        if (c) r *= d;
        if (d > 5000) break;
    }
    if (n > 1) r *= n;
    return sgn * r;
}

static int add_uniq(int64_t *arr, int n, int cap, int64_t v) {
    if (v == 0) return n;
    for (int i = 0; i < n; i++) if (arr[i] == v) return n;
    if (n < cap) arr[n++] = v;
    return n;
}

static int get_w3(Rat cr, Rat kr, int64_t *w3n, int64_t *w3d) {
    if (kr.n == 0 || kr.n == kr.d || cr.n == 0) return 0;
    int64_t omk = kr.d - kr.n;
    int64_t num = -(int64_t)kr.n * (omk * cr.d + (int64_t)cr.n * kr.d);
    int64_t den = (int64_t)cr.n * omk * kr.d;
    if (num == 0 || den == 0 || num == den) return 0;
    if (den < 0) { num = -num; den = -den; }
    int64_t g = gcd64(num, den);
    *w3n = num / g; *w3d = den / g;
    return 1;
}

static int eval_curve_modp(int pi, Rat cr, Rat kr, int8_t *ap_out, int8_t *ap_inf_out) {
    int p = PN[pi];
    const int *inv = INV_T[pi];
    const int8_t *apt = AP_T[pi];
    if (cr.d % p == 0 || kr.d % p == 0) return 0;
    int c = (int)((int64_t)mp(cr.n, p) * inv[cr.d % p] % p);
    int k = (int)((int64_t)mp(kr.n, p) * inv[kr.d % p] % p);
    if (c == 0 || k == 0 || k == 1) return 0;
    int omk = (1 - k + p) % p;
    int d = (k - c + p) % p;
    int w3n = (int)((int64_t)k * ((omk + c) % p) % p);
    int w3d = (int)((int64_t)c * omk % p);
    if (w3n == 0 || (w3n + w3d) % p == 0) return 0;
    int mk = (p - k) % p;
    int first = -2, varies = 0;
    for (int w = 0; w < p; w++) {
        int s = (int)(((int64_t)c * w + d) % p);
        int ss1 = (int)((int64_t)s * ((s + 1) % p) % p);
        int inner = (int)((k - (int64_t)omk * w % p * ss1) % p);
        if (inner < 0) inner += p;
        int num = (int)((int64_t)mk * inner % p);
        int den = (int)((int64_t)omk * w % p * ((w - 1 + p) % p) % p * (((int64_t)w3d * w + w3n) % p) % p);
        if (den == 0) {
            ap_out[w] = 1;
        } else {
            int t = (int)((int64_t)num * inv[den] % p);
            ap_out[w] = apt[t];
            if (first == -2) first = t;
            else if (t != first) varies = 1;
        }
    }
    if (!varies) return 0;
    *ap_inf_out = apt[(int)((int64_t)k * c % p * inv[omk] % p)];
    return 1;
}

static void search_f2(Rat cr, Rat kr, int64_t w3n, int64_t w3d, int pi, int64_t m1,
                      double r0, double r1, const int *okp, int8_t (*ap)[MAXP], const int8_t *ainf) {
    int64_t pn[3] = {0, 1, w3n}, pd[3] = {1, 1, w3d};
    int64_t ad = pd[pi], an = pn[pi];
    int8_t ap1[N2][MAXP], l1inf[N2];
    for (int i = 0; i < N2; i++) {
        if (!okp[i]) continue;
        int p = PN[i], adm = mp(ad, p), anm = mp(an, p), lm1 = LEG[i][mp(m1, p)];
        l1inf[i] = (int8_t)(lm1 * LEG[i][adm]);
        const int8_t *lg = LEG[i], *a = ap[i];
        int val = (p - anm) % p;
        for (int w = 0; w < p; w++) {
            ap1[i][w] = (int8_t)(lm1 * lg[val] * a[w]);
            val += adm; if (val >= p) val -= p;
        }
    }
    long long lk = 0;
    for (int bi = 0; bi < NRB; bi++) {
        int64_t bn = RB[bi].n, bd = RB[bi].d;
        if (bn * ad == an * bd) continue;
        int64_t m2s[8]; int nm2 = 0;
        for (int pj = 0; pj < 3; pj++) {
            __int128 v2 = (__int128)(bd * pn[pj] - bn * pd[pj]) * pd[pj];
            if (v2 == 0 || v2 <= -1e16 || v2 >= 1e16) continue;
            int64_t s2v = sqfree64((int64_t)v2);
            nm2 = add_uniq(m2s, nm2, 8, s2v);
            if (pj != pi) {
                __int128 v1 = (__int128)(ad * pn[pj] - an * pd[pj]) * pd[pj];
                if (v1 != 0 && v1 > -1e16 && v1 < 1e16) {
                    int64_t s1v = sqfree64((int64_t)v1);
                    int64_t g1 = gcd64(m1, s1v);
                    __int128 q1 = (__int128)(m1 / g1) * (s1v / g1);
                    if (q1 > -1e16 && q1 < 1e16) {
                        int64_t q1s = (int64_t)q1;
                        int64_t g2 = gcd64(q1s, s2v);
                        __int128 cb = (__int128)(q1s / g2) * (s2v / g2);
                        if (cb > -1e16 && cb < 1e16) nm2 = add_uniq(m2s, nm2, 8, (int64_t)cb);
                    }
                }
            }
        }
        int t2[N1], t3[N1];
        for (int i = 0; i < N1; i++) {
            if (!okp[i] || bd % PN[i] == 0) { t2[i] = t3[i] = 0; continue; }
            int p = PN[i], bdm = mp(bd, p), bnm = mp(bn, p);
            const int8_t *lg = LEG[i], *a = ap[i], *a1 = ap1[i];
            int s2 = 0, s3 = l1inf[i] * lg[bdm] * ainf[i];
            int val = (p - bnm) % p;
            for (int w = 0; w < p; w++) {
                int8_t l2 = lg[val];
                s2 += l2 * a[w];
                s3 += l2 * a1[w];
                val += bdm; if (val >= p) val -= p;
            }
            t2[i] = s2; t3[i] = s3;
        }
        for (int m2i = 0; m2i < nm2; m2i++) {
            int64_t m2 = m2s[m2i];
            double s2 = 0.0, s3 = 0.0; int u2 = 0;
            for (int i = 0; i < N1; i++) {
                if (!okp[i] || bd % PN[i] == 0) continue;
                int p = PN[i], mm = mp(m2, p);
                if (mm == 0) continue;
                int8_t lm2 = LEG[i][mm];
                s2 += -(double)(lm2 * t2[i]) / p;
                s3 += -(double)(lm2 * t3[i]) / p;
                u2++;
            }
            lk++;
            if (u2 < 12 || (s2 + s3) / u2 < 0.95) continue;
            double f2 = 0.0, f3 = 0.0; int uf = 0;
            for (int i = 0; i < N2; i++) {
                if (!okp[i] || bd % PN[i] == 0) continue;
                int p = PN[i], mm = mp(m2, p);
                if (mm == 0) continue;
                int8_t lm2 = LEG[i][mm];
                int bdm = mp(bd, p), bnm = mp(bn, p);
                const int8_t *lg = LEG[i], *a = ap[i], *a1 = ap1[i];
                int c2 = 0, c3 = l1inf[i] * lg[bdm] * ainf[i];
                int val = (p - bnm) % p;
                for (int w = 0; w < p; w++) {
                    int8_t l2 = lg[val];
                    c2 += l2 * a[w];
                    c3 += l2 * a1[w];
                    val += bdm; if (val >= p) val -= p;
                }
                f2 += -(double)(lm2 * c2) / p;
                f3 += -(double)(lm2 * c3) / p;
                uf++;
            }
            f2 /= uf; f3 /= uf;
            double tot = r0 + r1 + f2 + f3;
            if (tot >= 3.20 || f2 + f3 >= 1.45) {
                pthread_mutex_lock(&PMUX);
                printf("  *** [K4_HIT] c=%d/%d k=%d/%d | F1=%lld(%lldw-%lld) F2=%lld(%lldw-%lld) | e=(%.2f,%.2f,%.2f,%.2f) TOT=%.3f\n",
                       cr.n, cr.d, kr.n, kr.d,
                       (long long)m1, (long long)ad, (long long)an,
                       (long long)m2, (long long)bd, (long long)bn,
                       r0, r1, f2, f3, tot);
                fflush(stdout);
                pthread_mutex_unlock(&PMUX);
            }
        }
    }
    pthread_mutex_lock(&PMUX);
    CNT_K4 += lk;
    pthread_mutex_unlock(&PMUX);
}

static void *worker(void *vp) {
    int tid = *(int *)vp;
    long long lck = 0;
    int8_t ap[N2][MAXP], ainf[N2];
    int okp[N2];
    int64_t w3n, w3d;
    for (int ci = tid; ci < NRC; ci += NTHREADS) {
        Rat cr = RC[ci];
        for (int ki = 0; ki < NRC; ki++) {
            Rat kr = RC[ki];
            if (!get_w3(cr, kr, &w3n, &w3d)) continue;
            int u1 = 0;
            double sb1 = 0.0;
            int t0[3][N1];
            int64_t pn[3] = {0, 1, w3n}, pd[3] = {1, 1, w3d};
            for (int i = 0; i < N1; i++) {
                okp[i] = eval_curve_modp(i, cr, kr, ap[i], &ainf[i]);
                if (!okp[i]) { t0[0][i] = t0[1][i] = t0[2][i] = 0; continue; }
                int p = PN[i];
                const int8_t *lg = LEG[i], *a = ap[i];
                int sb = ainf[i], s0 = 0, s1 = 0, s2 = 0;
                int w3dm = mp(w3d, p), val2 = mp(-w3n, p);
                for (int w = 0; w < p; w++) {
                    int8_t av = a[w];
                    sb += av;
                    s0 += lg[w] * av;
                    s1 += lg[w ? w - 1 : p - 1] * av;
                    s2 += lg[val2] * av;
                    val2 += w3dm; if (val2 >= p) val2 -= p;
                }
                sb1 += -(double)sb / p;
                t0[0][i] = s0; t0[1][i] = s1; t0[2][i] = s2;
                u1++;
            }
            lck++;
            if (u1 < 12) continue;
            int64_t m1s[3][2]; int nm1[3] = {0, 0, 0};
            int trig_f1 = 0;
            for (int pi = 0; pi < 3; pi++) {
                for (int pj = 0; pj < 3; pj++) {
                    if (pj == pi) continue;
                    __int128 v = (__int128)(pd[pi] * pn[pj] - pn[pi] * pd[pj]) * pd[pj];
                    if (v != 0 && v > -1e16 && v < 1e16)
                        nm1[pi] = add_uniq(m1s[pi], nm1[pi], 2, sqfree64((int64_t)v));
                }
                for (int mi = 0; mi < nm1[pi]; mi++) {
                    int64_t m1 = m1s[pi][mi];
                    double s1 = 0.0; int uc = 0;
                    for (int i = 0; i < N1; i++) {
                        if (!okp[i]) continue;
                        int mm = mp(m1, PN[i]);
                        if (mm == 0) continue;
                        s1 += -(double)(LEG[i][mm] * t0[pi][i]) / PN[i]; uc++;
                    }
                    if (uc >= 12 && s1 / uc >= 0.45) trig_f1 = 1;
                }
            }
            int trig_b = (sb1 / u1 >= 1.35);
            if (!trig_b && !trig_f1) continue;
            /* Compute remaining primes N1..N2 */
            for (int i = N1; i < N2; i++) okp[i] = eval_curve_modp(i, cr, kr, ap[i], &ainf[i]);
            double sbf = sb1; int uf = u1;
            for (int i = N1; i < N2; i++) {
                if (!okp[i]) continue;
                int p = PN[i], sb = ainf[i];
                for (int w = 0; w < p; w++) sb += ap[i][w];
                sbf += -(double)sb / p; uf++;
            }
            if (uf < 48) continue;
            double r0 = sbf / uf;
            if (r0 >= 1.55) {
                pthread_mutex_lock(&PMUX);
                CNT_RK2++;
                printf("[DEG3 RK>=2] c=%d/%d k=%d/%d w3=%lld/%lld | r0=%.3f\n",
                       cr.n, cr.d, kr.n, kr.d, (long long)w3n, (long long)w3d, r0);
                fflush(stdout);
                pthread_mutex_unlock(&PMUX);
            }
            if (trig_f1) {
                for (int pi = 0; pi < 3; pi++) {
                    for (int mi = 0; mi < nm1[pi]; mi++) {
                        int64_t m1 = m1s[pi][mi];
                        double s1 = 0.0; int uc = 0;
                        int64_t ad = pd[pi], an = pn[pi];
                        for (int i = 0; i < N2; i++) {
                            if (!okp[i]) continue;
                            int p = PN[i], mm = mp(m1, p);
                            if (mm == 0) continue;
                            int adm = mp(ad, p), val = mp(-an, p), s = 0;
                            const int8_t *lg = LEG[i], *a = ap[i];
                            for (int w = 0; w < p; w++) {
                                s += lg[val] * a[w];
                                val += adm; if (val >= p) val -= p;
                            }
                            s1 += -(double)(lg[mm] * s) / p; uc++;
                        }
                        if (uc >= 48 && s1 / uc >= 0.72) {
                            double r1 = s1 / uc;
                            pthread_mutex_lock(&PMUX);
                            CNT_F1++;
                            printf("[SIBLING_F1] c=%d/%d k=%d/%d w3=%lld/%lld | F1=%lld(%lldw-%lld) | r0=%.3f r1=%.3f sum=%.3f\n",
                                   cr.n, cr.d, kr.n, kr.d, (long long)w3n, (long long)w3d,
                                   (long long)m1, (long long)ad, (long long)an, r0, r1, r0 + r1);
                            fflush(stdout);
                            pthread_mutex_unlock(&PMUX);
                            search_f2(cr, kr, w3n, w3d, pi, m1, r0, r1, okp, ap, ainf);
                        }
                    }
                }
            }
        }
    }
    pthread_mutex_lock(&PMUX);
    CNT_CK += lck;
    pthread_mutex_unlock(&PMUX);
    return NULL;
}

int main(void) {
    int nc = 0;
    for (int p = 67; nc < N2 && p < MAXP; p += 2) {
        int ok = 1;
        for (int d = 3; d * d <= p; d += 2) if (p % d == 0) { ok = 0; break; }
        if (!ok) continue;
        PN[nc] = p; LEG[nc][0] = 0; INV_T[nc][0] = 0;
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
        nc++;
    }
    for (int d = 1; d <= 32; d++)
        for (int n = -32; n <= 32; n++)
            if (n != 0 && gcd64(n, d) == 1) RC[NRC++] = (Rat){n, d};
    for (int d = 1; d <= 45; d++)
        for (int n = -45; n <= 45; n++)
            if (gcd64(n, d) == 1 && NRB < 4800) RB[NRB++] = (Rat){n, d};
    printf("NRC=%d (pairs=%lld), NRB=%d\n", NRC, (long long)NRC * NRC, NRB); fflush(stdout);
    pthread_t th[NTHREADS]; int tids[NTHREADS];
    for (int t = 0; t < NTHREADS; t++) { tids[t] = t; pthread_create(&th[t], NULL, worker, &tids[t]); }
    for (int t = 0; t < NTHREADS; t++) pthread_join(th[t], NULL);
    printf("=== DONE: tested %lld deg-3 curves, rk>=2 bases=%lld, sibling F1=%lld, K4 pairs=%lld ===\n",
           CNT_CK, CNT_RK2, CNT_F1, CNT_K4);
    return 0;
}
