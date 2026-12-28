#!/usr/bin/env python3
"""Exact stdlib verifier for Phase 16 Wave 20 Lane 03 (W20-03).

Verifies:
1. Rational root isolation of lambda = cos(2 pi / 7) from 8 x^3 + 4 x^2 - 4 x - 1
   and directed rational interval bounds for contraction deficits and overheads.
2. Exact evaluation inverses, degree-1 complete-block structure, commutators in
   both orders, single-slice recovery, and cubic compatibility on real rational
   Walsh panels (with nonzero tail and with zero tail).
3. Sign-Sensitive Trace-Form Inertia Theorem (H_p = E^T diag(d_p) E = H_empty D_p),
   exact rational congruence inertia including genuine 2 by 2 hyperbolic pivots,
   magnitude invariance, restricted Walsh XOR Gram matrices with and without tails,
   and Walsh-Hadamard Fourier inversion recovery of the column-sign multiset.
4. Complex cube-root group witness over Q[z] / (z^2 + z + 1) across multiple
   (n_1, B_0) pairs, verifying Vandermonde separation, weighted mean-zero hyperplane
   Gram identity, exact closed-form determinants, det(R_stack) != 0, generic ranks
   2 B_0 and n_1 B_0, and separation of generic vs universal vs cheap perturbations.
5. Working non-hardcoded negative controls covering reversed slices, flipped Walsh
   signs, positive controls, raw traces, singular groups, zero weights, duplicated
   slots, dropped output heights, nonlinear sign maps, rational chamber readouts,
   unrelated conjugators, commutator transfer deficits, and boundaries B1-B12.
"""

from fractions import Fraction
import itertools
import math

ZERO = Fraction(0)
ONE = Fraction(1)
TWO = Fraction(2)
THREE = Fraction(3)


# ---------------------------------------------------------------------------
# 1. Exact scalar and directed rational interval helpers
# ---------------------------------------------------------------------------

def compute_parity_sign(n):
    return 1 - 2 * (n % 2)


def compute_walsh_entry(x, y):
    bit_sum = bin(x & y).count("1")
    return 1 - 2 * (bit_sum % 2)


def compute_sqrt_interval(val, scale):
    """Return exact (lo, hi) Fraction enclosure of sqrt(val) with val >= 0."""
    if val < ZERO:
        raise ValueError("negative argument to sqrt")
    if val == ZERO:
        return (ZERO, ZERO)
    num = val.numerator
    den = val.denominator
    scaled_num = num * den * scale * scale
    root = math.isqrt(scaled_num)
    denom = den * scale
    lo = Fraction(root, denom)
    if root * root == scaled_num:
        return (lo, lo)
    hi = Fraction(root + 1, denom)
    assert lo * lo < val < hi * hi
    return (lo, hi)


def evaluate_cubic_lambda(x):
    return Fraction(8) * x * x * x + Fraction(4) * x * x - Fraction(4) * x - ONE


def compute_g_interval(u_lo, u_hi, scale):
    """Enclose increasing g(u) = u / sqrt(1 + u^2) on [u_lo, u_hi] with u_lo > 0."""
    assert ZERO < u_lo <= u_hi
    s_lo_a, s_hi_a = compute_sqrt_interval(ONE + u_lo * u_lo, scale)
    s_lo_b, s_hi_b = compute_sqrt_interval(ONE + u_hi * u_hi, scale)
    return (u_lo / s_hi_a, u_hi / s_lo_b)


def verify_constants_and_contraction_intervals():
    """Verify lambda root isolation, theta enclosure, and contraction deficits."""
    scale_20 = 10 ** 20
    scale_24 = 10 ** 24

    # Check cubic isolation on (3/5, 2/3) and 16-digit enclosure
    assert evaluate_cubic_lambda(ZERO) == Fraction(-1)
    assert evaluate_cubic_lambda(Fraction(1, 2)) == Fraction(-1)
    assert evaluate_cubic_lambda(Fraction(3, 5)) == Fraction(-29, 125)
    assert evaluate_cubic_lambda(Fraction(2, 3)) == Fraction(13, 27)
    lam_lo = Fraction(6234898018587335, 10 ** 16)
    lam_hi = Fraction(6234898018587336, 10 ** 16)
    f_lo = evaluate_cubic_lambda(lam_lo)
    f_hi = evaluate_cubic_lambda(lam_hi)
    assert f_lo < ZERO < f_hi

    # Exact polynomial identity: (x^2 + 3x - 1)^2 - (1 + x^2)(1 + (1 - x)^2) == f(x)
    for sample in range(-3, 5):
        xv = Fraction(sample)
        lhs = (xv * xv + THREE * xv - ONE) ** 2 - (ONE + xv * xv) * (ONE + (ONE - xv) ** 2)
        assert lhs == evaluate_cubic_lambda(xv)

    # Enclose sqrt(2), sqrt(5), c_gold, and theta = -B'(1 - lambda)
    s2_lo, s2_hi = compute_sqrt_interval(TWO, scale_20)
    s5_lo, s5_hi = compute_sqrt_interval(Fraction(5), scale_20)
    c_gold_hi = (s5_hi - ONE) / TWO
    assert lam_lo > c_gold_hi
    assert lam_hi < Fraction(5, 8)

    # 1/2 - 1/(2 sqrt(2)) > 1/7 (exact decay exponent in W19-03)
    decay_lo = Fraction(1, 2) - ONE / (TWO * s2_lo)
    assert decay_lo > Fraction(1, 7)

    # Enclose theta = (g(lambda) - g(1 - lambda)) / 2
    p_lo = ONE - lam_hi
    p_hi = ONE - lam_lo
    g_lam_lo, g_lam_hi = compute_g_interval(lam_lo, lam_hi, scale_24)
    g_p_lo, g_p_hi = compute_g_interval(p_lo, p_hi, scale_24)
    theta_lo = (g_lam_lo - g_p_hi) / TWO
    theta_hi = (g_lam_hi - g_p_lo) / TWO
    assert Fraction(8835, 100000) < theta_lo < theta_hi < Fraction(8836, 100000)

    # Commutator deficit: 1 - 1/sqrt(2) and 2 - sqrt(2)
    def_one_lo = ONE - ONE / s2_lo
    def_two_lo = TWO - s2_hi
    assert def_one_lo > Fraction(2928, 10000)
    assert def_two_lo > Fraction(5857, 10000)
    # Exact integer cross-check: (14143 / 10000)^2 > 2
    assert 14143 * 14143 > 2 * 10000 * 10000

    # Two-copy vertical stacking overhead at a = 2^(t/2), t/w -> 1/(1 - theta)
    one_minus_theta_hi = ONE - theta_lo
    stack2_coeff_lo = ONE / (TWO * s2_hi * one_minus_theta_hi)
    assert stack2_coeff_lo > Fraction(3878, 10000)
    remaining_hi = lam_hi - stack2_coeff_lo
    assert remaining_hi < Fraction(2357, 10000) < lam_lo

    # Multi-block r-fold stacking overhead for r = 2..10
    r_margins = []
    for r_val in range(2, 11):
        r_frac = Fraction(r_val)
        step = ONE - ONE / r_frac
        sum_delta_lo = ZERO
        for j_idx in range(1, r_val + 1):
            s_prev = Fraction(j_idx - 1, r_val)
            s_curr = Fraction(j_idx, r_val)
            d1_lo, _ = compute_sqrt_interval(step * step + s_prev * s_prev, scale_20)
            d2_lo, _ = compute_sqrt_interval(step * step + (ONE - s_curr) * (ONE - s_curr), scale_20)
            delta_j_lo = (step + d1_lo + d2_lo) / TWO
            sum_delta_lo = sum_delta_lo + delta_j_lo
        overhead_lo = sum_delta_lo - Fraction(r_val - 1)
        lower_target = Fraction(r_val - 1, 2)
        assert overhead_lo > lower_target
        r_margins.append((r_val, overhead_lo - lower_target))

    # Horizontal [0, 2] x [0, 1] trace-table constant: (3 + sqrt(17)) / 2 < 4
    _, s17_hi = compute_sqrt_interval(Fraction(17), scale_20)
    assert (THREE + s17_hi) / TWO < Fraction(4)

    # Degree-1 schedule divisibility and size checks for m = 2..200:
    # - t1 >= 2 => D_0 = 2^t1 + 1 >= 5 odd => (2^m) mod D_0 != 0 for all m >= 2
    # - B_0 = floor(2^m / D_0) == 0 for m = 2..6, and B_0 >= 1 with N - b < b and b_1 >= N/2 for m >= 7
    # - W_1 strict diagonal dominance: 2^m > 4 m^4 + 2 m^2 for m = 20..200
    for m_val in range(2, 201):
        t1_val = 0
        while (1 << t1_val) < m_val * m_val:
            t1_val += 1
        assert t1_val >= 2
        n1_val = 1 << t1_val
        d0_val = n1_val + 1
        n_val = 1 << m_val
        rem = n_val % d0_val
        assert rem != 0
        b0_val = n_val // d0_val
        if m_val <= 6:
            assert b0_val == 0
        else:
            b_val = b0_val * d0_val
            b1_val = b0_val * n1_val
            assert b0_val >= 1
            assert 1 <= n_val - b_val <= n1_val
            assert n_val - b_val < b_val
            assert b1_val * 2 >= n_val
        if m_val >= 20:
            assert n_val > 4 * (m_val ** 4) + 2 * (m_val ** 2)
    assert (1 << 18) < 4 * (18 ** 4)

    min_r_margin = min(item[1] for item in r_margins)
    return {
        "lam_lo": lam_lo,
        "lam_hi": lam_hi,
        "theta_lo": theta_lo,
        "theta_hi": theta_hi,
        "def_one_lo": def_one_lo,
        "def_two_lo": def_two_lo,
        "stack2_coeff_lo": stack2_coeff_lo,
        "remaining_hi": remaining_hi,
        "min_r_margin": min_r_margin,
        "r_count": len(r_margins),
    }


# ---------------------------------------------------------------------------
# 2. Exact Fraction linear algebra and congruence inertia (with 2x2 pivots)
# ---------------------------------------------------------------------------

def make_zero_matrix(rows, cols):
    return [[ZERO for _ in range(cols)] for _ in range(rows)]


def make_identity_matrix(size):
    mat = make_zero_matrix(size, size)
    for idx in range(size):
        mat[idx][idx] = ONE
    return mat


def copy_matrix(mat):
    return [list(row) for row in mat]


def transpose_matrix(mat):
    if not mat:
        return []
    rows = len(mat)
    cols = len(mat[0])
    return [[mat[r][c] for r in range(rows)] for c in range(cols)]


def multiply_matrices(a_mat, b_mat):
    rows = len(a_mat)
    mid = len(b_mat)
    cols = len(b_mat[0])
    out = make_zero_matrix(rows, cols)
    for r in range(rows):
        row_a = a_mat[r]
        row_out = out[r]
        for k in range(mid):
            val = row_a[k]
            if val == ZERO:
                continue
            row_b = b_mat[k]
            for c in range(cols):
                if row_b[c] != ZERO:
                    row_out[c] = row_out[c] + val * row_b[c]
    return out


def subtract_matrices(a_mat, b_mat):
    rows = len(a_mat)
    cols = len(a_mat[0])
    return [[a_mat[r][c] - b_mat[r][c] for c in range(cols)] for r in range(rows)]


def add_matrices(a_mat, b_mat):
    rows = len(a_mat)
    cols = len(a_mat[0])
    return [[a_mat[r][c] + b_mat[r][c] for c in range(cols)] for r in range(rows)]


def compute_trace(mat):
    total = ZERO
    for idx in range(len(mat)):
        total = total + mat[idx][idx]
    return total


def compute_det_and_inverse(mat):
    """Exact Gauss-Jordan determinant and inverse over Fraction."""
    n = len(mat)
    aug = [list(mat[r]) + [ONE if r == c else ZERO for c in range(n)] for r in range(n)]
    det = ONE
    for col in range(n):
        pivot_row = None
        for r in range(col, n):
            if aug[r][col] != ZERO:
                pivot_row = r
                break
        if pivot_row is None:
            return (ZERO, None)
        if pivot_row != col:
            aug[col], aug[pivot_row] = aug[pivot_row], aug[col]
            det = -det
        piv = aug[col][col]
        det = det * piv
        inv_piv = ONE / piv
        row_col = aug[col]
        for j in range(2 * n):
            row_col[j] = row_col[j] * inv_piv
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if factor == ZERO:
                continue
            row_r = aug[r]
            for j in range(col, 2 * n):
                row_r[j] = row_r[j] - factor * row_col[j]
    inv = [row[n:] for row in aug]
    return (det, inv)


def compute_matrix_rank(mat):
    """Exact Gaussian elimination rank over Fraction."""
    rows = len(mat)
    if rows == 0:
        return 0
    cols = len(mat[0])
    work = copy_matrix(mat)
    rank = 0
    for col in range(cols):
        if rank >= rows:
            break
        piv = None
        for r in range(rank, rows):
            if work[r][col] != ZERO:
                piv = r
                break
        if piv is None:
            continue
        if piv != rank:
            work[rank], work[piv] = work[piv], work[rank]
        piv_val = work[rank][col]
        row_p = work[rank]
        for r in range(rank + 1, rows):
            if work[r][col] == ZERO:
                continue
            factor = work[r][col] / piv_val
            row_r = work[r]
            for c in range(col, cols):
                row_r[c] = row_r[c] - factor * row_p[c]
        rank += 1
    return rank


def is_symmetric_matrix(mat):
    n = len(mat)
    for r in range(n):
        if len(mat[r]) != n:
            return False
        for c in range(r + 1, n):
            if mat[r][c] != mat[c][r]:
                return False
    return True


def compute_rational_congruence_inertia(h_mat):
    """Compute exact inertia (n_pos, n_neg, n_zero) via P^T H P = block_diag.

    Uses 1 by 1 nonzero diagonal pivots when available, and genuine 2 by 2
    hyperbolic block pivots [[0, c], [c, 0]] (inertia (1, 1, 0)) whenever all
    remaining active diagonal entries vanish. Verifies P^T H P == D and det(P) != 0.
    """
    assert is_symmetric_matrix(h_mat)
    n = len(h_mat)
    work = copy_matrix(h_mat)
    p_mat = make_identity_matrix(n)

    def swap_rc(a_idx, b_idx):
        if a_idx == b_idx:
            return
        work[a_idx], work[b_idx] = work[b_idx], work[a_idx]
        for r in range(n):
            work[r][a_idx], work[r][b_idx] = work[r][b_idx], work[r][a_idx]
            p_mat[r][a_idx], p_mat[r][b_idx] = p_mat[r][b_idx], p_mat[r][a_idx]

    n_pos = 0
    n_neg = 0
    n_zero = 0
    piv_1x1 = 0
    piv_2x2 = 0
    k = 0

    while k < n:
        diag_piv = None
        for idx in range(k, n):
            if work[idx][idx] != ZERO:
                diag_piv = idx
                break
        if diag_piv is not None:
            swap_rc(k, diag_piv)
            d_val = work[k][k]
            if d_val > ZERO:
                n_pos += 1
            else:
                n_neg += 1
            piv_1x1 += 1
            for j in range(k + 1, n):
                if work[k][j] == ZERO:
                    continue
                mult = work[k][j] / d_val
                # Column j -= mult * Column k, then Row j -= mult * Row k
                for r in range(n):
                    p_mat[r][j] = p_mat[r][j] - mult * p_mat[r][k]
                for r in range(k, n):
                    work[r][j] = work[r][j] - mult * work[r][k]
                for c in range(k, n):
                    work[j][c] = work[j][c] - mult * work[k][c]
            k += 1
        else:
            # All remaining diagonal entries are zero: search for nonzero off-diagonal
            off_pair = None
            for i_idx in range(k, n):
                for j_idx in range(i_idx + 1, n):
                    if work[i_idx][j_idx] != ZERO:
                        off_pair = (i_idx, j_idx)
                        break
                if off_pair is not None:
                    break
            if off_pair is None:
                n_zero += (n - k)
                break
            i_idx, j_idx = off_pair
            swap_rc(k, i_idx)
            swap_rc(k + 1, j_idx)
            c_val = work[k][k + 1]
            assert work[k][k] == ZERO and work[k + 1][k + 1] == ZERO and c_val != ZERO
            # 2 by 2 hyperbolic block B = [[0, c], [c, 0]], B^{-1} = [[0, 1/c], [1/c, 0]]
            n_pos += 1
            n_neg += 1
            piv_2x2 += 1
            for j in range(k + 2, n):
                u_val = work[k][j]
                v_val = work[k + 1][j]
                if u_val == ZERO and v_val == ZERO:
                    continue
                # Solve B [m0, m1]^T = [u, v]^T => m0 = v / c, m1 = u / c
                m0 = v_val / c_val
                m1 = u_val / c_val
                for r in range(n):
                    p_mat[r][j] = p_mat[r][j] - m0 * p_mat[r][k] - m1 * p_mat[r][k + 1]
                for r in range(k, n):
                    work[r][j] = work[r][j] - m0 * work[r][k] - m1 * work[r][k + 1]
                for c in range(k, n):
                    work[j][c] = work[j][c] - m0 * work[k][c] - m1 * work[k + 1][c]
            k += 2

    # Independent congruence audit: P^T H P == work and det(P) != 0
    det_p, _ = compute_det_and_inverse(p_mat)
    assert det_p != ZERO
    p_t = transpose_matrix(p_mat)
    rebuilt = multiply_matrices(multiply_matrices(p_t, h_mat), p_mat)
    assert rebuilt == work
    return {
        "n_pos": n_pos,
        "n_neg": n_neg,
        "n_zero": n_zero,
        "sig": n_pos - n_neg,
        "piv_1x1": piv_1x1,
        "piv_2x2": piv_2x2,
    }


# ---------------------------------------------------------------------------
# 3. Degree-1 complete-block basis, operators, and trace-form theorem
# ---------------------------------------------------------------------------

def build_degree1_basis(n1, b0):
    """Return ordered complete-block basis B_1 = G_0 sqcup G_1.

    G_0 entries: ("g0", j) representing x_0^(3 j), 0 <= j < b0.
    G_1 entries: ("g1", j, k) representing x_0^(3 j) x_k, 0 <= j < b0, 0 <= k < n1.
    """
    basis = []
    for j in range(b0):
        basis.append(("g0", j))
    for j in range(b0):
        for k in range(n1):
            basis.append(("g1", j, k))
    return basis


def evaluate_basis_monomial(mon, col_vec):
    if mon[0] == "g0":
        j = mon[1]
        return col_vec[0] ** (3 * j)
    j = mon[1]
    k = mon[2]
    return (col_vec[0] ** (3 * j)) * col_vec[k]


def build_evaluation_matrix(y_table, n1, b0):
    basis = build_degree1_basis(n1, b0)
    b_size = len(basis)
    assert len(y_table) == n1 and len(y_table[0]) == b_size
    e_mat = make_zero_matrix(b_size, b_size)
    for col_idx in range(b_size):
        col_vec = [y_table[row_idx][col_idx] for row_idx in range(n1)]
        for mon_idx, mon in enumerate(basis):
            e_mat[col_idx][mon_idx] = evaluate_basis_monomial(mon, col_vec)
    return e_mat


def build_operators_from_table(y_table, n1, b0):
    """Build E, E^{-1}, A_i, R_{0, i}, Z'_i, and R_stack from table Y'."""
    e_mat = build_evaluation_matrix(y_table, n1, b0)
    det_e, e_inv = compute_det_and_inverse(e_mat)
    if det_e == ZERO:
        return {"invertible": False, "det_e": ZERO, "e_mat": e_mat}
    b_size = b0 * (n1 + 1)
    a_list = []
    r0_list = []
    z_list = []
    for i in range(n1):
        diag_e = [[y_table[i][r] * e_mat[r][c] for c in range(b_size)] for r in range(b_size)]
        a_i = multiply_matrices(e_inv, diag_e)
        a_list.append(a_i)
        r0_i = [a_i[r][b0:] for r in range(b0)]
        z_i = [a_i[r][b0:] for r in range(b0, b_size)]
        r0_list.append(r0_i)
        z_list.append(z_i)
    r_stack = []
    for i in range(n1):
        r_stack.extend(r0_list[i])
    return {
        "invertible": True,
        "det_e": det_e,
        "e_mat": e_mat,
        "e_inv": e_inv,
        "a_list": a_list,
        "r0_list": r0_list,
        "z_list": z_list,
        "r_stack": r_stack,
    }


def extract_r0_from_commutator_slice(z_list, n1, b0, reversed_order=False):
    """Recover R_{0, k} from l = i slice of [Z'_k, Z'_i] (or reversed [Z'_i, Z'_k])."""
    recovered_r0 = []
    for k in range(n1):
        i = 1 if k == 0 else 0
        if not reversed_order:
            comm = subtract_matrices(
                multiply_matrices(z_list[k], z_list[i]),
                multiply_matrices(z_list[i], z_list[k]),
            )
        else:
            comm = subtract_matrices(
                multiply_matrices(z_list[i], z_list[k]),
                multiply_matrices(z_list[k], z_list[i]),
            )
        r0_k = []
        for j_prime in range(b0):
            row_idx = j_prime * n1 + i
            r0_k.append(list(comm[row_idx]))
        recovered_r0.append(r0_k)
    return recovered_r0


def assemble_a_from_z_and_r0(z_list, r0_list, n1, b0):
    b_size = b0 * (n1 + 1)
    a_rec = []
    for k in range(n1):
        mat = make_zero_matrix(b_size, b_size)
        for j_prime in range(b0):
            for c_idx in range(b0 * n1):
                mat[j_prime][b0 + c_idx] = r0_list[k][j_prime][c_idx]
        for j_val in range(b0):
            mat[b0 + j_val * n1 + k][j_val] = ONE
        for r_idx in range(b0 * n1):
            for c_idx in range(b0 * n1):
                mat[b0 + r_idx][b0 + c_idx] = z_list[k][r_idx][c_idx]
        a_rec.append(mat)
    return a_rec


def check_degree1_block_and_commutator_identities(y_table, ops, n1, b0, a_candidate=None):
    """Check 2x2 block form, intertwining, commutation, both slice orders, symmetry, cubic."""
    if not ops["invertible"]:
        return (False, "singular_evaluation_E")
    e_mat = ops["e_mat"]
    a_list = ops["a_list"] if a_candidate is None else a_candidate
    r0_list = ops["r0_list"]
    z_list = ops["z_list"]
    b_size = b0 * (n1 + 1)

    # 1. Intertwining E A_i == diag(Y'_i) E
    for i in range(n1):
        lhs = multiply_matrices(e_mat, a_list[i])
        rhs = [[y_table[i][r] * e_mat[r][c] for c in range(b_size)] for r in range(b_size)]
        if lhs != rhs:
            return (False, "intertwining_failed")

    # 2. Exact 2x2 block form A_i = [[0, R_{0,i}], [S_i, Z'_i]]
    for i in range(n1):
        for r in range(b0):
            for c in range(b0):
                if a_list[i][r][c] != ZERO:
                    return (False, "g0_g0_block_nonzero")
        for j_prime in range(b0):
            for l_idx in range(n1):
                for j_val in range(b0):
                    expected = ONE if (j_prime == j_val and l_idx == i) else ZERO
                    if a_list[i][b0 + j_prime * n1 + l_idx][j_val] != expected:
                        return (False, "shift_block_mismatch")

    # 3. Commuting A_i and [Z'_k, Z'_i] in BOTH orders
    comm_ranks = []
    for k in range(n1):
        for i in range(n1):
            comm_a = subtract_matrices(
                multiply_matrices(a_list[k], a_list[i]),
                multiply_matrices(a_list[i], a_list[k]),
            )
            if any(val != ZERO for row in comm_a for val in row):
                return (False, "A_operators_do_not_commute")
            if k == i:
                continue
            comm_ki = subtract_matrices(
                multiply_matrices(z_list[k], z_list[i]),
                multiply_matrices(z_list[i], z_list[k]),
            )
            comm_ik = subtract_matrices(
                multiply_matrices(z_list[i], z_list[k]),
                multiply_matrices(z_list[k], z_list[i]),
            )
            comm_ranks.append(compute_matrix_rank(comm_ki))
            # Check exact slice entries and off-{i, k} zero support in BOTH orders
            for j_prime in range(b0):
                for l_idx in range(n1):
                    row_idx = j_prime * n1 + l_idx
                    for col_idx in range(b0 * n1):
                        exp_ki = ZERO
                        if l_idx == i:
                            exp_ki = r0_list[k][j_prime][col_idx]
                        elif l_idx == k:
                            exp_ki = -r0_list[i][j_prime][col_idx]
                        if comm_ki[row_idx][col_idx] != exp_ki:
                            return (False, "slice_formula_ki_mismatch")
                        if comm_ik[row_idx][col_idx] != -exp_ki:
                            return (False, "slice_formula_ik_mismatch")

    # 4. Symmetry and cubic compatibility R_{0, i} Z'_k == R_{0, k} Z'_i
    for i in range(n1):
        for k in range(n1):
            if multiply_matrices(r0_list[i], z_list[k]) != multiply_matrices(r0_list[k], z_list[i]):
                return (False, "cubic_compatibility_failed")
            for j_prime in range(b0):
                for j_val in range(b0):
                    if r0_list[i][j_prime][j_val * n1 + k] != r0_list[k][j_prime][j_val * n1 + i]:
                        return (False, "r0_symmetry_failed")
                    for l_idx in range(n1):
                        if z_list[i][j_prime * n1 + l_idx][j_val * n1 + k] != z_list[k][j_prime * n1 + l_idx][j_val * n1 + i]:
                            return (False, "z_symmetry_failed")

    # 5. Horizontal concatenation M_i ranks
    concat_ranks = []
    for i in range(n1):
        cols_blocks = []
        for k in range(n1):
            if k == i:
                continue
            comm_ki = subtract_matrices(
                multiply_matrices(z_list[k], z_list[i]),
                multiply_matrices(z_list[i], z_list[k]),
            )
            cols_blocks.append(comm_ki)
        m_i = []
        for r_idx in range(b0 * n1):
            row_joined = []
            for blk in cols_blocks:
                row_joined.extend(blk[r_idx])
            m_i.append(row_joined)
        concat_ranks.append(compute_matrix_rank(m_i))

    return (True, {"comm_ranks": comm_ranks, "concat_ranks": concat_ranks})


def compute_basis_operator_powers(a_list, n1, b0):
    """Return list of matrices g_a(A) for all basis monomials g_a in B_1."""
    b_size = b0 * (n1 + 1)
    ident = make_identity_matrix(b_size)
    a0 = a_list[0]
    a0_cube = multiply_matrices(multiply_matrices(a0, a0), a0)
    cube_powers = [ident]
    for _ in range(1, b0):
        cube_powers.append(multiply_matrices(cube_powers[-1], a0_cube))
    g_mats = []
    for j in range(b0):
        g_mats.append(cube_powers[j])
    for j in range(b0):
        for k in range(n1):
            g_mats.append(multiply_matrices(cube_powers[j], a_list[k]))
    return g_mats


def compute_word_operator(a_list, word, b_size):
    mat = make_identity_matrix(b_size)
    for idx in word:
        mat = multiply_matrices(mat, a_list[idx])
    return mat


def compute_trace_form_matrix(g_mats, d_word):
    """Compute H_p[a, b'] = tr(g_a(A) g_{b'}(A) D_p)."""
    b_size = len(g_mats)
    g_d = [multiply_matrices(g_mat, d_word) for g_mat in g_mats]
    h_mat = make_zero_matrix(b_size, b_size)
    for a_idx in range(b_size):
        ga = g_mats[a_idx]
        for b_idx in range(a_idx, b_size):
            # tr(ga * (gb * D_p)) = sum_{r, c} ga[r][c] * gd[c][r]
            gd = g_d[b_idx]
            val = ZERO
            for r in range(b_size):
                row_a = ga[r]
                for c in range(b_size):
                    if row_a[c] != ZERO and gd[c][r] != ZERO:
                        val = val + row_a[c] * gd[c][r]
            h_mat[a_idx][b_idx] = val
            h_mat[b_idx][a_idx] = val
    return h_mat


def compute_expected_congruence_form(e_mat, y_table, word):
    """Compute E^T diag(prod_{i in word} Y'_{i, c}) E directly."""
    b_size = len(e_mat)
    d_vec = []
    for c_idx in range(b_size):
        prod = ONE
        for i_idx in word:
            prod = prod * y_table[i_idx][c_idx]
        d_vec.append(prod)
    e_t = transpose_matrix(e_mat)
    scaled_e = [[d_vec[r] * e_mat[r][c] for c in range(b_size)] for r in range(b_size)]
    return multiply_matrices(e_t, scaled_e)


def compute_word_xor(row_labels, word):
    xor_val = 0
    for idx in word:
        xor_val ^= row_labels[idx]
    return xor_val


def check_walsh_trace_form_theorem(y_table, row_labels, col_labels, m_bits, n1, b0, word_family):
    """Full checker for the Sign-Sensitive Trace-Form Inertia Theorem and XOR Gram matrix."""
    n_total = 1 << m_bits
    b_size = b0 * (n1 + 1)
    tail_size = n_total - b_size

    ops = build_operators_from_table(y_table, n1, b0)
    if not ops["invertible"]:
        return (False, "singular_evaluation_E")

    # Recover A_k strictly from Z'_k via l = i slice of [Z'_k, Z'_i]
    r0_rec = extract_r0_from_commutator_slice(ops["z_list"], n1, b0, reversed_order=False)
    a_rec = assemble_a_from_z_and_r0(ops["z_list"], r0_rec, n1, b0)
    ok_id, info_id = check_degree1_block_and_commutator_identities(y_table, ops, n1, b0, a_candidate=a_rec)
    if not ok_id:
        return (False, info_id)

    g_mats = compute_basis_operator_powers(a_rec, n1, b0)

    # Check H_empty
    d_empty = make_identity_matrix(b_size)
    h_empty = compute_trace_form_matrix(g_mats, d_empty)
    h_empty_exp = compute_expected_congruence_form(ops["e_mat"], y_table, ())
    if h_empty != h_empty_exp:
        return (False, "h_empty_congruence_mismatch")
    in_empty = compute_rational_congruence_inertia(h_empty)
    if (in_empty["n_pos"], in_empty["n_neg"], in_empty["n_zero"]) != (b_size, 0, 0):
        return (False, "h_empty_not_positive_definite")

    # Compute normalized signature table Sigma over word_family pairs
    m_words = len(word_family)
    sigma_mat = make_zero_matrix(m_words, m_words)
    raw_trace_mat = make_zero_matrix(m_words, m_words)
    checked_words = 0
    total_2x2 = in_empty["piv_2x2"]
    max_neg_dev = 0
    max_off_diag = ZERO

    # Cache by reduced squarefree word parity? No: compute directly for every pair (u <= v)!
    for u in range(m_words):
        for v in range(u, m_words):
            concat_word = word_family[u] + word_family[v]
            d_word = compute_word_operator(a_rec, concat_word, b_size)
            h_word = compute_trace_form_matrix(g_mats, d_word)
            h_word_exp = compute_expected_congruence_form(ops["e_mat"], y_table, concat_word)
            if h_word != h_word_exp:
                return (False, "h_word_congruence_mismatch")
            if h_word != multiply_matrices(h_empty, d_word):
                return (False, "h_word_h_empty_factorization_mismatch")
            inertia = compute_rational_congruence_inertia(h_word)
            total_2x2 += inertia["piv_2x2"]
            checked_words += 1
            if inertia["n_zero"] != 0:
                return (False, "h_word_singular")
            xor_val = compute_word_xor(row_labels, concat_word)
            if xor_val == 0:
                if inertia["n_neg"] != 0 or inertia["n_pos"] != b_size:
                    return (False, "zero_xor_negative_index_nonzero")
            else:
                half_n = n_total // 2
                if not (half_n - tail_size <= inertia["n_neg"] <= half_n):
                    return (False, "nonzero_xor_negative_index_out_of_tail_band")
                dev = abs(half_n - inertia["n_neg"])
                if dev > max_neg_dev:
                    max_neg_dev = dev
            sig_norm = Fraction(inertia["sig"], b_size)
            sigma_mat[u][v] = sig_norm
            sigma_mat[v][u] = sig_norm
            if u != v and abs(sig_norm) > max_off_diag:
                max_off_diag = abs(sig_norm)
            raw_val = compute_trace(d_word) / Fraction(b_size)
            raw_trace_mat[u][v] = raw_val
            raw_trace_mat[v][u] = raw_val

    # Check exact restricted Walsh Gram identity and tail-orthogonal identity
    phi_b = []
    for word in word_family:
        xv = compute_word_xor(row_labels, word)
        phi_b.append([Fraction(compute_walsh_entry(xv, y_col)) for y_col in col_labels])
    gram_expected = make_zero_matrix(m_words, m_words)
    for u in range(m_words):
        for v in range(m_words):
            dot = ZERO
            for c_idx in range(b_size):
                dot = dot + phi_b[u][c_idx] * phi_b[v][c_idx]
            gram_expected[u][v] = dot / Fraction(b_size)
    if sigma_mat != gram_expected:
        return (False, "sigma_not_equal_to_restricted_walsh_gram")

    # Verify exact tail identity b * Sigma == N * I_M - Phi_tail * Phi_tail^T
    xors = [compute_word_xor(row_labels, word) for word in word_family]
    distinct_xors = (len(set(xors)) == m_words)
    if distinct_xors:
        retained_set = set(col_labels)
        tail_cols = [y_col for y_col in range(n_total) if y_col not in retained_set]
        assert len(tail_cols) == tail_size
        phi_tail = []
        for xv in xors:
            phi_tail.append([Fraction(compute_walsh_entry(xv, y_col)) for y_col in tail_cols])
        for u in range(m_words):
            for v in range(m_words):
                tail_dot = ZERO
                for t_idx in range(tail_size):
                    tail_dot = tail_dot + phi_tail[u][t_idx] * phi_tail[v][t_idx]
                rhs = (Fraction(n_total) if u == v else ZERO) - tail_dot
                if sigma_mat[u][v] * Fraction(b_size) != rhs:
                    return (False, "tail_orthogonal_identity_failed")

    sigma_rank = compute_matrix_rank(sigma_mat)
    if distinct_xors and sigma_rank < max(0, m_words - tail_size):
        return (False, "sigma_rank_below_tail_lower_bound")
    if distinct_xors and (m_words - 1) * tail_size < b_size:
        if sigma_rank != m_words:
            return (False, "strictly_diagonally_dominant_sigma_not_full_rank")

    return (
        True,
        {
            "det_e": ops["det_e"],
            "det_r_stack": compute_det_and_inverse(ops["r_stack"])[0],
            "comm_ranks": info_id["comm_ranks"],
            "concat_ranks": info_id["concat_ranks"],
            "checked_words": checked_words,
            "sigma_mat": sigma_mat,
            "raw_trace_mat": raw_trace_mat,
            "sigma_rank": sigma_rank,
            "max_neg_dev": max_neg_dev,
            "max_off_diag": max_off_diag,
            "piv_2x2": total_2x2,
        },
    )


def verify_fourier_multiset_recovery(y_table, n1, b0):
    """Recover exact multiset of column sign vectors from {sig(H_p) : p subseteq [n1]}."""
    ops = build_operators_from_table(y_table, n1, b0)
    assert ops["invertible"]
    b_size = b0 * (n1 + 1)
    r0_rec = extract_r0_from_commutator_slice(ops["z_list"], n1, b0, reversed_order=False)
    a_rec = assemble_a_from_z_and_r0(ops["z_list"], r0_rec, n1, b0)
    g_mats = compute_basis_operator_powers(a_rec, n1, b0)

    sig_by_mask = {}
    for mask in range(1 << n1):
        word = tuple(bit for bit in range(n1) if (mask >> bit) & 1)
        d_word = compute_word_operator(a_rec, word, b_size)
        h_word = compute_trace_form_matrix(g_mats, d_word)
        in_word = compute_rational_congruence_inertia(h_word)
        assert in_word["n_zero"] == 0
        sig_by_mask[mask] = in_word["sig"]

    # Walsh-Hadamard inversion on {+1, -1}^n1
    recovered_counts = {}
    for sign_tuple in itertools.product((1, -1), repeat=n1):
        total = ZERO
        for mask in range(1 << n1):
            chi_s = 1
            for bit in range(n1):
                if (mask >> bit) & 1:
                    chi_s *= sign_tuple[bit]
            total = total + Fraction(chi_s * sig_by_mask[mask])
        count_frac = total / Fraction(1 << n1)
        assert count_frac.denominator == 1 and count_frac >= ZERO
        if count_frac > ZERO:
            recovered_counts[sign_tuple] = count_frac.numerator

    true_counts = {}
    for col_idx in range(b_size):
        sign_tuple = tuple(1 if y_table[r][col_idx] > ZERO else -1 for r in range(n1))
        true_counts[sign_tuple] = true_counts.get(sign_tuple, 0) + 1
    assert recovered_counts == true_counts
    return (len(sig_by_mask), sum(recovered_counts.values()))


# ---------------------------------------------------------------------------
# 4. Exact arithmetic in Q[omega] = Q[z] / (z^2 + z + 1) for cube-root witness
# ---------------------------------------------------------------------------

Q0 = (ZERO, ZERO)
Q1 = (ONE, ZERO)
Q_OMEGA = (ZERO, ONE)


def add_qo(x, y):
    return (x[0] + y[0], x[1] + y[1])


def sub_qo(x, y):
    return (x[0] - y[0], x[1] - y[1])


def neg_qo(x):
    return (-x[0], -x[1])


def mul_qo(x, y):
    # (a + b w)(c + d w) = (ac - bd) + (ad + bc - bd) w using w^2 = -1 - w
    ac = x[0] * y[0]
    bd = x[1] * y[1]
    ad_bc = x[0] * y[1] + x[1] * y[0]
    return (ac - bd, ad_bc - bd)


def inv_qo(x):
    a, b = x
    norm = a * a - a * b + b * b
    if norm == ZERO:
        raise ZeroDivisionError("zero in Q[omega]")
    return ((a - b) / norm, -b / norm)


def pow_qo(x, exp):
    assert exp >= 0
    res = Q1
    base = x
    e = exp
    while e > 0:
        if e & 1:
            res = mul_qo(res, base)
        base = mul_qo(base, base)
        e >>= 1
    return res


def make_zero_qo(rows, cols):
    return [[Q0 for _ in range(cols)] for _ in range(rows)]


def multiply_qo_matrices(a_mat, b_mat):
    rows = len(a_mat)
    mid = len(b_mat)
    cols = len(b_mat[0])
    out = make_zero_qo(rows, cols)
    for r in range(rows):
        row_a = a_mat[r]
        row_out = out[r]
        for k in range(mid):
            val = row_a[k]
            if val == Q0:
                continue
            row_b = b_mat[k]
            for c in range(cols):
                if row_b[c] != Q0:
                    row_out[c] = add_qo(row_out[c], mul_qo(val, row_b[c]))
    return out


def subtract_qo_matrices(a_mat, b_mat):
    rows = len(a_mat)
    cols = len(a_mat[0])
    return [[sub_qo(a_mat[r][c], b_mat[r][c]) for c in range(cols)] for r in range(rows)]


def compute_qo_det_and_inverse(mat):
    n = len(mat)
    aug = [list(mat[r]) + [Q1 if r == c else Q0 for c in range(n)] for r in range(n)]
    det = Q1
    for col in range(n):
        piv_row = None
        for r in range(col, n):
            if aug[r][col] != Q0:
                piv_row = r
                break
        if piv_row is None:
            return (Q0, None)
        if piv_row != col:
            aug[col], aug[piv_row] = aug[piv_row], aug[col]
            det = neg_qo(det)
        piv = aug[col][col]
        det = mul_qo(det, piv)
        inv_piv = inv_qo(piv)
        row_col = aug[col]
        for j in range(2 * n):
            row_col[j] = mul_qo(row_col[j], inv_piv)
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if factor == Q0:
                continue
            row_r = aug[r]
            for j in range(col, 2 * n):
                row_r[j] = sub_qo(row_r[j], mul_qo(factor, row_col[j]))
    inv = [row[n:] for row in aug]
    return (det, inv)


def compute_qo_rank(mat):
    rows = len(mat)
    cols = len(mat[0])
    work = [list(row) for row in mat]
    rank = 0
    for col in range(cols):
        if rank >= rows:
            break
        piv = None
        for r in range(rank, rows):
            if work[r][col] != Q0:
                piv = r
                break
        if piv is None:
            continue
        if piv != rank:
            work[rank], work[piv] = work[piv], work[rank]
        inv_piv = inv_qo(work[rank][col])
        row_p = work[rank]
        for r in range(rank + 1, rows):
            if work[r][col] == Q0:
                continue
            factor = mul_qo(work[r][col], inv_piv)
            row_r = work[r]
            for c in range(col, cols):
                row_r[c] = sub_qo(row_r[c], mul_qo(factor, row_p[c]))
        rank += 1
    return rank


def build_cube_root_group_witness(n1, b0, alphas=None, xi_list=None):
    """Build complex cube-root group witness Y* over Q[omega].

    Default: alpha_g = g + 1, xi_0 = 1, xi_1 = ... = xi_{n1} = omega,
    weights w_0 = (1 - omega)/3, w_s = (2 + omega)/(3 n1), u_k = e_1 - e_{k+1}.
    """
    if alphas is None:
        alphas = [(Fraction(g + 1), ZERO) for g in range(b0)]
    if xi_list is None:
        xi_list = [Q1] + [Q_OMEGA for _ in range(n1)]
    d0 = n1 + 1
    b_size = b0 * d0
    y_star = make_zero_qo(n1, b_size)
    for g in range(b0):
        alpha_g = alphas[g]
        for s in range(d0):
            col_idx = g * d0 + s
            y_star[0][col_idx] = mul_qo(alpha_g, xi_list[s])
            for k in range(1, n1):
                if s == 1:
                    y_star[k][col_idx] = Q1
                elif s == k + 1:
                    y_star[k][col_idx] = (Fraction(-1), ZERO)
                else:
                    y_star[k][col_idx] = Q0
    return (y_star, alphas, xi_list)


def check_cube_root_witness(n1, b0, alphas=None, xi_list=None):
    """Verify Vandermonde separation, hyperplane Gram identity, det(R_stack) != 0, and ranks."""
    y_star, alphas, xi_list = build_cube_root_group_witness(n1, b0, alphas=alphas, xi_list=xi_list)
    d0 = n1 + 1
    b_size = b0 * d0
    basis = build_degree1_basis(n1, b0)

    # Direct full b by b evaluation matrix E(Y*)
    e_mat = make_zero_qo(b_size, b_size)
    for col_idx in range(b_size):
        x0 = y_star[0][col_idx]
        for mon_idx, mon in enumerate(basis):
            if mon[0] == "g0":
                e_mat[col_idx][mon_idx] = pow_qo(x0, 3 * mon[1])
            else:
                e_mat[col_idx][mon_idx] = mul_qo(pow_qo(x0, 3 * mon[1]), y_star[mon[2]][col_idx])

    det_e, e_inv = compute_qo_det_and_inverse(e_mat)
    if det_e == Q0:
        return (False, "singular_evaluation_E")

    # Verify Vandermonde factorization and constant-vector Gram split
    w0 = (Fraction(1, 3), Fraction(-1, 3))
    w_rest = (Fraction(2, 3 * n1), Fraction(1, 3 * n1))
    weights = [w0] + [w_rest for _ in range(n1)]
    # Check sum(w) == 1 and w^T xi == 0 (for default xi)
    if xi_list == [Q1] + [Q_OMEGA for _ in range(n1)]:
        w_sum = Q0
        w_xi = Q0
        for s in range(d0):
            w_sum = add_qo(w_sum, weights[s])
            w_xi = add_qo(w_xi, mul_qo(weights[s], xi_list[s]))
        assert w_sum == Q1 and w_xi == Q0

        # Check closed-form M_g^T diag(w) M_g == [[1, 0], [0, R^{(g)}]] and det(R^{(g)})
        one_minus_w = (ONE, Fraction(-1))
        two_plus_w = (TWO, ONE)
        m_blocks = []
        r_blocks = []
        for g in range(b0):
            alpha_g = alphas[g]
            m_g = make_zero_qo(d0, d0)
            for s in range(d0):
                m_g[s][0] = Q1
                for k in range(n1):
                    m_g[s][k + 1] = y_star[k][g * d0 + s]
            m_blocks.append(m_g)
            det_mg, _ = compute_qo_det_and_inverse(m_g)
            sign_n1 = compute_parity_sign(n1 - 1)
            exp_det_mg = mul_qo(
                mul_qo((Fraction(sign_n1 * n1), ZERO), alpha_g),
                (Fraction(-1), ONE),
            )
            assert det_mg == exp_det_mg
            # Build M_g^T diag(w) M_g
            mt_w_m = make_zero_qo(d0, d0)
            for r in range(d0):
                for c in range(d0):
                    acc = Q0
                    for s in range(d0):
                        acc = add_qo(acc, mul_qo(mul_qo(m_g[s][r], weights[s]), m_g[s][c]))
                    mt_w_m[r][c] = acc
            assert mt_w_m[0][0] == Q1
            for k in range(1, d0):
                assert mt_w_m[0][k] == Q0 and mt_w_m[k][0] == Q0
            r_g = [row[1:] for row in mt_w_m[1:]]
            r_blocks.append(r_g)
            det_rg, _ = compute_qo_det_and_inverse(r_g)
            # Closed form: alpha_g^2 (1 - w) (2 + w)^(n1 - 2) / (3^(n1 - 1) n1^(n1 - 2))
            num_closed = mul_qo(
                mul_qo(mul_qo(alpha_g, alpha_g), one_minus_w),
                pow_qo(two_plus_w, n1 - 2),
            )
            denom_int = (3 ** (n1 - 1)) * (n1 ** (n1 - 2))
            exp_det_rg = mul_qo(num_closed, (Fraction(1, denom_int), ZERO))
            assert det_rg == exp_det_rg and det_rg != Q0
            # Also check det(R^{(g)}) == det(M_g)^2 * prod(w_s)
            prod_w = Q1
            for ws in weights:
                prod_w = mul_qo(prod_w, ws)
            assert det_rg == mul_qo(mul_qo(det_mg, det_mg), prod_w)

        # Explicitly verify Vandermonde group factorization of E_grouped
        v_mat = make_zero_qo(b0, b0)
        for g in range(b0):
            c_g = pow_qo(alphas[g], 3)
            for j in range(b0):
                v_mat[g][j] = pow_qo(c_g, j)
        det_v, v_inv = compute_qo_det_and_inverse(v_mat)
        assert det_v != Q0
        v_kron_d0 = make_zero_qo(b_size, b_size)
        blk_m = make_zero_qo(b_size, b_size)
        for g in range(b0):
            for s in range(d0):
                for t in range(d0):
                    blk_m[g * d0 + s][g * d0 + t] = m_blocks[g][s][t]
            for j in range(b0):
                for t in range(d0):
                    v_kron_d0[g * d0 + t][j * d0 + t] = v_mat[g][j]
        e_grouped_prod = multiply_qo_matrices(blk_m, v_kron_d0)
        # Map grouped column index (j, t) to B_1 basis index
        for col_idx in range(b_size):
            for j in range(b0):
                assert e_grouped_prod[col_idx][j * d0] == e_mat[col_idx][j]
                for k in range(n1):
                    assert e_grouped_prod[col_idx][j * d0 + 1 + k] == e_mat[col_idx][b0 + j * n1 + k]

    # Build A_i, Z'_i, R_{0, i}, and R_stack directly from full E^{-1} diag(Y*_i) E
    r0_list = []
    z_list = []
    for i in range(n1):
        diag_e = [[mul_qo(y_star[i][r], e_mat[r][c]) for c in range(b_size)] for r in range(b_size)]
        a_i = multiply_qo_matrices(e_inv, diag_e)
        r0_list.append([a_i[r][b0:] for r in range(b0)])
        z_list.append([a_i[r][b0:] for r in range(b0, b_size)])

    r_stack = []
    for i in range(n1):
        r_stack.extend(r0_list[i])

    if xi_list == [Q1] + [Q_OMEGA for _ in range(n1)]:
        # Verify exact group similarity R_stack_perm == (V^{-1} otimes I_n1) (oplus R^{(g)}) (V otimes I_n1)
        m_size = b0 * n1
        v_kron_n1 = make_zero_qo(m_size, m_size)
        vinv_kron_n1 = make_zero_qo(m_size, m_size)
        blk_r = make_zero_qo(m_size, m_size)
        for g in range(b0):
            for i in range(n1):
                for k in range(n1):
                    blk_r[g * n1 + i][g * n1 + k] = r_blocks[g][i][k]
            for j in range(b0):
                for k in range(n1):
                    v_kron_n1[g * n1 + k][j * n1 + k] = v_mat[g][j]
                    vinv_kron_n1[g * n1 + k][j * n1 + k] = v_inv[g][j]
        sim_rhs = multiply_qo_matrices(multiply_qo_matrices(vinv_kron_n1, blk_r), v_kron_n1)
        for j_prime in range(b0):
            for i in range(n1):
                for col_idx in range(m_size):
                    assert r0_list[i][j_prime][col_idx] == sim_rhs[j_prime * n1 + i][col_idx]
    det_r_stack, _ = compute_qo_det_and_inverse(r_stack)
    if det_r_stack == Q0:
        return (False, "singular_r_stack")

    # Verify exact ranks: 2 B_0 for every single commutator, n_1 B_0 for every M_i
    for k in range(n1):
        for i in range(n1):
            if k == i:
                continue
            comm_ki = subtract_qo_matrices(
                multiply_qo_matrices(z_list[k], z_list[i]),
                multiply_qo_matrices(z_list[i], z_list[k]),
            )
            rk_comm = compute_qo_rank(comm_ki)
            if rk_comm != 2 * b0:
                return (False, "single_commutator_rank_below_2B0")
    for i in range(n1):
        blocks = []
        for k in range(n1):
            if k == i:
                continue
            blocks.append(
                subtract_qo_matrices(
                    multiply_qo_matrices(z_list[k], z_list[i]),
                    multiply_qo_matrices(z_list[i], z_list[k]),
                )
            )
        m_i = []
        for r_idx in range(b0 * n1):
            row_joined = []
            for blk in blocks:
                row_joined.extend(blk[r_idx])
            m_i.append(row_joined)
        if compute_qo_rank(m_i) != n1 * b0:
            return (False, "concatenation_rank_below_n1B0")

    return (True, {"det_e": det_e, "det_r_stack": det_r_stack})


# ---------------------------------------------------------------------------
# 5. Fixture builders and checkers for negative controls and boundaries
# ---------------------------------------------------------------------------

def build_signed_table(row_labels, col_labels, magnitudes, use_walsh=True):
    rows = len(row_labels)
    cols = len(col_labels)
    table = []
    for r in range(rows):
        row = []
        for c in range(cols):
            sgn = compute_walsh_entry(row_labels[r], col_labels[c]) if use_walsh else 1
            row.append(Fraction(sgn) * magnitudes[r][c])
        table.append(row)
    return table


def build_heterogeneous_magnitudes(rows, cols, salt=0):
    mags = []
    for r in range(rows):
        row = []
        for c in range(cols):
            # Deterministic strictly positive varied rationals avoiding algebraic degeneracies
            num = 3 + ((5 * r + 7 * c + 11 * r * c + 13 * salt + c * c) % 17)
            den = 2 + ((3 * r + 2 * c + 5 * salt) % 7)
            row.append(Fraction(num, den))
        mags.append(row)
    return mags


def build_small_integer_magnitudes(rows, cols):
    """Build heterogeneous strictly positive small-integer magnitudes for larger b."""
    mags = []
    for r in range(rows):
        row = []
        for c in range(cols):
            if r == 0:
                val = 1 + ((c + (c // 3)) % 3)
            else:
                val = 1 + ((3 * r + 2 * c + r * c + (c // 4)) % 5)
            row.append(Fraction(val))
        mags.append(row)
    return mags


def build_cheap_reciprocal_positive_panel(n1, b_size, eps_frac):
    """Build J + eps (Z_1 + Z_2) at L = 3 with disjoint negative roots."""
    a_nodes = [Fraction(i + 1) for i in range(n1)]
    v_nodes = [Fraction(c + 1) for c in range(b_size)]
    table = []
    for r in range(n1):
        # Row polynomial D_r(v) = prod_{t=1}^3 (v + 3*r + t)
        d_roots = [Fraction(3 * r + t) for t in (1, 2, 3)]
        row = []
        for c in range(b_size):
            # Column polynomial Q_c(a) = prod_{t=1}^3 (a + 3*c + t)
            q_val = ONE
            for t in (1, 2, 3):
                q_val = q_val * (a_nodes[r] + Fraction(3 * c + t))
            d_val = ONE
            for root_shift in d_roots:
                d_val = d_val * (v_nodes[c] + root_shift)
            entry = ONE + eps_frac * (ONE / q_val + ONE / d_val)
            row.append(entry)
        table.append(row)
    return table


def check_disjoint_slot_reading(n_rows, n_cols, d_plus, slots_lists, a_height, claimed_area_rows):
    """Check W19-03 Section 10 disjoint-slot reading and output-height normalization."""
    seen = set()
    b0_count = len(slots_lists)
    if b0_count == 0:
        return (False, "empty_batches")
    s_slots = len(slots_lists[0])
    for batch in slots_lists:
        if len(batch) != s_slots:
            return (False, "inconsistent_slot_count")
        for q_list in batch:
            if len(q_list) != d_plus:
                return (False, "wrong_slot_width")
            for col in q_list:
                if col < 0 or col >= n_cols:
                    return (False, "column_out_of_range")
                if col in seen:
                    return (False, "duplicated_column_slot")
                seen.add(col)
    if len(seen) > n_cols:
        return (False, "slot_overflow")
    # First-row-ones test: F_h(Z_{b,1}) = d_plus, F_h(Y_b) = d_plus, excess H = 0 on a_height * d_plus
    # First inequality requires claimed_area_rows * d_plus * 2^H <= s_slots * sum F_h(Z_{b, nu})
    # For a_height = 1, s_slots = 1, H = 0 on area a_height * d_plus = d_plus:
    lhs = Fraction(claimed_area_rows * d_plus)
    rhs = Fraction(s_slots * s_slots * a_height * d_plus)
    if lhs > rhs:
        return (False, "output_height_first_inequality_failed")
    return (True, "disjoint_slot_valid")


def check_linear_operator_map(map_fn, mat_a, mat_b, scalar_c):
    """Check whether map_fn satisfies homogeneity f(c A) == c f(A) and additivity f(A+B) == f(A)+f(B)."""
    val_a = map_fn(mat_a)
    val_b = map_fn(mat_b)
    scaled_a = [[scalar_c * cell for cell in row] for row in mat_a]
    sum_ab = add_matrices(mat_a, mat_b)
    if map_fn(scaled_a) != scalar_c * val_a:
        return (False, "homogeneity_failed")
    if map_fn(sum_ab) != val_a + val_b:
        return (False, "additivity_failed")
    return (True, "linear_map_valid")


def check_rational_readout_two_chambers(deg_p, deg_q, c1, c2, pts_ch1, pts_ch2):
    """Test whether univariate P(t)/Q(t) can equal c1 on pts_ch1 and c2 on pts_ch2 with Q != 0.

    Sets up the homogeneous linear system for coefficients of (P, Q) satisfying:
      P(t) - c1 Q(t) = 0 on pts_ch1,
      P(t) - c2 Q(t) = 0 on pts_ch2.
    Checks whether any nontrivial solution has Q not identically zero.
    """
    n_p = deg_p + 1
    n_q = deg_q + 1
    total_vars = n_p + n_q
    rows = []
    for t_val in pts_ch1:
        row = [t_val ** j for j in range(n_p)] + [-c1 * (t_val ** j) for j in range(n_q)]
        rows.append(row)
    for t_val in pts_ch2:
        row = [t_val ** j for j in range(n_p)] + [-c2 * (t_val ** j) for j in range(n_q)]
        rows.append(row)
    rk = compute_matrix_rank(rows)
    if rk == total_vars:
        return (False, "only_trivial_zero_solution")
    return (True, "nontrivial_solution_exists")


def check_commutator_transfer_claim(s1_frac, s2_frac, s2_lo, claimed_lower_coeff):
    """Check whether commutator upper bound can certify claimed_lower_coeff * log_2 n1.

    For any feasible vertical split s1, s2 >= 0 with s1 + s2 <= 1, the commutator
    upper bound minus zero-excess paid cost (per log_2 n1) is at most
    (s1 + s2) / sqrt(2) - 1 <= (s1 + s2) / s2_lo - 1.
    A claimed lower bound coeff requires gap_hi >= claimed_lower_coeff.
    """
    assert s1_frac >= ZERO and s2_frac >= ZERO and s1_frac + s2_frac <= ONE
    gap_hi = (s1_frac + s2_frac) / s2_lo - ONE
    if gap_hi < claimed_lower_coeff:
        return (False, "strictly_negative_commutator_transfer_margin")
    return (True, "margin_feasible")


def check_t_eta_support_b8(eta):
    """Check T_eta Fourier dominance vs support expansion (B8)."""
    # Exact 2-bit table T_eta on F_2^2 x F_2^2 from W19-03 NC12
    # Entries indexed by (a, b, a', b') with (a xor b, a' xor b') in F_2^2 x F_2^2
    # For eta = 0, support is {(u, u)} of size 4; for eta = 1/2, support expands to 16.
    support_count = 0
    for u in range(4):
        for v in range(4):
            val = ONE if u == v else eta / Fraction(4)
            if val != ZERO:
                support_count += 1
    if support_count != 4:
        return (False, "support_expanded_beyond_common_label")
    return (True, "common_label_support_exact")


def check_b1_common_child(system_choices):
    """Check whether all systems admit a single common choice (B1 quantifier test)."""
    common = set(system_choices[0])
    for choice_set in system_choices[1:]:
        common = common.intersection(choice_set)
    if not common:
        return (False, "no_common_system_independent_child")
    return (True, sorted(common))


def check_b10_multiplicative_gauge_rank(m_bits, u_vec, v_vec, claimed_rank):
    """Check rank of diag(u) H_m diag(v) against claimed_rank (B10)."""
    n_size = 1 << m_bits
    mat = [
        [u_vec[r] * Fraction(compute_walsh_entry(r, c)) * v_vec[c] for c in range(n_size)]
        for r in range(n_size)
    ]
    actual_rank = compute_matrix_rank(mat)
    if actual_rank != claimed_rank:
        return (False, "multiplicative_gauge_preserves_full_rank")
    return (True, actual_rank)


def check_b2_dependency_tiers(node_tiers):
    """Check that no forbidden tier leaks into the pure dependency DAG (B2)."""
    allowed = {"Tier(a)", "Tier(b)", "Tier(a)/(b)"}
    for node_name, tier in node_tiers.items():
        if tier not in allowed:
            return (False, "forbidden_tier_" + node_name + "_" + tier)
    return (True, "pure_tier_dag_clean")


# ---------------------------------------------------------------------------
# 6. Main verification driver
# ---------------------------------------------------------------------------

def run_all_verifications():
    # Group 1: Constants and rational intervals
    const_info = verify_constants_and_contraction_intervals()
    s2_lo, _ = compute_sqrt_interval(TWO, 10 ** 20)

    # Group 2: Explicit 2 by 2 hyperbolic pivot tests on zero-diagonal symmetric matrices
    hyp_3x3 = [
        [ZERO, Fraction(3), ONE],
        [Fraction(3), ZERO, Fraction(-2)],
        [ONE, Fraction(-2), ZERO],
    ]
    in_hyp3 = compute_rational_congruence_inertia(hyp_3x3)
    assert in_hyp3["piv_2x2"] >= 1
    assert compute_det_and_inverse(hyp_3x3)[0] == Fraction(-12)
    assert (in_hyp3["n_pos"], in_hyp3["n_neg"], in_hyp3["n_zero"]) == (2, 1, 0)

    hyp_4x4 = [
        [ZERO, TWO, ZERO, Fraction(5)],
        [TWO, ZERO, Fraction(-3), ZERO],
        [ZERO, Fraction(-3), ZERO, Fraction(7)],
        [Fraction(5), ZERO, Fraction(7), ZERO],
    ]
    in_hyp4 = compute_rational_congruence_inertia(hyp_4x4)
    assert in_hyp4["piv_2x2"] == 2
    assert compute_det_and_inverse(hyp_4x4)[0] == Fraction(841)
    assert (in_hyp4["n_pos"], in_hyp4["n_neg"], in_hyp4["n_zero"]) == (2, 2, 0)

    # Genuine zero-diagonal H_{(0)} on exact H_2 (basis {1, x_0, x_1, x_0 x_1}, 4 columns)
    h2_pts = [(ONE, ONE), (Fraction(-1), ONE), (ONE, Fraction(-1)), (Fraction(-1), Fraction(-1))]
    e_h2 = [[ONE, pt[0], pt[1], pt[0] * pt[1]] for pt in h2_pts]
    h0_h2 = compute_expected_congruence_form(e_h2, [[pt[0] for pt in h2_pts], [pt[1] for pt in h2_pts]], (0,))
    assert all(h0_h2[idx][idx] == ZERO for idx in range(4))
    in_h2_0 = compute_rational_congruence_inertia(h0_h2)
    assert in_h2_0["piv_2x2"] == 2
    assert (in_h2_0["n_pos"], in_h2_0["n_neg"], in_h2_0["n_zero"]) == (2, 2, 0)

    # Group 3: Real rational Walsh panels (Fixtures A, B, C) and Trace-Form Inertia Theorem
    # Fixture A: m = 3, N = 8, n_1 = 2, B_0 = 2, b = 6, tail N - b = 2
    rows_a = [1, 2]
    cols_a = [0, 1, 2, 3, 4, 5]
    mags_a = build_heterogeneous_magnitudes(2, 6, salt=1)
    y_walsh_a = build_signed_table(rows_a, cols_a, mags_a, use_walsh=True)
    words_a = [(), (0,), (1,), (0, 1)]
    ok_a, res_a = check_walsh_trace_form_theorem(y_walsh_a, rows_a, cols_a, 3, 2, 2, words_a)
    assert ok_a, res_a
    assert res_a["comm_ranks"] == [4, 4] and res_a["concat_ranks"] == [4, 4]
    assert res_a["det_r_stack"] != ZERO
    assert res_a["sigma_rank"] == 4
    fourier_a = verify_fourier_multiset_recovery(y_walsh_a, 2, 2)
    assert fourier_a == (4, 6)

    # Fixture B: m = 3, N = 8, n_1 = 3, B_0 = 2, b = 8, tail N - b = 0 (exact orthogonality)
    rows_b = [1, 2, 4]
    cols_b = [0, 1, 2, 3, 4, 5, 6, 7]
    mags_b1 = build_heterogeneous_magnitudes(3, 8, salt=2)
    mags_b2 = build_heterogeneous_magnitudes(3, 8, salt=9)
    y_walsh_b1 = build_signed_table(rows_b, cols_b, mags_b1, use_walsh=True)
    y_walsh_b2 = build_signed_table(rows_b, cols_b, mags_b2, use_walsh=True)
    y_pos_b1 = build_signed_table(rows_b, cols_b, mags_b1, use_walsh=False)
    words_b = [(), (0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]
    ok_b1, res_b1 = check_walsh_trace_form_theorem(y_walsh_b1, rows_b, cols_b, 3, 3, 2, words_b)
    ok_b2, res_b2 = check_walsh_trace_form_theorem(y_walsh_b2, rows_b, cols_b, 3, 3, 2, words_b)
    assert ok_b1 and ok_b2
    assert res_b1["comm_ranks"] == [4, 4, 4, 4, 4, 4]
    assert res_b1["concat_ranks"] == [6, 6, 6]
    assert res_b1["det_r_stack"] != ZERO
    # Exact orthogonality when tail = 0: Sigma == I_8, and magnitude invariance across mags_b1 vs mags_b2
    assert res_b1["sigma_mat"] == make_identity_matrix(8)
    assert res_b1["sigma_mat"] == res_b2["sigma_mat"]
    assert res_b1["raw_trace_mat"] != res_b2["raw_trace_mat"]
    assert res_b1["raw_trace_mat"] != res_b1["sigma_mat"]
    fourier_b = verify_fourier_multiset_recovery(y_walsh_b1, 3, 2)
    assert fourier_b == (8, 8)

    # Check positive control Y_pos_b1: all H_p positive definite, Sigma == J_8 of rank 1, generic ranks 4 and 6
    ops_pos_b = build_operators_from_table(y_pos_b1, 3, 2)
    ok_pos_id, info_pos_id = check_degree1_block_and_commutator_identities(y_pos_b1, ops_pos_b, 3, 2)
    assert ok_pos_id and info_pos_id["comm_ranks"] == [4, 4, 4, 4, 4, 4] and info_pos_id["concat_ranks"] == [6, 6, 6]
    g_pos_b = compute_basis_operator_powers(ops_pos_b["a_list"], 3, 2)
    for w_item in words_b:
        h_pos = compute_trace_form_matrix(g_pos_b, compute_word_operator(ops_pos_b["a_list"], w_item, 8))
        in_pos = compute_rational_congruence_inertia(h_pos)
        assert (in_pos["n_pos"], in_pos["n_neg"], in_pos["n_zero"]) == (8, 0, 0)

    # Fixture C: finite Theorem 3.2 panel (m = 4, N = 16, n_1 = 4 = m, D_0 = 5, B_0 = 3, b = 15, tail = 1;
    # note: the n_1 = 2^ceil(2 log_2 m) degree-1 schedule has B_0 >= 1 only for m >= 7)
    rows_c = [1, 2, 4, 8]
    cols_c = list(range(15))
    mags_c = build_small_integer_magnitudes(4, 15)
    y_walsh_c = build_signed_table(rows_c, cols_c, mags_c, use_walsh=True)
    words_c = [(), (0,), (1,), (2,), (3,)]
    ok_c, res_c = check_walsh_trace_form_theorem(y_walsh_c, rows_c, cols_c, 4, 4, 3, words_c)
    assert ok_c, res_c
    assert res_c["comm_ranks"] == [6] * 12
    assert res_c["concat_ranks"] == [12] * 4
    assert res_c["det_r_stack"] != ZERO
    assert res_c["sigma_rank"] == 5
    assert res_c["max_neg_dev"] <= 1
    assert res_c["max_off_diag"] == Fraction(1, 15)

    # Cheap reciprocal positive control Y_+ = J + eps (Z_1 + Z_2) at L = 3 (n_1 = 2, B_0 = 2, b = 6)
    y_recip_pos = build_cheap_reciprocal_positive_panel(2, 6, Fraction(1, 10))
    ops_recip = build_operators_from_table(y_recip_pos, 2, 2)
    ok_recip, info_recip = check_degree1_block_and_commutator_identities(y_recip_pos, ops_recip, 2, 2)
    assert ok_recip and ops_recip["det_e"] != ZERO
    assert compute_det_and_inverse(ops_recip["r_stack"])[0] != ZERO
    assert info_recip["comm_ranks"] == [4, 4] and info_recip["concat_ranks"] == [4, 4]
    g_recip = compute_basis_operator_powers(ops_recip["a_list"], 2, 2)
    for w_item in words_a:
        in_r = compute_rational_congruence_inertia(
            compute_trace_form_matrix(g_recip, compute_word_operator(ops_recip["a_list"], w_item, 6))
        )
        assert (in_r["n_pos"], in_r["n_neg"], in_r["n_zero"]) == (6, 0, 0)

    # Group 4: Complex cube-root group witness over Q[z]/(z^2 + z + 1) across 7 (n_1, B_0) pairs
    cube_pairs = [(2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (4, 1), (4, 2)]
    for n1_v, b0_v in cube_pairs:
        ok_q, info_q = check_cube_root_witness(n1_v, b0_v)
        assert ok_q, (n1_v, b0_v, info_q)

    # Separation of generic vs universal at B_0 = 1, n_1 = 2
    y_b0_1_deg = [
        [ONE, Fraction(-1), ONE],
        [ONE, Fraction(-1), Fraction(-1)],
    ]
    ops_deg = build_operators_from_table(y_b0_1_deg, 2, 1)
    ok_deg, info_deg = check_degree1_block_and_commutator_identities(y_b0_1_deg, ops_deg, 2, 1)
    assert ok_deg and ops_deg["det_e"] == Fraction(4)
    assert compute_matrix_rank(ops_deg["r0_list"][0]) == 1
    assert compute_matrix_rank(ops_deg["r0_list"][1]) == 1
    assert compute_det_and_inverse(ops_deg["r_stack"])[0] == ZERO
    assert info_deg["comm_ranks"] == [1, 1] and info_deg["concat_ranks"] == [1, 1]

    # Perturbed B_0 = 1, n_1 = 2 with all w_s != 0 (L_0 = 3): exact formula det(R_stack) == det(E)^2 prod w_s
    y_b0_1_gen = [
        [Fraction(11, 10), Fraction(-13, 10), Fraction(17, 10)],
        [Fraction(19, 10), Fraction(-23, 10), Fraction(-29, 10)],
    ]
    ops_gen1 = build_operators_from_table(y_b0_1_gen, 2, 1)
    ok_gen1, info_gen1 = check_degree1_block_and_commutator_identities(y_b0_1_gen, ops_gen1, 2, 1)
    assert ok_gen1 and info_gen1["comm_ranks"] == [2, 2] and info_gen1["concat_ranks"] == [2, 2]
    w_row0 = ops_gen1["e_inv"][0]
    prod_w0 = w_row0[0] * w_row0[1] * w_row0[2]
    assert prod_w0 != ZERO
    det_rs_gen1 = compute_det_and_inverse(ops_gen1["r_stack"])[0]
    assert det_rs_gen1 == ops_gen1["det_e"] * ops_gen1["det_e"] * prod_w0

    # Group 5: Working non-hardcoded negative controls (valid pass -> mutated reject)
    nc_results = []

    # NC1: Reversed slice [Z'_i, Z'_k] used to recover R_{0, k} (fails BOTH intertwining and commutation!)
    ops_b1 = build_operators_from_table(y_walsh_b1, 3, 2)
    r0_good = extract_r0_from_commutator_slice(ops_b1["z_list"], 3, 2, reversed_order=False)
    r0_rev = extract_r0_from_commutator_slice(ops_b1["z_list"], 3, 2, reversed_order=True)
    a_good_b1 = assemble_a_from_z_and_r0(ops_b1["z_list"], r0_good, 3, 2)
    a_rev_b1 = assemble_a_from_z_and_r0(ops_b1["z_list"], r0_rev, 3, 2)
    ok_nc1_valid, _ = check_degree1_block_and_commutator_identities(y_walsh_b1, ops_b1, 3, 2, a_candidate=a_good_b1)
    ok_nc1_mut, reason_nc1 = check_degree1_block_and_commutator_identities(y_walsh_b1, ops_b1, 3, 2, a_candidate=a_rev_b1)
    comm_rev_01 = subtract_matrices(
        multiply_matrices(a_rev_b1[0], a_rev_b1[1]),
        multiply_matrices(a_rev_b1[1], a_rev_b1[0]),
    )
    assert ok_nc1_valid and (not ok_nc1_mut) and reason_nc1 == "intertwining_failed"
    assert any(val != ZERO for row in comm_rev_01 for val in row)
    nc_results.append(("NC1_reversed_slice", reason_nc1 + "+nonzero_A_commutator"))

    # NC2a & NC2b: Changed single Walsh sign (tail 0 and tail 2)
    y_flip_b1 = copy_matrix(y_walsh_b1)
    y_flip_b1[0][3] = -y_flip_b1[0][3]
    ok_nc2a_mut, reason_nc2a = check_walsh_trace_form_theorem(y_flip_b1, rows_b, cols_b, 3, 3, 2, words_b)
    assert ok_b1 and (not ok_nc2a_mut) and reason_nc2a == "nonzero_xor_negative_index_out_of_tail_band"
    nc_results.append(("NC2a_changed_walsh_sign_tail0", reason_nc2a))

    y_flip_a = copy_matrix(y_walsh_a)
    y_flip_a[0][2] = -y_flip_a[0][2]
    ok_nc2b_mut, reason_nc2b = check_walsh_trace_form_theorem(y_flip_a, rows_a, cols_a, 3, 2, 2, words_a)
    assert ok_a and (not ok_nc2b_mut) and reason_nc2b in (
        "nonzero_xor_negative_index_out_of_tail_band",
        "sigma_not_equal_to_restricted_walsh_gram",
    )
    nc_results.append(("NC2b_changed_walsh_sign_tail2", reason_nc2b))

    # NC3: Positive control Y_pos_b1 submitted as strict Walsh panel (B5)
    ok_nc3_mut, reason_nc3 = check_walsh_trace_form_theorem(y_pos_b1, rows_b, cols_b, 3, 3, 2, words_b)
    assert ok_b1 and (not ok_nc3_mut) and reason_nc3 == "nonzero_xor_negative_index_out_of_tail_band"
    nc_results.append(("NC3_positive_control_as_walsh", reason_nc3))

    # NC4: Raw magnitude trace tr(D_p)/b treated as Walsh Gram entry (B5, B10)
    def check_gram_match(mat_candidate, mat_walsh_gram):
        if mat_candidate != mat_walsh_gram:
            return (False, "raw_trace_magnitude_drift")
        return (True, "gram_exact")

    ok_nc4_valid, _ = check_gram_match(res_b1["sigma_mat"], make_identity_matrix(8))
    ok_nc4_mut, reason_nc4 = check_gram_match(res_b1["raw_trace_mat"], make_identity_matrix(8))
    assert ok_nc4_valid and (not ok_nc4_mut) and reason_nc4 == "raw_trace_magnitude_drift"
    nc_results.append(("NC4_raw_trace_as_walsh", reason_nc4))

    # NC5a: Singular group witness (repeated alpha_g -> singular Vandermonde)
    ok_nc5_valid, _ = check_cube_root_witness(2, 2)
    ok_nc5a_mut, reason_nc5a = check_cube_root_witness(2, 2, alphas=[Q1, Q1])
    assert ok_nc5_valid and (not ok_nc5a_mut) and reason_nc5a == "singular_evaluation_E"
    nc_results.append(("NC5a_repeated_group_cube", reason_nc5a))

    # NC5b: Singular group witness (only one cube root xi_s = 1 in each group)
    ok_nc5b_mut, reason_nc5b = check_cube_root_witness(2, 2, xi_list=[Q1, Q1, Q1])
    assert ok_nc5_valid and (not ok_nc5b_mut) and reason_nc5b == "singular_evaluation_E"
    nc_results.append(("NC5b_single_cube_root", reason_nc5b))

    # NC6: Zero weight w_2 = 0 causing det(R_stack) = 0 and rank drop at B_0 = 1
    def check_generic_rank_2b0(y_tbl, n1_v, b0_v):
        op_loc = build_operators_from_table(y_tbl, n1_v, b0_v)
        ok_loc, inf_loc = check_degree1_block_and_commutator_identities(y_tbl, op_loc, n1_v, b0_v)
        if not ok_loc:
            return (False, inf_loc)
        if compute_det_and_inverse(op_loc["r_stack"])[0] == ZERO:
            return (False, "r_stack_singular_rank_drop")
        if any(rk != 2 * b0_v for rk in inf_loc["comm_ranks"]):
            return (False, "comm_rank_below_2b0")
        return (True, "generic_rank_attained")

    ok_nc6_valid, _ = check_generic_rank_2b0(y_b0_1_gen, 2, 1)
    ok_nc6_mut, reason_nc6 = check_generic_rank_2b0(y_b0_1_deg, 2, 1)
    assert ok_nc6_valid and (not ok_nc6_mut) and reason_nc6 == "r_stack_singular_rank_drop"
    nc_results.append(("NC6_zero_weight_singular_Rstack", reason_nc6))

    # NC7a & NC7b: Duplicated column slots and dropped output height (W19-03 Sec 10, B9, B12)
    valid_slots = [[[0, 1], [2, 3]], [[4, 5], [6, 7]]]
    dup_slots = [[[0, 1], [1, 3]], [[4, 5], [6, 7]]]
    ok_nc7_valid, _ = check_disjoint_slot_reading(4, 8, 2, valid_slots, a_height=1, claimed_area_rows=1)
    ok_nc7a_mut, reason_nc7a = check_disjoint_slot_reading(4, 8, 2, dup_slots, a_height=1, claimed_area_rows=1)
    ok_nc7b_mut, reason_nc7b = check_disjoint_slot_reading(4, 8, 2, [[[0, 1]], [[2, 3]]], a_height=1, claimed_area_rows=4)
    assert ok_nc7_valid and (not ok_nc7a_mut) and reason_nc7a == "duplicated_column_slot"
    assert (not ok_nc7b_mut) and reason_nc7b == "output_height_first_inequality_failed"
    nc_results.append(("NC7a_duplicated_slots", reason_nc7a))
    nc_results.append(("NC7b_dropped_output_height", reason_nc7b))

    # NC8: Free sign / inertia map tested for linearity against linear trace map
    g_b1 = compute_basis_operator_powers(ops_b1["a_list"], 3, 2)
    h_emp_b1 = compute_trace_form_matrix(g_b1, make_identity_matrix(8))
    h_w0 = compute_trace_form_matrix(g_b1, compute_word_operator(ops_b1["a_list"], (0,), 8))
    sig_fn = lambda mat: Fraction(compute_rational_congruence_inertia(mat)["sig"])
    ok_nc8_valid, _ = check_linear_operator_map(compute_trace, h_emp_b1, h_w0, TWO)
    ok_nc8_mut, reason_nc8 = check_linear_operator_map(sig_fn, h_emp_b1, h_w0, TWO)
    assert ok_nc8_valid and (not ok_nc8_mut) and reason_nc8 == "homogeneity_failed"
    # Verify exact additivity defect (sig(H_empty) + sig(H_{(0)})) - sig(H_empty + H_{(0)}) == p - s + t
    p_cnt = sum(1 for val in y_walsh_b1[0] if val > ZERO)
    s_cnt = sum(1 for val in y_walsh_b1[0] if Fraction(-1) < val < ZERO)
    t_cnt = sum(1 for val in y_walsh_b1[0] if val < Fraction(-1))
    assert p_cnt - s_cnt + t_cnt != 0
    assert (sig_fn(h_emp_b1) + sig_fn(h_w0) - sig_fn(add_matrices(h_emp_b1, h_w0))) == Fraction(p_cnt - s_cnt + t_cnt)
    ok_nc8b_valid, _ = check_linear_operator_map(compute_trace, h_emp_b1, h_w0, ONE)
    ok_nc8b_mut, reason_nc8b = check_linear_operator_map(sig_fn, h_emp_b1, h_w0, ONE)
    assert ok_nc8b_valid and (not ok_nc8b_mut) and reason_nc8b == "additivity_failed"
    # Unconditional additivity failure on (H_empty, H_empty): sig(2 H_empty) = b != 2 b
    ok_nc8c_valid, _ = check_linear_operator_map(compute_trace, h_emp_b1, h_emp_b1, ONE)
    ok_nc8c_mut, reason_nc8c = check_linear_operator_map(sig_fn, h_emp_b1, h_emp_b1, ONE)
    assert ok_nc8c_valid and (not ok_nc8c_mut) and reason_nc8c == "additivity_failed"
    # Exact boundary verification: when s = p + t (p = 1, s = 2, z = 0, t = 1), p - s + t = 0 so additivity happens to hold
    diag_bal = [
        [TWO, ZERO, ZERO, ZERO],
        [ZERO, Fraction(-1, 2), ZERO, ZERO],
        [ZERO, ZERO, Fraction(-1, 2), ZERO],
        [ZERO, ZERO, ZERO, Fraction(-2)],
    ]
    id_4 = make_identity_matrix(4)
    assert sig_fn(id_4) + sig_fn(diag_bal) == sig_fn(add_matrices(id_4, diag_bal)) == TWO
    nc_results.append(("NC8a_free_inertia_homogeneity", reason_nc8))
    nc_results.append(("NC8b_free_inertia_additivity_balanced", reason_nc8b))
    nc_results.append(("NC8c_free_inertia_additivity_unconditional", reason_nc8c))

    # NC9: Rational readout equaling two distinct signatures along real line Y_walsh_b1 -> Y_pos_b1
    pts_c1 = [Fraction(k, 100) for k in range(1, 8)]
    pts_c2 = [Fraction(92 + k, 100) for k in range(1, 8)]
    # Verify actual sign chamber membership and det(E) != 0 and constant sig(H_{(0)}) along the line
    for t_val in pts_c1:
        y_t = [
            [(ONE - t_val) * y_walsh_b1[r][c] + t_val * y_pos_b1[r][c] for c in range(8)]
            for r in range(3)
        ]
        for r in range(3):
            for c in range(8):
                assert y_t[r][c] * y_walsh_b1[r][c] > ZERO
        op_t = build_operators_from_table(y_t, 3, 2)
        assert op_t["invertible"]
        in_t = compute_rational_congruence_inertia(compute_expected_congruence_form(op_t["e_mat"], y_t, (0,)))
        assert in_t["sig"] == 0
    for t_val in pts_c2:
        y_t = [
            [(ONE - t_val) * y_walsh_b1[r][c] + t_val * y_pos_b1[r][c] for c in range(8)]
            for r in range(3)
        ]
        for r in range(3):
            for c in range(8):
                assert y_t[r][c] > ZERO
        op_t = build_operators_from_table(y_t, 3, 2)
        assert op_t["invertible"]
        in_t = compute_rational_congruence_inertia(compute_expected_congruence_form(op_t["e_mat"], y_t, (0,)))
        assert in_t["sig"] == 8
    ok_nc9_valid, _ = check_rational_readout_two_chambers(3, 3, Fraction(8), Fraction(8), pts_c1, pts_c2)
    ok_nc9_mut, reason_nc9 = check_rational_readout_two_chambers(3, 3, ZERO, Fraction(8), pts_c1, pts_c2)
    assert ok_nc9_valid and (not ok_nc9_mut) and reason_nc9 == "only_trivial_zero_solution"
    nc_results.append(("NC9_rational_readout_two_chambers", reason_nc9))

    # NC10: Unrelated conjugator E_0 != E on one operator (B12)
    e_alt = copy_matrix(ops_b1["e_mat"])
    e_alt[0][0] = e_alt[0][0] + ONE
    det_alt, e_alt_inv = compute_det_and_inverse(e_alt)
    assert det_alt != ZERO
    diag_e_alt = [[y_walsh_b1[0][r] * e_alt[r][c] for c in range(8)] for r in range(8)]
    a0_alt = multiply_matrices(e_alt_inv, diag_e_alt)
    a_mixed = [a0_alt, ops_b1["a_list"][1], ops_b1["a_list"][2]]
    ok_nc10_mut, reason_nc10 = check_degree1_block_and_commutator_identities(
        y_walsh_b1, ops_b1, 3, 2, a_candidate=a_mixed
    )
    assert ok_nc1_valid and (not ok_nc10_mut) and reason_nc10 == "intertwining_failed"
    nc_results.append(("NC10_independent_E_conjugation", reason_nc10))

    # NC11: Commutator price-transfer margin deficit across vertical splits (B3, B4)
    for split_num in (0, 1, 2, 3, 4):
        s1_v = Fraction(split_num, 4)
        s2_v = ONE - s1_v
        ok_sp, reason_sp = check_commutator_transfer_claim(s1_v, s2_v, s2_lo, ZERO)
        assert (not ok_sp) and reason_sp == "strictly_negative_commutator_transfer_margin"
    ok_nc11_valid, _ = check_commutator_transfer_claim(Fraction(1, 2), Fraction(1, 2), s2_lo, Fraction(-3, 10))
    ok_nc11_mut, reason_nc11 = check_commutator_transfer_claim(Fraction(1, 2), Fraction(1, 2), s2_lo, Fraction(1, 100))
    assert ok_nc11_valid and (not ok_nc11_mut) and reason_nc11 == "strictly_negative_commutator_transfer_margin"
    nc_results.append(("NC11_commutator_transfer_deficit", reason_nc11))

    # NC12: B1 quantifier swap (no common child across two systems)
    ok_nc12_valid, _ = check_b1_common_child([[10, 11], [11, 12]])
    ok_nc12_mut, reason_nc12 = check_b1_common_child([[10, 11], [12, 13]])
    assert ok_nc12_valid and (not ok_nc12_mut) and reason_nc12 == "no_common_system_independent_child"
    nc_results.append(("NC12_B1_quantifier_swap", reason_nc12))

    # NC13: B8 T_eta Fourier dominance shortcut
    ok_nc13_valid, _ = check_t_eta_support_b8(ZERO)
    ok_nc13_mut, reason_nc13 = check_t_eta_support_b8(Fraction(1, 2))
    assert ok_nc13_valid and (not ok_nc13_mut) and reason_nc13 == "support_expanded_beyond_common_label"
    nc_results.append(("NC13_B8_fourier_dominance_shortcut", reason_nc13))

    # NC14: B10 rank-one positive magnitude multiplier on H_3
    u_g = [Fraction(i + 1) for i in range(8)]
    v_g = [Fraction(i + 2) for i in range(8)]
    ok_nc14_valid, _ = check_b10_multiplicative_gauge_rank(3, u_g, v_g, 8)
    ok_nc14_mut, reason_nc14 = check_b10_multiplicative_gauge_rank(3, u_g, v_g, 1)
    assert ok_nc14_valid and (not ok_nc14_mut) and reason_nc14 == "multiplicative_gauge_preserves_full_rank"
    nc_results.append(("NC14_B10_rank_one_gauge", reason_nc14))

    # NC15: B2 forbidden tier leakage in dependency DAG
    pure_dag = {
        "W19-03_Thm5.1": "Tier(a)/(b)",
        "W19-03_Thm6.1": "Tier(a)/(b)",
        "W19-03_Cor6.2": "Tier(a)/(b)",
        "W19-03_Thm9.2": "Tier(a)/(b)",
        "W20-03_Thm3.2": "Tier(a)",
        "W20-03_Thm5.2": "Tier(a)",
        "W20-03_Thm6.1": "Tier(a)",
    }
    leaked_dag = dict(pure_dag)
    leaked_dag["Forbidden_Stability"] = "Tier(c2)"
    ok_nc15_valid, _ = check_b2_dependency_tiers(pure_dag)
    ok_nc15_mut, reason_nc15 = check_b2_dependency_tiers(leaked_dag)
    assert ok_nc15_valid and (not ok_nc15_mut) and reason_nc15 == "forbidden_tier_Forbidden_Stability_Tier(c2)"
    nc_results.append(("NC15_B2_tier_leakage", reason_nc15))

    # Deterministic pure-ASCII exact summary output (clean rational bounds, no huge expansions)
    print("PHASE16_W20_LANE03_VERIFICATION: ALL_CHECKS_PASSED")
    print("CONSTANTS: lambda in (%s, %s); theta in (8835/100000, 8836/100000); decay_gt_1_7=True" % (
        const_info["lam_lo"], const_info["lam_hi"]
    ))
    print("DEFICITS: 1-1/sqrt(2) > 2928/10000; 2-sqrt(2) > 5857/10000; stack2_coeff > 3878/10000; lam-stack2 < 2357/10000; horiz_trace_lt_4=True; r_checks=%d; m_tail_nonzero=2..200; deg1_B0_ge_1=7..200" % (
        const_info["r_count"],
    ))
    print("HYPERBOLIC_2X2_PIVOTS: 3x3=(%d,%d,%d,piv2=%d); 4x4=(%d,%d,%d,piv2=%d); H2_zero_diag=(%d,%d,%d,piv2=%d)" % (
        in_hyp3["n_pos"], in_hyp3["n_neg"], in_hyp3["n_zero"], in_hyp3["piv_2x2"],
        in_hyp4["n_pos"], in_hyp4["n_neg"], in_hyp4["n_zero"], in_hyp4["piv_2x2"],
        in_h2_0["n_pos"], in_h2_0["n_neg"], in_h2_0["n_zero"], in_h2_0["piv_2x2"],
    ))
    print("FIXTURE_A_TAIL2: m=3 n1=2 B0=2 b=6 tail=2 words=%d sigma_rank=%d max_neg_dev=%d max_off=%s comm=%s concat=%s fourier=%s" % (
        res_a["checked_words"], res_a["sigma_rank"], res_a["max_neg_dev"], res_a["max_off_diag"],
        res_a["comm_ranks"], res_a["concat_ranks"], fourier_a
    ))
    print("FIXTURE_B_TAIL0: m=3 n1=3 B0=2 b=8 tail=0 words=%d sigma_rank=%d max_neg_dev=%d max_off=%s comm=%s concat=%s fourier=%s mag_inv=True" % (
        res_b1["checked_words"], res_b1["sigma_rank"], res_b1["max_neg_dev"], res_b1["max_off_diag"],
        res_b1["comm_ranks"], res_b1["concat_ranks"], fourier_b
    ))
    print("FIXTURE_C_TAIL1: m=4 n1=4 B0=3 b=15 tail=1 words=%d sigma_rank=%d max_neg_dev=%d max_off=%s comm_len=%d concat=%s" % (
        res_c["checked_words"], res_c["sigma_rank"], res_c["max_neg_dev"], res_c["max_off_diag"],
        len(res_c["comm_ranks"]), res_c["concat_ranks"]
    ))
    print("RECIPROCAL_POS_L3: n1=2 B0=2 b=6 comm=%s concat=%s all_H_pd=True" % (
        info_recip["comm_ranks"], info_recip["concat_ranks"]
    ))
    print("CUBE_ROOT_QOMEGA: verified_pairs=%s all_det_E_nonzero=True all_det_Rstack_nonzero=True all_ranks_exact=True" % (
        cube_pairs,
    ))
    print("GENERIC_VS_UNIVERSAL_B0_1: deg_detE=%s deg_comm=%s gen_comm=%s exact_det_formula=True" % (
        ops_deg["det_e"], info_deg["comm_ranks"], info_gen1["comm_ranks"]
    ))
    print("NEGATIVE_CONTROLS: total=%d all_rejected=True" % len(nc_results))
    for nc_name, nc_reason in nc_results:
        print("  NC_PASS_REJECT %s -> %s" % (nc_name, nc_reason))


if __name__ == "__main__":
    run_all_verifications()
