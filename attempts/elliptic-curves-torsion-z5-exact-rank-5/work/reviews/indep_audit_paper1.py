#!/opt/homebrew/bin/python3.11
"""Independent computational audit of paper/main.tex.

Written from scratch for blind referee evaluation. Parses large integers,
polynomials, M_8, and Table 1 directly from paper/main.tex to verify zero
transcription errors, and re-checks every algebraic and arithmetic claim.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction
from pathlib import Path
import sympy as sp

TEX_PATH = Path(
    str(Path(__file__).resolve().parents[2] / "paper/main.tex")
)
TEX = TEX_PATH.read_text(encoding="utf-8")

FAILURES: list[str] = []
WARNINGS: list[str] = []


def check(cond: bool, msg: str) -> None:
    if cond:
        print(f"[PASS] {msg}")
    else:
        print(f"[FAIL] {msg}")
        FAILURES.append(msg)


def warn(msg: str) -> None:
    print(f"[WARN] {msg}")
    WARNINGS.append(msg)


def count_ec_fp(a1: int, a2: int, a3: int, a4: int, a6: int, p: int) -> int:
    """Brute-force point count #E(F_p) on long Weierstrass model."""
    b2 = (a1 * a1 + 4 * a2) % p
    b4 = (2 * a4 + a1 * a3) % p
    b6 = (a3 * a3 + 4 * a6) % p
    cnt = 1  # point at infinity
    for x in range(p):
        rhs = (4 * x**3 + b2 * x**2 + 2 * b4 * x + b6) % p
        if rhs == 0:
            cnt += 1
        elif pow(rhs, (p - 1) // 2, p) == 1:
            cnt += 2
    return cnt


def count_Et_fp(t_num: int, t_den: int, p: int) -> int:
    inv_d = pow(t_den, -1, p)
    t = (t_num * inv_d) % p
    assert t != 0 and (t * t - 11 * t - 1) % p != 0, f"Bad reduction at p={p}"
    return count_ec_fp(1 - t, -t, -t, 0, 0, p)


def ec_add(P, Q, a1, a2, a3, a4, a6, mod=None):
    """Exact group law on long Weierstrass curve over Q (Fraction) or F_p."""
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if mod is None:
        if sp.simplify(x1 - x2) == 0 if isinstance(x1, sp.Expr) or isinstance(x2, sp.Expr) else x1 == x2:
            denom = y1 + y2 + a1 * x2 + a3
            if (sp.simplify(denom) == 0) if isinstance(denom, sp.Expr) else (denom == 0):
                return None
            lam = (3 * x1**2 + 2 * a2 * x1 + a4 - a1 * y1) / (2 * y1 + a1 * x1 + a3)
        else:
            lam = (y2 - y1) / (x2 - x1)
        nu = y1 - lam * x1
        x3 = lam**2 + a1 * lam - a2 - x1 - x2
        y3 = -(lam + a1) * x3 - nu - a3
        if isinstance(x3, sp.Expr) or isinstance(y3, sp.Expr):
            return (sp.cancel(x3), sp.cancel(y3))
        return (x3, y3)
    p = mod
    if (x1 - x2) % p == 0:
        if (y1 + y2 + a1 * x2 + a3) % p == 0:
            return None
        num = (3 * x1 * x1 + 2 * a2 * x1 + a4 - a1 * y1) % p
        den = (2 * y1 + a1 * x1 + a3) % p
        lam = (num * pow(den, -1, p)) % p
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p
    nu = (y1 - lam * x1) % p
    x3 = (lam * lam + a1 * lam - a2 - x1 - x2) % p
    y3 = (-(lam + a1) * x3 - nu - a3) % p
    return (x3, y3)


def ec_mul(n: int, P, a1, a2, a3, a4, a6, mod=None):
    R = None
    Q = P
    if n < 0:
        n = -n
        if Q is not None:
            x, y = Q
            Q = (x, (-y - a1 * x - a3) % mod if mod else (-y - a1 * x - a3))
    while n > 0:
        if n & 1:
            R = ec_add(R, Q, a1, a2, a3, a4, a6, mod)
        Q = ec_add(Q, Q, a1, a2, a3, a4, a6, mod)
        n >>= 1
    return R


def ec_on_curve(P, a1, a2, a3, a4, a6, mod=None) -> bool:
    if P is None:
        return True
    x, y = P
    lhs = y**2 + a1 * x * y + a3 * y
    rhs = x**3 + a2 * x**2 + a4 * x + a6
    if mod is not None:
        return (lhs - rhs) % mod == 0
    return sp.simplify(lhs - rhs) == 0


def dlog5(x: int, p: int, z5: int) -> int:
    x %= p
    assert x != 0, f"Cannot take dlog5 of 0 mod {p}"
    assert (p - 1) % 5 == 0
    assert pow(z5, 5, p) == 1 and z5 % p != 1
    val = pow(x, (p - 1) // 5, p)
    for j in range(5):
        if pow(z5, j, p) == val:
            return j
    raise AssertionError(f"Value {val} not in <{z5}> mod {p}")


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    r = pow(a, (p - 1) // 2, p)
    return 1 if r == 1 else -1


def f5_rank(rows: list[list[int]]) -> int:
    if not rows:
        return 0
    M = sp.Matrix([[x % 5 for x in r] for r in rows])
    dm = M.to_DM().convert_to(sp.GF(5))
    return dm.rank()


def parse_tex_int(name: str) -> int:
    pat = rf"{re.escape(name)}\s*&\s*=\s*([0-9]+)"
    m = re.search(pat, TEX)
    if not m:
        pat2 = rf"{re.escape(name)}\s*=\s*([0-9]+)"
        m = re.search(pat2, TEX)
    assert m, f"Could not find integer {name} in main.tex"
    return int(m.group(1))


def parse_latex_poly(expr: str, var: sp.Symbol) -> sp.Poly:
    cleaned = (
        expr.replace("&", "")
        .replace("\\quad", "")
        .replace("\\\\", "")
        .replace("{", "")
        .replace("}", "")
        .replace("\n", " ")
        .strip()
    )
    cleaned = re.sub(r"\s+", "", cleaned)
    vname = var.name
    cleaned = re.sub(rf"(\d)({vname})", r"\1*\2", cleaned)
    cleaned = cleaned.replace("^", "**")
    return sp.Poly(sp.sympify(cleaned, locals={vname: var}), var, domain=sp.ZZ)


def f5P_eval(t: Fraction, x: Fraction, y: Fraction) -> Fraction:
    return (y**2 * (y - t * x)) / (x - t) ** 2


def selmer_Q(A: int, B: int):
    g = math.gcd(abs(A), abs(B))
    A //= g
    B //= g
    assert (A * B) % 5 == 0
    Q = A * A - 11 * A * B - B * B
    assert math.gcd(abs(A * B), abs(Q)) == 1
    fac_AB = sp.factorint(abs(A * B))
    fac_Q = sp.factorint(abs(Q))
    assert all(sp.isprime(p) for p in fac_AB)
    assert all(sp.isprime(q) for q in fac_Q)
    S1 = sorted(p for p in fac_AB if p != 5)
    S21 = sorted(q for q in fac_Q if q % 5 == 1)
    S24 = sorted(q for q in fac_Q if q % 5 == 4)
    assert set(S21) | set(S24) == set(fac_Q.keys())
    cols = [5] + S1
    rows = []
    for q in S21:
        g_q = sp.primitive_root(q)
        z5 = pow(g_q, (q - 1) // 5, q)
        rows.append([dlog5(ell, q, z5) for ell in cols])
    rk = f5_rank(rows)
    d_phi = len(S21) - rk
    d_phihat = 1 + len(S1) - rk
    w = (-1) ** (len(S1) + len(S21))
    return {
        "A": A,
        "B": B,
        "Q": Q,
        "S1": S1,
        "S21": S21,
        "S24": S24,
        "rk": rk,
        "d_phi": d_phi,
        "d_phihat": d_phihat,
        "w": w,
        "bound": d_phi + d_phihat - 1,
    }


def audit_section2() -> None:
    print("\n=== SECTION 2: Preliminaries ===")
    t, x, y, X, Y, z = sp.symbols("t x y X Y z")
    a1, a2, a3, a4, a6 = 1 - t, -t, -t, sp.Integer(0), sp.Integer(0)

    P = (sp.Integer(0), sp.Integer(0))
    P2 = tuple(sp.factor(c) for c in ec_mul(2, P, a1, a2, a3, a4, a6))
    P3 = tuple(sp.factor(c) for c in ec_mul(3, P, a1, a2, a3, a4, a6))
    P4 = tuple(sp.factor(c) for c in ec_mul(4, P, a1, a2, a3, a4, a6))
    P5 = ec_mul(5, P, a1, a2, a3, a4, a6)
    check(P2 == (t, t**2) and P3 == (t, 0) and P4 == (0, t) and P5 is None, "Multiples of P=(0,0)")

    b2 = sp.expand(a1**2 + 4 * a2)
    b4 = sp.expand(2 * a4 + a1 * a3)
    b6 = sp.expand(a3**2 + 4 * a6)
    b8 = sp.expand(a1**2 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3**2 - a4**2)
    c4 = sp.expand(b2**2 - 24 * b4)
    c6 = sp.expand(-(b2**3) + 36 * b2 * b4 - 216 * b6)
    Delta = sp.factor(-(b2**2) * b8 - 8 * b4**3 - 27 * b6**2 + 9 * b2 * b4 * b6)
    check(b2 == t**2 - 6 * t + 1, "b2")
    check(b4 == sp.expand(t * (t - 1)), "b4")
    check(b6 == t**2, "b6")
    check(b8 == -(t**3), "b8")
    check(c4 == t**4 - 12 * t**3 + 14 * t**2 + 12 * t + 1, "c4")
    check(c6 == sp.expand(-(t**2 + 1) * (t**4 - 18 * t**3 + 74 * t**2 + 18 * t + 1)), "c6")
    check(Delta == t**5 * (t**2 - 11 * t - 1), "Delta")

    qpoly = t**2 - 11 * t - 1
    check(sp.resultant(c4, qpoly, t) == 25, "Res(c4, t^2-11t-1) = 25")
    check(sp.discriminant(qpoly, t) == 125, "disc(t^2-11t-1) = 125")
    check(c4.subs(t, 0) == 1 and c6.subs(t, 0) == -1, "c4(0)=1, c6(0)=-1")
    check(sp.resultant(c4**3, Delta, t) == 5**6, "Res(c4^3, Delta) = 5^6")

    # Independent Velu quotient for F+ = {P, 2P}
    v_sum = sp.Integer(0)
    w_sum = sp.Integer(0)
    for xQ, yQ in [P, P2]:
        gx = 3 * xQ**2 + 2 * a2 * xQ + a4 - a1 * yQ
        gy = -(2 * yQ + a1 * xQ + a3)
        vQ = 2 * gx - a1 * gy
        uQ = gy**2
        v_sum += vQ
        w_sum += uQ + xQ * vQ
    a4p = sp.expand(a4 - 5 * v_sum)
    a6p = sp.expand(a6 - b2 * v_sum - 7 * w_sum)
    check(a4p == -5 * t**3 - 10 * t**2 + 5 * t, "Velu a4'")
    check(a6p == -(t**5) - 10 * t**4 + 5 * t**3 - 15 * t**2 + t, "Velu a6'")
    b2p = b2
    b4p = sp.expand(2 * a4p + a1 * a3)
    b6p = sp.expand(a3**2 + 4 * a6p)
    b8p = sp.expand(a1**2 * a6p + 4 * a2 * a6p - a1 * a3 * a4p + a2 * a3**2 - a4p**2)
    c4p = sp.expand(b2p**2 - 24 * b4p)
    c6p = sp.expand(-(b2p**3) + 36 * b2p * b4p - 216 * b6p)
    Deltap = sp.factor(-(b2p**2) * b8p - 8 * b4p**3 - 27 * b6p**2 + 9 * b2p * b4p * b6p)
    check(c4p == t**4 + 228 * t**3 + 494 * t**2 - 228 * t + 1, "c4'")
    check(Deltap == t * (t**2 - 11 * t - 1) ** 5, "Delta'")
    check(c4p.subs(t, 0) == 1 and c6p.subs(t, 0) == -1, "c4'(0)=1, c6'(0)=-1")
    check(sp.resultant(c4p, qpoly, t) == 5**10, "Res(c4', t^2-11t-1) = 5^10")

    # Isomorphism E_{-1/t} -> E_t
    x_sub = t + t**2 * X
    y_sub = t**2 + t**3 * X + t**3 * Y
    eq_Et = y**2 + (1 - t) * x * y - t * y - (x**3 - t * x**2)
    eq_Em = Y**2 + (1 + 1 / t) * X * Y + (1 / t) * Y - (X**3 + (1 / t) * X**2)
    ratio = sp.simplify(eq_Et.subs({x: x_sub, y: y_sub}) / (t**6 * eq_Em))
    check(ratio == 1, "Isomorphism E_{-1/t} -> E_t")
    check((x_sub.subs({X: 0, Y: 0}), y_sub.subs({X: 0, Y: 0})) == P2, "Isomorphism maps (0,0) to 2P")

    # Divisors of y, y - t*x, x - t
    check(sp.factor(eq_Et.subs(y, 0)) == -(x**2) * (x - t), "div(y) = 2(P)+(3P)-3(O)")
    check(sp.factor(eq_Et.subs(y, t * x)) == -x * (x - t) ** 2, "div(y-tx) = (P)+2(2P)-3(O)")
    check(sp.factor(eq_Et.subs(x, t)) == y * (y - t**2), "div(x-t) = (2P)+(3P)-2(O)")
    f5P = y**2 * (y - t * x) / (x - t) ** 2
    check(sp.simplify(f5P.subs({x: P4[0], y: P4[1]})) == t, "f_{5,P}(4P) = t")


def audit_section3_and_rem31() -> None:
    print("\n=== SECTION 3: Theorem 1.1 (Curve C') ===")
    k, s, v, y, X, Y, u, m = sp.symbols("k s v y X Y u m")
    u_k = (3 * k**4 + 16 * k**3 - 18 * k**2 - 16 * k + 3) / (3 * (k**2 + 1) ** 2)
    u_s = 5 * (s**2 - 9) / (3 * (s**2 + 9))
    s_k = 6 * (k**2 + k - 1) / (k**2 - 4 * k - 1)
    check(sp.simplify(u_s.subs(s, s_k) - u_k) == 0, "u(s(k)) = u(k)")

    t_of_u = (5 - 9 * u**2) / (90 * (u**2 - 1))
    A_s = -(s**2 - 3 * s - 9) * (s**2 + 3 * s - 9)
    B_s = 2 * (s - 6) * (s + 6) * (2 * s - 3) * (2 * s + 3)
    check(sp.simplify(t_of_u.subs(u, u_s) - A_s / B_s) == 0, "t(s) = A(s)/B(s)")

    Q_s = s**8 - 36 * s**6 + 81 * s**4 - 2916 * s**2 + 6561
    check(sp.expand(A_s**2 - 11 * A_s * B_s - B_s**2 - 25 * Q_s) == 0, "A^2-11AB-B^2 = 25 Q(s)")

    h_s = 5 * (s**2 + 9)
    D_s = -15 * (s**2 + 2 * s - 39)
    F2_s = sp.expand(D_s * h_s / 25)
    check(F2_s == sp.expand(-3 * (s**2 + 9) * (s**2 + 2 * s - 39)), "F2(s)")

    quad_k = (s - 6) * k**2 - (4 * s + 6) * k - (s - 6)
    check(sp.simplify(quad_k.subs(s, s_k)) == 0, "Defining quadratic for k over Q(s)")
    check(sp.expand(sp.discriminant(quad_k, k) - 4 * h_s) == 0, "disc(quad_k) = 4 h(s)")
    check(sp.simplify(2 * (3 * u_s + 5) - h_s * (2 * s / (s**2 + 9)) ** 2) == 0, "2(3u+5) ~ h(s)")
    Cprime_rhs = -5 * (3 * k**4 + 116 * k**3 - 218 * k**2 - 116 * k + 3)
    check(sp.simplify(D_s.subs(s, s_k) - 9 * Cprime_rhs / (k**2 - 4 * k - 1) ** 2) == 0, "D(s(k)) identity")

    # Pairwise resultants and squarefreeness
    polys = [("A", A_s), ("B", B_s), ("Q", Q_s), ("D", D_s), ("h", h_s)]
    for name, poly in polys:
        p_zz = sp.Poly(poly, s, domain=sp.QQ)
        check(sp.gcd(p_zz, p_zz.diff()).degree() == 0, f"{name}(s) squarefree over Q")
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            n1, p1 = polys[i]
            n2, p2 = polys[j]
            res = sp.resultant(p1, p2, s)
            check(res != 0, f"Res({n1}, {n2}) != 0 ({res})")
    check(sp.resultant(A_s, Q_s, s) == 2**8 * 3**32, "Res(A, Q) = 2^8 3^32")
    check(sp.resultant(B_s, Q_s, s) == 2**8 * 3**32, "Res(B, Q) = 2^8 3^32")
    check(sp.resultant(A_s * B_s, Q_s, s) == 2**16 * 3**64, "Res(AB, Q) = 2^16 3^64")
    check(sp.Poly(Q_s, s, domain=sp.QQ).is_irreducible, "Q(s) irreducible over Q")

    t_inf = Fraction(-1, 8)
    check(t_inf**5 * (t_inf**2 - 11 * t_inf - 1) == Fraction(-25, 2**21), "Delta(-1/8) = -25/2^21")

    # Step 1: C_D
    check(D_s.subs(s, -6) == 15**2, "(-6, 15) on C_D")
    s_v = -6 * (v**2 + 5 * v - 10) / (v**2 + 15)
    y_v = -15 * (v**2 - 10 * v - 15) / (v**2 + 15)
    sig_v = 5 * (v + 3) / (v - 5)
    check(sp.simplify(y_v**2 - D_s.subs(s, s_v)) == 0, "y(v)^2 = D(s(v))")
    check(sp.simplify((y_v - 15) / (s_v + 6) - v) == 0, "v = (y-15)/(s+6) left inverse")
    v_of_sy = (y - 15) / (s + 6)
    s_back = sp.factor(sp.together(s_v.subs(v, v_of_sy) - s))
    y_back = sp.factor(sp.together(y_v.subs(v, v_of_sy) - y))
    check(sp.rem(sp.numer(s_back), y**2 - D_s, y) == 0, "s(v(s,y)) = s on C_D")
    check(sp.rem(sp.numer(y_back), y**2 - D_s, y) == 0, "y(v(s,y)) = y on C_D")
    check(
        sp.simplify(s_v.subs(v, sig_v) - s_v) == 0
        and sp.simplify(y_v.subs(v, sig_v) + y_v) == 0
        and sp.simplify(sig_v.subs(v, sig_v) - v) == 0,
        "sigma(v) involution on C_D",
    )

    m_qv = re.search(r"Q_v\(v\)\s*&=(.*?)\\end\{align\*\}", TEX, re.S)
    assert m_qv, "Could not parse Q_v(v)"
    Qv_tex = parse_latex_poly(m_qv.group(1), v)
    Qv_exact = sp.Poly(sp.cancel((v**2 + 15) ** 8 * Q_s.subs(s, s_v)) / 6561, v, domain=sp.ZZ)
    check(Qv_tex == Qv_exact, "Q_v(v) in paper matches (v^2+15)^8 Q(s(v))/6561 verbatim")
    check(Qv_exact.is_irreducible, "Q_v(v) irreducible over Q")

    Q_diff = sp.diff(Q_s, s)
    check(int(Q_s.subs(s, 12)) % 71 == 0, "Q(12) == 0 mod 71")
    check(int(Q_diff.subs(s, 12)) % 71 == 44, "Q'(12) == 44 mod 71")
    check(int(D_s.subs(s, 12)) % 71 == 53 and legendre(53, 71) == -1, "D(12) == 53 (nsq) mod 71")
    Qv_diff = Qv_exact.diff()
    check(int(Qv_exact.eval(9)) % 109 == 0 and int(Qv_diff.eval(9)) % 109 == 75, "Q_v(9)=0, Q_v'(9)=75 mod 109")

    numA = sp.expand(sp.cancel((v**2 + 15) ** 4 * A_s.subs(s, s_v)))
    numB = sp.expand(sp.cancel((v**2 + 15) ** 4 * B_s.subs(s, s_v)))
    check(
        numA == sp.expand(-405 * (v**2 - 5) * (v**2 + 10 * v + 5) * (v**4 + 30 * v**3 - 20 * v**2 - 550 * v + 475)),
        "num(A(s(v))) exact",
    )
    check(
        numB == sp.expand(16200 * (v - 5) * (v - 1) * (v + 5) * (2 * v**2 + 5 * v + 5) * (3 * v**2 + 20 * v - 55)),
        "num(B(s(v))) exact",
    )
    for inert_p, base_p in [
        (v**4 + 30 * v**3 - 20 * v**2 - 550 * v + 475, s**2 + 3 * s - 9),
        (2 * v**2 + 5 * v + 5, s - 6),
        (3 * v**2 + 20 * v - 55, 2 * s + 3),
    ]:
        check(sp.Poly(inert_p, v, domain=sp.QQ).is_irreducible, f"Inert factor {inert_p} irred")
        d = sp.Poly(inert_p, v).degree()
        ratio_sig = sp.simplify((v - 5) ** d * inert_p.subs(v, sig_v) / inert_p)
        check(ratio_sig.is_number, f"Inert factor {inert_p} sigma-invariant (ratio={ratio_sig})")
        check(sp.simplify(sp.numer(sp.together(base_p.subs(s, s_v))) / inert_p).is_number, f"{inert_p} lies over {base_p}")

    g1 = (v - 5) ** 2 / 40
    g2 = 5 * (v - 1) ** 2 / (2 * (v + 5) ** 2)
    g3 = 4 * (v**2 - 5) ** 2 / (v**2 + 10 * v + 5) ** 2
    for idx, gi in enumerate([g1, g2, g3], 1):
        check(sp.simplify(gi.subs(v, sig_v) * gi) == 1, f"g_{idx}(sigma(v)) = g_{idx}(v)^(-1)")

    check(pow(2, 20, 101) == 95, "2^20 == 95 mod 101")
    for r, qvp, r2p15, exp_row in [(44, 77, 32, [3, 1, 0]), (72, 94, 48, [0, 2, 1])]:
        check(int(Qv_exact.eval(r)) % 101 == 0, f"Q_v({r}) == 0 mod 101")
        check(int(Qv_diff.eval(r)) % 101 == qvp, f"Q_v'({r}) == {qvp} mod 101")
        check((r * r + 15) % 101 == r2p15, f"{r}^2+15 == {r2p15} mod 101")
        row = []
        for gi in [g1, g2, g3]:
            val = Fraction(int(sp.numer(gi.subs(v, r))), int(sp.denom(gi.subs(v, r))))
            assert val.numerator % 101 != 0 and val.denominator % 101 != 0
            row.append(dlog5(val.numerator * pow(val.denominator, -1, 101), 101, 95))
        check(row == exp_row, f"r={r} dlog row = {exp_row}")
    # Check P5 cross-check (line 322)
    P7_s = 2 * s**7 + 21 * s**6 - 54 * s**5 - 1161 * s**4 - 1701 * s**3 + 15552 * s**2 + 45198 * s + 30618
    x5_s = -(s**2 - 3 * s - 9) * P7_s / (3 * (s - 6) ** 2 * (s + 3) ** 2 * (s + 6) * (2 * s + 3) ** 2 * (s**2 + 2 * s - 39))
    ts = A_s / B_s
    Dt_x5 = sp.factor(((1 - ts) * x5_s - ts) ** 2 + 4 * (x5_s**3 - ts * x5_s**2))
    Dt_x5_v = sp.factor(Dt_x5.subs(s, s_v))
    check(sp.simplify(Dt_x5_v) != 0, "Computed Dt(x5(s(v)))")
    # Extract exact square root of Dt_x5_v by factoring polynomials
    num_d, den_d = sp.fraction(sp.together(Dt_x5_v))
    c_n, fac_n = sp.factor_list(sp.Poly(num_d, v, domain=sp.ZZ))
    c_d, fac_d = sp.factor_list(sp.Poly(den_d, v, domain=sp.ZZ))
    is_sq_n = sp.integer_nthroot(c_n, 2)[1] and all(e % 2 == 0 for _, e in fac_n)
    is_sq_d = sp.integer_nthroot(c_d, 2)[1] and all(e % 2 == 0 for _, e in fac_d)
    check(is_sq_n and is_sq_d, "Dt(x5(s(v))) is an exact square in Q(v)")
    # Fast exact Poly check over ZZ[v] for f_{5,P}(P5) in g1^-1 g2^3 g3^-1 (Q(v)^x)^5
    def to_rat_poly(expr):
        n_e, d_e = sp.fraction(sp.together(expr))
        return sp.Poly(sp.expand(n_e), v, domain=sp.ZZ), sp.Poly(sp.expand(d_e), v, domain=sp.ZZ)

    def is_zz_poly_5th_power(poly: sp.Poly) -> bool:
        c0, prim = poly.primitive()
        if not sp.integer_nthroot(abs(int(c0)), 5)[1]:
            return False
        _, sqfs = prim.sqf_list()
        return all(e % 5 == 0 for _, e in sqfs)

    if is_sq_n and is_sq_d:
        rn_p = sp.Poly(sp.expand(sp.integer_nthroot(c_n, 2)[0] * sp.prod(p.as_expr() ** (e // 2) for p, e in fac_n)), v, domain=sp.ZZ)
        rd_p = sp.Poly(sp.expand(sp.integer_nthroot(c_d, 2)[0] * sp.prod(p.as_expr() ** (e // 2) for p, e in fac_d)), v, domain=sp.ZZ)
        tn, td = to_rat_poly(ts.subs(s, s_v))
        xn, xd = to_rat_poly(x5_s.subs(s, s_v))
        # g1^-1 g2^3 g3^-1
        gn, gd = to_rat_poly(g2**3 / (g1 * g3))
        ok_p5 = False
        for sgn in (1, -1):
            # y = (sgn * rn/rd - (td - tn)/td * xn/xd + tn/td) / 2
            yn = sgn * rn_p * td * xd - (td - tn) * xn * rd_p + tn * xd * rd_p
            yd = 2 * rd_p * td * xd
            gg = sp.gcd(yn, yd)
            yn, yd = yn.exquo(gg), yd.exquo(gg)
            # y - t*x = (yn*td*xd - yd*tn*xn) / (yd*td*xd)
            an = yn * td * xd - yd * tn * xn
            ad = yd * td * xd
            gg = sp.gcd(an, ad)
            an, ad = an.exquo(gg), ad.exquo(gg)
            # x - t = (xn*td - xd*tn) / (xd*td)
            bn = xn * td - xd * tn
            bd = xd * td
            gg = sp.gcd(bn, bd)
            bn, bd = bn.exquo(gg), bd.exquo(gg)
            vn = yn * yn * an * bd * bd * gd
            vd = yd * yd * ad * bn * bn * gn
            gg = sp.gcd(vn, vd)
            vn, vd = vn.exquo(gg), vd.exquo(gg)
            if is_zz_poly_5th_power(vn) and is_zz_poly_5th_power(vd):
                ok_p5 = True
        check(ok_p5, "f_{5,P}(P5) in g1^(-1) g2^3 g3^(-1) (Q(v)^x)^5 (for suitable sign of y5)")

    # Step 2: C_Dh and E_W
    check(F2_s.subs(s, -6) == 45**2, "w1 = (-6, 45) on C_Dh")
    u0 = s + 6
    X_map = (90 * (y + 45) + 810 * u0) / u0**2
    Y_map = -810 * (59 * u0**2 - 90 * u0 - 10 * y - 450) / u0**3
    a1W, a2W, a3W, a4W, a6W = 18, -531, 5940, 24300, -12903300
    eq_W = Y**2 + a1W * X * Y + a3W * Y - (X**3 + a2W * X**2 + a4W * X + a6W)
    sub_W = sp.numer(sp.together(eq_W.subs({X: X_map, Y: Y_map})))
    check(sp.rem(sub_W, y**2 - F2_s, y) == 0, "(X, Y) maps C_Dh onto E_W")

    u0_inv = 90 * (X - 531) / Y
    y_inv = (X * u0_inv**2 - 810 * u0_inv - 4050) / 90
    check(sp.rem(sp.numer(sp.together(u0_inv.subs({X: X_map, Y: Y_map}) - u0)), y**2 - F2_s, y) == 0, "u0 inverse")
    check(sp.rem(sp.numer(sp.together(y_inv.subs({X: X_map, Y: Y_map}) - y)), y**2 - F2_s, y) == 0, "y inverse")
    check(sp.rem(sp.numer(sp.together(X_map.subs({s: u0_inv - 6, y: y_inv}) - X)), eq_W, Y) == 0, "X inverse")
    check(sp.rem(sp.numer(sp.together(Y_map.subs({s: u0_inv - 6, y: y_inv}) - Y)), eq_W, Y) == 0, "Y inverse")

    # Scaling (X, Y) = (9 X', 27 Y')
    Xp, Yp = sp.symbols("Xp Yp")
    eq_Wp = sp.expand(eq_W.subs({X: 9 * Xp, Y: 27 * Yp}) / 729)
    check(
        eq_Wp == Yp**2 + 6 * Xp * Yp + 220 * Yp - (Xp**3 - 59 * Xp**2 + 300 * Xp - 17700),
        "Scaled model [6, -59, 220, 300, -17700]",
    )
    b2W = a1W**2 + 4 * a2W
    b4W = 2 * a4W + a1W * a3W
    b6W = a3W**2 + 4 * a6W
    b8W = a1W**2 * a6W + 4 * a2W * a6W - a1W * a3W * a4W + a2W * a3W**2 - a4W**2
    DeltaW = -(b2W**2) * b8W - 8 * b4W**3 - 27 * b6W**2 + 9 * b2W * b4W * b6W
    check(DeltaW == -(2**15) * 3**12 * 5**3 * 13**2, "Delta(E_W) = -2^15 3^12 5^3 13^2")

    check(count_ec_fp(a1W, a2W, a3W, a4W, a6W, 7) == 8, "#E_W(F_7) = 8")
    check(
        int(Q_s.subs(s, 12)) % 139 == 0
        and int(Q_diff.subs(s, 12)) % 139 == 72
        and int(F2_s.subs(s, 12)) % 139 == 3
        and legendre(3, 139) == -1,
        "C_Dh p=139 witness",
    )
    check(
        int(Q_s.subs(s, 5)) % 109 == 0
        and int(Q_diff.subs(s, 5)) % 109 == 35
        and int(F2_s.subs(s, 5)) % 109 == 81,
        "C_Dh p=109 witness",
    )

    check(F2_s.subs(s, 6) == -1215 and -1215 == -(3**5) * 5, "F2(6) = -1215")
    check(F2_s.subs(s, sp.Rational(-3, 2)) == sp.Rational(21465, 16) and 21465 == 3**4 * 5 * 53, "F2(-3/2) = 21465/16")
    r_m = sp.Poly(sp.resultant(s**2 - 3 * s - 9, y**2 - F2_s, s), y, domain=sp.ZZ)
    check(r_m == sp.Poly(y**4 - 2025 * y**2 + 820125, y, domain=sp.ZZ), "Res(s^2-3s-9, y^2-F2)")
    check(sp.Poly(r_m.as_expr(), y, modulus=7).is_irreducible, "Res_m irred mod 7")
    r_p = sp.Poly(sp.resultant(s**2 + 3 * s - 9, y**2 - F2_s, s), y, domain=sp.ZZ)
    check(r_p == sp.Poly(y**4 - 3645 * y**2 + 2919645, y, domain=sp.ZZ), "Res(s^2+3s-9, y^2-F2)")
    check(sp.Poly(r_p.as_expr(), y, modulus=17).is_irreducible, "Res_p irred mod 17")
    check(F2_s.subs(s, -6) == 45**2 and F2_s.subs(s, sp.Rational(3, 2)) == sp.Rational(135, 4) ** 2, "Split places s=-6, 3/2")

    # Series expansion at w1 = (-6, 45) and w1' = (-6, -45)
    t_loc = sp.Symbol("t_loc")
    F2_loc = sp.expand(F2_s.subs(s, -6 + t_loc))
    y_plus = sp.series(45 * sp.sqrt(F2_loc / 2025), t_loc, 0, 5)
    y_minus = -y_plus
    X_w1p = sp.limit(X_map.subs({s: -6 + t_loc, y: y_minus.removeO()}), t_loc, 0)
    Y_w1p = sp.limit(Y_map.subs({s: -6 + t_loc, y: y_minus.removeO()}), t_loc, 0)
    X_w1 = sp.series(X_map.subs({s: -6 + t_loc, y: y_plus.removeO()}), t_loc, 0, 1)
    Y_w1 = sp.series(Y_map.subs({s: -6 + t_loc, y: y_plus.removeO()}), t_loc, 0, 1)
    check(X_w1.getO() is not None and sp.degree(sp.denom(sp.together(X_w1.removeO())), t_loc) == 2, "w1 maps to pole order 2 in X (O)")
    check(sp.degree(sp.denom(sp.together(Y_w1.removeO())), t_loc) == 3, "w1 maps to pole order 3 in Y (O)")
    check((X_w1p, Y_w1p) == (531, -15498), f"w1' -> (531, -15498), got {(X_w1p, Y_w1p)}")
    w2_img = (X_map.subs({s: sp.Rational(3, 2), y: sp.Rational(135, 4)}), Y_map.subs({s: sp.Rational(3, 2), y: sp.Rational(135, 4)}))
    w2p_img = (X_map.subs({s: sp.Rational(3, 2), y: sp.Rational(-135, 4)}), Y_map.subs({s: sp.Rational(3, 2), y: sp.Rational(-135, 4)}))
    check(w2_img == (234, -3564), f"w2 -> (234, -3564), got {w2_img}")
    check(w2p_img == (126, -4860), f"w2' -> (126, -4860), got {w2p_img}")
    D1 = (Fraction(531), Fraction(-15498))
    neg_w2p = (Fraction(126), Fraction(-(-4860) - 18 * 126 - 5940))
    D2 = ec_add((Fraction(234), Fraction(-3564)), neg_w2p, a1W, a2W, a3W, a4W, a6W)
    check(D2 == (Fraction(139), Fraction(-5068)), f"D2 = [w2]-[w2'] = (139, -5068), got {D2}")
    check(ec_on_curve(D1, a1W, a2W, a3W, a4W, a6W) and ec_on_curve(D2, a1W, a2W, a3W, a4W, a6W), "D1, D2 on E_W")

    check(count_ec_fp(a1W, a2W, a3W, a4W, a6W, 41) == 40, "#E_W(F_41) = 40")
    check(ec_mul(8, (531 % 41, (-15498) % 41), a1W, a2W, a3W, a4W, a6W, 41) is None, "8 D1 = O mod 41")
    d2_8 = ec_mul(8, (139 % 41, (-5068) % 41), a1W, a2W, a3W, a4W, a6W, 41)
    check(d2_8 == (3, 14) and ec_mul(5, d2_8, a1W, a2W, a3W, a4W, a6W, 41) is None, "8 D2 = (3, 14) mod 41")

    check(count_ec_fp(a1W, a2W, a3W, a4W, a6W, 137) == 120, "#E_W(F_137) = 120")
    d1_24 = ec_mul(24, (531 % 137, (-15498) % 137), a1W, a2W, a3W, a4W, a6W, 137)
    check(d1_24 == (107, 74) and ec_mul(5, d1_24, a1W, a2W, a3W, a4W, a6W, 137) is None, "24 D1 = (107, 74) mod 137")

    # Remark 3.1
    print("\n=== REMARK 3.1: DP2026 Theorems 1 and 2 upper bounds ===")
    t = sp.Symbol("t")
    qt = t**2 - 11 * t - 1

    def check_t_twist(name, F_expr, p_sq, t_sq, p_kill=None, t_kill=None, w_kill=None, expect_splits=()):
        # Check irreducibility of y^2 - F(t) over Q[t]/(qt)
        norm_p = sp.Poly(sp.resultant(qt, y**2 - F_expr, t), y, domain=sp.QQ)
        check(norm_p.is_irreducible, f"Rem3.1 {name}: pullback of t^2-11t-1 irred")
        if p_sq is not None:
            check(p_sq % 5 == 4 and int(qt.subs(t, t_sq)) % p_sq == 0 and (2 * t_sq - 11) % p_sq != 0, f"Rem3.1 {name}: p_sq={p_sq}, t={t_sq} simple root")
            fv = int(F_expr.subs(t, t_sq)) % p_sq
            check(fv != 0 and legendre(fv, p_sq) == 1, f"Rem3.1 {name}: F({t_sq})={fv} is sq mod {p_sq}")
        # Split places in {0, oo}
        splits = []
        f0 = int(F_expr.subs(t, 0))
        if f0 > 0 and math.isqrt(f0) ** 2 == f0:
            splits.append(0)
        lcF = int(sp.Poly(F_expr, t).LC())
        if lcF > 0 and math.isqrt(lcF) ** 2 == lcF:
            splits.append("oo")
        check(tuple(splits) == expect_splits, f"Rem3.1 {name}: splits={splits} expected={expect_splits}")
        if p_kill is not None:
            assert p_kill % 5 == 1
            check(int(qt.subs(t, t_kill)) % p_kill == 0 and (2 * t_kill - 11) % p_kill != 0, f"Rem3.1 {name}: kill p={p_kill}, t={t_kill} simple root")
            fv = int(F_expr.subs(t, t_kill)) % p_kill
            check(legendre(fv, p_kill) == 1, f"Rem3.1 {name}: F({t_kill})={fv} sq mod {p_kill}")
            if w_kill is not None:
                check((w_kill * w_kill - fv) % p_kill == 0, f"Rem3.1 {name}: w={w_kill} sqrt mod {p_kill}")
                wv = w_kill
            else:
                wv = next(r for r in range(1, p_kill) if (r * r - fv) % p_kill == 0)
            # Exact anti-invariant tangent-line functions with divisor 2(P_+ - P_-) on y^2 = a t^2 + b t + c
            Fp = sp.Poly(F_expr, t, domain=sp.ZZ)
            aa, bb, cc = int(Fp.nth(2)), int(Fp.nth(1)), int(Fp.nth(0))
            if expect_splits == ("oo",):
                a_rt = math.isqrt(aa)
                num = (2 * aa * t_kill + bb - 2 * a_rt * wv) % p_kill
                den = (2 * aa * t_kill + bb + 2 * a_rt * wv) % p_kill
                val = num * pow(den, -1, p_kill) % p_kill
                # Symbolic divisor check: (2at+b-2*a_rt*y)(2at+b+2*a_rt*y) = b^2 - 4ac (constant!)
                assert sp.expand((2 * aa * t + bb) ** 2 - 4 * aa * F_expr) == bb**2 - 4 * aa * cc
                check(num != 0 and den != 0 and pow(val, (p_kill - 1) // 5, p_kill) != 1, f"Rem3.1 {name}: generator killed at p={p_kill} (t={t_kill}, w={wv})")
            elif expect_splits == (0,):
                c_rt = math.isqrt(cc)
                num = (2 * cc + bb * t_kill - 2 * c_rt * wv) % p_kill
                den = (2 * cc + bb * t_kill + 2 * c_rt * wv) % p_kill
                val = num * pow(den, -1, p_kill) % p_kill
                assert sp.expand((2 * cc + bb * t) ** 2 - 4 * cc * F_expr) == (bb**2 - 4 * aa * cc) * t**2
                check(num != 0 and den != 0 and pow(val, (p_kill - 1) // 5, p_kill) != 1, f"Rem3.1 {name}: generator killed at p={p_kill} (t={t_kill}, w={wv})")
            elif expect_splits == (0, "oo"):
                a_rt = math.isqrt(aa)
                c_rt = math.isqrt(cc)
                ni = (2 * aa * t_kill + bb - 2 * a_rt * wv) % p_kill
                di = (2 * aa * t_kill + bb + 2 * a_rt * wv) % p_kill
                n0 = (2 * cc + bb * t_kill - 2 * c_rt * wv) % p_kill
                d0 = (2 * cc + bb * t_kill + 2 * c_rt * wv) % p_kill
                g_inf = ni * pow(di, -1, p_kill) % p_kill
                g_0 = n0 * pow(d0, -1, p_kill) % p_kill
                assert sp.expand((2 * aa * t + bb) ** 2 - 4 * aa * F_expr) == bb**2 - 4 * aa * cc
                assert sp.expand((2 * cc + bb * t) ** 2 - 4 * cc * F_expr) == (bb**2 - 4 * aa * cc) * t**2
                check(
                    ni != 0 and di != 0 and n0 != 0 and d0 != 0
                    and (pow(g_inf, (p_kill - 1) // 5, p_kill) != 1 or pow(g_0, (p_kill - 1) // 5, p_kill) != 1),
                    f"Rem3.1 {name}: rank >= 1 at p={p_kill} (t={t_kill}, w={wv})",
                )

    # DP2 twists
    check_t_twist("DP2 delta", 5 * (10 * t + 1) * (18 * t + 1), 19, 2, expect_splits=("oo",))
    check(5 * (21) * (37) % 19 == 9, "Rem3.1 DP2 delta(2) == 3^2 mod 19")
    check_t_twist("DP2 c", 5 * (8 * t + 1) * (10 * t + 1), 29, 7, 31, 5, expect_splits=("oo",))
    check(5 * 57 * 71 % 29 == 22, "Rem3.1 DP2 c(7) == 22 mod 29")
    check_t_twist("DP2 p", (8 * t + 1) * (18 * t + 1), 19, 9, 11, 10, expect_splits=(0, "oo"))
    check(73 * 163 % 19 == 5, "Rem3.1 DP2 p(9) == 5 mod 19")

    # DP2 h(u) = 2(3u+5), m^2 = 6u + 10 => u = (m^2 - 10)/6
    u_m2 = (m**2 - 10) / 6
    t_m2 = sp.together(t_of_u.subs(u, u_m2))
    An2, Bn2 = sp.fraction(t_m2)
    Qh2 = sp.primitive(sp.Poly(sp.expand(An2**2 - 11 * An2 * Bn2 - Bn2**2), m, domain=sp.ZZ))[1]
    Qh2_exp = sp.Poly(11 * m**8 - 440 * m**6 + 7600 * m**4 - 64000 * m**2 + 160000, m, domain=sp.ZZ)
    check(Qh2 == Qh2_exp and Qh2.is_irreducible, "Rem3.1 DP2 Q_{h2}(m) matches and irred")
    check(all(int(Qh2.eval(r)) % 19 == 0 and int(Qh2.diff().eval(r)) % 19 != 0 for r in (8, 11)), "Rem3.1 DP2 Q_{h2} p=19 roots 8, 11")
    check(10**2 - 5 * 2**2 == 80, "N(10 + 2 sqrt(5)) = 80")
    # Split places u = +-1 => m^2 = 16, 4 => g1=(m-4)/(m+4), g2=(m-2)/(m+2)
    m2_41 = (6 * 39 + 10) % 41
    r_m41 = next(r for r in range(1, 41) if (r * r - m2_41) % 41 == 0)
    check(int(Qh2.eval(r_m41)) % 41 == 0 and int(Qh2.diff().eval(r_m41)) % 41 != 0, "Rem3.1 DP2 h p=41 u=39")
    g1_41 = (r_m41 - 4) * pow(r_m41 + 4, -1, 41) % 41
    g2_41 = (r_m41 - 2) * pow(r_m41 + 2, -1, 41) % 41
    check(pow(g1_41, 8, 41) != 1 or pow(g2_41, 8, 41) != 1, "Rem3.1 DP2 h rank >= 1 at p=41, u=39")

    # DP1 twists
    check_t_twist("DP1 delta", (3 * t - 1) * (3 * t - 4), 19, 9, 11, 1, expect_splits=(0, "oo"))
    check_t_twist("DP1 q*delta", -(1573 * t + 36) * (3 * t - 4), 19, 2, 71, 34, 19, expect_splits=(0,))
    check(4719 == 1573 * 3 and 4719 % 71 != 0 and 4719 % 31 != 0, "4719 = 1573*3 coprime to 71, 31")
    q_dp1 = -(1573 * t + 36) * (3 * t - 1)
    check_t_twist("DP1 q", q_dp1, None, None, 31, 5, 5, expect_splits=(0,))
    s5 = sp.sqrt(5)
    alpha = (11 + 5 * s5) / 2
    check(sp.simplify(q_dp1.subs(t, alpha) - (-10 - 2 * s5) * ((385 + 181 * s5) / 4) ** 2) == 0, "Rem3.1 DP1 q(alpha) cyclotomic identity")

    # DP1 h(u) = u(41u - 80), t = (u^2 - 4)/(3(u^2 - 1)), u = 80/(41 - m^2)
    u_m1 = 80 / (41 - m**2)
    check(sp.factor(u_m1 * (41 * u_m1 - 80) - (80 * m / (41 - m**2)) ** 2) == 0, "Rem3.1 DP1 u = 80/(41-m^2) param")
    t_m1 = sp.together((u_m1**2 - 4) / (3 * (u_m1**2 - 1)))
    An1, Bn1 = sp.fraction(t_m1)
    Qh1_raw = sp.Poly(sp.expand(An1**2 - 11 * An1 * Bn1 - Bn1**2), m, domain=sp.ZZ)
    Qh1_exp = sp.Poly(m**8 - 164 * m**6 + 1126 * m**4 + 459036 * m**2 + 1198881, m, domain=sp.ZZ)
    check(Qh1_raw == -125 * Qh1_exp and Qh1_exp.is_irreducible, f"Rem3.1 DP1 raw = -125 * Q_{{h1}}(m) and Q_{{h1}} irred (LC raw={Qh1_raw.LC()})")
    Qh1 = Qh1_exp
    # Also check exact res(9u^2-5, y^2-2(3u+5)) irred over Q and DP2 Q_{h2} content
    check(sp.Poly(sp.resultant(9 * u**2 - 5, y**2 - 2 * (3 * u + 5), u), y, domain=sp.QQ).is_irreducible, "Rem3.1 DP2 9u^2-5 inert")
    c_qh2, _ = sp.primitive(sp.Poly(sp.expand(An2**2 - 11 * An2 * Bn2 - Bn2**2), m, domain=sp.ZZ))
    print(f"       [INFO] Rem3.1 DP2 Q_{{h2}} content={c_qh2}")
    check(int(c_qh2) % 19 != 0 and int(c_qh2) % 41 != 0, "Rem3.1 DP2 Q_{h2} content coprime to 19, 41")
    check(all(int(Qh1.eval(r)) % 19 == 0 and int(Qh1.diff().eval(r)) % 19 != 0 for r in (5, 14)), "Rem3.1 DP1 Q_{h1} p=19 roots 5, 14")
    # Split places u = 2, -2, -1 => m^2 = 1, 81, 121 => a = 1, 9, 11
    for uv, av in [(2, 1), (-2, 9), (-1, 11)]:
        check(80 / (41 - av**2) == uv, f"Rem3.1 DP1 u={uv} <-> m=+={av}")
    check(pow(6, 54, 271) == 10, "6^54 == 10 mod 271")
    for r, qvp, denv, exp_row in [(110, 107, 136, [2, 2, 1]), (116, 237, 135, [1, 2, 4])]:
        check(int(Qh1.eval(r)) % 271 == 0, f"Rem3.1 DP1 Q_{{h1}}({r}) == 0 mod 271")
        check(int(Qh1.diff().eval(r)) % 271 == qvp, f"Rem3.1 DP1 Q_{{h1}}'({r}) == {qvp} mod 271")
        check((41 - r * r) % 271 == denv, f"Rem3.1 DP1 41-{r}^2 == {denv} mod 271")
        row = [dlog5((r - a) * pow(r + a, -1, 271), 271, 10) for a in (1, 9, 11)]
        check(row == exp_row, f"Rem3.1 DP1 m={r} row = {exp_row} (got {row})")
    check(f5_rank([[2, 2, 1], [1, 2, 4]]) == 2, "Rem3.1 DP1 rank = 2")
    # Also check claim "p = 271 is the smallest such prime achieving rank 2"
    smallest_rk2 = None
    for p in sp.primerange(11, 280):
        if p % 5 != 1:
            continue
        gp = sp.primitive_root(p)
        z5p = pow(gp, (p - 1) // 5, p)
        rows = []
        for r in range(p):
            if (41 - r * r) % p == 0:
                continue
            if int(Qh1.eval(r)) % p == 0 and int(Qh1.diff().eval(r)) % p != 0:
                if all((r - a) % p != 0 and (r + a) % p != 0 for a in (1, 9, 11)):
                    rows.append([dlog5((r - a) * pow(r + a, -1, p), p, z5p) for a in (1, 9, 11)])
        if f5_rank(rows) >= 2:
            smallest_rk2 = p
            break
    check(smallest_rk2 == 271, f"Rem3.1 DP1 smallest p==1 mod 5 with rank 2 is 271 (got {smallest_rk2})")


def audit_section4_eroshkin() -> None:
    print("\n=== SECTION 4: Theorem 1.2 (Eroshkin's family) ===")
    T, z, w, y = sp.symbols("T z w y")
    t_E = -(
        (T**3 + 2 * T**2 - 4)
        * (T**3 - 2 * T**2 + 4)
        * (T**3 - 2 * T - 2)
        * (T**3 - 2 * T + 2)
    ) / (12 * T**2 * (T**2 - 4) * (T**2 - 1) * (T**2 + 2 * T + 2) * (T**2 - 2 * T + 2))
    check(sp.simplify(t_E.subs(T, -T) - t_E) == 0, "t_E(-T) = t_E(T)")
    check(sp.simplify(t_E.subs(T, 2 / T) - t_E) == 0, "t_E(2/T) = t_E(T)")

    z_T = T**2 + 4 / T**2
    Az = -(z**3 - 8 * z**2 + 24 * z - 36)
    Bz = 12 * z * (z - 5)
    check(sp.simplify((Az / Bz).subs(z, z_T) - t_E) == 0, "t_E(T) = A_z(z)/B_z(z)")
    Qz = sp.expand(Az**2 - 11 * Az * Bz - Bz**2)
    Qz_exp = z**6 + 116 * z**5 - 1748 * z**4 + 9432 * z**3 - 23040 * z**2 + 22032 * z + 1296
    check(Qz == Qz_exp, "Q_z(z) matches paper verbatim")

    check(sp.simplify((T + 2 / T) ** 2 - (z_T + 4)) == 0, "(T+2/T)^2 = z+4")
    check(sp.simplify((T - 2 / T) ** 2 - (z_T - 4)) == 0, "(T-2/T)^2 = z-4")
    check(sp.Poly(T**4 - z * T**2 + 4, T, domain=sp.QQ[z]).is_irreducible, "[Q(T):Q(z)] = 4")

    check(sp.Poly(Az, z, domain=sp.QQ).is_irreducible, "A_z irreducible over Q")
    check(sp.Poly(Qz, z, domain=sp.QQ).is_irreducible, "Q_z irreducible over Q")
    r_AB = sp.resultant(Az, Bz, z)
    r_AQ = sp.resultant(Az, Qz, z)
    r_BQ = sp.resultant(Bz, Qz, z)
    r_F = sp.resultant(z**2 - 16, Az * Bz * Qz, z)
    check(r_AB == -(2**8) * 3**7, f"Res(A_z, B_z) = -2^8 3^7 (got {r_AB})")
    check(r_AQ == -(2**16) * 3**14, f"Res(A_z, Q_z) = -2^16 3^14 (got {r_AQ})")
    check(r_BQ == 2**16 * 3**14, f"Res(B_z, Q_z) = 2^16 3^14 (got {r_BQ})")
    check(r_F != 0, f"Res(z^2-16, A_z B_z Q_z) != 0 ({sp.factorint(abs(int(r_F)))})")

    # Torsion at T = 4
    t4 = t_E.subs(T, 4)
    check(t4 == sp.Rational(-6003, 5200), f"t_E(4) = -6003/5200 (got {t4})")
    check(math.gcd(6003, 5200) == 1, "gcd(6003, 5200) = 1")
    Q4 = (-6003) ** 2 - 11 * (-6003) * 5200 - 5200**2
    check(Q4 % 7 != 0 and Q4 % 19 != 0 and 6003 % 7 != 0 and 6003 % 19 != 0 and 5200 % 7 != 0 and 5200 % 19 != 0, "7, 19 good at T=4")
    check(count_Et_fp(-6003, 5200, 7) == 10, "#E_{-6003/5200}(F_7) = 10")
    check(count_Et_fp(-6003, 5200, 19) == 25, "#E_{-6003/5200}(F_19) = 25")

    # 1. Invariant rank r_1 = 1
    Qzd = sp.diff(Qz, z)
    check(int(Qz.subs(z, 6)) % 19 == 0 and int(Qzd.subs(z, 6)) % 19 == 3, "Q_z(6)=0, Q_z'(6)=3 mod 19")
    check(pow(7, 14, 71) == 54, "7^14 == 54 mod 71")
    for r, qzp, exp_row in [(37, 31, [0, 0, 3]), (57, 26, [2, 1, 1])]:
        check(int(Qz.subs(z, r)) % 71 == 0 and int(Qzd.subs(z, r)) % 71 == qzp, f"Q_z({r})=0, Q_z'({r})={qzp} mod 71")
        vals = [r, r - 5, int(Az.subs(z, r))]
        assert all(val % 71 != 0 for val in vals)
        row = [dlog5(val, 71, 54) for val in vals]
        check(row == exp_row, f"r_1: z={r} row = {exp_row} (got {row})")
    diff_row = [(2 - 0) % 5, (1 - 0) % 5, (1 - 3) % 5]
    check(diff_row == [2, 1, 3], "diff row = (2, 1, 3)")
    check((diff_row[0] * (-1) + diff_row[1] * (-1) + diff_row[2] * 1) % 5 == 0, "diff orthogonal to (-1,-1,1)")

    # Explicit point P1(z)
    tz = Az / Bz
    x1 = (4 - z) / (4 * (z - 5))
    y1 = (z - 3) / (12 * (z - 5))
    check(ec_on_curve((x1, y1), 1 - tz, -tz, -tz, 0, 0), "P1(z) lies on E_{t(z)}")
    check(sp.simplify(x1) != 0 and sp.simplify(x1 - tz) != 0, "P1(z) not in E[5]")
    f5_p1 = sp.factor(y1**2 * (y1 - tz * x1) / (x1 - tz) ** 2)
    check(sp.simplify(f5_p1 - (-z / (48 * (z - 5) ** 2))) == 0, "f_{5,P}(P1(z)) = -z / (48 (z-5)^2)")
    check((diff_row[0] * 1 + diff_row[1] * (-2) + diff_row[2] * 0) % 5 == 0, "f_{5,P}(P1) orthogonal to diff=(2,1,3)")

    # 2. Three quadratic twists
    twists = [
        (
            "z+4",
            z + 4,
            19, 6, 10,
            79, 51, 55,
            w**2 - 4, w,
            [w - 2, w - 3, w**3 - 2 * w**2 - 8 * w + 18],
            [],
            [(71, 54, 1, 36, [4, 4, 2]), (101, 95, 7, 55, [1, 2, 3])],
            4,
        ),
        (
            "z-4",
            z - 4,
            19, 6, 2,
            29, 28, 24,
            w**2 + 4, w,
            [w - 1, w**3 - 2 * w**2 + 4 * w - 2],
            [w**2 + 4],
            [(11, 4, 4, 6, [4, 4])],
            None,
        ),
        (
            "z^2-16",
            z**2 - 16,
            29, 28, 14,
            19, 6, 1,
            4 * (w**2 + 1) / (w**2 - 1), 8 * w / (w**2 - 1),
            [w - 1, w - 3, w**3 - 3 * w**2 - 5 * w - 9],
            [w**2 + 1],
            [(71, 54, 9, 59, [4, 4, 3]), (71, 54, 15, 54, [3, 0, 3])],
            3,
        ),
    ]
    for name, Fz, p_n, z_n, f_n, p_s, z_s, f_s, zw, yw, split_fs, inert_fs, wits, minor_exp in twists:
        print(f"  -- Twist F = {name} --")
        check(
            int(Qz.subs(z, z_n)) % p_n == 0
            and int(Qzd.subs(z, z_n)) % p_n != 0
            and int(Fz.subs(z, z_n)) % p_n == f_n
            and legendre(f_n, p_n) == -1,
            f"{name}: p_nsq={p_n}, z={z_n}, F={f_n} nsq",
        )
        check(
            p_s % 5 == 4
            and int(Qz.subs(z, z_s)) % p_s == 0
            and int(Qzd.subs(z, z_s)) % p_s != 0
            and int(Fz.subs(z, z_s)) % p_s == f_s
            and legendre(f_s, p_s) == 1,
            f"{name}: p_sq={p_s} (4 mod 5), z={z_s}, F={f_s} sq",
        )
        check(sp.simplify(yw**2 - Fz.subs(z, zw)) == 0, f"{name}: y(w)^2 = F(z(w))")
        check(sp.simplify(zw.subs(w, -w) - zw) == 0 and sp.simplify(yw.subs(w, -w) + yw) == 0, f"{name}: sigma(w)=-w")
        # Check degree of z(w) is 2 so isomorphism with P^1_Q
        zn, zd = sp.fraction(sp.together(zw))
        check(max(sp.Poly(zn, w).degree(), sp.Poly(zd, w).degree()) == 2, f"{name}: deg z(w) = 2 (birational)")

        q_num = sp.expand((sp.Poly(zd, w, domain=sp.ZZ).as_expr() ** 6) * Qz.subs(z, zw))
        q_num = sp.cancel(q_num)
        cont, Qw = sp.primitive(sp.Poly(q_num, w, domain=sp.ZZ))
        print(f"       [INFO] {name}: positive content={cont}, LC(Qw)={Qw.LC()}, deg={Qw.degree()}")
        check(Qw.degree() == 12 and Qw.is_irreducible, f"{name}: Q_w deg 12 and irred")
        if Qw.LC() < 0:
            warn(f"Section 4 twist {name}: (denom)^6 Q_z(z(w)) has positive content {cont} and NEGATIVE LC {Qw.LC()}; Q_w' matches paper under positive-content prim (LC={Qw.LC()}), whereas monic/LC>0 sign convention negates Q_w' mod p")

        # Check full zero/pole factorization of t(z(w))
        tw_n, tw_d = sp.fraction(sp.together((Az / Bz).subs(z, zw)))
        prod_all = sp.Integer(1)
        for fi in split_fs:
            check(sp.Poly(fi, w, domain=sp.QQ).is_irreducible, f"{name}: split factor {fi} irred")
            check(sp.gcd(sp.Poly(fi, w), sp.Poly(fi.subs(w, -w), w)).degree() == 0, f"{name}: {fi} coprime to {fi}(-w)")
            prod_all *= fi * fi.subs(w, -w)
        for fi in inert_fs:
            check(sp.Poly(fi, w, domain=sp.QQ).is_irreducible, f"{name}: inert factor {fi} irred")
            check(sp.simplify(fi.subs(w, -w) / fi).is_number, f"{name}: inert factor {fi} even/sigma-inv")
            prod_all *= fi
        check(sp.simplify(tw_n * tw_d / prod_all).is_number, f"{name}: exact finite zero/pole locus of t(z(w)) matches")
        # Check w = oo
        deg_diff = sp.Poly(tw_n, w).degree() - sp.Poly(tw_d, w).degree()
        print(f"       [INFO] {name}: v_oo(t(z(w))) = {-deg_diff} (ramified pole if !=0, good if 0 and t(oo) not root of t^2-11t-1)")
        if deg_diff == 0:
            t_winf = sp.limit((Az / Bz).subs(z, zw), w, sp.oo)
            check(t_winf != 0 and t_winf**2 - 11 * t_winf - 1 != 0, f"{name}: w=oo good reduction (t={t_winf})")

        # Witness evaluations
        rows = []
        Qwd = Qw.diff()
        for p, z5, wr, qwp_exp, row_exp in wits:
            check(p % 5 == 1 and pow(z5, 5, p) == 1 and z5 % p != 1, f"{name}: p={p}, z5={z5} valid")
            check(int(sp.Poly(zd, w).eval(wr)) % p != 0, f"{name}: denom(z({wr})) != 0 mod {p}")
            check(cont % p != 0, f"{name}: content({cont}) != 0 mod {p}")
            qval = int(Qw.eval(wr)) % p
            qdval = int(Qwd.eval(wr)) % p
            check(qval == 0, f"{name}: Q_w({wr}) == 0 mod {p}")
            check(qdval == qwp_exp, f"{name}: Q_w'({wr}) == {qwp_exp} mod {p} (got {qdval})")
            # Also check Az(z(wr)), Bz(z(wr)) != 0 mod p
            zv = int(sp.Poly(zn, w).eval(wr)) * pow(int(sp.Poly(zd, w).eval(wr)), -1, p) % p
            check(int(Az.subs(z, zv)) % p != 0 and int(Bz.subs(z, zv)) % p != 0, f"{name}: Az, Bz != 0 mod {p} at w={wr}")
            row = []
            for fi in split_fs:
                fp = int(fi.subs(w, wr)) % p
                fm = int(fi.subs(w, -wr)) % p
                assert fp != 0 and fm != 0, f"Non-unit factor {fi} at w={wr} mod {p}"
                row.append(dlog5(fp * pow(fm, -1, p), p, z5))
            check(row == row_exp, f"{name}: p={p}, w={wr} row = {row_exp} (got {row})")
            rows.append(row)
        if minor_exp is not None:
            minor = (rows[0][0] * rows[1][1] - rows[0][1] * rows[1][0]) % 5
            check(minor == minor_exp, f"{name}: first 2x2 minor = {minor_exp} (got {minor})")
        else:
            check(f5_rank(rows) == 1, f"{name}: rank = 1")

    # Check z = 4 good reduction in F = z^2 - 16
    t_z4 = Fraction(int(Az.subs(z, 4)), int(Bz.subs(z, 4)))
    check(t_z4 == Fraction(-1, 12) and t_z4**2 - 11 * t_z4 - 1 != 0, f"t(4) = {t_z4} good")


def audit_section5_schinzel() -> None:
    print("\n=== SECTION 5: Theorems 1.3, 1.4, Corollary 1.5 ===")
    k = sp.Symbol("k")
    u_k = (3 * k**4 + 16 * k**3 - 18 * k**2 - 16 * k + 3) / (3 * (k**2 + 1) ** 2)
    t_k = sp.together((5 - 9 * u_k**2) / (90 * (u_k**2 - 1)))

    f = [
        None,
        k - 2,
        k - 1,
        k,
        k + 1,
        k + 3,
        2 * k + 1,
        3 * k - 1,
        k**4 + 2 * k**3 - 6 * k**2 - 2 * k + 1,
        k**4 + 22 * k**3 - 6 * k**2 - 22 * k + 1,
    ]
    m_f10 = re.search(r"f_\{10\}\s*&=(.*?)\\end\{align\*\}", TEX, re.S)
    assert m_f10, "Could not parse f_10"
    f10_tex = parse_latex_poly(m_f10.group(1), k).as_expr()
    A_k = sp.expand(-f[8] * f[9])
    B_k = sp.expand(40 * sp.prod(f[1:8]))
    f10_exact = sp.expand(A_k**2 - 11 * A_k * B_k - B_k**2)
    check(sp.simplify(t_k - A_k / B_k) == 0, "t(k) = A(k)/B(k)")
    check(f10_tex == f10_exact, "f_10(k) in paper matches exact expansion verbatim")
    f.append(f10_exact)

    tot_deg = 0
    max_root = -100.0
    for i in range(1, 11):
        pi = sp.Poly(f[i], k, domain=sp.ZZ)
        check(pi.is_irreducible, f"f_{i} irreducible in Z[k]")
        check(int(pi.LC()) in {1, 2, 3}, f"lc(f_{i})={pi.LC()} in {{1,2,3}}")
        tot_deg += pi.degree()
        for rr in sp.real_roots(pi):
            rv = float(rr.evalf(30))
            if rv > max_root:
                max_root = rv
    check(tot_deg == 31, f"Total degree = 31 (got {tot_deg})")
    check(abs(max_root - 2.0) < 1e-12, f"Largest real root is 2 (got {max_root})")

    bad_res = []
    for i in range(1, 11):
        for j in range(i + 1, 11):
            r = abs(int(sp.resultant(f[i], f[j], k)))
            if r == 0 or not set(sp.factorint(r).keys()).issubset({2, 3, 5}):
                bad_res.append((i, j, r))
    check(not bad_res, f"All 45 pairwise resultants nonzero and {{2,3,5}}-smooth (bad={bad_res})")

    c = [None, 4, 1, 6, 7, 3, 1, 1, 1, 1]
    check(40 * math.prod(c[1:8]) == 20160 == 2**6 * 3**2 * 5 * 7, "40 prod c_i = 20160")
    k_b = 678
    check(k_b % 5 == 3 and k_b % 11 == 7 and 8 * 9 * 5 * 49 * 11 == 194040, "k_b=678, base mod 194040")
    check(all(int(f[i].subs(k, k_b)) % 5 != 0 for i in range(1, 11)), "5 nmid f_i(678)")

    pairs = [(151, 16), (211, 44), (251, 42), (461, 18), (761, 143), (1031, 21), (1061, 11), (1171, 205)]
    f10d = sp.diff(f[10], k)
    f_mods = [None] + [sp.Poly(f[i], k, domain=sp.ZZ) for i in range(1, 11)]
    f10d_poly = sp.Poly(f10d, k, domain=sp.ZZ)

    def eval_poly_mod(poly: sp.Poly, x0: int, mod: int) -> int:
        res = 0
        for coeff in poly.all_coeffs():
            res = (res * x0 + int(coeff)) % mod
        return res

    r_tilde = []
    for q, r in pairs:
        check(
            sp.isprime(q)
            and q % 5 == 1
            and eval_poly_mod(f_mods[10], r, q) == 0
            and eval_poly_mod(f10d_poly, r, q) != 0
            and all(eval_poly_mod(f_mods[i], r, q) != 0 for i in range(1, 10)),
            f"Pair ({q}, {r}) valid",
        )
        if eval_poly_mod(f_mods[10], r, q * q) != 0:
            r_tilde.append(r)
        else:
            assert eval_poly_mod(f_mods[10], r + q, q * q) != 0
            r_tilde.append(r + q)

    m_c10 = re.search(r"c_\{10\}\s*=\s*\\prod_\{j=1\}\^8 q_j\s*=\s*([0-9]+)", TEX)
    m_c10p = re.search(r"c_\{10\}'\s*=\s*109 c_\{10\}\s*=\s*([0-9]+)", TEX)
    assert m_c10 and m_c10p, "Could not parse c_10 or c_10'"
    c10_tex = int(m_c10.group(1))
    M_tex = parse_tex_int("M")
    k0_tex = parse_tex_int("k_0")
    c10p_tex = int(m_c10p.group(1))
    Mp_tex = parse_tex_int("M'")
    k0p_tex = parse_tex_int("k_0'")

    c10_exp = math.prod(q for q, _ in pairs)
    check(c10_tex == c10_exp, "c_10 verbatim match")
    from sympy.ntheory.modular import crt

    mods = [194040] + [q * q for q, _ in pairs]
    rems = [678] + r_tilde
    k0_exp, M_exp = crt(mods, rems)
    check(M_tex == int(M_exp), "M verbatim match")
    check(k0_tex == int(k0_exp) and 5 < k0_tex < M_tex, "k_0 verbatim match")

    check(sp.isprime(109) and 109 % 5 == 4, "109 prime == 4 mod 5")
    check(eval_poly_mod(f_mods[10], 4, 109) == 0 and eval_poly_mod(f_mods[10], 4, 109**2) != 0, "109 || f_10(4)")
    check(c10p_tex == 109 * c10_exp, "c_10' verbatim match")
    k0p_exp, Mp_exp = crt([int(M_exp), 109**2], [int(k0_exp), 4])
    check(Mp_tex == int(Mp_exp), "M' verbatim match")
    check(k0p_tex == int(k0p_exp) and 5 < k0p_tex < Mp_tex, "k_0' verbatim match")

    # Valuation checks v_p(f_i(k0)) == v_p(c_i) < v_p(M)
    def vp_mod(poly, x0, p, e_M):
        pe = p**e_M
        val = eval_poly_mod(poly, x0 % pe, pe)
        if val == 0:
            return e_M
        v = 0
        while val % p == 0:
            val //= p
            v += 1
        return v

    c_r5 = c + [c10_exp]
    c_r4 = c + [109 * c10_exp]
    c_sieve = c + [1]
    for label, x0, mod_tot, cvec in [
        ("R5", k0_tex, M_tex, c_r5),
        ("R4", k0p_tex, Mp_tex, c_r4),
        ("Sieve", 678, 194040, c_sieve),
    ]:
        fac_M = {2: 3, 3: 2, 5: 1, 7: 2, 11: 1}
        if label in ("R5", "R4"):
            for q, _ in pairs:
                fac_M[q] = 2
        if label == "R4":
            fac_M[109] = 2
        assert math.prod(p**e for p, e in fac_M.items()) == mod_tot
        ok = True
        for p, eM in fac_M.items():
            for i in range(1, 11):
                vc = 0
                tmp = cvec[i]
                while tmp % p == 0:
                    tmp //= p
                    vc += 1
                vf = vp_mod(f_mods[i], x0, p, eM)
                if not (vf == vc < eM):
                    print(f"       MISMATCH {label}: p={p}, i={i}, vf={vf}, vc={vc}, eM={eM}")
                    ok = False
        check(ok, f"{label}: v_p(f_i(k0)) == v_p(c_i) < v_p(M) for all p|M, 1<=i<=10")

    # Small prime witnesses
    small_ps = [13, 17, 19, 23, 29, 31]
    for label, x0, mod_tot, wits in [
        ("R5", k0_tex, M_tex, [1, 2, 0, 2, 1, 0]),
        ("R4", k0p_tex, Mp_tex, [2, 0, 1, 1, 0, 2]),
    ]:
        ok = True
        for p, nw in zip(small_ps, wits):
            kv = (x0 + mod_tot * nw) % p
            if any(eval_poly_mod(f_mods[i], kv, p) == 0 for i in range(1, 11)):
                ok = False
        check(ok, f"{label}: admissibility witnesses {wits} for {small_ps}")

    # k == 7 mod 11 and k == 3 mod 5
    a7 = int(A_k.subs(k, 7)) % 11
    b7 = int(B_k.subs(k, 7)) % 11
    check(b7 != 0 and (a7 * pow(b7, -1, 11)) % 11 == 4, "k=7 mod 11 => t=4 mod 11")
    check(count_Et_fp(4, 1, 11) == 15, "#E_4(F_11) = 15")
    check(eval_poly_mod(f_mods[10], 3, 5) == 1, "k=3 mod 5 => f_10(k) == 1 mod 5")

    # M_8 parsed directly from paper/main.tex
    m_m8 = re.search(r"M_8\s*=\s*\\begin\{pmatrix\}(.*?)\\end\{pmatrix\}", TEX, re.S)
    assert m_m8, "Could not parse M_8"
    M8_tex = [
        [int(tok.strip()) for tok in row.split("&")]
        for row in m_m8.group(1).strip().split("\\\\")
        if row.strip()
    ]
    z5_list = [59, 107, 219, 88, 67, 264, 381, 70]
    M8_calc = []
    for (q, r), z5 in zip(pairs, z5_list):
        check(pow(z5, 5, q) == 1 and z5 % q != 1, f"z5={z5} prim 5th root mod {q}")
        p_res = {i: (eval_poly_mod(f_mods[i], r, q) * pow(c[i], -1, q)) % q for i in range(1, 10)}
        col_vals = [5, 2, 3, 7, p_res[1], p_res[2], p_res[3], p_res[5]]
        M8_calc.append([dlog5(val, q, z5) for val in col_vals])
    check(M8_tex == M8_calc, "M_8 in paper matches exact recomputation entry-by-entry")
    det8 = int(sp.Matrix(M8_calc).det())
    check(det8 % 5 == 3, f"det(M_8) == 3 mod 5 (det={det8}, mod 5={det8 % 5})")


def audit_section6_fiber() -> None:
    print("\n=== SECTION 6: Theorem 1.6 (k=-2) and Remark 5.1 ===")
    k = sp.Symbol("k")
    u_k = (3 * k**4 + 16 * k**3 - 18 * k**2 - 16 * k + 3) / (3 * (k**2 + 1) ** 2)
    t_k = (5 - 9 * u_k**2) / (90 * (u_k**2 - 1))
    # Verify DP2_M6 s-symmetry dual and also check t(k) degree 8 and j(E_{t(k)}) degree 96
    tn_k, td_k = sp.fraction(sp.cancel(t_k))
    check(max(sp.Poly(tn_k, k).degree(), sp.Poly(td_k, k).degree()) == 8, "deg t(k) = 8")
    check(sp.gcd(sp.Poly(tn_k, k), sp.Poly(td_k, k)).degree() == 0, "num(t(k)), den(t(k)) coprime")
    # Also check Table 1 points against t(-2) in DP Thm 2: x_1, x_2, x_3, x_4
    u_m2 = sp.Rational(3 * (-2) ** 4 + 16 * (-2) ** 3 - 18 * (-2) ** 2 - 16 * (-2) + 3, 3 * ((-2) ** 2 + 1) ** 2)
    check(t_k.subs(k, -2) == sp.Rational(-2641, 20160), "t(-2) = -2641/20160")
    check(sp.Rational(5 - 9 * u_m2**2, 90 * (u_m2**2 - 1)) == t_k.subs(k, -2), "u(-2) -> t(-2)")
    t0 = Fraction(-2641, 20160)
    check(1 - t0 == Fraction(22801, 20160) and -t0 == Fraction(2641, 20160), "Weierstrass coeffs")
    A0, B0 = -2641, 20160
    check(A0 == -19 * 139 and B0 == 2**6 * 3**2 * 5 * 7 and math.gcd(2641, 20160) == 1, "A0, B0 factored")
    Q0 = A0**2 - 11 * A0 * B0 - B0**2
    check(Q0 == 186217441 == 829 * 224629, "Q0 = 186217441 = 829 * 224629")
    check(all(sp.isprime(p) for p in (19, 139, 829, 224629)), "19, 139, 829, 224629 prime")
    check(829 % 5 == 4 and 224629 % 5 == 4, "829, 224629 == 4 mod 5")
    check(count_Et_fp(A0, B0, 11) == 15 and count_Et_fp(A0, B0, 13) == 20, "#E(F_11)=15, #E(F_13)=20")

    # Parse Table 1 verbatim
    m_tab = re.search(r"\\label\{tab:km2\}.*?\\midrule(.*?)\\bottomrule", TEX, re.S)
    assert m_tab, "Could not parse Table 1"
    primes = [5, 2, 3, 7, 19, 139]
    exp_mat = []
    for line in m_tab.group(1).strip().splitlines():
        line = line.strip().rstrip("\\").strip()
        if not line:
            continue
        cols = [c.strip() for c in line.split("&")]
        label = cols[0]
        pt_m = re.match(r"\$\(([^,;]+),\\;\s*([^)]+)\)\$", cols[1])
        assert pt_m, f"Bad point {cols[1]}"
        xv, yv = Fraction(pt_m.group(1)), Fraction(pt_m.group(2))
        exps = [int(z) for z in re.findall(r"\d+", cols[2])]
        rv = Fraction(cols[3].strip("$"))
        p5_str = cols[4].strip("$")
        check(
            xv**3 - t0 * xv**2 == yv**2 + (1 - t0) * xv * yv - t0 * yv,
            f"Table 1 {label} lies on E_{{t0}}",
        )
        if label != "$4P$":
            check(xv != 0 and xv != t0, f"Table 1 {label} avoids E[5]")
            val = f5P_eval(t0, xv, yv)
        else:
            val = t0
        rhs = rv**5
        for p, e in zip(primes, exps):
            rhs *= p**e
        check(val == rhs, f"Table 1 {label} f_{{5,P}} = r^5 * prod p_i^e_i")
        # Check prime-to-({5} U S1) part
        num, den = val.numerator, val.denominator
        for p in primes:
            while num % p == 0:
                num //= p
            while den % p == 0:
                den //= p
        check(den == 1, f"Table 1 {label} prime-to-S denom=1")
        base_m = re.match(r"\(?(-?\d+)\)?\^5", p5_str)
        assert base_m, f"Bad p5_str {p5_str}"
        check(num == int(base_m.group(1)) ** 5, f"Table 1 {label} prime-to-S part = {p5_str}")
        exp_mat.append(exps)
    det6 = int(sp.Matrix(exp_mat).det())
    check(len(exp_mat) == 6 and det6 == 34, f"Table 1 6x6 det = 34 (got {det6})")

    # Remark 5.1 specializations
    specs = [
        ("k=3/2", sp.Rational(3, 2), Fraction(-31919, 604800), None, None, (0, 5), 1),
        ("k=-8", sp.Rational(-8, 1), Fraction(-31919, 604800), None, None, (0, 5), 1),
        ("k=4", sp.Rational(4, 1), Fraction(-416161, 3326400), 6, [167711], (0, 6), -1),
        ("k=5", sp.Rational(5, 1), Fraction(-139441, 1108800), 7, [5741, 85479941], (0, 6), -1),
        ("k=9", sp.Rational(9, 1), Fraction(-10295041, 74692800), 7, [526681, 5668693801], (0, 6), -1),
        ("k=-23", sp.Rational(-23, 1), Fraction(239761, 76507200), 7, [211, 9181, 4743091], (1, 6), 1),
        ("k=-19/8", sp.Rational(-19, 8), Fraction(-150795121, 985944960), 9, [], (0, 10), -1),
    ]
    for lbl, kv, t_exp, s1_len, s21_exp, dsel_exp, w_exp in specs:
        tv = t_k.subs(k, kv)
        check(Fraction(int(tv.p), int(tv.q)) == t_exp, f"Rem5.1 {lbl}: t = {t_exp}")
        info = selmer_Q(t_exp.numerator, t_exp.denominator)
        if s1_len is not None:
            check(len(info["S1"]) == s1_len, f"Rem5.1 {lbl}: |S1|={s1_len} (got {len(info['S1'])})")
        if s21_exp is not None:
            check(info["S21"] == s21_exp, f"Rem5.1 {lbl}: S21={s21_exp} (got {info['S21']})")
        check((info["d_phi"], info["d_phihat"]) == dsel_exp, f"Rem5.1 {lbl}: dimSel={dsel_exp} (got {(info['d_phi'], info['d_phihat'])})")
        check(info["w"] == w_exp, f"Rem5.1 {lbl}: w={w_exp} (got {info['w']})")

    # Check dihedral orbit of k=9 vs DP Remark 7 (4, 5, 1/4, 5/2)
    t_rem7 = {str(kv): t_k.subs(k, kv) for kv in [4, 5, sp.Rational(1, 4), sp.Rational(5, 2), 9, -2]}
    print(f"       [INFO] DP2 Remark 7 t-values: {t_rem7}")
    if t_rem7["9"] in {t_rem7["4"], t_rem7["5"], t_rem7["1/4"], t_rem7["5/2"]}:
        print("       [INFO] k=9 matches a DP Remark 7 example")
    else:
        warn("Remark 5.1: k=9 is NOT among the four examples {4, 5, 1/4, 5/2} in DP2026 Remark 7 (nor same t-value, nor -1/t check)")
        check(all(t_rem7["9"] != -1 / t_rem7[x] for x in ("4", "5", "1/4", "5/2")), "Confirmed t(9) != -1/t(rem7)")

    # Torsion + delta_E ranks at k = 3/2 and k = -23
    check(count_Et_fp(-31919, 604800, 11) == 15 and count_Et_fp(-31919, 604800, 13) == 20, "Rem5.1 k=3/2 torsion")
    check(count_Et_fp(239761, 76507200, 29) == 35 and count_Et_fp(239761, 76507200, 31) == 30, "Rem5.1 k=-23 torsion")

    u, s = sp.symbols("u s")
    P_u = (
        19683 * u**9 - 715149 * u**8 - 323676 * u**7 + 4481892 * u**6 + 6257250 * u**5
        - 9618750 * u**4 - 7357500 * u**3 + 9562500 * u**2 - 10078125 * u + 6171875
    )
    P7_s = 2 * s**7 + 21 * s**6 - 54 * s**5 - 1161 * s**4 - 1701 * s**3 + 15552 * s**2 + 45198 * s + 30618
    for lbl, kv, use_p5, exp_rk in [("k=3/2", Fraction(3, 2), False, 5), ("k=-23", Fraction(-23, 1), True, 6)]:
        uv = Fraction(3 * kv**4 + 16 * kv**3 - 18 * kv**2 - 16 * kv + 3, 3 * (kv**2 + 1) ** 2)
        tv = (5 - 9 * uv**2) / (90 * (uv**2 - 1))
        xs = [
            -(8 * tv + 1) / (20 * (10 * tv + 1)),
            tv * (27 * tv + 4) / (4 * (8 * tv + 1)),
        ]
        for uu in (uv, -uv):
            pv = Fraction(sp.Poly(P_u, u).eval(sp.Rational(uu.numerator, uu.denominator)).p, sp.Poly(P_u, u).eval(sp.Rational(uu.numerator, uu.denominator)).q)
            xs.append(pv / (21600 * (uu - 1) * (3 * uu - 5) ** 2 * (3 * uu + 5) * (3 * uu**2 + 4 * uu + 5) ** 2))
        if use_p5:
            sv = 6 * (kv**2 + kv - 1) / (kv**2 - 4 * kv - 1)
            sr = sp.Rational(sv.numerator, sv.denominator)
            p7v = sp.Poly(P7_s, s).eval(sr)
            p7f = Fraction(p7v.p, p7v.q)
            xs.append(-(sv**2 - 3 * sv - 9) * p7f / (3 * (sv - 6) ** 2 * (sv + 3) ** 2 * (sv + 6) * (2 * sv + 3) ** 2 * (sv**2 + 2 * sv - 39)))
        info = selmer_Q(tv.numerator, tv.denominator)
        cols = [5] + info["S1"]
        vals = [tv]
        for xv in xs:
            disc = ((1 - tv) * xv - tv) ** 2 + 4 * (xv**3 - tv * xv**2)
            rn, okn = sp.integer_nthroot(disc.numerator, 2)
            rd, okd = sp.integer_nthroot(disc.denominator, 2)
            assert okn and okd
            yv = (Fraction(rn, rd) - (1 - tv) * xv + tv) / 2
            vals.append(f5P_eval(tv, xv, yv))
        rows = []
        for val in vals:
            r = []
            for p in cols:
                v = 0
                n, d = abs(val.numerator), val.denominator
                while n % p == 0:
                    n //= p
                    v += 1
                while d % p == 0:
                    d //= p
                    v -= 1
                r.append(v % 5)
            rows.append(r)
        rk = f5_rank(rows)
        check(rk == exp_rk, f"Rem5.1 {lbl}: delta_E rank = {exp_rk} (got {rk})")

    # Line 567: C' smallest non-singular points k = -23, -19/8, 19/17, -31/2 -> bounds 6, 9, 8, 10
    Cprime = lambda kv: -5 * (3 * kv**4 + 116 * kv**3 - 218 * kv**2 - 116 * kv + 3)
    for kv, b_exp in [
        (sp.Rational(-23), 6),
        (sp.Rational(-19, 8), 9),
        (sp.Rational(19, 17), 8),
        (sp.Rational(-31, 2), 10),
    ]:
        cv = Cprime(kv)
        check(cv > 0 and sp.integer_nthroot(int(cv.p), 2)[1] and sp.integer_nthroot(int(cv.q), 2)[1], f"k={kv} on C'")
        tv = t_k.subs(k, kv)
        info = selmer_Q(int(tv.p), int(tv.q))
        check(info["bound"] == b_exp, f"Line 567 C' k={kv}: 5-Selmer bound = {b_exp} (got {info['bound']})")


def audit_section7_barriers() -> None:
    print("\n=== SECTION 7: Proposition 1.7 (Barriers) ===")
    s5 = sp.sqrt(5)
    alpha = (11 + 5 * s5) / 2
    abar = (11 - 5 * s5) / 2
    A, B, C, t = sp.symbols("A B C t")
    z5 = sp.exp(2 * sp.pi * sp.I / 5)
    check(sp.simplify(sp.expand_complex((z5 - 1 / z5) ** 2) - (-5 - s5) / 2) == 0, "(zeta_5 - zeta_5^-1)^2 = (-5-sqrt(5))/2")
    check(sp.simplify((-5 + s5) / (-5 - s5) - ((1 - s5) / 2) ** 2) == 0, "conjugate ratio = ((1-sqrt(5))/2)^2")
    Ft = A * t**2 + B * t + C
    check(sp.simplify((-abar) * Ft.subs(t, alpha) + alpha * Ft.subs(t, abar) - 5 * s5 * (A + C)) == 0, "(-abar)F(alpha)+alpha F(abar) = 5 sqrt(5) (A+C)")


def audit_section8_searches() -> None:
    print("\n=== SECTION 8: Table 2, D(s) formula, arithmetic ===")
    x, y, z, s, T, w = sp.symbols("x y z s T w")
    s5 = sp.sqrt(5)
    Ds = (
        5 * (-(x**2) + 10 * x * y - 5 * y**2 + 4 * z**2) * s**2
        + 5 * (3 * x**2 + 30 * x * y + 15 * y**2 - 12 * z**2) * s
        + 5 * (54 * x**2 - 180 * x * y + 270 * y**2 - 36 * z**2)
    )
    # Check verbatim match against line 565
    m_ds = re.search(r"D\(s\)\s*=\s*5\(-x\^2.*?\)\.", TEX, re.S)
    check(m_ds is not None, "Found D(s) formula on line 565")
    val_alpha = sp.simplify(Ds.subs(s, (3 + 3 * s5) / 2) / ((x + y * s5) / 2) ** 2)
    val_m6 = sp.simplify(Ds.subs(s, -6) / z**2)
    check(val_alpha == 900 and math.isqrt(900) ** 2 == 900, f"D((3+3sqrt(5))/2) / ((x+y sqrt(5))/2)^2 = {val_alpha}")
    check(val_m6 == 900 and math.isqrt(900) ** 2 == 900, f"D(-6) / z^2 = {val_m6}")

    # Check (-1, 1, 1) and (3, 1, 3)
    d_m111 = sp.factor(Ds.subs({x: -1, y: 1, z: 1}))
    rat_m111 = sp.simplify(d_m111 / (-15 * (s**2 + 2 * s - 39)))
    check(rat_m111 > 0 and math.isqrt(int(rat_m111)) ** 2 == int(rat_m111), f"D at (-1,1,1) = {d_m111} (ratio={rat_m111})")
    print(f"       [INFO] D(-1,1,1) = {d_m111}")
    d_313 = sp.factor(Ds.subs({x: 3, y: 1, z: 3}))
    ratio_313 = sp.simplify(d_313 / (5 * (13 * s**2 + 6 * s - 27)))
    check(ratio_313 > 0 and math.isqrt(int(ratio_313)) ** 2 == int(ratio_313), f"D at (3,1,3) = {d_313} (ratio={ratio_313})")
    dual = sp.factor(s**2 * (-15 * (s**2 + 2 * s - 39)).subs(s, -9 / s))
    ratio_dual = sp.simplify(dual / (5 * (13 * s**2 + 6 * s - 27)))
    check(ratio_dual == 9, f"s^2 D_DP3(-9/s) / (5(13s^2+6s-27)) = {ratio_dual}")

    # Check DP2_P6 formula in search_3split_dp1_full.c
    Ap6 = -(x**2) - 6 * x * y - 5 * y**2 + 4 * z**2
    Bp6 = 3 * x**2 + 30 * x * y + 15 * y**2 - 12 * z**2
    Cp6 = 18 * x**2 + 36 * x * y + 90 * y**2 - 36 * z**2
    Dp6 = Ap6 * s**2 + Bp6 * s + Cp6
    rp1 = sp.simplify(Dp6.subs(s, (3 + 3 * s5) / 2) / ((x + y * s5) / 2) ** 2)
    rp2 = sp.simplify(Dp6.subs(s, 6) / z**2)
    check(rp1 == 36 and rp2 == 36, f"DP2_P6 ratios: {rp1}, {rp2}")

    # Check DP1_54 and DP1_M54 formulas in search_3split_dp1_full.c
    sq39 = sp.sqrt(-39)
    r_dp1 = (41 + 3 * sq39) / 80  # wait: 40s^2 - 41s + 40 = 0 => disc = 1681 - 6400 = -4719 = -121*39
    r_dp1 = (41 + 11 * sq39) / 80
    assert sp.simplify(40 * r_dp1**2 - 41 * r_dp1 + 40) == 0
    A0 = -1760 * x**2 - 18880 * x * y + 68640 * y**2 + 7040 * z**2
    B0 = 1804 * x**2 + 52152 * x * y - 70356 * y**2 - 7216 * z**2
    C0 = 495 * x**2 - 35690 * x * y - 19305 * y**2 + 7040 * z**2
    D_dp1_54 = 2255 * (A0 * s**2 + B0 * s + C0)
    r1 = sp.simplify(D_dp1_54.subs(s, r_dp1) / ((x + y * sq39) / 2) ** 2)
    r2 = sp.simplify(D_dp1_54.subs(s, sp.Rational(5, 4)) / z**2)
    check(r1 > 0 and sp.integer_nthroot(int(r1), 2)[1] and r2 > 0 and sp.integer_nthroot(int(r2), 2)[1], f"DP1_54 exact ratios: {r1}, {r2}")

    A1 = -1760 * x**2 + 45120 * x * y + 68640 * y**2 + 7040 * z**2
    B1 = 1804 * x**2 + 52152 * x * y - 70356 * y**2 - 7216 * z**2
    C1 = 5005 * x**2 - 5310 * x * y - 195195 * y**2 + 7040 * z**2
    D_dp1_m54 = 6765 * (A1 * s**2 + B1 * s + C1)
    r3 = sp.simplify(D_dp1_m54.subs(s, r_dp1) / ((x + y * sq39) / 2) ** 2)
    r4 = sp.simplify(D_dp1_m54.subs(s, sp.Rational(-5, 4)) / z**2)
    check(r3 > 0 and sp.integer_nthroot(int(r3), 2)[1] and r4 > 0 and sp.integer_nthroot(int(r4), 2)[1], f"DP1_M54 exact ratios: {r3}, {r4}")

    # Check DP2_M6 q1, q2, q3 in search_3split_dp1_full.c
    q1 = 5 * x**2 - 10 * x * y + 25 * y**2 - 4 * z**2
    q2 = 5 * (x**2 + 10 * x * y + 5 * y**2 + z**2)
    q3 = 5 * (21 * x**2 - 90 * x * y + 105 * y**2 - 4 * z**2)
    for sv, qi, nm in [(sp.Rational(3, 2), q1, "3/2"), (6, q2, "6"), (sp.Rational(-3, 2), q3, "-3/2")]:
        rat = sp.simplify(Ds.subs(s, sv) / qi)
        check(rat.is_rational and rat > 0 and sp.integer_nthroot(int(rat.p), 2)[1] and sp.integer_nthroot(int(rat.q), 2)[1], f"DP2_M6 D({nm})/q = {rat} square")

    # Arithmetic checks for Table 2
    check(600078 + 879116 == 1479194, "600078 + 879116 = 1479194")
    check(38562 + 21674 == 60236, "38562 + 21674 = 60236")
    check(1479194 + 60236 == 1539430, "1479194 + 60236 = 1539430")
    check(61024 + 2465 == 63489, "61024 + 2465 = 63489")

    # Check Table 2 distinct C scripts
    m_t2 = re.search(r"\\label\{tab:searches\}.*?\\midrule(.*?)\\bottomrule", TEX, re.S)
    assert m_t2
    c_files = sorted(set(re.findall(r"([a-zA-Z0-9_\\]+\.c)", m_t2.group(1).replace("\\_", "_"))))
    check(len(c_files) == 12, f"12 distinct C files in Table 2 (got {len(c_files)}: {c_files})")
    work_dir = TEX_PATH.parent.parent / "work"
    for cf in c_files:
        check((work_dir / cf).exists(), f"C file work/{cf} exists")

    # Check Python scripts mentioned in Section 9
    py_files = sorted(set(re.findall(r"([a-zA-Z0-9_]+\.py)", TEX.replace("\\_", "_"))))
    for pf in py_files:
        exists_work = (work_dir / pf).exists()
        exists_rev = (work_dir / "reviews" / pf).exists()
        if exists_work:
            print(f"[PASS] Python script work/{pf} exists")
        elif exists_rev:
            warn(f"Python script {pf} is in work/reviews/, NOT in work/")
        else:
            warn(f"Python script {pf} NOT found in work/ or work/reviews/")

    # Check Eroshkin candidate 683(263T + 420) has Sel^(hat-phi) = 0
    A_T = -(T**3 + 2 * T**2 - 4) * (T**3 - 2 * T**2 + 4) * (T**3 - 2 * T - 2) * (T**3 - 2 * T + 2)
    B_T = 12 * T**2 * (T**2 - 4) * (T**2 - 1) * (T**2 + 2 * T + 2) * (T**2 - 2 * T + 2)
    T_w = (w**2 - 683 * 420) / (683 * 263)
    # Wait: 683(263T+420) = y^2 => 263T + 420 = 683 w^2 => T = (683 w^2 - 420)/263
    T_w = (683 * w**2 - 420) / 263
    factors_T = [
        ("T", T),
        ("T-2", T - 2),
        ("T+2", T + 2),
        ("T-1", T - 1),
        ("T+1", T + 1),
        ("T^2+2T+2", T**2 + 2 * T + 2),
        ("T^2-2T+2", T**2 - 2 * T + 2),
        ("T^3+2T^2-4", T**3 + 2 * T**2 - 4),
        ("T^3-2T^2+4", T**3 - 2 * T**2 + 4),
        ("T^3-2T-2", T**3 - 2 * T - 2),
        ("T^3-2T+2", T**3 - 2 * T + 2),
    ]
    split_ero = []
    for nm, ft in factors_T:
        pb = sp.numer(sp.together(ft.subs(T, T_w)))
        _, fl = sp.factor_list(sp.Poly(pb, w, domain=sp.ZZ))
        if len(fl) > 1:
            split_ero.append((nm, [p.as_expr() for p, _ in fl]))
    print(f"       [INFO] 683(263T+420) split places: {[x[0] for x in split_ero]}")
    if len(split_ero) >= 1:
        k_sp = len(split_ero)
        rows = []
        for p in sp.primerange(11, 200):
            if p % 5 != 1 or p in (263, 683):
                continue
            gp = sp.primitive_root(p)
            z5p = pow(gp, (p - 1) // 5, p)
            inv263 = pow(263, -1, p)
            for wr in range(p):
                tv_p = (683 * wr * wr - 420) * inv263 % p
                av = int(A_T.subs(T, tv_p)) % p
                bv = int(B_T.subs(T, tv_p)) % p
                if bv == 0 or av == 0:
                    continue
                if (av * av - 11 * av * bv - bv * bv) % p == 0:
                    ok_u = True
                    row = []
                    for _, fl in split_ero:
                        v0 = int(fl[0].subs(w, wr)) % p
                        v1 = int(fl[1].subs(w, wr)) % p
                        if v0 == 0 or v1 == 0:
                            ok_u = False
                            break
                        row.append(dlog5(v0 * pow(v1, -1, p), p, z5p))
                    if ok_u:
                        rows.append(row)
            if f5_rank(rows) == k_sp:
                break
        check(f5_rank(rows) == k_sp, f"683(263T+420) Sel^(hat-phi) = 0 ({k_sp} split(s) killed)")


def audit_latex_hygiene() -> None:
    print("\n=== LATEX HYGIENE, REFS, PRIVACY, STYLE ===")
    labels = set(re.findall(r"\\label\{([^}]+)\}", TEX))
    refs = set(re.findall(r"\\(?:eq)?ref\{([^}]+)\}", TEX))
    check(refs.issubset(labels), f"All refs defined (missing={refs - labels})")
    unused_labels = labels - refs
    if unused_labels:
        warn(f"Unused labels: {unused_labels}")

    bibs = set(re.findall(r"\\bibitem\{([^}]+)\}", TEX))
    cites_raw = re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", TEX)
    cites = {c.strip() for grp in cites_raw for c in grp.split(",")}
    check(cites.issubset(bibs), f"All cites defined (missing={cites - bibs})")
    unused_bibs = bibs - cites
    if unused_bibs:
        warn(f"Unused bibitems: {unused_bibs}")

    # Emails
    emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", TEX)
    check(all(e == "Ryosuke.Shiroshita@exactory.ai" for e in emails), f"Emails check: {emails}")

    # Local paths
    paths = re.findall(r"(/Users/|/home/|/tmp/|/opt/|C:\\)", TEX)
    check(not paths, f"No local filesystem paths: {paths}")

    # Em-dashes (--- or unicode)
    em_lines = [i + 1 for i, ln in enumerate(TEX.splitlines()) if "---" in ln or "\u2014" in ln]
    check(not em_lines, f"No em-dashes: lines {em_lines}")

    # Personal communication mentions
    pc_lines = [(i + 1, ln.strip()) for i, ln in enumerate(TEX.splitlines()) if "personal comm" in ln.lower() or "private comm" in ln.lower()]
    if pc_lines:
        warn(f"Personal communication mentions: {pc_lines}")

    # Check Section numbering matches prose in lines 157 and 569
    sec_lines = [(i + 1, ln.strip()) for i, ln in enumerate(TEX.splitlines()) if re.match(r"\\section\{", ln.strip())]
    for idx, (ln_no, txt) in enumerate(sec_lines, 1):
        print(f"       [INFO] Section {idx} (line {ln_no}): {txt}")


if __name__ == "__main__":
    audit_section2()
    audit_section3_and_rem31()
    audit_section4_eroshkin()
    audit_section5_schinzel()
    audit_section6_fiber()
    audit_section7_barriers()
    audit_section8_searches()
    audit_latex_hygiene()
    print(f"\n=== SUMMARY: {len(FAILURES)} failures, {len(WARNINGS)} warnings ===")
    for f_msg in FAILURES:
        print(f"  FAILURE: {f_msg}")
    for w_msg in WARNINGS:
        print(f"  WARNING: {w_msg}")
    raise SystemExit(1 if FAILURES else 0)
