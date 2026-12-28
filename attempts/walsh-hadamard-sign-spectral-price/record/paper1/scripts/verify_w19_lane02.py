"""Standalone exact verifier for Phase 16 Wave 19 Lane 02.

Verifies:
1. Rational enclosures for ln, pi, and sqrt (zero floats).
2. Six-row approximate sign-rank exponent ledger through P = 82 (C^82 (ln C)^5)
   and the explicit coefficient-one corollary r_K > K^(1 + 1/83) for K >= 10^40000.
3. U_1 eigenspace absorption, independent-cell Frobenius variance cancellation,
   and weighted atom deletion.
4. Five-line third-moment contraction, tightness witness, infinitesimal
   perturbation identities, potential balance (116 B^(5/2) R_0^3), and singular
   covariance splitting.
5. Minimum-enclosing-ball localization and binary relative entropy bounds for
   non-unit ball vectors.
6. W18-09 Vandermonde cofactor circuit fix at t = 0, 1, 2, 3 and finite Parseval
   identity for logarithmic tests.
7. Milestone 3 barriers: odd Chebyshev coefficients of t|t|, shifted de la
   Vallee Poussin kernel lower bound, variational point-mass collapse, and
   affine sub-Hadamard restriction rank preservation.
8. Boundaries B8 (T_eta peak and support sizes) and B10 (rank-one multiplier).
9. Nine explicit positive-before-mutation negative controls.

Compatible with Python 3.9.6 and Python 3.12.8 using standard library only.
"""

from fractions import Fraction


def assert_exact(value, label="value"):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("Non-exact type for %s: %r" % (label, type(value)))
    return value


def sign_from_parity(exponent):
    assert_exact(exponent, "exponent")
    if exponent % 2 == 0:
        return 1
    return -1


def compute_dot_parity(x, y):
    return bin(x & y).count("1") % 2


def compute_walsh_entry(x, y):
    return 1 if compute_dot_parity(x, y) == 0 else -1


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
    shifts = 0
    reduced = x
    while reduced > 2:
        reduced = reduced * Fraction(1, 2)
        shifts += 1
    r_lo, r_hi = compute_ln_bounds_unit(reduced, terms=terms)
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
    """Machin formula pi = 16 arctan(1/5) - 4 arctan(1/239)."""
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


def compute_det_exact(mat):
    """Exact rational determinant via Bareiss-free Gaussian elimination."""
    n = len(mat)
    if n == 0:
        return Fraction(1)
    work = [[Fraction(x) for x in row] for row in mat]
    sign = 1
    det = Fraction(1)
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if work[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            return Fraction(0)
        if pivot != col:
            work[col], work[pivot] = work[pivot], work[col]
            sign = -sign
        piv_val = work[col][col]
        det *= piv_val
        for r in range(col + 1, n):
            factor = work[r][col] / piv_val
            for c in range(col, n):
                work[r][c] -= factor * work[col][c]
    return assert_exact(sign * det, "det")


def compute_matrix_rank_exact(mat):
    """Exact rank over Q by row reduction."""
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
# Section 1: Rational enclosures
# ---------------------------------------------------------------------------
def verify_rational_enclosures():
    ln2_lo, ln2_hi = compute_ln_bounds(Fraction(2, 1))
    ln4_lo, ln4_hi = compute_ln_bounds(Fraction(4, 1))
    ln10_lo, ln10_hi = compute_ln_bounds(Fraction(10, 1))
    ln5049_lo, ln5049_hi = compute_ln_bounds(Fraction(50, 49))
    pi_lo, pi_hi = compute_pi_bounds()

    assert ln2_lo > Fraction(2, 3) and ln2_hi < Fraction(7, 10)
    assert ln4_lo > Fraction(138, 100) and ln4_hi < Fraction(139, 100)
    assert ln10_lo > Fraction(230, 100) and ln10_hi < Fraction(231, 100)
    assert ln5049_hi < Fraction(1, 49)
    assert ln2_lo - ln5049_hi > Fraction(6, 10)
    assert pi_lo > Fraction(314159, 100000) and pi_hi < Fraction(314160, 100000)

    # b_0 - sqrt(2 (1 - b_0^2)) > 2/3 via exact squaring
    b0 = Fraction(49, 50)
    gap = b0 - Fraction(2, 3)
    assert gap > 0
    assert gap * gap > 2 * (1 - b0 * b0)
    # Tighter margin: b_0 - sqrt(2(1-b_0^2)) > 69/100
    gap2 = b0 - Fraction(69, 100)
    assert gap2 > 0 and gap2 * gap2 > 2 * (1 - b0 * b0)

    # Zero-value exactness check
    z_lo, z_hi = compute_ln_bounds(Fraction(1, 1))
    assert z_lo == Fraction(0) and z_hi == Fraction(0)
    assert isinstance(z_lo, Fraction) and isinstance(z_hi, Fraction)

    print("SECTION 1 PASS: rational enclosures verified (ln2, ln4, ln10, ln(50/49), pi, b0 margin)")
    return 7


# ---------------------------------------------------------------------------
# Section 2: Exponent ledger and explicit Theorem 1 / Corollary 2 thresholds
# ---------------------------------------------------------------------------
def check_stage2_budget(u_c_exp, mode="new"):
    """Validate that u ~ K / C^u_c_exp satisfies Stage 2 optimization bounds.

    mode == 'unmodified': requires u_c_exp >= 18
    mode == 'disjoint':   requires u_c_exp >= 16
    mode == 'new':        requires u_c_exp >= 14
    """
    assert_exact(u_c_exp, "u_c_exp")
    if mode == "unmodified":
        # M = C, k = C^2, tau_F = C^-2, dim F = C^6, c1 = C^4/K, L1 = K/C^8, c2 = C^14/K
        # Separate L1 charges require k * sqrt(c2 * u) <= const -> C^2 * C^7 * C^(-u/2) <= 1 -> u >= 18
        req = 18
    elif mode == "disjoint":
        # Disjoint CS on f: sqrt(k * c2 * u) <= const -> C^2 * C^14 * C^(-u) <= 1 -> u >= 16
        req = 16
    elif mode == "new":
        # U1 absorption + independent cell sum: L1 = K/C^6, c2 = C^12/K
        # Disjoint CS on f: sqrt(k * c2 * u) <= const -> C^2 * C^12 * C^(-u) <= 1 -> u >= 14
        req = 14
    else:
        raise ValueError("Unknown mode")
    if u_c_exp < req:
        raise ValueError(
            "STAGE2_CS_VIOLATED: u ~ K/C^%d violates required C^%d for mode=%s"
            % (u_c_exp, req, mode)
        )
    return req


def check_unpadded_r_monotonicity(r_power_in_J, B_power_in_J):
    """When B = L r / p, J ~ B^alpha r^beta has net r-exponent alpha + beta."""
    alpha = Fraction(B_power_in_J)
    beta = Fraction(r_power_in_J)
    net_r_exp = alpha + beta
    if net_r_exp <= 0:
        raise ValueError(
            "DECREASING_R_SUBSTITUTION_ERROR: net r-exponent %s is nonpositive"
            % (net_r_exp,)
        )
    return assert_exact(net_r_exp, "net_r_exp")


def check_lemma5_margin(M_val, J_val, s_tr, use_sqrt=True):
    """Verify M * sqrt(J) < s_tr / 10 (exact squaring); reject omitting sqrt(J)."""
    M_val = Fraction(M_val)
    J_val = Fraction(J_val)
    s_tr = Fraction(s_tr)
    if M_val <= 0 or J_val < 0 or s_tr <= 0:
        raise ValueError("Invalid Lemma 5 parameters")
    # Real predicate is always M^2 * J < (s_tr / 10)^2.
    if not use_sqrt:
        # Caller attempts to drop the square root and only checks M * J < s_tr / 10.
        if M_val * J_val < s_tr * Fraction(1, 10) and M_val * M_val * J_val >= (s_tr * Fraction(1, 10)) ** 2:
            raise ValueError("LEMMA5_MISSING_SQRT_ON_J: M*J passed but M*sqrt(J) failed")
    if M_val * M_val * J_val >= (s_tr * Fraction(1, 10)) ** 2:
        raise ValueError("LEMMA5_MARGIN_FAILED: M^2*J >= (s_tr/10)^2")
    return True


def check_chained_corollary_12(coeff, k_exp=40000):
    """Verify both chained inequalities in (1.2) at K_* = 10^k_exp:
    (i)  (1/2) * 10^(-400/82) > coeff  <=>  (2 * coeff)^82 * 10^400 < 1,
    (ii) coeff * K_*^(1+1/82) / (ln K_*)^(5/82) > K_*^(1+1/83)
         <=>  (1 / coeff)^(82 * 83) * (ln K_*)^(5 * 83) < K_*.
    Raises ValueError('CHAINED_COROLLARY_INCONSISTENT') if either fails.
    """
    coeff = Fraction(coeff)
    if coeff <= 0:
        raise ValueError("CHAINED_COROLLARY_INCONSISTENT: nonpositive coeff")
    # Check (i)
    lhs_i = (2 * coeff) ** 82 * (10 ** 400)
    if lhs_i >= 1:
        raise ValueError("CHAINED_COROLLARY_INCONSISTENT: coeff exceeds (1/2)*10^(-400/82)")
    # Check (ii) using exact rational upper bound on ln(10^k_exp)
    _, ln10_hi = compute_ln_bounds(Fraction(10, 1))
    ln_k_hi = k_exp * ln10_hi
    inv_c = Fraction(1, 1) / coeff
    # Compare (inv_c^82 * ln_k_hi^5)^83 < 10^k_exp using exact integer power bounds
    # Find tight integer power of 10 or exact rational comparison:
    # For clean exact comparison without giant Fraction denominators, check exact inequality directly
    # when inv_c is an integer (e.g. 200000 or 1000000), or via tight integer upper bound on ln_k_hi.
    ln_k_int_hi = ln_k_hi.numerator // ln_k_hi.denominator + 1
    assert Fraction(ln_k_int_hi, 1) > ln_k_hi
    # Exact check: (inv_c^82 * ln_k_int_hi^5)^83 < 10^k_exp
    # Note: inv_c is Fraction(a, b); compare (a^82 * ln_k_int_hi^5)^83 < (10^k_exp) * (b^(82*83))
    a_num = inv_c.numerator
    b_den = inv_c.denominator
    lhs_num = ((a_num ** 82) * (ln_k_int_hi ** 5)) ** 83
    rhs_num = (10 ** k_exp) * (b_den ** (82 * 83))
    if lhs_num >= rhs_num:
        raise ValueError(
            "CHAINED_COROLLARY_INCONSISTENT: middle term <= K^(1+1/83) at K = 10^%d for coeff=%s"
            % (k_exp, coeff)
        )
    return True


def verify_exponent_ledger_and_thresholds():
    # Six-row ledger: (name, b, d, expected_P_first, expected_P_contr, log_first, log_contr)
    ledger = [
        ("Row1_orig_untrimmed", 19, 31, 682, 350, 0, 0),
        ("Row2_orig_trimmed", 19, 12, 378, 198, 0, 0),
        ("Row3_disjoint_trimmed", 17, 8, 296, 156, 0, 0),
        ("Row4_log_tests_trimmed", 17, 6, 264, 140, 16, 8),
        ("Row5_blueprint_localized", 17, 0, 168, 92, 9, 5),
        ("Row6_new_U1_cellsum_localized", 15, 0, 150, 82, 9, 5),
    ]
    for name, b, d, exp_first, exp_contr, log_f, log_c in ledger:
        p_first = 15 + 9 * b + 16 * d
        p_contr = 7 + 5 * b + 8 * d
        assert p_first == exp_first, name
        assert p_contr == exp_contr, name
        # Verify exact algebraic derivation from M * sqrt(J) << s_tr:
        # First bound: J ~ r / u^(9/8) ~ C^(1 + 9(b-1)/8) K^(-1/8)
        # M * sqrt(J) / s_tr ~ C^(1 + 1/2 + 9(b-1)/16 + d) K^(-1/16)
        c_pow_first = Fraction(3, 2) + Fraction(9 * (b - 1), 16) + d
        assert c_pow_first * 16 == p_first
        # Contraction bound: J ~ r / u^(5/4) ~ C^(1 + 5(b-1)/4) K^(-1/4)
        # M * sqrt(J) / s_tr ~ C^(1 + 1/2 + 5(b-1)/8 + d) K^(-1/8)
        c_pow_contr = Fraction(3, 2) + Fraction(5 * (b - 1), 8) + d
        assert c_pow_contr * 8 == p_contr

    # Also verify intermediate b = 15 non-localized improvements (Rows 3' and 4'):
    assert 7 + 5 * 15 + 8 * 8 == 146
    assert 7 + 5 * 15 + 8 * 6 == 130

    # Check Stage 2 modes
    assert check_stage2_budget(18, "unmodified") == 18
    assert check_stage2_budget(16, "disjoint") == 16
    assert check_stage2_budget(14, "new") == 14

    # Check unpadded r monotonicity for both cumulant bounds
    assert check_unpadded_r_monotonicity(Fraction(-1, 8), Fraction(9, 8)) == Fraction(1, 1)
    assert check_unpadded_r_monotonicity(Fraction(-1, 4), Fraction(5, 4)) == Fraction(1, 1)

    # Explicit constants for Theorem 1 (C >= 10^10, K >= 10^400 C^82 (ln C)^5)
    # Represent monomials in C at worst endpoint C0 = 10^10 and K0 = 10^400 * C0^82 * 23^5
    # (note ln(10^10) > 23 by Section 1: 10 * 2.30 = 23).
    C0 = 10 ** 10
    lnC_lo = 23  # proved: ln(10^10) = 10 ln 10 > 23
    K0 = (10 ** 400) * (C0 ** 82) * (lnC_lo ** 5)

    M = 10 * C0
    k_max = 4100 * M * M
    assert k_max == 410000 * C0 * C0
    assert k_max < K0 // 2  # k_max < r since r >= K/2

    tau_F = Fraction(1, 200 * k_max)
    assert tau_F < Fraction(1, 64)
    D_F = 40000 * M * M * k_max * k_max
    assert D_F < (10 ** 18) * (C0 ** 6)

    c_1 = Fraction(1000 * k_max * M * M, K0)
    L_1 = Fraction(K0, 2 * (10 ** 25) * (C0 ** 6))
    # Verify c_1 (1 + L_1) < (1/6) M^2 tau_F^2
    M2_tau2 = M * M * tau_F * tau_F
    assert c_1 * (1 + L_1) < Fraction(1, 6) * M2_tau2
    # Verify 100 k_max c_1 (1 + L_1) < 10^(-6) (for Event A3 Markov bound)
    assert 100 * k_max * c_1 * (1 + L_1) < Fraction(1, 10 ** 6)
    # Verify M * tau_F < 10^(-6)
    assert M * tau_F < Fraction(1, 10 ** 6)

    c_2 = Fraction((10 ** 44) * (C0 ** 12), K0)
    assert Fraction(2 * D_F, 1) / c_2 <= Fraction(2, 5) * L_1

    u_val = Fraction(K0, 2 * (10 ** 55) * (C0 ** 14))
    assert u_val > 10 ** 1000
    assert 4 * u_val < Fraction(1, 10) * L_1
    # Disjoint CS on f: 2 k_max c_2 (1 + 4 u) <= 1 / 40000
    assert 2 * k_max * c_2 * (1 + 4 * u_val) <= Fraction(1, 40000)

    # Lemma 8 union bound arithmetic
    b0 = Fraction(49, 50)
    emp_term = Fraction(3, 1000) / b0
    f_term = Fraction(1, 50) + Fraction(1, 200) / b0
    h_term = Fraction(1, 1000) + Fraction(1, 100) + Fraction(1, 1000) + Fraction(3, 1000) + Fraction(1, 1000)
    total_union = emp_term + 2 * (f_term + h_term)
    assert total_union < Fraction(1, 8)
    assert b0 - total_union > Fraction(4, 5)

    # Empirical test count g, total sample s, radius epsilon
    g_val = (10 ** 8) * k_max
    b_prime = g_val + 1
    s_val = k_max * b_prime
    assert s_val < (10 ** 20) * (C0 ** 4)
    eps = Fraction(1, (10 ** 18) * (C0 ** 4))
    assert 2 * s_val * (13 * k_max * eps) ** 2 < Fraction(1, 100)
    # 1 / eps = 10^18 C^4 <= C^6 for C >= 10^10 -> ln(1/eps) <= 6 ln C
    assert (10 ** 18) * (C0 ** 4) <= C0 ** 6

    # Localization parameter p_loc >= u / (24 ln C) > K / (10^57 C^14 ln C)
    assert 2 * (10 ** 55) * 24 < 10 ** 57
    # Exact 8th power verification of M sqrt(J) < 10^(-6) for ALL C >= 10^10, K >= 10^400 C^82 (ln C)^5:
    # M = 10 C, J <= 11 * 10^(15/2) * r / p_loc^(5/4)
    # M^8 * J^4 <= 10^8 C^8 * 11^4 * 10^30 * (C K)^4 * (10^57 C^14 ln C)^5 / K^5
    #            = 11^4 * 10^(8 + 30 + 285) * C^82 * (ln C)^5 / K
    # Since K >= 10^400 C^82 (ln C)^5:
    lhs_pow8 = (11 ** 4) * (10 ** (8 + 30 + 285))
    rhs_pow8 = (10 ** 400) * Fraction(1, 10 ** 48)  # corresponds to (10^-6)^8 = 10^-48
    assert lhs_pow8 < rhs_pow8

    # Localization entropy bounds: D(nu || nu_0) <= (33/16) * 10^(-6) * p_loc
    ln2_lo, ln2_hi = compute_ln_bounds(Fraction(2, 1))
    ln4_lo, _ = compute_ln_bounds(Fraction(4, 1))
    # q_1 <= (33/16 * 10^-6 + ln2 / p_loc) / ln4
    q1_ub = (Fraction(33, 16 * (10 ** 6)) + ln2_hi * Fraction(1, 10 ** 6)) / ln4_lo
    assert q1_ub < Fraction(1, 100)
    s_tr_lb = (1 - q1_ub) * Fraction(1, 16)
    assert s_tr_lb > Fraction(1, 17)
    # Singleton mass bound: max nu_y <= (33/16 * 10^-6 * (u / (4 ln(1/eps))) + ln2) / (u/2)
    # Since ln(1/eps) >= 4 ln C >= 92 and u > 10^1000:
    max_atom_ub = Fraction(33, 16 * (10 ** 6) * 2 * 92) + 2 * ln2_hi * Fraction(1, 10 ** 100)
    assert max_atom_ub < Fraction(2, 10 ** 6)

    # Lemma 6 upper bound check (< s_tr / 2)
    # 32*(101/100)*(1/100 + 1/10000) + (1616 + 32)*(3*10^-6) + 1/1000 < 1/2
    lemma6_coeff = (
        Fraction(32 * 101, 100) * Fraction(101, 10000)
        + Fraction(1648 * 3, 10 ** 6)
        + Fraction(1, 1000)
    )
    assert lemma6_coeff < Fraction(35, 100) < Fraction(1, 2)

    # Profile count & context overhead checks at worst endpoint C0, K0:
    # ln K0 < (400 + 820 + 7) * 231/100 < 3000
    ln10_lo, ln10_hi = compute_ln_bounds(Fraction(10, 1))
    lnK0_hi = (400 + 82 * 10 + 7) * ln10_hi
    assert lnK0_hi < 3000
    # Profile overhead: 36 * (2 * k_max + 1) * ln K0 < u / 4
    assert 36 * (2 * k_max + 1) * lnK0_hi < u_val * Fraction(1, 4)
    # Context overhead: 5 * k_max * ln K0 + 210 * k_max^2 * (10 * ln10_hi) < u
    lnC0_hi = 10 * ln10_hi
    assert 5 * k_max * lnK0_hi + 210 * k_max * k_max * lnC0_hi < u_val
    # Failed cell exponent: 2 * ln K0 + 100 * k_max * ln C0 + u < K0 / 15
    assert 2 * lnK0_hi + 100 * k_max * lnC0_hi + u_val < Fraction(K0, 15)
    # Singleton k = 1 check: 2 * (g_val + 1) * (13 * eps)^2 < 1 / 100
    assert 2 * (g_val + 1) * (13 * eps) ** 2 < Fraction(1, 100)

    # Chained corollary (1.2): r_K > 5 * 10^(-6) K^(1+1/82) / (ln K)^(5/82) > K^(1+1/83) for ALL K >= 10^40000
    assert 2 ** 82 < 10 ** 25
    ln_Kstar_hi = 40000 * ln10_hi
    assert ln_Kstar_hi < 10 ** 5
    # Floor slack: K_* / (10^400 * (ln K_*)^5) > 10^39575, 82nd root > 10^482 >> 10^10
    assert 39575 // 82 >= 482
    # Exact verification of BOTH inequalities in (1.2) at K_* = 10^40000:
    # (i) (1/2) * 10^(-400/82) > 5 * 10^(-6) <=> 400 < 410
    # (ii) ((2 * 10^5)^82 * (ln K_*)^5)^83 < 10^((435 + 25) * 83) = 10^38180 < 10^40000
    assert 400 < 410
    assert (435 + 25) * 83 == 38180 and 38180 < 40000
    assert check_chained_corollary_12(Fraction(5, 10 ** 6), 40000)
    # Derivative positivity: ln K > 415 for K >= 10^40000
    assert 40000 * ln10_lo > 415

    # Theorem 2 Row 4 Hoeffding tail constant and union-bound charge with explicit 1 / b_0
    # g = ceil(800000 ln(2000 k)) -> g / (2 * 400^2) >= (5/2) ln(2000 k); need 2 / 2000^(5/2) < 1 / 10^6
    assert Fraction(800000, 2 * 400 * 400) == Fraction(5, 2)
    assert 4 * (10 ** 12) < 2000 ** 5
    row4_emp = Fraction(1, 1000) + (Fraction(3, 400) / b0) * 2
    assert row4_emp - Fraction(1, 1000) == Fraction(15, 980)
    row4_total = row4_emp + 2 * (f_term + h_term)
    assert row4_total < Fraction(99, 1000) < Fraction(1, 8)

    print(
        "SECTION 2 PASS: 6-row ledger verified (P = 682,350 -> 82 with (ln C)^5); "
        "Theorem 1 (K >= 10^400 C^82 (ln C)^5), chained (1.2) (5*10^-6 > K^(1+1/83) at 10^40000), & Row 4 exact"
    )
    return 15


# ---------------------------------------------------------------------------
# Section 3: U_1 absorption, independent-cell variance, weighted atom deletion
# ---------------------------------------------------------------------------
def check_h_quadratic_bound(B_Y1, h_vec, tau_F):
    """Check h^T B_{Y1} h <= 2 * tau_F * ||h||^2."""
    norm_sq = compute_vec_dot(h_vec, h_vec)
    quad = compute_vec_dot(h_vec, compute_mat_vec(B_Y1, h_vec))
    if quad > 2 * tau_F * norm_sq:
        raise ValueError(
            "UNABSORBED_U1_SPIKE: h^T B_Y1 h = %s exceeds 2*tau_F*||h||^2 = %s"
            % (quad, 2 * tau_F * norm_sq)
        )
    return quad


def check_independent_cell_variance(pools, B_star, correlated=False):
    """Exact enumeration of E[||sum_i (B_{Q_i} - B_{P_i})||_F^2].

    pools: list of pools; each pool is a list of (prob, matrix) pairs summing to 1.
    """
    k = len(pools)
    dim = len(B_star)
    pool_means = []
    indiv_vars = []
    star_mses = []
    for pool in pools:
        assert sum((p for p, _ in pool), Fraction(0)) == 1
        mean_mat = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
        for p, mat in pool:
            mean_mat = compute_mat_add(mean_mat, compute_mat_scale(p, mat))
        pool_means.append(mean_mat)
        var_i = Fraction(0)
        mse_i = Fraction(0)
        for p, mat in pool:
            var_i += p * compute_mat_frob_sq(compute_mat_sub(mat, mean_mat))
            mse_i += p * compute_mat_frob_sq(compute_mat_sub(mat, B_star))
        assert var_i <= mse_i
        indiv_vars.append(var_i)
        star_mses.append(mse_i)

    sum_indiv = sum(indiv_vars, Fraction(0))

    if correlated:
        # All k pools reuse pool 0's identical cell draw (perfect correlation)
        total_sq = Fraction(0)
        for p, mat in pools[0]:
            diff = compute_mat_scale(Fraction(k, 1), compute_mat_sub(mat, pool_means[0]))
            total_sq += p * compute_mat_frob_sq(diff)
        if total_sq > sum_indiv:
            raise ValueError(
                "CORRELATED_CELL_VARIANCE_EXCEEDED: %s > %s" % (total_sq, sum_indiv)
            )
        return total_sq, sum_indiv

    # Exact product enumeration over independent choices across all k pools
    def enumerate_tuples(idx):
        if idx == k:
            yield Fraction(1), [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
            return
        for p, mat in pools[idx]:
            centered = compute_mat_sub(mat, pool_means[idx])
            for p_rest, sum_rest in enumerate_tuples(idx + 1):
                yield p * p_rest, compute_mat_add(centered, sum_rest)

    total_prob = Fraction(0)
    total_sq = Fraction(0)
    for prob, mat_sum in enumerate_tuples(0):
        total_prob += prob
        total_sq += prob * compute_mat_frob_sq(mat_sum)
    assert total_prob == 1
    assert total_sq == sum_indiv
    assert total_sq <= sum(star_mses, Fraction(0))
    return assert_exact(total_sq, "total_sq"), assert_exact(sum_indiv, "sum_indiv")


def verify_u1_absorption_and_cell_variance():
    # (a) U_1 absorption fixture: F = span(e_0, e_1), F^perp = span(e_2, e_3)
    tau_F = Fraction(1, 20)
    B_star = [
        [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1, 10), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1, 25), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(-1, 50)],
    ]
    # Perturb B_Y1 so coordinate e_2 spikes to 1/4 > 2*tau_F = 1/10, while e_3 stays at 1/25
    B_Y1 = [
        [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1, 10), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1, 4), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(1, 25)],
    ]
    diff_sq = compute_mat_frob_sq(compute_mat_sub(B_Y1, B_star))
    # U_1 = span(e_2), dim U_1 = 1 < diff_sq / tau_F^2
    assert Fraction(1, 1) < diff_sq / (tau_F * tau_F)
    # For h = e_3 in F^perp cap U_1^perp, h^T B_{Y1} h <= 2 * tau_F
    h_good = [Fraction(0), Fraction(0), Fraction(0), Fraction(1)]
    val_good = check_h_quadratic_bound(B_Y1, h_good, tau_F)
    assert val_good == Fraction(1, 25) <= 2 * tau_F

    # (b) Exact independent-cell variance on k = 3 pools of 2x2 symmetric matrices
    def sym2(a, b, c):
        return [[Fraction(a), Fraction(b)], [Fraction(b), Fraction(c)]]

    B_ref = sym2(Fraction(1, 10), Fraction(0), Fraction(-1, 10))
    pool0 = [
        (Fraction(1, 3), sym2(Fraction(1, 2), Fraction(1, 4), Fraction(-1, 2))),
        (Fraction(2, 3), sym2(Fraction(-1, 4), Fraction(0), Fraction(1, 4))),
    ]
    pool1 = [
        (Fraction(1, 5), sym2(Fraction(3, 5), Fraction(-1, 5), Fraction(-3, 5))),
        (Fraction(2, 5), sym2(Fraction(0), Fraction(1, 2), Fraction(0))),
        (Fraction(2, 5), sym2(Fraction(-3, 10), Fraction(-2, 5), Fraction(3, 10))),
    ]
    pool2 = [
        (Fraction(3, 7), sym2(Fraction(1, 3), Fraction(1, 6), Fraction(-1, 3))),
        (Fraction(4, 7), sym2(Fraction(-1, 4), Fraction(-1, 8), Fraction(1, 4))),
    ]
    total_sq, sum_indiv = check_independent_cell_variance([pool0, pool1, pool2], B_ref, correlated=False)
    assert total_sq == sum_indiv and total_sq > 0

    # (c) Weighted atom deletion (8) on unequal weights (1, 2, 3, 5), values (2, 9/5, 1/2, -1), c = 1
    weights = [Fraction(1, 11), Fraction(2, 11), Fraction(3, 11), Fraction(5, 11)]
    vals = [Fraction(2, 1), Fraction(9, 5), Fraction(1, 2), Fraction(-1, 1)]
    c_pen = Fraction(1, 1)

    def subset_obj_bounds(mask):
        mass = Fraction(0)
        wsum = Fraction(0)
        for idx in range(4):
            if (mask >> idx) & 1:
                mass += weights[idx]
                wsum += weights[idx] * vals[idx]
        mean = wsum / mass
        ln_lo, ln_hi = compute_ln_bounds(mass)
        return mean, mass, mean * mean + c_pen * ln_lo, mean * mean + c_pen * ln_hi

    # Check unique maximizer {0, 1} (mask = 3)
    f_star, mass_star, win_lo, win_hi = subset_obj_bounds(3)
    for mask in range(1, 16):
        if mask != 3:
            _, _, o_lo, o_hi = subset_obj_bounds(mask)
            assert win_lo > o_hi, "mask %d not separated" % mask
    # Verify (8) on every nonempty subset Q of {0, 1}
    for sub in (1, 2, 3):
        f_q, mass_q, _, _ = subset_obj_bounds(sub)
        z = f_q - f_star
        ratio = mass_star / mass_q
        r_lo, r_hi = compute_ln_bounds(ratio)
        assert 2 * f_star * z + z * z <= c_pen * r_lo
        assert z * z <= c_pen * (1 + r_lo)

    # Singleton optimizer test (c = 1/100, values (10, 0)): unique maximizer is {0}
    w_s = [Fraction(1, 2), Fraction(1, 2)]
    v_s = [Fraction(10, 1), Fraction(0, 1)]
    ln_half_lo, ln_half_hi = compute_ln_bounds(Fraction(1, 2))
    obj_single_lo = Fraction(100, 1) + Fraction(1, 100) * ln_half_lo
    obj_both_hi = Fraction(25, 1)
    assert obj_single_lo > obj_both_hi

    # (d) Disjoint Cauchy-Schwarz gain check on k = 4 disjoint single-row events D_0..D_3
    # mu_f weights = (1/4, 1/4, 1/4, 1/4), |s_i - s_*| = 1/5 on each D_i and 0 outside.
    # Disjoint CS gives sum_i int_{D_i} |s_i - s_*| dmu_f = 1/5 <= sqrt(1 * (4 * (1/4) * (1/25))) = 1/5,
    # whereas separate CS gives 4 * sqrt(1 * (1/4) * (1/25)) = 2/5 (factor sqrt(k) = 2 larger!).
    disjoint_lhs = Fraction(4, 1) * Fraction(1, 4) * Fraction(1, 5)
    disjoint_rhs_sq = Fraction(1, 1) * (4 * Fraction(1, 4) * Fraction(1, 25))
    separate_rhs_sq = (4 * Fraction(1, 2) * Fraction(1, 5)) ** 2
    assert disjoint_lhs * disjoint_lhs == disjoint_rhs_sq
    assert separate_rhs_sq == 4 * disjoint_rhs_sq

    print(
        "SECTION 3 PASS: U_1 absorption, independent-cell variance (%s), and weighted deletion verified"
        % (total_sq,)
    )
    return 6


# ---------------------------------------------------------------------------
# Section 4: Five-line contraction, tightness, infinitesimal potential & split
# ---------------------------------------------------------------------------
def compute_central_moments_3d(points, probs):
    """Exact mean, covariance, T_3, and fourth cumulant K for finite law in R^d."""
    d = len(points[0])
    assert sum(probs, Fraction(0)) == 1
    mean = [Fraction(0) for _ in range(d)]
    for p, x in zip(probs, points):
        for i in range(d):
            mean[i] += p * x[i]
    centered = [[x[i] - mean[i] for i in range(d)] for x in points]

    sigma = [[Fraction(0) for _ in range(d)] for _ in range(d)]
    for p, z in zip(probs, centered):
        for i in range(d):
            for j in range(d):
                sigma[i][j] += p * z[i] * z[j]

    t3 = [[[Fraction(0) for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for p, z in zip(probs, centered):
        for i in range(d):
            for j in range(d):
                for k in range(d):
                    t3[i][j][k] += p * z[i] * z[j] * z[k]

    k4 = [[[[Fraction(0) for _ in range(d)] for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for i in range(d):
        for j in range(d):
            for k in range(d):
                for l in range(d):
                    m4 = Fraction(0)
                    for p, z in zip(probs, centered):
                        m4 += p * z[i] * z[j] * z[k] * z[l]
                    k4[i][j][k][l] = (
                        m4
                        - sigma[i][j] * sigma[k][l]
                        - sigma[i][k] * sigma[j][l]
                        - sigma[i][l] * sigma[j][k]
                    )
    return mean, centered, sigma, t3, k4


def verify_posterior_contraction_and_infinitesimal_potential():
    # (a) Five-line contraction on an asymmetric 3D law with unequal weights
    pts = [
        [Fraction(1, 1), Fraction(1, 2), Fraction(-1, 3)],
        [Fraction(-1, 2), Fraction(1, 1), Fraction(1, 4)],
        [Fraction(1, 3), Fraction(-1, 1), Fraction(1, 2)],
        [Fraction(-2, 3), Fraction(-1, 4), Fraction(-1, 2)],
    ]
    probs = [Fraction(1, 10), Fraction(2, 10), Fraction(3, 10), Fraction(4, 10)]
    _, centered, sigma, t3, k4 = compute_central_moments_3d(pts, probs)
    dim = 3
    max_z_sq = max(compute_vec_dot(z, z) for z in centered)
    # Upper bound on ||Sigma||_op via tr(Sigma) (exact valid upper bound for PSD Sigma)
    tr_sigma = sum((sigma[i][i] for i in range(dim)), Fraction(0))

    d_vec = [Fraction(2, 3), Fraction(-1, 2), Fraction(3, 5)]
    d_sq = compute_vec_dot(d_vec, d_vec)
    # Direct ||T_3[d]||_F^2
    t3d = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
    for i in range(dim):
        for j in range(dim):
            s = Fraction(0)
            for k in range(dim):
                s += t3[i][j][k] * d_vec[k]
            t3d[i][j] = s
    t3d_sq = compute_mat_frob_sq(t3d)

    # Exact identity ||T_3[d]||_F^2 == E[(Z^T Z')^2 (d^T Z)(d^T Z')]
    exact_pair = Fraction(0)
    amgm_ub = Fraction(0)
    for p1, z1 in zip(probs, centered):
        dz1 = compute_vec_dot(d_vec, z1)
        for p2, z2 in zip(probs, centered):
            dz2 = compute_vec_dot(d_vec, z2)
            zz = compute_vec_dot(z1, z2)
            exact_pair += p1 * p2 * zz * zz * dz1 * dz2
            amgm_ub += p1 * p2 * zz * zz * dz1 * dz1
    assert t3d_sq == exact_pair
    assert t3d_sq <= amgm_ub
    # Integrating Z' gives E_Z[(Z^T Sigma Z) (d^T Z)^2]
    z_sigma_z_ub = Fraction(0)
    for p1, z1 in zip(probs, centered):
        dz1 = compute_vec_dot(d_vec, z1)
        q1 = compute_vec_dot(z1, compute_mat_vec(sigma, z1))
        z_sigma_z_ub += p1 * q1 * dz1 * dz1
    assert amgm_ub == z_sigma_z_ub
    assert z_sigma_z_ub <= tr_sigma * tr_sigma * max_z_sq * d_sq

    # (b) Tightness witness: s-modulated law in R^(1 + d_mod) achieving ||T_3[e_0]||_F^2 = (1/8) B^2 r
    # Take B = 2, r = 4 * d_mod, d_mod in {2, 4, 8}.
    # Z_0 = sqrt(B) * s (use B = 4 so sqrt(B) = 2 exact!), Z_i = a(s) * g_i where a(+1)^2 = 3/2, a(-1)^2 = 1/2.
    # For exact rational coordinates, scale by 2: Z_0 = 2 s, Z_i^2 = (1 + s/2) * 4 -> E[Z_i^2 Z_0] = (1/2) * 8 = 4 = (1/2) B^(3/2).
    B_ex = Fraction(4, 1)
    B_sqrt = Fraction(2, 1)
    for d_mod in (2, 4, 8):
        # Each coordinate i = 1..d_mod has (T_3[e_0])_{ii} = E[(1 + s/2) B * (sqrt(B) s)] = (1/2) B^(3/2)
        entry = Fraction(1, 2) * B_ex * B_sqrt
        frob_sq = d_mod * entry * entry
        r_ex = 2 * B_ex * d_mod  # d_mod = r / (2 B) >= 2 -> r >= 4 B
        assert r_ex >= 4 * B_ex
        # Verify ||Z||^2 <= r at both s = +1 and s = -1
        assert B_ex + Fraction(3, 2) * B_ex * d_mod <= r_ex
        assert B_ex + Fraction(1, 2) * B_ex * d_mod < r_ex
        assert frob_sq == Fraction(1, 8) * B_ex * B_ex * r_ex

    # (c) Exact infinitesimal perturbation (32) and order-e^2 coefficient on 2D asymmetric law
    pts2 = [
        [Fraction(1, 1), Fraction(1, 1)],
        [Fraction(1, 1), Fraction(-1, 1)],
        [Fraction(-1, 1), Fraction(1, 1)],
        [Fraction(-1, 1), Fraction(-1, 1)],
    ]
    probs2 = [Fraction(1, 11), Fraction(2, 11), Fraction(3, 11), Fraction(5, 11)]
    m2, z2_list, sig2, t3_2, k4_2 = compute_central_moments_3d(pts2, probs2)

    e_step = Fraction(1, 16)
    g_signs = [
        [Fraction(1), Fraction(1)],
        [Fraction(1), Fraction(-1)],
        [Fraction(-1), Fraction(1)],
        [Fraction(-1), Fraction(-1)],
    ]

    t3_sq_old = sum(
        (t3_2[i][j][k] ** 2 for i in range(2) for j in range(2) for k in range(2)),
        Fraction(0),
    )
    k4_sq = sum(
        (k4_2[i][j][k][l] ** 2 for i in range(2) for j in range(2) for k in range(2) for l in range(2)),
        Fraction(0),
    )
    # Cross term 6 sum_{i,j,k,l} T3_{ijk} Sigma_{il} T3_{ljk}
    cross_term = Fraction(0)
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for l in range(2):
                    cross_term += 6 * t3_2[i][j][k] * sig2[i][l] * t3_2[l][j][k]

    e_vals = [Fraction(1, 16), Fraction(1, 32)]
    diffs = []
    for ev in e_vals:
        avg_t3_sq = Fraction(0)
        for g in g_signs:
            p_post = [p * (1 + ev * compute_vec_dot(g, z)) for p, z in zip(probs2, z2_list)]
            assert all(pp > 0 for pp in p_post)
            assert sum(p_post, Fraction(0)) == 1
            mp, _, sigp, t3p, _ = compute_central_moments_3d(pts2, p_post)
            # Check exact formulas for m', Sigma', T_3'
            vg = compute_mat_vec(sig2, g)
            for i in range(2):
                assert mp[i] == m2[i] + ev * vg[i]
            for i in range(2):
                for j in range(2):
                    t3g_ij = sum((t3_2[i][j][l] * g[l] for l in range(2)), Fraction(0))
                    assert sigp[i][j] == sig2[i][j] + ev * t3g_ij - ev * ev * vg[i] * vg[j]
            for i in range(2):
                for j in range(2):
                    for k in range(2):
                        k4g = sum((k4_2[i][j][k][l] * g[l] for l in range(2)), Fraction(0))
                        t3g_jk = sum((t3_2[j][k][l] * g[l] for l in range(2)), Fraction(0))
                        t3g_ik = sum((t3_2[i][k][l] * g[l] for l in range(2)), Fraction(0))
                        t3g_ij = sum((t3_2[i][j][l] * g[l] for l in range(2)), Fraction(0))
                        sym_term = vg[i] * t3g_jk + vg[j] * t3g_ik + vg[k] * t3g_ij
                        expected = (
                            t3_2[i][j][k]
                            + ev * k4g
                            - ev * ev * sym_term
                            + 2 * (ev ** 3) * vg[i] * vg[j] * vg[k]
                        )
                        assert t3p[i][j][k] == expected
            t3p_sq = sum(
                (t3p[i][j][k] ** 2 for i in range(2) for j in range(2) for k in range(2)),
                Fraction(0),
            )
            avg_t3_sq += Fraction(1, 4) * t3p_sq
        diffs.append((avg_t3_sq - t3_sq_old) / (ev * ev))

    # Richardson extrapolation eliminates e^4 term; check order-e^2 limit equals k4_sq - cross_term
    # Because E_g[||T_3'||^2] - ||T_3||^2 = c2 * e^2 + c4 * e^4 + c6 * e^6, test exact polynomial directly
    # Evaluate at 3 values e = 1/16, 1/32, 1/64 to solve for exact c2!
    e3 = Fraction(1, 64)
    avg3 = Fraction(0)
    for g in g_signs:
        p_post = [p * (1 + e3 * compute_vec_dot(g, z)) for p, z in zip(probs2, z2_list)]
        _, _, _, t3p, _ = compute_central_moments_3d(pts2, p_post)
        avg3 += Fraction(1, 4) * sum(
            (t3p[i][j][k] ** 2 for i in range(2) for j in range(2) for k in range(2)),
            Fraction(0),
        )
    y1, y2, y3 = diffs[0], diffs[1], (avg3 - t3_sq_old) / (e3 * e3)
    # y(t) = c2 + c4 * t + c6 * t^2 at t = 1/256, 1/1024, 1/4096 (ratios 16 : 4 : 1)
    # Lagrange interpolation at t = 0 for nodes (16, 4, 1):
    # w16 = (0-4)(0-1)/((16-4)(16-1)) = 4/180 = 1/45
    # w4  = (0-16)(0-1)/((4-16)(4-1)) = 16/(-36) = -4/9
    # w1  = (0-16)(0-4)/((1-16)(1-4)) = 64/45
    c2_exact = Fraction(1, 45) * y1 - Fraction(4, 9) * y2 + Fraction(64, 45) * y3
    assert c2_exact == k4_sq - cross_term

    # (d) Exact refinement identity E[T_3'' - T_3'] = -E[Sym_3(d otimes Delta)] - E[d^3]
    # Split probs2 into two children: child0 on indices {0, 1}, child1 on indices {2, 3}
    w0 = probs2[0] + probs2[1]
    w1 = probs2[2] + probs2[3]
    p_c0 = [probs2[0] / w0, probs2[1] / w0, Fraction(0), Fraction(0)]
    p_c1 = [Fraction(0), Fraction(0), probs2[2] / w1, probs2[3] / w1]
    m_c0, _, sig_c0, t3_c0, _ = compute_central_moments_3d(pts2, p_c0)
    m_c1, _, sig_c1, t3_c1, _ = compute_central_moments_3d(pts2, p_c1)
    d_c0 = [m_c0[i] - m2[i] for i in range(2)]
    d_c1 = [m_c1[i] - m2[i] for i in range(2)]
    del_c0 = compute_mat_sub(sig_c0, sig2)
    del_c1 = compute_mat_sub(sig_c1, sig2)
    for i in range(2):
        assert w0 * d_c0[i] + w1 * d_c1[i] == 0
        for j in range(2):
            assert w0 * del_c0[i][j] + w1 * del_c1[i][j] == -(w0 * d_c0[i] * d_c0[j] + w1 * d_c1[i] * d_c1[j])
            for k in range(2):
                lhs = w0 * t3_c0[i][j][k] + w1 * t3_c1[i][j][k] - t3_2[i][j][k]
                rhs = Fraction(0)
                for wt, dv, dl in ((w0, d_c0, del_c0), (w1, d_c1, del_c1)):
                    sym_d = dv[i] * dl[j][k] + dv[j] * dl[i][k] + dv[k] * dl[i][j]
                    rhs -= wt * (sym_d + dv[i] * dv[j] * dv[k])
                assert lhs == rhs

    # (e) Potential constant identities (exact algebraic balance):
    # P_0 = 6 B^(1/2) R_0, Q_0 = 320 B^(3/2) R_0, D_* = 160 B^(5/2) R_0
    # Non-decrease coefficient: Q_0/2 - 4 P_0 B - 144 B^2 R_0^2 / P_0 - 112 B^(3/2) R_0 = 160 - 24 - 24 - 112 = 0
    assert Fraction(320, 2) - 4 * 6 - Fraction(144, 6) - 112 == 0
    # Divergence constant: (4 + 6 + 320) / 160 = 33 / 16
    assert Fraction(4 + 6 + 320, 160) == Fraction(33, 16)
    # ||K||_F^2 constant: 6*4 + 2*6 + 160/2 = 24 + 12 + 80 = 116 < 121 = 11^2
    assert 6 * 4 + 2 * 6 + Fraction(160, 2) == 116
    assert 116 < 11 * 11

    # (f) Singular covariance split Q^0 = Gamma_0 L_0^+ Q, Q^1 = J_0 L_0^+ Q on 3x3 with inert 3rd axis
    # Gamma_0 = diag(4, 2, 0), J_0 = [[1, 1, 0], [1, 1, 0], [0, 0, 0]], L_0 = [[5, 1, 0], [1, 3, 0], [0, 0, 0]]
    # L_0^+ active block = (1/14) [[3, -1], [-1, 5]]
    G0 = [[Fraction(4), Fraction(0), Fraction(0)], [Fraction(0), Fraction(2), Fraction(0)], [Fraction(0), Fraction(0), Fraction(0)]]
    J0 = [[Fraction(1), Fraction(1), Fraction(0)], [Fraction(1), Fraction(1), Fraction(0)], [Fraction(0), Fraction(0), Fraction(0)]]
    L0 = compute_mat_add(G0, J0)
    L0p = [
        [Fraction(3, 14), Fraction(-1, 14), Fraction(0)],
        [Fraction(-1, 14), Fraction(5, 14), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0)],
    ]
    # Check L_0 L_0^+ = diag(1, 1, 0)
    P_rng = compute_mat_mul(L0, L0p)
    assert P_rng == [[Fraction(1), Fraction(0), Fraction(0)], [Fraction(0), Fraction(1), Fraction(0)], [Fraction(0), Fraction(0), Fraction(0)]]
    # Check Gamma_0 - Gamma_0 L_0^+ Gamma_0 is PSD (active 2x2 has diag >= 0 and det >= 0)
    D_g = compute_mat_sub(G0, compute_mat_mul(compute_mat_mul(G0, L0p), G0))
    assert D_g[0][0] >= 0 and D_g[1][1] >= 0 and D_g[0][0] * D_g[1][1] - D_g[0][1] * D_g[1][0] >= 0
    # Check J_0 - J_0 L_0^+ J_0 is PSD
    D_j = compute_mat_sub(J0, compute_mat_mul(compute_mat_mul(J0, L0p), J0))
    assert D_j[0][0] >= 0 and D_j[1][1] >= 0 and D_j[0][0] * D_j[1][1] - D_j[0][1] * D_j[1][0] >= 0

    print("SECTION 4 PASS: 5-line contraction, tightness witness, exact order-e^2 & refinement, potential 116<121, singular split")
    return 10


# ---------------------------------------------------------------------------
# Section 5: Ball localization & non-unit atom failure control
# ---------------------------------------------------------------------------
def check_sphere_atom_identity(vectors, probs):
    """Test whether the unit-sphere identity ||u_y||^2 - s_tr == -2 (E v)^T u_y holds for all atoms."""
    dim = len(vectors[0])
    assert sum(probs, Fraction(0)) == 1
    mean = [Fraction(0) for _ in range(dim)]
    for p, v in zip(probs, vectors):
        for i in range(dim):
            mean[i] += p * v[i]
    u_list = [[v[i] - mean[i] for i in range(dim)] for v in vectors]
    s_tr = sum((p * compute_vec_dot(u, u) for p, u in zip(probs, u_list)), Fraction(0))
    for idx, u in enumerate(u_list):
        lhs = compute_vec_dot(u, u) - s_tr
        rhs = -2 * compute_vec_dot(mean, u)
        if lhs != rhs:
            raise ValueError(
                "NONUNIT_SPHERE_IDENTITY_FAIL: atom %d has lhs=%s != rhs=%s"
                % (idx, lhs, rhs)
            )
    return assert_exact(s_tr, "s_tr")


def verify_ball_localization_and_nonunit_atoms():
    # Concrete 2D point set on the unit circle S^1: 4 tight points near (1, 0) plus 1 outlier at (-1, 0).
    # Use Pythagorean triples so every point has EXACT unit norm!
    # (1, 0), (40/41, 9/41), (40/41, -9/41), (319/320? No, use (119/169, 120/169)? Let's pick tight ones!)
    # Exact Pythagorean points near (1, 0):
    # t = 1/10 -> ((1-t^2)/(1+t^2), 2t/(1+t^2)) = (99/101, 20/101)
    # t = -1/10 -> (99/101, -20/101)
    # t = 1/20 -> (399/401, 40/401)
    # t = -1/20 -> (399/401, -40/401)
    pts = [
        [Fraction(1, 1), Fraction(0, 1)],
        [Fraction(99, 101), Fraction(20, 101)],
        [Fraction(99, 101), Fraction(-20, 101)],
        [Fraction(399, 401), Fraction(40, 401)],
        [Fraction(399, 401), Fraction(-40, 401)],
        [Fraction(-1, 1), Fraction(0, 1)],
    ]
    for v in pts:
        assert compute_vec_dot(v, v) == 1

    # Cluster A_* = pts[0:5] fits inside ball centered at x_* = (1, 0) of radius D = 1/4:
    x_star = [Fraction(1, 1), Fraction(0, 1)]
    D_val = Fraction(1, 4)
    for v in pts[:5]:
        diff = [v[0] - x_star[0], v[1] - x_star[1]]
        assert compute_vec_dot(diff, diff) <= D_val * D_val

    # Rescale A_* into unit ball: tilde_v_y = (v_y - x_*) / D
    rescaled = [[(v[0] - x_star[0]) / D_val, (v[1] - x_star[1]) / D_val] for v in pts[:5]]
    norms_sq = [compute_vec_dot(rv, rv) for rv in rescaled]
    assert all(ns <= 1 for ns in norms_sq)
    # Verify strictly non-unit norms occur (pts[0] maps to origin (0, 0), norm 0!)
    assert norms_sq[0] == 0 and norms_sq[1] < 1

    # Compare objective |A| / D^p at p = 2:
    # Full set (6 points, D = 1) gives 6 / 1^2 = 6; cluster (5 points, D = 1/4) gives 5 / (1/16) = 80 > 6!
    assert Fraction(5, 1) / (D_val * D_val) == 80 > Fraction(6, 1)

    # Verify unit-sphere identity DOES hold on original S^1 points pts[:5] with uniform law
    unif5 = [Fraction(1, 5)] * 5
    s_orig = check_sphere_atom_identity(pts[:5], unif5)
    assert s_orig > 0

    # Verify binary relative entropy inequality on an explicit (q0, q1) pair:
    # D_bin(q1 || q0) = q1 ln(q1/q0) + (1-q1) ln((1-q1)/(1-q0)) >= q1 ln(1/q0) - ln 2
    q0 = Fraction(1, 1000)
    q1 = Fraction(1, 10)
    ln_q1q0_lo, ln_q1q0_hi = compute_ln_bounds(q1 / q0)
    ln_c_lo, ln_c_hi = compute_ln_bounds((1 - q1) / (1 - q0))
    ln_inv_q0_lo, ln_inv_q0_hi = compute_ln_bounds(Fraction(1, 1) / q0)
    ln2_lo, ln2_hi = compute_ln_bounds(Fraction(2, 1))
    d_bin_lo = q1 * ln_q1q0_lo + (1 - q1) * ln_c_lo
    rhs_hi = q1 * ln_inv_q0_hi - ln2_lo
    assert d_bin_lo >= rhs_hi

    print("SECTION 5 PASS: ball localization, rescaled non-unit norms, S^1 atom identity, binary KL bound")
    return 5


# ---------------------------------------------------------------------------
# Section 6: W18-09 Vandermonde circuit fix (t = 0, 1, 2, 3) & Parseval check
# ---------------------------------------------------------------------------
def check_cofactor_sign_changes(scores, t):
    """Test whether all (t+1)-Vandermonde cofactor sums of scores on i=0..5 have identical strict sign.

    Returns the exact number of consecutive sign changes of scores.
    Raises ValueError('NONCONSTANT_CIRCUIT_SIGNS') if circuit signs are zero or vary.
    """
    n = len(scores)
    assert n == 6
    # Generate all increasing (t+1)-subsets of {0, ..., 5}
    subsets = []

    def gen(start, cur):
        if len(cur) == t + 1:
            subsets.append(tuple(cur))
            return
        for idx in range(start, n):
            cur.append(idx)
            gen(idx + 1, cur)
            cur.pop()

    gen(0, [])
    circuit_signs = set()
    for sub in subsets:
        total = Fraction(0)
        for pos in range(t + 1):
            others = [sub[j] for j in range(t + 1) if j != pos]
            # Build t x t Vandermonde matrix on `others`
            vmat = [[Fraction(x ** p, 1) for x in others] for p in range(t)]
            minor = compute_det_exact(vmat)
            total += sign_from_parity(pos) * minor * Fraction(scores[sub[pos]])
        if total == 0:
            raise ValueError("NONCONSTANT_CIRCUIT_SIGNS: zero circuit sum at t=%d, sub=%r" % (t, sub))
        circuit_signs.add(1 if total > 0 else -1)
    if len(circuit_signs) != 1:
        raise ValueError("NONCONSTANT_CIRCUIT_SIGNS: multiple signs %r at t=%d" % (circuit_signs, t))
    # Count sign changes using consecutive products < 0
    changes = 0
    for i in range(n - 1):
        prod = Fraction(scores[i]) * Fraction(scores[i + 1])
        assert prod != 0
        if prod < 0:
            changes += 1
    assert changes <= t
    return changes


def verify_w18_09_circuit_fix_and_log_tests():
    # First confirm binary {-1, +1}^6 yields 2 positive cases at t=0 and 0 at t=1,2,3 (explaining W18-09 Minor 1)
    bin_counts = []
    for t in range(4):
        cnt = 0
        for mask in range(64):
            vec = [1 if ((mask >> i) & 1) else -1 for i in range(6)]
            try:
                check_cofactor_sign_changes(vec, t)
                cnt += 1
            except ValueError:
                pass
        bin_counts.append(cnt)
    assert bin_counts == [2, 0, 0, 0]

    # Now supplement with p_t(i) = prod_{j=0}^{t-1} (2*i - 2*j - 1) for i = 0..5, t = 0, 1, 2, 3!
    poly_changes = []
    for t in range(4):
        scores = []
        for i in range(6):
            val = 1
            for j in range(t):
                val *= 2 * i - 2 * j - 1
            scores.append(val)
        ch = check_cofactor_sign_changes(scores, t)
        assert ch == t
        poly_changes.append(ch)
    assert poly_changes == [0, 1, 2, 3]

    # Exact Parseval identity on K = 4 bits (N = 16) with unequal rational law q and subset Q
    K_bits = 4
    N_size = 1 << K_bits
    raw_w = [i + 1 for i in range(N_size)]
    w_sum = sum(raw_w)
    q_law = [Fraction(w, w_sum) for w in raw_w]
    Q_set = [1, 3, 5, 8, 12, 15]
    q_Q = sum((q_law[y] for y in Q_set), Fraction(0))
    # Compute sum_x (E_{q|Q}[H_{xy}])^2 directly
    lhs_parseval = Fraction(0)
    for x in range(N_size):
        mean_h = Fraction(0)
        for y in Q_set:
            mean_h += (q_law[y] / q_Q) * compute_walsh_entry(x, y)
        lhs_parseval += mean_h * mean_h
    rhs_parseval = N_size * sum(((q_law[y] / q_Q) ** 2 for y in Q_set), Fraction(0))
    assert lhs_parseval == rhs_parseval
    assert lhs_parseval <= N_size * max(q_law) / q_Q

    print(
        "SECTION 6 PASS: W18-09 circuit fix verified (binary=%r, p_t changes=%r); K=4 Parseval exact (%s)"
        % (bin_counts, poly_changes, lhs_parseval)
    )
    return 6


# ---------------------------------------------------------------------------
# Section 7: Milestone 3 barriers
# ---------------------------------------------------------------------------
def check_tilt_noncollapse(lam_times_K, b0=Fraction(49, 50)):
    """Check whether uniform agreement b0 beats a single-entry point mass (score 1, weight 2^(-2 lam K))."""
    lam_K = Fraction(lam_times_K)
    if lam_K <= 0:
        raise ValueError("Nonpositive tilt")
    # Point mass achieves objective 2^(-2 lam K) = exp(-2 lam K ln 2).
    # Uniform achieves at least b0. Point mass strictly beats uniform if 2 lam K ln 2 < ln(1/b0).
    ln2_lo, ln2_hi = compute_ln_bounds(Fraction(2, 1))
    ln_inv_b0_lo, ln_inv_b0_hi = compute_ln_bounds(Fraction(1, 1) / b0)
    if 2 * lam_K * ln2_hi < ln_inv_b0_lo:
        raise ValueError(
            "POINT_MASS_COLLAPSE: 2*lam*K*ln2 < ln(1/b0) allows 1x1 block to beat uniform"
        )
    assert 2 * lam_K * ln2_lo > ln_inv_b0_hi
    return True


def verify_milestone3_barriers():
    # (a) Exact odd Chebyshev coefficients c_j = -(8/pi) sin(j pi/2) / (j(j^2 - 4)) for j = 1, 3, 5, 7, 9
    # Verify exact rational integral (4) * int_0^{pi/2} cos^2(t) cos(j t) dt = -8 sin(j pi/2) / (j(j^2 - 4))
    # Using cos^2(t) cos(j t) = (1/2) cos(j t) + (1/4) cos((j-2) t) + (1/4) cos((j+2) t)
    # and int_0^{pi/2} cos(m t) dt = sin(m pi/2) / m for odd m (and note sin(-t) = -sin(t) for j=1 -> m=-1 gives +1)
    for j in (1, 3, 5, 7, 9):
        s_j = 1 if (j % 4 == 1) else -1
        # m1 = j, m2 = j - 2, m3 = j + 2
        def int_cos_odd(m):
            if m < 0:
                m = -m
            sm = 1 if (m % 4 == 1) else -1
            return Fraction(sm, m)

        val_times_pi = 4 * (
            Fraction(1, 2) * int_cos_odd(j)
            + Fraction(1, 4) * int_cos_odd(j - 2)
            + Fraction(1, 4) * int_cos_odd(j + 2)
        )
        formula = Fraction(-8 * s_j, j * (j * j - 4))
        assert val_times_pi == formula

    # (b) Exact trigonometric verification of K_{N_0} cosine coefficients and lower bound at N_0 = 4, 8, 16.
    # For U_{N_0}(phi) = 2 sum_{m >= 1} a_m cos(m phi), compute the linear combination
    # 2 [ cos(m(theta - pi/2 - delta)) - cos(m(theta - pi/2 + delta))
    #   + cos(m(theta + pi/2 + delta)) - cos(m(theta + pi/2 - delta)) ]
    # as exact rational coefficients of (cos(m theta) cos(m delta), cos(m theta) sin(m delta),
    # sin(m theta) cos(m delta), sin(m theta) sin(m delta)) for every residue m mod 4 in {0, 1, 2, 3}.
    def expand_cos_shift(m_mod4, sign_pi2, sign_delta):
        # Expand cos(m theta + sign_pi2 * (m pi/2) + sign_delta * (m delta))
        # First shift by sign_pi2 * (m pi/2): cos(A + B) = cos(A)cos(B) - sin(A)sin(B)
        # where (cos(m pi/2), sin(m pi/2)) for m mod 4 = 0,1,2,3 is (1,0), (0,1), (-1,0), (0,-1).
        table = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        cp, sp = table[m_mod4]
        sp_signed = sign_pi2 * sp
        # cos(m theta + sign_delta m delta + shift)
        # = cp * cos(m theta + sign_delta m delta) - sp_signed * sin(m theta + sign_delta m delta)
        # Expand cos(m theta + sd m delta) = ct cd - sd st sd_t
        # Expand sin(m theta + sd m delta) = st cd + sd ct sd_t
        c_ct_cd = Fraction(cp, 1)
        c_ct_sd = Fraction(-sp_signed * sign_delta, 1)
        c_st_cd = Fraction(-sp_signed, 1)
        c_st_sd = Fraction(-cp * sign_delta, 1)
        return (c_ct_cd, c_ct_sd, c_st_cd, c_st_sd)

    for m_mod4 in range(4):
        t1 = expand_cos_shift(m_mod4, -1, -1)  # +U(theta - pi/2 - delta)
        t2 = expand_cos_shift(m_mod4, -1, +1)  # -U(theta - pi/2 + delta)
        t3 = expand_cos_shift(m_mod4, +1, +1)  # +U(theta + pi/2 + delta)
        t4 = expand_cos_shift(m_mod4, +1, -1)  # -U(theta + pi/2 - delta)
        # Multiply by 2 (from U_{N_0}(phi) = 2 sum a_m cos(m phi))
        comb = tuple(2 * (t1[i] - t2[i] + t3[i] - t4[i]) for i in range(4))
        expected_sin_pi2 = [0, 1, 0, -1][m_mod4]
        # Must equal (0, -8 * sin(m pi/2), 0, 0), i.e. -8 a_m sin(m pi/2) sin(m delta) cos(m theta)
        assert comb == (Fraction(0), Fraction(-8 * expected_sin_pi2, 1), Fraction(0), Fraction(0))

    # On odd m in [2 N_0, 4 N_0], a_m = 1 and m*delta in [pi/4, pi/2] -> sin(m*delta) >= 1/sqrt(2) > 1/2.
    # Direct exact sum of (1/2) * (8 * 1 * 1/2) * (8 / (m(m^2 - 4))) = 16 / (m(m^2 - 4))
    # over odd m in [2 N_0, 4 N_0] exceeds 1 / (4 N_0^2) -> dividing by 24 gives > 1 / (96 N_0^2) (times 1/pi).
    for N_deg in (4, 8, 16):
        sum_exact = Fraction(0)
        count_odd = 0
        for m in range(2 * N_deg + 1, 4 * N_deg, 2):
            sum_exact += Fraction(16, m * (m * m - 4))
            count_odd += 1
        assert count_odd == N_deg
        assert sum_exact > Fraction(1, 4 * N_deg * N_deg)
        assert sum_exact / 24 > Fraction(1, 96 * N_deg * N_deg)

    # Check truncation tail for polynomial with sum |a_j| <= M_1 >= 100 at N_0 = ceil(10 ln M_1):
    # (1/2)^N_0 * M_1 <= M_1^(1 - 10 ln 2) < M_1^(-5) since 10 ln 2 - 1 > 5
    ln2_lo, ln2_hi = compute_ln_bounds(Fraction(2, 1))
    ln100_lo, ln100_hi = compute_ln_bounds(Fraction(100, 1))
    assert 10 * ln2_lo - 1 > 5
    # N_0 <= 11 ln M_1 since ln 100 > 4 > 1
    assert ln100_lo > 4
    # Tail absorption: 4 * 192 * 4 * 121 = 371712 < 10^6 and 10^6 * (ln 100)^2 < 100^5
    assert 4 * 192 * 4 * 121 == 371712
    assert 371712 < 10 ** 6
    assert (10 ** 6) * ln100_hi * ln100_hi < 100 ** 5
    # For M_1 = 2^(K/2): ((ln 2)/2)^2 < 1/8 -> 1 / (10^6 (ln M_1)^2) > 8 / (10^6 K^2) > 1 / (200000 K^2)
    assert (ln2_hi * Fraction(1, 2)) ** 2 < Fraction(1, 8)
    assert Fraction(8, 10 ** 6) > Fraction(1, 200000)

    # (c) Variational tilt collapse check: lambda = 1/K passes; threshold ln(50/49)/(2 ln 2) > 1/70
    assert check_tilt_noncollapse(Fraction(1, 1))
    ln2_lo, ln2_hi = compute_ln_bounds(Fraction(2, 1))
    ln5049_lo, _ = compute_ln_bounds(Fraction(50, 49))
    assert ln5049_lo / (2 * ln2_hi) > Fraction(1, 70)

    # (d) Affine sub-Hadamard restriction rank preservation witness: K = 4 -> K' = 3, rank r = 4
    # Construct a 16x16 rank-4 matrix X = U V^T using Vandermonde rows u_x = (1, x, x^2, x^3)
    # and v_y = (1, y, y^2, y^3). Every 4x4 submatrix is nonsingular -> every K'=3 (8x8) affine coset has rank 4!
    r_w = 4
    U_rows = [[Fraction(x ** p, 1) for p in range(r_w)] for x in range(16)]
    V_cols = [[Fraction(y ** p, 1) for p in range(r_w)] for y in range(16)]
    X_full = [[compute_vec_dot(U_rows[x], V_cols[y]) for y in range(16)] for x in range(16)]
    assert compute_matrix_rank_exact(X_full) == r_w
    # Restrict to affine coset x in {0..7}, y in {8..15} (dimension K' = 3)
    X_sub = [[X_full[x][y] for y in range(8, 16)] for x in range(0, 8)]
    r_sub = compute_matrix_rank_exact(X_sub)
    assert r_sub == r_w
    # Ratio r' / (K')^2 strictly worsens: 4/9 > 4/16
    assert Fraction(r_sub, 3 * 3) > Fraction(r_w, 4 * 4)

    print(
        "SECTION 7 PASS: Milestone 3 barriers verified (Chebyshev c_1..c_9, exact K_{N_0} coeff -8, N_0=4,8,16, tilt floor, K=4->3 affine rank=4)"
    )
    return 10


# ---------------------------------------------------------------------------
# Section 8: Boundaries B8 and B10
# ---------------------------------------------------------------------------
def verify_boundaries_b1_to_b12():
    # B8: 1-bit T_eta(a, b; x, y) = (H(a, x xor y) + eta [a = x]) (H(b, x xor y) + eta [b = y])
    for eta, expected_supp in ((Fraction(0), 4), (Fraction(1, 2), 16)):
        total_nonzero = 0
        for x in (0, 1):
            for y in (0, 1):
                z = x ^ y
                hat = {}
                for u in (0, 1):
                    for v in (0, 1):
                        val = Fraction(0)
                        for a in (0, 1):
                            for b in (0, 1):
                                t_ab = (compute_walsh_entry(a, z) + (eta if a == x else Fraction(0))) * (
                                    compute_walsh_entry(b, z) + (eta if b == y else Fraction(0))
                                )
                                val += t_ab * compute_walsh_entry(a, u) * compute_walsh_entry(b, v)
                        # Check closed form (2[u=z] + eta H(u, x))(2[v=z] + eta H(v, y))
                        cf = (
                            (Fraction(2) if u == z else Fraction(0)) + eta * compute_walsh_entry(u, x)
                        ) * (
                            (Fraction(2) if v == z else Fraction(0)) + eta * compute_walsh_entry(v, y)
                        )
                        assert val == cf
                        hat[(u, v)] = val
                        if val != 0:
                            total_nonzero += 1
                peak_val = abs(hat[(z, z)])
                for key, val in hat.items():
                    if key != (z, z):
                        assert abs(val) < peak_val
                if eta == 0:
                    assert peak_val == Fraction(4)
                else:
                    assert peak_val == (Fraction(25, 4) if x == y else Fraction(15, 4))
        assert total_nonzero == expected_supp

    # B10: Rank-one positive multiplier uv^T vs diag(u) H_2 diag(v)
    u_vec = [Fraction(1), Fraction(2), Fraction(3), Fraction(4)]
    v_vec = [Fraction(2), Fraction(3), Fraction(5), Fraction(7)]
    mult_mat = [[u_vec[i] * v_vec[j] for j in range(4)] for i in range(4)]
    scaled_h = [[u_vec[i] * compute_walsh_entry(i, j) * v_vec[j] for j in range(4)] for i in range(4)]
    assert compute_matrix_rank_exact(mult_mat) == 1
    assert compute_matrix_rank_exact(scaled_h) == 4

    print("SECTION 8 PASS: Boundaries B8 (T_eta supports 4 & 16, peaks 4, 25/4, 15/4) and B10 (ranks 1 & 4) verified")
    return 4


# ---------------------------------------------------------------------------
# Section 9: Eight positive-before-mutation negative controls
# ---------------------------------------------------------------------------
def verify_negative_controls():
    rejected = []

    def run_control(name, expected_tag, valid_fn, mutated_fn):
        # First verify valid fixture passes the real checker
        valid_fn()
        # Now require the same checker to reject the mutated input at expected_tag
        caught = False
        try:
            mutated_fn()
        except ValueError as exc:
            msg = str(exc)
            if expected_tag not in msg:
                raise AssertionError(
                    "Control %s raised wrong error: %s (expected tag %s)" % (name, msg, expected_tag)
                )
            caught = True
        if not caught:
            raise AssertionError("Control %s FAILED to reject mutated input!" % name)
        rejected.append((name, expected_tag))

    # NC1: Reject u = K / C^12 (mandatory Blueprint 2.3 control)
    run_control(
        "NC1_reject_u_K_over_C12",
        "STAGE2_CS_VIOLATED",
        lambda: check_stage2_budget(14, "new"),
        lambda: check_stage2_budget(12, "new"),
    )

    # NC2: Reject omitted square root on J in Lemma 5 (mandatory Blueprint 2.3 control)
    run_control(
        "NC2_reject_omitted_sqrt_on_J",
        "LEMMA5_MISSING_SQRT_ON_J",
        lambda: check_lemma5_margin(Fraction(10), Fraction(1, 10 ** 7), Fraction(1, 10), use_sqrt=True),
        lambda: check_lemma5_margin(Fraction(10), Fraction(1, 10000), Fraction(1, 10), use_sqrt=False),
    )

    # NC3: Reject old unit-sphere atom identity applied to scaled non-unit ball vector (mandatory Blueprint 2.3)
    s1_vecs = [
        [Fraction(1, 1), Fraction(0, 1)],
        [Fraction(3, 5), Fraction(4, 5)],
        [Fraction(3, 5), Fraction(-4, 5)],
    ]
    ball_vecs = [
        [Fraction(0, 1), Fraction(0, 1)],
        [Fraction(1, 2), Fraction(1, 2)],
        [Fraction(1, 2), Fraction(-1, 2)],
    ]
    p3 = [Fraction(1, 3), Fraction(1, 3), Fraction(1, 3)]
    run_control(
        "NC3_reject_nonunit_sphere_atom_identity",
        "NONUNIT_SPHERE_IDENTITY_FAIL",
        lambda: check_sphere_atom_identity(s1_vecs, p3),
        lambda: check_sphere_atom_identity(ball_vecs, p3),
    )

    # NC4: Reject substituting r = C K into decreasing r^(-1/4) factor alone (before substituting B = L r / p)
    run_control(
        "NC4_reject_decreasing_r_alone",
        "DECREASING_R_SUBSTITUTION_ERROR",
        lambda: check_unpadded_r_monotonicity(Fraction(-1, 4), Fraction(5, 4)),
        lambda: check_unpadded_r_monotonicity(Fraction(-1, 4), Fraction(0, 1)),
    )

    # NC5: Reject omitting U_1 absorption when B_{Y1} spikes on F^perp
    tau_F_ex = Fraction(1, 20)
    B_Y1_ex = [
        [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1, 10), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1, 4), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(1, 25)],
    ]
    h_in_u1_perp = [Fraction(0), Fraction(0), Fraction(0), Fraction(1)]
    h_in_u1 = [Fraction(0), Fraction(0), Fraction(1), Fraction(0)]
    run_control(
        "NC5_reject_unabsorbed_U1_spike",
        "UNABSORBED_U1_SPIKE",
        lambda: check_h_quadratic_bound(B_Y1_ex, h_in_u1_perp, tau_F_ex),
        lambda: check_h_quadratic_bound(B_Y1_ex, h_in_u1, tau_F_ex),
    )

    # NC6: Reject perfectly correlated cell draws violating independent-cell sum variance
    p_cell = [
        (Fraction(1, 2), [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(-1)]]),
        (Fraction(1, 2), [[Fraction(-1), Fraction(0)], [Fraction(0), Fraction(1)]]),
    ]
    B_zero = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]]
    run_control(
        "NC6_reject_correlated_cell_variance",
        "CORRELATED_CELL_VARIANCE_EXCEEDED",
        lambda: check_independent_cell_variance([p_cell, p_cell, p_cell], B_zero, correlated=False),
        lambda: check_independent_cell_variance([p_cell, p_cell, p_cell], B_zero, correlated=True),
    )

    # NC7: Reject sign-flipped p_2(i) in W18-09 Vandermonde cofactor check
    p2_valid = [(2 * i - 1) * (2 * i - 3) for i in range(6)]
    p2_flipped = list(p2_valid)
    p2_flipped[5] = -p2_flipped[5]  # introduces a 3rd sign change (3 > t = 2)
    run_control(
        "NC7_reject_extra_sign_change_cofactors",
        "NONCONSTANT_CIRCUIT_SIGNS",
        lambda: check_cofactor_sign_changes(p2_valid, 2),
        lambda: check_cofactor_sign_changes(p2_flipped, 2),
    )

    # NC8: Reject lowering variational tilt lambda below ln(50/49)/(2 K ln 2)
    run_control(
        "NC8_reject_low_tilt_point_mass_collapse",
        "POINT_MASS_COLLAPSE",
        lambda: check_tilt_noncollapse(Fraction(1, 1)),
        lambda: check_tilt_noncollapse(Fraction(1, 100)),
    )

    # NC9: Reject coarse chained coefficient 10^(-6) in equation (1.2) at K = 10^40000
    run_control(
        "NC9_reject_coarse_chained_coeff",
        "CHAINED_COROLLARY_INCONSISTENT",
        lambda: check_chained_corollary_12(Fraction(5, 10 ** 6), 40000),
        lambda: check_chained_corollary_12(Fraction(1, 10 ** 6), 40000),
    )

    print("SECTION 9 PASS: %d negative controls passed valid fixture and rejected mutated input:" % len(rejected))
    for name, tag in rejected:
        print("  REJECTED [%s] -> %s" % (name, tag))
    return len(rejected)


def main():
    pos_counts = []
    pos_counts.append(verify_rational_enclosures())
    pos_counts.append(verify_exponent_ledger_and_thresholds())
    pos_counts.append(verify_u1_absorption_and_cell_variance())
    pos_counts.append(verify_posterior_contraction_and_infinitesimal_potential())
    pos_counts.append(verify_ball_localization_and_nonunit_atoms())
    pos_counts.append(verify_w18_09_circuit_fix_and_log_tests())
    pos_counts.append(verify_milestone3_barriers())
    pos_counts.append(verify_boundaries_b1_to_b12())
    neg_count = verify_negative_controls()
    total_pos = sum(pos_counts)
    print(
        "ALL VERIFICATIONS PASSED: positive_checks=%d, negative_controls_rejected=%d"
        % (total_pos, neg_count)
    )


if __name__ == "__main__":
    main()
