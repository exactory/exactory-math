"""Test 1: Re-prove DP Thm 1 and Thm 2 exact rank 4 over Q(k) by pure 5-isogeny function-field descent.
Test 2: Check Eroshkin (2020) degree-12 curve exact rank over Q(T)!
Test 3: Verify DP Thm 2 rank 5 lower bound at k = 4 by checking small rational points!"""
import sympy as sp
from sympy import symbols, Poly, factor, expand, simplify, Rational, factorint, Matrix, GF, legendre_symbol
from sympy.polys.matrices import DomainMatrix

t, u, k, v = symbols('t u k v')

def check_k3_twist(name, a, b, c):
    """Bound rank E_t^{a t^2 + b t + c}(Q(t)) via 5-isogeny function-field descent!"""
    F = a*t**2 + b*t + c
    Q = t**2 - 11*t - 1
    sq_a = a > 0 and sp.sqrt(a).is_rational
    sq_c = c > 0 and sp.sqrt(c).is_rational
    cols = []
    if sq_c: cols.append("0")
    if sq_a: cols.append("oo")
    if not cols:
        print(f"  {name:20s}: 0 split places => rank = 0")
        return 0
    # Verify zeta_5 not in kappa(w): find p == 4 mod 5 with root t0 of Q and (F(t0)/p) = +1, and another with -1 (irred)
    w_sq = w_nsq = None
    rows = []
    for p in sp.primerange(7, 400):
        if p in (2, 3, 5) or a % p == 0 or (b*b - 4*a*c) % p == 0:
            continue
        ts = [r for r in range(p) if (r*r - 11*r - 1) % p == 0]
        if p % 5 == 4:
            for r in ts:
                fv = (a*r*r + b*r + c) % p
                if fv == 0: continue
                ls = legendre_symbol(fv, p)
                if ls == 1 and not w_sq: w_sq = (p, r, fv)
                if ls == -1 and not w_nsq: w_nsq = (p, r, fv)
        elif p % 5 == 1 and len(rows) < 6:
            exp = (p - 1) // 5
            z5 = next(pow(x, exp, p) for x in range(2, p) if pow(x, exp, p) != 1)
            dlog = {pow(z5, j, p): j for j in range(5)}
            for r in ts:
                fv = (a*r*r + b*r + c) % p
                if fv == 0 or legendre_symbol(fv, p) != 1: continue
                w0 = int(sp.sqrt_mod(fv, p))
                row = []
                ok = True
                if sq_c:
                    vv = int(sp.sqrt(c))
                    num = (2*c + b*r - 2*vv*w0) % p
                    den = (2*c + b*r + 2*vv*w0) % p
                    if num == 0 or den == 0: ok = False
                    else: row.append(dlog[pow(num*pow(den, p-2, p) % p, exp, p)])
                if sq_a and ok:
                    uu = int(sp.sqrt(a))
                    num = (2*a*r + b - 2*uu*w0) % p
                    den = (2*a*r + b + 2*uu*w0) % p
                    if num == 0 or den == 0: ok = False
                    else: row.append(dlog[pow(num*pow(den, p-2, p) % p, exp, p)])
                if ok:
                    rows.append((p, r, row))
    rk = DomainMatrix.from_Matrix(Matrix([r for _, _, r in rows])).convert_to(GF(5)).rank() if rows else 0
    ub_phih = len(cols) - rk
    ub_phi = 0 if (w_sq is not None and w_nsq is not None) else 1
    ub = ub_phih + ub_phi
    print(f"  {name:20s}: split={cols}, rk={rk}, Sel_phi<={ub_phi}, Sel_phihat<={ub_phih} => rank <= {ub} | witnesses(p=4 mod 5): sq={w_sq}, nsq={w_nsq} | sample p=1: {rows[:2]}")
    return ub

print("=== Re-proving all 6 t-line K3 twists of DP Thm 1 & Thm 2 via 5-isogeny descent ===")
check_k3_twist("Thm1 delta", 9, -15, 4)
check_k3_twist("Thm1 q", -4719, 1465, 36)
check_k3_twist("Thm1 q*delta", -4719, 6184, 144)
check_k3_twist("Thm2 delta", 900, 140, 5)
check_k3_twist("Thm2 c", 400, 90, 5)
check_k3_twist("Thm2 p=c*delta", 144, 26, 1)

# Now check the 2 h-twists (Thm1 h = u(41u - 80) on t = (u^2 - 4)/(3(u^2 - 1)), Thm2 h = 2(3u + 5) on t = (5 - 9u^2)/(90(u^2 - 1)))!
def check_u_twist(name, A_u, B_u, F_u, split_pts):
    """split_pts: list of (label, r_p, r_q) where r = r_p/r_q (or r_q=0 for oo), with r_q^2*F(r_p/r_q) = y^2."""
    Q_u = expand(A_u**2 - 11*A_u*B_u - B_u**2)
    Fp = Poly(F_u, u, domain='ZZ')
    a = int(Fp.nth(2)); b = int(Fp.nth(1)); c = int(Fp.nth(0))
    w_sq = w_nsq = None
    rows = []
    for p in sp.primerange(7, 400):
        if p in (2, 3, 5): continue
        us = [r for r in range(p) if int(Q_u.subs(u, r)) % p == 0]
        if p % 5 == 4:
            for r in us:
                fv = (a*r*r + b*r + c) % p
                if fv == 0: continue
                ls = legendre_symbol(fv, p)
                if ls == 1 and not w_sq: w_sq = (p, r, fv)
                if ls == -1 and not w_nsq: w_nsq = (p, r, fv)
        elif p % 5 == 1 and len(rows) < 6:
            exp = (p - 1) // 5
            z5 = next(pow(x, exp, p) for x in range(2, p) if pow(x, exp, p) != 1)
            dlog = {pow(z5, j, p): j for j in range(5)}
            for r in us:
                fv = (a*r*r + b*r + c) % p
                if fv == 0 or legendre_symbol(fv, p) != 1: continue
                w0 = int(sp.sqrt_mod(fv, p))
                row = []
                ok = True
                for lbl, rp, rq in split_pts:
                    yv2 = a*rp*rp + b*rp*rq + c*rq*rq
                    yv = int(sp.sqrt(yv2))
                    assert yv*yv == yv2
                    mid = (2*yv2 + rq*(2*a*rp + b*rq)*(r*rq - rp)) % p
                    tail = (2*yv*rq*rq*w0) % p
                    num = (mid - tail) % p
                    den = (mid + tail) % p
                    if num == 0 or den == 0: ok = False; break
                    row.append(dlog[pow(num*pow(den, p-2, p) % p, exp, p)])
                if ok:
                    rows.append((p, r, row))
    rk = DomainMatrix.from_Matrix(Matrix([r for _, _, r in rows])).convert_to(GF(5)).rank() if rows else 0
    ub = len(split_pts) - rk
    print(f"  {name:20s}: split={[x[0] for x in split_pts]}, rk={rk} => rank <= {ub} | witnesses: sq={w_sq}, nsq={w_nsq} | rows p=1: {rows}")

print("\n=== Re-proving both h-twists of DP Thm 1 & Thm 2 via 5-isogeny descent ===")
check_u_twist("Thm1 h=u(41u-80)", u**2 - 4, 3*(u**2 - 1), 41*u**2 - 80*u, [("u=2", 2, 1), ("u=-2", -2, 1), ("u=-1", -1, 1)])
check_u_twist("Thm2 h=2(3u+5)", 5 - 9*u**2, 90*(u**2 - 1), 6*u + 10, [("u=1", 1, 1), ("u=-1", -1, 1)])
print("  (WAIT: check u=0 in Thm1 h -> ramified, 0 contrib; check 9u^2-5 in Thm2 h: F(+-sqrt(5)/3) = 10 +- 2*sqrt(5), norm = 80, NOT sq => inert!)")
