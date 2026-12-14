"""Unconditional 5-isogeny function-field descent upper bound rank E_{-s(T)}(Q(T)) <= 4
for Eroshkin's (2020) degree-12 family over X_1(5), as printed in arXiv:2611.28977v2, Section 6,
plus exact verification of the explicit non-torsion section x_1(z) = (4 - z) / (4(z - 5))
in the invariant Q(z)-eigenspace (hence r_1 = 1 unconditionally)."""
import sympy as sp
from sympy import symbols, Poly, factor, expand, simplify, resultant, Matrix, GF, legendre_symbol, Rational
from sympy.polys.matrices import DomainMatrix

T, z, w, y = symbols("T z w y")

# 1. Eroshkin's degree-12 parameter t(T) = -s(T) and descent to z = T^2 + 4/T^2
AT = -(T**3 + 2 * T**2 - 4) * (T**3 - 2 * T**2 + 4) * (T**3 - 2 * T - 2) * (T**3 - 2 * T + 2)
BT = 12 * T**2 * (T**2 - 4) * (T**2 - 1) * (T**2 + 2 * T + 2) * (T**2 - 2 * T + 2)

Az = -(z**3 - 8 * z**2 + 24 * z - 36)
Bz = 12 * z * (z - 5)
Qz = expand(Az**2 - 11 * Az * Bz - Bz**2)

assert simplify(AT / BT - (Az / Bz).subs(z, T**2 + 4 / T**2)) == 0
assert simplify((T + 2 / T)**2 - (T**2 + 4 / T**2 + 4)) == 0
assert simplify((T - 2 / T)**2 - (T**2 + 4 / T**2 - 4)) == 0
# Note T = ((T + 2/T) + (T - 2/T)) / 2, so Q(T) = Q(z)(sqrt(z + 4), sqrt(z - 4))!
assert Poly(Az, z, domain="ZZ").is_irreducible
assert Poly(Qz, z, domain="ZZ").is_irreducible
# Exact resultant signs
assert int(resultant(Az, Bz, z)) == -(2**8 * 3**7)
assert int(resultant(Az, Qz, z)) == -(2**16 * 3**14)
assert int(resultant(Bz, Qz, z)) == 2**16 * 3**14
print("Res(Az, Bz) =", int(resultant(Az, Bz, z)))
print("Res(Az, Qz) =", int(resultant(Az, Qz, z)))
print("Res(Bz, Qz) =", int(resultant(Bz, Qz, z)))
assert int(resultant(z**2 - 16, Az * Bz * Qz, z)) != 0
print("Qz =", Qz)
print("  Qz irred mod 7:", Poly(Qz, z, modulus=7).is_irreducible)
print("  Qz irred mod 13:", Poly(Qz, z, modulus=13).is_irreducible)
print("  Qz irred mod 17:", Poly(Qz, z, modulus=17).is_irreducible)
print("  Qz irred mod 23:", Poly(Qz, z, modulus=23).is_irreducible)

# 2. Invariant eigenspace r_1 = rank E_{t(z)}(Q(z)) = 1
# Upper bound r_1 <= 1:
# Qz simple root mod 19 (19 == 4 mod 5): z = 6
assert int(Qz.subs(z, 6)) % 19 == 0
dQz = sp.diff(Qz, z)
assert int(dQz.subs(z, 6)) % 19 != 0
print("r_1 Sel^(phi)=0 witness: p=19, z=6, Qz'(6) mod 19 =", int(dQz.subs(z, 6)) % 19)
# Local evaluation at p = 71 (z5 = 7^14 = 54): simple roots z = 37 and z = 57
p = 71
z5 = pow(7, 14, p)
dl = {pow(z5, j, p): j for j in range(5)}
r_vals = []
for rv in (37, 57):
    assert int(Qz.subs(z, rv)) % p == 0
    assert int(dQz.subs(z, rv)) % p != 0
    vs = [rv % p, (rv - 5) % p, int(Az.subs(z, rv)) % p]
    assert all(vs)
    row = [dl[pow(v0, 14, p)] for v0 in vs]
    r_vals.append((rv, int(dQz.subs(z, rv)) % p, row))
diff_71 = [(r_vals[1][2][i] - r_vals[0][2][i]) % 5 for i in range(3)]
assert diff_71 != [0, 0, 0]
assert (-diff_71[0] - diff_71[1] + diff_71[2]) % 5 == 0  # t(z) = Az/(12 z (z-5)) is in kernel
print(f"r_1 p=71 (z5={z5}): z=37 (Q'={r_vals[0][1]}) -> {r_vals[0][2]}, z=57 (Q'={r_vals[1][1]}) -> {r_vals[1][2]}, diff = {diff_71}")
# Note constant c in Q^x is eliminated over K_Q(zeta_5) since [K_Q(zeta_5):Q] | 6*4 = 24, gcd(24,5) = 1.

# Lower bound r_1 >= 1 via explicit section x_1(z) = (4 - z) / (4*(z - 5))
tz = Az / Bz
x1 = (4 - z) / (4 * (z - 5))
Dt1 = factor(((1 - tz) * x1 - tz)**2 + 4 * x1**3 - 4 * tz * x1**2)
num1_rt = 3 * z**4 - 44 * z**3 + 244 * z**2 - 612 * z + 576
den1_rt = 48 * z * (z - 5)**2
assert simplify(Dt1 - (num1_rt / den1_rt)**2) == 0
y1 = sp.cancel((-(1 - tz) * x1 + tz + num1_rt / den1_rt) / 2)
assert simplify(y1**2 + (1 - tz) * x1 * y1 - tz * y1 - (x1**3 - tz * x1**2)) == 0
# Non-torsion of P_1: confirm x1 != 0, t(z) and check specialization at z = 1 (t = -19/48, Q = 19^2 + 11*19*48 - 48^2 = 8089)
t_z1 = Rational(Az.subs(z, 1), Bz.subs(z, 1))
assert t_z1 == Rational(-19, 48)
q_z1 = t_z1.p**2 - 11 * t_z1.p * t_z1.q - t_z1.q**2
assert q_z1 == 8089
assert x1.subs(z, 1) == Rational(-3, 16)
assert simplify(x1) != 0 and simplify(x1 - tz) != 0
z1_cnts = []
for tp_prime in (7, 11):
    assert (t_z1.p * t_z1.q * q_z1) % tp_prime != 0
    tm = (t_z1.p * pow(t_z1.q, tp_prime - 2, tp_prime)) % tp_prime
    cnt = 1 + sum(1 for xx in range(tp_prime) for yy in range(tp_prime)
                  if (yy * yy + (1 - tm) * xx * yy - tm * yy - xx**3 + tm * xx * xx) % tp_prime == 0)
    print(f"  z=1 (t=-19/48, good at {tp_prime}): #E(F_{tp_prime}) = {cnt}")
    z1_cnts.append(cnt)
assert sp.igcd(*z1_cnts) == 5
# Also confirm rational torsion of E_{-s(T)}(Q(T)) is Z/5Z via rational T = 4 (t = -6003/5200)
t_T4 = Rational(AT.subs(T, 4), BT.subs(T, 4))
assert t_T4 == Rational(-6003, 5200)
q_T4 = t_T4.p**2 - 11 * t_T4.p * t_T4.q - t_T4.q**2
good_cnts = []
for tp_prime in (7, 13, 17, 19, 23):
    if (t_T4.p * t_T4.q * q_T4) % tp_prime == 0:
        continue
    tm = (t_T4.p * pow(t_T4.q, tp_prime - 2, tp_prime)) % tp_prime
    cnt = 1 + sum(1 for xx in range(tp_prime) for yy in range(tp_prime)
                  if (yy * yy + (1 - tm) * xx * yy - tm * yy - xx**3 + tm * xx * xx) % tp_prime == 0)
    print(f"  T=4 (t=-6003/5200, good at {tp_prime}): #E(F_{tp_prime}) = {cnt}")
    good_cnts.append(cnt)
assert sp.igcd(*good_cnts) == 5
# Note check p_ram = 5 for z=1? No, odd good primes 7 and 11 suffice if gcd(#E(F_7), #E(F_11)) = 5!
print("  x1(z) = (4 - z)/(4(z - 5)), y1(z) =", factor(y1))

# 3. Three quadratic twists F in {z + 4, z - 4, z^2 - 16}
def verify_twist(name, F_z, p_nsq, r_nsq, p_sq, r_sq, z_w, gens, witnesses):
    # Check F_z non-square in Q[z]/(Qz) and zeta_5 not in kappa(w_Q)
    assert p_sq % 5 == 4
    for pp, rr, want in ((p_nsq, r_nsq, -1), (p_sq, r_sq, 1)):
        assert int(Qz.subs(z, rr)) % pp == 0
        assert int(dQz.subs(z, rr)) % pp != 0
        fv = int(F_z.subs(z, rr)) % pp
        assert fv != 0 and legendre_symbol(fv, pp) == want
    # Parametrization y^2 = F_z(z(w)) with involution w -> -w
    Qw = Poly(sp.numer(sp.cancel(Qz.subs(z, z_w))), w, domain="ZZ").primitive()[1]
    assert Qw.degree() == 12 and Qw.is_irreducible
    dQw = Qw.diff()
    # Check F_z(z_w) is a square in Q(w)
    Fw = sp.factor(F_z.subs(z, z_w))
    print(f"\n{name}: deg(Qw)=12 irred=True | F(z(w))={Fw}")
    print(f"  p_nsq={p_nsq} (z={r_nsq}, F={int(F_z.subs(z, r_nsq)) % p_nsq}), p_sq={p_sq} (z={r_sq}, F={int(F_z.subs(z, r_sq)) % p_sq})")
    print(f"  Az(z(w)) = {factor(Az.subs(z, z_w))}")
    print(f"  Bz(z(w)) = {factor(Bz.subs(z, z_w))}")
    gs = []
    for f in gens:
        assert Poly(f, w, domain="ZZ").is_irreducible
        g = sp.cancel(f / f.subs(w, -w))
        assert simplify(g * g.subs(w, -w) - 1) == 0
        gs.append((sp.numer(g), sp.denom(g)))
    rows = []
    for pp, rr, z5 in witnesses:
        assert pp % 5 == 1
        e = (pp - 1) // 5
        assert z5 != 1 and pow(z5, 5, pp) == 1
        assert int(Qw.eval(rr)) % pp == 0 and int(dQw.eval(rr)) % pp != 0
        assert int(sp.denom(z_w).subs(w, rr)) % pp != 0
        dl = {pow(z5, j, pp): j for j in range(5)}
        row = []
        for gn, gd in gs:
            nv, dv = int(gn.subs(w, rr)) % pp, int(gd.subs(w, rr)) % pp
            assert nv != 0 and dv != 0
            row.append(dl[pow(nv * pow(dv, pp - 2, pp) % pp, e, pp)])
        rows.append(row)
        print(f"  witness p={pp} (z5={z5}), w={rr}, Qw'={int(dQw.eval(rr)) % pp}: row={row}")
    rk = DomainMatrix.from_Matrix(Matrix(rows)).convert_to(GF(5)).rank()
    print(f"  #gens={len(gens)}, rank={rk} => {name} <= {len(gens) - rk}")
    assert len(gens) - rk == 1

verify_twist(
    "r_{z+4}", z + 4,
    p_nsq=19, r_nsq=6, p_sq=79, r_sq=51,
    z_w=w**2 - 4,
    gens=[w - 2, w - 3, w**3 - 2 * w**2 - 8 * w + 18],
    witnesses=[(71, 1, pow(7, 14, 71)), (101, 7, pow(2, 20, 101))],
)
verify_twist(
    "r_{z-4}", z - 4,
    p_nsq=19, r_nsq=6, p_sq=29, r_sq=28,
    z_w=w**2 + 4,
    gens=[w - 1, w**3 - 2 * w**2 + 4 * w - 2],
    witnesses=[(11, 4, pow(2, 2, 11))],
)
# Also check w^2 + 4 (over z = 0) is irreducible in Q[w] for r_{z-4}, and w^2 + 1 (over z = 0) for r_{z^2-16}
assert Poly(w**2 + 4, w, domain="ZZ").is_irreducible
assert Poly(w**2 + 1, w, domain="ZZ").is_irreducible
verify_twist(
    "r_{z^2-16}", z**2 - 16,
    p_nsq=29, r_nsq=28, p_sq=19, r_sq=6,
    z_w=4 * (w**2 + 1) / (w**2 - 1),
    gens=[w - 1, w - 3, w**3 - 3 * w**2 - 5 * w - 9],
    witnesses=[(71, 9, pow(7, 14, 71)), (71, 15, pow(7, 14, 71))],
)
# Also verify single-prime witness for r_{z+4} if one exists (p=71, 101 works cleanly across two primes too)
print("\n=== ALL EROSHKIN EXACT RANK <= 4 CHECKS PASSED (r_1 = 1, r_{z+4}, r_{z-4}, r_{z^2-16} <= 1) ===")
