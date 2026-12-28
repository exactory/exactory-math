"""Exact rational verifier for Phase 16 Wave 20 Lane 04 (W20-04, Revision 2).

Verifies all finite exact arithmetic, conservative directed rational logarithm
enclosures, monotone alpha < 1/82 B6 thresholds, exact rational-power checks,
dyadic and slow-window shell conversions, exceptional-entry budgets, exact
rational SVD and Frobenius rank residuals (including full invariant block
verification under positive diagonal scaling), permutation valuation
certificates (including numerator-denominator cancellations and forced
cancellation of tied minimum-weight terms), finite adaptive tree resistance,
W19-04 non-Laurent instantiation, erasure survival inequalities, boundary
checks (B1-B12), and 22 working non-hardcoded negative controls.

Uses Python standard library integers and fractions.Fraction only (zero floats,
zero int.bit_count(), zero int/int divisions, zero negative-exponent integer
powers). Compatible with Python 3.9.6 and Python 3.12.8.
"""

from fractions import Fraction
import itertools
import math


def compute_parity_sign(n):
    """Return (-1)^n using exact integer parity without exponentiation."""
    return 1 - 2 * (n % 2)


def compute_walsh_entry(bits, x, y):
    """Return H_bits(x, y) = (-1)^{x . y} without int.bit_count()."""
    dot_mod_2 = 0
    v = x & y
    while v:
        dot_mod_2 ^= v & 1
        v >>= 1
    return compute_parity_sign(dot_mod_2)


def build_walsh_matrix(bits):
    """Build exact 2^bits by 2^bits Walsh-Hadamard matrix over Fraction."""
    size = 1 << bits
    return [
        [Fraction(compute_walsh_entry(bits, x, y)) for y in range(size)]
        for x in range(size)
    ]


def enclose_ln_gt_one(y, terms=25):
    """Return conservative rational enclosure (lo, hi) for ln(y) when y > 1.

    Uses ln(y) = 2 * sum_{k>=0} z^{2k+1} / (2k + 1) for z = (y - 1) / (y + 1),
    bounding the positive tail geometrically by
    (2 / (2*terms + 1)) * z^{2*terms + 1} / (1 - z^2).
    """
    if not isinstance(y, Fraction) or y <= Fraction(1):
        raise ValueError("LN_DOMAIN_REQUIRES_Y_GT_1")
    z = (y - Fraction(1)) / (y + Fraction(1))
    z_sq = z * z
    one_minus_z_sq = Fraction(1) - z_sq
    if one_minus_z_sq <= Fraction(0):
        raise ValueError("LN_SERIES_DENOMINATOR_NONPOSITIVE")
    partial = Fraction(0)
    z_pow = z
    for k in range(terms):
        partial += z_pow / Fraction(2 * k + 1)
        z_pow *= z_sq
    lo = Fraction(2) * partial
    tail_hi = (Fraction(2) * z_pow) / (Fraction(2 * terms + 1) * one_minus_z_sq)
    hi = lo + tail_hi
    if lo >= hi:
        raise ValueError("LN_INTERVAL_DEGENERATE")
    return (lo, hi)


def build_ln_constants(terms=25):
    """Build certified rational enclosures for ln(2) and ln(10)."""
    ln_4_3 = enclose_ln_gt_one(Fraction(4, 3), terms)
    ln_3_2 = enclose_ln_gt_one(Fraction(3, 2), terms)
    ln2_iv = (ln_4_3[0] + ln_3_2[0], ln_4_3[1] + ln_3_2[1])
    ln_5_4 = enclose_ln_gt_one(Fraction(5, 4), terms)
    ln10_iv = (
        Fraction(3) * ln2_iv[0] + ln_5_4[0],
        Fraction(3) * ln2_iv[1] + ln_5_4[1],
    )
    return (ln2_iv, ln10_iv)


def enclose_ln_positive_fraction(x, ln2_iv, terms=25):
    """Return conservative rational enclosure (lo, hi) for ln(x), x > 0."""
    if not isinstance(x, Fraction) or x <= Fraction(0):
        raise ValueError("LN_ARGUMENT_NONPOSITIVE")
    if x == Fraction(1):
        return (Fraction(0), Fraction(0))
    if x < Fraction(1):
        inv_iv = enclose_ln_positive_fraction(Fraction(1) / x, ln2_iv, terms)
        return (-inv_iv[1], -inv_iv[0])
    shift = x.numerator.bit_length() - x.denominator.bit_length()
    if shift < 0:
        shift = 0
    scale = Fraction(1 << shift)
    y = x / scale
    while y >= Fraction(2):
        shift += 1
        y = y / Fraction(2)
    while y < Fraction(1):
        shift -= 1
        y = y * Fraction(2)
    if y == Fraction(1):
        y_iv = (Fraction(0), Fraction(0))
    elif y <= Fraction(4, 3):
        y_iv = enclose_ln_gt_one(y, terms)
    else:
        shift += 1
        inv_half = Fraction(2) / y
        inv_iv = enclose_ln_gt_one(inv_half, terms)
        y_iv = (-inv_iv[1], -inv_iv[0])
    return (
        Fraction(shift) * ln2_iv[0] + y_iv[0],
        Fraction(shift) * ln2_iv[1] + y_iv[1],
    )


def scale_interval_pos(iv, factor):
    """Multiply interval (lo, hi) by a positive Fraction."""
    if factor <= Fraction(0):
        raise ValueError("INTERVAL_SCALE_NONPOSITIVE")
    return (iv[0] * factor, iv[1] * factor)


def add_intervals(iv_a, iv_b):
    """Add two rational intervals."""
    return (iv_a[0] + iv_b[0], iv_a[1] + iv_b[1])


def check_b6_rank_threshold(
    d_coeff,
    alpha,
    log_power,
    ln_k_iv,
    ln_k_min_10_40000_iv,
    ln2_iv,
    k_exact_pow10=None,
    ln10_iv=None,
):
    """Check whether rank bound R <= d_coeff * K^{1 + alpha} / (ln K)^{log_power}
    at dimension K strictly closes against W19-02 (1.2):
      r_K > 5 * 10^{-6} * K^{1 + 1/82} / (ln K)^{5/82}  for K >= 10^{40000}.

    When k_exact_pow10 is given as an exact integer exponent E (K = 10^E),
    verifies E >= 40000 exactly and computes ln_k_iv from ln10_iv internally.
    For general interval inputs (k_exact_pow10 is None), enforces conservative
    directed-interval comparison ln_k_iv[0] >= ln_k_min_10_40000_iv[1].
    """
    if d_coeff <= Fraction(0):
        raise ValueError("D_COEFF_NONPOSITIVE")
    if alpha < Fraction(0):
        raise ValueError("ALPHA_NEGATIVE")
    if log_power < Fraction(0):
        raise ValueError("LOG_POWER_NEGATIVE")

    if k_exact_pow10 is not None:
        if not isinstance(k_exact_pow10, int) or k_exact_pow10 < 40000:
            raise ValueError("K_BELOW_10_40000_THRESHOLD")
        if ln10_iv is None:
            raise ValueError("LN10_REQUIRED_FOR_EXACT_POW10")
        ln_k_iv = scale_interval_pos(ln10_iv, Fraction(k_exact_pow10))
    else:
        if ln_k_iv[0] > ln_k_iv[1] or ln_k_iv[0] <= Fraction(0):
            raise ValueError("INVALID_LN_K_INTERVAL")
        if ln_k_iv[0] < ln_k_min_10_40000_iv[1]:
            raise ValueError("K_BELOW_10_40000_THRESHOLD")

    endpoint_alpha = Fraction(1, 82)
    endpoint_log = Fraction(5, 82)
    if alpha > endpoint_alpha:
        raise ValueError("ALPHA_EXCEEDS_1_OVER_82")

    if alpha == endpoint_alpha:
        if log_power < endpoint_log:
            raise ValueError("ENDPOINT_ALPHA_INSUFFICIENT_LOG_SAVING")
        if log_power == endpoint_log:
            if Fraction(200000) * d_coeff > Fraction(1):
                raise ValueError("ENDPOINT_COEFF_EXCEEDS_5E_MINUS_6")
            return {
                "mode": "endpoint_exact_log",
                "coeff_slack": Fraction(1) - Fraction(200000) * d_coeff,
            }
        eta_log = log_power - endpoint_log
        ln_ln_k_lo = enclose_ln_positive_fraction(ln_k_iv[0], ln2_iv)[0]
        rhs_hi = enclose_ln_positive_fraction(Fraction(200000) * d_coeff, ln2_iv)[1]
        margin_lo = eta_log * ln_ln_k_lo - rhs_hi
        if margin_lo <= Fraction(0):
            raise ValueError("ENDPOINT_EXTRA_LOG_THRESHOLD_FAILED")
        return {
            "mode": "endpoint_extra_log",
            "log_margin_lo": margin_lo,
        }

    gamma = Fraction(1) - Fraction(82) * alpha
    net_log_num = Fraction(5) - Fraction(82) * log_power
    if net_log_num > Fraction(0):
        monotone_cut = net_log_num / gamma
        if ln_k_iv[0] <= monotone_cut:
            raise ValueError("BELOW_MONOTONE_REGION")
        monotone_slack = ln_k_iv[0] - monotone_cut
    else:
        monotone_slack = ln_k_iv[0]

    ln_ln_k_lo = enclose_ln_positive_fraction(ln_k_iv[0], ln2_iv)[0]
    ln_ln_k_hi = enclose_ln_positive_fraction(ln_k_iv[1], ln2_iv)[1]
    if net_log_num >= Fraction(0):
        lhs_lo = gamma * ln_k_iv[0] - net_log_num * ln_ln_k_hi
    else:
        lhs_lo = gamma * ln_k_iv[0] - net_log_num * ln_ln_k_lo
    rhs_hi = Fraction(82) * enclose_ln_positive_fraction(
        Fraction(200000) * d_coeff, ln2_iv
    )[1]
    margin_lo = lhs_lo - rhs_hi
    if margin_lo <= Fraction(0):
        raise ValueError("THRESHOLD_INEQUALITY_FAILED")
    return {
        "mode": "strict_sub_endpoint",
        "gamma": gamma,
        "monotone_slack": monotone_slack,
        "log82_margin_lo": margin_lo,
    }


def check_closed_form_k_eff(d_coeff, alpha, ln2_iv, ln10_iv):
    """Verify the closed-form effective threshold K_eff(D, alpha) satisfies both
    monotone region ln K > 5 / gamma and strict threshold inequality with > +5
    ln slack in K^gamma / (ln K)^5, with conservative overlap rejection.
    """
    gamma = Fraction(1) - Fraction(82) * alpha
    if gamma <= Fraction(0) or gamma > Fraction(1):
        raise ValueError("INVALID_GAMMA_FOR_K_EFF")
    m_d = Fraction(200000) * d_coeff
    if m_d < Fraction(1):
        m_d = Fraction(1)
    ln_md_iv = enclose_ln_positive_fraction(m_d, ln2_iv)
    ln_10_over_gamma_iv = enclose_ln_positive_fraction(Fraction(10) / gamma, ln2_iv)
    u_formula_iv = add_intervals(
        scale_interval_pos(ln_md_iv, Fraction(164) / gamma),
        scale_interval_pos(ln_10_over_gamma_iv, Fraction(10) / gamma),
    )
    ln_k_star_iv = scale_interval_pos(ln10_iv, Fraction(40000))
    if u_formula_iv[0] >= ln_k_star_iv[1]:
        res = check_b6_rank_threshold(
            d_coeff, alpha, Fraction(0), u_formula_iv, ln_k_star_iv, ln2_iv
        )
    elif ln_k_star_iv[0] >= u_formula_iv[1]:
        res = check_b6_rank_threshold(
            d_coeff,
            alpha,
            Fraction(0),
            None,
            ln_k_star_iv,
            ln2_iv,
            k_exact_pow10=40000,
            ln10_iv=ln10_iv,
        )
    else:
        raise ValueError("UNRESOLVED_OVERLAP_IN_K_EFF")
    if res["log82_margin_lo"] <= Fraction(5):
        raise ValueError("K_EFF_SLACK_BELOW_5")
    return res


def check_slow_window_shell(k_val, b_val):
    """Check slow-window parameters K = floor(sqrt(k)), n_win, and d_b <= K
    at a candidate midpoint b_val inside [ceil(k/2) + K, k - K].
    """
    if k_val < 16:
        raise ValueError("SLOW_WINDOW_K_TOO_SMALL")
    k_dim = math.isqrt(k_val)
    k_half_ceil = (k_val + 1) // 2
    n_win = (k_val - k_half_ceil) // (2 * k_dim)
    if b_val < k_half_ceil + k_dim or b_val > k_val - k_dim:
        raise ValueError("SLOW_WINDOW_MIDPOINT_OUT_OF_RANGE")
    if 5 * n_win <= k_dim:
        raise ValueError("SLOW_WINDOW_TOO_FEW_INTERVALS")
    log2_b_ceil = (b_val - 1).bit_length()
    d_b = 16 * log2_b_ceil
    if d_b > k_dim:
        raise ValueError("SLOW_WINDOW_DB_EXCEEDS_K")
    return {"k_dim": k_dim, "n_win": n_win, "d_b": d_b}


def check_panel_to_uniform_error(gamma_discard, eps_retained):
    """Check uniform Walsh error bound gamma + (1 - gamma) * eps <= 1/100."""
    if gamma_discard < Fraction(0) or gamma_discard >= Fraction(1):
        raise ValueError("INVALID_DISCARD_FRACTION")
    if eps_retained < Fraction(0) or eps_retained > Fraction(1):
        raise ValueError("INVALID_PANEL_ERROR")
    uniform_err = gamma_discard + (Fraction(1) - gamma_discard) * eps_retained
    if uniform_err > Fraction(1, 100):
        raise ValueError("UNIFORM_WALSH_ERROR_EXCEEDS_1_OVER_100")
    return uniform_err


def compute_exact_rank_fraction(mat):
    """Return exact rank of a rectangular matrix of Fraction entries."""
    rows = len(mat)
    if rows == 0:
        return 0
    cols = len(mat[0])
    work = [list(r) for r in mat]
    rank = 0
    for c in range(cols):
        pivot = None
        for r in range(rank, rows):
            if work[r][c] != Fraction(0):
                pivot = r
                break
        if pivot is None:
            continue
        if pivot != rank:
            work[rank], work[pivot] = work[pivot], work[rank]
        piv_val = work[rank][c]
        for r in range(rank + 1, rows):
            if work[r][c] != Fraction(0):
                factor = work[r][c] / piv_val
                for j in range(c, cols):
                    work[r][j] -= factor * work[rank][j]
        rank += 1
        if rank == rows:
            break
    return rank


def compute_exact_det_fraction(mat):
    """Return exact determinant of a square matrix of Fraction entries."""
    n = len(mat)
    work = [list(r) for r in mat]
    sign = Fraction(1)
    for k in range(n):
        pivot = None
        for r in range(k, n):
            if work[r][k] != Fraction(0):
                pivot = r
                break
        if pivot is None:
            return Fraction(0)
        if pivot != k:
            work[k], work[pivot] = work[pivot], work[k]
            sign = -sign
        piv_val = work[k][k]
        for r in range(k + 1, n):
            if work[r][k] != Fraction(0):
                factor = work[r][k] / piv_val
                for j in range(k, n):
                    work[r][j] -= factor * work[k][j]
    det_val = sign
    for k in range(n):
        det_val *= work[k][k]
    return det_val


def compute_frobenius_sq(mat_a, mat_b):
    """Return exact ||A - B||_F^2 for matrices of Fraction entries."""
    total = Fraction(0)
    for row_a, row_b in zip(mat_a, mat_b):
        for va, vb in zip(row_a, row_b):
            diff = va - vb
            total += diff * diff
    return total


def multiply_matrices_fraction(mat_a, mat_b):
    """Return exact matrix product A * B over Fraction."""
    rows_a = len(mat_a)
    cols_a = len(mat_a[0])
    cols_b = len(mat_b[0])
    out = []
    for i in range(rows_a):
        row = []
        for j in range(cols_b):
            s = Fraction(0)
            for k in range(cols_a):
                s += mat_a[i][k] * mat_b[k][j]
            row.append(s)
        out.append(row)
    return out


def multiply_mat_vec_fraction(mat, vec):
    """Return exact matrix-vector product mat * vec over Fraction."""
    return [
        sum(mat[i][j] * vec[j] for j in range(len(vec)))
        for i in range(len(mat))
    ]


def compute_dot_fraction(vec_a, vec_b):
    """Return exact Euclidean inner product of two Fraction vectors."""
    return sum(a * b for a, b in zip(vec_a, vec_b))


def check_spectral_truncation_sufficient(table_t, approx_s, target_h, eta, rho):
    """Check the sufficient Frobenius truncation criterion:
    1. 0 <= eta < 1/100 and rho > 0;
    2. table_t is (eta, rho)-aligned with target_h;
    3. ||T - S||_F^2 < (1/100 - eta) M^2 rho^2;
    4. Off-exception sign errors (including S == 0) each cost >= rho^2;
    5. Total strict sign errors <= M^2 / 100.
    """
    if eta < Fraction(0) or eta >= Fraction(1, 100):
        raise ValueError("EXCEPTION_FRACTION_NOT_STRICTLY_BELOW_1_OVER_100")
    if rho <= Fraction(0):
        raise ValueError("MARGIN_RHO_NONPOSITIVE")
    m = len(table_t)
    m_sq = Fraction(m * m)
    exc_cells = set()
    for i in range(m):
        for j in range(m):
            if target_h[i][j] * table_t[i][j] < rho:
                exc_cells.add((i, j))
    if Fraction(len(exc_cells)) > eta * m_sq:
        raise ValueError("TABLE_NOT_ETA_RHO_ALIGNED")

    frob_sq = compute_frobenius_sq(table_t, approx_s)
    budget = (Fraction(1, 100) - eta) * m_sq * rho * rho
    err_off_exc = 0
    err_total = 0
    zero_errors = 0
    for i in range(m):
        for j in range(m):
            prod_s = target_h[i][j] * approx_s[i][j]
            if prod_s <= Fraction(0):
                err_total += 1
                if approx_s[i][j] == Fraction(0):
                    zero_errors += 1
                if (i, j) not in exc_cells:
                    err_off_exc += 1
                    diff = table_t[i][j] - approx_s[i][j]
                    if diff * diff < rho * rho:
                        raise ValueError("ERROR_CELL_BELOW_RHO_SQUARED")
    if frob_sq < Fraction(err_off_exc) * rho * rho:
        raise ValueError("FROBENIUS_ERROR_COUNT_BOUND_VIOLATED")
    if frob_sq >= budget:
        raise ValueError("SPECTRAL_TAIL_EXCEEDS_BUDGET")
    if Fraction(err_total) > m_sq / Fraction(100):
        raise ValueError("TOTAL_SIGN_ERRORS_EXCEED_1_OVER_100")
    return {
        "exc_count": len(exc_cells),
        "err_off_exc": err_off_exc,
        "err_total": err_total,
        "zero_errors": zero_errors,
        "frob_sq": frob_sq,
        "budget": budget,
        "slack": budget - frob_sq,
    }


def check_common_sign_W_across_panels(panel_1, panel_2):
    """Verify two weighted kernels share one identical zero-free sign matrix W (B11)."""
    rows = len(panel_1)
    cols = len(panel_1[0])
    for i in range(rows):
        for j in range(cols):
            v1 = panel_1[i][j]
            v2 = panel_2[i][j]
            if v1 == Fraction(0) or v2 == Fraction(0):
                raise ValueError("ZERO_ENTRY_IN_SIGN_PANEL")
            if (v1 > Fraction(0)) != (v2 > Fraction(0)):
                raise ValueError("SWAPPED_PANEL_SIGN_W_MISMATCH")
    return rows * cols


# --- Univariate polynomial arithmetic over Fraction (variable t) ---


def trim_poly(coeffs):
    """Remove trailing zeros from polynomial coefficient list."""
    out = list(coeffs)
    while out and out[-1] == Fraction(0):
        out.pop()
    return out


def add_poly(a, b):
    """Add two univariate polynomials over Fraction."""
    n = max(len(a), len(b))
    res = [Fraction(0)] * n
    for i in range(len(a)):
        res[i] += a[i]
    for i in range(len(b)):
        res[i] += b[i]
    return trim_poly(res)


def mul_poly(a, b):
    """Multiply two univariate polynomials over Fraction."""
    if not a or not b:
        return []
    res = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, va in enumerate(a):
        if va == Fraction(0):
            continue
        for j, vb in enumerate(b):
            if vb != Fraction(0):
                res[i + j] += va * vb
    return trim_poly(res)


def eval_poly(coeffs, t_val):
    """Evaluate polynomial at rational t_val using Horner's rule."""
    acc = Fraction(0)
    for c in reversed(coeffs):
        acc = acc * t_val + c
    return acc


def extract_ord_and_lc_poly(coeffs):
    """Return (ord_t, leading_coeff) for nonzero poly, else None."""
    for idx, c in enumerate(coeffs):
        if c != Fraction(0):
            return (idx, c)
    return None


def extract_ord_and_lc_rat(num_poly, den_poly):
    """Extract (ord_t, leading_coeff) of rational function num_poly / den_poly
    after cancelling common powers of t. Raises ValueError if den_poly == 0.
    """
    den_info = extract_ord_and_lc_poly(den_poly)
    if den_info is None:
        raise ValueError("DISALLOWED_SPECIALIZATION_POLE_HIT")
    num_info = extract_ord_and_lc_poly(num_poly)
    if num_info is None:
        return (None, Fraction(0))
    return (num_info[0] - den_info[0], num_info[1] / den_info[1])


def compute_perm_sign(perm):
    """Compute sign of permutation tuple in {-1, +1}."""
    inv = 0
    n = len(perm)
    for i in range(n):
        for j in range(i + 1, n):
            if perm[i] > perm[j]:
                inv += 1
    return compute_parity_sign(inv)


def compute_exact_rat_det(mat_pq):
    """Compute exact rational determinant (num_poly, den_poly) in Q(t) via Leibniz sum."""
    m = len(mat_pq)
    tot_num = []
    tot_den = [Fraction(1)]
    for perm in itertools.permutations(range(m)):
        sgn = Fraction(compute_perm_sign(perm))
        term_num = [sgn]
        term_den = [Fraction(1)]
        for i in range(m):
            p_ij, q_ij = mat_pq[i][perm[i]]
            if extract_ord_and_lc_poly(q_ij) is None:
                raise ValueError("DISALLOWED_SPECIALIZATION_POLE_HIT")
            term_num = mul_poly(term_num, p_ij)
            term_den = mul_poly(term_den, q_ij)
        if not term_num:
            continue
        new_num = add_poly(mul_poly(tot_num, term_den), mul_poly(term_num, tot_den))
        new_den = mul_poly(tot_den, term_den)
        n_info = extract_ord_and_lc_poly(new_num)
        d_info = extract_ord_and_lc_poly(new_den)
        if n_info is None:
            tot_num = []
            tot_den = [Fraction(1)]
        else:
            common_t = min(n_info[0], d_info[0])
            tot_num = new_num[common_t:]
            tot_den = new_den[common_t:]
    return (tot_num, tot_den)


def certify_valuation_minor(mat_pq):
    """Certify det(M(t)) != 0 via discrete valuation ord_t and signed leading sum."""
    m = len(mat_pq)
    ords = [[None] * m for _ in range(m)]
    lcs = [[Fraction(0)] * m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            p_ij, q_ij = mat_pq[i][j]
            v_ij, lc_ij = extract_ord_and_lc_rat(p_ij, q_ij)
            ords[i][j] = v_ij
            lcs[i][j] = lc_ij

    min_weight = None
    second_weight = None
    min_terms = []
    for perm in itertools.permutations(range(m)):
        w_sum = 0
        finite = True
        prod_lc = Fraction(compute_perm_sign(perm))
        for i in range(m):
            v_ij = ords[i][perm[i]]
            if v_ij is None:
                finite = False
                break
            w_sum += v_ij
            prod_lc *= lcs[i][perm[i]]
        if not finite:
            continue
        if min_weight is None or w_sum < min_weight:
            second_weight = min_weight
            min_weight = w_sum
            min_terms = [(perm, prod_lc)]
        elif w_sum == min_weight:
            min_terms.append((perm, prod_lc))
        elif second_weight is None or w_sum < second_weight:
            second_weight = w_sum

    if min_weight is None:
        raise ValueError("ALL_PERMUTATIONS_INFINITE_WEIGHT")
    leading_sum = Fraction(0)
    for _, c in min_terms:
        leading_sum += c
    if leading_sum == Fraction(0):
        raise ValueError("TIED_MINIMUM_LEADING_SUM_ZERO")
    gap = None if second_weight is None else (second_weight - min_weight)
    return {
        "min_weight": min_weight,
        "min_count": len(min_terms),
        "gap": gap,
        "leading_sum": leading_sum,
    }


def build_matched_pole_submatrix(
    w_all, u_matched, rows_idx, cols_idx, sign_mat=None
):
    """Build specialized rational submatrix for K_{i, j} = s_{i,j} / (z_i - w_j)
    under branch-adapted matched-pole specialization
    z_{rows_idx[a]} = w_{cols_idx[a]} + t * u_matched[a].
    Checks distinctness of labels (B8 / label collision check).
    """
    m = len(rows_idx)
    if len(set(rows_idx)) != m or len(set(cols_idx)) != m:
        raise ValueError("LABEL_COLLISION_DETECTED")
    w_cols = [w_all[j] for j in cols_idx]
    if len(set(w_cols)) != m:
        raise ValueError("LABEL_COLLISION_DETECTED")
    mat_pq = []
    for a in range(m):
        row = []
        i_a = rows_idx[a]
        z_const = w_all[cols_idx[a]]
        z_lin = u_matched[a]
        for b in range(m):
            j_b = cols_idx[b]
            s_val = Fraction(1) if sign_mat is None else sign_mat[i_a][j_b]
            num_poly = [s_val]
            den_poly = trim_poly([z_const - w_all[j_b], z_lin])
            row.append((num_poly, den_poly))
        mat_pq.append(row)
    return mat_pq


def check_additive_correction_resistance(mat_m, additive_e, target_rank, sub_size):
    """Verify submatrix (M - E)[0:sub_size, 0:sub_size] retains rank > target_rank."""
    sub_diff = [
        [mat_m[i][j] - additive_e[i][j] for j in range(sub_size)]
        for i in range(sub_size)
    ]
    r_diff = compute_exact_rank_fraction(sub_diff)
    if r_diff <= target_rank:
        raise ValueError("ADDITIVE_CORRECTION_KILLS_UNSHIFTED_MINOR")
    return r_diff


def check_entrywise_division_rank_bound(num_mat, den_mat):
    """Test whether rank(P odot Q^{odot(-1)}) <= rank(P) * rank(Q)."""
    n = len(num_mat)
    quot = []
    for i in range(n):
        row = []
        for j in range(n):
            if den_mat[i][j] == Fraction(0):
                raise ValueError("ZERO_DENOMINATOR_IN_QUOTIENT")
            row.append(num_mat[i][j] / den_mat[i][j])
        quot.append(row)
    r_p = compute_exact_rank_fraction(num_mat)
    r_q = compute_exact_rank_fraction(den_mat)
    r_m = compute_exact_rank_fraction(quot)
    if r_m > r_p * r_q:
        raise ValueError("ENTRYWISE_DIVISION_NOT_RANK_PRESERVING")
    return (r_p, r_q, r_m)


def check_erasure_surviving_minor(m_side, erased_cells, minor_size):
    """Search exhaustively for a completely unerased minor_size x minor_size block."""
    for rows in itertools.combinations(range(m_side), minor_size):
        for cols in itertools.combinations(range(m_side), minor_size):
            clean = True
            for r in rows:
                for c in cols:
                    if (r, c) in erased_cells:
                        clean = False
                        break
                if not clean:
                    break
            if clean:
                return (rows, cols)
    raise ValueError("NO_SURVIVING_UNERASED_MINOR")


def check_b1_common_child_certificate(
    system_costs, chosen_child_per_system, claimed_common_cap
):
    """Enforce B1: verify ONE common child works across all systems under claimed_common_cap."""
    if len(set(chosen_child_per_system)) != 1:
        raise ValueError("B1_SYSTEM_DEPENDENT_COMMON_CHILD")
    c_idx = chosen_child_per_system[0]
    for h_costs in system_costs:
        if h_costs[c_idx] > claimed_common_cap:
            raise ValueError("B1_COMMON_CHILD_EXCEEDS_CAP")
    return max(h_costs[c_idx] for h_costs in system_costs)


def check_b2_pure_dag_tiers(nodes_tiers, edges):
    """Enforce B2: reject direct or transitive restricted-tier leakage into pure nodes."""
    restricted = {"Tier(c1)", "Tier(c2)", "Pathway2", "Tier(c-SA)"}
    pure = {"Tier(a)", "Tier(b)", "Tier(a)/(b)"}
    ancestors = {u: set() for u in nodes_tiers}
    changed = True
    while changed:
        changed = False
        for src, dst in edges:
            before = len(ancestors[dst])
            ancestors[dst].add(src)
            ancestors[dst].update(ancestors[src])
            if len(ancestors[dst]) > before:
                changed = True
    for node, tier in nodes_tiers.items():
        if tier in pure:
            for anc in ancestors[node]:
                if nodes_tiers[anc] in restricted:
                    raise ValueError("B2_RESTRICTED_TIER_LEAK")
    return len(nodes_tiers)


def check_b8_t_eta_support(eta, expected_support):
    """Compute exact 1-bit T_eta unnormalized Walsh transform peaks and support (B8)."""
    support_count = 0
    max_mags = {}
    for x in (0, 1):
        for y in (0, 1):
            h0 = x ^ y
            vals = {}
            for i in (0, 1):
                for j in (0, 1):
                    fi = (Fraction(2) if i == h0 else Fraction(0)) + eta * Fraction(
                        compute_walsh_entry(1, i, x)
                    )
                    fj = (Fraction(2) if j == h0 else Fraction(0)) + eta * Fraction(
                        compute_walsh_entry(1, j, y)
                    )
                    val = fi * fj
                    vals[(i, j)] = val
                    if val != Fraction(0):
                        support_count += 1
            peak_key = max(vals.keys(), key=lambda k: abs(vals[k]))
            if peak_key != (h0, h0):
                raise ValueError("B8_PEAK_MOVED")
            peak_mag = abs(vals[peak_key])
            for k, v in vals.items():
                if k != peak_key and abs(v) >= peak_mag:
                    raise ValueError("B8_PEAK_NOT_UNIQUE")
            max_mags[(x, y)] = peak_mag
    if support_count != expected_support:
        raise ValueError("B8_T_ETA_SUPPORT_EXPANDED")
    return (support_count, max_mags)


def check_b10_rank1_multiplier_assumption(mat, claimed_rank_cap):
    """Check whether rank(mat) <= claimed_rank_cap (B10)."""
    r = compute_exact_rank_fraction(mat)
    if r > claimed_rank_cap:
        raise ValueError("B10_RANK1_MULTIPLIER_FULL_RANK")
    return r


# --- Verification Sections ---


def verify_section_1_b6_criterion_and_thresholds(ln2_iv, ln10_iv):
    """Verify alpha < 1/82 B6 criterion, exact rational-power checks, monotonicity,
    closed-form K_eff, endpoint exactness, Proposition 2.3 exponent chain, dyadic
    conversion, slow-window dyadic shells, and W19-03/W19-04 constants.
    """
    checks = 0
    assert Fraction(693147, 1000000) < ln2_iv[0] < ln2_iv[1] < Fraction(693148, 1000000)
    assert Fraction(2302585, 1000000) < ln10_iv[0] < ln10_iv[1] < Fraction(2302586, 1000000)
    checks += 2

    ln_k_star_iv = scale_interval_pos(ln10_iv, Fraction(40000))
    # Direct integer-power checks for W19-02 (1.2) at alpha = 1/83 (q - 82p = 1)
    assert (1 << 82) < (10 ** 25)
    assert ln_k_star_iv[0] > Fraction(92103)
    assert ln_k_star_iv[1] < Fraction(92104)
    assert ln_k_star_iv[0] > Fraction(415)
    assert (200000 ** 6806) * (92104 ** 415) < (10 ** 40000)
    assert (400000 ** 6806) * (92103 ** 415) > (10 ** 40000)
    ln_k_40500_iv = scale_interval_pos(ln10_iv, Fraction(40500))
    assert ln_k_40500_iv[1] < Fraction(93256)
    assert (400000 ** 6806) * (93256 ** 415) < (10 ** 40500)
    checks += 8

    # Check exact monotone threshold across 6 sub-endpoint pairs
    sub_cases = [
        (Fraction(1), Fraction(0), None, 40000),
        (Fraction(1), Fraction(1, 83), None, 40000),
        (Fraction(2), Fraction(1, 83), ln_k_40500_iv, None),
        (Fraction(1000), Fraction(1, 100), None, 40000),
        (Fraction(100), Fraction(1, 84), None, 40000),
        (Fraction(1), Fraction(121, 10000), scale_interval_pos(ln10_iv, Fraction(70000)), None),
    ]
    worst_margin = None
    for d_c, al, ln_k_iv, k_pow10 in sub_cases:
        res = check_b6_rank_threshold(
            d_c,
            al,
            Fraction(0),
            ln_k_iv,
            ln_k_star_iv,
            ln2_iv,
            k_exact_pow10=k_pow10,
            ln10_iv=ln10_iv,
        )
        assert res["log82_margin_lo"] > Fraction(0)
        assert res["monotone_slack"] > Fraction(0)
        if worst_margin is None or res["log82_margin_lo"] < worst_margin:
            worst_margin = res["log82_margin_lo"]
        checks += 2

    # Check universal closed-form K_eff(D, alpha) across 8 pairs
    k_eff_cases = [
        (Fraction(1, 1000000), Fraction(0)),
        (Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(1, 83)),
        (Fraction(2), Fraction(1, 83)),
        (Fraction(1000), Fraction(1, 100)),
        (Fraction(100), Fraction(1, 84)),
        (Fraction(1), Fraction(121, 10000)),
        (Fraction(10 ** 6), Fraction(819, 67200)),
    ]
    for d_c, al in k_eff_cases:
        res_eff = check_closed_form_k_eff(d_c, al, ln2_iv, ln10_iv)
        assert res_eff["log82_margin_lo"] > Fraction(5)
        checks += 1

    # Check direct alpha = 0 shortcut via W19-02 (1.1) at C = 10^10
    ln_c10_hi = Fraction(10) * ln10_iv[1]
    assert ln_c10_hi ** 5 < Fraction(10 ** 7)
    checks += 1

    # Check endpoint alpha = 1/82 WITH exact (ln K)^{-5/82} saving and D = 5/10^6,
    # extra logarithmic saving (ln K)^{-87/82} at K = 10^100000,
    # and Proposition 2.3 item 2 Case 1 & Case 2 exact integer chains
    ep_res = check_b6_rank_threshold(
        Fraction(5, 1000000),
        Fraction(1, 82),
        Fraction(5, 82),
        None,
        ln_k_star_iv,
        ln2_iv,
        k_exact_pow10=40000,
        ln10_iv=ln10_iv,
    )
    assert ep_res["coeff_slack"] == Fraction(0)
    ep_extra = check_b6_rank_threshold(
        Fraction(1),
        Fraction(1, 82),
        Fraction(87, 82),
        scale_interval_pos(ln10_iv, Fraction(100000)),
        ln_k_star_iv,
        ln2_iv,
    )
    assert ep_extra["log_margin_lo"] > Fraction(0)
    # Proposition 2.3 Case 1: ln K <= K^{1/1000} at K >= 10^40000 and 10^5 K^{1/16400} < K^{1/164}
    assert ln_k_star_iv[1] < Fraction(10 ** 5) < Fraction(10 ** 40)
    assert 40000 * 99 > 241 * 16400
    assert 40000 * 99 > 5 * 16400
    # Proposition 2.3 Case 2: 164^5 * 10^10 < 2^82
    assert (164 ** 5) * (10 ** 10) < (1 << 82)
    checks += 6

    # Check monotonicity Phi(K1) < Phi(K2) past 5 / (1 - 82*alpha)
    for al in (Fraction(0), Fraction(1, 83), Fraction(121, 10000)):
        gamma = Fraction(1) - Fraction(82) * al
        u1 = Fraction(5) / gamma + Fraction(1)
        u2 = u1 + Fraction(10)
        ln_u1_iv = enclose_ln_positive_fraction(u1, ln2_iv)
        ln_u2_iv = enclose_ln_positive_fraction(u2, ln2_iv)
        val1_hi = gamma * u1 - Fraction(5) * ln_u1_iv[0]
        val2_lo = gamma * u2 - Fraction(5) * ln_u2_iv[1]
        assert val2_lo > val1_hi
        checks += 1

    # Check dyadic conversion: 2^132877 < 10^40000 < 2^132878
    assert Fraction(132877) * ln2_iv[1] < ln_k_star_iv[0]
    assert ln_k_star_iv[1] < Fraction(132878) * ln2_iv[0]
    dyadic_res = check_b6_rank_threshold(
        Fraction(1),
        Fraction(1, 83),
        Fraction(0),
        scale_interval_pos(ln2_iv, Fraction(132878)),
        ln_k_star_iv,
        ln2_iv,
    )
    assert dyadic_res["log82_margin_lo"] > Fraction(0)
    checks += 3

    # Check slow-window uniform threshold k >= 73984 = 272^2, dyadic shell induction,
    # worst-case midpoint b_max = k - K across jump points 73984 and 2^e + 1 (e >= 17),
    # and exact 5 * n_win > K
    assert 272 * 272 == 73984
    assert math.isqrt(73984) == 272
    assert (1 << 17) >= 256 * (18 ** 2)
    assert math.isqrt(1 << 17) == 362
    assert 362 >= 16 * 18
    assert 2 * (18 ** 2) > (19 ** 2)
    # Exact n_win > K / 5 base check at k = 441 (K = 21)
    assert 5 * ((441 // 2) // (2 * 21)) > 21
    checks += 7

    shell_test_ks = [
        73984,
        1 << 17,
        (1 << 17) + 1,
        (1 << 18) + 1,
        1 << 20,
        (1 << 20) + 1,
        1 << 40,
        (1 << 40) + 1,
    ]
    for k_val in shell_test_ks:
        k_dim = math.isqrt(k_val)
        b_max = k_val - k_dim
        sw = check_slow_window_shell(k_val, b_max)
        assert sw["d_b"] <= sw["k_dim"]
        assert 5 * sw["n_win"] > sw["k_dim"]
        checks += 2

    # Check k = 10^80000 -> K = 10^40000, d_Z^2 > 1/1024 exact slack, panel conversion,
    # W19-03 cos(2 pi / 7) root isolation, and W19-04 L_1 = 8(m^A + 2) ceil(sqrt(m))
    assert 80000 == 2 * 40000
    assert Fraction(7, 8) - Fraction(355, 1024) == Fraction(541, 1024)
    u_err = check_panel_to_uniform_error(Fraction(1, 200), Fraction(1, 200))
    assert u_err == Fraction(399, 40000) < Fraction(1, 100)
    c_lo = Fraction(6234898018, 10 ** 10)
    c_hi = Fraction(6234898019, 10 ** 10)
    f_lo = Fraction(8) * (c_lo ** 3) + Fraction(4) * (c_lo ** 2) - Fraction(4) * c_lo - Fraction(1)
    f_hi = Fraction(8) * (c_hi ** 3) + Fraction(4) * (c_hi ** 2) - Fraction(4) * c_hi - Fraction(1)
    assert f_lo < Fraction(0) < f_hi
    assert c_lo > Fraction(3, 5)
    m_test = 10000
    l1_test = 8 * (m_test ** 2 + 2) * math.isqrt(m_test)
    assert l1_test == 80000001600
    checks += 6

    return (checks, worst_margin)


def build_s3_and_t_eps(eps_val):
    """Build exact rank-3 strict H_2 matrix S_3 with orthogonal eigenvectors
    and singular values (4, 4, 4, 0), and rank-4 perturbation T_eps with exact
    rational singular values (4, 4, 4, eps_val).
    """
    s3 = [
        [Fraction(3), Fraction(1), Fraction(1), Fraction(1)],
        [Fraction(1), Fraction(-1), Fraction(3), Fraction(-1)],
        [Fraction(1), Fraction(3), Fraction(-1), Fraction(-1)],
        [Fraction(1), Fraction(-1), Fraction(-1), Fraction(3)],
    ]
    q4 = [Fraction(1), Fraction(-1), Fraction(-1), Fraction(-1)]
    t_eps = [
        [
            s3[i][j] + eps_val * Fraction(1, 4) * q4[i] * q4[j]
            for j in range(4)
        ]
        for i in range(4)
    ]
    return (s3, t_eps, q4)


def verify_section_2_spectral_truncation_and_tail_floor():
    """Verify exact rational SVD, Eckart-Young Frobenius optimality,
    sufficient truncation criterion, positive diagonal scalings (with full
    invariant block derivation directly from t_scaled), and quantitative
    tail floor on H_2 and H_4 fixtures.
    """
    checks = 0
    h2 = build_walsh_matrix(2)
    s3, t_eps, q4 = build_s3_and_t_eps(Fraction(1, 10))

    # 1. Verify exact orthogonal eigenbasis and singular values (4, 4, 4, 1/10) of T_eps
    eig_vecs = [
        ([Fraction(1), Fraction(0), Fraction(0), Fraction(1)], Fraction(4)),
        ([Fraction(0), Fraction(1), Fraction(-1), Fraction(0)], Fraction(-4)),
        ([Fraction(1), Fraction(1), Fraction(1), Fraction(-1)], Fraction(4)),
        (q4, Fraction(1, 10)),
    ]
    for idx_a in range(4):
        va, lam_a = eig_vecs[idx_a]
        prod_va = multiply_mat_vec_fraction(t_eps, va)
        assert prod_va == [lam_a * c for c in va]
        checks += 1
        for idx_b in range(idx_a + 1, 4):
            vb, _ = eig_vecs[idx_b]
            assert compute_dot_fraction(va, vb) == Fraction(0)
            checks += 1

    assert compute_exact_rank_fraction(s3) == 3
    assert compute_exact_rank_fraction(t_eps) == 4
    checks += 2

    # 2. Sufficient truncation criterion PASSES at R = 3 on T_eps (rho = 39/40, eta = 0)
    res_r3 = check_spectral_truncation_sufficient(
        t_eps, s3, h2, Fraction(0), Fraction(39, 40)
    )
    assert res_r3["frob_sq"] == Fraction(1, 100)
    assert res_r3["budget"] == Fraction(1521, 10000)
    assert res_r3["err_total"] == 0
    checks += 3

    # 3. Verify Eckart-Young tail at R = 2 on T_eps: sigma_3^2 + sigma_4^2 = 1601/100
    s2 = [
        [Fraction(2), Fraction(0), Fraction(0), Fraction(2)],
        [Fraction(0), Fraction(-2), Fraction(2), Fraction(0)],
        [Fraction(0), Fraction(2), Fraction(-2), Fraction(0)],
        [Fraction(2), Fraction(0), Fraction(0), Fraction(2)],
    ]
    assert compute_exact_rank_fraction(s2) == 2
    assert compute_frobenius_sq(t_eps, s2) == Fraction(1601, 100)
    assert Fraction(1601, 100) > res_r3["budget"]
    checks += 3

    # 4. Verify Ky Fan lower-bound algebra on an arbitrary rational orthonormal 2-frame
    w1 = [Fraction(3, 5), Fraction(4, 5), Fraction(0), Fraction(0)]
    w2 = [Fraction(0), Fraction(0), Fraction(4, 5), Fraction(-3, 5)]
    assert compute_dot_fraction(w1, w1) == Fraction(1)
    assert compute_dot_fraction(w2, w2) == Fraction(1)
    assert compute_dot_fraction(w1, w2) == Fraction(0)
    tw1 = multiply_mat_vec_fraction(t_eps, w1)
    tw2 = multiply_mat_vec_fraction(t_eps, w2)
    assert compute_dot_fraction(tw1, tw1) + compute_dot_fraction(tw2, tw2) >= Fraction(1601, 100)
    checks += 4

    # 5. Positive diagonal scaling D = diag(2, 3, 3, 2) on T_eps with full
    # orthogonal eigenvector and invariant 2D block B_2 derivation directly from t_scaled
    d_diag = [Fraction(2), Fraction(3), Fraction(3), Fraction(2)]
    t_scaled = [
        [d_diag[i] * t_eps[i][j] * d_diag[j] for j in range(4)]
        for i in range(4)
    ]
    assert check_common_sign_W_across_panels(t_eps, t_scaled) == 16
    assert compute_exact_rank_fraction(t_scaled) == 4
    checks += 2

    basis_scaled = [
        [Fraction(1), Fraction(0), Fraction(0), Fraction(1)],
        [Fraction(0), Fraction(1), Fraction(-1), Fraction(0)],
        [Fraction(1), Fraction(0), Fraction(0), Fraction(-1)],
        [Fraction(0), Fraction(1), Fraction(1), Fraction(0)],
    ]
    for a in range(4):
        assert compute_dot_fraction(basis_scaled[a], basis_scaled[a]) == Fraction(2)
        checks += 1
        for b in range(a + 1, 4):
            assert compute_dot_fraction(basis_scaled[a], basis_scaled[b]) == Fraction(0)
            checks += 1

    # Verify v_1 (lambda = 16) and v_2 (lambda = -36) are exact eigenvectors of t_scaled
    v1, v2, v3, v4 = basis_scaled
    assert multiply_mat_vec_fraction(t_scaled, v1) == [Fraction(16) * c for c in v1]
    assert multiply_mat_vec_fraction(t_scaled, v2) == [Fraction(-36) * c for c in v2]
    # Verify span(v_3, v_4) is invariant under t_scaled
    tv3 = multiply_mat_vec_fraction(t_scaled, v3)
    tv4 = multiply_mat_vec_fraction(t_scaled, v4)
    assert compute_dot_fraction(v1, tv3) == Fraction(0)
    assert compute_dot_fraction(v2, tv3) == Fraction(0)
    assert compute_dot_fraction(v1, tv4) == Fraction(0)
    assert compute_dot_fraction(v2, tv4) == Fraction(0)
    # Compute B_2 directly from t_scaled on orthonormal basis {v_3/sqrt(2), v_4/sqrt(2)}
    b2_00 = compute_dot_fraction(v3, tv3) / Fraction(2)
    b2_01 = compute_dot_fraction(v3, tv4) / Fraction(2)
    b2_10 = compute_dot_fraction(v4, tv3) / Fraction(2)
    b2_11 = compute_dot_fraction(v4, tv4) / Fraction(2)
    assert b2_00 == Fraction(41, 5)
    assert b2_01 == Fraction(117, 10)
    assert b2_10 == b2_01
    assert b2_11 == Fraction(369, 20)
    tr_b2 = b2_00 + b2_11
    det_b2 = b2_00 * b2_11 - b2_01 * b2_10
    assert tr_b2 == Fraction(533, 20)
    assert det_b2 == Fraction(72, 5)
    tr_scaled = sum(t_scaled[i][i] for i in range(4))
    assert tr_scaled == Fraction(16) - Fraction(36) + tr_b2
    det_scaled = compute_exact_det_fraction(t_scaled)
    assert det_scaled == Fraction(16) * Fraction(-36) * det_b2
    tilde_rho = min(h2[i][j] * t_scaled[i][j] for i in range(4) for j in range(4))
    assert tilde_rho == Fraction(39, 10)
    checks += 15

    # Check sigma_3(t_scaled)^2 + sigma_4(t_scaled)^2 > (1/100) * 16 * tilde_rho^2
    assert Fraction(26) ** 2 - tr_b2 * Fraction(26) + det_b2 < Fraction(0)
    assert Fraction(1, 2) ** 2 - tr_b2 * Fraction(1, 2) + det_b2 > Fraction(0)
    assert Fraction(3, 5) ** 2 - tr_b2 * Fraction(3, 5) + det_b2 < Fraction(0)
    tail_r2_lo = Fraction(256) + Fraction(1, 4)
    budget_scaled = Fraction(16, 100) * tilde_rho * tilde_rho
    assert tail_r2_lo > budget_scaled
    checks += 4

    # 6. Non-uniform rational spectrum T_diag = (1/2) H_2 diag(10, 6, 4, 2)
    sigs = [Fraction(10), Fraction(6), Fraction(4), Fraction(2)]
    t_diag = [
        [Fraction(1, 2) * h2[i][j] * sigs[j] for j in range(4)]
        for i in range(4)
    ]
    gram_diag = multiply_matrices_fraction(
        [[t_diag[j][i] for j in range(4)] for i in range(4)], t_diag
    )
    for i in range(4):
        for j in range(4):
            expected_g = sigs[i] * sigs[i] if i == j else Fraction(0)
            assert gram_diag[i][j] == expected_g
            checks += 1

    # 7. Positive eta > 0 fixture on H_4 (16 x 16, M^2 = 256, eta = 1/256 < 1/100)
    h4 = build_walsh_matrix(4)
    s9 = [
        [s3[i // 4][j // 4] * s3[i % 4][j % 4] for j in range(16)]
        for i in range(16)
    ]
    assert compute_exact_rank_fraction(s9) == 9
    t16 = [list(r) for r in s9]
    t16[0][0] = Fraction(-1)
    approx16 = [list(r) for r in s9]
    approx16[0][0] = Fraction(-1)
    approx16[0][5] = Fraction(0)
    res_h4 = check_spectral_truncation_sufficient(
        t16, approx16, h4, Fraction(1, 256), Fraction(1)
    )
    assert res_h4["exc_count"] == 1
    assert res_h4["err_off_exc"] == 1
    assert res_h4["zero_errors"] == 1
    assert res_h4["err_total"] == 2
    assert res_h4["frob_sq"] == Fraction(1)
    assert res_h4["budget"] == Fraction(39, 25)
    checks += 7

    return checks


def verify_section_3_valuation_adaptive_and_w19_04_instantiation():
    """Verify non-Laurentness, numerator-denominator cancellations, valuation
    minor certificates (diagonal and off-diagonal), forced cancellation of tied
    minimum-weight permutations, finite adaptive tree resistance, rank-s
    additive shift, entrywise division non-preservation, exact-vs-sign
    separation, and erasure KST/Markov bounds.
    """
    checks = 0

    # 1. Matched-pole valuation minor on 1 / (z_i - w_j) and Walsh-signed H_m / (z_i - w_j)
    w_all = [Fraction(k * k + 1) for k in range(8)]
    h3 = build_walsh_matrix(3)
    for m_size, rows_idx, cols_idx in [
        (3, [0, 1, 2], [0, 1, 2]),
        (3, [0, 2, 5], [1, 3, 6]),
        (4, [0, 1, 2, 3], [0, 1, 2, 3]),
        (4, [1, 3, 5, 7], [0, 2, 4, 6]),
        (5, [0, 1, 2, 3, 4], [2, 3, 4, 5, 6]),
    ]:
        u_vals = [Fraction(a + 2) for a in range(m_size)]
        for use_walsh in (False, True):
            s_mat = h3 if use_walsh else None
            mat_pq = build_matched_pole_submatrix(
                w_all, u_vals, rows_idx, cols_idx, sign_mat=s_mat
            )
            cert = certify_valuation_minor(mat_pq)
            expected_lc = Fraction(1)
            for a in range(m_size):
                s_val = Fraction(1) if s_mat is None else s_mat[rows_idx[a]][cols_idx[a]]
                expected_lc *= s_val / u_vals[a]
            assert cert["min_weight"] == -m_size
            assert cert["min_count"] == 1
            assert cert["gap"] >= 2
            assert cert["leading_sum"] == expected_lc
            checks += 4
            if m_size <= 4:
                det_num, det_den = compute_exact_rat_det(mat_pq)
                det_ord, det_lc = extract_ord_and_lc_rat(det_num, det_den)
                assert det_ord == -m_size
                assert det_lc == expected_lc
                t_val = Fraction(1, 1000)
                num_mat = [
                    [
                        eval_poly(mat_pq[i][j][0], t_val)
                        / eval_poly(mat_pq[i][j][1], t_val)
                        for j in range(m_size)
                    ]
                    for i in range(m_size)
                ]
                det_eval = compute_exact_det_fraction(num_mat)
                assert det_eval == eval_poly(det_num, t_val) / eval_poly(det_den, t_val)
                assert det_eval != Fraction(0)
                checks += 4

    # 1b. Verify explicit common-factor t cancellation inside entry numerator/denominator
    mat_3 = build_matched_pole_submatrix(
        w_all, [Fraction(2), Fraction(3), Fraction(5)], [0, 1, 2], [0, 1, 2]
    )
    mat_3_with_common_t = [
        [([Fraction(0)] + p_ij, [Fraction(0)] + q_ij) for p_ij, q_ij in row]
        for row in mat_3
    ]
    c_plain = certify_valuation_minor(mat_3)
    c_cancel = certify_valuation_minor(mat_3_with_common_t)
    assert c_plain == c_cancel
    checks += 1

    # 2. Forced cancellation of two minimum-weight terms (Subcases a and b)
    mat_tie_zero = [
        [([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(1)])],
        [([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(1)])],
        [([Fraction(1)], [Fraction(1)]), ([Fraction(3)], [Fraction(1)]), ([Fraction(1)], [Fraction(0), Fraction(1)])],
    ]
    det_z_num, det_z_den = compute_exact_rat_det(mat_tie_zero)
    assert extract_ord_and_lc_poly(det_z_num) is None
    assert extract_ord_and_lc_poly(det_z_den) is not None
    mat_tie_nonzero = [
        [([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(1)])],
        [([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1), Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(1)])],
        [([Fraction(1)], [Fraction(1)]), ([Fraction(1)], [Fraction(1)]), ([Fraction(1)], [Fraction(0), Fraction(1)])],
    ]
    det_nz_num, det_nz_den = compute_exact_rat_det(mat_tie_nonzero)
    det_nz_ord, det_nz_lc = extract_ord_and_lc_rat(det_nz_num, det_nz_den)
    assert det_nz_ord == -2
    assert det_nz_lc == Fraction(1)
    checks += 4

    # 3. Finite adaptive 4-branch tree resistance on common chart (z, w) in R^8
    z_pt = [Fraction(11), Fraction(17), Fraction(23), Fraction(31)]
    w_pt = [Fraction(2), Fraction(5), Fraction(7), Fraction(13)]
    h2 = build_walsh_matrix(2)
    full_k = [
        [h2[i][j] / (z_pt[i] - w_pt[j]) for j in range(4)]
        for i in range(4)
    ]
    den_prod = Fraction(1)
    for i in range(4):
        for j in range(4):
            den_prod *= z_pt[i] - w_pt[j]
    assert den_prod != Fraction(0)
    b1_det = compute_exact_det_fraction([[full_k[i][j] for j in (0, 1, 2)] for i in (0, 1, 2)])
    b2_det = compute_exact_det_fraction([[full_k[i][j] for j in (1, 2, 3)] for i in (0, 1, 2)])
    b3_det = compute_exact_det_fraction(full_k)
    b4_boundary = z_pt[0] + z_pt[1] - w_pt[0] - w_pt[1]
    phi_full_val = den_prod * b1_det * b2_det * b3_det * b4_boundary
    assert phi_full_val != Fraction(0)
    checks += 2

    # 4. Real-pole-free, strictly H_2-aligned non-Laurent kernel X'_{x,y} / (z_x^2 + w_y^2 + 1)
    s3, t_eps, _ = build_s3_and_t_eps(Fraction(1, 10))
    hat_k_plus = [
        [t_eps[i][j] / (z_pt[i] * z_pt[i] + w_pt[j] * w_pt[j] + Fraction(1)) for j in range(4)]
        for i in range(4)
    ]
    assert check_common_sign_W_across_panels(h2, hat_k_plus) == 16
    assert compute_exact_rank_fraction(hat_k_plus) == 4
    assert compute_exact_det_fraction(hat_k_plus) != Fraction(0)
    w_neg_sq = [-(w_pt[j] * w_pt[j]) for j in range(4)]
    mat_pq_plus = build_matched_pole_submatrix(
        w_neg_sq,
        [Fraction(1), Fraction(2), Fraction(3), Fraction(5)],
        [0, 1, 2, 3],
        [0, 1, 2, 3],
        sign_mat=t_eps,
    )
    cert_plus = certify_valuation_minor(mat_pq_plus)
    assert cert_plus["min_weight"] == -4
    assert cert_plus["min_count"] == 1
    assert cert_plus["gap"] >= 2
    checks += 6

    # 5. Rank-s additive correction shift: R=2, s=2 -> minor size R+s+1 = 5
    z5 = [Fraction(10 + 2 * i) for i in range(5)]
    w5 = [Fraction(1 + 2 * j) for j in range(5)]
    c5 = [[Fraction(1) / (z5[i] - w5[j]) for j in range(5)] for i in range(5)]
    assert compute_exact_rank_fraction(c5) == 5
    e_rank2 = [list(c5[0]), list(c5[1])] + [[Fraction(0)] * 5 for _ in range(3)]
    assert compute_exact_rank_fraction(e_rank2) == 2
    assert check_additive_correction_resistance(c5, e_rank2, 2, 5) == 3
    checks += 3

    # 6. Entrywise division non-preservation of rank
    u4 = [Fraction(1), Fraction(2), Fraction(3), Fraction(5)]
    v4 = [Fraction(2), Fraction(3), Fraction(5), Fraction(7)]
    q_rank1 = [[u4[i] * v4[j] for j in range(4)] for i in range(4)]
    p_rank1 = [[Fraction(1) for _ in range(4)] for _ in range(4)]
    assert check_entrywise_division_rank_bound(p_rank1, q_rank1) == (1, 1, 1)
    h2_div_h2 = [[h2[i][j] / h2[i][j] for j in range(4)] for i in range(4)]
    assert compute_exact_rank_fraction(h2) == 4
    assert compute_exact_rank_fraction(h2_div_h2) == 1
    checks += 3

    # 7. Exact rigidity vs sign-only approximation separation
    c_pos = [[Fraction(1, i + j + 2) for j in range(4)] for i in range(4)]
    assert compute_exact_rank_fraction(c_pos) == 4
    assert compute_exact_det_fraction(c_pos) != Fraction(0)
    j4 = [[Fraction(1) for _ in range(4)] for _ in range(4)]
    assert compute_exact_rank_fraction(j4) == 1
    assert check_common_sign_W_across_panels(c_pos, j4) == 16
    assert compute_exact_rank_fraction(t_eps) == 4
    assert compute_exact_rank_fraction(s3) == 3
    assert check_common_sign_W_across_panels(t_eps, s3) == 16
    checks += 7

    # 8. Erasure survival frontier (KST convexity + Markov destruction exact integer checks)
    assert 2500 * 64 < (1 << 64)
    assert 2 * (49 ** 34) > (50 ** 34)
    assert 25 * 4 < 3 * 34
    assert (1 << 16) > 25 * 64
    assert 2 * (64 ** 4) > (65 ** 4)
    assert 2 * (199 ** 140) < (200 ** 140)
    assert 280 * 12 + 140 < (1 << 12)
    surv = check_erasure_surviving_minor(4, {(0, 0), (1, 1), (2, 2)}, 2)
    assert len(surv[0]) == 2 and len(surv[1]) == 2
    checks += 8

    return checks


def verify_section_4_boundaries():
    """Verify positive boundary fixtures for B1, B2, B8, B10, B11."""
    checks = 0
    sys_costs = [
        [Fraction(1), Fraction(5), Fraction(3)],
        [Fraction(5), Fraction(1), Fraction(3)],
    ]
    assert check_b1_common_child_certificate(sys_costs, [2, 2], Fraction(3)) == Fraction(3)
    pure_nodes = {"W19-02": "Tier(a)", "W19-04": "Tier(a)/(b)", "W20-04": "Tier(a)/(b)"}
    pure_edges = [("W19-02", "W20-04"), ("W19-04", "W20-04")]
    assert check_b2_pure_dag_tiers(pure_nodes, pure_edges) == 3
    checks += 2

    sup0, mags0 = check_b8_t_eta_support(Fraction(0), 4)
    assert sup0 == 4
    checks += 1
    for _, v_mag in mags0.items():
        assert v_mag == Fraction(4)
        checks += 1
    sup_half, mags_half = check_b8_t_eta_support(Fraction(1, 2), 16)
    assert sup_half == 16
    assert mags_half[(0, 0)] == Fraction(25, 4)
    assert mags_half[(1, 1)] == Fraction(25, 4)
    assert mags_half[(0, 1)] == Fraction(15, 4)
    assert mags_half[(1, 0)] == Fraction(15, 4)
    checks += 5

    u8 = [Fraction(i + 1) for i in range(8)]
    v8 = [Fraction(i + 2) for i in range(8)]
    uv8 = [[u8[i] * v8[j] for j in range(8)] for i in range(8)]
    assert check_b10_rank1_multiplier_assumption(uv8, 1) == 1
    checks += 1
    return checks


def expect_rejection(control_name, expected_tag, valid_fn, mutated_fn):
    """Run valid_fn (must pass) then mutated_fn (must raise ValueError with expected_tag)."""
    valid_fn()
    try:
        mutated_fn()
    except ValueError as exc:
        if str(exc) != expected_tag:
            raise AssertionError(
                f"{control_name}: expected {expected_tag}, got {exc}"
            )
        return control_name
    raise AssertionError(f"{control_name}: mutated input unexpectedly passed")


def verify_section_5_negative_controls(ln2_iv, ln10_iv):
    """Run all 22 working non-hardcoded negative controls."""
    ln_k_star_iv = scale_interval_pos(ln10_iv, Fraction(40000))
    ln_k_40500_iv = scale_interval_pos(ln10_iv, Fraction(40500))
    h2 = build_walsh_matrix(2)
    h3 = build_walsh_matrix(3)
    s3, t_eps, _ = build_s3_and_t_eps(Fraction(1, 10))
    w_all = [Fraction(k * k + 1) for k in range(8)]
    u3 = [Fraction(2), Fraction(3), Fraction(5)]
    valid_mat_pq = build_matched_pole_submatrix(w_all, u3, [0, 1, 2], [0, 1, 2])
    rejected = []

    # NC1: Endpoint alpha = 1/82 without logarithmic saving
    rejected.append(
        expect_rejection(
            "NC1_endpoint_alpha_1_over_82_no_log_saving",
            "ENDPOINT_ALPHA_INSUFFICIENT_LOG_SAVING",
            lambda: check_b6_rank_threshold(
                Fraction(1), Fraction(1, 83), Fraction(0), None, ln_k_star_iv, ln2_iv,
                k_exact_pow10=40000, ln10_iv=ln10_iv
            ),
            lambda: check_b6_rank_threshold(
                Fraction(1, 10 ** 10), Fraction(1, 82), Fraction(0), None, ln_k_star_iv, ln2_iv,
                k_exact_pow10=40000, ln10_iv=ln10_iv
            ),
        )
    )

    # NC2: Endpoint alpha = 1/82 with log saving but coefficient D > 5 * 10^{-6}
    rejected.append(
        expect_rejection(
            "NC2_endpoint_alpha_coeff_too_large",
            "ENDPOINT_COEFF_EXCEEDS_5E_MINUS_6",
            lambda: check_b6_rank_threshold(
                Fraction(5, 1000000), Fraction(1, 82), Fraction(5, 82), None, ln_k_star_iv, ln2_iv,
                k_exact_pow10=40000, ln10_iv=ln10_iv
            ),
            lambda: check_b6_rank_threshold(
                Fraction(6, 1000000), Fraction(1, 82), Fraction(5, 82), None, ln_k_star_iv, ln2_iv,
                k_exact_pow10=40000, ln10_iv=ln10_iv
            ),
        )
    )

    # NC3: D = 2, alpha = 1/83 fails at K = 10^40000 (passes at 10^40500)
    rejected.append(
        expect_rejection(
            "NC3_threshold_inequality_failed_D2_alpha_1_83",
            "THRESHOLD_INEQUALITY_FAILED",
            lambda: check_b6_rank_threshold(
                Fraction(2), Fraction(1, 83), Fraction(0), ln_k_40500_iv, ln_k_star_iv, ln2_iv
            ),
            lambda: check_b6_rank_threshold(
                Fraction(2), Fraction(1, 83), Fraction(0), None, ln_k_star_iv, ln2_iv,
                k_exact_pow10=40000, ln10_iv=ln10_iv
            ),
        )
    )

    # NC4: Below monotone region ln K <= 5 / (1 - 82 * alpha)
    alpha_tiny_gap = Fraction(1, 82) - Fraction(1, 10000000)
    rejected.append(
        expect_rejection(
            "NC4_below_monotone_region",
            "BELOW_MONOTONE_REGION",
            lambda: check_b6_rank_threshold(
                Fraction(1), Fraction(1, 83), Fraction(0), None, ln_k_star_iv, ln2_iv,
                k_exact_pow10=40000, ln10_iv=ln10_iv
            ),
            lambda: check_b6_rank_threshold(
                Fraction(1), alpha_tiny_gap, Fraction(0), None, ln_k_star_iv, ln2_iv,
                k_exact_pow10=40000, ln10_iv=ln10_iv
            ),
        )
    )

    # NC5: Spectral truncation exceeds Frobenius budget at rank 2
    s2 = [
        [Fraction(2), Fraction(0), Fraction(0), Fraction(2)],
        [Fraction(0), Fraction(-2), Fraction(2), Fraction(0)],
        [Fraction(0), Fraction(2), Fraction(-2), Fraction(0)],
        [Fraction(2), Fraction(0), Fraction(0), Fraction(2)],
    ]
    rejected.append(
        expect_rejection(
            "NC5_spectral_tail_exceeds_budget",
            "SPECTRAL_TAIL_EXCEEDS_BUDGET",
            lambda: check_spectral_truncation_sufficient(
                t_eps, s3, h2, Fraction(0), Fraction(39, 40)
            ),
            lambda: check_spectral_truncation_sufficient(
                t_eps, s2, h2, Fraction(0), Fraction(39, 40)
            ),
        )
    )

    # NC6: Single zero entry in approx_s is charged >= rho^2 and exceeds budget
    s3_zeroed = [list(r) for r in s3]
    s3_zeroed[0][1] = Fraction(0)
    rejected.append(
        expect_rejection(
            "NC6_zero_entry_error_charged_and_rejected",
            "SPECTRAL_TAIL_EXCEEDS_BUDGET",
            lambda: check_spectral_truncation_sufficient(
                t_eps, s3, h2, Fraction(0), Fraction(39, 40)
            ),
            lambda: check_spectral_truncation_sufficient(
                t_eps, s3_zeroed, h2, Fraction(0), Fraction(39, 40)
            ),
        )
    )

    # NC7: Exception fraction eta = 1/100 leaves zero error budget
    rejected.append(
        expect_rejection(
            "NC7_exception_fraction_not_below_1_over_100",
            "EXCEPTION_FRACTION_NOT_STRICTLY_BELOW_1_OVER_100",
            lambda: check_spectral_truncation_sufficient(
                t_eps, s3, h2, Fraction(0), Fraction(39, 40)
            ),
            lambda: check_spectral_truncation_sufficient(
                t_eps, s3, h2, Fraction(1, 100), Fraction(39, 40)
            ),
        )
    )

    # NC8: Dropping denominator polynomials from input matrix collapses valuation certificate
    mat_pq_dropped_den = [
        [(p_ij, [Fraction(1)]) for p_ij, _ in row] for row in valid_mat_pq
    ]
    rejected.append(
        expect_rejection(
            "NC8_dropped_denominator_valuation",
            "TIED_MINIMUM_LEADING_SUM_ZERO",
            lambda: certify_valuation_minor(valid_mat_pq),
            lambda: certify_valuation_minor(mat_pq_dropped_den),
        )
    )

    # NC9: Disallowed specialization hitting pole (u_0 = 0 makes z_0 - w_0 = 0 identically)
    bad_u_mat_pq = build_matched_pole_submatrix(
        w_all, [Fraction(0), Fraction(3), Fraction(5)], [0, 1, 2], [0, 1, 2]
    )
    rejected.append(
        expect_rejection(
            "NC9_disallowed_specialization_pole_hit",
            "DISALLOWED_SPECIALIZATION_POLE_HIT",
            lambda: certify_valuation_minor(valid_mat_pq),
            lambda: certify_valuation_minor(bad_u_mat_pq),
        )
    )

    # NC10: Label collision (colliding w_j values)
    w_collided = list(w_all)
    w_collided[1] = w_collided[0]
    rejected.append(
        expect_rejection(
            "NC10_label_collision",
            "LABEL_COLLISION_DETECTED",
            lambda: build_matched_pole_submatrix(w_all, u3, [0, 1, 2], [0, 1, 2]),
            lambda: build_matched_pole_submatrix(w_collided, u3, [0, 1, 2], [0, 1, 2]),
        )
    )

    # NC11: Tied minimum-weight permutations with cancelling signed leading sum L_* = 0
    mat_tie_nonzero = [
        [([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(1)])],
        [([Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1), Fraction(1)], [Fraction(0), Fraction(1)]), ([Fraction(1)], [Fraction(1)])],
        [([Fraction(1)], [Fraction(1)]), ([Fraction(1)], [Fraction(1)]), ([Fraction(1)], [Fraction(0), Fraction(1)])],
    ]
    rejected.append(
        expect_rejection(
            "NC11_tied_cancelling_valuation_terms",
            "TIED_MINIMUM_LEADING_SUM_ZERO",
            lambda: certify_valuation_minor(valid_mat_pq),
            lambda: certify_valuation_minor(mat_tie_nonzero),
        )
    )

    # NC12: Swapped sign matrix W on one weighted panel (B11)
    t_swapped = [list(r) for r in t_eps]
    t_swapped[1][2] = -t_swapped[1][2]
    rejected.append(
        expect_rejection(
            "NC12_swapped_panel_W",
            "SWAPPED_PANEL_SIGN_W_MISMATCH",
            lambda: check_common_sign_W_across_panels(h2, t_eps),
            lambda: check_common_sign_W_across_panels(h2, t_swapped),
        )
    )

    # NC13: Real matrix rank-s additive correction kills unshifted 3x3 minor (needs 5x5)
    z5 = [Fraction(10 + 2 * i) for i in range(5)]
    w5 = [Fraction(1 + 2 * j) for j in range(5)]
    c5 = [[Fraction(1) / (z5[i] - w5[j]) for j in range(5)] for i in range(5)]
    e_rank2 = [list(c5[0]), list(c5[1])] + [[Fraction(0)] * 5 for _ in range(3)]
    rejected.append(
        expect_rejection(
            "NC13_unshifted_minor_under_additive_rank_s",
            "ADDITIVE_CORRECTION_KILLS_UNSHIFTED_MINOR",
            lambda: check_additive_correction_resistance(c5, e_rank2, 2, 5),
            lambda: check_additive_correction_resistance(c5, e_rank2, 2, 3),
        )
    )

    # NC14: Entrywise division by rank-2 Cauchy denominator is NOT rank-preserving
    p_ones = [[Fraction(1) for _ in range(4)] for _ in range(4)]
    q_rank1 = [[Fraction((i + 1) * (j + 2)) for j in range(4)] for i in range(4)]
    q_cauchy = [[Fraction(10 + 2 * i) - Fraction(1 + 2 * j) for j in range(4)] for i in range(4)]
    rejected.append(
        expect_rejection(
            "NC14_entrywise_division_not_rank_preserving",
            "ENTRYWISE_DIVISION_NOT_RANK_PRESERVING",
            lambda: check_entrywise_division_rank_bound(p_ones, q_rank1),
            lambda: check_entrywise_division_rank_bound(p_ones, q_cauchy),
        )
    )

    # NC15: Diagonal erasures destroy all 3x3 unerased minors on a 4x4 grid
    rejected.append(
        expect_rejection(
            "NC15_erasure_destroys_all_target_minors",
            "NO_SURVIVING_UNERASED_MINOR",
            lambda: check_erasure_surviving_minor(4, {(0, 0), (1, 1), (2, 2)}, 2),
            lambda: check_erasure_surviving_minor(4, {(0, 0), (1, 1), (2, 2), (3, 3)}, 3),
        )
    )

    # NC16: B1 system-dependent child promoted as common child
    sys_costs = [
        [Fraction(1), Fraction(5), Fraction(3)],
        [Fraction(5), Fraction(1), Fraction(3)],
    ]
    rejected.append(
        expect_rejection(
            "NC16_b1_system_dependent_common_child",
            "B1_SYSTEM_DEPENDENT_COMMON_CHILD",
            lambda: check_b1_common_child_certificate(sys_costs, [2, 2], Fraction(3)),
            lambda: check_b1_common_child_certificate(sys_costs, [0, 1], Fraction(1)),
        )
    )

    # NC17: B2 transitive restricted-tier leak through a pure intermediate
    pure_nodes = {"W19-02": "Tier(a)", "Mid": "Tier(a)/(b)", "W20-04": "Tier(a)/(b)"}
    pure_edges = [("W19-02", "Mid"), ("Mid", "W20-04")]
    leaked_nodes = {"BadC2": "Tier(c2)", "Mid": "Tier(a)/(b)", "W20-04": "Tier(a)/(b)"}
    leaked_edges = [("BadC2", "Mid"), ("Mid", "W20-04")]
    rejected.append(
        expect_rejection(
            "NC17_b2_restricted_tier_leak",
            "B2_RESTRICTED_TIER_LEAK",
            lambda: check_b2_pure_dag_tiers(pure_nodes, pure_edges),
            lambda: check_b2_pure_dag_tiers(leaked_nodes, leaked_edges),
        )
    )

    # NC18: B8 T_eta unchanged peak does not preserve support 4 at eta = 1/2 (support is 16)
    rejected.append(
        expect_rejection(
            "NC18_b8_t_eta_support_expanded",
            "B8_T_ETA_SUPPORT_EXPANDED",
            lambda: check_b8_t_eta_support(Fraction(0), 4),
            lambda: check_b8_t_eta_support(Fraction(1, 2), 4),
        )
    )

    # NC19: B10 rank-1 positive multiplier on H_3 yields full rank 8
    u8 = [Fraction(i + 1) for i in range(8)]
    v8 = [Fraction(i + 2) for i in range(8)]
    uv8 = [[u8[i] * v8[j] for j in range(8)] for i in range(8)]
    scaled_h3 = [[u8[i] * h3[i][j] * v8[j] for j in range(8)] for i in range(8)]
    rejected.append(
        expect_rejection(
            "NC19_b10_rank1_multiplier_full_rank",
            "B10_RANK1_MULTIPLIER_FULL_RANK",
            lambda: check_b10_rank1_multiplier_assumption(uv8, 1),
            lambda: check_b10_rank1_multiplier_assumption(scaled_h3, 1),
        )
    )

    # NC20: Panel-to-uniform error budget violated when discarded mass + panel error > 1/100
    rejected.append(
        expect_rejection(
            "NC20_panel_to_uniform_error_exceeded",
            "UNIFORM_WALSH_ERROR_EXCEEDS_1_OVER_100",
            lambda: check_panel_to_uniform_error(Fraction(1, 200), Fraction(1, 200)),
            lambda: check_panel_to_uniform_error(Fraction(1, 150), Fraction(1, 200)),
        )
    )

    # NC21: Slow-window shell jump failure at k = 70000, b = 69584 (d_b = 272 > 264 = K)
    rejected.append(
        expect_rejection(
            "NC21_slow_window_db_exceeds_k_at_70000",
            "SLOW_WINDOW_DB_EXCEEDS_K",
            lambda: check_slow_window_shell(73984, 73984 - 272),
            lambda: check_slow_window_shell(70000, 69584),
        )
    )

    # NC22: Conservative directed-interval guard rejects interval strictly below true ln(10^40000)
    # that falls inside the coarser 25-term enclosure ln_k_star_iv
    _, ln10_tight = build_ln_constants(terms=40)
    ln_k_star_tight = scale_interval_pos(ln10_tight, Fraction(40000))
    mid_below = (ln_k_star_iv[0] + ln_k_star_tight[0]) / Fraction(2)
    fake_below_iv = (mid_below, mid_below)
    valid_above_iv = scale_interval_pos(ln2_iv, Fraction(132878))
    rejected.append(
        expect_rejection(
            "NC22_nonconservative_overlap_below_10_40000",
            "K_BELOW_10_40000_THRESHOLD",
            lambda: check_b6_rank_threshold(
                Fraction(1), Fraction(1, 83), Fraction(0), valid_above_iv, ln_k_star_iv, ln2_iv
            ),
            lambda: check_b6_rank_threshold(
                Fraction(1), Fraction(1, 83), Fraction(0), fake_below_iv, ln_k_star_iv, ln2_iv
            ),
        )
    )

    return rejected


def main():
    ln2_iv, ln10_iv = build_ln_constants(terms=25)
    c1, worst_margin = verify_section_1_b6_criterion_and_thresholds(ln2_iv, ln10_iv)
    c2 = verify_section_2_spectral_truncation_and_tail_floor()
    c3 = verify_section_3_valuation_adaptive_and_w19_04_instantiation()
    c4 = verify_section_4_boundaries()
    rejected = verify_section_5_negative_controls(ln2_iv, ln10_iv)
    total_positive = c1 + c2 + c3 + c4

    margin_floor_1000 = (worst_margin * Fraction(1000)).numerator // (
        (worst_margin * Fraction(1000)).denominator
    )
    print("W20-04 exact rational verification: OK")
    print(f"section1_b6_thresholds_checks={c1}")
    print(f"section2_spectral_tail_checks={c2}")
    print(f"section3_valuation_adaptive_checks={c3}")
    print(f"section4_boundary_checks={c4}")
    print(f"total_positive_checks={total_positive}")
    print(f"worst_sub_endpoint_log82_margin_gt={margin_floor_1000}/1000")
    print(f"negative_controls_rejected={len(rejected)}")
    for idx, name in enumerate(rejected, 1):
        print(f"  [{idx:02d}] REJECTED {name}")


if __name__ == "__main__":
    main()
