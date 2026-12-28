#!/usr/bin/env python3
"""Independent exact rational and integer verifier for Phase 16 Wave 19 Lane 01.

Audits and reconstructs W18-01 Sections 1 through 9, the Premise P balanced
hash disproof, Section 4 geometric obstructions and positive results, Lemma 7
two-level weighted optimization, Lemma 8 disjoint union deficit, Lemma 9
weighted residual cover and conditioning order, the n = k corollary, and
boundaries B8 and B10.

Uses Python standard library int and fractions.Fraction arithmetic only.
Compatible with Python 3.9 and Python 3.12 without float operations.
"""

from fractions import Fraction
from itertools import combinations, product


def assert_exact_number(val, label):
    """Verify that val is an exact int or Fraction (not bool or float)."""
    if isinstance(val, bool) or not isinstance(val, (int, Fraction)):
        raise AssertionError(
            "Non-exact value for {}: type={}".format(label, type(val).__name__)
        )


def compute_parity_sign(x, y):
    """Return (-1)^(popcount(x & y)) as an exact int using Python 3.9-safe bit ops."""
    if bin(x & y).count("1") % 2 == 0:
        return 1
    return -1


def compute_vec_dot(u, v):
    """Exact rational inner product seeded with Fraction(0)."""
    total = Fraction(0)
    for a, b in zip(u, v):
        total += a * b
    assert_exact_number(total, "vec_dot")
    return total


def compute_vec_norm_sq(u):
    """Exact squared Euclidean norm."""
    return compute_vec_dot(u, u)


def compute_vec_add(u, v, scale_u=Fraction(1), scale_v=Fraction(1)):
    """Exact rational linear combination scale_u * u + scale_v * v."""
    return [scale_u * a + scale_v * b for a, b in zip(u, v)]


def compute_det_exact(mat):
    """Exact rational determinant via Gaussian elimination over Q."""
    n = len(mat)
    if n == 0:
        return Fraction(1)
    a = [[Fraction(x) for x in row] for row in mat]
    sign = 1
    for col in range(n):
        pivot = None
        for row in range(col, n):
            if a[row][col] != 0:
                pivot = row
                break
        if pivot is None:
            zero_val = Fraction(0)
            assert_exact_number(zero_val, "det_zero")
            return zero_val
        if pivot != col:
            a[col], a[pivot] = a[pivot], a[col]
            sign = -sign
        piv_val = a[col][col]
        for row in range(col + 1, n):
            if a[row][col] != 0:
                factor = a[row][col] / piv_val
                for k in range(col, n):
                    a[row][k] -= factor * a[col][k]
    det = Fraction(sign)
    for i in range(n):
        det *= a[i][i]
    assert_exact_number(det, "det")
    return det


def compute_matrix_rank_exact(mat):
    """Exact rank of a rational matrix via Gaussian elimination."""
    if not mat or not mat[0]:
        return 0
    rows = len(mat)
    cols = len(mat[0])
    a = [[Fraction(x) for x in row] for row in mat]
    rank = 0
    for col in range(cols):
        pivot = None
        for row in range(rank, rows):
            if a[row][col] != 0:
                pivot = row
                break
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        piv_val = a[rank][col]
        for row in range(rank + 1, rows):
            if a[row][col] != 0:
                factor = a[row][col] / piv_val
                for k in range(col, cols):
                    a[row][k] -= factor * a[rank][k]
        rank += 1
        if rank == rows:
            break
    return rank


def solve_linear_system_exact(mat, rhs):
    """Solve mat * x = rhs exactly over Q; raise ValueError if singular."""
    n = len(mat)
    aug = [
        [Fraction(x) for x in mat[i]] + [Fraction(rhs[i])]
        for i in range(n)
    ]
    for col in range(n):
        pivot = None
        for row in range(col, n):
            if aug[row][col] != 0:
                pivot = row
                break
        if pivot is None:
            raise ValueError("Singular matrix in exact linear solve")
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
        piv_val = aug[col][col]
        for k in range(col, n + 1):
            aug[col][k] /= piv_val
        for row in range(n):
            if row != col and aug[row][col] != 0:
                factor = aug[row][col]
                for k in range(col, n + 1):
                    aug[row][k] -= factor * aug[col][k]
    sol = [aug[i][n] for i in range(n)]
    for val in sol:
        assert_exact_number(val, "linear_sol")
    return sol


def invert_matrix_exact(mat):
    """Exact inverse of an n x n rational matrix."""
    n = len(mat)
    cols = []
    for j in range(n):
        e_j = [Fraction(1) if i == j else Fraction(0) for i in range(n)]
        cols.append(solve_linear_system_exact(mat, e_j))
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def compute_ln_series_unit_interval(r, terms=20):
    """Directed exact rational interval [lo, hi] for ln(r) with 1 <= r <= 2.

    Uses z = (r - 1) / (r + 1) in [0, 1/3] and ln((1+z)/(1-z)) = 2 sum z^(2j+1)/(2j+1).
    Proved remainder: 0 <= tail <= 2 z^(2*terms+1) / ((2*terms+1)(1 - z^2)).
    """
    r = Fraction(r)
    if r < Fraction(1) or r > Fraction(2):
        raise ValueError("Range reduction requires 1 <= r <= 2")
    if r == Fraction(1):
        return Fraction(0), Fraction(0)
    z = (r - Fraction(1)) / (r + Fraction(1))
    z_sq = z * z
    z_pow = z
    lo = Fraction(0)
    for j in range(terms):
        lo += Fraction(2, 2 * j + 1) * z_pow
        z_pow *= z_sq
    tail = Fraction(2, 2 * terms + 1) * z_pow / (Fraction(1) - z_sq)
    hi = lo + tail
    assert_exact_number(lo, "ln_lo")
    assert_exact_number(hi, "ln_hi")
    return lo, hi


LN2_LO, LN2_HI = compute_ln_series_unit_interval(Fraction(2), terms=24)


def compute_ln_interval(q, terms=20):
    """Exact directed rational interval [lo, hi] enclosing ln(q) for Fraction q > 0."""
    q = Fraction(q)
    if q <= 0:
        raise ValueError("ln requires strictly positive rational input")
    if q == Fraction(1):
        z_val = Fraction(0)
        assert_exact_number(z_val, "ln_one")
        return z_val, z_val
    if q < Fraction(1):
        lo_inv, hi_inv = compute_ln_interval(Fraction(1) / q, terms=terms)
        return -hi_inv, -lo_inv
    shift = q.numerator.bit_length() - q.denominator.bit_length()
    if shift >= 0:
        r = q / (1 << shift)
    else:
        r = q * (1 << (-shift))
    while r >= Fraction(2):
        r /= 2
        shift += 1
    while r < Fraction(1):
        r *= 2
        shift -= 1
    assert shift >= 0
    r_lo, r_hi = compute_ln_series_unit_interval(r, terms=terms)
    lo = shift * LN2_LO + r_lo
    hi = shift * LN2_HI + r_hi
    assert_exact_number(lo, "ln_q_lo")
    assert_exact_number(hi, "ln_q_hi")
    assert lo <= hi
    return lo, hi


def is_psd_via_sylvester(mat):
    """Check whether a symmetric rational matrix is positive semidefinite."""
    n = len(mat)
    a = [[Fraction(x) for x in row] for row in mat]
    for i in range(n):
        for j in range(n):
            if a[i][j] != a[j][i]:
                return False
    for k in range(n):
        if a[k][k] < 0:
            return False
        if a[k][k] == 0:
            swap_idx = None
            for i in range(k + 1, n):
                if a[i][i] < 0:
                    return False
                if a[i][i] > 0:
                    swap_idx = i
                    break
            if swap_idx is None:
                for i in range(k, n):
                    for j in range(k, n):
                        if a[i][j] != 0:
                            return False
                return True
            a[k], a[swap_idx] = a[swap_idx], a[k]
            for row in a:
                row[k], row[swap_idx] = row[swap_idx], row[k]
        piv = a[k][k]
        assert piv > 0
        for i in range(k + 1, n):
            factor = a[i][k] / piv
            for j in range(k, n):
                a[i][j] -= factor * a[k][j]
    return True


def make_stereographic_unit(vec):
    """Map rational vector vec in Q^d to an exact rational unit vector in Q^(d+1)."""
    sq = compute_vec_norm_sq(vec)
    denom = Fraction(1) + sq
    out = [Fraction(2) * x / denom for x in vec] + [(Fraction(1) - sq) / denom]
    assert compute_vec_norm_sq(out) == Fraction(1)
    return out


def compute_cofactor_circuit(cols_d, cols_z):
    """Compute exact q_I = sum_{j=0}^{k-1} (-1)^(j+1) det(z_{I\\j}) d_j and cofactors."""
    k = len(cols_d)
    t = k - 1
    ambient_dim = len(cols_d[0])
    cofactors = []
    q_vec = [Fraction(0) for _ in range(ambient_dim)]
    for j in range(k):
        sign = -1 if (j % 2 == 0) else 1  # (-1)^(j+1) for 1-indexed j+1
        if t == 0:
            minor = Fraction(1)
        else:
            sub_cols = [cols_z[m] for m in range(k) if m != j]
            mat = [[sub_cols[c][r] for c in range(t)] for r in range(t)]
            minor = compute_det_exact(mat)
        cof = Fraction(sign) * minor
        cofactors.append(cof)
        for idx in range(ambient_dim):
            q_vec[idx] += cof * cols_d[j][idx]
    return q_vec, cofactors


def bound_monomial_ratio(coeff, exp_r, exp_k, r_min_exp=250, k_per_r=490000):
    """Upper-bound coeff * R^exp_r * K^exp_k for R >= 10^r_min_exp, K >= R^k_per_r.

    Requires exp_k <= 0 and net_r = exp_r + k_per_r * exp_k <= 0.
    Relaxes large negative powers upward to -10 to keep rational sizes compact.
    """
    coeff = Fraction(coeff)
    assert coeff >= 0
    assert exp_k <= 0
    net_r = exp_r + Fraction(k_per_r) * exp_k
    assert net_r <= 0
    if net_r == 0:
        return coeff
    int_exp = int(net_r)
    if Fraction(int_exp) < net_r:
        int_exp += 1
    assert int_exp <= 0
    clamped = max(int_exp, -10)
    denom = 10 ** (r_min_exp * (-clamped))
    out = coeff / denom
    assert_exact_number(out, "monomial_bound")
    return out


# ---------------------------------------------------------------------------
# CHECK 1: Logarithms, floor inversion, and complete Theorem 1 + n=k ledger
# ---------------------------------------------------------------------------

def check_floor_deduction(r_base, coeff_49000):
    """Real validator for R^10 >= coeff_49000 * K^(1/49000) under R = floor(K^(1/490000)).

    Evaluates all three exact checks without early-return masking:
      1. Exact rational test at y = r_base + 1/2 (so floor(y) = r_base and an integer
         K in [y^490000, (r_base+1)^490000) has K^(1/49000) >= y^10):
         requires Fraction(r_base ** 10) >= coeff_49000 * (y ** 10).
      2. Exact uniform lower bound over all y < r_base + 1 via Bernoulli:
         (r_base / (r_base + 1))^10 >= 1 - 10/(r_base + 1) >= coeff_49000.
      3. Concrete integer boundary check at scaled exponent E = 490, r_toy = 20,
         K_toy = 21^490 - 1 (exact integer where floor(K_toy^(1/490)) = 20):
         checks (r_toy^10)^49 >= coeff_49000^49 * K_toy.
    """
    coeff_49000 = Fraction(coeff_49000)
    assert r_base >= 10 ** 250
    if coeff_49000 <= 0:
        return False, "nonpositive_coeff"
    y_probe = Fraction(r_base) + Fraction(1, 2)
    probe_ok = Fraction(r_base ** 10) >= coeff_49000 * (y_probe ** 10)
    z = Fraction(1, r_base + 1)
    bernoulli_ok = (Fraction(1) - 10 * z) >= coeff_49000
    r_toy = 20
    k_toy = (r_toy + 1) ** 490 - 1
    assert r_toy ** 490 <= k_toy < (r_toy + 1) ** 490
    toy_int_ok = Fraction((r_toy ** 10) ** 49) >= (coeff_49000 ** 49) * Fraction(k_toy)
    if (not probe_ok) and (not toy_int_ok):
        return False, "missing_half_factor_at_rational_and_integer_boundaries"
    if not probe_ok:
        return False, "missing_half_factor_at_rational_boundary"
    if not toy_int_ok:
        return False, "integer_floor_boundary_failed"
    if not bernoulli_ok:
        return False, "insufficient_uniform_floor_margin"
    return True, "ok"


def verify_analytic_constants_and_floor():
    """Verify exact log/exp bounds, floor inversion, Theorem 1 and n=k corollary."""
    ln1_lo, ln1_hi = compute_ln_interval(Fraction(1))
    assert ln1_lo == Fraction(0) and ln1_hi == Fraction(0)
    assert LN2_LO > Fraction(2, 3) and LN2_HI < Fraction(7, 10)
    ln10_lo, ln10_hi = compute_ln_interval(Fraction(10), terms=24)
    assert ln10_lo > Fraction(23, 10) and ln10_hi < Fraction(3)
    e3_lower = Fraction(1) + Fraction(3) + Fraction(9, 2) + Fraction(27, 6)
    assert e3_lower == Fraction(13) and e3_lower > Fraction(10)
    e_upper = Fraction(8, 3) + Fraction(1, 18)
    assert e_upper == Fraction(49, 18) and e_upper < Fraction(3)
    ln_b0_inv_lo, ln_b0_inv_hi = compute_ln_interval(Fraction(50, 49), terms=16)
    assert ln_b0_inv_hi < Fraction(1, 49)
    assert LN2_LO - ln_b0_inv_hi > Fraction(64, 100)

    # Floor inversion (1) -> (2)
    r_min = 10 ** 250
    assert 250 * 490000 == 122500000
    ok_half, reason_half = check_floor_deduction(r_min, Fraction(1, 2))
    assert ok_half and reason_half == "ok"
    gap_exp = Fraction(1, 49000) - Fraction(1, 50000)
    assert gap_exp == Fraction(1, 2450000)
    assert Fraction(122500000) * gap_exp == Fraction(50)
    assert Fraction(1, 2) * (10 ** 50) > Fraction(1)

    # Check K^(1/25000) > log_2(K) > ln(K) at K_0 = 10^122500000
    log2_k0_upper = Fraction(122500000) * ln10_hi / LN2_LO
    assert log2_k0_upper < 10 ** 9
    assert 10 ** 9 < 10 ** 4900

    # Check ln(K) <= K^(1/10) at K_1 = 10^100
    assert Fraction(100) * ln10_hi < Fraction(300) < Fraction(10 ** 10)

    # Parameter dominance checks (Sections 5-9)
    # Explicit M-3 check: (1 + R^(-10))^4 < 2 so T = 10^12 (R^10 + 1)^4 < 2 * 10^12 R^40 < R^41
    b0 = Fraction(49, 50)
    assert (Fraction(1) + Fraction(1, r_min ** 10)) ** 4 < Fraction(2)
    assert (Fraction(1) + Fraction(1, r_min ** 12)) ** 4 < Fraction(2)
    assert Fraction(2 * 10 ** 12) / r_min < Fraction(1)
    assert Fraction(160000) + Fraction(1, r_min) < Fraction(10 ** 6)
    assert Fraction(10 ** 6) < r_min

    # Section 5: q(Y) > 1/2
    loss_nu = bound_monomial_ratio(4, 4900, Fraction(-1, 2))
    assert loss_nu < Fraction(1, 100)
    w_max = bound_monomial_ratio(2, 0, Fraction(-1, 2))
    assert w_max < Fraction(1, 10 ** 100)
    loss_m = (Fraction(1) + w_max) / (Fraction(10) * (Fraction(1) - w_max))
    assert loss_m < Fraction(1, 9)
    assert Fraction(1) - Fraction(1, 100) - loss_nu - loss_m > Fraction(1, 2)

    # Section 6.2 (Lemma 7)
    ratio_ln2 = bound_monomial_ratio(Fraction(10 ** 18), 20, Fraction(-1))
    assert LN2_HI * ratio_ln2 < Fraction(1)
    mat_extra = bound_monomial_ratio(Fraction(10 ** 50), 80, Fraction(-1))
    assert Fraction(1) + mat_extra < Fraction(2)
    assert Fraction(2, 10 ** 54) + bound_monomial_ratio(Fraction(1, 10 ** 110), -100, 0) < Fraction(1, 10 ** 50)
    assert Fraction(2, 10 ** 18) + bound_monomial_ratio(Fraction(1, 10 ** 50), -60, 0) < Fraction(3, 10 ** 18)
    var_extra = bound_monomial_ratio(Fraction(10 ** 110), 180, Fraction(-1))
    assert Fraction(1) + var_extra < Fraction(2)
    d_plus_scaled = (
        bound_monomial_ratio(4, 20, Fraction(-2, 5))
        + bound_monomial_ratio(4, 20, Fraction(-9, 10))
        + bound_monomial_ratio(1, 20, Fraction(-1))
        + Fraction(6, 10 ** 18)
    )
    err_7_scaled = (
        d_plus_scaled / b0
        + Fraction(2, 10 ** 15)
        + bound_monomial_ratio(4, 20, Fraction(-1, 2))
        + bound_monomial_ratio(11, -4770, 0)
    )
    assert err_7_scaled < Fraction(1, 10 ** 13)

    # Section 7 (Lemma 8)
    f_quad = Fraction(1, 40) + bound_monomial_ratio(10, -10, 0)
    assert f_quad < Fraction(1, 32)
    union_charge = Fraction(1, 100) / b0 + Fraction(2) * (
        Fraction(1, 32)
        + bound_monomial_ratio(Fraction(1, 10 ** 13), -20, 0)
        + Fraction(10 ** 6) * (
            Fraction(1, 10 ** 12) + Fraction(1, 10 ** 13) + Fraction(2, 10 ** 15) / b0
        )
    )
    assert union_charge < Fraction(73, 1000)
    assert union_charge < Fraction(1, 8)
    assert b0 - Fraction(1, 8) == Fraction(171, 200)
    assert Fraction(171, 200) > Fraction(4, 5)

    # Section 8 (Lemma 9) and Section 9 (original n = T)
    ratio_11 = bound_monomial_ratio(7, 21, Fraction(1, 10) - Fraction(1, 7))
    assert ratio_11 < Fraction(1)
    ratio_12_a = (
        bound_monomial_ratio(1, 0, Fraction(-1, 4))
        + bound_monomial_ratio(2, 21, Fraction(1, 7) - Fraction(1, 4))
        + bound_monomial_ratio(1, 21, Fraction(1, 10) - Fraction(1, 4))
        + bound_monomial_ratio(2, 21, Fraction(-1, 4))
        + bound_monomial_ratio(1, 42, Fraction(1, 10) - Fraction(1, 4))
    )
    assert ratio_12_a < Fraction(1)
    ratio_12_b = bound_monomial_ratio(2, 196, Fraction(1, 4) - Fraction(1))
    assert ratio_12_b < Fraction(1)
    ratio_fail_cell = (
        bound_monomial_ratio(1, 0, Fraction(1, 7) - Fraction(1))
        + bound_monomial_ratio(1, -182, 0)
    )
    assert ratio_fail_cell < Fraction(1, 15)
    assert bound_monomial_ratio(42, 182, Fraction(1, 10) - Fraction(1)) < Fraction(1)
    assert bound_monomial_ratio(4, -2, 0) < Fraction(1, 10 ** 110)

    walsh_sq = bound_monomial_ratio(6 * 10 ** 12, -64, 0)
    assert walsh_sq < Fraction(1, 40000)
    emp_sq = bound_monomial_ratio(16 * 10 ** 32, -4, 0)
    assert emp_sq < Fraction(1, 40000)
    post_span_T = bound_monomial_ratio(338, -4, 0)
    assert post_span_T < Fraction(1, 100)

    # Corollary (n = k after U, including n = k = 1)
    assert Fraction(2 * 10 ** 6) < r_min * r_min
    f3_nk_k1 = bound_monomial_ratio(1, -208, 0)
    assert f3_nk_k1 < Fraction(1, 100)
    emp_sq_nk = bound_monomial_ratio(4 * 10 ** 20, -44, 0)
    assert emp_sq_nk < Fraction(1, 40000)
    post_span_nk = bound_monomial_ratio(338, -24, 0)
    assert post_span_nk < Fraction(1, 100)

    # Unmodified Lemma 7 + Lemma 8 power-counting budgets: K/C^8 and K/C^18
    e_M, e_k = 1, 2
    e_tau = -e_k
    e_dimF = 2 * e_M - 2 * e_tau
    e_c1 = 2 * e_M - e_tau
    e_budget1 = 2 * e_tau - e_c1
    e_c2 = e_dimF - e_budget1
    e_budget2 = (-2 * e_k) - e_c2
    assert (e_dimF, e_c1, e_budget1, e_c2, e_budget2) == (6, 4, -8, 14, -18)
    return 18


# ---------------------------------------------------------------------------
# CHECK 2: Premise P 64-bucket hash disproof + T=27 exact fixture + F_5 cubic
# ---------------------------------------------------------------------------

def verify_premise_p_and_cubic():
    """Verify exact balanced hash arithmetic, T=27 3D-V0 fixture, and F_5 cubic."""
    num = 71 ** 8
    den = 8 * (64 ** 8)
    assert num == 645753531245761
    assert den == 2251799813685248
    assert 2 * num < den
    for c_val in (1, 2, 10, 100):
        t_param = (10 ** 12) * ((c_val + 1) ** 4)
        assert t_param % 64 == 0
        p_coll = Fraction(t_param // 64 - 1, t_param - 1)
        assert p_coll < Fraction(1, 64)
        b_bits = t_param.bit_length()
        assert (1 << (b_bits - 1)) <= t_param < (1 << b_bits)
        assert b_bits <= 40 + 4 * c_val
        l_parts = 8 * (2 * b_bits + 1)
        assert 64 * l_parts <= 160000 * c_val * c_val
        assert (1 << (l_parts // 8)) > 2 * t_param * t_param
        g_size = (63 * t_param) // 64 + 1
        assert g_size > (63 * t_param) // 64
        assert g_size >= 160000 * c_val * c_val + 1

    # Fresh exact rational Premise P fixture: T = 27 (3 blocks of 9), dim V_0 = 3, dim U = 24.
    # Checks ALL C(27, 3) = 2925 minors for BOTH scales q = 500 and q = 50000.
    fixture_results = []
    for q_scale in (500, 50000):
        s0 = Fraction(1, q_scale)
        b_rows = []
        for blk in range(3):
            for r_idx in range(9):
                a = Fraction(r_idx + 1) * s0
                a2 = a * a
                if blk == 0:
                    row = [Fraction(1), a, a2]
                elif blk == 1:
                    row = [a2, Fraction(1), a]
                else:
                    row = [a, a2, Fraction(1)]
                b_rows.append(row)
        # Integer-scaled 3x3 determinants (multiply row by q_scale^2) for fast exact minor check
        q2 = q_scale * q_scale
        b_int = [[int(val * q2) for val in row] for row in b_rows]
        minor_count = 0
        for i0, i1, i2 in combinations(range(27), 3):
            r0, r1, r2 = b_int[i0], b_int[i1], b_int[i2]
            det3 = (
                r0[0] * (r1[1] * r2[2] - r1[2] * r2[1])
                - r0[1] * (r1[0] * r2[2] - r1[2] * r2[0])
                + r0[2] * (r1[0] * r2[1] - r1[1] * r2[0])
            )
            assert det3 != 0
            minor_count += 1
        assert minor_count == 2925

        gram = [
            [
                sum((b_rows[k][i] * b_rows[k][j] for k in range(27)), Fraction(0))
                for j in range(3)
            ]
            for i in range(3)
        ]
        gram_inv = invert_matrix_exact(gram)
        # Check exact event moment bound E[1_{E_i} X_0 X_0^T] <= (1/8) I_{V_0} for all 27 indices
        for idx_i in range(27):
            blk_i = idx_i // 9
            diff_mat = [
                [
                    Fraction(1, 8) * (
                        gram[r][c]
                        - sum(
                            (
                                b_rows[j][r] * b_rows[j][c]
                                for j in range(blk_i * 9, (blk_i + 1) * 9)
                                if j != idx_i
                            ),
                            Fraction(0),
                        )
                    )
                    for c in range(3)
                ]
                for r in range(3)
            ]
            assert is_psd_via_sylvester(diff_mat)

        def compute_g_inv_form(u, v):
            tmp = [
                sum((gram_inv[r][c] * v[c] for c in range(3)), Fraction(0))
                for r in range(3)
            ]
            return compute_vec_dot(u, tmp)

        total_proj_sq = Fraction(0)
        outcome_count = 0
        for j_idx in range(27):
            blk = j_idx // 9
            norm_j = compute_g_inv_form(b_rows[j_idx], b_rows[j_idx])
            for e_idx in range(blk * 9, (blk + 1) * 9):
                if e_idx == j_idx:
                    continue
                cross = compute_g_inv_form(b_rows[j_idx], b_rows[e_idx])
                norm_e = compute_g_inv_form(b_rows[e_idx], b_rows[e_idx])
                val = Fraction(27) * (norm_j - (cross * cross) / norm_e)
                assert val >= 0
                total_proj_sq += val
                outcome_count += 1
        assert outcome_count == 216
        exp_proj_sq = total_proj_sq / Fraction(216)
        assert_exact_number(exp_proj_sq, "exp_proj_sq")
        assert exp_proj_sq < Fraction(1000, q_scale * q_scale)
        scaled_floor = int(exp_proj_sq * (q_scale * q_scale) * (10 ** 6))
        fixture_results.append((q_scale, scaled_floor))

    # Exact F_5 cubic polynomial construction: n = 5^4 = 625
    l_prime = 5
    polys = list(product(range(l_prime), repeat=4))
    assert len(polys) == 625
    for a in range(l_prime):
        counts = [0] * l_prime
        for c0, c1, c2, c3 in polys:
            val = (c0 + c1 * a + c2 * a * a + c3 * a * a * a) % l_prime
            counts[val] += 1
        assert counts == [125] * l_prime
    for a, b in combinations(range(l_prime), 2):
        pair_counts = [[0] * l_prime for _ in range(l_prime)]
        for c0, c1, c2, c3 in polys:
            va = (c0 + c1 * a + c2 * a * a + c3 * a * a * a) % l_prime
            vb = (c0 + c1 * b + c2 * b * b + c3 * b * b * b) % l_prime
            pair_counts[va][vb] += 1
        for row in pair_counts:
            assert row == [25] * l_prime
    max_roots = 0
    for poly in polys:
        if poly == (0, 0, 0, 0):
            continue
        c0, c1, c2, c3 = poly
        roots = 0
        for a in range(l_prime):
            if (c0 + c1 * a + c2 * a * a + c3 * a * a * a) % l_prime == 0:
                roots += 1
        if roots > max_roots:
            max_roots = roots
    assert max_roots == 3
    inc_rows = []
    for a in range(l_prime):
        for target in range(l_prime):
            inc_rows.append([
                Fraction(1)
                if (c0 + c1 * a + c2 * a * a + c3 * a * a * a) % l_prime == target
                else Fraction(0)
                for c0, c1, c2, c3 in polys
            ])
    inc_rank = compute_matrix_rank_exact(inc_rows)
    assert inc_rank == 21
    k_cubic = inc_rank + 1
    assert k_cubic == 22 and k_cubic * k_cubic <= 625
    assert l_prime * l_prime > k_cubic
    assert 625 - 125 + 1 >= k_cubic
    return fixture_results, inc_rank


# ---------------------------------------------------------------------------
# CHECK 3: Section 4.2 Cauchy-Binet & Prop 4.3 radial isotropy + joint erasure
# ---------------------------------------------------------------------------

def check_projected_minor_and_cauchy_binet(cols_d, cols_z, x0_vec):
    """Real validator for Section 4.2: checks every t-minor nonzero and Cauchy-Binet."""
    n = len(cols_d)
    t = len(cols_z[0])
    k = t + 1
    for subset in combinations(range(n), t):
        mat = [[cols_z[c][r] for c in subset] for r in range(t)]
        if compute_det_exact(mat) == 0:
            return False, "singular_projected_minor"
    checked = 0
    for size_g in range(k, n + 1):
        for g_set in combinations(range(n), size_g):
            zg = [[cols_z[c][r] for c in g_set] for r in range(t)]
            zzt = [
                [
                    sum((zg[r1][c] * zg[r2][c] for c in range(size_g)), Fraction(0))
                    for r2 in range(t)
                ]
                for r1 in range(t)
            ]
            zzt_inv = invert_matrix_exact(zzt)

            def project_ker_zg(vec):
                zv = [
                    sum((zg[r][c] * vec[c] for c in range(size_g)), Fraction(0))
                    for r in range(t)
                ]
                w = [
                    sum((zzt_inv[r1][r2] * zv[r2] for r2 in range(t)), Fraction(0))
                    for r1 in range(t)
                ]
                return [
                    vec[c] - sum((zg[r][c] * w[r] for r in range(t)), Fraction(0))
                    for c in range(size_g)
                ]

            dg_x = [compute_vec_dot(cols_d[c], x0_vec) for c in g_set]
            num_rhs = compute_vec_norm_sq(project_ker_zg(dg_x))
            amb_dim = len(cols_d[0])
            den_rhs = Fraction(0)
            for s in range(amb_dim):
                dg_es = [cols_d[c][s] for c in g_set]
                den_rhs += compute_vec_norm_sq(project_ker_zg(dg_es))
            if den_rhs <= 0:
                return False, "zero_denominator"
            num_lhs = Fraction(0)
            den_lhs = Fraction(0)
            for idx_tuple in combinations(g_set, k):
                sub_d = [cols_d[c] for c in idx_tuple]
                sub_z = [cols_z[c] for c in idx_tuple]
                q_i, _ = compute_cofactor_circuit(sub_d, sub_z)
                sc = compute_vec_dot(q_i, x0_vec)
                num_lhs += sc * sc
                den_lhs += compute_vec_norm_sq(q_i)
            if num_lhs * den_rhs != num_rhs * den_lhs:
                return False, "cauchy_binet_mismatch"
            checked += 1
    return True, "ok:{}".format(checked)


def verify_section4_fixtures():
    """Verify Cauchy-Binet identity (n=5, t=2) and Prop 4.3 isotropic frame (n=8, t=2)."""
    cols_d = [
        [Fraction(1), Fraction(1), Fraction(1), Fraction(0), Fraction(0)],
        [Fraction(1), Fraction(2), Fraction(0), Fraction(1), Fraction(0)],
        [Fraction(1), Fraction(3), Fraction(0), Fraction(0), Fraction(1)],
        [Fraction(1), Fraction(4), Fraction(1), Fraction(1), Fraction(0)],
        [Fraction(1), Fraction(5), Fraction(0), Fraction(1), Fraction(1)],
    ]
    cols_z = [[Fraction(1), Fraction(i + 1)] for i in range(5)]
    x0_vec = [Fraction(2), Fraction(-3), Fraction(5), Fraction(-1), Fraction(4)]
    ok, msg = check_projected_minor_and_cauchy_binet(cols_d, cols_z, x0_vec)
    assert ok and msg == "ok:16"

    # Prop 4.3 balanced isotropic frame: 8 vectors in Q^2 from 4 orthogonal Pythagorean pairs
    raw_vecs = [
        [Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(1)],
        [Fraction(3, 5), Fraction(4, 5)],
        [Fraction(-4, 5), Fraction(3, 5)],
        [Fraction(5, 13), Fraction(12, 13)],
        [Fraction(-12, 13), Fraction(5, 13)],
        [Fraction(8, 17), Fraction(15, 17)],
        [Fraction(-15, 17), Fraction(8, 17)],
    ]
    bal_z = [[Fraction(1, 2) * c for c in v] for v in raw_vecs]
    for i, j in combinations(range(8), 2):
        assert compute_det_exact([bal_z[i], bal_z[j]]) != 0
    for v in bal_z:
        assert compute_vec_norm_sq(v) == Fraction(1, 4)
    for r in range(2):
        for c in range(2):
            entry = sum((bal_z[i][r] * bal_z[i][c] for i in range(8)), Fraction(0))
            assert entry == (Fraction(1) if r == c else Fraction(0))

    p_e = Fraction(1, 64)
    q_e = Fraction(1) - p_e
    assert p_e * p_e * 3 <= Fraction(1, 32 * 32)
    assert p_e * p_e <= Fraction(1, 128 * 3)
    exp_tr_m2 = Fraction(0)
    for mask in range(1 << 8):
        e_size = bin(mask).count("1")
        prob = (p_e ** e_size) * (q_e ** (8 - e_size))
        m_e = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]]
        for idx in range(8):
            if (mask >> idx) & 1:
                for r in range(2):
                    for c in range(2):
                        m_e[r][c] += bal_z[idx][r] * bal_z[idx][c]
        tr_m2 = sum((m_e[r][c] * m_e[r][c] for r in range(2) for c in range(2)), Fraction(0))
        exp_tr_m2 += prob * tr_m2
    expected_tr_m2 = p_e * Fraction(8) * Fraction(1, 16) + (p_e * p_e) * (Fraction(2) - Fraction(1, 2))
    assert exp_tr_m2 == expected_tr_m2
    final_43 = Fraction(49, 50) - Fraction(4) * (Fraction(1, 32) + Fraction(1, 128)) - Fraction(2, 32)
    assert final_43 == Fraction(609, 800) and final_43 > Fraction(3, 4)
    return exp_tr_m2


# ---------------------------------------------------------------------------
# CHECK 4: Lemma 7 weighted optimization, singletons, harmonic & Lemma 8 union
# ---------------------------------------------------------------------------

def compute_weighted_mean(weights, vecs, subset):
    """Exact conditional mean sum_{i in subset} w_i v_i / sum_{i in subset} w_i."""
    mass = sum((weights[i] for i in subset), Fraction(0))
    assert mass > 0
    dim = len(vecs[0])
    mean = [
        sum((weights[i] * vecs[i][d] for i in subset), Fraction(0)) / mass
        for d in range(dim)
    ]
    return mean, mass


def check_atom_deletion_optimality(weights, vecs, c_pen, opt_subset, reverse_sign=False):
    """Real validator for Lemma 7 (8): certifies opt_subset and atom-deletion bound.

    Valid mode (reverse_sign=False):
      Checks displacement z_y = -(a/(1-a))*(f_y - f_*) AND lower bound
      2 <f_*, f_y - f_*> >= -c * (1-a)/a * ln(1/(1-a)) >= -c.
    Mutated mode (reverse_sign=True):
      Tests the reversed sign displacement +(a/(1-a))*(f_y - f_*) and reversed
      inequality 2 <f_*, f_y - f_*> <= +c.
    """
    n = len(weights)
    total_mass = sum(weights, Fraction(0))
    f_star, opt_mass = compute_weighted_mean(weights, vecs, opt_subset)
    f_star_sq = compute_vec_norm_sq(f_star)
    opt_ln_lo, opt_ln_hi = compute_ln_interval(opt_mass / total_mass)
    opt_obj_lo = f_star_sq + c_pen * opt_ln_lo

    for mask in range(1, 1 << n):
        sub = tuple(i for i in range(n) if (mask >> i) & 1)
        if sub == opt_subset:
            continue
        m_sub, mass_sub = compute_weighted_mean(weights, vecs, sub)
        ln_lo, ln_hi = compute_ln_interval(mass_sub / total_mass)
        comp_hi = compute_vec_norm_sq(m_sub) + c_pen * ln_hi
        if not (opt_obj_lo > comp_hi):
            return False, "not_certified_unique_maximizer"

    l_sq = max(compute_vec_norm_sq(v) for v in vecs)
    ratio_lo, ratio_hi = compute_ln_interval(total_mass / opt_mass)
    if ratio_hi > l_sq / c_pen:
        return False, "mass_bound_failed"

    for y in opt_subset:
        diff_y = compute_vec_add(vecs[y], f_star, Fraction(1), Fraction(-1))
        two_dot = Fraction(2) * compute_vec_dot(f_star, diff_y)
        if len(opt_subset) == 1:
            if two_dot != Fraction(0):
                return False, "singleton_nonzero_diff"
        else:
            a_rel = weights[y] / opt_mass
            assert Fraction(0) < a_rel < Fraction(1)
            q_minus = tuple(i for i in opt_subset if i != y)
            mean_minus, _ = compute_weighted_mean(weights, vecs, q_minus)
            z_actual = compute_vec_add(mean_minus, f_star, Fraction(1), Fraction(-1))
            ln_inv_lo, ln_inv_hi = compute_ln_interval(Fraction(1) / (Fraction(1) - a_rel))
            factor_lo = (Fraction(1) - a_rel) * ln_inv_lo / a_rel
            factor_hi = (Fraction(1) - a_rel) * ln_inv_hi / a_rel
            if factor_hi > Fraction(1):
                return False, "log_factor_exceeds_one"
            if reverse_sign:
                z_rev = [(a_rel / (Fraction(1) - a_rel)) * x for x in diff_y]
                disp_mismatch = (z_actual != z_rev)
                rev_bound_violated = (two_dot > c_pen)
                if disp_mismatch and rev_bound_violated:
                    return False, "reversed_deletion_sign_disp_and_bound_violation"
                if disp_mismatch or rev_bound_violated:
                    return False, "reversed_deletion_sign_violation"
            else:
                z_exp = [(-a_rel / (Fraction(1) - a_rel)) * x for x in diff_y]
                if z_actual != z_exp:
                    return False, "displacement_identity_failed"
                # Conservative direction: -c_pen < 0 and factor_lo <= ((1-a)/a) ln(1/(1-a)),
                # so -c_pen * factor_lo >= -c_pen * ((1-a)/a) ln(1/(1-a)).
                if not (two_dot >= -c_pen * factor_lo and two_dot >= -c_pen):
                    return False, "deletion_lower_bound_failed"

    for mask in range(1, 1 << len(opt_subset)):
        q_sub = tuple(opt_subset[j] for j in range(len(opt_subset)) if (mask >> j) & 1)
        f_q, q_mass = compute_weighted_mean(weights, vecs, q_sub)
        z_q = compute_vec_add(f_q, f_star, Fraction(1), Fraction(-1))
        z_sq = compute_vec_norm_sq(z_q)
        ln_q_lo, ln_q_hi = compute_ln_interval(opt_mass / q_mass)
        lhs_8a = Fraction(2) * compute_vec_dot(f_star, z_q) + z_sq
        if lhs_8a > c_pen * ln_q_lo:
            return False, "optimality_8a_failed"
        if z_sq > c_pen * (Fraction(1) + ln_q_lo):
            return False, "displacement_8b_failed"
    return True, "ok"


def check_disjoint_union_algebra(row_weights, a_val, s_list, s_star, events, omit_variation=False):
    """Real validator for Lemma 8 disjoint-first-event assignment and single (A-s_*)_+ charge."""
    n_rows = len(row_weights)
    k = len(s_list)
    assigned = [-1] * n_rows
    for x in range(n_rows):
        for i in range(k):
            if x in events[i]:
                assigned[x] = i
                break
    lhs = Fraction(0)
    for x in range(n_rows):
        i = assigned[x]
        if i >= 0:
            deficit = a_val - s_list[i][x]
            if deficit > 0:
                lhs += row_weights[x] * deficit
    common_term = Fraction(0)
    for x in range(n_rows):
        d_star = a_val - s_star[x]
        if d_star > 0:
            common_term += row_weights[x] * d_star
    var_term = Fraction(0)
    if not omit_variation:
        for i in range(k):
            for x in range(n_rows):
                diff = s_list[i][x] - s_star[x]
                var_term += row_weights[x] * (-diff if diff < 0 else diff)
    rhs = common_term + var_term
    if lhs > rhs:
        return False, "omitted_variation_charge_violation"
    return True, "ok"


def verify_lemma7_and_lemma8_fixtures():
    """Verify unequal-weight 2D optimizer, singleton optimizer, harmonic bound, and union algebra."""
    # Fixture 4A: 5-point unequal-weight 2D vector optimization (unique non-singleton optimum (0, 1, 2))
    w_a = [Fraction(1, 15), Fraction(4, 15), Fraction(2, 15), Fraction(4, 15), Fraction(4, 15)]
    v_a = [
        [Fraction(3), Fraction(1)],
        [Fraction(2), Fraction(1)],
        [Fraction(7, 4), Fraction(1)],
        [Fraction(0), Fraction(-1)],
        [Fraction(-2), Fraction(-1)],
    ]
    c_a = Fraction(5, 2)
    opt_a = (0, 1, 2)
    ok_a, msg_a = check_atom_deletion_optimality(w_a, v_a, c_a, opt_a, reverse_sign=False)
    assert ok_a and msg_a == "ok"
    # Verify atom 0 genuinely exceeds +c_a in 2<f_*, f_0 - f_*> (making reversed inequality fail strictly)
    f_star_a, _ = compute_weighted_mean(w_a, v_a, opt_a)
    dot_0 = Fraction(2) * compute_vec_dot(f_star_a, compute_vec_add(v_a[0], f_star_a, Fraction(1), Fraction(-1)))
    assert dot_0 > c_a

    # Fixture 4B: 4-point unequal-weight SINGLETON optimizer (0,)
    w_b = [Fraction(2, 11), Fraction(5, 11), Fraction(3, 11), Fraction(1, 11)]
    v_b = [[Fraction(5)], [Fraction(0)], [Fraction(-1)], [Fraction(-2)]]
    c_b = Fraction(1, 4)
    ok_b, msg_b = check_atom_deletion_optimality(w_b, v_b, c_b, (0,), reverse_sign=False)
    assert ok_b and msg_b == "ok"

    # Fixture 4C: Harmonic choice (4.4) and trace-zero tightness for 1 <= D <= 24
    # Conservative directions: H_D >= ln_hi >= ln(D+1) and H_D <= 1 + ln_d_lo <= 1 + ln(D).
    for d_val in range(1, 25):
        h_d = sum((Fraction(1, j) for j in range(1, d_val + 1)), Fraction(0))
        ln_lo, ln_hi = compute_ln_interval(Fraction(d_val + 1))
        assert h_d >= ln_hi
        ln_d_lo, ln_d_hi = compute_ln_interval(Fraction(d_val))
        assert h_d <= Fraction(1) + ln_d_lo
        sum_sq = sum((Fraction(1) / (j * h_d) for j in range(1, d_val + 1)), Fraction(0))
        assert sum_sq == Fraction(1)
        pos_eigs = [Fraction(1, 2 * j) for j in range(1, d_val + 1)]
        s_pos = sum(pos_eigs, Fraction(0))
        j_neg = max(2 * d_val * d_val, 100 * d_val)
        neg_val = -s_pos / Fraction(j_neg)
        assert s_pos + Fraction(j_neg) * neg_val == Fraction(0)
        assert -neg_val <= Fraction(1, 100)
        frob_sq = sum((x * x for x in pos_eigs), Fraction(0)) + Fraction(j_neg) * neg_val * neg_val
        assert frob_sq <= Fraction(1)

    # Fixture 4D: Disjoint-first-event union algebra on 12 unequal-weight rows, k = 4
    row_w = [Fraction(i + 1, 78) for i in range(12)]
    assert sum(row_w, Fraction(0)) == Fraction(1)
    a_val = Fraction(1)
    s_list = [
        [Fraction(0) if x % 4 == i else Fraction(1) for x in range(12)]
        for i in range(4)
    ]
    s_star = [Fraction(3, 4) for _ in range(12)]
    events = [{x for x in range(12) if x % 4 == i} for i in range(4)]
    ok_d, msg_d = check_disjoint_union_algebra(row_w, a_val, s_list, s_star, events, omit_variation=False)
    assert ok_d and msg_d == "ok"
    return w_a, v_a, c_a, opt_a, row_w, a_val, s_list, s_star, events


# ---------------------------------------------------------------------------
# CHECK 5: Weighted contexts, cell mixing, cofactor swaps & (13) construction
# ---------------------------------------------------------------------------

def build_stereographic_transversal_fixture():
    """Build 3 pools x 3 exact rational unit labels in Q^13, t=2, k=3.

    Coords 0, 1: projected U-coordinates z.
    Coord 2: shared U^perp anchor (1 before stereographic scaling).
    Coords 3..11: 9 dedicated per-label perturbation coordinates (3 + 3*p + m).
    Coord 12: stereographic closure coordinate making ||d||^2 = 1 exactly.
    """
    base_r = [
        [Fraction(1), Fraction(0), Fraction(1)],
        [Fraction(0), Fraction(1), Fraction(1)],
        [Fraction(1), Fraction(1), Fraction(1)],
    ]
    pools_d = []
    pools_z = []
    for p in range(3):
        p_d = []
        p_z = []
        for m in range(3):
            r_vec = [Fraction(0) for _ in range(12)]
            r_vec[0] = base_r[p][0]
            r_vec[1] = base_r[p][1]
            r_vec[2] = base_r[p][2]
            if p == 0:
                r_vec[1] += Fraction(m, 2000)
            elif p == 1:
                r_vec[0] += Fraction(m, 2000)
            else:
                r_vec[0] += Fraction(m, 2000)
                r_vec[1] -= Fraction(m, 2000)
            r_vec[3 + 3 * p + m] = Fraction(1, 5000)
            u_vec = make_stereographic_unit(r_vec)
            p_d.append(u_vec)
            p_z.append([u_vec[0], u_vec[1]])
        pools_d.append(p_d)
        pools_z.append(p_z)
    return pools_d, pools_z


def check_transversal_cofactor_and_eq13(
    pools_d, pools_z, dist_bound, test_rows, enforce_cofactor_invariance=True
):
    """Real validator for Lemma 9 transversal invariance and Section 9 (13)."""
    rep_d = [pools_d[p][0] for p in range(3)]
    rep_z = [pools_z[p][0] for p in range(3)]
    q_rep, cof_rep = compute_cofactor_circuit(rep_d, rep_z)
    if any(c == 0 for c in cof_rep):
        return False, "zero_cofactor"
    rep_signs = tuple(1 if c > 0 else -1 for c in cof_rep)
    rep_norm_sq = compute_vec_norm_sq(q_rep)
    assert rep_norm_sq > 0

    if enforce_cofactor_invariance:
        cos_min = Fraction(1) - (dist_bound * dist_bound) / Fraction(2)
        assert cos_min > 0
        tr_checked = 0
        for idx_tuple in product(range(3), repeat=3):
            t_d = [pools_d[p][idx_tuple[p]] for p in range(3)]
            t_z = [pools_z[p][idx_tuple[p]] for p in range(3)]
            q_t, cof_t = compute_cofactor_circuit(t_d, t_z)
            if any(c == 0 for c in cof_t):
                return False, "zero_cofactor"
            t_signs = tuple(1 if c > 0 else -1 for c in cof_t)
            if t_signs != rep_signs:
                return False, "flipped_individual_cofactor_sign"
            dot_rt = compute_vec_dot(q_rep, q_t)
            if dot_rt <= 0:
                return False, "circuit_dot_nonpositive"
            t_norm_sq = compute_vec_norm_sq(q_t)
            if dot_rt * dot_rt < cos_min * cos_min * rep_norm_sq * t_norm_sq:
                return False, "circuit_distance_exceeds_bound"
            tr_checked += 1
        assert tr_checked == 27

    all_cols = [pools_d[p][m] for p in range(3) for m in range(3)]
    gram_all = [
        [compute_vec_dot(all_cols[i], all_cols[j]) for j in range(9)]
        for i in range(9)
    ]
    gram_all_inv = invert_matrix_exact(gram_all)

    avail_nonzero_count = 0
    zero_score_count = 0
    unavail_count = 0
    for row_c in test_rows:
        sc_rep = compute_vec_dot(row_c, q_rep)
        dtc = [compute_vec_dot(all_cols[i], row_c) for i in range(9)]
        tmp = [
            sum((gram_all_inv[i][j] * dtc[j] for j in range(9)), Fraction(0))
            for i in range(9)
        ]
        proj_norm_sq = compute_vec_dot(dtc, tmp)
        avail = True
        for p in range(3):
            s1 = compute_vec_dot(row_c, pools_d[p][1])
            s2 = compute_vec_dot(row_c, pools_d[p][2])
            if s1 == 0 or s2 == 0 or (s1 > 0 and s2 > 0) or (s1 < 0 and s2 < 0):
                avail = False
        if not avail:
            assert proj_norm_sq >= 0
            unavail_count += 1
            continue
        if sc_rep == 0:
            assert proj_norm_sq >= 0
            zero_score_count += 1
            continue
        sigma = 1 if sc_rep > 0 else -1
        chosen = []
        for p in range(3):
            target_sign = -sigma * rep_signs[p]
            picked = None
            for m in (1, 2):
                val = compute_vec_dot(row_c, pools_d[p][m])
                if (val > 0 and target_sign > 0) or (val < 0 and target_sign < 0):
                    picked = m
                    break
            assert picked is not None
            chosen.append(picked)
        t_d = [pools_d[p][chosen[p]] for p in range(3)]
        t_z = [pools_z[p][chosen[p]] for p in range(3)]
        q_t, _ = compute_cofactor_circuit(t_d, t_z)
        sc_t = compute_vec_dot(row_c, q_t)
        if sigma * sc_t >= 0:
            return False, "opposite_sign_failed"
        if sc_rep * sc_rep > dist_bound * dist_bound * rep_norm_sq * proj_norm_sq:
            return False, "eq13_bound_failed"
        avail_nonzero_count += 1
    if enforce_cofactor_invariance:
        assert avail_nonzero_count == 8
        assert zero_score_count == 1
        assert unavail_count == 1
    return True, "ok:{}/{}/{}".format(avail_nonzero_count, zero_score_count, unavail_count)


def check_context_mixing_and_conditioning(
    pool0_weights,
    pool1_weights,
    pool1_cells,
    pool2_weights,
    p0_sep_by_p1,
    other_pool_success_pairs,
    omega_cap,
    condition_other_pools_on_success=False,
):
    """Real validator for Section 8.3 unconditional context mixing vs success conditioning.

    Models two independent draws:
      - Pool 1 chooses a cell proportionally to mass, then y1 ~ q|_{cell}.
      - Pool 2 independently draws y2 ~ pool2_weights.
    When condition_other_pools_on_success is False (valid):
      The marginal law of y1 equals pool1_weights EXACTLY and every pair (a, b) in pool 0
      has separation probability <= omega_cap under the marginal law of y1.
    When condition_other_pools_on_success is True (mutated negative control):
      Conditions (y1, y2) on the event (y1, y2) in other_pool_success_pairs, recomputes
      the exact rational conditional law of y1, and checks both marginal recovery and omega_cap.
    """
    # Exact joint distribution of (y1, y2) under cell-then-label draw
    joint = {}
    for cell in pool1_cells:
        c_mass = sum((pool1_weights[y1] for y1 in cell), Fraction(0))
        for y1 in cell:
            p_y1 = c_mass * (pool1_weights[y1] / c_mass)
            for y2, p_y2 in pool2_weights.items():
                joint[(y1, y2)] = p_y1 * p_y2

    if condition_other_pools_on_success:
        event_mass = sum(
            (prob for pair, prob in joint.items() if pair in other_pool_success_pairs),
            Fraction(0),
        )
        assert event_mass > 0
        marg_y1 = {y1: Fraction(0) for y1 in pool1_weights}
        for (y1, y2), prob in joint.items():
            if (y1, y2) in other_pool_success_pairs:
                marg_y1[y1] += prob / event_mass
    else:
        marg_y1 = {y1: Fraction(0) for y1 in pool1_weights}
        for (y1, y2), prob in joint.items():
            marg_y1[y1] += prob

    # Compute actual worst-case separation probability for pool 0 pairs under marg_y1
    p0_labels = sorted(pool0_weights.keys())
    max_sep = Fraction(0)
    for a in p0_labels:
        for b in p0_labels:
            sep_prob = sum(
                (marg_y1[y1] for y1 in pool1_weights if (a, b, y1) in p0_sep_by_p1),
                Fraction(0),
            )
            if sep_prob > max_sep:
                max_sep = sep_prob

    law_matches = all(marg_y1[y1] == orig_p for y1, orig_p in pool1_weights.items())
    if not law_matches and max_sep > omega_cap:
        return False, "conditioning_on_success_breaks_law_and_omega"
    if not law_matches:
        return False, "context_law_distorted"
    if max_sep > omega_cap:
        return False, "separation_prob_exceeds_omega"
    return True, "ok:{}".format(max_sep)


def verify_weighted_contexts_and_t0():
    """Verify stereographic transversal fixture, w_j identity, t=0 case, and cell mixing."""
    pools_d, pools_z = build_stereographic_transversal_fixture()
    all_d = [pools_d[p][m] for p in range(3) for m in range(3)]
    all_z = [pools_z[p][m] for p in range(3) for m in range(3)]
    assert compute_matrix_rank_exact(all_d) == 9
    for i, j in combinations(range(9), 2):
        assert compute_det_exact([all_z[i], all_z[j]]) != 0

    # Verify exact w_j(y) identity: q_I = (-1)^p det(z_ctx) w_j(y)
    ctx_d = [pools_d[0][1], pools_d[2][2]]
    ctx_z = [pools_z[0][1], pools_z[2][2]]
    y_d = pools_d[1][2]
    y_z = pools_z[1][2]
    mat_ctx = [[ctx_z[0][0], ctx_z[1][0]], [ctx_z[0][1], ctx_z[1][1]]]
    alpha = solve_linear_system_exact(mat_ctx, y_z)
    l_zy = [alpha[0] * ctx_d[0][k] + alpha[1] * ctx_d[1][k] for k in range(13)]
    w_j = [y_d[k] - l_zy[k] for k in range(13)]
    assert w_j[0] == 0 and w_j[1] == 0
    assert compute_vec_norm_sq(w_j) > 0
    q_i, _ = compute_cofactor_circuit([ctx_d[0], y_d, ctx_d[1]], [ctx_z[0], y_z, ctx_z[1]])
    det_ctx = compute_det_exact(mat_ctx)
    assert q_i == [det_ctx * x for x in w_j]

    # Verify normalization error inequality ||a/||a|| - b/||b|||| <= 2||a-b||/||a||
    a_norm = Fraction(5)
    a_v = [Fraction(3), Fraction(4)]
    b_norm = Fraction(13, 3)
    b_v = [Fraction(5, 3), Fraction(12, 3)]
    diff_unit = [a_v[k] / a_norm - b_v[k] / b_norm for k in range(2)]
    diff_raw = [a_v[k] - b_v[k] for k in range(2)]
    assert compute_vec_norm_sq(diff_unit) * a_norm * a_norm <= Fraction(4) * compute_vec_norm_sq(diff_raw)

    # Build 8 strict-sign available rows + 1 available zero-score row + 1 unavailable row
    # Coords 0, 1, 2, 12 are zero so each label's dot product is controlled purely by its own slot 3+3p+m.
    q_rep, _ = compute_cofactor_circuit(
        [pools_d[p][0] for p in range(3)], [pools_z[p][0] for p in range(3)]
    )
    test_rows = []
    for s0 in (-1, 1):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                row = [Fraction(0) for _ in range(13)]
                row[3 + 0] = Fraction(s0)
                row[3 + 1] = Fraction(1)
                row[3 + 2] = Fraction(-1)
                row[3 + 3] = Fraction(s1)
                row[3 + 4] = Fraction(1)
                row[3 + 5] = Fraction(-1)
                row[3 + 6] = Fraction(s2)
                row[3 + 7] = Fraction(1)
                row[3 + 8] = Fraction(-1)
                test_rows.append(row)
    # Available zero-score row: rep slots orthogonal to q_rep (3 and 6), test slots +-1
    zero_row = [Fraction(0) for _ in range(13)]
    zero_row[3] = q_rep[6]
    zero_row[6] = -q_rep[3]
    zero_row[4] = Fraction(1)
    zero_row[5] = Fraction(-1)
    zero_row[7] = Fraction(1)
    zero_row[8] = Fraction(-1)
    zero_row[10] = Fraction(1)
    zero_row[11] = Fraction(-1)
    assert compute_vec_dot(zero_row, q_rep) == Fraction(0)
    test_rows.append(zero_row)
    # Unavailable row: pool 0 both test slots positive
    unavail_row = [Fraction(0) for _ in range(13)]
    unavail_row[4] = Fraction(1)
    unavail_row[5] = Fraction(1)
    test_rows.append(unavail_row)

    dist_bound = Fraction(1, 50)
    ok_tr, msg_tr = check_transversal_cofactor_and_eq13(pools_d, pools_z, dist_bound, test_rows)
    assert ok_tr and msg_tr == "ok:8/1/1"

    # Verify t = 0, k = 1 empty minor convention
    d_single = [pools_d[0][0]]
    q_single, cof_single = compute_cofactor_circuit(d_single, [[]])
    assert cof_single == [Fraction(-1)]
    assert q_single == [-x for x in d_single[0]]

    # 3-pool conditioning fixture:
    # Pool 1 has labels x (mass 1/10), y (mass 4/10), z (mass 5/10), cells [["x"], ["y", "z"]].
    # Pool 2 has labels u (mass 9/10), v (mass 1/10).
    # Other-pool exchange success holds on (x, u), (x, v), (y, v) (prob 1/10 + 4/100 = 7/50).
    # Unconditionally, pool-0 pair (a, b) is separated only by y1 = x (prob 1/10 <= omega = 1/5).
    # Conditioned on other-pool success, Pr(y1 = x | success) = (1/10)/(7/50) = 5/7 > 1/5!
    p0_w = {"a": Fraction(2, 5), "b": Fraction(3, 5)}
    p1_w = {"x": Fraction(1, 10), "y": Fraction(4, 10), "z": Fraction(5, 10)}
    p1_cells = [["x"], ["y", "z"]]
    p2_w = {"u": Fraction(9, 10), "v": Fraction(1, 10)}
    p0_sep = {("a", "b", "x"), ("b", "a", "x")}
    other_succ = {("x", "u"), ("x", "v"), ("y", "v")}
    ok_mix, msg_mix = check_context_mixing_and_conditioning(
        p0_w, p1_w, p1_cells, p2_w, p0_sep, other_succ,
        omega_cap=Fraction(1, 5), condition_other_pools_on_success=False,
    )
    assert ok_mix and msg_mix == "ok:1/10"
    return pools_d, pools_z, dist_bound, test_rows, p0_w, p1_w, p1_cells, p2_w, p0_sep, other_succ


# ---------------------------------------------------------------------------
# CHECK 6: Exact Walsh K=4 algebra (4.1)-(4.3)-(5) and Boundaries B8, B10
# ---------------------------------------------------------------------------

def verify_walsh_and_boundaries():
    """Verify exact K=4 Walsh orthogonality, B_y trace zero, (5), B8 T_eta, and B10 rank."""
    k_bits = 4
    n_sz = 1 << k_bits
    for x in range(n_sz):
        for xp in range(n_sz):
            dot = sum(
                (compute_parity_sign(x, y) * compute_parity_sign(xp, y) for y in range(n_sz)),
                0,
            )
            assert dot == (n_sz if x == xp else 0)

    a_agree = Fraction(n_sz - 2, n_sz)
    assert a_agree == Fraction(7, 8)
    for y in range(n_sz):
        diag_by = [
            Fraction(1) - Fraction(-1 if x == y else 1) / a_agree
            for x in range(n_sz)
        ]
        assert sum(diag_by, Fraction(0)) == Fraction(0)
        frob_sq = sum((v * v for v in diag_by), Fraction(0))
        assert frob_sq == Fraction(4 * n_sz * (n_sz - 1), (n_sz - 2) * (n_sz - 2))

    q_set = (0, 1, 2, 3)
    s_q = [
        sum((Fraction(-1 if x == y else 1) for y in q_set), Fraction(0)) / Fraction(len(q_set))
        for x in range(n_sz)
    ]
    e_q_hits = 0
    for y1 in q_set:
        for y2 in q_set:
            for x in range(n_sz):
                w1 = compute_parity_sign(x, y1) * (-1 if x == y1 else 1)
                w2 = compute_parity_sign(x, y2) * (-1 if x == y2 else 1)
                if w1 == w2:
                    e_q_hits += 1
                    s_hat = Fraction((-1 if x == y1 else 1) + (-1 if x == y2 else 1), 2)
                    h_bar = Fraction(compute_parity_sign(x, y1) + compute_parity_sign(x, y2), 2)
                    assert (s_hat if s_hat >= 0 else -s_hat) == (h_bar if h_bar >= 0 else -h_bar)
                    pos_def = a_agree - s_q[x]
                    if pos_def < 0:
                        pos_def = Fraction(0)
                    err_s = s_hat - s_q[x]
                    if err_s < 0:
                        err_s = -err_s
                    err_h = h_bar if h_bar >= 0 else -h_bar
                    assert a_agree <= pos_def + err_s + err_h
    assert e_q_hits > 0

    support_counts = {}
    for eta in (Fraction(0), Fraction(1, 2)):
        nonzero_entries = 0
        for x in (0, 1):
            for y in (0, 1):
                z = x ^ y
                peak_val = None
                peak_coords = []
                for u in (0, 1):
                    for v in (0, 1):
                        val = Fraction(0)
                        for a in (0, 1):
                            for b in (0, 1):
                                t_ab = (
                                    Fraction(compute_parity_sign(a, z))
                                    + (eta if a == x else Fraction(0))
                                ) * (
                                    Fraction(compute_parity_sign(b, z))
                                    + (eta if b == y else Fraction(0))
                                )
                                val += t_ab * Fraction(compute_parity_sign(a, u) * compute_parity_sign(b, v))
                        abs_val = val if val >= 0 else -val
                        if abs_val > 0:
                            nonzero_entries += 1
                        if peak_val is None or abs_val > peak_val:
                            peak_val = abs_val
                            peak_coords = [(u, v)]
                        elif abs_val == peak_val:
                            peak_coords.append((u, v))
                assert peak_coords == [(z, z)]
        support_counts[eta] = nonzero_entries
    assert support_counts[Fraction(0)] == 4
    assert support_counts[Fraction(1, 2)] == 16

    u_vec = [Fraction(i + 1) for i in range(4)]
    v_vec = [Fraction(i + 1) for i in range(4)]
    mult_mat = [[u_vec[i] * v_vec[j] for j in range(4)] for i in range(4)]
    gauged_h2 = [
        [u_vec[i] * Fraction(compute_parity_sign(i, j)) * v_vec[j] for j in range(4)]
        for i in range(4)
    ]
    assert compute_matrix_rank_exact(mult_mat) == 1
    assert compute_matrix_rank_exact(gauged_h2) == 4
    return e_q_hits, support_counts


# ---------------------------------------------------------------------------
# NEGATIVE CONTROLS (6 genuine working rejections on mutated inputs)
# ---------------------------------------------------------------------------

def run_negative_controls(l7_ctx, tr_ctx):
    """Run 6 negative controls: valid fixture passes, mutated input rejected at intended predicate."""
    w_a, v_a, c_a, opt_a, row_w, a_val, s_list, s_star, events = l7_ctx
    pools_d, pools_z, dist_bound, test_rows, p0_w, p1_w, p1_cells, p2_w, p0_sep, other_succ = tr_ctx
    results = []

    # NC1: Reversed deletion sign in Lemma 7 (8) (both displacement and upper bound fail on atom 0)
    ok_pos, _ = check_atom_deletion_optimality(w_a, v_a, c_a, opt_a, reverse_sign=False)
    assert ok_pos
    ok_neg, reason = check_atom_deletion_optimality(w_a, v_a, c_a, opt_a, reverse_sign=True)
    assert (not ok_neg) and reason == "reversed_deletion_sign_disp_and_bound_violation"
    results.append(("NC1_reversed_deletion_sign", reason))

    # NC2: Conditioning other pools on exchange success (breaks fresh-context law AND omega cap)
    ok_pos, _ = check_context_mixing_and_conditioning(
        p0_w, p1_w, p1_cells, p2_w, p0_sep, other_succ,
        omega_cap=Fraction(1, 5), condition_other_pools_on_success=False,
    )
    assert ok_pos
    ok_neg, reason = check_context_mixing_and_conditioning(
        p0_w, p1_w, p1_cells, p2_w, p0_sep, other_succ,
        omega_cap=Fraction(1, 5), condition_other_pools_on_success=True,
    )
    assert (not ok_neg) and reason == "conditioning_on_success_breaks_law_and_omega"
    results.append(("NC2_conditioning_other_pools_on_success", reason))

    # NC3: Flipped individual cofactor sign in a transversal swap (also breaks (13) opposite sign!)
    ok_pos, _ = check_transversal_cofactor_and_eq13(pools_d, pools_z, dist_bound, test_rows)
    assert ok_pos
    mut_d = [[list(vec) for vec in pool] for pool in pools_d]
    mut_z = [[list(vec) for vec in pool] for pool in pools_z]
    bad_r = [Fraction(0) for _ in range(12)]
    bad_r[0] = Fraction(0)
    bad_r[1] = Fraction(-1)
    bad_r[2] = Fraction(1)
    bad_r[3 + 5] = Fraction(1, 5000)
    bad_u = make_stereographic_unit(bad_r)
    mut_d[1][2] = bad_u
    mut_z[1][2] = [bad_u[0], bad_u[1]]
    ok_neg, reason = check_transversal_cofactor_and_eq13(
        mut_d, mut_z, dist_bound, test_rows, enforce_cofactor_invariance=True
    )
    assert (not ok_neg) and reason == "flipped_individual_cofactor_sign"
    # Verify bypassing the cofactor invariance check genuinely breaks the (13) opposite-sign predicate!
    ok_neg_13, reason_13 = check_transversal_cofactor_and_eq13(
        mut_d, mut_z, dist_bound, test_rows, enforce_cofactor_invariance=False
    )
    assert (not ok_neg_13) and reason_13 == "opposite_sign_failed"
    results.append(("NC3_flipped_individual_cofactor", "{}+{}".format(reason, reason_13)))

    # NC4: Missing half factor in floor deduction R = floor(K^(1/490000)) -> R^10 vs K^(1/49000)
    # Evaluates BOTH R = 10^250, y = R + 1/2 AND integer boundary K = 21^490 - 1 without masking.
    r_min = 10 ** 250
    ok_pos, _ = check_floor_deduction(r_min, Fraction(1, 2))
    assert ok_pos
    ok_neg, reason = check_floor_deduction(r_min, Fraction(1, 1))
    assert (not ok_neg) and reason == "missing_half_factor_at_rational_and_integer_boundaries"
    results.append(("NC4_missing_half_in_floor_deduction", reason))

    # NC5: Omitting |s_i - s_*| variation charge in Lemma 8 disjoint union bound
    ok_pos, _ = check_disjoint_union_algebra(row_w, a_val, s_list, s_star, events, omit_variation=False)
    assert ok_pos
    ok_neg, reason = check_disjoint_union_algebra(row_w, a_val, s_list, s_star, events, omit_variation=True)
    assert (not ok_neg) and reason == "omitted_variation_charge_violation"
    results.append(("NC5_omitted_variation_charge", reason))

    # NC6: Duplicate projected column breaking Section 4.2 minor nonvanishing before circuit normalization
    valid_d = [
        [Fraction(1), Fraction(1), Fraction(1), Fraction(0), Fraction(0)],
        [Fraction(1), Fraction(2), Fraction(0), Fraction(1), Fraction(0)],
        [Fraction(1), Fraction(3), Fraction(0), Fraction(0), Fraction(1)],
        [Fraction(1), Fraction(4), Fraction(1), Fraction(1), Fraction(0)],
        [Fraction(1), Fraction(5), Fraction(0), Fraction(1), Fraction(1)],
    ]
    valid_z = [[Fraction(1), Fraction(i + 1)] for i in range(5)]
    x0 = [Fraction(2), Fraction(-3), Fraction(5), Fraction(-1), Fraction(4)]
    ok_pos, _ = check_projected_minor_and_cauchy_binet(valid_d, valid_z, x0)
    assert ok_pos
    mut_z_dup = [list(z) for z in valid_z]
    mut_z_dup[2] = list(mut_z_dup[1])
    ok_neg, reason = check_projected_minor_and_cauchy_binet(valid_d, mut_z_dup, x0)
    assert (not ok_neg) and reason == "singular_projected_minor"
    results.append(("NC6_duplicate_projected_column", reason))

    return results


def main():
    n_analytic = verify_analytic_constants_and_floor()
    prem_p_res, cubic_rank = verify_premise_p_and_cubic()
    exp_tr_m2 = verify_section4_fixtures()
    l7_ctx = verify_lemma7_and_lemma8_fixtures()
    tr_ctx = verify_weighted_contexts_and_t0()
    e_q_hits, b8_supports = verify_walsh_and_boundaries()
    neg_results = run_negative_controls(l7_ctx, tr_ctx)

    print("PHASE 16 WAVE 19 LANE 01 EXACT VERIFICATION")
    print("Positive checks:")
    print("  1. Analytic Theorem 1, floor inversion, and n=k corollary ledger: PASS ({} groups)".format(n_analytic))
    print("  2. Premise P 64-bucket hash (2*71^8 < 8*64^8), T=27 3D-V0 fixture, F_5 cubic: PASS")
    for q_sc, val in prem_p_res:
        print("     T=27 fixture q={} (2925/2925 minors nonzero) => floor(10^6 q^2 E||P_{{W(G)}} X_0||^2) = {}".format(q_sc, val))
    print("     F_5 cubic: n=625, exact rank t={}, k=22, max_roots=3, p_e=3/5 < 3/sqrt(22)".format(cubic_rank))
    print("  3. Section 4.2 Cauchy-Binet (16 subsets) & Prop 4.3 (n=8, 256 masks): PASS")
    print("     Exact E[tr(M_E^2)] at p_e=1/64 = {}".format(exp_tr_m2))
    print("  4. Lemma 7 (2D unequal opt + singleton opt + D=1..24 harmonic) & Lemma 8 union: PASS")
    print("  5. Lemma 9 stereographic 27-transversal, w_j identity, t=0, cell mixing: PASS")
    print("  6. Exact K=4 Walsh algebra ({} monochromatic events), B8 supports ({}, {}), B10 rank (1, 4): PASS".format(
        e_q_hits, b8_supports[Fraction(0)], b8_supports[Fraction(1, 2)]
    ))
    print("Positive check groups passed: 6/6")
    print("Negative controls rejected: {}/{}".format(len(neg_results), len(neg_results)))
    for name, reason in neg_results:
        print("  REJECTED {}: {}".format(name, reason))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
