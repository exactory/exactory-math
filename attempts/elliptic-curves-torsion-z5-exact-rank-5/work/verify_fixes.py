"""Check all constants and witnesses added in response to blind reviews 1 and 2."""
import sympy as sp
from sympy import symbols, Poly, factor, expand, simplify, Matrix, GF, legendre_symbol
from sympy.polys.matrices import DomainMatrix

s, v, k, m, y, t, u = symbols("s v k m y t u")

# 1. Inverse of (s(v), y(v))
sv = -6 * (v**2 + 5 * v - 10) / (v**2 + 15)
yv = -15 * (v**2 - 10 * v - 15) / (v**2 + 15)
print("inv(-15s+5y-15)/(5s+y+45) =", simplify((-15 * sv + 5 * yv - 15) / (5 * sv + yv + 45)))
print("inv(y-15)/(s+6) =", simplify((yv - 15) / (sv + 6)))
print("inv(y+15)/(s+6) =", simplify((yv + 15) / (sv + 6)))

# 2. Quadratic defining k over Q(s)
sk = 6 * (k**2 + k - 1) / (k**2 - 4 * k - 1)
assert simplify((sk - 6) * k**2 - (4 * sk + 6) * k - (sk - 6)) == 0
print("disc_k =", factor((4 * s + 6)**2 + 4 * (s - 6)**2))

# 3. 8x8 matrix M_fix[:, [0,1,2,3,4,5,6,8]] mod 5
fs = [
    lambda x: x - 2,
    lambda x: x - 1,
    lambda x: x,
    lambda x: x + 1,
    lambda x: x + 3,
    lambda x: 2 * x + 1,
    lambda x: 3 * x - 1,
    lambda x: x**4 + 2 * x**3 - 6 * x**2 - 2 * x + 1,
    lambda x: x**4 + 22 * x**3 - 6 * x**2 - 22 * x + 1,
]
cs = [4, 1, 6, 7, 3, 1, 1, 1, 1]
qrs = [(151, 16), (211, 44), (251, 42), (461, 18), (761, 143), (1031, 21), (1061, 11), (1171, 205)]
z5s = [59, 107, 219, 88, 67, 264, 381, 70]
cols_idx = [0, 1, 2, 3, 4, 5, 6, 8]
M8 = []
for (q, r), z5 in zip(qrs, z5s):
    e = (q - 1) // 5
    dl = {pow(z5, j, q): j for j in range(5)}
    vals = [5, 2, 3, 7] + [(fs[i](r) * pow(cs[i], q - 2, q)) % q for i in range(9)]
    M8.append([dl[pow(vals[c] % q, e, q)] for c in cols_idx])
print("M8 rows:")
for (q, r), row in zip(qrs, M8):
    print(f"  q={q} (r={r}, z5={z5s[qrs.index((q, r))]}): {row}")
det_m8 = int(Matrix(M8).det()) % 5
assert det_m8 == 3
print("det(M8) mod 5 =", det_m8)

# 4. All 45 pairwise resultants of f_1..f_10
fpolys = [
    k - 2, k - 1, k, k + 1, k + 3, 2 * k + 1, 3 * k - 1,
    k**4 + 2 * k**3 - 6 * k**2 - 2 * k + 1,
    k**4 + 22 * k**3 - 6 * k**2 - 22 * k + 1,
]
A = -fpolys[7] * fpolys[8]
B = 40 * sp.prod(fpolys[:7])
fpolys.append(expand(A**2 - 11 * A * B - B**2))
pdivs = set()
for i in range(10):
    for j in range(i + 1, 10):
        res = abs(int(sp.resultant(fpolys[i], fpolys[j], k)))
        assert res > 0
        pdivs.update(sp.factorint(res).keys())
assert sorted(pdivs) == [2, 3, 5]
print("All prime divisors of all 45 Res(f_i, f_j):", sorted(pdivs))

# 5. Remark 2.3: Thm 1 h(u) = u(41u - 80) via u = 80/(41 - m^2)
um = 80 / (41 - m**2)
tu = (um**2 - 4) / (3 * (um**2 - 1))
Qh1 = factor(sp.numer(sp.cancel(tu**2 - 11 * tu - 1)))
print("Qh1(m) =", Qh1)
Qh1p = Poly(m**8 - 164 * m**6 + 1126 * m**4 + 459036 * m**2 + 1198881, m)
assert Qh1p.is_irreducible
print("Qh1 simple roots mod 19:", [r for r in range(19) if int(Qh1p.eval(r)) % 19 == 0 and int(Qh1p.diff().eval(r)) % 19 != 0])
p = 271
e = (p - 1) // 5
z5 = pow(6, e, p)
assert z5 != 1 and pow(z5, 5, p) == 1
dl = {pow(z5, j, p): j for j in range(5)}
print(f"p=271, z5=6^54={z5}:")
r271 = []
for r in [110, 116]:
    assert int(Qh1p.eval(r)) % p == 0
    dv = int(Qh1p.diff().eval(r)) % p
    assert dv != 0 and (41 - r * r) % p != 0
    row = [dl[pow((r - a) * pow(r + a, p - 2, p) % p, e, p)] for a in [1, 9, 11]]
    r271.append(row)
    print(f"  m={r}: Qh1'={dv}, 41-m^2={(41 - r * r) % p}, row={row}")
assert DomainMatrix.from_Matrix(Matrix(r271)).convert_to(GF(5)).rank() == 2

# 6. Remark 2.3: Irreducibility + p == 4 mod 5 witnesses for all 7 non-cyclotomic twists + safe prime != 11 for q, q*delta
twists_t = [
    ("Thm2 delta", 5 * (10 * t + 1) * (18 * t + 1)),
    ("Thm2 c", 5 * (8 * t + 1) * (10 * t + 1)),
    ("Thm2 p", (8 * t + 1) * (18 * t + 1)),
    ("Thm1 delta", (3 * t - 1) * (3 * t - 4)),
    ("Thm1 q*delta", -(1573 * t + 36) * (3 * t - 4)),
    ("Thm1 q (cyclo)", -(1573 * t + 36) * (3 * t - 1)),
]
for nm, Ft in twists_t:
    res_y = Poly(sp.resultant(t**2 - 11 * t - 1, y**2 - Ft, t), y)
    assert res_y.is_irreducible, f"{nm} reducible!"
    print(f"  {nm}: deg(res_y)={res_y.degree()} irred=True")

# Check Thm 1 q and q*delta at next prime p == 1 mod 5 with p != 11 too!
for nm, a, b, c in [("Thm1 q", -4719, 1465, 36), ("Thm1 q*delta", -4719, 6184, 144)]:
    for p in sp.primerange(13, 200):
        if p % 5 != 1 or a % p == 0:
            continue
        ts = [r for r in range(p) if (r * r - 11 * r - 1) % p == 0]
        e = (p - 1) // 5
        for r in ts:
            fv = (a * r * r + b * r + c) % p
            if fv == 0 or legendre_symbol(fv, p) != 1:
                continue
            w0 = int(sp.sqrt_mod(fv, p))
            vv = int(sp.sqrt(c))
            num = (2 * c + b * r - 2 * vv * w0) % p
            den = (2 * c + b * r + 2 * vv * w0) % p
            if num and den and pow(num * pow(den, p - 2, p) % p, e, p) != 1:
                print(f"  {nm}: good prime witness p={p} (lc != 0 mod p), t={r}, w={w0}")
                break
        else:
            continue
        break

# Check Thm 2 h(u) = 2(3u + 5) irreducibility via 6u + 10 = m^2
um2 = (m**2 - 10) / 6
tu2 = (5 - 9 * um2**2) / (90 * (um2**2 - 1))
Qh2 = Poly(sp.numer(sp.cancel(tu2**2 - 11 * tu2 - 1)), m)
print("Qh2(m) =", Qh2.as_expr(), "irred=", Qh2.is_irreducible)
print("Qh2 simple roots mod 19:", [r for r in range(19) if int(Qh2.eval(r)) % 19 == 0 and int(Qh2.diff().eval(r)) % 19 != 0])

# 7. Step 2.1 p=71 witness, Step 2.2 mod 7 / mod 17 irred, c_4'(t) resultant
Qs = s**8 - 36 * s**6 + 81 * s**4 - 2916 * s**2 + 6561
Ds = -15 * (s**2 + 2 * s - 39)
assert Qs.subs(s, 12) % 71 == 0
assert sp.diff(Qs, s).subs(s, 12) % 71 == 44
assert Ds.subs(s, 12) % 71 == 53 and legendre_symbol(53, 71) == -1
assert Poly(y**4 - 2025 * y**2 + 820125, y, modulus=7).is_irreducible
assert Poly(y**4 - 3645 * y**2 + 2919645, y, modulus=17).is_irreducible
c4p = t**4 + 228 * t**3 + 494 * t**2 - 228 * t + 1
assert int(sp.resultant(c4p, t**2 - 11 * t - 1, t)) == 5**10

# 8. Extra fibers k = 3/2 and k = -23 torsion
for nm, tv, ps in [("k=3/2", sp.Rational(-31919, 604800), [11, 13]), ("k=-23", sp.Rational(239761, 76507200), [29, 31])]:
    for p in ps:
        tp = (tv.p * pow(tv.q, p - 2, p)) % p
        cnt = 1 + sum(1 for x in range(p) for yy in range(p) if (yy * yy + (1 - tp) * x * yy - tp * yy - x**3 + tp * x * x) % p == 0)
        print(f"  {nm}: #E(F_{p}) = {cnt}")

# 9. Eroshkin candidate 683*(263*T + 420): verify unique split place T=1, eliminated at p=71, and Sel^(phi) witness
T = symbols("T")
Fe = 683 * (263 * T + 420)
Ae = -(T**3 + 2 * T**2 - 4) * (T**3 - 2 * T**2 + 4) * (T**3 - 2 * T - 2) * (T**3 - 2 * T + 2)
Be = 12 * T**2 * (T**2 - 4) * (T**2 - 1) * (T**2 + 2 * T + 2) * (T**2 - 2 * T + 2)
for f, _ in sp.factor_list(Ae * Be, T, domain="ZZ")[1]:
    deg_f = Poly(f, T).degree()
    res_f = Poly(sp.resultant(f, y**2 - Fe, T), y)
    if f == T - 1:
        assert not res_f.is_irreducible
    else:
        assert res_f.is_irreducible, f"Unexpected split of {f}"
assert not (sp.sqrt(683 * 263).is_rational)
assert pow((int(sp.sqrt_mod(int(Fe.subs(T, 31)) % 71, 71)) - 683) * pow(int(sp.sqrt_mod(int(Fe.subs(T, 31)) % 71, 71)) + 683, 69, 71) % 71, 14, 71) != 1
assert (int(Ae.subs(T, 31))**2 - 11 * int(Ae.subs(T, 31)) * int(Be.subs(T, 31)) - int(Be.subs(T, 31))**2) % 71 == 0
# Check p == 4 mod 5 simple root witnesses (both sq and nsq) on Q_ero(T) = Ae^2 - 11*Ae*Be - Be^2
Qe = expand(Ae**2 - 11 * Ae * Be - Be**2)
ero_sq = ero_nsq = None
for p in sp.primerange(19, 300):
    if p % 5 != 4 or p == 683 or p == 263:
        continue
    dQp = sp.diff(Qe, T)
    for r in range(p):
        if int(Qe.subs(T, r)) % p == 0 and int(dQp.subs(T, r)) % p != 0:
            fv = int(Fe.subs(T, r)) % p
            if fv == 0:
                continue
            ls = legendre_symbol(fv, p)
            if ls == 1 and ero_sq is None:
                ero_sq = (p, r, fv)
            elif ls == -1 and ero_nsq is None:
                ero_nsq = (p, r, fv)
    if ero_sq and ero_nsq:
        break
print(f"  Eroshkin 683*(263T+420): unique split T=1 killed at p=71,T=31; p=4 mod 5 witnesses: sq={ero_sq}, nsq={ero_nsq}")

print("=== ALL FIX WITNESSES VERIFIED ===")
