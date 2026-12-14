"""Independent from-scratch verification audit for elliptic-curves-z5-exact-rank-5.

Re-derives and checks all polynomials, factorizations, irreducibility statements,
resultants, discriminants, birational maps, Weierstrass invariants, finite-field
point counts, scalar multiples, discrete-log matrices, Schinzel congruence classes,
single-fiber exact rank-5 certificate, extra fibers, Remark 2.3 claims, Velu dual
isogeny, Proposition 5 identities, proposal SHA-256 digests, literature capture
counts, and preconditions.json structural rules.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
from typing import Iterable

import sympy as sp

ROOT_DIR = Path(__file__).resolve().parents[2]
ATTACK_DIR = ROOT_DIR / "attack" / "elliptic-curves-z5-exact-rank-5"
WORK_DIR = ROOT_DIR / "work"

PASS_COUNT = 0
FAIL_COUNT = 0
FAILURES: list[str] = []


def record_check(label: str, ok: bool, detail: str = "") -> None:
    """Record and print the outcome of one atomic verification check."""
    global PASS_COUNT, FAIL_COUNT
    status = "PASS" if ok else "FAIL"
    if ok:
        PASS_COUNT += 1
    else:
        FAIL_COUNT += 1
        FAILURES.append(f"{label}: {detail}" if detail else label)
    suffix = f" | {detail}" if detail else ""
    print(f"[{status}] {label}{suffix}")


def is_prime_deterministic(n: int) -> bool:
    """Prove primality of a positive integer by trial division up to isqrt(n)."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    limit = math.isqrt(n)
    d = 5
    while d <= limit:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def compute_weierstrass_invariants(
    a1: sp.Expr, a2: sp.Expr, a3: sp.Expr, a4: sp.Expr, a6: sp.Expr
) -> dict[str, sp.Expr]:
    """Compute Tate invariants b2, b4, b6, b8, c4, c6, Delta for a long Weierstrass model."""
    b2 = sp.expand(a1**2 + 4 * a2)
    b4 = sp.expand(2 * a4 + a1 * a3)
    b6 = sp.expand(a3**2 + 4 * a6)
    b8 = sp.expand(a1**2 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3**2 - a4**2)
    c4 = sp.expand(b2**2 - 24 * b4)
    c6 = sp.expand(-(b2**3) + 36 * b2 * b4 - 216 * b6)
    delta = sp.expand(-(b2**2) * b8 - 8 * b4**3 - 27 * b6**2 + 9 * b2 * b4 * b6)
    return {
        "b2": b2,
        "b4": b4,
        "b6": b6,
        "b8": b8,
        "c4": c4,
        "c6": c6,
        "Delta": delta,
    }


def add_ec_points(
    p1: tuple | None,
    p2: tuple | None,
    coeffs: tuple,
    modulus: int | None = None,
) -> tuple | None:
    """Add two points on y^2 + a1*x*y + a3*y = x^3 + a2*x^2 + a4*x + a6."""
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    a1, a2, a3, a4, _a6 = coeffs
    x1, y1 = p1
    x2, y2 = p2
    if modulus is None:
        if sp.simplify(x1 - x2) == 0:
            if sp.simplify(y1 + y2 + a1 * x1 + a3) == 0:
                return None
            lam = sp.together((3 * x1**2 + 2 * a2 * x1 + a4 - a1 * y1) / (2 * y1 + a1 * x1 + a3))
        else:
            lam = sp.together((y2 - y1) / (x2 - x1))
        nu = sp.together(y1 - lam * x1)
        x3 = sp.together(lam**2 + a1 * lam - a2 - x1 - x2)
        y3 = sp.together(-(lam + a1) * x3 - nu - a3)
        return (x3, y3)

    m = modulus
    x1 %= m
    y1 %= m
    x2 %= m
    y2 %= m
    a1 %= m
    a2 %= m
    a3 %= m
    a4 %= m
    if x1 == x2:
        if (y1 + y2 + a1 * x1 + a3) % m == 0:
            return None
        num = (3 * x1 * x1 + 2 * a2 * x1 + a4 - a1 * y1) % m
        den = (2 * y1 + a1 * x1 + a3) % m
        lam = (num * pow(den, -1, m)) % m
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % m, -1, m)) % m
    nu = (y1 - lam * x1) % m
    x3 = (lam * lam + a1 * lam - a2 - x1 - x2) % m
    y3 = (-(lam + a1) * x3 - nu - a3) % m
    return (x3, y3)


def negate_ec_point(p: tuple | None, coeffs: tuple, modulus: int | None = None) -> tuple | None:
    """Negate a point on a long Weierstrass curve."""
    if p is None:
        return None
    a1, _a2, a3, _a4, _a6 = coeffs
    x1, y1 = p
    if modulus is None:
        return (x1, sp.together(-y1 - a1 * x1 - a3))
    return (x1 % modulus, (-y1 - a1 * x1 - a3) % modulus)


def multiply_ec_point(
    k: int, p: tuple | None, coeffs: tuple, modulus: int | None = None
) -> tuple | None:
    """Compute k * P by double-and-add."""
    if k == 0 or p is None:
        return None
    if k < 0:
        return multiply_ec_point(-k, negate_ec_point(p, coeffs, modulus), coeffs, modulus)
    acc = None
    base = p
    while k > 0:
        if k & 1:
            acc = add_ec_points(acc, base, coeffs, modulus)
        base = add_ec_points(base, base, coeffs, modulus)
        k >>= 1
    return acc


def count_ec_points_mod_p(coeffs: tuple[int, int, int, int, int], p: int) -> int:
    """Count projective F_p-points on a long Weierstrass curve by brute force over x."""
    a1, a2, a3, a4, a6 = [c % p for c in coeffs]
    total = 1  # point at infinity
    if p == 2:
        for x in range(2):
            for y in range(2):
                lhs = (y * y + a1 * x * y + a3 * y) % 2
                rhs = (x**3 + a2 * x**2 + a4 * x + a6) % 2
                if lhs == rhs:
                    total += 1
        return total
    for x in range(p):
        b = (a1 * x + a3) % p
        rhs = (x * x * x + a2 * x * x + a4 * x + a6) % p
        disc = (b * b + 4 * rhs) % p
        if disc == 0:
            total += 1
        elif pow(disc, (p - 1) // 2, p) == 1:
            total += 2
    return total


def eval_ec_tate_residual(pt: tuple, t_val) -> sp.Expr:
    """Evaluate y^2 + (1-t)xy - ty - (x^3 - tx^2)."""
    x_v, y_v = pt
    return y_v**2 + (1 - t_val) * x_v * y_v - t_val * y_v - (x_v**3 - t_val * x_v**2)


def compute_dlog_mod5(val: int, p: int, zeta5: int) -> int:
    """Return j in {0,1,2,3,4} such that val^((p-1)//5) == zeta5^j (mod p)."""
    val %= p
    if val == 0:
        raise ValueError(f"Zero input mod {p}")
    target = pow(val, (p - 1) // 5, p)
    cur = 1
    for j in range(5):
        if cur == target:
            return j
        cur = (cur * zeta5) % p
    raise ValueError(f"No dlog found for {val} mod {p} with zeta5={zeta5}")


def find_zeta5(p: int) -> int:
    """Find a deterministic primitive 5th root of unity mod p (p == 1 mod 5)."""
    assert (p - 1) % 5 == 0
    for g in range(2, p):
        z = pow(g, (p - 1) // 5, p)
        if z != 1 and pow(z, 5, p) == 1:
            return z
    raise RuntimeError(f"Failed to find zeta5 mod {p}")


def compute_vp(n: int, p: int) -> int:
    """Return the p-adic valuation of nonzero integer n."""
    assert n != 0
    n = abs(n)
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def compute_poly_val_mod(coeffs_desc: list[int], x: int, mod: int) -> int:
    """Evaluate polynomial (descending coefficients) at x modulo mod via Horner's rule."""
    acc = 0
    for c in coeffs_desc:
        acc = (acc * x + c) % mod
    return acc


def compute_poly_deriv_desc(coeffs_desc: list[int]) -> list[int]:
    """Differentiate polynomial represented by descending integer coefficients."""
    deg = len(coeffs_desc) - 1
    return [coeffs_desc[i] * (deg - i) for i in range(deg)]


def compute_mat_rank_mod5(rows: list[list[int]]) -> int:
    """Compute rank of a matrix over F_5 by Gaussian elimination."""
    if not rows:
        return 0
    m = len(rows)
    n = len(rows[0])
    a = [[x % 5 for x in r] for r in rows]
    rank = 0
    for col in range(n):
        pivot = None
        for r in range(rank, m):
            if a[r][col] % 5 != 0:
                pivot = r
                break
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        inv = pow(a[rank][col], -1, 5)
        a[rank] = [(x * inv) % 5 for x in a[rank]]
        for r in range(m):
            if r != rank and a[r][col] != 0:
                fac = a[r][col]
                a[r] = [(a[r][c] - fac * a[rank][c]) % 5 for c in range(n)]
        rank += 1
    return rank


def compute_mat_det_exact(rows: list[list[int]]) -> int:
    """Compute exact integer determinant via SymPy."""
    return int(sp.Matrix(rows).det())


def verify_section_1() -> None:
    """Verify universal curve E_t, invariants, Velu dual E_t', t -> -1/t iso, and f_{5,P}."""
    print("\n=== SECTION 1: UNIVERSAL CURVE, VELU ISOGENY, AND f_{5,P} ===")
    t, x, y, X, Y, z = sp.symbols("t x y X Y z")
    coeffs = (1 - t, -t, -t, sp.Integer(0), sp.Integer(0))

    p1 = (sp.Integer(0), sp.Integer(0))
    p2 = multiply_ec_point(2, p1, coeffs)
    p3 = multiply_ec_point(3, p1, coeffs)
    p4 = multiply_ec_point(4, p1, coeffs)
    p5 = multiply_ec_point(5, p1, coeffs)
    record_check("Sec1: P=(0,0) on E_t", sp.expand(eval_ec_tate_residual(p1, t)) == 0)
    record_check("Sec1: 2P=(t, t^2)", p2 == (t, t**2), str(p2))
    record_check("Sec1: 3P=(t, 0)", p3 == (t, 0), str(p3))
    record_check("Sec1: 4P=(0, t)", p4 == (0, t), str(p4))
    record_check("Sec1: 5P=O", p5 is None, str(p5))

    inv = compute_weierstrass_invariants(*coeffs)
    record_check("Sec1: b2 = t^2 - 6t + 1", sp.expand(inv["b2"] - (t**2 - 6 * t + 1)) == 0)
    record_check("Sec1: b4 = t(t - 1)", sp.expand(inv["b4"] - t * (t - 1)) == 0)
    record_check("Sec1: b6 = t^2", sp.expand(inv["b6"] - t**2) == 0)
    record_check("Sec1: b8 = -t^3", sp.expand(inv["b8"] - (-t**3)) == 0)
    c4_exp = t**4 - 12 * t**3 + 14 * t**2 + 12 * t + 1
    c6_exp = -(t**2 + 1) * (t**4 - 18 * t**3 + 74 * t**2 + 18 * t + 1)
    delta_exp = t**5 * (t**2 - 11 * t - 1)
    record_check("Sec1: c4(t)", sp.expand(inv["c4"] - c4_exp) == 0)
    record_check("Sec1: c6(t)", sp.expand(inv["c6"] - c6_exp) == 0)
    record_check("Sec1: Delta(t)", sp.expand(inv["Delta"] - delta_exp) == 0)

    res_c4_q = sp.resultant(c4_exp, t**2 - 11 * t - 1, t)
    disc_q = sp.discriminant(t**2 - 11 * t - 1, t)
    res_c43_d = sp.resultant(c4_exp**3, delta_exp, t)
    record_check("Sec1: Res(c4, t^2-11t-1) = 25", res_c4_q == 25, str(res_c4_q))
    record_check("Sec1: disc(t^2-11t-1) = 125", disc_q == 125, str(disc_q))
    record_check("Sec1: c4(0)=1, c6(0)=-1", c4_exp.subs(t, 0) == 1 and c6_exp.subs(t, 0) == -1)
    record_check("Sec1: Res(c4^3, Delta) != 0", res_c43_d != 0, f"val={sp.factorint(int(res_c43_d))}")
    record_check(
        "Sec1: deg j(E_t) = 12",
        max(sp.degree(c4_exp**3, t), sp.degree(delta_exp, t)) == 12,
    )

    # Velu normalized quotient for F^+ = {P, 2P}
    a1, a2, a3, a4, a6 = coeffs
    v_sum = sp.Integer(0)
    w_sum = sp.Integer(0)
    phi_x = x
    phi_y = y
    for xq, yq in (p1, p2):
        gx = sp.expand(3 * xq**2 + 2 * a2 * xq + a4 - a1 * yq)
        gy = sp.expand(-2 * yq - a1 * xq - a3)
        vq = sp.expand(2 * gx - a1 * gy)
        uq = sp.expand(gy**2)
        v_sum = sp.expand(v_sum + vq)
        w_sum = sp.expand(w_sum + uq + xq * vq)
        phi_x += vq / (x - xq) + uq / (x - xq) ** 2
        phi_y -= (
            uq * (2 * y + a1 * x + a3) / (x - xq) ** 3
            + vq * (a1 * (x - xq) + y - yq) / (x - xq) ** 2
            + (a1 * uq - gx * gy) / (x - xq) ** 2
        )
    a4_dual = sp.expand(a4 - 5 * v_sum)
    a6_dual = sp.expand(a6 - (a1**2 + 4 * a2) * v_sum - 7 * w_sum)
    a4_printed = -5 * t**3 - 10 * t**2 + 5 * t
    a6_printed = -(t**5) - 10 * t**4 + 5 * t**3 - 15 * t**2 + t
    record_check("Sec1: Velu A4'", a4_dual == a4_printed, f"got={a4_dual}")
    record_check("Sec1: Velu A6'", a6_dual == a6_printed, f"got={a6_dual}")

    inv_dual = compute_weierstrass_invariants(a1, a2, a3, a4_dual, a6_dual)
    record_check(
        "Sec1: Delta'(t) = t(t^2-11t-1)^5",
        sp.expand(inv_dual["Delta"] - t * (t**2 - 11 * t - 1) ** 5) == 0,
    )
    record_check(
        "Sec1: c4'(0)=1, c6'(0)=-1",
        inv_dual["c4"].subs(t, 0) == 1 and inv_dual["c6"].subs(t, 0) == -1,
    )
    res_c4p_q = sp.resultant(inv_dual["c4"], t**2 - 11 * t - 1, t)
    record_check(
        "Sec1: Res(c4', t^2-11t-1) power of 5",
        res_c4p_q == 5**10,
        f"val={sp.factorint(int(res_c4p_q))}",
    )

    # Check Velu morphism lands on E_t' and pulls back omega_{E_t'} = omega_{E_t}
    curve_eq = sp.expand(y**2 + a1 * x * y + a3 * y - (x**3 + a2 * x**2 + a4 * x + a6))
    dual_eq_sub = sp.together(
        phi_y**2 + a1 * phi_x * phi_y + a3 * phi_y - (phi_x**3 + a2 * phi_x**2 + a4_dual * phi_x + a6_dual)
    )
    num_dual, _ = sp.fraction(dual_eq_sub)
    _, rem_dual = sp.div(sp.Poly(num_dual, y), sp.Poly(curve_eq, y))
    record_check("Sec1: Velu phi(E_t) subset E_t'", rem_dual.is_zero)

    # Pullback differential check: d(phi_x)/(2*phi_y + a1*phi_x + a3) = dx/(2y + a1*x + a3)
    dphix_dx = sp.diff(phi_x, x)
    ratio_omega = sp.together(dphix_dx * (2 * y + a1 * x + a3) - (2 * phi_y + a1 * phi_x + a3))
    num_om, _ = sp.fraction(ratio_omega)
    _, rem_om = sp.div(sp.Poly(num_om, y), sp.Poly(curve_eq, y))
    record_check("Sec1: phi^* omega_{E_t'} = omega_{E_t}", rem_om.is_zero)

    # Isomorphism E_{-1/t} -> E_t
    x_iso = t + t**2 * X
    y_iso = t**2 + t**3 * X + t**3 * Y
    lhs_iso = sp.expand(eval_ec_tate_residual((x_iso, y_iso), t))
    rhs_iso = sp.expand(t**6 * eval_ec_tate_residual((X, Y), -1 / t))
    record_check("Sec1: E_{-1/t} -> E_t isomorphism eq", lhs_iso == rhs_iso)
    record_check(
        "Sec1: E_{-1/t} -> E_t sends (0,0) to 2P=(t,t^2)",
        (x_iso.subs({X: 0, Y: 0}), y_iso.subs({X: 0, Y: 0})) == (t, t**2),
    )

    # Divisor checks for f_{5,P} = y^2 (y - t*x) / (x - t)^2
    record_check("Sec1: div(y) poly = -x^2(x-t)", sp.expand(curve_eq.subs(y, 0) + x**2 * (x - t)) == 0)
    record_check(
        "Sec1: div(y-tx) poly = -x(x-t)^2",
        sp.expand(curve_eq.subs(y, t * x) + x * (x - t) ** 2) == 0,
    )
    record_check(
        "Sec1: div(x-t) poly = y(y-t^2)",
        sp.expand(curve_eq.subs(x, t) - y * (y - t**2)) == 0,
    )
    f5p = y**2 * (y - t * x) / (x - t) ** 2
    record_check("Sec1: f_{5,P}(4P) = t", sp.simplify(f5p.subs({x: 0, y: t}) - t) == 0)
    # Formal group expansion: w = -1/y, z = -x/y, so x = z/w, y = -1/w
    w_sym = sp.Symbol("w")
    fg_eq = sp.expand(-(w_sym**3) * curve_eq.subs({x: z / w_sym, y: -1 / w_sym}))
    # Solve w = z^3 + ... up to z^6
    w_ser = z**3
    for deg in range(4, 7):
        rem = sp.series(fg_eq.subs(w_sym, w_ser), z, 0, deg + 1).removeO()
        coeff = sp.expand(rem.coeff(z, deg))
        w_ser = sp.expand(w_ser - coeff * z**deg)
    f5p_z = sp.series(
        f5p.subs({x: z / w_ser, y: -1 / w_ser}), z, 0, 1
    ).removeO()
    lead_term = sp.expand(f5p_z.coeff(z, -5))
    record_check(
        "Sec1: f_{5,P} = -z^{-5}(1 + ...)",
        lead_term == -1 and sp.Poly(sp.expand(f5p_z * z**5), z).degree() <= 5,
        f"z^5*f5p mod z = {lead_term}",
    )


def verify_section_2() -> None:
    """Verify Theorem 1 (r_D = 1 and r_{Dh} = 0) and Remark 2.3."""
    print("\n=== SECTION 2: THEOREM 1 (EXACT GENERIC RANK OVER C') & REMARK 2.3 ===")
    k, s, v, y, X, Y, t, u = sp.symbols("k s v y X Y t u")

    u_k = (3 * k**4 + 16 * k**3 - 18 * k**2 - 16 * k + 3) / (3 * (k**2 + 1) ** 2)
    t_u = (5 - 9 * u**2) / (90 * (u**2 - 1))
    u_s = 5 * (s**2 - 9) / (3 * (s**2 + 9))
    s_k = 6 * (k**2 + k - 1) / (k**2 - 4 * k - 1)

    A_s = -(s**2 - 3 * s - 9) * (s**2 + 3 * s - 9)
    B_s = 2 * (s - 6) * (s + 6) * (2 * s - 3) * (2 * s + 3)
    Q_s = s**8 - 36 * s**6 + 81 * s**4 - 2916 * s**2 + 6561
    h_s = 5 * (s**2 + 9)
    D_s = -15 * (s**2 + 2 * s - 39)
    F2_s = -3 * (s**2 + 9) * (s**2 + 2 * s - 39)

    record_check("Thm1: t(u(s)) = A(s)/B(s)", sp.simplify(t_u.subs(u, u_s) - A_s / B_s) == 0)
    record_check(
        "Thm1: A(s)^2 - 11 A(s) B(s) - B(s)^2 = 25 Q(s)",
        sp.expand(A_s**2 - 11 * A_s * B_s - B_s**2 - 25 * Q_s) == 0,
    )
    record_check("Thm1: F2(s) = D(s)h(s)/25", sp.expand(D_s * h_s - 25 * F2_s) == 0)
    record_check("Thm1: u(s(k)) = u(k)", sp.simplify(u_s.subs(s, s_k) - u_k) == 0)
    record_check(
        "Thm1: 2(3u(s)+5) = h(s)*(2s/(s^2+9))^2",
        sp.simplify(2 * (3 * u_s + 5) - h_s * (2 * s / (s**2 + 9)) ** 2) == 0,
    )
    quartic_cprime = -5 * (3 * k**4 + 116 * k**3 - 218 * k**2 - 116 * k + 3)
    record_check(
        "Thm1: D(s(k)) = 9*quartic_C'/(k^2-4k-1)^2",
        sp.simplify(D_s.subs(s, s_k) - 9 * quartic_cprime / (k**2 - 4 * k - 1) ** 2) == 0,
    )
    record_check(
        "Thm1: C' quartic squarefree (genus 1)",
        sp.discriminant(quartic_cprime, k) != 0,
    )
    r_dp = -4 * (k**2 + k - 1) / (k**2 + 1)
    sqrt_h_in_qk = sp.simplify(r_dp * (s_k**2 + 9) / (2 * s_k))
    record_check(
        "Thm1: sqrt(h(s(k))) in Q(k)",
        sp.simplify(sqrt_h_in_qk**2 - h_s.subs(s, s_k)) == 0,
        f"sqrt(h)={sqrt_h_in_qk}",
    )

    # Discriminants, pairwise resultants, irreducibility of Q(s)
    polys_s = [("A", A_s), ("B", B_s), ("Q", Q_s), ("D", D_s), ("h", h_s)]
    all_sqf = all(sp.discriminant(sp.Poly(p_expr, s)) != 0 for _, p_expr in polys_s)
    record_check("Thm1: A,B,Q,D,h all squarefree", all_sqf)
    pair_res_ok = True
    for i in range(len(polys_s)):
        for j in range(i + 1, len(polys_s)):
            r_ij = sp.resultant(polys_s[i][1], polys_s[j][1], s)
            if r_ij == 0:
                pair_res_ok = False
    record_check("Thm1: all 10 pairwise resultants nonzero", pair_res_ok)
    res_ab_q = int(sp.resultant(A_s * B_s, Q_s, s))
    res_a_q = int(sp.resultant(A_s, Q_s, s))
    res_b_q = int(sp.resultant(B_s, Q_s, s))
    record_check(
        "Thm1: Res(AB, Q) = 2^8 * 3^32 (line 107)",
        res_ab_q == 2**8 * 3**32,
        f"Res(AB,Q)={sp.factorint(abs(res_ab_q))}, Res(A,Q)={sp.factorint(abs(res_a_q))}, Res(B,Q)={sp.factorint(abs(res_b_q))}",
    )
    record_check("Thm1: Q(s) irreducible over Q", sp.Poly(Q_s, s, domain="QQ").is_irreducible)
    t_inf = sp.limit(A_s / B_s, s, sp.oo)
    delta_inf = t_inf**5 * (t_inf**2 - 11 * t_inf - 1)
    record_check(
        "Thm1: t(oo)=-1/8, Delta(-1/8)=-25/2^21",
        t_inf == sp.Rational(-1, 8) and delta_inf == sp.Rational(-25, 2**21),
        f"t_inf={t_inf}, delta={delta_inf}",
    )

    # Step 2.1: r_D <= 1
    record_check("Step2.1: (-6,15) on y^2=D(s)", D_s.subs(s, -6) == 15**2)
    s_v = -6 * (v**2 + 5 * v - 10) / (v**2 + 15)
    y_v = -15 * (v**2 - 10 * v - 15) / (v**2 + 15)
    sig_v = 5 * (v + 3) / (v - 5)
    record_check("Step2.1: y(v)^2 = D(s(v))", sp.simplify(y_v**2 - D_s.subs(s, s_v)) == 0)
    record_check("Step2.1: sigma(sigma(v)) = v", sp.simplify(sig_v.subs(v, sig_v) - v) == 0)
    record_check("Step2.1: s(sigma(v)) = s(v)", sp.simplify(s_v.subs(v, sig_v) - s_v) == 0)
    record_check("Step2.1: y(sigma(v)) = -y(v)", sp.simplify(y_v.subs(v, sig_v) + y_v) == 0)
    # Derive linear relation cancelling v^2 between (s+6)*v^2 + 30*v + 15*s - 60 = 0 and (y+15)*v^2 - 150*v + 15*y - 225 = 0
    eq_s = sp.expand(s * (v**2 + 15) + 6 * (v**2 + 5 * v - 10))
    eq_y = sp.expand(y * (v**2 + 15) + 15 * (v**2 - 10 * v - 15))
    lin_eq = sp.expand((y + 15) * eq_s - (s + 6) * eq_y)
    v_inv_exact = sp.cancel(sp.solve(lin_eq, v)[0])
    record_check(
        "Step2.1: C_D -> P^1 birational inverse v_inv(s(v), y(v)) = v",
        sp.gcd(sp.Poly(-6 * (v**2 + 5 * v - 10), v), sp.Poly(v**2 + 15, v)).degree() == 0
        and sp.cancel(v_inv_exact.subs({s: s_v, y: y_v}) - v) == 0,
        f"v={v_inv_exact}",
    )

    qv_printed_coeffs = [
        1, 2720, 71720, 593600, -213700, -26028000, -76721000, 323800000,
        1241543750, -2760500000, -7946225000, 16813000000, 10671437500,
        -24922500000, -26164375000, 72425000000, -39562109375,
    ]
    qv_printed = sp.Poly(qv_printed_coeffs, v, domain="ZZ").as_expr()
    qv_computed = sp.expand(sp.cancel(Q_s.subs(s, s_v) * (v**2 + 15) ** 8))
    qv_diff = sp.expand(qv_computed - 6561 * qv_printed)
    record_check(
        "Step2.1: Q(s(v))*(v^2+15)^8 = 6561*Q_v(v)",
        qv_diff == 0,
        f"diff={qv_diff}" if qv_diff != 0 else "exact match (17 coeffs)",
    )
    record_check("Step2.1: Q_v(v) irreducible deg 16 over Q", sp.Poly(qv_printed, v, domain="QQ").is_irreducible)

    qv_deriv = compute_poly_deriv_desc(qv_printed_coeffs)
    record_check(
        "Step2.1: Q_v(9) == 0, Q_v'(9) == 75 (mod 109)",
        compute_poly_val_mod(qv_printed_coeffs, 9, 109) == 0
        and compute_poly_val_mod(qv_deriv, 9, 109) == 75
        and 109 % 5 == 4
        and is_prime_deterministic(109),
        f"Q_v(9)={compute_poly_val_mod(qv_printed_coeffs, 9, 109)}, Q_v'(9)={compute_poly_val_mod(qv_deriv, 9, 109)}",
    )

    num_a_v = sp.expand(sp.cancel(A_s.subs(s, s_v) * (v**2 + 15) ** 4))
    num_a_exp = -405 * (v**2 - 5) * (v**2 + 10 * v + 5) * (v**4 + 30 * v**3 - 20 * v**2 - 550 * v + 475)
    num_b_v = sp.expand(sp.cancel(B_s.subs(s, s_v) * (v**2 + 15) ** 4))
    num_b_exp = 16200 * (v - 5) * (v - 1) * (v + 5) * (2 * v**2 + 5 * v + 5) * (3 * v**2 + 20 * v - 55)
    record_check("Step2.1: num(A(s(v))) factorization", sp.expand(num_a_v - num_a_exp) == 0)
    record_check("Step2.1: num(B(s(v))) factorization", sp.expand(num_b_v - num_b_exp) == 0)
    record_check("Step2.1: gcd(num_a_v, v^2+15)=1 and gcd(num_b_v, v^2+15)=1",
                 sp.gcd(sp.Poly(num_a_v, v), sp.Poly(v**2 + 15, v)).degree() == 0
                 and sp.gcd(sp.Poly(num_b_v, v), sp.Poly(v**2 + 15, v)).degree() == 0)

    inert_pairs = [
        (v**4 + 30 * v**3 - 20 * v**2 - 550 * v + 475, s**2 + 3 * s - 9, 4),
        (2 * v**2 + 5 * v + 5, 2 * s + 3, 2),
        (3 * v**2 + 20 * v - 55, s - 6, 2),
    ]
    for fac_v, base_s, deg_f in inert_pairs:
        is_irr = sp.Poly(fac_v, v, domain="QQ").is_irreducible
        pulled_sig = sp.expand(sp.cancel(fac_v.subs(v, sig_v) * (v - 5) ** deg_f))
        is_sig_inv = sp.Poly(pulled_sig, v, domain="QQ").monic() == sp.Poly(fac_v, v, domain="QQ").monic()
        pulled_s = sp.expand(sp.cancel(base_s.subs(s, s_v) * (v**2 + 15) ** (deg_f // 2)))
        matches_s = sp.Poly(pulled_s, v, domain="QQ").monic() == sp.Poly(fac_v, v, domain="QQ").monic()
        record_check(
            f"Step2.1: inert factor {fac_v} over {base_s}",
            is_irr and is_sig_inv and matches_s,
            f"irr={is_irr}, sig_inv={is_sig_inv}, matches_base={matches_s}, actual_pulled={sp.factor(pulled_s)}",
        )

    record_check(
        "Step2.1: v^2-5 and v^2+10v+5 irreducible and above s^2-3s-9",
        sp.Poly(v**2 - 5, v, domain="QQ").is_irreducible
        and sp.Poly(v**2 + 10 * v + 5, v, domain="QQ").is_irreducible
        and sp.Poly(sp.expand(sp.cancel((s**2 - 3 * s - 9).subs(s, s_v) * (v**2 + 15) ** 2)), v, domain="QQ").monic()
        == sp.Poly(sp.expand((v**2 - 5) * (v**2 + 10 * v + 5)), v, domain="QQ").monic(),
    )
    record_check(
        "Step2.1: v-5 and oo above s+6",
        sp.Poly(sp.expand(sp.cancel((s + 6).subs(s, s_v) * (v**2 + 15))), v, domain="QQ").monic() == sp.Poly(v - 5, v, domain="QQ"),
    )
    record_check(
        "Step2.1: v-1 and v+5 above 2s-3",
        sp.Poly(sp.expand(sp.cancel((2 * s - 3).subs(s, s_v) * (v**2 + 15))), v, domain="QQ").monic()
        == sp.Poly(sp.expand((v - 1) * (v + 5)), v, domain="QQ"),
    )

    g1 = (v - 5) ** 2 / 40
    g2 = 5 * (v - 1) ** 2 / (2 * (v + 5) ** 2)
    g3 = 4 * (v**2 - 5) ** 2 / (v**2 + 10 * v + 5) ** 2
    for idx, gi in enumerate((g1, g2, g3), 1):
        prod_i = sp.simplify(gi.subs(v, sig_v) * gi)
        record_check(f"Step2.1: g_{idx}(sigma(v)) = 1/g_{idx}(v)", prod_i == 1, f"prod={prod_i}")

    record_check(
        "Step2.1: Q_v(44)==0, Q_v'(44)==77 (mod 101)",
        compute_poly_val_mod(qv_printed_coeffs, 44, 101) == 0
        and compute_poly_val_mod(qv_deriv, 44, 101) == 77
        and (44 * 44 + 15) % 101 != 0,
        f"val={compute_poly_val_mod(qv_printed_coeffs, 44, 101)}, deriv={compute_poly_val_mod(qv_deriv, 44, 101)}",
    )
    record_check(
        "Step2.1: Q_v(72)==0, Q_v'(72)==94 (mod 101)",
        compute_poly_val_mod(qv_printed_coeffs, 72, 101) == 0
        and compute_poly_val_mod(qv_deriv, 72, 101) == 94
        and (72 * 72 + 15) % 101 != 0,
        f"val={compute_poly_val_mod(qv_printed_coeffs, 72, 101)}, deriv={compute_poly_val_mod(qv_deriv, 72, 101)}",
    )
    z101 = pow(2, 20, 101)
    record_check("Step2.1: 2^20 == 95 (mod 101) prim 5th root", z101 == 95 and pow(95, 5, 101) == 1)
    dlog_rows = {}
    for r in (44, 72):
        row = []
        for gi in (g1, g2, g3):
            gv = sp.Rational(gi.subs(v, r))
            assert gv.q % 101 != 0 and gv.p % 101 != 0
            val_mod = (gv.p * pow(gv.q, -1, 101)) % 101
            row.append(compute_dlog_mod5(val_mod, 101, 95))
        dlog_rows[r] = tuple(row)
    record_check("Step2.1: r=44 dlog row = (3, 1, 0)", dlog_rows[44] == (3, 1, 0), str(dlog_rows[44]))
    record_check("Step2.1: r=72 dlog row = (0, 2, 1)", dlog_rows[72] == (0, 2, 1), str(dlog_rows[72]))
    minor_13 = (dlog_rows[44][0] * dlog_rows[72][2] - dlog_rows[44][2] * dlog_rows[72][0]) % 5
    record_check("Step2.1: minor cols (1,3) = 3 mod 5", minor_13 == 3, str(minor_13))

    # Cross-check line 110 parenthetical: delta_E(P_5) across all good roots for p == 1 mod 5, p < 600
    p7_s = 2 * s**7 + 21 * s**6 - 54 * s**5 - 1161 * s**4 - 1701 * s**3 + 15552 * s**2 + 45198 * s + 30618
    x5_s = -(s**2 - 3 * s - 9) * p7_s / (3 * (s - 6) ** 2 * (s + 3) ** 2 * (s + 6) * (2 * s + 3) ** 2 * (s**2 + 2 * s - 39))
    t_s = A_s / B_s
    dt_x5 = sp.factor(((1 - t_s) * x5_s - t_s) ** 2 + 4 * (x5_s**3 - t_s * x5_s**2))
    cof_sq = sp.factor(dt_x5 / D_s)
    num_c, den_c = sp.fraction(cof_sq)
    num_lc, num_list = sp.Poly(num_c, s, domain="QQ").sqf_list()
    den_lc, den_list = sp.Poly(den_c, s, domain="QQ").sqf_list()
    lc_ratio = sp.Rational(num_lc, den_lc)
    is_int_sq = lambda n: n >= 0 and math.isqrt(int(n)) ** 2 == int(n)
    is_sq_x5 = (
        is_int_sq(lc_ratio.p)
        and is_int_sq(lc_ratio.q)
        and all(e % 2 == 0 for _, e in num_list)
        and all(e % 2 == 0 for _, e in den_list)
    )
    record_check("Step2.1: D_{t(s)}(x_5) = D(s) * square in Q(s)", is_sq_x5)
    sqrt_cof = sp.Rational(math.isqrt(lc_ratio.p), math.isqrt(lc_ratio.q))
    for fac_p, e in num_list:
        sqrt_cof *= fac_p.as_expr() ** (e // 2)
    for fac_p, e in den_list:
        sqrt_cof /= fac_p.as_expr() ** (e // 2)
    x5_v = sp.together(x5_s.subs(s, s_v))
    t_v = sp.together(t_s.subs(s, s_v))
    y5_v = sp.together((y_v * sqrt_cof.subs(s, s_v) - (1 - t_v) * x5_v + t_v) / 2)
    f5_p5_v = sp.factor(y5_v**2 * (y5_v - t_v * x5_v) / (x5_v - t_v) ** 2)
    # Check f5_p5_v / (g1^-1 g2^3 g3^-1)^e is a 5th power in Q(v)!
    matched_e = None
    for e in (1, 2, 3, 4):
        cand = sp.cancel(f5_p5_v * (g1 ** (-1) * g2**3 * g3 ** (-1)) ** (-e))
        cn, cd = sp.fraction(cand)
        cn_lc, cn_fl = sp.Poly(cn, v, domain="ZZ").factor_list()
        cd_lc, cd_fl = sp.Poly(cd, v, domain="ZZ").factor_list()
        if all(ex % 5 == 0 for _, ex in cn_fl) and all(ex % 5 == 0 for _, ex in cd_fl):
            # Check integer ratio is a 5th power
            f_lc_n = sp.factorint(abs(int(cn_lc)))
            f_lc_d = sp.factorint(abs(int(cd_lc)))
            if all(ex % 5 == 0 for ex in f_lc_n.values()) and all(ex % 5 == 0 for ex in f_lc_d.values()):
                matched_e = e
                break
    record_check(
        "Step2.1: EXACT f_{5,P}(P_5) = (g1^-1 g2^3 g3^-1)^e * 5th-power in Q(v)",
        matched_e is not None,
        f"e={matched_e}",
    )
    # Count good roots for p == 1 mod 5, p < 600 and check delta_E(P_5) match
    good_root_all = []
    good_root_p5_ok = []
    f5_p5_num, f5_p5_den = sp.fraction(sp.together(f5_p5_v))
    f5_p5_num_p = sp.Poly(f5_p5_num, v, domain="ZZ")
    f5_p5_den_p = sp.Poly(f5_p5_den, v, domain="ZZ")
    a_v_p = sp.Poly(num_a_v, v, domain="ZZ")
    b_v_p = sp.Poly(num_b_v, v, domain="ZZ")
    p5_mismatch = 0
    for p in range(11, 600, 10):
        if not is_prime_deterministic(p):
            continue
        z5 = find_zeta5(p)
        for r in range(p):
            if compute_poly_val_mod(qv_printed_coeffs, r, p) != 0:
                continue
            if compute_poly_val_mod(qv_deriv, r, p) == 0 or (r * r + 15) % p == 0:
                continue
            if (r - 5) % p == 0 or (r - 1) % p == 0 or (r + 5) % p == 0 or (r * r - 5) % p == 0 or (r * r + 10 * r + 5) % p == 0:
                continue
            good_root_all.append((p, r))
            ab_ok = int(a_v_p.eval(r)) % p != 0 and int(b_v_p.eval(r)) % p != 0
            nv = int(f5_p5_num_p.eval(r)) % p
            dv = int(f5_p5_den_p.eval(r)) % p
            if ab_ok and nv != 0 and dv != 0:
                good_root_p5_ok.append((p, r))
                dlog_p5 = compute_dlog_mod5((nv * pow(dv, -1, p)) % p, p, z5)
                row = []
                for gi in (g1, g2, g3):
                    gv = sp.Rational(gi.subs(v, r))
                    row.append(compute_dlog_mod5((gv.p * pow(gv.q, -1, p)) % p, p, z5))
                if dlog_p5 != (-row[0] + 3 * row[1] - row[2]) % 5:
                    p5_mismatch += 1
    diff_roots = sorted(set(good_root_all) - set(good_root_p5_ok))
    by_p = {}
    for pp, rr in good_root_all:
        by_p.setdefault(pp, []).append(rr)
    print(f"       Step2.1 roots by p<600 (total={len(good_root_all)}): {by_p}")
    record_check(
        "Step2.1: good roots p==1 mod 5, p<600 (line 110 says 36)",
        len(good_root_all) == 36 or len(good_root_p5_ok) == 36,
        f"all_g_unit={len(good_root_all)}, p5_unit={len(good_root_p5_ok)}, excluded={diff_roots}, p5_mismatch={p5_mismatch}",
    )

    # Step 2.2: r_{Dh} = 0
    record_check("Step2.2: w1=(-6,45) on y^2=F2(s)", F2_s.subs(s, -6) == 45**2)
    record_check("Step2.2: F2(s) squarefree", sp.discriminant(sp.Poly(F2_s, s)) != 0)
    u0 = s + 6
    X_map = (90 * (y + 45) + 810 * u0) / u0**2
    Y_map = -810 * (59 * u0**2 - 90 * u0 - 10 * y - 450) / u0**3
    ew_coeffs = (18, -531, 5940, 24300, -12903300)
    ew_eq = sp.expand(Y**2 + 18 * X * Y + 5940 * Y - (X**3 - 531 * X**2 + 24300 * X - 12903300))
    cdh_eq = sp.expand(y**2 - F2_s)

    ew_sub_num, _ = sp.fraction(sp.together(ew_eq.subs({X: X_map, Y: Y_map})))
    _, rem_ew = sp.div(sp.Poly(ew_sub_num, y), sp.Poly(cdh_eq, y))
    record_check("Step2.2: forward map C_Dh -> E_W satisfies E_W", rem_ew.is_zero)

    u0_inv = 90 * (X - 531) / Y
    s_inv = u0_inv - 6
    y_inv = (X * u0_inv**2 - 810 * u0_inv - 4050) / 90
    cdh_sub_num, _ = sp.fraction(sp.together(cdh_eq.subs({s: s_inv, y: y_inv})))
    _, rem_cdh = sp.div(sp.Poly(cdh_sub_num, Y), sp.Poly(ew_eq, Y))
    record_check("Step2.2: inverse map E_W -> C_Dh satisfies C_Dh", rem_cdh.is_zero)

    # Round-trip forward o inverse and inverse o forward
    rt_s_num, _ = sp.fraction(sp.together(s_inv.subs({X: X_map, Y: Y_map}) - s))
    rt_y_num, _ = sp.fraction(sp.together(y_inv.subs({X: X_map, Y: Y_map}) - y))
    _, rem_rts = sp.div(sp.Poly(rt_s_num, y), sp.Poly(cdh_eq, y))
    _, rem_rty = sp.div(sp.Poly(rt_y_num, y), sp.Poly(cdh_eq, y))
    record_check("Step2.2: inverse(forward(s,y)) = (s,y)", rem_rts.is_zero and rem_rty.is_zero)

    rt_X_num, _ = sp.fraction(sp.together(X_map.subs({s: s_inv, y: y_inv}) - X))
    rt_Y_num, _ = sp.fraction(sp.together(Y_map.subs({s: s_inv, y: y_inv}) - Y))
    _, rem_rtX = sp.div(sp.Poly(rt_X_num, Y), sp.Poly(ew_eq, Y))
    _, rem_rtY = sp.div(sp.Poly(rt_Y_num, Y), sp.Poly(ew_eq, Y))
    record_check("Step2.2: forward(inverse(X,Y)) = (X,Y)", rem_rtX.is_zero and rem_rtY.is_zero)

    # Local expansion at s = -6 + eps for w1 (y -> +45) and w1' (y -> -45)
    eps = sp.Symbol("eps")
    y_plus = sp.series(sp.sqrt(F2_s.subs(s, -6 + eps)), eps, 0, 5).removeO()
    y_minus = -y_plus
    X_plus = sp.series(X_map.subs({s: -6 + eps, y: y_plus}), eps, 0, 2).removeO()
    Y_plus = sp.series(Y_map.subs({s: -6 + eps, y: y_plus}), eps, 0, 2).removeO()
    X_minus = sp.limit(X_map.subs({s: -6 + eps, y: y_minus}), eps, 0)
    Y_minus = sp.limit(Y_map.subs({s: -6 + eps, y: y_minus}), eps, 0)
    record_check(
        "Step2.2: w1=(-6,45) -> O (poles ord -2, -3)",
        sp.expand(X_plus * eps**2).subs(eps, 0) != 0 and sp.expand(Y_plus * eps**3).subs(eps, 0) != 0,
        f"X={sp.expand(X_plus * eps**2).subs(eps, 0)}*eps^-2, Y={sp.expand(Y_plus * eps**3).subs(eps, 0)}*eps^-3",
    )
    record_check(
        "Step2.2: w1'=(-6,-45) -> (531, -15498)",
        (X_minus, Y_minus) == (531, -15498),
        f"got=({X_minus}, {Y_minus})",
    )
    w2_img = (X_map.subs({s: sp.Rational(3, 2), y: sp.Rational(135, 4)}), Y_map.subs({s: sp.Rational(3, 2), y: sp.Rational(135, 4)}))
    w2p_img = (X_map.subs({s: sp.Rational(3, 2), y: sp.Rational(-135, 4)}), Y_map.subs({s: sp.Rational(3, 2), y: sp.Rational(-135, 4)}))
    record_check("Step2.2: w2=(3/2, 135/4) -> (234, -3564)", w2_img == (234, -3564), str(w2_img))
    record_check("Step2.2: w2'=(3/2, -135/4) -> (126, -4860)", w2p_img == (126, -4860), str(w2p_img))

    # Scaled model (X, Y) = (9X', 27Y') with u = 3: a_i' = a_i / 3^i
    scaled_ew = (
        sp.Rational(18, 3),
        sp.Rational(-531, 9),
        sp.Rational(5940, 27),
        sp.Rational(24300, 81),
        sp.Rational(-12903300, 729),
    )
    record_check(
        "Step2.2: scaled E_W [6, -59, 220, 300, -17700]",
        scaled_ew == (6, -59, 220, 300, -17700),
        str(scaled_ew),
    )
    ew_inv = compute_weierstrass_invariants(*[sp.Integer(c) for c in ew_coeffs])
    delta_ew = int(ew_inv["Delta"])
    exp_abs_delta = 2**15 * 3**12 * 5**3 * 13**2
    record_check(
        "Step2.2: |Delta(E_W)| = 2^15 * 3^12 * 5^3 * 13^2",
        abs(delta_ew) == exp_abs_delta,
        f"sign={-1 if delta_ew < 0 else 1}, factors={sp.factorint(abs(delta_ew))}",
    )

    cnt_ew_7 = count_ec_points_mod_p(ew_coeffs, 7)
    record_check("Step2.2: #E_W(F_7) = 8", cnt_ew_7 == 8, str(cnt_ew_7))

    q_s_desc = [1, 0, -36, 0, 81, 0, -2916, 0, 6561]
    q_s_deriv = compute_poly_deriv_desc(q_s_desc)
    f2_12_139 = int(F2_s.subs(s, 12)) % 139
    leg_3_139 = pow(3, (139 - 1) // 2, 139)
    record_check(
        "Step2.2: p=139 Q(12)=0, Q'(12)=72, F2(12)=3, (3/139)=-1",
        is_prime_deterministic(139)
        and compute_poly_val_mod(q_s_desc, 12, 139) == 0
        and compute_poly_val_mod(q_s_deriv, 12, 139) == 72
        and f2_12_139 == 3
        and leg_3_139 == 138,
        f"Q(12)={compute_poly_val_mod(q_s_desc, 12, 139)}, Q'(12)={compute_poly_val_mod(q_s_deriv, 12, 139)}, F2(12)={f2_12_139}, leg={leg_3_139}",
    )
    f2_5_109 = int(F2_s.subs(s, 5)) % 109
    record_check(
        "Step2.2: p=109 Q(5)=0, Q'(5)=35, F2(5)=81=9^2",
        compute_poly_val_mod(q_s_desc, 5, 109) == 0
        and compute_poly_val_mod(q_s_deriv, 5, 109) == 35
        and f2_5_109 == 81,
        f"Q(5)={compute_poly_val_mod(q_s_desc, 5, 109)}, Q'(5)={compute_poly_val_mod(q_s_deriv, 5, 109)}, F2(5)={f2_5_109}",
    )

    # Six closed points dividing A(s)B(s)
    record_check("Step2.2: F2(6) = -1215 = -3^5 * 5", F2_s.subs(s, 6) == -1215 and -1215 == -(3**5) * 5)
    record_check(
        "Step2.2: F2(-3/2) = 21465/16 = 3^4 * 5 * 53 / 16",
        F2_s.subs(s, sp.Rational(-3, 2)) == sp.Rational(21465, 16) and 21465 == 3**4 * 5 * 53,
    )
    res_q1 = sp.expand(sp.resultant(s**2 - 3 * s - 9, y**2 - F2_s, s))
    res_q2 = sp.expand(sp.resultant(s**2 + 3 * s - 9, y**2 - F2_s, s))
    record_check(
        "Step2.2: Res(s^2-3s-9, y^2-F2) = y^4 - 2025y^2 + 820125 irred",
        res_q1 == y**4 - 2025 * y**2 + 820125 and sp.Poly(res_q1, y, domain="QQ").is_irreducible,
        str(res_q1),
    )
    record_check(
        "Step2.2: Res(s^2+3s-9, y^2-F2) = y^4 - 3645y^2 + 2919645 irred",
        res_q2 == y**4 - 3645 * y**2 + 2919645 and sp.Poly(res_q2, y, domain="QQ").is_irreducible,
        str(res_q2),
    )
    record_check("Step2.2: F2(-6) = 2025 = 45^2", F2_s.subs(s, -6) == 2025 == 45**2)
    record_check(
        "Step2.2: F2(3/2) = 18225/16 = (135/4)^2",
        F2_s.subs(s, sp.Rational(3, 2)) == sp.Rational(18225, 16) == sp.Rational(135, 4) ** 2,
    )

    ew_coeffs_sp = tuple(sp.Integer(c) for c in ew_coeffs)
    d1 = (sp.Integer(531), sp.Integer(-15498))
    d2 = add_ec_points(w2_img, negate_ec_point(w2p_img, ew_coeffs_sp), ew_coeffs_sp)
    record_check("Step2.2: D1 on E_W", ew_eq.subs({X: d1[0], Y: d1[1]}) == 0)
    record_check("Step2.2: D2 = w2 - w2' = (139, -5068)", d2 == (139, -5068), str(d2))
    record_check("Step2.2: D2 on E_W", ew_eq.subs({X: d2[0], Y: d2[1]}) == 0)

    d1_int = (531, -15498)
    d2_int = (139, -5068)
    cnt_41 = count_ec_points_mod_p(ew_coeffs, 41)
    m8_d1 = multiply_ec_point(8, d1_int, ew_coeffs, 41)
    m8_d2 = multiply_ec_point(8, d2_int, ew_coeffs, 41)
    m40_d2 = multiply_ec_point(5, m8_d2, ew_coeffs, 41)
    record_check("Step2.2: #E_W(F_41) = 40", cnt_41 == 40, str(cnt_41))
    record_check("Step2.2: 8*D1 = O mod 41", m8_d1 is None, str(m8_d1))
    record_check("Step2.2: 8*D2 = (3, 14) mod 41 (order 5)", m8_d2 == (3, 14) and m40_d2 is None, str(m8_d2))

    cnt_137 = count_ec_points_mod_p(ew_coeffs, 137)
    m24_d1 = multiply_ec_point(24, d1_int, ew_coeffs, 137)
    m120_d1 = multiply_ec_point(5, m24_d1, ew_coeffs, 137)
    record_check("Step2.2: #E_W(F_137) = 120", cnt_137 == 120, str(cnt_137))
    record_check("Step2.2: 24*D1 = (107, 74) mod 137 (order 5)", m24_d1 == (107, 74) and m120_d1 is None, str(m24_d1))

    # Remark 2.3: cyclotomic identity for q(alpha) and witness primes
    alpha_plus = (11 + 5 * sp.sqrt(5)) / 2
    alpha_minus = (11 - 5 * sp.sqrt(5)) / 2
    q_thm1 = -(1573 * t + 36) * (3 * t - 1)
    rhs_cyc = (-10 - 2 * sp.sqrt(5)) * ((385 + 181 * sp.sqrt(5)) / 4) ** 2
    diff_plus = sp.expand(q_thm1.subs(t, alpha_plus) - rhs_cyc)
    diff_minus = sp.expand(q_thm1.subs(t, alpha_minus) - rhs_cyc)
    record_check(
        "Rem2.3: q(alpha) = (-10-2*sqrt(5))*((385+181*sqrt(5))/4)^2",
        diff_plus == 0,
        f"diff_plus={diff_plus}, diff_minus={diff_minus}",
    )
    # Check non-cyclotomic witness p=19 for Thm 2 delta = 5(10t+1)(18t+1)
    roots_q_19 = [r for r in range(19) if (r * r - 11 * r - 1) % 19 == 0]
    delta_t2_19 = [pow((5 * (10 * r + 1) * (18 * r + 1)) % 19, 9, 19) for r in roots_q_19]
    record_check(
        "Rem2.3: Thm2 delta split root at p=19 (19==4 mod 5)",
        1 in delta_t2_19,
        f"roots={roots_q_19}, legendre={delta_t2_19}",
    )
    # Helper to verify rank of Sel^(phi-hat) constraint at prime p==1 mod 5 for quadratic twist y^2 = F(x) of t(x)
    def check_twist_rank_at_p(label: str, poly_f, t_expr, var, p: int, expected_splits: int, expected_rank: int) -> None:
        # Factor poly_f = c2*var^2 + c1*var + c0, find places above t=0, oo
        poly_obj = sp.Poly(poly_f, var, domain="QQ")
        t_num, t_den = sp.fraction(sp.together(t_expr))
        places = [fac.as_expr() for fac, _ in sp.Poly(t_num * t_den, var, domain="QQ").factor_list()[1]]
        has_inf = sp.degree(t_num, var) != sp.degree(t_den, var)
        # Find split places among linear places and oo
        split_pts = []
        for pl in places:
            if sp.degree(pl, var) == 1:
                rv = sp.solve(pl, var)[0]
                fv = sp.Rational(poly_f.subs(var, rv))
                if fv > 0 and is_int_sq(fv.p) and is_int_sq(fv.q):
                    split_pts.append((rv, sp.Rational(math.isqrt(fv.p), math.isqrt(fv.q))))
            else:
                res_pl = sp.resultant(pl, y**2 - poly_f, var)
                if not sp.Poly(res_pl, y, domain="QQ").is_irreducible:
                    split_pts.append((pl, None))
        if has_inf and poly_obj.degree() % 2 == 0:
            lc = sp.Rational(poly_obj.LC())
            if lc > 0 and is_int_sq(lc.p) and is_int_sq(lc.q):
                split_pts.append(("oo", sp.Rational(math.isqrt(lc.p), math.isqrt(lc.q))))
        assert len(split_pts) == expected_splits, f"{label}: got {len(split_pts)} splits: {split_pts}"
        # Build explicit anti-invariant functions g_i on y^2 = poly_f using a rational split point
        # For linear place r0 with sqrt y0: (y + y0)/(var - r0) if oo also split, else use norm-1 function
        z5 = find_zeta5(p)
        q_expr = sp.together(t_expr**2 - 11 * t_expr - 1)
        q_num, q_den = sp.fraction(q_expr)
        rows_mod5 = []
        # Find points (rv, yv) mod p on Q(rv)=0, yv^2 = poly_f(rv)
        pts_p = []
        for rv in range(p):
            if int(sp.Poly(q_num, var).eval(rv)) % p == 0 and int(sp.Poly(q_den, var).eval(rv)) % p != 0:
                fv_r = sp.Rational(poly_f.subs(var, rv))
                fv_mod = (fv_r.p * pow(fv_r.q, -1, p)) % p
                if fv_mod != 0 and pow(fv_mod, (p - 1) // 2, p) == 1:
                    yv = sp.sqrt_mod(fv_mod, p)
                    pts_p.append((rv, yv))
                    pts_p.append((rv, (p - yv) % p))
        # Direct parametrization via (r0, y0)
        r0, y0 = split_pts[0]
        u_par = sp.Symbol("u_par")
        if r0 == "oo":
            a_c, b_c, c_c = sp.Rational(poly_obj.nth(2)), sp.Rational(poly_obj.nth(1)), sp.Rational(poly_obj.nth(0))
            x_u = sp.together((c_c - u_par**2) / (2 * y0 * u_par - b_c))
            y_u = sp.together(y0 * x_u + u_par)
            sig_u = sp.together(-y_u - y0 * x_u)
            u_of = lambda rv, yv: (sp.Rational(yv) - y0 * rv)
        else:
            # y = y0 + u_par*(var - r0)
            eq_u = sp.cancel((poly_f - (y0 + u_par * (var - r0)) ** 2) / (var - r0))
            x_u = sp.solve(eq_u, var)[0]
            y_u = sp.together(y0 + u_par * (x_u - r0))
            sig_u = sp.together((-y_u - y0) / (x_u - r0))
            u_of = lambda rv, yv: (sp.Rational(yv) - y0) / (rv - r0)
        assert sp.simplify(y_u**2 - poly_f.subs(var, x_u)) == 0
        assert sp.simplify(x_u.subs(u_par, sig_u) - x_u) == 0
        assert sp.simplify(y_u.subs(u_par, sig_u) + y_u) == 0
        # Build anti-invariant function g_j(u) = h_j(u) / h_j(sig(u)) for each split place
        g_funcs = []
        for rj, yj in split_pts:
            if rj == "oo":
                # Pick one pole of x_u (linear)
                _, xd = sp.fraction(sp.together(x_u))
                facs = [f.as_expr() for f, _ in sp.Poly(xd, u_par, domain="QQ").factor_list()[1]]
                hj = facs[0]
            else:
                hj_num, _ = sp.fraction(sp.together(x_u - rj))
                facs = [f.as_expr() for f, _ in sp.Poly(hj_num, u_par, domain="QQ").factor_list()[1]]
                hj = facs[0]
            gj = sp.cancel(hj / hj.subs(u_par, sig_u))
            g_funcs.append(gj)
        for rv, yv in pts_p:
            if r0 != "oo" and (rv - r0) % p == 0:
                continue
            uv_r = u_of(rv, yv)
            if uv_r.q % p == 0:
                continue
            uv_m = (uv_r.p * pow(uv_r.q, -1, p)) % p
            row = []
            ok_pt = True
            for gj in g_funcs:
                gn, gd = sp.fraction(sp.together(gj))
                gn_v = sp.Rational(gn.subs(u_par, uv_m))
                gd_v = sp.Rational(gd.subs(u_par, uv_m))
                if gn_v.p % p == 0 or gd_v.p % p == 0:
                    ok_pt = False
                    break
                val = (gn_v.p * gd_v.q * pow((gn_v.q * gd_v.p) % p, -1, p)) % p
                row.append(compute_dlog_mod5(val, p, z5))
            if ok_pt:
                rows_mod5.append(row)
        rk = compute_mat_rank_mod5(rows_mod5)
        detail = f"got rk={rk} from {len(rows_mod5)} pts"
        if rk != expected_rank:
            detail += f", split_pts={split_pts}, g_funcs={g_funcs}, pts_p={pts_p}, rows={rows_mod5}"
        record_check(
            f"Rem2.3: {label} (splits={expected_splits}, p={p}, rk={expected_rank})",
            rk == expected_rank,
            detail,
        )

    check_twist_rank_at_p("Thm2 c(t)", 5 * (8 * t + 1) * (10 * t + 1), t, t, 31, 1, 1)
    check_twist_rank_at_p("Thm2 p(t)", (8 * t + 1) * (18 * t + 1), t, t, 11, 2, 1)
    check_twist_rank_at_p("Thm2 h(u)", 2 * (3 * u + 5), (5 - 9 * u**2) / (90 * (u**2 - 1)), u, 41, 2, 1)
    check_twist_rank_at_p("Thm1 delta(t)", (3 * t - 1) * (3 * t - 4), t, t, 11, 2, 1)
    check_twist_rank_at_p("Thm1 q*delta(t)", -(1573 * t + 36) * (3 * t - 4), t, t, 11, 1, 1)
    check_twist_rank_at_p("Thm1 h(u)", u * (41 * u - 80), (u**2 - 4) / (3 * (u**2 - 1)), u, 151, 3, 2)
    check_twist_rank_at_p("Thm1 q(t)", -(1573 * t + 36) * (3 * t - 1), t, t, 11, 1, 1)
    # Extra diagnostic for Thm1 h(u) at primes p == 1 mod 5 up to 600 (individual and cumulative F_5 rank)
    u_p = sp.Symbol("u_p")
    h1_u = u * (41 * u - 80)
    t_u1 = (u**2 - 4) / (3 * (u**2 - 1))
    eq_h1 = sp.cancel((h1_u - (2 + u_p * (u - 2)) ** 2) / (u - 2))
    xu1 = sp.together(sp.solve(eq_h1, u)[0])
    yu1 = sp.together(2 + u_p * (xu1 - 2))
    sigu1 = sp.together((-yu1 - 2) / (xu1 - 2))
    g_h1 = []
    for rj in (2, -1, -2):
        hn, _ = sp.fraction(sp.together(xu1 - rj))
        hj = sp.Poly(hn, u_p, domain="QQ").factor_list()[1][0][0].as_expr()
        gj = sp.cancel(hj / hj.subs(u_p, sigu1))
        assert sp.cancel(gj * gj.subs(u_p, sigu1) - 1) == 0
        g_h1.append(gj)
    qn1, qd1 = sp.fraction(sp.together(t_u1**2 - 11 * t_u1 - 1))
    qn1_p = sp.Poly(qn1, u, domain="ZZ")
    qd1_p = sp.Poly(qd1, u, domain="ZZ")
    cum_rows_h1 = []
    indiv_rk2 = []
    first_cum_rk2 = None
    for p_diag in range(11, 600, 10):
        if not is_prime_deterministic(p_diag):
            continue
        z5 = find_zeta5(p_diag)
        p_rows = []
        for uv in range(p_diag):
            if uv == 2 or int(qn1_p.eval(uv)) % p_diag != 0 or int(qd1_p.eval(uv)) % p_diag == 0:
                continue
            hv = (uv * (41 * uv - 80)) % p_diag
            if hv != 0 and pow(hv, (p_diag - 1) // 2, p_diag) == 1:
                yv = sp.sqrt_mod(hv, p_diag)
                uvm = ((yv - 2) * pow(uv - 2, -1, p_diag)) % p_diag
                row = []
                ok_pt = True
                for gj in g_h1:
                    gn, gd = sp.fraction(sp.together(gj))
                    gnv = sp.Rational(gn.subs(u_p, uvm))
                    gdv = sp.Rational(gd.subs(u_p, uvm))
                    if gnv.p % p_diag == 0 or gdv.p % p_diag == 0:
                        ok_pt = False
                        break
                    val = (gnv.p * gdv.q * pow((gnv.q * gdv.p) % p_diag, -1, p_diag)) % p_diag
                    row.append(compute_dlog_mod5(val, p_diag, z5))
                if ok_pt:
                    p_rows.append(row)
        if p_rows:
            rk_p = compute_mat_rank_mod5(p_rows)
            cum_rows_h1.extend(p_rows)
            rk_cum = compute_mat_rank_mod5(cum_rows_h1)
            if p_diag <= 200:
                print(f"       diag Thm1 h(u) p={p_diag}: p_rows={p_rows}, indiv_rk={rk_p}, cum_rk={rk_cum}")
            if rk_p >= 2:
                indiv_rk2.append((p_diag, rk_p))
            if first_cum_rk2 is None and rk_cum >= 2:
                first_cum_rk2 = (p_diag, rk_cum)
    print(f"       diag Thm1 h(u) first_cum_rk2={first_cum_rk2}, indiv_rk2_below_600={indiv_rk2}")
    # Also verify non-cyclotomic Sel^(phi)=0 (some p == 4 mod 5 embeds residue field) for other 6 Remark 2.3 twists
    rem_twists = [
        ("Thm2 c(t)", 5 * (8 * t + 1) * (10 * t + 1), t, t),
        ("Thm2 p(t)", (8 * t + 1) * (18 * t + 1), t, t),
        ("Thm2 h(u)", 2 * (3 * u + 5), (5 - 9 * u**2) / (90 * (u**2 - 1)), u),
        ("Thm1 delta(t)", (3 * t - 1) * (3 * t - 4), t, t),
        ("Thm1 q*delta(t)", -(1573 * t + 36) * (3 * t - 4), t, t),
        ("Thm1 h(u)", u * (41 * u - 80), (u**2 - 4) / (3 * (u**2 - 1)), u),
    ]
    for lbl, pf, te, vr in rem_twists:
        qn, qd = sp.fraction(sp.together(te**2 - 11 * te - 1))
        qn_p = sp.Poly(qn, vr, domain="ZZ")
        qd_p = sp.Poly(qd, vr, domain="ZZ")
        is_q_irr = sp.Poly(qn, vr, domain="QQ").is_irreducible
        res_f = sp.resultant(qn, y**2 - pf, vr)
        is_w_unique = sp.Poly(res_f, y, domain="QQ").is_irreducible
        wit_p4 = None
        for p4 in range(19, 400, 10):
            if not is_prime_deterministic(p4):
                continue
            for rv in range(p4):
                if int(qn_p.eval(rv)) % p4 == 0 and int(qd_p.eval(rv)) % p4 != 0:
                    if int(sp.Poly(sp.diff(qn, vr), vr, domain="ZZ").eval(rv)) % p4 == 0:
                        continue
                    fval = int(sp.Poly(pf, vr, domain="ZZ").eval(rv)) % p4
                    if fval != 0 and pow(fval, (p4 - 1) // 2, p4) == 1:
                        wit_p4 = (p4, rv)
                        break
            if wit_p4:
                break
        record_check(
            f"Rem2.3 Sel^(phi)=0 witness for {lbl}",
            is_q_irr and is_w_unique and wit_p4 is not None,
            f"q_irr={is_q_irr}, w_unique={is_w_unique}, p4_wit={wit_p4}",
        )


def verify_section_3() -> None:
    """Verify Theorems 2 and 3 (Schinzel Classes R5 and R4) and Corollary 3.1."""
    print("\n=== SECTION 3: SCHINZEL CLASSES R5, R4, AND COROLLARY 3.1 ===")
    k = sp.Symbol("k")
    u_k = (3 * k**4 + 16 * k**3 - 18 * k**2 - 16 * k + 3) / (3 * (k**2 + 1) ** 2)
    t_k = sp.together((5 - 9 * u_k**2) / (90 * (u_k**2 - 1)))

    f_polys = [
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
    f10_coeffs_desc = [
        1, 2688, 9480, 6720, -73780, -173376, 361592, 295680,
        -594330, -295680, 361592, 173376, -73780, -6720, 9480, -2688, 1,
    ]
    f10_printed = sp.Poly(f10_coeffs_desc, k, domain="ZZ").as_expr()
    A_k = sp.expand(-f_polys[7] * f_polys[8])
    B_k = sp.expand(40 * math.prod(f_polys[:7]))
    Q_k = sp.expand(A_k**2 - 11 * A_k * B_k - B_k**2)

    record_check("Sec3: t(k) = A(k)/B(k)", sp.simplify(t_k - A_k / B_k) == 0)
    # Compare with arXiv:2611.28977v2 lines 130-132
    dp_num = -(k**8 + 24 * k**7 + 32 * k**6 - 168 * k**5 - 50 * k**4 + 168 * k**3 + 32 * k**2 - 24 * k + 1)
    dp_den = 40 * k * (6 * k**6 + 7 * k**5 - 42 * k**4 - 14 * k**3 + 42 * k**2 + 7 * k - 6)
    record_check("Sec3: A(k), B(k) match arXiv:2611.28977v2", A_k == sp.expand(dp_num) and B_k == sp.expand(dp_den))
    record_check("Sec3: A^2 - 11AB - B^2 = f_10 (17 coeffs)", Q_k == f10_printed)

    all_f = f_polys + [f10_printed]
    all_irr = all(sp.Poly(f, k, domain="ZZ").is_irreducible for f in all_f)
    all_pos_lc = all(sp.Poly(f, k, domain="ZZ").LC() in (1, 2, 3) for f in all_f)
    tot_deg = sum(sp.Poly(f, k, domain="ZZ").degree() for f in all_f)
    max_root_lt5 = True
    max_root_val = -1e9
    for idx, f in enumerate(all_f, 1):
        for rt in sp.Poly(f, k, domain="QQ").real_roots():
            val = float(rt.evalf(30))
            max_root_val = max(max_root_val, val)
            if not (rt < 5):
                max_root_lt5 = False
    record_check("Sec3: all 10 f_i irreducible in Z[k]", all_irr)
    record_check("Sec3: all leading coeffs in {1,2,3}", all_pos_lc)
    record_check("Sec3: total degree = 31", tot_deg == 31, str(tot_deg))
    record_check("Sec3: all real roots < 5", max_root_lt5, f"max_real_root={max_root_val:.6f}")

    res_nonzero = 0
    large_res_primes: dict[tuple[int, int], list[int]] = {}
    for i in range(10):
        for j in range(i + 1, 10):
            rij = int(sp.resultant(all_f[i], all_f[j], k))
            if rij != 0:
                res_nonzero += 1
            pf = [p for p in sp.factorint(abs(rij)) if p >= 13]
            if pf:
                large_res_primes[(i + 1, j + 1)] = pf
    record_check("Sec3: all 45 pairwise resultants nonzero", res_nonzero == 45, str(res_nonzero))
    print(f"       Note (Cor 3.1 check): pairs (i,j) with prime >= 13 dividing Res(f_i, f_j): {large_res_primes}")

    c_base = [4, 1, 6, 7, 3, 1, 1, 1, 1]
    kb = 678
    record_check("Sec3: 40*prod(c_1..c_7) = 20160 = 2^6*3^2*5*7", 40 * math.prod(c_base[:7]) == 20160 == 2**6 * 3**2 * 5 * 7)
    record_check(
        "Sec3: kb=678 == 3 mod 5, 7 mod 11, 5 nmid f_i(kb)",
        kb % 5 == 3 and kb % 11 == 7 and (2 * 7) % 11 == 3 and all(int(f.subs(k, kb)) % 5 != 0 for f in all_f),
    )

    f_desc = [[int(c) for c in sp.Poly(f, k, domain="ZZ").all_coeffs()] for f in all_f]
    f10_deriv_desc = compute_poly_deriv_desc(f10_coeffs_desc)

    qr_pairs = [
        (151, 16), (211, 44), (251, 42), (461, 18),
        (761, 143), (1031, 21), (1061, 11), (1171, 205),
    ]
    r_tildes = []
    qr_ok = True
    for qj, rj in qr_pairs:
        ok_j = (
            is_prime_deterministic(qj)
            and qj % 5 == 1
            and compute_poly_val_mod(f10_coeffs_desc, rj, qj) == 0
            and compute_poly_val_mod(f10_deriv_desc, rj, qj) != 0
            and all(compute_poly_val_mod(f_desc[i], rj, qj) != 0 for i in range(9))
        )
        qr_ok = qr_ok and ok_j
        rtj = rj if compute_poly_val_mod(f10_coeffs_desc, rj, qj * qj) != 0 else rj + qj
        assert compute_poly_val_mod(f10_coeffs_desc, rtj, qj * qj) != 0
        r_tildes.append((qj, rtj))
    record_check("Sec3: 8 primes (q_j, r_j) valid simple roots of f_10", qr_ok)

    # Class R5
    c10_r5 = math.prod(q for q, _ in qr_pairs)
    c10_r5_printed = 3593764799349158531291
    M_r5 = 8 * 9 * 5 * 49 * 11 * c10_r5**2
    M_r5_printed = 2506054819827294593666182373545549567397621181240
    k0_r5_printed = 148176840954374576050544627145795774541182355518
    record_check("Class R5: c_10 matches printed", c10_r5 == c10_r5_printed, f"got={c10_r5}")
    record_check("Class R5: M matches printed", M_r5 == M_r5_printed, f"got={M_r5}")
    crt_r5_ok = (
        0 <= k0_r5_printed < M_r5
        and k0_r5_printed % (8 * 9 * 5 * 49) == 678
        and k0_r5_printed % 11 == 7
        and all(k0_r5_printed % (qj * qj) == rtj for qj, rtj in r_tildes)
    )
    record_check("Class R5: k_0 satisfies all CRT congruences", crt_r5_ok)

    c_r5 = c_base + [c10_r5]
    prime_powers_r5 = [(2, 3), (3, 2), (5, 1), (7, 2), (11, 1)] + [(q, 2) for q, _ in qr_pairs]
    val_r5_ok = True
    for p, ep in prime_powers_r5:
        mod_p = p ** (ep + 1)
        for i in range(10):
            vc = compute_vp(c_r5[i], p)
            rem = compute_poly_val_mod(f_desc[i], k0_r5_printed % mod_p, mod_p)
            vf = ep + 1 if rem == 0 else compute_vp(rem, p)
            if not (vf == vc and vc < ep):
                val_r5_ok = False
                print(f"       R5 val fail: p={p}, i={i+1}, vf={vf}, vc={vc}, ep={ep}")
    record_check("Class R5: v_p(f_i(k_0)) = v_p(c_i) < e_p for all p|M, i=1..10", val_r5_ok)

    wit_r5 = [(13, 1), (17, 2), (19, 0), (23, 2), (29, 1), (31, 0)]
    wit_r5_ok = True
    for p, nw in wit_r5:
        kv = (k0_r5_printed + M_r5_printed * nw) % p
        if any(compute_poly_val_mod(f_desc[i], kv, p) == 0 for i in range(10)):
            wit_r5_ok = False
            print(f"       R5 witness fail: p={p}, n={nw}")
    record_check("Class R5: Bunyakovsky witnesses p=13..31", wit_r5_ok)

    # Class R4
    q0, r0 = 109, 4
    q0_ok = (
        is_prime_deterministic(q0)
        and q0 % 5 == 4
        and compute_poly_val_mod(f10_coeffs_desc, r0, q0) == 0
        and compute_poly_val_mod(f10_deriv_desc, r0, q0) != 0
        and all(compute_poly_val_mod(f_desc[i], r0, q0) != 0 for i in range(9))
    )
    rt0 = r0 if compute_poly_val_mod(f10_coeffs_desc, r0, q0 * q0) != 0 else r0 + q0
    record_check("Class R4: (109, 4) valid simple root of f_10", q0_ok, f"r0_tilde={rt0}")
    c10_r4 = 109 * c10_r5
    c10_r4_printed = 391720363129058279910719
    M_r4 = 109**2 * M_r5
    M_r4_printed = 29774437314368087067347912780094674410251137254312440
    k0_r4_printed = 2365863926757920470996926705254144587397895577446078
    record_check("Class R4: c_10' matches printed", c10_r4 == c10_r4_printed, f"got={c10_r4}")
    record_check("Class R4: M' matches printed", M_r4 == M_r4_printed, f"got={M_r4}")
    crt_r4_ok = (
        0 <= k0_r4_printed < M_r4
        and k0_r4_printed % M_r5 == k0_r5_printed
        and k0_r4_printed % (109 * 109) == rt0
    )
    record_check("Class R4: k_0' satisfies all CRT congruences", crt_r4_ok)

    c_r4 = c_base + [c10_r4]
    prime_powers_r4 = prime_powers_r5 + [(109, 2)]
    val_r4_ok = True
    for p, ep in prime_powers_r4:
        mod_p = p ** (ep + 1)
        for i in range(10):
            vc = compute_vp(c_r4[i], p)
            rem = compute_poly_val_mod(f_desc[i], k0_r4_printed % mod_p, mod_p)
            vf = ep + 1 if rem == 0 else compute_vp(rem, p)
            if not (vf == vc and vc < ep):
                val_r4_ok = False
                print(f"       R4 val fail: p={p}, i={i+1}, vf={vf}, vc={vc}, ep={ep}")
    record_check("Class R4: v_p(f_i(k_0')) = v_p(c_i') < e_p' for all p|M', i=1..10", val_r4_ok)

    wit_r4 = [(13, 2), (17, 0), (19, 1), (23, 1), (29, 0), (31, 2)]
    wit_r4_ok = True
    for p, nw in wit_r4:
        kv = (k0_r4_printed + M_r4_printed * nw) % p
        if any(compute_poly_val_mod(f_desc[i], kv, p) == 0 for i in range(10)):
            wit_r4_ok = False
            print(f"       R4 witness fail: p={p}, n={nw}")
    record_check("Class R4: Bunyakovsky witnesses p=13..31", wit_r4_ok)

    # Torsion at 11
    a_7_11 = (-compute_poly_val_mod(f_desc[7], 7, 11) * compute_poly_val_mod(f_desc[8], 7, 11)) % 11
    b_7_11 = (40 * math.prod(compute_poly_val_mod(f_desc[i], 7, 11) for i in range(7))) % 11
    t_7_11 = (a_7_11 * pow(b_7_11, -1, 11)) % 11
    cnt_e4_11 = count_ec_points_mod_p((1 - 4, -4, -4, 0, 0), 11)
    record_check(
        "Sec3: k=7 mod 11 => t=4 mod 11, good red, #E_4(F_11)=15",
        t_7_11 == 4 and (4**5 * (16 - 44 - 1)) % 11 != 0 and cnt_e4_11 == 15,
        f"t={t_7_11}, #E={cnt_e4_11}",
    )

    # Mod 5 residue of f_10(3), c10_r5, c10_r4
    record_check(
        "Sec3: f_10(3)==1, c10==1, c10'==4 (mod 5)",
        compute_poly_val_mod(f10_coeffs_desc, 3, 5) == 1 and c10_r5 % 5 == 1 and c10_r4 % 5 == 4,
    )

    # 8x13 fixed matrix M_fix and 8x8 minor
    z5_printed = [59, 107, 219, 88, 67, 264, 381, 70]
    z5_ok = all(z != 1 and pow(z, 5, q) == 1 for (q, _), z in zip(qr_pairs, z5_printed))
    record_check("Sec3: printed z_5 are primitive 5th roots mod q_j", z5_ok)
    m_fix = []
    for (qj, rj), zj in zip(qr_pairs, z5_printed):
        cols = [5, 2, 3, 7]
        for i in range(9):
            fi_val = compute_poly_val_mod(f_desc[i], rj, qj)
            cols.append((fi_val * pow(c_base[i], -1, qj)) % qj)
        m_fix.append([compute_dlog_mod5(val, qj, zj) for val in cols])
    sub_idx = [0, 1, 2, 3, 4, 5, 6, 8]
    sub_mat = [[row[c] for c in sub_idx] for row in m_fix]
    det_sub_mod5 = compute_mat_det_exact(sub_mat) % 5
    record_check("Sec3: 8x8 minor det == 3 (mod 5)", det_sub_mod5 == 3, f"det mod 5 = {det_sub_mod5}")
    record_check("Sec3: rank(M_fix) = 8 over F_5", compute_mat_rank_mod5(m_fix) == 8)

    # Deep cross-check: t(r_j) exponent vector (1, -6, -2, -1, -1,-1,-1,-1,-1,-1,-1, 1, 1) mod 5 is in ker(M_fix)
    t_vec = [-1, -6, -2, -1, -1, -1, -1, -1, -1, -1, -1, 1, 1]
    t_in_ker = all(sum(row[c] * t_vec[c] for c in range(13)) % 5 == 0 for row in m_fix)
    record_check("Sec3 cross-check: [t(r_j)] in ker(M_fix)", t_in_ker)

    # Corollary 3.1 admissibility
    M_cor = 8 * 9 * 5 * 49 * 11
    record_check("Cor3.1: 194040 = 8*9*5*49*11", M_cor == 194040)
    c_cor = c_base + [1]
    cor_val_ok = True
    for p, ep in [(2, 3), (3, 2), (5, 1), (7, 2), (11, 1)]:
        mod_p = p ** (ep + 1)
        for i in range(10):
            vc = compute_vp(c_cor[i], p)
            rem = compute_poly_val_mod(f_desc[i], kb % mod_p, mod_p)
            vf = ep + 1 if rem == 0 else compute_vp(rem, p)
            if not (vf == vc and vc < ep):
                cor_val_ok = False
    cor_wit_ok = all(
        any(
            all(compute_poly_val_mod(f_desc[i], (kb + M_cor * n) % p, p) != 0 for i in range(10))
            for n in range(p)
        )
        for p in (13, 17, 19, 23, 29, 31)
    )
    record_check("Cor3.1: h_i(n) admissible", cor_val_ok and cor_wit_ok)


def analyze_fiber_lemma12(t_frac: Fraction) -> dict:
    """Compute exact Lemma 1.2 data for t = A/B with 5 | AB."""
    A = t_frac.numerator
    B = t_frac.denominator
    assert math.gcd(A, B) == 1 and (A * B) % 5 == 0
    Q = A * A - 11 * A * B - B * B
    fac_a = sp.factorint(abs(A))
    fac_b = sp.factorint(abs(B))
    fac_q = sp.factorint(abs(Q))
    # Verify primality of every returned factor deterministically if < 10^14, else sympy.isprime
    for d in (fac_a, fac_b, fac_q):
        for p in d:
            if p < 10**13:
                assert is_prime_deterministic(p), f"Composite factor {p}"
            else:
                assert sp.isprime(p), f"Composite factor {p}"
    s1 = sorted((set(fac_a) | set(fac_b)) - {5})
    s21 = sorted(q for q in fac_q if q % 5 == 1)
    s24 = sorted(q for q in fac_q if q % 5 == 4)
    assert all(q % 5 in (1, 4) for q in fac_q)
    cols = [5] + s1
    mat = []
    for q in s21:
        z5 = find_zeta5(q)
        mat.append([compute_dlog_mod5(ell, q, z5) for ell in cols])
    rk = compute_mat_rank_mod5(mat)
    dim_phi = len(s21) - rk
    dim_phi_hat = 1 + len(s1) - rk
    root_num = (-1) ** (len(s1) + len(s21))
    return {
        "A": A,
        "B": B,
        "Q": Q,
        "S1": s1,
        "S21": s21,
        "S24": s24,
        "rank_M": rk,
        "dim_phi": dim_phi,
        "dim_phi_hat": dim_phi_hat,
        "upper": dim_phi + dim_phi_hat - 1,
        "w": root_num,
    }


def eval_thm2_t(k_frac: Fraction) -> Fraction:
    """Evaluate Dujella-Peral Theorem 2 parameter t(k) as an exact reduced Fraction."""
    u = (3 * k_frac**4 + 16 * k_frac**3 - 18 * k_frac**2 - 16 * k_frac + 3) / (3 * (k_frac**2 + 1) ** 2)
    return (5 - 9 * u**2) / (90 * (u**2 - 1))


def verify_section_4() -> None:
    """Verify Theorem 4 (k = -2) and the extra fibers (k = 3/2, -8, 4, 5, 9, -23, -19/8)."""
    print("\n=== SECTION 4: THEOREM 4 (k=-2) AND EXTRA FIBERS ===")
    t0 = eval_thm2_t(Fraction(-2, 1))
    record_check("Thm4: t(-2) = -2641/20160", t0 == Fraction(-2641, 20160), str(t0))
    record_check("Thm4: 1 - t_0 = 22801/20160", 1 - t0 == Fraction(22801, 20160))

    A0, B0 = -2641, 20160
    Q0 = A0**2 - 11 * A0 * B0 - B0**2
    record_check(
        "Thm4: A0=-19*139 (primes)",
        A0 == -19 * 139 and is_prime_deterministic(19) and is_prime_deterministic(139),
    )
    record_check("Thm4: B0=2^6*3^2*5*7, gcd(A0,B0)=1", B0 == 2**6 * 3**2 * 5 * 7 and math.gcd(A0, B0) == 1)
    record_check(
        "Thm4: Q0=186217441=829*224629 (primes ==4 mod 5)",
        Q0 == 186217441
        and Q0 == 829 * 224629
        and is_prime_deterministic(829)
        and is_prime_deterministic(224629)
        and 829 % 5 == 4
        and 224629 % 5 == 4,
        str(Q0),
    )

    for p, exp_cnt in ((11, 15), (13, 20)):
        t_mod = (A0 * pow(B0, -1, p)) % p
        disc_mod = (pow(t_mod, 5, p) * (t_mod * t_mod - 11 * t_mod - 1)) % p
        cnt = count_ec_points_mod_p((1 - t_mod, -t_mod, -t_mod, 0, 0), p)
        record_check(f"Thm4: #E_{{t_0}}(F_{p}) = {exp_cnt} (good red)", disc_mod != 0 and cnt == exp_cnt, f"cnt={cnt}")

    basis = [5, 2, 3, 7, 19, 139]
    points_spec = [
        ("4P", Fraction(0, 1), Fraction(-2641, 20160), (4, 4, 3, 4, 1, 1), -1),
        ("Q1", Fraction(-9, 256), Fraction(59, 46080), (4, 2, 3, 1, 0, 0), -1),
        ("Q2", Fraction(2780, 441), Fraction(22702175, 1778112), (1, 4, 4, 0, 0, 3), 1),
        ("Q3", Fraction(-19, 196), Fraction(209, 20580), (4, 0, 0, 0, 1, 0), -1),
        ("Q4", Fraction(184063, 11025), Fraction(20453961, 343000), (0, 0, 1, 0, 0, 0), 319),
        ("Q5", Fraction(-121, 15625), Fraction(2833, 46875000), (0, 0, 0, 1, 0, 0), -1),
    ]
    mat_6x6 = []
    for name, xp, yp, exp_vec, exp_cof in points_spec:
        on_curve = eval_ec_tate_residual((xp, yp), t0) == 0
        not_bad = (xp, yp) not in ((0, 0), (t0, t0 * t0), (t0, 0))
        val = (yp * yp * (yp - t0 * xp)) / ((xp - t0) ** 2)
        assert val != 0
        sgn = -1 if val < 0 else 1
        fn = sp.factorint(abs(val.numerator))
        fd = sp.factorint(abs(val.denominator))
        exps = {}
        for pr, e in fn.items():
            exps[pr] = exps.get(pr, 0) + e
        for pr, e in fd.items():
            exps[pr] = exps.get(pr, 0) - e
        vec = tuple(exps.get(pr, 0) % 5 for pr in basis)
        # Compute full rational 5th root of val / prod(pr^(vec[i]))
        rem_frac = Fraction(sgn, 1)
        outside_ok = True
        full_cof_num = 1
        full_cof_den = 1
        for pr, e in exps.items():
            rem_e = e - (e % 5) if pr in basis else e
            if rem_e % 5 != 0:
                outside_ok = False
            else:
                q_e = rem_e // 5
                if q_e > 0:
                    full_cof_num *= pr**q_e
                elif q_e < 0:
                    full_cof_den *= pr ** (-q_e)
        full_cof = Fraction(sgn * full_cof_num, full_cof_den)
        # Prime-to-basis 5th root
        out_num, out_den = 1, 1
        for pr, e in exps.items():
            if pr not in basis and e % 5 == 0:
                q_e = e // 5
                if q_e > 0:
                    out_num *= pr**q_e
                elif q_e < 0:
                    out_den *= pr ** (-q_e)
        out_cof = Fraction(sgn * out_num, out_den)
        exact_id = (val == full_cof**5 * math.prod(Fraction(pr, 1) ** e for pr, e in zip(basis, vec)))
        record_check(
            f"Thm4: {name} on E_{{t_0}} & exp_vec={exp_vec}",
            on_curve and not_bad and outside_ok and vec == exp_vec and exact_id,
            f"vec={vec}, prime_to_S_cof={out_cof}, full_Q_cof={full_cof}",
        )
        record_check(
            f"Thm4: {name} prime-to-S cofactor = ({exp_cof})^5",
            out_cof == exp_cof,
            f"printed={exp_cof}, prime_to_S_cof={out_cof}, full_Q_cof={full_cof}, exact_exps={dict(sorted(exps.items()))}",
        )
        mat_6x6.append(list(vec))

    det_6 = compute_mat_det_exact(mat_6x6)
    record_check("Thm4: 6x6 matrix determinant = 34", det_6 == 34, str(det_6))

    # Extra fibers
    t_3_2 = eval_thm2_t(Fraction(3, 2))
    t_m8 = eval_thm2_t(Fraction(-8, 1))
    record_check("Extra: k=3/2 and k=-8 give t=-31919/604800", t_3_2 == t_m8 == Fraction(-31919, 604800), f"{t_3_2}, {t_m8}")
    d_3_2 = analyze_fiber_lemma12(t_3_2)
    record_check(
        "Extra: k=3/2 dim=(0,5), w=+1",
        (d_3_2["dim_phi"], d_3_2["dim_phi_hat"]) == (0, 5) and d_3_2["w"] == 1,
        f"S1={d_3_2['S1']}, S21={d_3_2['S21']}, dim=({d_3_2['dim_phi']},{d_3_2['dim_phi_hat']}), w={d_3_2['w']}",
    )
    # Check independence of the 4 specialized Thm 2 points + 4P at k=3/2 via delta_E
    kf = Fraction(3, 2)
    uf = (3 * kf**4 + 16 * kf**3 - 18 * kf**2 - 16 * kf + 3) / (3 * (kf**2 + 1) ** 2)
    tf = t_3_2
    P_u_fn = lambda uv: (
        19683 * uv**9 - 715149 * uv**8 - 323676 * uv**7 + 4481892 * uv**6 + 6257250 * uv**5
        - 9618750 * uv**4 - 7357500 * uv**3 + 9562500 * uv**2 - 10078125 * uv + 6171875
    )
    xs_3_2 = [
        -(8 * tf + 1) / (20 * (10 * tf + 1)),
        tf * (27 * tf + 4) / (4 * (8 * tf + 1)),
        P_u_fn(uf) / (21600 * (uf - 1) * (3 * uf - 5) ** 2 * (3 * uf + 5) * (3 * uf**2 + 4 * uf + 5) ** 2),
        P_u_fn(-uf) / (21600 * (-uf - 1) * (-3 * uf - 5) ** 2 * (-3 * uf + 5) * (3 * uf**2 - 4 * uf + 5) ** 2),
    ]
    basis_3_2 = [5] + d_3_2["S1"]
    rows_3_2 = [[compute_vp(tf.numerator, p) - compute_vp(tf.denominator, p) for p in basis_3_2]]
    for xv in xs_3_2:
        disc_y = ((1 - tf) * xv - tf) ** 2 + 4 * (xv**3 - tf * xv**2)
        sy = Fraction(math.isqrt(disc_y.numerator), math.isqrt(disc_y.denominator))
        assert sy * sy == disc_y
        yv = (sy - (1 - tf) * xv + tf) / 2
        fv = (yv * yv * (yv - tf * xv)) / ((xv - tf) ** 2)
        rows_3_2.append([compute_vp(fv.numerator, p) - compute_vp(fv.denominator, p) for p in basis_3_2])
    rk_3_2_pts = compute_mat_rank_mod5(rows_3_2)
    record_check("Extra cross-check: k=3/2 4P + 4 DP pts delta_E rank = 5", rk_3_2_pts == 5, str(rk_3_2_pts))

    t_4 = eval_thm2_t(Fraction(4, 1))
    d_4 = analyze_fiber_lemma12(t_4)
    record_check(
        "Extra: k=4 t=-416161/3326400, |S1|=6, S21={167711}, dim=(0,6), w=-1",
        t_4 == Fraction(-416161, 3326400)
        and len(d_4["S1"]) == 6
        and d_4["S21"] == [167711]
        and (d_4["dim_phi"], d_4["dim_phi_hat"]) == (0, 6)
        and d_4["w"] == -1,
        f"t={t_4}, |S1|={len(d_4['S1'])}, S21={d_4['S21']}, dim=({d_4['dim_phi']},{d_4['dim_phi_hat']}), w={d_4['w']}",
    )

    t_5 = eval_thm2_t(Fraction(5, 1))
    d_5 = analyze_fiber_lemma12(t_5)
    record_check(
        "Extra: k=5 t=-139441/1108800, |S1|=7, S21={5741, 85479941}, dim=(0,6), w=-1",
        t_5 == Fraction(-139441, 1108800)
        and len(d_5["S1"]) == 7
        and d_5["S21"] == [5741, 85479941]
        and (d_5["dim_phi"], d_5["dim_phi_hat"]) == (0, 6)
        and d_5["w"] == -1,
        f"t={t_5}, |S1|={len(d_5['S1'])}, S21={d_5['S21']}, dim=({d_5['dim_phi']},{d_5['dim_phi_hat']}), w={d_5['w']}",
    )

    t_9 = eval_thm2_t(Fraction(9, 1))
    d_9 = analyze_fiber_lemma12(t_9)
    record_check(
        "Extra: k=9 t=-10295041/74692800, |S1|=7, S21={526681, 5668693801}, dim=(0,6), w=-1",
        t_9 == Fraction(-10295041, 74692800)
        and len(d_9["S1"]) == 7
        and d_9["S21"] == [526681, 5668693801]
        and (d_9["dim_phi"], d_9["dim_phi_hat"]) == (0, 6)
        and d_9["w"] == -1,
        f"t={t_9}, |S1|={len(d_9['S1'])}, S21={d_9['S21']}, dim=({d_9['dim_phi']},{d_9['dim_phi_hat']}), w={d_9['w']}",
    )

    def check_on_cprime(kf_val: Fraction) -> bool:
        rhs = -5 * (3 * kf_val**4 + 116 * kf_val**3 - 218 * kf_val**2 - 116 * kf_val + 3)
        return rhs >= 0 and math.isqrt(rhs.numerator) ** 2 == rhs.numerator and math.isqrt(rhs.denominator) ** 2 == rhs.denominator

    t_m23 = eval_thm2_t(Fraction(-23, 1))
    d_m23 = analyze_fiber_lemma12(t_m23)
    record_check(
        "Extra: k=-23 on C', t=239761/76507200, |S1|=7, S21={211,9181,4743091}, dim=(1,6), w=+1",
        check_on_cprime(Fraction(-23, 1))
        and t_m23 == Fraction(239761, 76507200)
        and len(d_m23["S1"]) == 7
        and d_m23["S21"] == [211, 9181, 4743091]
        and (d_m23["dim_phi"], d_m23["dim_phi_hat"]) == (1, 6)
        and d_m23["w"] == 1,
        f"t={t_m23}, |S1|={len(d_m23['S1'])}, S21={d_m23['S21']}, dim=({d_m23['dim_phi']},{d_m23['dim_phi_hat']}), w={d_m23['w']}",
    )
    # Check delta_E rank of 4P + 5 DP points at k=-23
    kf = Fraction(-23, 1)
    uf = (3 * kf**4 + 16 * kf**3 - 18 * kf**2 - 16 * kf + 3) / (3 * (kf**2 + 1) ** 2)
    sf = 6 * (kf**2 + kf - 1) / (kf**2 - 4 * kf - 1)
    tf = t_m23
    p7_val = 2 * sf**7 + 21 * sf**6 - 54 * sf**5 - 1161 * sf**4 - 1701 * sf**3 + 15552 * sf**2 + 45198 * sf + 30618
    x5_m23 = -(sf**2 - 3 * sf - 9) * p7_val / (3 * (sf - 6) ** 2 * (sf + 3) ** 2 * (sf + 6) * (2 * sf + 3) ** 2 * (sf**2 + 2 * sf - 39))
    xs_m23 = [
        -(8 * tf + 1) / (20 * (10 * tf + 1)),
        tf * (27 * tf + 4) / (4 * (8 * tf + 1)),
        P_u_fn(uf) / (21600 * (uf - 1) * (3 * uf - 5) ** 2 * (3 * uf + 5) * (3 * uf**2 + 4 * uf + 5) ** 2),
        P_u_fn(-uf) / (21600 * (-uf - 1) * (-3 * uf - 5) ** 2 * (-3 * uf + 5) * (3 * uf**2 - 4 * uf + 5) ** 2),
        x5_m23,
    ]
    basis_m23 = [5] + d_m23["S1"]
    rows_m23 = [[compute_vp(tf.numerator, p) - compute_vp(tf.denominator, p) for p in basis_m23]]
    for xv in xs_m23:
        disc_y = ((1 - tf) * xv - tf) ** 2 + 4 * (xv**3 - tf * xv**2)
        sy = Fraction(math.isqrt(disc_y.numerator), math.isqrt(disc_y.denominator))
        assert sy * sy == disc_y
        yv = (sy - (1 - tf) * xv + tf) / 2
        fv = (yv * yv * (yv - tf * xv)) / ((xv - tf) ** 2)
        rows_m23.append([compute_vp(fv.numerator, p) - compute_vp(fv.denominator, p) for p in basis_m23])
    rk_m23_pts = compute_mat_rank_mod5(rows_m23)
    record_check("Extra cross-check: k=-23 4P + 5 DP pts delta_E rank = 6", rk_m23_pts == 6, str(rk_m23_pts))

    t_m19_8 = eval_thm2_t(Fraction(-19, 8))
    d_m19_8 = analyze_fiber_lemma12(t_m19_8)
    record_check(
        "Extra: k=-19/8 on C', w(-19/8) = -1",
        check_on_cprime(Fraction(-19, 8)) and d_m19_8["w"] == -1,
        f"A={d_m19_8['A']}, B={d_m19_8['B']}, |S1|={len(d_m19_8['S1'])}, |S21|={len(d_m19_8['S21'])}, w={d_m19_8['w']}, dim=({d_m19_8['dim_phi']},{d_m19_8['dim_phi_hat']})",
    )


def verify_section_5() -> None:
    """Verify Proposition 5(3) and 5(5) algebraic identities."""
    print("\n=== SECTION 5: PROPOSITION 5 IDENTITIES ===")
    A, B, C, d, g, a, b, c = sp.symbols("A B C d g a b c")
    alpha = (11 + 5 * sp.sqrt(5)) / 2
    alpha_bar = (11 - 5 * sp.sqrt(5)) / 2
    f_poly = lambda z: A * z**2 + B * z + C
    lhs = sp.expand((-alpha_bar) * f_poly(alpha) + alpha * f_poly(alpha_bar))
    rhs = 5 * sp.sqrt(5) * (A + C)
    record_check(
        "Prop5(5): (-alpha_bar)*F(alpha) + alpha*F(alpha_bar) = 5*sqrt(5)*(A+C)",
        sp.expand(lhs - rhs) == 0,
        f"lhs={lhs}",
    )
    record_check(
        "Prop5(5): signs alpha>0, -alpha_bar>0, (-5+-sqrt(5))/2 < 0",
        bool(alpha > 0 and (-alpha_bar) > 0 and (-5 - sp.sqrt(5)) / 2 < 0 and (-5 + sp.sqrt(5)) / 2 < 0),
    )
    # Check Shioda-Tate algebra
    e = 12 * d
    chi = d
    q = g
    pg = chi + q - 1
    b2 = e - 2 + 4 * g
    h11 = b2 - 2 * pg
    triv = 2 + (5 * d - a) + (5 * d - b) + (2 * d - c)
    record_check(
        "Prop5(3): h^{1,1} - triv = a + b + c + 2g - 2d - 2",
        sp.expand((h11 - triv) - (a + b + c + 2 * g - 2 * d - 2)) == 0
        and h11 == 10 * d + 2 * g
        and b2 == 12 * d + 4 * g - 2
        and pg == d + g - 1,
    )


def verify_preconditions() -> None:
    """Audit preconditions.json structurally against strategy_preconditions.txt and problem.json."""
    print("\n=== TASK B: PRECONDITIONS.JSON STRUCTURAL AUDIT ===")
    txt = (WORK_DIR / "strategy_preconditions.txt").read_text(encoding="utf-8")
    prec = json.loads((ATTACK_DIR / "preconditions.json").read_text(encoding="utf-8"))
    prob = json.loads((ATTACK_DIR / "problem.json").read_text(encoding="utf-8"))

    blocks = re.split(r"^=== ([a-z0-9-]+) ===$", txt, flags=re.MULTILINE)
    parsed: dict[str, dict] = {}
    for idx in range(1, len(blocks), 2):
        name = blocks[idx].strip()
        body = blocks[idx + 1]
        qs = []
        for m in re.finditer(r"^(\d+)\.\s+(.*?)\s+\(from:\s*([a-z0-9_.]+);\s*(required|optional)\)\s*$", body, flags=re.MULTILINE):
            qs.append({
                "question": int(m.group(1)),
                "text": m.group(2),
                "cites": m.group(3),
                "kind": m.group(4),
            })
        verdict_m = re.search(r"^Verdict[^:]*:(.*)$", body, flags=re.MULTILINE | re.DOTALL)
        parsed[name] = {"questions": qs, "verdict_text": verdict_m.group(1).strip() if verdict_m else ""}

    record_check(
        "Prec: exact strategy key set matches (15 strategies)",
        set(parsed.keys()) == set(prec.keys()) and len(prec) == 15,
        f"parsed={len(parsed)}, json={len(prec)}, diff={set(parsed)^set(prec)}",
    )

    def resolve_field(obj: dict, dotted: str) -> bool:
        cur = obj
        for part in dotted.split("."):
            if not isinstance(cur, dict) or part not in cur:
                return False
            cur = cur[part]
        return True

    for name, spec in sorted(parsed.items()):
        entry = prec[name]
        answers = entry["answers"]
        exp_qs = spec["questions"]
        q_ok = (
            len(answers) == len(exp_qs)
            and all(
                a["question"] == q["question"]
                and a["cites"] == q["cites"]
                and a["answer"] in ("yes", "no", "unknown")
                and resolve_field(prob, a["cites"])
                for a, q in zip(answers, exp_qs)
            )
        )
        req_ans = [a["answer"] for a, q in zip(answers, exp_qs) if q["kind"] == "required"]
        if all(x == "yes" for x in req_ans):
            exp_verdict = "yes"
        elif any(x == "no" for x in req_ans):
            exp_verdict = "no"
        else:
            exp_verdict = "unknown"
        v_ok = entry["verdict"] == exp_verdict
        record_check(
            f"Prec [{name}]: {len(exp_qs)} qs, cites valid, verdict={entry['verdict']}",
            q_ok and v_ok,
            f"q_ok={q_ok}, got={entry['verdict']}, exp={exp_verdict}, req={req_ans}",
        )


def compute_sha256(path: Path) -> str:
    """Return lowercase hexadecimal SHA-256 digest of file bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_digests_and_captures() -> None:
    """Check SHA-256 digests in proposal.json and verify study/novelty capture files."""
    print("\n=== TASK C: PROPOSAL DIGESTS AND LITERATURE CAPTURES ===")
    proposal = json.loads((WORK_DIR / "proposal.json").read_text(encoding="utf-8"))

    digest_targets = [
        ("studies.problem", proposal["studies"]["problem"], ATTACK_DIR / "study" / "problem.md"),
        ("studies.novelty", proposal["studies"]["novelty"], ATTACK_DIR / "novelty.md"),
    ]
    for st in proposal["studies"]["strategies"]:
        digest_targets.append((f"studies.strategy[{st['method']}]", st["digest"], ATTACK_DIR / "study" / f"{st['method']}.md"))

    for label, expected, path in digest_targets:
        exists = path.is_file()
        actual = compute_sha256(path) if exists else "MISSING"
        record_check(f"Digest {label} vs {path.name}", actual == expected, f"actual={actual[:16]}... exp={expected[:16]}...")

    # Check candidate files for anchor.digest without inspecting attack/.search
    anchor_exp = proposal["anchor"]["digest"]
    candidates = [
        ROOT_DIR / "problem.md",
        ROOT_DIR / "context.md",
        ROOT_DIR / "directions.md",
        ATTACK_DIR / "problem.json",
        ATTACK_DIR / "preconditions.json",
        WORK_DIR / "contract.json",
        WORK_DIR / "partial_results_proofs.md",
    ]
    matches = [str(p.relative_to(ROOT_DIR)) for p in candidates if p.is_file() and compute_sha256(p) == anchor_exp]
    print(f"       anchor.digest = {anchor_exp}; matches among non-.search files = {matches}")
    print(f"       problem.md sha256 = {compute_sha256(ROOT_DIR / 'problem.md')}")
    print(f"       problem.json sha256 = {compute_sha256(ATTACK_DIR / 'problem.json')}")
    # Also report what non-.search files sit in attack/
    attack_entries = sorted(p.name for p in (ROOT_DIR / "attack").iterdir() if p.name != ".search")
    print(f"       attack/ entries (excluding .search) = {attack_entries}")

    # Check literature capture files mentioned in novelty.md and study/problem.md
    capture_files = [
        "hex_elliptic.json",
        "arxiv_z5.xml",
        "arxiv_exact_rank.xml",
        "zbmath_z5.json",
        "zbmath_broad.json",
        "crossref_z5.json",
        "openalex_z5.json",
        "s2_z5.json",
        "dujella_generic.html",
        "dujella_tors.html",
        "dujella_z5.html",
    ]
    for fname in capture_files:
        p = WORK_DIR / fname
        if not p.is_file():
            print(f"       capture {fname}: MISSING")
            continue
        raw = p.read_bytes()
        info = f"{len(raw)} bytes"
        if fname.endswith(".json"):
            try:
                data = json.loads(raw.decode("utf-8"))
                if fname == "hex_elliptic.json":
                    items = data.get("works", data.get("data", data.get("items", data)))
                    info += f", len={len(items) if isinstance(items, list) else type(items).__name__}, keys={list(data.keys()) if isinstance(data, dict) else 'list'}"
                elif fname.startswith("zbmath_"):
                    res = data.get("result", data.get("results", []))
                    info += f", status={data.get('status')}, len={len(res) if isinstance(res, list) else res}"
                elif fname == "crossref_z5.json":
                    items = data.get("message", {}).get("items", [])
                    total = data.get("message", {}).get("total-results")
                    info += f", len={len(items)}, total-results={total}"
                elif fname == "openalex_z5.json":
                    items = data.get("results", [])
                    total = data.get("meta", {}).get("count")
                    info += f", len={len(items)}, meta.count={total}"
                elif fname == "s2_z5.json":
                    info += f", body={data}"
            except Exception as exc:
                info += f", json_err={exc}"
        elif fname.endswith(".xml"):
            root = ET.fromstring(raw)
            ns = {"a": "http://www.w3.org/2005/Atom", "os": "http://a9.com/-/spec/opensearch/1.1/"}
            entries = root.findall("a:entry", ns)
            tot = root.findtext("os:totalResults", default="?", namespaces=ns)
            ids = [e.findtext("a:id", default="", namespaces=ns) for e in entries]
            info += f", entries={len(entries)}, totalResults={tot}, ids={ids}"
        print(f"       capture {fname}: {info}")

    # Check .exactory/store-v2.json for cited IDs
    store_path = ROOT_DIR / ".exactory" / "store-v2.json"
    if store_path.is_file():
        store = json.loads(store_path.read_text(encoding="utf-8"))
        store_text = store_path.read_text(encoding="utf-8")
        print(f"       store-v2.json top keys: {list(store.keys())}")
        for key in (
            "search-hex-1",
            "search-hex-exact-rank",
            "search-hex-z5",
            "arxiv:2611.28977v1",
            "arxiv:2611.28977v2",
            "hexagon:2610.00198v1",
            "hexagon:2611.01209v1",
            "2611.28977v1",
            "2611.28977v2",
            "2610.00198v1",
            "2611.01209v1",
        ):
            print(f"       store-v2 contains '{key}': {key in store_text}")

    # Check v1 vs v2 text diff claim in study/problem.md line 32
    v1_txt = (WORK_DIR / "2611.28977v1.txt").read_text(encoding="utf-8").splitlines()
    v2_txt = (WORK_DIR / "2611.28977v2.txt").read_text(encoding="utf-8").splitlines()
    diffs = [(i + 1, a, b) for i, (a, b) in enumerate(zip(v1_txt, v2_txt)) if a != b]
    record_check(
        "Study: 2611.28977v1.txt vs v2.txt differ only in date line",
        len(v1_txt) == len(v2_txt) and len(diffs) == 1,
        f"len=({len(v1_txt)},{len(v2_txt)}), diffs={diffs}",
    )

    # Detailed inspection of .exactory/store-v2.json records and searches
    if store_path.is_file():
        recs = store.get("records", {})
        print(f"       store records type={type(recs).__name__}, keys={list(recs.keys()) if isinstance(recs, dict) else len(recs)}")
        if isinstance(recs, dict):
            for bucket, bval in recs.items():
                if isinstance(bval, dict):
                    print(f"         bucket {bucket}: count={len(bval)}, sample_keys={list(bval.keys())[:10]}")
                elif isinstance(bval, list):
                    print(f"         bucket {bucket}: count={len(bval)}")
    # Check max prime dividing all 45 Res(f_i, f_j)
    k_sym = sp.Symbol("k")
    all_f_cor = [
        k_sym - 2, k_sym - 1, k_sym, k_sym + 1, k_sym + 3, 2 * k_sym + 1, 3 * k_sym - 1,
        k_sym**4 + 2 * k_sym**3 - 6 * k_sym**2 - 2 * k_sym + 1,
        k_sym**4 + 22 * k_sym**3 - 6 * k_sym**2 - 22 * k_sym + 1,
        sp.Poly([1, 2688, 9480, 6720, -73780, -173376, 361592, 295680, -594330, -295680, 361592, 173376, -73780, -6720, 9480, -2688, 1], k_sym).as_expr(),
    ]
    all_res_primes = set()
    for i in range(10):
        for j in range(i + 1, 10):
            all_res_primes.update(sp.factorint(abs(int(sp.resultant(all_f_cor[i], all_f_cor[j], k_sym)))).keys())
    print(f"       All primes dividing any of the 45 Res(f_i, f_j): {sorted(all_res_primes)}")
    for fname in ("dujella_generic.html", "dujella_tors.html"):
        txt = (WORK_DIR / fname).read_text(encoding="utf-8", errors="replace")
        has_vur = "Vur" in txt or "Vuru" in txt
        has_dp = "2611.28977" in txt or "Peral" in txt
        has_erosh = "Eroshkin" in txt
        print(f"       {fname}: Vurusan={has_vur}, Peral={has_dp}, Eroshkin={has_erosh}")


def main() -> None:
    """Run all audit suites and print summary."""
    verify_section_1()
    verify_section_2()
    verify_section_3()
    verify_section_4()
    verify_section_5()
    verify_preconditions()
    verify_digests_and_captures()
    print(f"\n=== SUMMARY: {PASS_COUNT} PASSED, {FAIL_COUNT} FAILED ===")
    for item in FAILURES:
        print(f"  FAILURE: {item}")


if __name__ == "__main__":
    main()
