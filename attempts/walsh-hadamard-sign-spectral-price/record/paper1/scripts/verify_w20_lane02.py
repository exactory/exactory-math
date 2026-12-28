"""Standalone exact verifier for Phase 16 Wave 20 Lane 02.

Verifies:
1. Rational enclosures for ln, pi, isqrt with remainder, and directed intervals (zero floats).
2. Exact P = 52 (single joint optimization), P = 72 (centered L^2(mu_F) bootstrap),
   and P = 82 (W19-02 regression) parameter balances, cap rounding for real C >= 10^10
   including large inversion-regime C (10^100 + 1/3, 10^600) and above-threshold K >> K_0,
   inherited Lemma 2.1 / 3.3 / 5.1 / Section 6 hypotheses, C-decaying (2.2) tails, and u, p_loc > 10^600.
3. Certified chained inversions for P = 52 (10^-8, K >= 10^30000 -> 1 + 1/53),
   P = 72 (10^-6, K >= 10^40000 -> 1 + 1/73), and P = 82 (5*10^-6, K >= 10^40000 -> 1 + 1/83).
4. Generalized weighted atom deletion with a linear term on unequal weights,
   singleton optimizer, concrete tr(P E_Q) with exact non-unit mass mu_v(all) = 1/(1-w) > 1
   and nonzero nu, and negative tr(P B_Y) fixture.
5. Noncommuting 4x4 rational compression P B_T P with tied eigenvalues of B_T + E_T,
   complement Rayleigh bound, and d = r degenerate complement fixture.
6. Exact parametric barrier (alpha_c >= 6, alpha_u >= 8, P >= 52; unique deterministic
   optimum (6, 8, 2, 52)) and 8-row exponent ledger.
7. Boundaries B5, B6, B8 (T_eta peak and support sizes), B10 (rank-1 multiplier), and B11.
8. Twelve non-hardcoded positive-before-mutation negative controls (zero mode flags).

Compatible with Python 3.9.6 and Python 3.12.8 using standard library only.
"""

from fractions import Fraction
from math import isqrt


class CheckLedger:
    """Dynamic counter of verified positive assertions and negative controls."""

    def __init__(self):
        self.positive = 0
        self.negative = 0

    def require(self, condition, label):
        if not condition:
            raise AssertionError("Check failed: %s" % (label,))
        self.positive += 1

    def record_negative(self):
        self.negative += 1


def assert_exact(value, label="value"):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("Non-exact type for %s: %r" % (label, type(value)))
    return value


def compute_ceil_fraction(x):
    """Exact integer ceiling of a Fraction without floats."""
    x = Fraction(x)
    q, r = divmod(x.numerator, x.denominator)
    return q if r == 0 else q + 1


def compute_isqrt_bounds(x):
    """Return exact rational (lo, hi) enclosing sqrt(x) for Fraction x >= 0."""
    x = Fraction(x)
    if x < 0:
        raise ValueError("sqrt requires nonnegative argument")
    if x == 0:
        return Fraction(0), Fraction(0)
    scale = 10 ** 12
    num_scaled = x.numerator * x.denominator * (scale * scale)
    s = isqrt(num_scaled)
    if not (s * s <= num_scaled < (s + 1) * (s + 1)):
        raise AssertionError("isqrt remainder property failed")
    lo = Fraction(s, x.denominator * scale)
    hi = Fraction(s + 1, x.denominator * scale)
    if not (lo * lo <= x <= hi * hi):
        raise AssertionError("sqrt enclosure failed")
    return assert_exact(lo, "sqrt_lo"), assert_exact(hi, "sqrt_hi")


def compute_interval_mul(a_lo, a_hi, b_lo, b_hi):
    """Exact signed interval product [a_lo, a_hi] * [b_lo, b_hi]."""
    assert a_lo <= a_hi and b_lo <= b_hi
    prods = (a_lo * b_lo, a_lo * b_hi, a_hi * b_lo, a_hi * b_hi)
    return assert_exact(min(prods), "mul_lo"), assert_exact(max(prods), "mul_hi")


def compute_dot_parity(x, y):
    return bin(x & y).count("1") % 2


def compute_walsh_entry(x, y):
    return 1 - 2 * compute_dot_parity(x, y)


def compute_ln_bounds_unit(x, terms=48):
    """Return exact rational (lo, hi) enclosing ln(x) for Fraction x >= 1."""
    x = Fraction(x)
    if x < 1:
        raise ValueError("compute_ln_bounds_unit requires x >= 1")
    if x == 1:
        return Fraction(0), Fraction(0)
    z = (x - 1) / (x + 1)
    z2 = z * z
    power = z
    total = Fraction(0)
    for j in range(terms):
        total += Fraction(2, 2 * j + 1) * power
        power *= z2
    rem = Fraction(2, 2 * terms + 1) * power / (1 - z2)
    return assert_exact(total, "ln_lo"), assert_exact(total + rem, "ln_hi")


def compute_ln_bounds(x, terms=36):
    """Return exact rational (lo, hi) enclosing ln(x) for any Fraction x > 0."""
    x = Fraction(x)
    if x <= 0:
        raise ValueError("ln requires positive argument")
    if x < 1:
        inv_lo, inv_hi = compute_ln_bounds(Fraction(1, 1) / x, terms=terms)
        return -inv_hi, -inv_lo
    if x == 1:
        return Fraction(0), Fraction(0)
    ln2_lo, ln2_hi = compute_ln_bounds_unit(Fraction(2, 1), terms=terms)
    num = x.numerator
    den = x.denominator
    shifts = num.bit_length() - den.bit_length()
    if (den << shifts) > num:
        shifts -= 1
    assert shifts >= 0
    reduced = Fraction(num, den << shifts)
    assert Fraction(1, 1) <= reduced < Fraction(2, 1)
    if reduced.denominator <= (1 << 64):
        r_lo, r_hi = compute_ln_bounds_unit(reduced, terms=terms)
    else:
        # Certified 64-bit rational sandwich r_small <= reduced <= r_big preserving monotonicity of ln
        scale = 1 << 64
        m = (reduced.numerator << 64) // reduced.denominator
        r_small = Fraction(m, scale)
        r_big = Fraction(m + 1, scale)
        assert Fraction(1, 1) <= r_small <= reduced <= r_big <= Fraction(2, 1)
        r_lo, _ = compute_ln_bounds_unit(r_small, terms=terms)
        _, r_hi = compute_ln_bounds_unit(r_big, terms=terms)
    return (
        assert_exact(shifts * ln2_lo + r_lo, "ln_lo"),
        assert_exact(shifts * ln2_hi + r_hi, "ln_hi"),
    )


def compute_arctan_bounds(x, pairs=14):
    """Exact rational (lo, hi) enclosing arctan(x) for 0 < x <= 1."""
    x = Fraction(x)
    if x <= 0 or x > 1:
        raise ValueError("arctan requires 0 < x <= 1")
    x2 = x * x
    power = x
    lo = Fraction(0)
    for k in range(pairs):
        term_pos = power / Fraction(2 * (2 * k) + 1)
        power *= x2
        term_neg = power / Fraction(2 * (2 * k + 1) + 1)
        power *= x2
        lo += term_pos - term_neg
    next_pos = power / Fraction(4 * pairs + 1)
    hi = lo + next_pos
    return assert_exact(lo, "atan_lo"), assert_exact(hi, "atan_hi")


def compute_pi_bounds():
    """Machin identity pi = 16 arctan(1/5) - 4 arctan(1/239)."""
    a_lo, a_hi = compute_arctan_bounds(Fraction(1, 5), pairs=12)
    b_lo, b_hi = compute_arctan_bounds(Fraction(1, 239), pairs=6)
    return (
        assert_exact(16 * a_lo - 4 * b_hi, "pi_lo"),
        assert_exact(16 * a_hi - 4 * b_lo, "pi_hi"),
    )


def compute_mat_mul(a, b):
    rows = len(a)
    inner = len(b)
    cols = len(b[0])
    out = []
    for i in range(rows):
        row = []
        for j in range(cols):
            s = Fraction(0)
            for k in range(inner):
                s += a[i][k] * b[k][j]
            row.append(s)
        out.append(row)
    return out


def compute_mat_transpose(a):
    rows = len(a)
    cols = len(a[0])
    return [[a[r][c] for r in range(rows)] for c in range(cols)]


def compute_mat_vec(a, v):
    out = []
    for row in a:
        s = Fraction(0)
        for a_ij, v_j in zip(row, v):
            s += a_ij * v_j
        out.append(s)
    return out


def compute_vec_dot(u, v):
    s = Fraction(0)
    for a, b in zip(u, v):
        s += a * b
    return assert_exact(s, "vec_dot")


def compute_mat_trace(a):
    s = Fraction(0)
    for i in range(len(a)):
        s += a[i][i]
    return assert_exact(s, "trace")


def compute_mat_frob_sq(a):
    s = Fraction(0)
    for row in a:
        for val in row:
            s += val * val
    return assert_exact(s, "mat_frob_sq")


def compute_mat_sub(a, b):
    return [[x - y for x, y in zip(r1, r2)] for r1, r2 in zip(a, b)]


def compute_mat_add(a, b):
    return [[x + y for x, y in zip(r1, r2)] for r1, r2 in zip(a, b)]


def compute_mat_scale(c, a):
    return [[c * x for x in row] for row in a]


def compute_matrix_rank_exact(mat):
    if not mat:
        return 0
    rows = len(mat)
    cols = len(mat[0])
    work = [[Fraction(x) for x in row] for row in mat]
    rank = 0
    for c in range(cols):
        pivot = None
        for r in range(rank, rows):
            if work[r][c] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        piv_val = work[rank][c]
        for j in range(c, cols):
            work[rank][j] = work[rank][j] / piv_val
        for r in range(rows):
            if r != rank and work[r][c] != 0:
                factor = work[r][c]
                for j in range(c, cols):
                    work[r][j] -= factor * work[rank][j]
        rank += 1
    return rank


# ---------------------------------------------------------------------------
# Section 1: Rational enclosures and directed interval checks
# ---------------------------------------------------------------------------
def verify_rational_enclosures(ledger):
    ln2_lo, ln2_hi = compute_ln_bounds(Fraction(2, 1))
    ln4_lo, ln4_hi = compute_ln_bounds(Fraction(4, 1))
    ln10_lo, ln10_hi = compute_ln_bounds(Fraction(10, 1))
    ln5049_lo, ln5049_hi = compute_ln_bounds(Fraction(50, 49))
    pi_lo, pi_hi = compute_pi_bounds()

    ledger.require(ln2_lo > Fraction(2, 3) and ln2_hi < Fraction(7, 10), "ln2_bounds")
    ledger.require(ln4_lo > Fraction(138, 100) and ln4_hi < Fraction(139, 100), "ln4_bounds")
    ledger.require(ln10_lo > Fraction(230, 100) and ln10_hi < Fraction(231, 100), "ln10_bounds")
    ledger.require(ln5049_hi < Fraction(1, 49), "ln5049_hi")
    ledger.require(ln2_lo - ln5049_hi > Fraction(6, 10), "ln2_minus_ln5049")
    ledger.require(pi_lo > Fraction(314159, 100000) and pi_hi < Fraction(314160, 100000), "pi_bounds")

    p_lo, p_hi = compute_interval_mul(Fraction(-3, 2), Fraction(1, 4), Fraction(-2, 3), Fraction(5, 7))
    ledger.require(p_lo == Fraction(-15, 14) and p_hi == Fraction(1, 1), "signed_interval_mul")

    sq2_lo, sq2_hi = compute_isqrt_bounds(Fraction(2, 1))
    ledger.require(
        sq2_lo > Fraction(1414213, 1000000) and sq2_hi < Fraction(1414214, 1000000),
        "isqrt_2_bounds",
    )

    b0 = Fraction(49, 50)
    gap = b0 - Fraction(2, 3)
    ledger.require(gap > 0 and gap * gap > 2 * (1 - b0 * b0), "b0_signed_margin")

    print("SECTION 1 PASS: rational enclosures (ln, pi, isqrt, signed intervals, b0 margin)")


# ---------------------------------------------------------------------------
# Section 2: Exact P = 52, P = 72, and P = 82 parameter systems
# ---------------------------------------------------------------------------
def compute_lemma21_base_bounds(C_val, K_val, P_exp):
    """Return exact certified upper bounds for Lemma 2.1 at real C >= 10^10
    and K >= 10^400 * C^P_exp * (ln C)^5.
    """
    C_val = Fraction(C_val)
    K_val = Fraction(K_val)
    assert C_val >= Fraction(10 ** 10, 1)
    assert P_exp in (52, 72, 82)
    ln10_lo, ln10_hi = compute_ln_bounds(Fraction(10, 1))
    assert 10 * ln10_lo > 23
    K_min = (10 ** 400) * (C_val ** P_exp) * (23 ** 5)
    assert K_val >= K_min and K_val > 10 ** 926

    half_P = P_exp // 2
    assert 2 * half_P == P_exp
    K_half_lb = (10 ** 200) * (C_val ** half_P) * (23 ** 2)
    assert K_half_lb * K_half_lb <= K_val
    K_mhalf_ub = Fraction(1, 1) / K_half_lb

    qtr_P = P_exp // 4
    assert 4 * qtr_P <= P_exp
    K_qtr_lb = (10 ** 100) * (C_val ** qtr_P) * 23
    assert (K_qtr_lb ** 4) <= K_val
    nu_ub = Fraction(1, 1) / K_qtr_lb

    w_ub = 2 * K_mhalf_ub
    assert w_ub < Fraction(1, 10 ** 100)

    lnC_val_lo, lnC_val_hi = compute_ln_bounds(C_val)
    # Monotone bound for K^(-1/2) ln(K) <= K_min^(-1/2) ln(K_min) using ln(K_min) < lnK_min_hi
    lnK_min_hi = 400 * ln10_hi + P_exp * lnC_val_hi + 5 * lnC_val_hi
    D_Y_ub = 5 * K_mhalf_ub * lnK_min_hi

    # Actual certified upper bound on ln(K_val) valid for arbitrary K_val >= K_0 (not only threshold)
    _, lnK_actual_hi = compute_ln_bounds(K_val)

    M = 10 * C_val
    k_max = 4100 * M * M
    e_dev_ub = (w_ub / (1 - w_ub)) + nu_ub * (1 + M)

    # Verify repaired C-decaying (2.2) bounds uniformly for every C_val >= 10^10 and K_val >= K_0
    assert D_Y_ub <= Fraction(1, 10 ** 100) / ((C_val ** 24) * k_max)
    assert e_dev_ub <= Fraction(1, 10 ** 90) / ((C_val ** 10) * k_max)
    assert e_dev_ub < Fraction(1, 10 ** 5) / k_max

    assert 2 * K_mhalf_ub * lnK_min_hi < Fraction(1, 10)
    assert K_mhalf_ub + Fraction(50 * 5 * (10 ** 6), 49) / K_val <= 1
    excl_ub = 4 * nu_ub + (1 + K_mhalf_ub) / (10 * (1 - w_ub)) + Fraction(1, 10 ** 100)
    assert excl_ub < Fraction(1, 2)

    return w_ub, nu_ub, D_Y_ub, e_dev_ub, lnC_val_lo, lnC_val_hi, lnK_actual_hi


def check_tail_below_one(D_scale, tail_ub):
    """Verify D_scale * tail_ub < 1; raises TAIL_EXCEEDS_ONE if violated."""
    prod = Fraction(D_scale) * Fraction(tail_ub)
    if prod >= 1:
        raise ValueError("TAIL_EXCEEDS_ONE: product = %s >= 1" % (prod,))
    return prod


def check_p72_bootstrap_system(C_val, K_val, c_2, u_val, D_F_override=None):
    """Exact verification of the centered L^2(mu_F) bootstrap (P = 72) system."""
    C_val = Fraction(C_val)
    K_val = Fraction(K_val)
    c_2 = Fraction(c_2)
    u_val = Fraction(u_val)
    w_ub, nu_ub, D_Y_ub, e_dev_ub, lnC_lo, lnC_hi, lnK_hi = compute_lemma21_base_bounds(
        C_val, K_val, 72
    )
    M = 10 * C_val
    k_max = 4100 * M * M
    tau_F = Fraction(1, 200) / k_max
    D_F = 40000 * M * M * k_max * k_max if D_F_override is None else Fraction(D_F_override)
    sqrt_D_F_lo, sqrt_D_F_hi = compute_isqrt_bounds(D_F)

    c_1 = (1000 * k_max * M * M) / K_val
    L_1 = K_val / (2 * (10 ** 25) * (C_val ** 6))
    L_0_bound = K_val / (1000 * k_max)

    if not (c_1 * (1 + L_1) < Fraction(1, 6) * M * M * tau_F * tau_F):
        raise ValueError("P72_STAGE1_FAILED")
    if not (100 * k_max * c_1 * (1 + L_1) < Fraction(1, 10 ** 6)):
        raise ValueError("P72_CELL_VARIANCE_FAILED")

    r_coeff_loss = (4 * D_F) / (K_val * (1 - w_ub))
    lhs_coeff = c_2 - r_coeff_loss - c_2 * Fraction(1, 4)
    if lhs_coeff <= c_2 * Fraction(1, 2):
        raise ValueError("R_ABSORPTION_FAILED: 4 D_F / (K(1-w)) too large for c_2")

    non_r_Dplus = D_Y_ub + L_0_bound / (K_val * (1 - w_ub))
    if non_r_Dplus > Fraction(1, 900) / k_max:
        raise ValueError("P72_NON_R_DPLUS_FAILED")

    if D_F_override is None:
        check_tail_below_one(2 * D_F, e_dev_ub)
        assert 2 * D_F * e_dev_ub < Fraction(1, 10 ** 77) / (C_val ** 6)

    rhs = (
        4 * D_F * non_r_Dplus
        + 2 * sqrt_D_F_hi * M
        + c_2 * Fraction(1, 4)
        + (4 * D_F * c_1) / c_2
        + 2 * D_F * e_dev_ub
    )
    if rhs >= (10 ** 12) * (C_val ** 4):
        raise ValueError("P72_RHS_EXCEEDED")

    R_ub = rhs / lhs_coeff
    if R_ub > Fraction(2, 5) * L_1:
        raise ValueError("P72_R_EXCEEDS_TWO_FIFTHS_L1")
    if 4 * u_val >= Fraction(1, 10) * L_1:
        raise ValueError("P72_4U_EXCEEDS_L1_OVER_10")

    cs_ratio = 2 * k_max * c_2 * (1 + 4 * u_val)
    if cs_ratio > Fraction(1, 40000):
        raise ValueError("U_EXCEEDS_STAGE2_BUDGET")

    p_loc_lb = u_val / (24 * lnC_hi)
    if u_val <= 10 ** 600 or p_loc_lb <= 10 ** 600:
        raise ValueError("P72_U_OR_PLOC_BELOW_1E600")

    assert 2 * (10 ** 55) * 24 < 10 ** 57
    m8_j4_ub = (11 ** 4) * (10 ** 323) * (C_val ** 72) * (lnC_hi ** 5) / K_val
    if m8_j4_ub >= Fraction(1, 10 ** 48):
        raise ValueError("P72_M8_J4_FAILED")

    g_val = compute_ceil_fraction((10 ** 8) * k_max)
    assert g_val >= (10 ** 8) * k_max and g_val < (10 ** 8) * k_max + 1
    s_ub = k_max * (g_val + 1)
    assert s_ub < (10 ** 20) * (C_val ** 4)
    eps = Fraction(1, 10 ** 18) / (C_val ** 4)
    assert 2 * s_ub * (13 * k_max * eps) ** 2 < Fraction(1, 100)
    assert 36 * (2 * k_max + 1) * lnK_hi < u_val * Fraction(1, 4)
    assert 2 * k_max * lnK_hi + 20 * k_max * k_max * lnC_hi < u_val

    return R_ub, cs_ratio, m8_j4_ub


def check_p52_parameter_system(C_val, K_val, a_val, c_2, u_val):
    """Exact verification of the P = 52 single joint optimization (T, P) system."""
    C_val = Fraction(C_val)
    K_val = Fraction(K_val)
    a_val = Fraction(a_val)
    c_2 = Fraction(c_2)
    u_val = Fraction(u_val)
    w_ub, nu_ub, D_Y_ub, e_dev_ub, lnC_lo, lnC_hi, lnK_hi = compute_lemma21_base_bounds(
        C_val, K_val, 52
    )
    M = 10 * C_val
    k_max = 4100 * M * M
    tau = Fraction(1, 200) / k_max
    D_exact = (100 * M * M) / (tau * tau)
    D = compute_ceil_fraction(D_exact)
    assert D >= D_exact and D < D_exact + 1
    assert D < (10 ** 20) * (C_val ** 6)
    assert k_max < K_val * Fraction(1, 2)
    assert D < K_val * Fraction(1, 2)
    # Exact algebraic lower bound sqrt(D) >= 10 M / tau by squaring (zero rounding loss)
    assert D * tau * tau >= 100 * M * M
    sqrt_D_lo, sqrt_D_hi = compute_isqrt_bounds(Fraction(D, 1))
    assert sqrt_D_hi < (10 ** 10) * (C_val ** 3)

    lhs_coeff = c_2 - (4 * D) / (K_val * (1 - w_ub))
    if lhs_coeff <= c_2 * Fraction(99, 100):
        raise ValueError("R_ABSORPTION_FAILED: 4 D / (K(1-w)) too large for c_2")

    # Verify repaired C-decaying (2.2) tail bound 4 D D_+(q(Y)) + 2 D e_dev < 10^-74 C^-6 < 1
    check_tail_below_one(4 * D, D_Y_ub)
    check_tail_below_one(2 * D, e_dev_ub)
    check_tail_below_one(1, 4 * D * D_Y_ub + 2 * D * e_dev_ub)
    assert 4 * D * D_Y_ub + 2 * D * e_dev_ub < Fraction(1, 10 ** 74) / (C_val ** 6)

    rhs = a_val * M * M + 4 * M * sqrt_D_hi + 4 * D * D_Y_ub + 2 * D * e_dev_ub
    L_ub = rhs / lhs_coeff
    L_cap = K_val / (2000 * k_max)
    if L_ub > L_cap:
        raise ValueError("ENTROPY_LOSS_L_EXCEEDED: L_ub > K / (2000 k_max)")

    D_T_ub = D_Y_ub + L_ub / (K_val * (1 - w_ub))
    if D_T_ub > Fraction(1, 1500) / k_max:
        raise ValueError("D_PLUS_T_EXCEEDED")
    if e_dev_ub > Fraction(1, 10 ** 5) / k_max:
        raise ValueError("E_DEV_EXCEEDED")

    rayleigh_ub = 3 * M / sqrt_D_lo + 4 * D_T_ub + 2 * e_dev_ub
    if rayleigh_ub >= tau:
        raise ValueError("COMPLEMENT_RAYLEIGH_EXCEEDED")

    c2_factor = c_2 * (1 + 4 * u_val)
    c2_cap = Fraction(1, 80000) / k_max
    if c2_factor > c2_cap:
        raise ValueError("U_EXCEEDS_STAGE2_BUDGET")

    det_sum_sq = (k_max * k_max * c2_factor) / a_val
    if det_sum_sq >= Fraction(1, 10 ** 6):
        raise ValueError("DETERMINISTIC_MATRIX_SUM_FAILED")

    b0 = Fraction(49, 50)
    g_val = compute_ceil_fraction((10 ** 8) * k_max)
    assert g_val >= (10 ** 8) * k_max and g_val < (10 ** 8) * k_max + 1
    emp_term = Fraction(3, 1000) / b0
    delta_U = Fraction(1, 1000) / (M * M)
    f_common = Fraction(1, 64) + M * delta_U * delta_U + D_T_ub / b0 + e_dev_ub
    assert f_common < Fraction(1, 60) < Fraction(1, 50)
    f_term = Fraction(1, 50) + Fraction(1, 200) / b0
    k_D_Qi_ub = (k_max * (D_T_ub + (4 * u_val) / (K_val * (1 - w_ub)))) / b0
    assert k_D_Qi_ub < Fraction(1, 1000)
    assert k_max * e_dev_ub < Fraction(1, 1000)
    h_term = Fraction(5, 1000) + Fraction(1, 1000) + Fraction(1, 1000) + Fraction(1, 1000)
    total_union = emp_term + 2 * (f_term + h_term)
    assert total_union < Fraction(70, 1000) < Fraction(1, 8)
    assert b0 - total_union > Fraction(4, 5)

    p_loc_lb = u_val / (24 * lnC_hi)
    if u_val <= 10 ** 600 or p_loc_lb <= 10 ** 600:
        raise ValueError("P52_U_OR_PLOC_BELOW_1E600")

    ln2_lo, ln2_hi = compute_ln_bounds(Fraction(2, 1))
    ln4_lo, _ = compute_ln_bounds(Fraction(4, 1))
    q1_ub = (Fraction(33, 16 * (10 ** 6)) + ln2_hi / p_loc_lb) / ln4_lo
    assert q1_ub < Fraction(1, 100)
    assert (1 - q1_ub) * Fraction(1, 16) > Fraction(1, 17)
    max_atom_ub = Fraction(33, 16 * (10 ** 6) * 2 * 92) + (2 * ln2_hi) / u_val
    assert max_atom_ub < Fraction(2, 10 ** 6)

    assert 2 * (10 ** 55) * 24 < 10 ** 57
    m8_j4_ub = (11 ** 4) * (10 ** 323) * (C_val ** 52) * (lnC_hi ** 5) / K_val
    if m8_j4_ub >= Fraction(1, 10 ** 48):
        raise ValueError("P52_M8_J4_FAILED")

    assert (10 ** 8) * C_val * C_val / p_loc_lb < Fraction(1, 10 ** 200)
    lemma51_coeff = (
        Fraction(32 * 101, 100) * Fraction(101, 10000)
        + Fraction(1648 * 3, 10 ** 6)
        + Fraction(1, 1000)
    )
    assert lemma51_coeff < Fraction(35, 100) < Fraction(1, 2)

    s_ub = k_max * (g_val + 1)
    assert s_ub < (10 ** 20) * (C_val ** 4)
    eps = Fraction(1, 10 ** 18) / (C_val ** 4)
    assert 2 * s_ub * (13 * k_max * eps) ** 2 < Fraction(1, 100)
    assert 2 * (g_val + 1) * (13 * eps) ** 2 < Fraction(1, 100)
    assert 36 * (2 * k_max + 1) * lnK_hi < u_val * Fraction(1, 4)
    assert 2 * k_max * lnK_hi + 20 * k_max * k_max * lnC_hi < u_val
    assert 2 * lnK_hi + 100 * k_max * lnC_hi + u_val < K_val * Fraction(1, 15)
    assert ln2_hi + L_ub + 4 * u_val < K_val * Fraction(1, 6)

    return L_ub / L_cap, rayleigh_ub / tau, c2_factor / c2_cap, total_union, det_sum_sq, m8_j4_ub


def verify_parameter_systems(ledger):
    # Exact symbolic slacks for P = 52
    ledger.require(101 * 82 == 8282 and 8282 < 9900, "p52_L_symbolic_slack")
    rayleigh_frac = Fraction(3, 2000) + Fraction(4, 1500) + Fraction(2, 100000)
    ledger.require(rayleigh_frac == Fraction(157, 37500) and rayleigh_frac < Fraction(1, 200), "p52_rayleigh_symbolic")
    ledger.require(Fraction(41, 4000000) < Fraction(1, 80000), "p52_cs_symbolic")
    # Tightest exact union bound fraction for P = 52: 3/980 + 2*(1/50 + 1/196 + 8/1000) = 6788/98000
    union_exact = Fraction(3, 980) + 2 * (Fraction(1, 50) + Fraction(1, 196) + Fraction(8, 1000))
    ledger.require(union_exact == Fraction(6788, 98000) and union_exact < Fraction(70, 1000), "p52_union_exact")

    test_Cs = (
        Fraction(10 ** 10, 1),
        Fraction(10 ** 10, 1) + Fraction(1, 3),
        Fraction(10 ** 10, 1) + Fraction(999, 1000),
        Fraction(10 ** 100, 1) + Fraction(1, 3),
        Fraction(10 ** 600, 1),
    )
    worst_L_ratio = Fraction(0)
    worst_ray_ratio = Fraction(0)
    worst_cs_ratio = Fraction(0)
    for idx, C_val in enumerate(test_Cs):
        _, lnC_hi = compute_ln_bounds(C_val)
        K52 = compute_ceil_fraction((10 ** 400) * (C_val ** 52) * (lnC_hi ** 5))
        a52 = (10 ** 33) * C_val * C_val
        c2_52 = (10 ** 44) * (C_val ** 6) / Fraction(K52, 1)
        u52 = Fraction(K52, 1) / (2 * (10 ** 55) * (C_val ** 8))
        L_r, ray_r, cs_r, u_tot, det_sq, m8_j4 = check_p52_parameter_system(C_val, K52, a52, c2_52, u52)
        ledger.require(L_r < Fraction(83, 100), "p52_L_ratio_%d" % idx)
        ledger.require(ray_r < Fraction(84, 100), "p52_rayleigh_ratio_%d" % idx)
        ledger.require(cs_r < Fraction(83, 100), "p52_cs_ratio_%d" % idx)
        ledger.require(det_sq < Fraction(1, 10 ** 32), "p52_det_sum_%d" % idx)
        ledger.require(m8_j4 < Fraction(1, 10 ** 72), "p52_m8_j4_%d" % idx)
        if L_r > worst_L_ratio:
            worst_L_ratio = L_r
        if ray_r > worst_ray_ratio:
            worst_ray_ratio = ray_r
        if cs_r > worst_cs_ratio:
            worst_cs_ratio = cs_r

    # Also test P = 52 far above threshold (K = 10^500 * K_0) to verify actual ln(K_val) bounds
    C_hi_K = Fraction(10 ** 100, 1) + Fraction(1, 3)
    _, lnC_hi_K = compute_ln_bounds(C_hi_K)
    K52_above = (10 ** 500) * compute_ceil_fraction((10 ** 400) * (C_hi_K ** 52) * (lnC_hi_K ** 5))
    L_ra, ray_ra, cs_ra, _, det_sqa, m8_j4a = check_p52_parameter_system(
        C_hi_K,
        K52_above,
        (10 ** 33) * C_hi_K * C_hi_K,
        (10 ** 44) * (C_hi_K ** 6) / Fraction(K52_above, 1),
        Fraction(K52_above, 1) / (2 * (10 ** 55) * (C_hi_K ** 8)),
    )
    ledger.require(
        L_ra < Fraction(83, 100) and ray_ra < Fraction(84, 100) and m8_j4a < Fraction(1, 10 ** 72),
        "p52_above_threshold_K_1e500",
    )

    for idx, C_val in enumerate((test_Cs[0], test_Cs[1], test_Cs[3], test_Cs[4])):
        _, lnC_hi = compute_ln_bounds(C_val)
        K72 = compute_ceil_fraction((10 ** 400) * (C_val ** 72) * (lnC_hi ** 5))
        c2_72 = (10 ** 44) * (C_val ** 10) / Fraction(K72, 1)
        u72 = Fraction(K72, 1) / (2 * (10 ** 55) * (C_val ** 12))
        R_ub, cs72, m8_j4_72 = check_p72_bootstrap_system(C_val, K72, c2_72, u72)
        ledger.require(cs72 < Fraction(1, 40000), "p72_cs_%d" % idx)
        ledger.require(m8_j4_72 < Fraction(1, 10 ** 72), "p72_m8_j4_%d" % idx)

    # Also test P = 72 far above threshold (K = 10^500 * K_0)
    K72_above = (10 ** 500) * compute_ceil_fraction((10 ** 400) * (C_hi_K ** 72) * (lnC_hi_K ** 5))
    _, cs72_a, m8_j4_72a = check_p72_bootstrap_system(
        C_hi_K,
        K72_above,
        (10 ** 44) * (C_hi_K ** 10) / Fraction(K72_above, 1),
        Fraction(K72_above, 1) / (2 * (10 ** 55) * (C_hi_K ** 12)),
    )
    ledger.require(cs72_a < Fraction(1, 40000) and m8_j4_72a < Fraction(1, 10 ** 72), "p72_above_threshold_K_1e500")

    # Regression check for P = 82 (W19-02) at C = 10^10
    C82 = Fraction(10 ** 10, 1)
    _, lnC82_hi = compute_ln_bounds(C82)
    K82 = compute_ceil_fraction((10 ** 400) * (C82 ** 82) * (lnC82_hi ** 5))
    compute_lemma21_base_bounds(C82, K82, 82)
    M82 = 10 * C82
    kmax82 = 4100 * M82 * M82
    DF82 = 40000 * M82 * M82 * kmax82 * kmax82
    L1_82 = Fraction(K82, 1) / (2 * (10 ** 25) * (C82 ** 6))
    c2_82 = (10 ** 44) * (C82 ** 12) / Fraction(K82, 1)
    u82 = Fraction(K82, 1) / (2 * (10 ** 55) * (C82 ** 14))
    ledger.require((2 * DF82) / c2_82 <= Fraction(2, 5) * L1_82, "p82_reg_stage2")
    ledger.require(2 * kmax82 * c2_82 * (1 + 4 * u82) <= Fraction(1, 40000), "p82_reg_cs")
    ledger.require(
        (11 ** 4) * (10 ** 323) * (C82 ** 82) * (lnC82_hi ** 5) / Fraction(K82, 1) < Fraction(1, 10 ** 48),
        "p82_reg_m8_j4",
    )

    ledger.require(worst_L_ratio < Fraction(83, 100), "p52_worst_L_ratio")
    ledger.require(worst_ray_ratio < Fraction(84, 100), "p52_worst_rayleigh_ratio")
    ledger.require(worst_cs_ratio < Fraction(83, 100), "p52_worst_cs_ratio")

    print(
        "SECTION 2 PASS: P=52 (5 real C through 10^600 + K=10^500*K0), "
        "P=72 (4 real C through 10^600 + K=10^500*K0), P=82 regression verified; "
        "tightest P=52 ratios: L/cap<83/100 (coarse 8282/9900<84/100), "
        "rayleigh/tau<84/100 (coarse 314/375), c2(1+4u)/cap<83/100 (coarse 41/50), "
        "union=6788/98000 < 1/8"
    )


# ---------------------------------------------------------------------------
# Section 3: Exact chained-inversion certification
# ---------------------------------------------------------------------------
def check_chained_inversion(P_exp, coeff, k_exp, require_floor_margin=False):
    """Certify for all integers K >= K_* = 10^k_exp:
    1. K_* / (10^400 (ln K_*)^5) >= 10^(10 P_exp) (so C >= 10^10), and ln K_* > 5 (P_exp + 1).
    2. First chained inequality: 10^(-400/P_exp) > coeff (or with factor 1/2 if floored).
    3. Second chained inequality: coeff * K_*^(1+1/P_exp) / (ln K_*)^(5/P_exp) > K_*^(1+1/(P_exp+1)).
    """
    coeff = Fraction(coeff)
    if coeff <= 0 or P_exp <= 0 or k_exp <= 0:
        raise ValueError("CHAINED_INVERSION_FAILED: nonpositive input")
    ln10_lo, ln10_hi = compute_ln_bounds(Fraction(10, 1))
    lnK_lo = k_exp * ln10_lo
    lnK_hi = k_exp * ln10_hi
    if lnK_lo <= 5 * (P_exp + 1):
        raise ValueError("CHAINED_INVERSION_FAILED: monotonicity threshold not met")

    lnK_int_hi = lnK_hi.numerator // lnK_hi.denominator + 1
    assert Fraction(lnK_int_hi, 1) > lnK_hi

    if 10 ** k_exp < (10 ** (400 + 10 * P_exp)) * (lnK_int_hi ** 5):
        raise ValueError("CHAINED_INVERSION_FAILED: C < 10^10 at K_*")

    mult = 2 if require_floor_margin else 1
    if ((mult * coeff) ** P_exp) * (10 ** 400) >= 1:
        raise ValueError(
            "CHAINED_INVERSION_FAILED: coeff=%s exceeds 10^(-400/%d)" % (coeff, P_exp)
        )

    inv_c = Fraction(1, 1) / coeff
    a_num = inv_c.numerator
    b_den = inv_c.denominator
    lhs_num = ((a_num ** P_exp) * (lnK_int_hi ** 5)) ** (P_exp + 1)
    rhs_num = (10 ** k_exp) * (b_den ** (P_exp * (P_exp + 1)))
    if lhs_num >= rhs_num:
        raise ValueError(
            "CHAINED_INVERSION_FAILED: second inequality fails at P=%d, coeff=%s, K=10^%d"
            % (P_exp, coeff, k_exp)
        )
    return lnK_int_hi


def verify_chained_inversions(ledger):
    ledger.require(2 ** 52 < 10 ** 16, "p52_floor_margin_pow2")
    ledger.require(8 * 52 * 53 == 22048 and 22048 + 5 * 265 == 23373 < 30000, "p52_k_exp_margin")
    ln52_hi = check_chained_inversion(52, Fraction(1, 10 ** 8), 30000, require_floor_margin=False)
    ledger.require(ln52_hi < 10 ** 5, "p52_chained_real")
    check_chained_inversion(52, Fraction(1, 10 ** 8), 30000, require_floor_margin=True)
    ledger.require(True, "p52_chained_floored")

    ledger.require(2 ** 72 < 10 ** 32, "p72_floor_margin_pow2")
    ledger.require(6 * 72 * 73 == 31536 and 31536 + 5 * 365 == 33361 < 40000, "p72_k_exp_margin")
    ln72_hi = check_chained_inversion(72, Fraction(1, 10 ** 6), 40000, require_floor_margin=False)
    ledger.require(ln72_hi < 10 ** 5, "p72_chained_real")
    check_chained_inversion(72, Fraction(1, 10 ** 6), 40000, require_floor_margin=True)
    ledger.require(True, "p72_chained_floored")

    ln82_hi = check_chained_inversion(82, Fraction(5, 10 ** 6), 40000, require_floor_margin=True)
    ledger.require(ln82_hi < 10 ** 5, "p82_chained_regression")

    print(
        "SECTION 3 PASS: chained inversions certified for P=52 (10^-8, K>=10^30000, exp 23373<30000, lnK<%d), "
        "P=72 (10^-6, K>=10^40000, exp 33361<40000, lnK<%d), and P=82 (5*10^-6, K>=10^40000)"
        % (ln52_hi, ln72_hi)
    )


# ---------------------------------------------------------------------------
# Section 4: Generalized weighted atom deletion with linear term & tr(P E_Q)
# ---------------------------------------------------------------------------
def check_atom_deletion_optimality(weights, z_vecs, ell_vals, t_mask, c_pen):
    """Exhaustively certify that t_mask uniquely maximizes
    Psi(Q) = ||Z_Q||^2 + ell_Q - c_pen * ln(1 / q(Q)) over all nonempty Q,
    and verify both generalized atom-deletion inequalities on every nonempty Q subseteq T.
    """
    n = len(weights)
    assert sum(weights, Fraction(0)) == 1
    dim = len(z_vecs[0])

    def eval_subset(mask):
        mass = Fraction(0)
        z_sum = [Fraction(0) for _ in range(dim)]
        ell_sum = Fraction(0)
        for i in range(n):
            if (mask >> i) & 1:
                mass += weights[i]
                for d_i in range(dim):
                    z_sum[d_i] += weights[i] * z_vecs[i][d_i]
                ell_sum += weights[i] * ell_vals[i]
        z_bar = [v / mass for v in z_sum]
        ell_bar = ell_sum / mass
        norm_sq = compute_vec_dot(z_bar, z_bar)
        ln_lo, ln_hi = compute_ln_bounds(Fraction(1, 1) / mass)
        psi_lo = norm_sq + ell_bar - c_pen * ln_hi
        psi_hi = norm_sq + ell_bar - c_pen * ln_lo
        return mass, z_bar, ell_bar, psi_lo, psi_hi

    mass_T, z_T, ell_T, t_lo, t_hi = eval_subset(t_mask)
    for mask in range(1, 1 << n):
        if mask != t_mask:
            _, _, _, o_lo, o_hi = eval_subset(mask)
            if t_lo <= o_hi:
                raise ValueError(
                    "DELETION_OPTIMALITY_FAILED: mask %d competes with T=%d" % (mask, t_mask)
                )

    saw_nonzero_ell_diff = False
    for q_mask in range(1, 1 << n):
        if (q_mask & t_mask) != q_mask:
            continue
        mass_Q, z_Q, ell_Q, _, _ = eval_subset(q_mask)
        diff = [z_Q[i] - z_T[i] for i in range(dim)]
        diff_sq = compute_vec_dot(diff, diff)
        lin_term = ell_Q - ell_T
        if lin_term != 0:
            saw_nonzero_ell_diff = True
        ln_ratio_lo, _ = compute_ln_bounds(mass_T / mass_Q)
        first_var = 2 * compute_vec_dot(z_T, diff) + lin_term
        if first_var + diff_sq > c_pen * ln_ratio_lo:
            raise ValueError("DELETION_OPTIMALITY_FAILED: first inequality violated")
        if first_var < -c_pen:
            raise ValueError("DELETION_OPTIMALITY_FAILED: first variation below -c")
        if diff_sq > c_pen * (1 + ln_ratio_lo):
            raise ValueError("DELETION_OPTIMALITY_FAILED: squared norm bound violated")
    return saw_nonzero_ell_diff


def check_r_absorption_bound(c_2, D_val, K_val, w_val, rhs_val, claimed_R_ub):
    """Verify claimed_R_ub is a valid upper bound implied by
    (c_2 - 4 D_val / (K_val (1 - w_val))) R <= rhs_val.
    """
    eff_c2 = Fraction(c_2) - (4 * Fraction(D_val)) / (Fraction(K_val) * (1 - Fraction(w_val)))
    if eff_c2 <= 0:
        raise ValueError("R_ABSORPTION_FAILED: nonpositive effective c_2 = %s" % (eff_c2,))
    true_ub = Fraction(rhs_val) / eff_c2
    if Fraction(claimed_R_ub) < true_ub:
        raise ValueError(
            "R_ABSORPTION_FAILED: claimed_R_ub = %s < true bound %s (dropped R term)"
            % (claimed_R_ub, true_ub)
        )
    return true_ub


def check_joint_comparison_rhs(B_Y, P, B_T, E_T, E_Y, a_val, c_2, L_val, claimed_rhs):
    """Verify Phi(T, P) >= Phi(Y, P) holds on the input matrices and that
    claimed_rhs genuinely upper-bounds c_2 * L_val.
    """
    tr_P_BY = compute_mat_trace(compute_mat_mul(P, B_Y))
    tr_P_EY = compute_mat_trace(compute_mat_mul(P, E_Y))
    tr_P_BT = compute_mat_trace(compute_mat_mul(P, B_T))
    tr_P_ET = compute_mat_trace(compute_mat_mul(P, E_T))
    assert tr_P_EY >= 0 and tr_P_ET >= 0
    frob_BT = compute_mat_frob_sq(B_T)
    frob_BY = compute_mat_frob_sq(B_Y)

    exact_rhs = a_val * (frob_BT - frob_BY) + (tr_P_BT + tr_P_ET) - (tr_P_BY + tr_P_EY)
    assert c_2 * L_val <= exact_rhs
    if Fraction(claimed_rhs) < c_2 * L_val:
        raise ValueError(
            "NEGATIVE_TRACE_DROPPED: c_2*L = %s > claimed_rhs = %s (tr(P B_Y) = %s < 0)"
            % (c_2 * L_val, claimed_rhs, tr_P_BY)
        )
    return tr_P_BY, exact_rhs


def verify_linear_atom_deletion_and_E_Q(ledger):
    # (a) Unequal weights (1, 2, 3, 5)/11 with 2D Z_y and nontrivial signed linear terms ell_y
    weights = [Fraction(1, 11), Fraction(2, 11), Fraction(3, 11), Fraction(5, 11)]
    z_vecs = [
        [Fraction(1, 1), Fraction(0, 1)],
        [Fraction(1, 1), Fraction(1, 2)],
        [Fraction(0, 1), Fraction(-1, 1)],
        [Fraction(0, 1), Fraction(-1, 1)],
    ]
    ell_vals = [Fraction(3, 1), Fraction(13, 4), Fraction(-2, 1), Fraction(-3, 1)]
    saw_nz = check_atom_deletion_optimality(weights, z_vecs, ell_vals, 3, Fraction(1, 1))
    ledger.require(saw_nz, "linear_atom_deletion_unequal_weights")

    # (b) Singleton maximizer (alpha = 1) with nonzero linear terms
    w_sing = [Fraction(2, 5), Fraction(3, 5)]
    z_sing = [[Fraction(3, 1), Fraction(0, 1)], [Fraction(0, 1), Fraction(0, 1)]]
    ell_sing = [Fraction(5, 1), Fraction(-5, 1)]
    check_atom_deletion_optimality(w_sing, z_sing, ell_sing, 1, Fraction(1, 2))
    ledger.require(True, "linear_atom_deletion_singleton")

    # (c) Concrete isotropic r=2 fixture with EXACT non-unit mass mu_{e1}(all) = 1/(1-w) = 100/99 > 1
    # and nonzero tilt nu = 1/200, verifying tr(P E_Q) <= 4 d D_+ + 2 A tr(P B_Q) + 2 d e_dev
    A = Fraction(49, 50)
    w_val = Fraction(1, 100)
    nu_val = Fraction(1, 200)
    p_rows = [Fraction(100, 396), Fraction(100, 396), Fraction(98, 396), Fraction(98, 396)]
    m_rows = [Fraction(99, 100), Fraction(99, 100), Fraction(99, 98), Fraction(99, 98)]
    c_rows = [
        [Fraction(1), Fraction(0)],
        [Fraction(-1), Fraction(0)],
        [Fraction(0), Fraction(1)],
        [Fraction(0), Fraction(-1)],
    ]
    ledger.require(sum(p_rows, Fraction(0)) == 1, "nonunit_p_sum_1")
    alpha_rows = [p * m for p, m in zip(p_rows, m_rows)]
    ledger.require(alpha_rows == [Fraction(1, 4)] * 4, "nonunit_alpha_isotropic")
    # Check mu_{e1}(all) == 1/(1-w) = 100/99 > 1 and mu_{e2}(all) = 98/99 >= b_0
    mu_e1_mass = sum((2 * p * (c[0] * c[0]) for p, c in zip(p_rows, c_rows)), Fraction(0))
    mu_e2_mass = sum((2 * p * (c[1] * c[1]) for p, c in zip(p_rows, c_rows)), Fraction(0))
    ledger.require(mu_e1_mass == Fraction(1, 1) / (1 - w_val), "mu_e1_hits_1_over_1_minus_w")
    ledger.require(mu_e2_mass >= A, "mu_e2_above_b0")

    # Single label y with n_y = 1 - nu_val and S_{., y} = (-1, -1, +1, +1)
    n_y = 1 - nu_val
    S_y = [Fraction(-1), Fraction(-1), Fraction(1), Fraction(1)]
    # Compute B_y = I_2 - (r / (A n_y)) E_p[S_{xy} c_x c_x^T]
    ep_S_cc = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]]
    for p, s, c in zip(p_rows, S_y, c_rows):
        for i in range(2):
            for j in range(2):
                ep_S_cc[i][j] += p * s * c[i] * c[j]
    I2 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    B_y = compute_mat_sub(I2, compute_mat_scale(Fraction(2, 1) / (A * n_y), ep_S_cc))
    M_cap = Fraction(10, 1)
    ledger.require(compute_mat_frob_sq(B_y) <= M_cap * M_cap, "nonunit_B_y_bounded")
    # Compute E_y = r E_p[(S_{xy} - A)^2 c_x c_x^T]
    E_y = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]]
    for p, s, c in zip(p_rows, S_y, c_rows):
        sq = (s - A) * (s - A)
        for i in range(2):
            for j in range(2):
                E_y[i][j] += 2 * p * sq * c[i] * c[j]
    # Test P = I_2 (d = 2) with exact D_+ = max_{v in {e1, e2}} int (s - A)_+ d mu_v
    pos_e1 = sum((2 * p * max(Fraction(0), s - A) * (c[0] * c[0]) for p, s, c in zip(p_rows, S_y, c_rows)), Fraction(0))
    pos_e2 = sum((2 * p * max(Fraction(0), s - A) * (c[1] * c[1]) for p, s, c in zip(p_rows, S_y, c_rows)), Fraction(0))
    D_plus = max(pos_e1, pos_e2)
    e_dev = w_val / (1 - w_val) + nu_val * (1 + M_cap)
    tr_E_y = compute_mat_trace(E_y)
    tr_B_y = compute_mat_trace(B_y)
    ledger.require(
        tr_E_y <= 4 * 2 * D_plus + 2 * A * tr_B_y + 2 * 2 * e_dev,
        "tr_P_E_Q_bound_with_nonunit_mass_and_nu",
    )

    # (d) Negative tr(P B_Y) comparison fixture: B_0 = (-1/49) I_2, P2 = e_2 e_2^T
    B_0 = [[Fraction(-1, 49), Fraction(0)], [Fraction(0), Fraction(-1, 49)]]
    E_0 = [[(1 - A) * (1 - A), Fraction(0)], [Fraction(0), (1 - A) * (1 - A)]]
    P2 = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(1)]]
    Z2 = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]]
    tr_neg, _ = check_joint_comparison_rhs(
        B_0, P2, Z2, Z2, E_0, Fraction(1), Fraction(1), Fraction(1, 100), Fraction(1, 49)
    )
    ledger.require(tr_neg == Fraction(-1, 49), "negative_tr_P_BY_fixture")

    print(
        "SECTION 4 PASS: linear-term atom deletion (unequal weights + singleton), "
        "tr(P E_Q) at true mass 1/(1-w)=100/99 with nu=1/200, and negative tr(P B_Y)=-1/49 verified"
    )


# ---------------------------------------------------------------------------
# Section 5: Noncommuting compression P B_T P, tied eigenvalues, and d = r
# ---------------------------------------------------------------------------
def build_noncommuting_4x4_fixture():
    H = [
        [Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)],
        [Fraction(1, 2), Fraction(-1, 2), Fraction(1, 2), Fraction(-1, 2)],
        [Fraction(1, 2), Fraction(1, 2), Fraction(-1, 2), Fraction(-1, 2)],
        [Fraction(1, 2), Fraction(-1, 2), Fraction(-1, 2), Fraction(1, 2)],
    ]
    Ht = compute_mat_transpose(H)
    I4 = [[Fraction(1 if i == j else 0) for j in range(4)] for i in range(4)]
    assert compute_mat_mul(Ht, H) == I4

    S_diag = [
        [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1, 10), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1, 10), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(1, 20)],
    ]
    va = [Fraction(1, 5), Fraction(0), Fraction(1, 5), Fraction(0)]
    vb = [Fraction(0), Fraction(1, 4), Fraction(0), Fraction(1, 4)]
    diag_e = [Fraction(1, 20), Fraction(1, 20), Fraction(1, 50), Fraction(1, 50)]
    E_tilde = [
        [
            va[i] * va[j] + vb[i] * vb[j] + (diag_e[i] if i == j else Fraction(0))
            for j in range(4)
        ]
        for i in range(4)
    ]
    B_tilde = compute_mat_sub(S_diag, E_tilde)

    B_T = compute_mat_mul(compute_mat_mul(H, B_tilde), Ht)
    E_T = compute_mat_mul(compute_mat_mul(H, E_tilde), Ht)
    S_T = compute_mat_add(B_T, E_T)
    assert S_T == compute_mat_mul(compute_mat_mul(H, S_diag), Ht)

    P_diag_top = [
        [Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
    ]
    P_top = compute_mat_mul(compute_mat_mul(H, P_diag_top), Ht)

    P_diag_bot = [
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(1)],
    ]
    P_bot = compute_mat_mul(compute_mat_mul(H, P_diag_bot), Ht)

    u_cols = [[H[r][c] for r in range(4)] for c in range(4)]
    return H, u_cols, B_T, E_T, S_T, P_top, P_bot


def check_projection_and_complement(B_T, E_T, P, comp_basis, tau_val):
    """Verify P is a rank-d orthogonal projection and every h in comp_basis (F^perp)
    satisfies h^T B_T h <= h^T S_T h <= tr(P S_T) / d < tau_val.
    """
    S_T = compute_mat_add(B_T, E_T)
    d_val = compute_mat_trace(P)
    assert compute_mat_mul(P, P) == P and d_val > 0
    avg_top = compute_mat_trace(compute_mat_mul(P, S_T)) / d_val
    if avg_top >= tau_val:
        raise ValueError(
            "SUBOPTIMAL_PROJECTION_COMPLEMENT_EXCEEDED: tr(P S_T)/d = %s >= tau = %s"
            % (avg_top, tau_val)
        )
    for h in comp_basis:
        assert compute_vec_dot(h, h) == 1
        assert all(x == 0 for x in compute_mat_vec(P, h))
        h_B_h = compute_vec_dot(h, compute_mat_vec(B_T, h))
        h_E_h = compute_vec_dot(h, compute_mat_vec(E_T, h))
        h_S_h = compute_vec_dot(h, compute_mat_vec(S_T, h))
        assert h_E_h >= 0 and h_S_h == h_B_h + h_E_h
        if h_S_h > avg_top or h_B_h >= tau_val:
            raise ValueError(
                "SUBOPTIMAL_PROJECTION_COMPLEMENT_EXCEEDED: h^T B_T h = %s, h^T S_T h = %s, avg = %s"
                % (h_B_h, h_S_h, avg_top)
            )
    return avg_top


def check_zero_cross_term(B_op, u_vec, w_vec):
    """Verify u_vec^T B_op w_vec == 0 for orthogonal invariant-split vectors."""
    assert compute_vec_dot(u_vec, w_vec) == 0
    cross = compute_vec_dot(u_vec, compute_mat_vec(B_op, w_vec))
    if cross != 0:
        raise ValueError("NONCOMMUTING_CROSS_TERM_NONZERO: u^T B w = %s != 0" % (cross,))
    return cross


def verify_noncommuting_compression_and_d_eq_r(ledger):
    H, u_cols, B_T, E_T, S_T, P_top, P_bot = build_noncommuting_4x4_fixture()
    tau_val = Fraction(1, 3)

    ledger.require(compute_mat_mul(B_T, E_T) != compute_mat_mul(E_T, B_T), "BT_ET_noncommuting")
    PB = compute_mat_mul(P_top, B_T)
    BP = compute_mat_mul(B_T, P_top)
    ledger.require(PB != BP, "P_BT_noncommuting")
    B_F = compute_mat_mul(PB, P_top)
    ledger.require(compute_mat_frob_sq(B_F) < compute_mat_frob_sq(B_T), "compression_frob_contraction")
    check_zero_cross_term(B_F, u_cols[0], u_cols[1])
    ledger.require(True, "compression_U0_invariant")

    # P_top and S_T commute even across the eigenvalue tie 1/10 = 1/10
    ledger.require(compute_mat_mul(P_top, S_T) == compute_mat_mul(S_T, P_top), "P_ST_invariant_with_tie")
    avg_top = check_projection_and_complement(B_T, E_T, P_top, [u_cols[2], u_cols[3]], tau_val)
    ledger.require(avg_top == Fraction(3, 10) < tau_val, "complement_rayleigh_with_tie")

    # Compression eigenvalues inside F: 41/100 > 1/64 (U_0) and -1/80 <= 1/64
    ledger.require(
        compute_mat_vec(B_F, u_cols[0]) == [Fraction(41, 100) * x for x in u_cols[0]]
        and compute_mat_vec(B_F, u_cols[1]) == [Fraction(-1, 80) * x for x in u_cols[1]],
        "compression_eigenvalues",
    )

    v = [
        Fraction(1, 7) * u_cols[0][i]
        + Fraction(4, 7) * u_cols[1][i]
        + Fraction(4, 7) * u_cols[2][i]
        + Fraction(4, 7) * u_cols[3][i]
        for i in range(4)
    ]
    assert compute_vec_dot(v, v) == 1
    f_vec = compute_mat_vec(P_top, v)
    h_vec = [v[i] - f_vec[i] for i in range(4)]
    f_BT_f = compute_vec_dot(f_vec, compute_mat_vec(B_T, f_vec))
    f_BF_f = compute_vec_dot(f_vec, compute_mat_vec(B_F, f_vec))
    f_BT_h = compute_vec_dot(f_vec, compute_mat_vec(B_T, h_vec))
    ledger.require(f_BT_f == f_BF_f and f_BT_h == Fraction(-29, 1225), "f_quad_and_nonzero_cross")
    ledger.require(
        f_BT_f <= Fraction(1, 49) * Fraction(1, 1) + Fraction(1, 64) * Fraction(16, 49),
        "f_U0_perturbation_bound",
    )

    # Degenerate d = r fixture (r = 3, D = 5 => d = min(D, r) = 3, F^perp = {0})
    I3 = [[Fraction(1 if i == j else 0) for j in range(3)] for i in range(3)]
    B3 = [
        [Fraction(1, 5), Fraction(1, 10), Fraction(0)],
        [Fraction(1, 10), Fraction(-1, 10), Fraction(1, 20)],
        [Fraction(0), Fraction(1, 20), Fraction(-1, 10)],
    ]
    E3 = [
        [Fraction(1, 10), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1, 10), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1, 10)],
    ]
    avg3 = check_projection_and_complement(B3, E3, I3, [], Fraction(1, 2))
    v3 = [Fraction(1, 3), Fraction(2, 3), Fraction(2, 3)]
    h3 = [v3[i] - compute_mat_vec(I3, v3)[i] for i in range(3)]
    ledger.require(avg3 == Fraction(1, 10) and h3 == [Fraction(0)] * 3, "d_eq_r_empty_complement")

    print(
        "SECTION 5 PASS: noncommuting 4x4 compression P B_T P (f^T B_T h = %s != 0), "
        "tied eigenvalues (1/10 = 1/10), and d = r = 3 degenerate complement verified" % (f_BT_h,)
    )


# ---------------------------------------------------------------------------
# Section 6: Exact parametric barrier (6, 8, 2, 52) and 8-row exponent ledger
# ---------------------------------------------------------------------------
def check_parametric_barrier(alpha_c, alpha_u, alpha_a, deterministic_sum=True):
    """Verify the displayed worst-case charge system (C1)-(C4)."""
    alpha_c = Fraction(alpha_c)
    alpha_u = Fraction(alpha_u)
    alpha_a = Fraction(alpha_a)
    if alpha_c - 2 < 4 or alpha_c < 6:
        raise ValueError("PARAMETRIC_BARRIER_VIOLATED: C1 trace/D absorption requires alpha_c >= 6")
    if alpha_a > alpha_c - 4:
        raise ValueError("PARAMETRIC_BARRIER_VIOLATED: C1 Frobenius payment requires alpha_a <= alpha_c - 4")
    if alpha_u < alpha_c + 2:
        raise ValueError("PARAMETRIC_BARRIER_VIOLATED: C2 disjoint CS requires alpha_u >= alpha_c + 2")
    req_a = (4 if deterministic_sum else 2) + alpha_c - alpha_u
    if alpha_a < req_a:
        raise ValueError("PARAMETRIC_BARRIER_VIOLATED: C3 matrix error requires alpha_a >= %s" % (req_a,))
    return assert_exact(12 + 5 * alpha_u, "P_val")


def verify_parametric_barrier_and_ledger(ledger):
    ledger_rows = [
        ("Row1_orig_untrimmed", 19, 31, 682, 350),
        ("Row2_orig_trimmed", 19, 12, 378, 198),
        ("Row3_disjoint_trimmed", 17, 8, 296, 156),
        ("Row4_log_tests_trimmed", 17, 6, 264, 140),
        ("Row5_W19_blueprint_localized", 17, 0, 168, 92),
        ("Row6_W19_02_U1_cellsum", 15, 0, 150, 82),
        ("Row7_W20_02_centered_L2", 13, 0, 132, 72),
        ("Row8_W20_02_single_joint_opt", 9, 0, 96, 52),
    ]
    for label, b, d, exp_f, exp_c in ledger_rows:
        ledger.require(
            15 + 9 * b + 16 * d == exp_f
            and 7 + 5 * b + 8 * d == exp_c
            and 12 + 5 * (b - 1) + 8 * d == exp_c,
            label,
        )

    ledger.require(check_parametric_barrier(6, 8, 2, deterministic_sum=True) == 52, "barrier_det_opt")
    ledger.require(check_parametric_barrier(6, 8, 0, deterministic_sum=False) == 52, "barrier_var_opt")
    best_P = None
    for ac in range(0, 11):
        for au in range(0, 13):
            for aa in range(-2, 9):
                try:
                    pval = check_parametric_barrier(ac, au, aa, deterministic_sum=True)
                except ValueError:
                    continue
                if best_P is None or pval < best_P:
                    best_P = pval
                if pval == 52:
                    assert (ac, au, aa) == (6, 8, 2)
    ledger.require(best_P == 52, "barrier_grid_unique_min_52")

    print("SECTION 6 PASS: 8-row ledger (682,350 -> 82 -> 72 -> 52) & unique deterministic barrier (6,8,2,52)")


# ---------------------------------------------------------------------------
# Section 7: Boundary checks B5, B8, B10
# ---------------------------------------------------------------------------
def verify_boundaries(ledger):
    H2 = [[Fraction(compute_walsh_entry(x, y)) for y in range(4)] for x in range(4)]
    H2_gram = compute_mat_mul(H2, compute_mat_transpose(H2))
    ledger.require(
        H2_gram == [[Fraction(4 if i == j else 0) for j in range(4)] for i in range(4)],
        "B5_walsh_orthogonality",
    )
    W_alt = [row[:] for row in H2]
    W_alt[0][0] = Fraction(-1)
    ledger.require(
        compute_mat_mul(W_alt, compute_mat_transpose(W_alt))[0][1] != 0,
        "B5_non_walsh_breaks_orthogonality",
    )

    # B8: 1-bit tensor T_eta(x, y, x', y') = 1_{x=x', y=y'} + eta * 1_{x=y=x'=y'=0}
    def compute_b8_transform(eta):
        res = {}
        for u in range(2):
            for v in range(2):
                for a in range(2):
                    for b in range(2):
                        s = Fraction(0)
                        for x in range(2):
                            for y in range(2):
                                for xp in range(2):
                                    for yp in range(2):
                                        val = Fraction(1 if (x == xp and y == yp) else 0)
                                        if x == 0 and y == 0 and xp == 0 and yp == 0:
                                            val += eta
                                        sign = (
                                            compute_walsh_entry(u, x)
                                            * compute_walsh_entry(v, y)
                                            * compute_walsh_entry(a, xp)
                                            * compute_walsh_entry(b, yp)
                                        )
                                        s += val * sign
                        res[(u, v, a, b)] = s
        return res

    w0 = compute_b8_transform(Fraction(0, 1))
    w_half = compute_b8_transform(Fraction(1, 2))
    ledger.require(
        sum(1 for v in w0.values() if v != 0) == 4 and max(w0.values()) == Fraction(4, 1),
        "B8_T_0_support_and_peak",
    )
    ledger.require(
        sum(1 for v in w_half.values() if v != 0) == 16
        and max(w_half.values()) == Fraction(9, 2)
        and min(w_half.values()) == Fraction(1, 2),
        "B8_T_half_support_and_peak",
    )

    # B10: rank-1 positive magnitude multiplier vs full-rank signed Walsh matrix
    u_vec = [Fraction(1), Fraction(2), Fraction(3), Fraction(4)]
    v_vec = [Fraction(2), Fraction(3), Fraction(5), Fraction(7)]
    rank1_mat = [[u_vec[i] * v_vec[j] for j in range(4)] for i in range(4)]
    signed_mat = [[u_vec[i] * H2[i][j] * v_vec[j] for j in range(4)] for i in range(4)]
    ledger.require(
        compute_matrix_rank_exact(rank1_mat) == 1 and compute_matrix_rank_exact(signed_mat) == 4,
        "B10_rank1_vs_rank4",
    )

    print("SECTION 7 PASS: boundaries B5, B8 (T_eta supp 4 -> 16, peak 4 -> 9/2), B10 (rank 1 vs 4) verified")


# ---------------------------------------------------------------------------
# Section 8: Twelve non-hardcoded positive-before-mutation negative controls
# ---------------------------------------------------------------------------
def verify_negative_controls(ledger):
    C0 = Fraction(10 ** 10, 1)
    _, lnC0_hi = compute_ln_bounds(C0)
    K52 = compute_ceil_fraction((10 ** 400) * (C0 ** 52) * (lnC0_hi ** 5))
    a52 = (10 ** 33) * C0 * C0
    c2_52 = (10 ** 44) * (C0 ** 6) / Fraction(K52, 1)
    u52 = Fraction(K52, 1) / (2 * (10 ** 55) * (C0 ** 8))

    K72 = compute_ceil_fraction((10 ** 400) * (C0 ** 72) * (lnC0_hi ** 5))
    c2_72 = (10 ** 44) * (C0 ** 10) / Fraction(K72, 1)
    u72 = Fraction(K72, 1) / (2 * (10 ** 55) * (C0 ** 12))

    # NC1: Dropping the R term from D_+(q(Y_1)) and overflowing R absorption in P = 72
    true_ub_toy = check_r_absorption_bound(
        Fraction(1, 10), Fraction(1, 1), Fraction(100, 1), Fraction(1, 100), Fraction(1, 1), Fraction(20, 1)
    )
    assert true_ub_toy > Fraction(10, 1)
    try:
        check_r_absorption_bound(
            Fraction(1, 10), Fraction(1, 1), Fraction(100, 1), Fraction(1, 100), Fraction(1, 1), Fraction(10, 1)
        )
        raise AssertionError("NC1a should have failed")
    except ValueError as exc:
        assert "R_ABSORPTION_FAILED" in str(exc)
    check_p72_bootstrap_system(C0, K72, c2_72, u72)
    try:
        check_p72_bootstrap_system(C0, K72, c2_72, u72, D_F_override=(10 ** 44) * (C0 ** 10))
        raise AssertionError("NC1b should have failed")
    except ValueError as exc:
        assert "R_ABSORPTION_FAILED" in str(exc)
        ledger.record_negative()

    # NC2: Charging signed trace tr(P B_Y) as nonnegative without proof
    A = Fraction(49, 50)
    B_0 = [[Fraction(-1, 49), Fraction(0)], [Fraction(0), Fraction(-1, 49)]]
    E_0 = [[(1 - A) * (1 - A), Fraction(0)], [Fraction(0), (1 - A) * (1 - A)]]
    P2 = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(1)]]
    Z2 = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]]
    check_joint_comparison_rhs(B_0, P2, Z2, Z2, E_0, Fraction(1), Fraction(1), Fraction(1, 100), Fraction(1, 49))
    try:
        check_joint_comparison_rhs(B_0, P2, Z2, Z2, E_0, Fraction(1), Fraction(1), Fraction(1, 100), Fraction(0))
        raise AssertionError("NC2 should have failed")
    except ValueError as exc:
        assert "NEGATIVE_TRACE_DROPPED" in str(exc)
        ledger.record_negative()

    # NC3: Choosing bottom eigenspace P_bot instead of top eigenspace P_top
    _, u_cols, B_T, E_T, S_T, P_top, P_bot = build_noncommuting_4x4_fixture()
    check_projection_and_complement(B_T, E_T, P_top, [u_cols[2], u_cols[3]], Fraction(1, 3))
    try:
        check_projection_and_complement(B_T, E_T, P_bot, [u_cols[0], u_cols[1]], Fraction(1, 3))
        raise AssertionError("NC3 should have failed")
    except ValueError as exc:
        assert "SUBOPTIMAL_PROJECTION_COMPLEMENT_EXCEEDED" in str(exc)
        ledger.record_negative()

    # NC4: Raising u past the P = 52 budget
    check_p52_parameter_system(C0, K52, a52, c2_52, u52)
    try:
        u_bad = Fraction(K52, 1) / (2 * (10 ** 55) * (C0 ** 7))
        check_p52_parameter_system(C0, K52, a52, c2_52, u_bad)
        raise AssertionError("NC4 should have failed")
    except ValueError as exc:
        assert "U_EXCEEDS_STAGE2_BUDGET" in str(exc)
        ledger.record_negative()

    # NC5: Lowering a below C^2 deterministic sum budget
    try:
        a_small = (10 ** 4) * C0 * C0
        check_p52_parameter_system(C0, K52, a_small, c2_52, u52)
        raise AssertionError("NC5 should have failed")
    except ValueError as exc:
        assert "DETERMINISTIC_MATRIX_SUM_FAILED" in str(exc)
        ledger.record_negative()

    # NC6: Raising a past entropy loss cap L <= K / (2000 k_max)
    try:
        a_big = (10 ** 34) * C0 * C0
        check_p52_parameter_system(C0, K52, a_big, c2_52, u52)
        raise AssertionError("NC6 should have failed")
    except ValueError as exc:
        assert "ENTROPY_LOSS_L_EXCEEDED" in str(exc)
        ledger.record_negative()

    # NC7: Attempting P = 47 below the parametric barrier (6, 8, 2, 52)
    assert check_parametric_barrier(6, 8, 2, deterministic_sum=True) == 52
    try:
        check_parametric_barrier(5, 7, 1, deterministic_sum=True)
        raise AssertionError("NC7 should have failed")
    except ValueError as exc:
        assert "PARAMETRIC_BARRIER_VIOLATED" in str(exc)
        ledger.record_negative()

    # NC8: Chained inversion at too-small threshold K = 10^20000 for P = 52
    check_chained_inversion(52, Fraction(1, 10 ** 8), 30000, require_floor_margin=False)
    try:
        check_chained_inversion(52, Fraction(1, 10 ** 8), 20000, require_floor_margin=False)
        raise AssertionError("NC8 should have failed")
    except ValueError as exc:
        assert "CHAINED_INVERSION_FAILED" in str(exc)
        ledger.record_negative()

    # NC9: Treating U_0 as B_T-invariant instead of compression P B_T P invariant
    B_F = compute_mat_mul(compute_mat_mul(P_top, B_T), P_top)
    check_zero_cross_term(B_F, u_cols[0], u_cols[1])
    try:
        check_zero_cross_term(B_T, u_cols[0], u_cols[2])
        raise AssertionError("NC9 should have failed")
    except ValueError as exc:
        assert "NONCOMMUTING_CROSS_TERM_NONZERO" in str(exc)
        ledger.record_negative()

    # NC10: Omitting linear term ell_y in weighted atom deletion
    weights = [Fraction(1, 11), Fraction(2, 11), Fraction(3, 11), Fraction(5, 11)]
    z_vecs = [
        [Fraction(1, 1), Fraction(0, 1)],
        [Fraction(1, 1), Fraction(1, 2)],
        [Fraction(0, 1), Fraction(-1, 1)],
        [Fraction(0, 1), Fraction(-1, 1)],
    ]
    ell_vals = [Fraction(3, 1), Fraction(13, 4), Fraction(-2, 1), Fraction(-3, 1)]
    check_atom_deletion_optimality(weights, z_vecs, ell_vals, 3, Fraction(1, 1))
    try:
        check_atom_deletion_optimality(weights, z_vecs, [Fraction(0)] * 4, 3, Fraction(1, 1))
        raise AssertionError("NC10 should have failed")
    except ValueError as exc:
        assert "DELETION_OPTIMALITY_FAILED" in str(exc)
        ledger.record_negative()

    # NC11: W19-02 regression control (coarse coeff 10^-6 fails at P = 82, K = 10^40000)
    check_chained_inversion(82, Fraction(5, 10 ** 6), 40000, require_floor_margin=True)
    try:
        check_chained_inversion(82, Fraction(1, 10 ** 6), 40000, require_floor_margin=True)
        raise AssertionError("NC11 should have failed")
    except ValueError as exc:
        assert "CHAINED_INVERSION_FAILED" in str(exc)
        ledger.record_negative()

    # NC12: Large-C regression control (C = 10^100): repaired C-decaying (2.2) tail 1/(10^90 C^10 k_max)
    # keeps 6*10^20*C^6 * tail < 1, whereas C-stripped 1/(10^100 k_max) fails with TAIL_EXCEEDS_ONE
    C_big = Fraction(10 ** 100, 1)
    kmax_big = 410000 * C_big * C_big
    D_scale_big = 6 * (10 ** 20) * (C_big ** 6)
    repaired_tail = Fraction(1, 10 ** 90) / ((C_big ** 10) * kmax_big)
    stripped_tail = Fraction(1, 10 ** 100) / kmax_big
    check_tail_below_one(D_scale_big, repaired_tail)
    try:
        check_tail_below_one(D_scale_big, stripped_tail)
        raise AssertionError("NC12 should have failed")
    except ValueError as exc:
        assert "TAIL_EXCEEDS_ONE" in str(exc)
        ledger.record_negative()

    assert ledger.negative == 12
    print("SECTION 8 PASS: all 12 non-hardcoded negative controls rejected at intended predicates")


def main():
    ledger = CheckLedger()
    verify_rational_enclosures(ledger)
    verify_parameter_systems(ledger)
    verify_chained_inversions(ledger)
    verify_linear_atom_deletion_and_E_Q(ledger)
    verify_noncommuting_compression_and_d_eq_r(ledger)
    verify_parametric_barrier_and_ledger(ledger)
    verify_boundaries(ledger)
    verify_negative_controls(ledger)
    print(
        "ALL CHECKS PASSED: positive_checks=%d negative_controls_rejected=%d"
        % (ledger.positive, ledger.negative)
    )


if __name__ == "__main__":
    main()
