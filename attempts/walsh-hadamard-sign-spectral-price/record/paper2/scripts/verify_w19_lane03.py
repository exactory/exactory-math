"""Exact rational and integer verifier for Phase 16 Wave 19 Lane 03.

Standard library only. Compatible with Python 3.9.6 and Python 3.12.8.
Zero floating-point arithmetic, zero int true division, zero int.bit_count().
"""

from fractions import Fraction
import itertools
import math


def assert_exact_scalar(value):
    if not isinstance(value, (int, Fraction)) or isinstance(value, bool):
        raise TypeError("Non-exact scalar encountered: " + repr(type(value)))


def compute_parity_sign(exponent):
    """Return (-1)**exponent as an exact int for any signed integer exponent."""
    assert_exact_scalar(exponent)
    if (exponent & 1) == 0:
        return 1
    return -1


def compute_walsh_entry(x_bits, y_bits):
    """Return (-1)^{x . y} using Python 3.9/3.12 safe popcount."""
    dot_parity = bin(x_bits & y_bits).count("1") & 1
    return 1 if dot_parity == 0 else -1


def compute_binom(n_val, k_val):
    if k_val < 0 or k_val > n_val:
        return 0
    k_eff = k_val if k_val <= n_val - k_val else n_val - k_val
    num = 1
    den = 1
    for step in range(1, k_eff + 1):
        num *= n_val - k_eff + step
        den *= step
    return num // den


def compute_sqrt_interval(rat_val, scale_digits):
    """Return exact rational (lo, hi) with lo <= sqrt(rat_val) <= hi."""
    assert isinstance(rat_val, Fraction) and rat_val >= 0
    scale = 10 ** scale_digits
    # sqrt(p/q) = sqrt(p * q * scale^2) / (q * scale)
    scaled_num = rat_val.numerator * rat_val.denominator * (scale * scale)
    root_floor = math.isqrt(scaled_num)
    den = rat_val.denominator * scale
    lo = Fraction(root_floor, den)
    if root_floor * root_floor == scaled_num:
        hi = lo
    else:
        hi = Fraction(root_floor + 1, den)
    assert lo * lo <= rat_val <= hi * hi
    return lo, hi


def evaluate_cubic_f(x_val):
    """Evaluate f(x) = 8 x^3 + 4 x^2 - 4 x - 1 exactly."""
    assert_exact_scalar(x_val)
    return 8 * (x_val ** 3) + 4 * (x_val ** 2) - 4 * x_val - 1


def compute_B_interval(y_lo, y_hi, scale_digits):
    """Bracket B(y) = (1 + sqrt(1+y^2) + sqrt(1+(1-y)^2)) / 2 on [y_lo, y_hi]."""
    assert Fraction(0) <= y_lo <= y_hi <= Fraction(1)
    s1_lo, _ = compute_sqrt_interval(Fraction(1) + y_lo * y_lo, scale_digits)
    _, s1_hi = compute_sqrt_interval(Fraction(1) + y_hi * y_hi, scale_digits)
    u_lo = Fraction(1) - y_hi
    u_hi = Fraction(1) - y_lo
    s2_lo, _ = compute_sqrt_interval(Fraction(1) + u_lo * u_lo, scale_digits)
    _, s2_hi = compute_sqrt_interval(Fraction(1) + u_hi * u_hi, scale_digits)
    b_lo = Fraction(1, 2) * (Fraction(1) + s1_lo + s2_lo)
    b_hi = Fraction(1, 2) * (Fraction(1) + s1_hi + s2_hi)
    return b_lo, b_hi


def compute_theta_interval(lam_lo, lam_hi, scale_digits):
    """Bracket theta = -B'(1-lambda) = (1/2)(g(lambda) - g(1-lambda)), g(u)=u/sqrt(1+u^2)."""
    # g(u) is strictly increasing on [0, 1] since g'(u) = (1+u^2)^(-3/2) > 0.
    r_lam_lo, _ = compute_sqrt_interval(Fraction(1) + lam_lo * lam_lo, scale_digits)
    _, r_lam_hi = compute_sqrt_interval(Fraction(1) + lam_hi * lam_hi, scale_digits)
    g_lam_lo = lam_lo / r_lam_hi
    g_lam_hi = lam_hi / r_lam_lo

    p_lo = Fraction(1) - lam_hi
    p_hi = Fraction(1) - lam_lo
    r_p_lo, _ = compute_sqrt_interval(Fraction(1) + p_lo * p_lo, scale_digits)
    _, r_p_hi = compute_sqrt_interval(Fraction(1) + p_hi * p_hi, scale_digits)
    g_p_lo = p_lo / r_p_hi
    g_p_hi = p_hi / r_p_lo

    th_lo = Fraction(1, 2) * (g_lam_lo - g_p_hi)
    th_hi = Fraction(1, 2) * (g_lam_hi - g_p_lo)
    return th_lo, th_hi


def compute_floor_log2(positive_int):
    assert isinstance(positive_int, int) and positive_int >= 1
    return positive_int.bit_length() - 1


def compute_ceil_log2(positive_int):
    assert isinstance(positive_int, int) and positive_int >= 1
    if positive_int == 1:
        return 0
    return (positive_int - 1).bit_length()


def compute_mat_mul(mat_a, mat_b):
    rows = len(mat_a)
    inner = len(mat_b)
    cols = len(mat_b[0])
    out = []
    for i in range(rows):
        row = []
        for j in range(cols):
            acc = Fraction(0)
            for k in range(inner):
                acc += mat_a[i][k] * mat_b[k][j]
            row.append(acc)
        out.append(row)
    return out


def compute_mat_sub(mat_a, mat_b):
    return [
        [mat_a[i][j] - mat_b[i][j] for j in range(len(mat_a[0]))]
        for i in range(len(mat_a))
    ]


def compute_mat_transpose(mat_a):
    rows = len(mat_a)
    cols = len(mat_a[0])
    return [[mat_a[i][j] for i in range(rows)] for j in range(cols)]


def compute_rref_and_rank(matrix):
    """Exact rational Gaussian elimination returning (rank, pivot_cols, rref_matrix)."""
    mat = [[Fraction(x) for x in row] for row in matrix]
    rows = len(mat)
    cols = len(mat[0]) if rows > 0 else 0
    pivots = []
    cur_row = 0
    for col in range(cols):
        if cur_row >= rows:
            break
        piv = None
        for r in range(cur_row, rows):
            if mat[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        if piv != cur_row:
            mat[cur_row], mat[piv] = mat[piv], mat[cur_row]
        scale = mat[cur_row][col]
        for j in range(col, cols):
            mat[cur_row][j] = mat[cur_row][j] / scale
        for r in range(rows):
            if r != cur_row and mat[r][col] != 0:
                factor = mat[r][col]
                for j in range(col, cols):
                    mat[r][j] -= factor * mat[cur_row][j]
        pivots.append(col)
        cur_row += 1
    return len(pivots), pivots, mat


def compute_det_exact(square_mat):
    """Exact rational determinant via Gaussian elimination."""
    n = len(square_mat)
    mat = [[Fraction(x) for x in row] for row in square_mat]
    det = Fraction(1)
    for col in range(n):
        piv = None
        for r in range(col, n):
            if mat[r][col] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != col:
            mat[col], mat[piv] = mat[piv], mat[col]
            det = -det
        piv_val = mat[col][col]
        det *= piv_val
        for r in range(col + 1, n):
            if mat[r][col] != 0:
                factor = mat[r][col] / piv_val
                for j in range(col, n):
                    mat[r][j] -= factor * mat[col][j]
    assert_exact_scalar(det)
    return det


def compute_mat_inverse(square_mat):
    """Exact rational matrix inverse; raises ValueError if singular."""
    n = len(square_mat)
    aug = [
        [Fraction(square_mat[i][j]) for j in range(n)]
        + [Fraction(1) if i == j else Fraction(0) for j in range(n)]
        for i in range(n)
    ]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if aug[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("Matrix is singular")
        if piv != col:
            aug[col], aug[piv] = aug[piv], aug[col]
        scale = aug[col][col]
        for j in range(2 * n):
            aug[col][j] = aug[col][j] / scale
        for r in range(n):
            if r != col and aug[r][col] != 0:
                factor = aug[r][col]
                for j in range(2 * n):
                    aug[r][j] -= factor * aug[col][j]
    inv = [row[n:] for row in aug]
    return inv


def solve_full_col_rank_system(mat_a, vec_b):
    """Solve mat_a * x = vec_b exactly when mat_a has full column rank."""
    rows = len(mat_a)
    cols = len(mat_a[0])
    aug = [[Fraction(mat_a[r][c]) for c in range(cols)] + [Fraction(vec_b[r])] for r in range(rows)]
    rank, pivots, rref = compute_rref_and_rank(aug)
    if pivots != list(range(cols)):
        raise ValueError("System does not have unique solution")
    for r in range(cols, rows):
        if rref[r][cols] != 0:
            raise ValueError("Inconsistent linear system")
    return [rref[c][cols] for c in range(cols)]


def generate_monomials_homog(num_vars, degree, cap=None):
    """Return sorted list of exponent tuples of length num_vars and sum == degree."""
    result = []

    def build_rec(idx, rem, prefix):
        if idx == num_vars - 1:
            if cap is None or rem <= cap:
                result.append(prefix + (rem,))
            return
        upper = rem if cap is None or cap > rem else cap
        for val in range(upper + 1):
            build_rec(idx + 1, rem - val, prefix + (val,))

    build_rec(0, degree, ())
    return result


def evaluate_monomial(point_vec, exponent_tuple):
    acc = Fraction(1)
    for coord, exp in zip(point_vec, exponent_tuple):
        if exp > 0:
            acc *= coord ** exp
    return acc


def build_eval_matrix(points_as_rows, monomials):
    """Return matrix E with E[c][m_idx] = monomial_m(point_c)."""
    return [
        [evaluate_monomial(pt, mon) for mon in monomials]
        for pt in points_as_rows
    ]


def evaluate_poly_on_point(poly_terms, point_vec):
    """Evaluate list of (coeff, exponent_tuple) at point_vec."""
    acc = Fraction(0)
    for coeff, exp_t in poly_terms:
        acc += coeff * evaluate_monomial(point_vec, exp_t)
    return acc


def evaluate_poly_on_matrices(poly_terms, matrices):
    """Evaluate polynomial p(A_0, ..., A_{n-1}) on commuting square matrices."""
    dim = len(matrices[0])
    ident = [[Fraction(1) if i == j else Fraction(0) for j in range(dim)] for i in range(dim)]
    total = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
    for coeff, exp_t in poly_terms:
        term = ident
        for var_idx, exp in enumerate(exp_t):
            for _ in range(exp):
                term = compute_mat_mul(term, matrices[var_idx])
        for i in range(dim):
            for j in range(dim):
                total[i][j] += coeff * term[i][j]
    return total


# ---------------------------------------------------------------------------
# 1. Geometry, rational isolation of lambda = cos(2 pi / 7), and schedule audit
# ---------------------------------------------------------------------------
def verify_geometry_and_constants():
    # Isolation in (3/5, 2/3)
    f_three_fifths = evaluate_cubic_f(Fraction(3, 5))
    f_two_thirds = evaluate_cubic_f(Fraction(2, 3))
    assert f_three_fifths == Fraction(-29, 125) and f_three_fifths < 0
    assert f_two_thirds == Fraction(13, 27) and f_two_thirds > 0
    # Derivative check at x = 1/2: f'(x) = 4 (6 x^2 + 2 x - 1) >= 6 > 0 on [1/2, inf)
    assert 4 * (6 * Fraction(1, 4) + 2 * Fraction(1, 2) - 1) == Fraction(6)
    # On (0, 1/2], 8 x^2 + 4 x - 4 <= 0 so f(x) = x(8x^2+4x-4) - 1 <= -1
    assert 8 * Fraction(1, 4) + 4 * Fraction(1, 2) - 4 == Fraction(0)

    # Sharp 16-digit isolation of lambda
    lam_lo = Fraction(6234898018587335, 10 ** 16)
    lam_hi = Fraction(6234898018587336, 10 ** 16)
    assert evaluate_cubic_f(lam_lo) < 0 < evaluate_cubic_f(lam_hi)

    # Exact algebraic radical identity (x^2 + 3x - 1)^2 - (1 + x^2)(1 + (1-x)^2) = f(x)
    for num in range(-4, 6):
        xv = Fraction(num, 3)
        lhs = (xv * xv + 3 * xv - 1) ** 2 - (1 + xv * xv) * (1 + (1 - xv) ** 2)
        assert lhs == evaluate_cubic_f(xv)
    assert lam_lo * lam_lo + 3 * lam_lo - 1 > 0

    # c_gold < lambda < 5/8
    assert (2 * lam_lo + 1) ** 2 > 5
    assert lam_hi < Fraction(5, 8)

    # B(p) and theta = -B'(p) on scale 10^24
    p_lo = Fraction(1) - lam_hi
    p_hi = Fraction(1) - lam_lo
    b_lo, b_hi = compute_B_interval(p_lo, p_hi, 24)
    assert b_lo < Fraction(1) + lam_hi and Fraction(1) + lam_lo < b_hi
    assert (b_hi - b_lo) < Fraction(1, 10 ** 15)

    th_lo, th_hi = compute_theta_interval(lam_lo, lam_hi, 24)
    assert Fraction(8835, 100000) < th_lo < th_hi < Fraction(8836, 100000)
    assert Fraction(1, 16) < th_lo and th_hi < Fraction(1, 10)
    assert Fraction(1) / (Fraction(1) - th_hi) < Fraction(10, 9)
    assert 16 * th_lo > Fraction(1)

    # B''(y) in (0, (1 + (5/4)^{-3/2}) / 2) subset (0, 1) on grid of 21 points
    # Also confirm B''(0) < B''(p) < B''(1/2) (so (1 + 2^{-3/2})/2 is minimum, not maximum)
    s5_lo, s5_hi = compute_sqrt_interval(Fraction(5), 24)
    # (5/4)^{-3/2} = 8 / (5 sqrt(5))
    mid_max_hi = Fraction(8) / (Fraction(5) * s5_lo)
    b2_analytic_upper = Fraction(1, 2) * (Fraction(1) + mid_max_hi)
    assert b2_analytic_upper < Fraction(1)
    b2_vals = []
    for step in range(21):
        yv = Fraction(step, 20)
        s1_lo, s1_hi = compute_sqrt_interval(Fraction(1) + yv * yv, 16)
        s2_lo, s2_hi = compute_sqrt_interval(Fraction(1) + (Fraction(1) - yv) ** 2, 16)
        b2_lo = Fraction(1, 2) * (Fraction(1) / (s1_hi ** 3) + Fraction(1) / (s2_hi ** 3))
        b2_hi = Fraction(1, 2) * (Fraction(1) / (s1_lo ** 3) + Fraction(1) / (s2_lo ** 3))
        assert Fraction(0) < b2_lo <= b2_hi <= b2_analytic_upper < Fraction(1)
        b2_vals.append((b2_lo, b2_hi))
    # B''(0) < B''(1/2) strictly
    assert b2_vals[0][1] < b2_vals[10][0]
    # Also check B''(0) < B''(p) < B''(1/2)
    rp_lo, rp_hi = compute_sqrt_interval(Fraction(1) + p_lo * p_lo, 16)
    rl_lo, rl_hi = compute_sqrt_interval(Fraction(1) + lam_lo * lam_lo, 16)
    rp_hi2 = compute_sqrt_interval(Fraction(1) + p_hi * p_hi, 16)[1]
    rl_hi2 = compute_sqrt_interval(Fraction(1) + lam_hi * lam_hi, 16)[1]
    b2_p_lo = Fraction(1, 2) * (Fraction(1) / (rp_hi2 ** 3) + Fraction(1) / (rl_hi2 ** 3))
    b2_p_hi = Fraction(1, 2) * (Fraction(1) / (rp_lo ** 3) + Fraction(1) / (rl_lo ** 3))
    assert b2_vals[0][1] < b2_p_lo <= b2_p_hi < b2_vals[10][0]

    # Exact constant loss 57 in (U) and 51 in disjoint-batch corollary
    # Check (10/9)^4 < 2 and (10/9)^16 < 8 => 4 log_2(10/9) < 3/4
    ratio_10_9 = Fraction(10, 9)
    assert ratio_10_9 ** 4 < Fraction(2)
    assert ratio_10_9 ** 16 < Fraction(8)
    assert Fraction(14) + 2 * p_hi < Fraction(15)
    assert Fraction(55) + lam_hi + Fraction(3, 4) < Fraction(57)
    # Disjoint-batch success factors: (31/32)^20 > 1/2 => log_2((31/32)^2) > -1/10
    assert (Fraction(31, 32) ** 20) > Fraction(1, 2)
    assert Fraction(14) + 2 * p_hi + Fraction(34) + Fraction(1, 10) + lam_hi + Fraction(3, 4) < Fraction(51)

    # Degree-1 error decay exponent: 1/2 - 1/(2 sqrt(2)) > 1/7  <=>  100 > 98
    assert 10 * 10 > 7 * 7 * 2

    # Signed parity branch check including negative exponents (never (-1)**neg)
    for exp_val in range(-5, 6):
        sign_val = compute_parity_sign(exp_val)
        assert isinstance(sign_val, int) and sign_val in (-1, 1)
        assert sign_val == (1 if exp_val % 2 == 0 else -1)

    # Window endpoints at w = 1048576 = 2^20 (exact rational sqrt bracketing pins integers)
    w_val = 1048576
    log2_w = 20
    r_u = w_val - 2 * log2_w  # 1048536
    assert r_u == 1048536
    sq_lo, sq_hi = compute_sqrt_interval(Fraction(r_u), 16)
    sm_val_lo = (Fraction(r_u) - 6 * sq_hi) / (Fraction(1) - th_lo)
    sm_val_hi = (Fraction(r_u) - 6 * sq_lo) / (Fraction(1) - th_hi)
    s_minus_lo = sm_val_lo.numerator // sm_val_lo.denominator
    s_minus_hi = sm_val_hi.numerator // sm_val_hi.denominator
    assert s_minus_lo == s_minus_hi == 1143421
    q_lo = (Fraction(r_u) + 6 * sq_lo) / (Fraction(1) - th_lo)
    q_hi = (Fraction(r_u) + 6 * sq_hi) / (Fraction(1) - th_hi)
    s_plus_lo = (q_lo.numerator + q_lo.denominator - 1) // q_lo.denominator
    s_plus_hi = (q_hi.numerator + q_hi.denominator - 1) // q_hi.denominator
    assert s_plus_lo == s_plus_hi == 1156901
    assert r_u + 1 < s_minus_lo <= s_plus_hi
    assert Fraction(s_plus_hi) < Fraction(10, 9) * r_u
    assert Fraction(s_plus_hi - s_minus_lo) <= 16 * sq_lo
    assert 16 * r_u - 15 * s_minus_lo < 0
    # Margin 25/81 < 1/2 for XOR union bound
    assert Fraction(25, 81) < Fraction(1, 2)
    # Degree-1 thin-panel schedule t_1 = 2 w > s_+
    t_1 = 2 * w_val
    assert s_plus_hi < t_1
    # Check ceil_log2 bounds on rectangular perturbation (13) at small a = 3, L = 2
    assert compute_ceil_log2(3) == 2 and compute_ceil_log2(6) == 3
    # At t_1 = 2 w, L_0 = 3, ceil_log2(3 * 2^{t_1}) = t_1 + 2; bound 4(t_1 + 1) sqrt(3)
    s3_lo, s3_hi = compute_sqrt_interval(Fraction(3), 16)
    pos_ctrl_u_hi = Fraction(1) + 4 * (t_1 + 1) * s3_hi
    assert pos_ctrl_u_hi < Fraction(16) * w_val + Fraction(20)

    # G_{m, L} schedule at w = 1048576: r_g = w - log2_w - 1 = 1048555
    r_g = w_val - log2_w - 1
    assert r_g == 1048555
    sqg_lo, sqg_hi = compute_sqrt_interval(Fraction(r_g), 16)
    smg_lo = (Fraction(r_g) - 6 * sqg_hi) / (Fraction(1) - th_lo)
    smg_hi = (Fraction(r_g) - 6 * sqg_lo) / (Fraction(1) - th_hi)
    s_minus_g_lo = smg_lo.numerator // smg_lo.denominator
    s_minus_g_hi = smg_hi.numerator // smg_hi.denominator
    assert s_minus_g_lo == s_minus_g_hi == 1143442
    spg_lo = (Fraction(r_g) + 6 * sqg_lo) / (Fraction(1) - th_lo)
    spg_hi = (Fraction(r_g) + 6 * sqg_hi) / (Fraction(1) - th_hi)
    s_plus_g_lo = (spg_lo.numerator + spg_lo.denominator - 1) // spg_lo.denominator
    s_plus_g_hi = (spg_hi.numerator + spg_hi.denominator - 1) // spg_hi.denominator
    assert s_plus_g_lo == s_plus_g_hi == 1156922
    # Verify (2^r_g + 1) * s_+ < m - 1 in terms of (10/9) w / (2 w) < 1
    assert Fraction(10, 9) * Fraction(1, 2) == Fraction(5, 9) < Fraction(1)

    # Saving bounds at s_-, s_+ using z = 1/sqrt(r_u)
    z_hi = Fraction(1) / sq_lo
    assert Fraction(6) - z_hi - Fraction(s_minus_hi, 2 * r_u) >= Fraction(4)
    assert Fraction(6) - Fraction(s_plus_hi, 2 * r_u) >= Fraction(4)

    return {
        "lam_interval_ok": True,
        "theta_interval_ok": True,
        "w_test": w_val,
        "r_u": r_u,
        "s_minus": s_minus_lo,
        "s_plus": s_plus_lo,
        "r_g": r_g,
        "s_minus_g": s_minus_g_lo,
        "s_plus_g": s_plus_g_lo,
        "loss_U": 57,
        "loss_disjoint": 51,
    }


# ---------------------------------------------------------------------------
# 2. Monomial compression (1), vector inputs, denominators, opposite orientations
# ---------------------------------------------------------------------------
def compress_set_in_coord(exp_set, coord_idx):
    fibers = {}
    for pt in exp_set:
        key = pt[:coord_idx] + pt[coord_idx + 1:]
        fibers[key] = fibers.get(key, 0) + 1
    out = set()
    for key, length in fibers.items():
        for val in range(length):
            out.add(key[:coord_idx] + (val,) + key[coord_idx:])
    return out


def compute_sumset(set_a, set_b):
    out = set()
    for pa in set_a:
        for pb in set_b:
            out.add(tuple(x + y for x, y in zip(pa, pb)))
    return out


def is_downset(exp_set):
    for pt in exp_set:
        for idx, val in enumerate(pt):
            if val > 0:
                lower = pt[:idx] + (val - 1,) + pt[idx + 1:]
                if lower not in exp_set:
                    return False
    return True


def check_compression_bound_predicate(dim_v, dim_w, dim_out, deg_r):
    """Predicate for (1): M * D <= Q * binom(floor(log_2 Q) + r, r)."""
    if dim_out < 1 or deg_r < 1:
        return False
    l_max = compute_floor_log2(dim_out)
    rhs = dim_out * compute_binom(l_max + deg_r, deg_r)
    return dim_w * dim_v <= rhs


def verify_monomial_compression_and_ceilings():
    box = [(i, j) for i in range(2) for j in range(3)]
    nonempty_subsets = []
    for mask in range(1, 1 << len(box)):
        subset = [box[k] for k in range(len(box)) if (mask >> k) & 1]
        nonempty_subsets.append(frozenset(subset))
    assert len(nonempty_subsets) == 63

    pairs_checked = 0
    deg1_input_bound_checked = 0
    for set_a in nonempty_subsets:
        for set_b in nonempty_subsets:
            max_deg_b = max(p[0] + p[1] for p in set_b)
            deg_r = max(1, max_deg_b)
            q_orig = len(compute_sumset(set_a, set_b))
            a1 = compress_set_in_coord(set_a, 0)
            b1 = compress_set_in_coord(set_b, 0)
            assert len(a1) == len(set_a) and len(b1) == len(set_b)
            assert len(compute_sumset(a1, b1)) <= q_orig
            a2 = compress_set_in_coord(a1, 1)
            b2 = compress_set_in_coord(b1, 1)
            assert len(a2) == len(set_a) and len(b2) == len(set_b)
            assert is_downset(a2) and is_downset(b2)
            assert max(p[0] + p[1] for p in b2) <= deg_r
            sum_final = compute_sumset(a2, b2)
            assert is_downset(sum_final)
            assert len(sum_final) <= q_orig
            assert check_compression_bound_predicate(len(set_a), len(set_b), q_orig, deg_r)
            # Sharp degree-1 input-dimension bound: M * D <= Q * (floor(log_2 D) + 1)
            if max_deg_b <= 1:
                assert len(set_b) * len(set_a) <= q_orig * (compute_floor_log2(len(set_a)) + 1)
                deg1_input_bound_checked += 1
            pairs_checked += 1
    assert pairs_checked == 3969
    assert deg1_input_bound_checked == 63 * 7  # 2^3 - 1 = 7 deg<=1 nonempty subsets of box

    # Vector-valued input space: 2 components, V has 3 vectors in comp 0 and 2 in comp 1
    # W = span(1, x, y) (deg <= 1, M = 3)
    comp0 = frozenset([(0, 0), (1, 0), (0, 1)])
    comp1 = frozenset([(0, 0), (1, 1)])
    w_set = frozenset([(0, 0), (1, 0), (0, 1)])
    q_vec = len(compute_sumset(comp0, w_set)) + len(compute_sumset(comp1, w_set))
    assert q_vec == 6 + 6
    assert check_compression_bound_predicate(len(comp0) + len(comp1), len(w_set), q_vec, 1)

    # Cleared common denominator check: V = {1/(x+5), x/(x+5)}, W = {1/(x+7), x/(x+7)}
    nodes = [Fraction(z) for z in range(1, 7)]
    cleared_eval = []
    for pt in nodes:
        row = []
        for a_deg in range(2):
            for b_deg in range(2):
                val = (pt ** a_deg) / (pt + 5) * (pt ** b_deg) / (pt + 7)
                row.append(val)
        cleared_eval.append(row)
    rank_cleared, _, _ = compute_rref_and_rank(cleared_eval)
    assert rank_cleared == 3  # spans 1, x, x^2 over common denom (x+5)(x+7)
    assert check_compression_bound_predicate(2, 2, rank_cleared, 1)

    # Factorial ceiling binom(r*m + r, r) <= (3*(m+1))^r
    binom_checks = 0
    for r_val in range(1, 7):
        for m_val in range(1, 21):
            lhs = compute_binom(r_val * m_val + r_val, r_val)
            rhs = (3 * (m_val + 1)) ** r_val
            assert lhs <= rhs
            binom_checks += 1
    assert binom_checks == 120

    # Opposite-orientation coupled reader (4) via genuine multi-site tensor contraction
    # Sites: shared left tag Delta_L(i, i', i_L, i_R), shared right tag Delta_R(j, j', j_L, j_R),
    # horizontal R-wire W_nu(nu_L, nu_R), left reader T_L(i_L, j_L, nu_L, u, s),
    # right reader T_R(i_R, j_R, nu_R, v, z). Contract all 6 internal indices independently.
    l_mats = {}
    r_mats = {}
    for i in range(2):
        for j in range(2):
            for nu in range(2):
                l_mats[(i, j, nu)] = [
                    [Fraction(1 + i + 2 * j + 3 * nu) if (u == nu and s == nu) else Fraction(u + s + i * nu) for s in range(2)]
                    for u in range(2)
                ]
                r_mats[(i, j, nu)] = [
                    [Fraction(2 + 3 * i + j + 5 * nu) if (v == nu and z == nu) else Fraction(v * z + j * nu) for z in range(2)]
                    for v in range(2)
                ]
    # Build sparse site tables for Delta_L, Delta_R, W_nu
    delta_l_nonzero = [(x, x, x, x) for x in range(2)]
    delta_r_nonzero = [(y, y, y, y) for y in range(2)]
    wire_nu_nonzero = [(nu, nu) for nu in range(2)]
    contracted_tensor = {}
    for (i, i_p, i_l, i_r) in delta_l_nonzero:
        for (j, j_p, j_l, j_r) in delta_r_nonzero:
            for (nu_l, nu_r) in wire_nu_nonzero:
                t_l = l_mats[(i_l, j_l, nu_l)]
                t_r = r_mats[(i_r, j_r, nu_r)]
                for u in range(2):
                    for s in range(2):
                        vl = t_l[u][s]
                        if vl == 0:
                            continue
                        for v in range(2):
                            for z in range(2):
                                vr = t_r[v][z]
                                if vr == 0:
                                    continue
                                key = (i, i_p, j, j_p, u, v, s, z)
                                contracted_tensor[key] = contracted_tensor.get(key, Fraction(0)) + vl * vr

    coupled_entries = 0
    for i in range(2):
        for i_p in range(2):
            for j in range(2):
                for j_p in range(2):
                    for u in range(2):
                        for v in range(2):
                            for s in range(2):
                                for z in range(2):
                                    if i == i_p and j == j_p:
                                        target = sum(
                                            (l_mats[(i, j, nu)][u][s] * r_mats[(i, j, nu)][v][z] for nu in range(2)),
                                            Fraction(0),
                                        )
                                    else:
                                        target = Fraction(0)
                                    actual = contracted_tensor.get((i, i_p, j, j_p, u, v, s, z), Fraction(0))
                                    assert target == actual
                                    coupled_entries += 1
    assert coupled_entries == 256

    return {
        "compression_pairs": pairs_checked,
        "deg1_input_bound_checked": deg1_input_bound_checked,
        "binom_ceiling_checks": binom_checks,
        "coupled_entries": coupled_entries,
    }


# ---------------------------------------------------------------------------
# 3. Both commutators in Sections 8.1 and 8.2 and evaluation inverse
# ---------------------------------------------------------------------------
def verify_commutator_10_predicate(n_vars, k_deg, cap, include_top_cap=True, include_both_bits=True):
    """Verify exact identity (10) on all entries including unequal left indices."""
    assert n_vars % 2 == 0
    half_n = n_vars // 2
    old_in = generate_monomials_homog(half_n, k_deg - 1)
    old_out = generate_monomials_homog(half_n, k_deg)
    u_space = generate_monomials_homog(n_vars, k_deg, cap=cap - 1)
    u_plus_cap = cap if include_top_cap else cap - 1
    u_plus = generate_monomials_homog(n_vars, k_deg + 1, cap=u_plus_cap)
    v_k_minus_1 = generate_monomials_homog(n_vars, k_deg - 1)

    old_out_idx = {m: idx for idx, m in enumerate(old_out)}
    u_idx = {m: idx for idx, m in enumerate(u_space)}
    u_plus_idx = {m: idx for idx, m in enumerate(u_plus)}
    vkm1_idx = {m: idx for idx, m in enumerate(v_k_minus_1)}

    # Build K_j: old_in -> old_out
    k_old = {}
    for j in range(half_n):
        mat = {}
        for a_i, mon in enumerate(old_in):
            shifted = mon[:j] + (mon[j] + 1,) + mon[j + 1:]
            b_i = old_out_idx[shifted]
            mat[(b_i, a_i)] = 1
        k_old[j] = mat

    # Build positive term and negative term on all (i, i', g, a, b, y, x)
    g_values = [0, 1] if include_both_bits else [0]
    checked = 0
    for i in range(n_vars):
        g0 = i // half_n
        i0 = i % half_n
        for i_p in range(n_vars):
            for g in [0, 1]:
                for a_i in range(len(old_in)):
                    for b_i in range(len(old_out)):
                        for y_i, y_mon in enumerate(u_space):
                            for x_i, x_mon in enumerate(u_space):
                                # Target: [i == i'][g == g0](K_{i0})_{b, a}[y == x]
                                if i == i_p and g == g0 and y_i == x_i:
                                    target = k_old[i0].get((b_i, a_i), 0)
                                else:
                                    target = 0

                                # Constructed positive - negative
                                if i == i_p and g in g_values:
                                    pos_val = 0
                                    x_shifted = x_mon[:i] + (x_mon[i] + 1,) + x_mon[i + 1:]
                                    if x_shifted in u_plus_idx:
                                        for j in range(half_n):
                                            k_coeff = k_old[j].get((b_i, a_i), 0)
                                            if k_coeff == 0:
                                                continue
                                            var_gj = g * half_n + j
                                            exp_gj = x_shifted[var_gj]
                                            if exp_gj > 0:
                                                deriv_mon = (
                                                    x_shifted[:var_gj]
                                                    + (exp_gj - 1,)
                                                    + x_shifted[var_gj + 1:]
                                                )
                                                if deriv_mon == y_mon:
                                                    pos_val += k_coeff * exp_gj

                                    neg_val = 0
                                    for j in range(half_n):
                                        k_coeff = k_old[j].get((b_i, a_i), 0)
                                        if k_coeff == 0:
                                            continue
                                        var_gj = g * half_n + j
                                        exp_gj = x_mon[var_gj]
                                        if exp_gj > 0:
                                            deriv_mon = (
                                                x_mon[:var_gj]
                                                + (exp_gj - 1,)
                                                + x_mon[var_gj + 1:]
                                            )
                                            if deriv_mon in vkm1_idx:
                                                mul_mon = (
                                                    deriv_mon[:i]
                                                    + (deriv_mon[i] + 1,)
                                                    + deriv_mon[i + 1:]
                                                )
                                                if mul_mon == y_mon:
                                                    neg_val += k_coeff * exp_gj
                                    actual = pos_val - neg_val
                                else:
                                    actual = 0

                                if actual != target:
                                    return False, checked
                                checked += 1
    return True, checked


def verify_both_commutators_and_evaluation_inverse():
    # Old Weyl commutator partial_j M_i - M_i partial_j = [i=j] I on V_k
    weyl_checked = 0
    for n_vars, k_deg in [(4, 2), (2, 16)]:
        vk = generate_monomials_homog(n_vars, k_deg)
        for i in range(n_vars):
            for j in range(n_vars):
                for mon in vk:
                    c_pos = mon[j] + (1 if i == j else 0)
                    c_neg = mon[j]
                    assert c_pos - c_neg == (1 if i == j else 0)
                    weyl_checked += 1

    # New commutator (10) on (4,2,16), (4,2,2), (2,16,16)
    ok_1, cnt_1 = verify_commutator_10_predicate(4, 2, 16)
    ok_2, cnt_2 = verify_commutator_10_predicate(4, 2, 2)
    ok_3, cnt_3 = verify_commutator_10_predicate(2, 16, 16)
    assert ok_1 and ok_2 and ok_3

    # Exact evaluation inverse M_i|_U = E_+^{-1} diag(Y_{i,:}) E_U at (2, 16, 16)
    u_space = generate_monomials_homog(2, 16, cap=15)
    u_plus = generate_monomials_homog(2, 17, cap=16)
    assert len(u_space) == 15 and len(u_plus) == 16
    # Use distinct positive rational points (1, z) for z = 1..16
    pts = [(Fraction(1), Fraction(z)) for z in range(1, 17)]
    e_u = build_eval_matrix(pts, u_space)
    e_plus = build_eval_matrix(pts, u_plus)
    e_plus_inv = compute_mat_inverse(e_plus)
    u_plus_idx = {m: idx for idx, m in enumerate(u_plus)}
    for var_i in range(2):
        diag_y = [
            [pts[c][var_i] if c == r else Fraction(0) for c in range(16)]
            for r in range(16)
        ]
        lhs = compute_mat_mul(compute_mat_mul(e_plus_inv, diag_y), e_u)
        rhs = [[Fraction(0) for _ in range(15)] for _ in range(16)]
        for x_i, x_mon in enumerate(u_space):
            shifted = x_mon[:var_i] + (x_mon[var_i] + 1,) + x_mon[var_i + 1:]
            rhs[u_plus_idx[shifted]][x_i] = Fraction(1)
        assert lhs == rhs

    return {
        "weyl_checked": weyl_checked,
        "comm10_counts": (cnt_1, cnt_2, cnt_3),
        "cap16_inverse_ok": True,
    }


# ---------------------------------------------------------------------------
# 4. Simultaneous perturbation, minors, telescoping ranks (13), disjoint spanning
# ---------------------------------------------------------------------------
def build_perturbed_table(base_table, col_roots, row_roots, eps_val):
    """Build base + eps*(Z_1 + Z_2) with nodes 1..a and 1..b and monic quadratic denoms."""
    rows = len(base_table)
    cols = len(base_table[0])
    out = []
    for x in range(rows):
        row = []
        ax = Fraction(x + 1)
        r1, r2 = row_roots[x]
        for y in range(cols):
            vy = Fraction(y + 1)
            c1, c2 = col_roots[y]
            q_val = (ax - c1) * (ax - c2)
            d_val = (vy - r1) * (vy - r2)
            assert q_val != 0 and d_val != 0
            row.append(base_table[x][y] + eps_val * (Fraction(1) / q_val + Fraction(1) / d_val))
        out.append(row)
    return out


def check_distinct_roots_predicate(root_pairs):
    seen = set()
    for r1, r2 in root_pairs:
        if r1 in seen or r2 in seen or r1 == r2:
            return False
        seen.add(r1)
        seen.add(r2)
    return True


def check_strict_walsh_signs_predicate(table, m_bits):
    size = 1 << m_bits
    if len(table) != size or len(table[0]) != size:
        return False
    for x in range(size):
        for y in range(size):
            if table[x][y] * compute_walsh_entry(x, y) <= 0:
                return False
    return True


def count_nonzero_pair_minors(table):
    """Count and assert nonsingularity of all square minors on 2 variables up to deg 2."""
    # Monomials in 2 variables of degree <= 2: 6 monomials
    mons_2var = [(a, b) for deg in range(3) for a in range(deg + 1) for b in [deg - a]]
    assert len(mons_2var) == 6
    total_checked = 0
    for orient in range(2):
        tab = table if orient == 0 else compute_mat_transpose(table)
        n_rows = len(tab)
        n_cols = len(tab[0])
        for row_pair in itertools.combinations(range(n_rows), 2):
            pts = [(tab[row_pair[0]][c], tab[row_pair[1]][c]) for c in range(n_cols)]
            for b_size in range(1, n_cols + 1):
                for mon_subset in itertools.combinations(mons_2var, b_size):
                    for col_subset in itertools.combinations(range(n_cols), b_size):
                        sub_pts = [pts[c] for c in col_subset]
                        e_mat = build_eval_matrix(sub_pts, mon_subset)
                        if compute_det_exact(e_mat) == 0:
                            return False, total_checked
                        total_checked += 1
    return True, total_checked


def compute_f2_rank(vec_list):
    """Exact rank over F_2 of a list of integer bitmasks via Gaussian elimination."""
    basis = []
    for vec in vec_list:
        cur = vec
        for piv in basis:
            # Reduce by highest set bit of piv
            if (cur ^ piv) < cur:
                cur ^= piv
        if cur != 0:
            basis.append(cur)
            basis.sort(reverse=True)
    return len(basis)


def check_zero_xor_exclusion_predicate(vec_list, max_subset_size):
    """Return True iff no nonempty subset of size 1..max_subset_size has XOR zero."""
    for sz in range(1, max_subset_size + 1):
        for comb in itertools.combinations(vec_list, sz):
            xor_acc = 0
            for val in comb:
                xor_acc ^= val
            if xor_acc == 0:
                return False
    return True


def check_8bit_spanning_group_predicate(group_list, pool_set, require_xor_deg3=True):
    """Verify exact size 12, distinctness, pool membership, F_2-rank 8, and optional XOR<=3."""
    if len(group_list) != 12 or len(set(group_list)) != 12:
        return False
    if not all(val in pool_set for val in group_list):
        return False
    if compute_f2_rank(group_list) != 8:
        return False
    if require_xor_deg3 and not check_zero_xor_exclusion_predicate(group_list, 3):
        return False
    return True


def verify_perturbation_grid_and_disjoint_spanning():
    col_roots = [(Fraction(-1), Fraction(-7)), (Fraction(-3), Fraction(-17)),
                 (Fraction(-5), Fraction(-11)), (Fraction(-13), Fraction(-29))]
    row_roots = [(Fraction(-2), Fraction(-31)), (Fraction(-19), Fraction(-23)),
                 (Fraction(-8), Fraction(-37)), (Fraction(-9), Fraction(-4))]
    assert check_distinct_roots_predicate(col_roots)
    assert check_distinct_roots_predicate(row_roots)

    h2 = [[Fraction(compute_walsh_entry(x, y)) for y in range(4)] for x in range(4)]
    ones4 = [[Fraction(1) for _ in range(4)] for _ in range(4)]
    x_walsh = build_perturbed_table(h2, col_roots, row_roots, Fraction(1))
    x_pos = build_perturbed_table(ones4, col_roots, row_roots, Fraction(1))

    assert check_strict_walsh_signs_predicate(x_walsh, 2)
    for x in range(4):
        for y in range(4):
            assert x_pos[x][y] > 0

    ok_w, minors_w = count_nonzero_pair_minors(x_walsh)
    ok_p, minors_p = count_nonzero_pair_minors(x_pos)
    assert ok_w and ok_p and minors_w == 2508 and minors_p == 2508

    # Rectangular telescoping (13): 3 rows, 7 cols padded to 8, L = 2
    a_rows = 3
    b_cols = 8
    l_deg = 2
    nodes = [Fraction(x + 1) for x in range(a_rows)]
    denom_roots = [(Fraction(-2 * j - 1), Fraction(-2 * j - 2)) for j in range(b_cols)]

    def eval_q(col_j, val):
        r1, r2 = denom_roots[col_j]
        return (val - r1) * (val - r2)

    # Exact Z_1 tensor on 3 x 8 (diagonal in x and y)
    # Build V_u for u = 1, 2, 4, where V_1 = 0 and V_4 = exact C_{Z_1}
    def build_v_tensor(block_u):
        # Returns dict (x, y, z) -> Fraction for x in range(a_rows), y, z in range(b_cols)
        tens = {}
        if block_u == 1:
            return tens
        if block_u == 4:
            for x in range(a_rows):
                for y in range(b_cols):
                    tens[(x, y, y)] = Fraction(1) / eval_q(y, nodes[x])
            return tens
        for blk_start in range(0, b_cols, block_u):
            blk = list(range(blk_start, blk_start + block_u))
            all_roots = []
            root_owner = []
            for y in blk:
                for rt in denom_roots[y]:
                    all_roots.append(rt)
                    root_owner.append(y)
            # Lagrange interpolation for P_z at all_roots: value 1 on roots of z, 0 else
            for z in blk:
                for x in range(a_rows):
                    ax = nodes[x]
                    pz_ax = Fraction(0)
                    for idx_r, rt in enumerate(all_roots):
                        if root_owner[idx_r] == z:
                            lag = Fraction(1)
                            for idx_other, rt2 in enumerate(all_roots):
                                if idx_other != idx_r:
                                    lag *= (ax - rt2) / (rt - rt2)
                            pz_ax += lag
                    for y in blk:
                        val = ((Fraction(1) if y == z else Fraction(0)) - pz_ax) / eval_q(y, ax)
                        if val != 0:
                            tens[(x, y, z)] = val
        return tens

    v1 = build_v_tensor(1)
    v2 = build_v_tensor(2)
    v4 = build_v_tensor(4)
    rank_pairs_z1 = []
    for v_prev, v_cur in [(v1, v2), (v2, v4)]:
        # Left-right flattening: rows (x), cols (y, z)
        lr_mat = []
        for x in range(a_rows):
            row = []
            for y in range(b_cols):
                for z in range(b_cols):
                    row.append(v_cur.get((x, y, z), Fraction(0)) - v_prev.get((x, y, z), Fraction(0)))
            lr_mat.append(row)
        r1, _, _ = compute_rref_and_rank(lr_mat)
        # Bottom-top flattening: rows (x, y), cols (x', z) -> diagonal in x=x', sum of ranks over x
        r2_sum = 0
        for x in range(a_rows):
            slice_mat = [
                [v_cur.get((x, y, z), Fraction(0)) - v_prev.get((x, y, z), Fraction(0)) for z in range(b_cols)]
                for y in range(b_cols)
            ]
            rk_x, _, _ = compute_rref_and_rank(slice_mat)
            r2_sum += rk_x
        rank_pairs_z1.append((r1, r2_sum))
    assert rank_pairs_z1 == [(2, 12), (3, 12)]

    # Partial fractions check for Z_2 on 3 rows -> 6 expanded rows, 8 cols
    row_denoms = [(Fraction(-1), Fraction(-4)), (Fraction(-2), Fraction(-5)), (Fraction(-3), Fraction(-6))]
    col_nodes = [Fraction(y + 1) for y in range(b_cols)]
    pf_checked = 0
    for x in range(a_rows):
        r1, r2 = row_denoms[x]
        d_prime_r1 = r1 - r2
        d_prime_r2 = r2 - r1
        for y in range(b_cols):
            vy = col_nodes[y]
            direct = Fraction(1) / ((vy - r1) * (vy - r2))
            pf = Fraction(1) / (d_prime_r1 * (vy - r1)) + Fraction(1) / (d_prime_r2 * (vy - r2))
            assert direct == pf
            pf_checked += 1
    assert pf_checked == 24

    # Expanded 6 x 8 degree-1 telescoping ranks
    exp_nodes = [r for pair in row_denoms for r in pair]

    def build_v_exp(block_u):
        tens = {}
        if block_u == 1:
            return tens
        if block_u == 8:
            for x in range(6):
                for y in range(8):
                    tens[(x, y, y)] = Fraction(1) / (col_nodes[y] - exp_nodes[x])
            return tens
        for blk_start in range(0, 8, block_u):
            blk = list(range(blk_start, blk_start + block_u))
            for z in blk:
                for x in range(6):
                    ax = exp_nodes[x]
                    lag = Fraction(1)
                    for y2 in blk:
                        if y2 != z:
                            lag *= (col_nodes[y2] - ax) / (col_nodes[y2] - col_nodes[z])
                    for y in blk:
                        val = ((Fraction(1) if y == z else Fraction(0)) - lag) / (col_nodes[y] - ax)
                        if val != 0:
                            tens[(x, y, z)] = val
        return tens

    ve1, ve2, ve4, ve8 = build_v_exp(1), build_v_exp(2), build_v_exp(4), build_v_exp(8)
    rank_pairs_z2 = []
    for vp, vc in [(ve1, ve2), (ve2, ve4), (ve4, ve8)]:
        lr_mat = [
            [vc.get((x, y, z), Fraction(0)) - vp.get((x, y, z), Fraction(0))
             for y in range(8) for z in range(8)]
            for x in range(6)
        ]
        r1, _, _ = compute_rref_and_rank(lr_mat)
        r2_sum = 0
        for x in range(6):
            sl = [[vc.get((x, y, z), Fraction(0)) - vp.get((x, y, z), Fraction(0)) for z in range(8)] for y in range(8)]
            rk_x, _, _ = compute_rref_and_rank(sl)
            r2_sum += rk_x
        rank_pairs_z2.append((r1, r2_sum))
    assert rank_pairs_z2 == [(1, 24), (3, 24), (6, 12)]

    # Disjoint spanning lists & core Walsh separation in 8 bits (pool density 3/4)
    pool_8 = [x for x in range(256) if (x & 3) != 3]
    pool_8_set = set(pool_8)
    assert len(pool_8) == 192
    # Two genuinely disjoint F_2^8 bases inside pool_8 with zero duplicates:
    # basis_r0 = standard units (weight 1); basis_r1 = {2^j ^ 16 for j != 4} + [16 ^ 4 ^ 8] (weights 2, 3)
    basis_r0 = [1 << j for j in range(8)]
    basis_r1 = [(1 << j) ^ 16 for j in range(8) if j != 4] + [16 ^ 4 ^ 8]
    assert len(set(basis_r0)) == 8 and len(set(basis_r1)) == 8
    assert set(basis_r0).isdisjoint(set(basis_r1))
    assert compute_f2_rank(basis_r0) == 8 and compute_f2_rank(basis_r1) == 8
    assert all(x in pool_8_set for x in basis_r0 + basis_r1)
    # Fill 4 core points per row group from cosets of V (low 4 bits fixed) avoiding zero and XOR <= 3
    used_r = set(basis_r0 + basis_r1)

    def pick_core(coset_low, existing):
        chosen = []
        for high in range(16):
            cand = (high << 4) | coset_low
            if cand == 0 or cand in used_r or cand not in pool_8_set:
                continue
            cur = existing + chosen
            bad = False
            for sz in range(1, 3):
                for comb in itertools.combinations(cur, sz):
                    xor_v = 0
                    for v in comb:
                        xor_v ^= v
                    if xor_v == cand:
                        bad = True
                        break
                if bad:
                    break
            if not bad:
                chosen.append(cand)
                used_r.add(cand)
                if len(chosen) == 4:
                    break
        assert len(chosen) == 4
        return chosen

    row_g0 = basis_r0 + pick_core(0, basis_r0)
    row_g1 = basis_r1 + pick_core(1, basis_r1)
    assert check_8bit_spanning_group_predicate(row_g0, pool_8_set, require_xor_deg3=True)
    assert check_8bit_spanning_group_predicate(row_g1, pool_8_set, require_xor_deg3=True)
    assert set(row_g0).isdisjoint(set(row_g1))

    # Column groups: genuinely disjoint F_2^8 bases inside pool_8 + cores in cosets of V^perp
    basis_c0 = [1 << j for j in range(8)]
    basis_c1 = [(1 << j) ^ 64 for j in range(8) if j != 6] + [64 ^ 4 ^ 8]
    assert len(set(basis_c0)) == 8 and len(set(basis_c1)) == 8
    assert set(basis_c0).isdisjoint(set(basis_c1))
    assert compute_f2_rank(basis_c0) == 8 and compute_f2_rank(basis_c1) == 8
    assert all(x in pool_8_set for x in basis_c0 + basis_c1)
    used_c = set(basis_c0 + basis_c1)
    col_core0 = [v for v in range(1, 16) if v in pool_8_set and v not in used_c][:4]
    col_core1 = [(1 << 4) | v for v in range(16) if ((1 << 4) | v) in pool_8_set and ((1 << 4) | v) not in used_c][:4]
    col_g0 = basis_c0 + col_core0
    col_g1 = basis_c1 + col_core1
    assert check_8bit_spanning_group_predicate(col_g0, pool_8_set, require_xor_deg3=False)
    assert check_8bit_spanning_group_predicate(col_g1, pool_8_set, require_xor_deg3=False)
    assert set(col_g0).isdisjoint(set(col_g1))

    # Check exact core factorization (-1)^(alpha.beta) (-1)^(v.beta) (-1)^(alpha.w) on all 64 core pairs
    # and distinct sign patterns across all 576 entries of the 24 x 24 union grid
    core_checked = 0
    for rg, alpha in [(row_g0[8:], 0), (row_g1[8:], 1)]:
        for cg, beta in [(col_g0[8:], 0), (col_g1[8:], 16)]:
            for x in rg:
                v = x ^ alpha
                for y in cg:
                    w = y ^ beta
                    assert (v & w) == 0
                    factored = (
                        compute_walsh_entry(alpha, beta)
                        * compute_walsh_entry(v, beta)
                        * compute_walsh_entry(alpha, w)
                    )
                    assert factored == compute_walsh_entry(x, y)
                    core_checked += 1
    assert core_checked == 64
    all_rows_24 = row_g0 + row_g1
    all_cols_24 = col_g0 + col_g1
    row_patterns = {tuple(compute_walsh_entry(x, y) for y in all_cols_24) for x in all_rows_24}
    col_patterns = {tuple(compute_walsh_entry(x, y) for x in all_rows_24) for y in all_cols_24}
    assert len(row_patterns) == 24 and len(col_patterns) == 24

    return {
        "minors_walsh": minors_w,
        "minors_pos": minors_p,
        "rank_pairs_z1": rank_pairs_z1,
        "rank_pairs_z2": rank_pairs_z2,
        "core_checked": core_checked,
        "grid_entries": 24 * 24,
    }


# ---------------------------------------------------------------------------
# 5. Corrected Section 13 disjoint-slot reading theorem
# ---------------------------------------------------------------------------
def check_section13_disjoint_reading_predicate(
    n_rows, n_cols, d_plus, batch_b0, slots_s, f_parent, f_slot_list, out_height_a, claimed_h_pow2, area_height_used
):
    """Check the two inequalities of Section 13 using area = area_height_used * d_plus.

    claimed_h_pow2 represents 2^H where e_h(Y_b) >= H is measured at shape out_height_a x d_plus.
    """
    assert batch_b0 * slots_s * d_plus <= n_cols
    assert len(f_slot_list) == batch_b0
    # First inequality per batch: area_height_used * d_plus * 2^H <= S * sum_nu F_h(Z_{b, nu})
    for b_idx in range(batch_b0):
        lhs = Fraction(area_height_used * d_plus) * claimed_h_pow2
        rhs = Fraction(slots_s) * sum(f_slot_list[b_idx], Fraction(0))
        if lhs > rhs:
            return False, "first_inequality_failed"
    # Final inequality: 2^{e_h(T)} >= (area_height_used / n_rows) * (1 / S^2) * (B_0 S D_+ / N) * 2^H
    # where 2^{e_h(T)} = F_h(T) / (n_rows * n_cols)
    lhs_final = f_parent / Fraction(n_rows * n_cols)
    rhs_final = (
        Fraction(area_height_used, n_rows)
        * Fraction(1, slots_s * slots_s)
        * Fraction(batch_b0 * slots_s * d_plus, n_cols)
        * claimed_h_pow2
    )
    if lhs_final < rhs_final:
        return False, "final_inequality_failed"
    return True, "ok"


def verify_section13_corrected_and_row_deletion():
    # Fixture A: First-row-ones table (review counterexample), n=4, N=8, D_+=2, S=1, B_0=4
    # F_h(T) = N = 8, each projected 1-row slot has F_h = D_+ = 2, actual height a = 1, 2^H = 1
    ok_a1, msg_a1 = check_section13_disjoint_reading_predicate(
        n_rows=4, n_cols=8, d_plus=2, batch_b0=4, slots_s=1,
        f_parent=Fraction(8), f_slot_list=[[Fraction(2)] for _ in range(4)],
        out_height_a=1, claimed_h_pow2=Fraction(1), area_height_used=1,
    )
    assert ok_a1 and msg_a1 == "ok"

    # Fixture B: Full-height n=4 retained with zero padding (so 2^H = 2 / (4*2) = 1/4)
    ok_a2, msg_a2 = check_section13_disjoint_reading_predicate(
        n_rows=4, n_cols=8, d_plus=2, batch_b0=4, slots_s=1,
        f_parent=Fraction(8), f_slot_list=[[Fraction(2)] for _ in range(4)],
        out_height_a=4, claimed_h_pow2=Fraction(1, 4), area_height_used=4,
    )
    assert ok_a2 and msg_a2 == "ok"

    # Fixture C: Strict Walsh panel n=4, N=8, D_+=2, S=1, B_0=4, projected to row 1 (a=1)
    # Zero-free parent has F_h >= n N = 32; projected single zero-free row slot has F_h = 2, 2^H = 1
    ok_strict, msg_strict = check_section13_disjoint_reading_predicate(
        n_rows=4, n_cols=8, d_plus=2, batch_b0=4, slots_s=1,
        f_parent=Fraction(32), f_slot_list=[[Fraction(2)] for _ in range(4)],
        out_height_a=1, claimed_h_pow2=Fraction(1), area_height_used=1,
    )
    assert ok_strict and msg_strict == "ok"

    # Fixture D: Multi-slot S=2, B_0=2, a=2, n=4, N=8, D_+=2
    ok_multi, msg_multi = check_section13_disjoint_reading_predicate(
        n_rows=4, n_cols=8, d_plus=2, batch_b0=2, slots_s=2,
        f_parent=Fraction(64), f_slot_list=[[Fraction(8), Fraction(8)], [Fraction(8), Fraction(8)]],
        out_height_a=2, claimed_h_pow2=Fraction(4), area_height_used=2,
    )
    assert ok_multi and msg_multi == "ok"

    return {"section13_valid_fixtures": 4}


# ---------------------------------------------------------------------------
# 6. Vanishing-ideal reduction operators A_i = E^{-1} diag(Y_{i,:}) E
#    and Degree-1 Complete-Block Single-Slice Commutator Recovery
# ---------------------------------------------------------------------------
def check_reduction_operator_identities_predicate(y_table, basis_mons, eval_mat, a_ops):
    """Verify E A_i = diag(Y_{i,:}) E, [A_i, A_j] = 0, and border vanishing p(A) = 0."""
    n_vars = len(y_table)
    b_cols = len(y_table[0])
    if compute_det_exact(eval_mat) == 0:
        return False, "singular_E"
    basis_index = {m: idx for idx, m in enumerate(basis_mons)}

    # 1. E A_i == diag(Y_{i,:}) E
    for i in range(n_vars):
        lhs = compute_mat_mul(eval_mat, a_ops[i])
        diag_i = [[y_table[i][c] if c == r else Fraction(0) for c in range(b_cols)] for r in range(b_cols)]
        rhs = compute_mat_mul(diag_i, eval_mat)
        if lhs != rhs:
            return False, "eval_intertwining_failed"

    # 2. [A_i, A_j] == 0
    for i in range(n_vars):
        for j in range(i + 1, n_vars):
            if compute_mat_mul(a_ops[i], a_ops[j]) != compute_mat_mul(a_ops[j], a_ops[i]):
                return False, "commutator_nonzero"

    # 3. Split standard shifts and border reductions; verify border vanishing p(A) = 0
    points = [[y_table[i][c] for i in range(n_vars)] for c in range(b_cols)]
    zero_mat = [[Fraction(0) for _ in range(b_cols)] for _ in range(b_cols)]
    border_checked = 0
    for i in range(n_vars):
        for v_idx, v_mon in enumerate(basis_mons):
            prod_mon = v_mon[:i] + (v_mon[i] + 1,) + v_mon[i + 1:]
            col_vec = [a_ops[i][u][v_idx] for u in range(b_cols)]
            if prod_mon in basis_index:
                expected = [Fraction(1) if u == basis_index[prod_mon] else Fraction(0) for u in range(b_cols)]
                if col_vec != expected:
                    return False, "standard_shift_mismatch"
            else:
                # Build border polynomial p(x) = prod_mon - sum_u col_vec[u] * basis_mons[u]
                poly_terms = [(Fraction(1), prod_mon)] + [(-col_vec[u], basis_mons[u]) for u in range(b_cols) if col_vec[u] != 0]
                # Confirm p vanishes on every point
                for pt in points:
                    if evaluate_poly_on_point(poly_terms, pt) != 0:
                        return False, "border_poly_nonzero_on_point"
                # Confirm p(A) == 0
                if evaluate_poly_on_matrices(poly_terms, a_ops) != zero_mat:
                    return False, "vanishing_poly_nonzero_on_A"
                border_checked += 1
    return True, border_checked


def check_deg1_block_symmetry_and_slice_predicate(z_ops, r0_ops, n_vars, num_blocks):
    """Verify exact e=1 symmetry, commutator support, single-slice recovery, and cubic identity."""
    dim_top = num_blocks * n_vars
    # 1. Symmetry: (Z_i)_{(j', l), (j, k)} == (Z_k)_{(j', l), (j, i)}
    for i in range(n_vars):
        for k in range(n_vars):
            for jp in range(num_blocks):
                for l_idx in range(n_vars):
                    row_idx = jp * n_vars + l_idx
                    for j in range(num_blocks):
                        if z_ops[i][row_idx][j * n_vars + k] != z_ops[k][row_idx][j * n_vars + i]:
                            return False, "symmetry_failed"

    # 2. Exact commutator slices: ([Z_k, Z_i])_{(j', l), :} = [l=i] R_{0,k} - [l=k] R_{0,i}
    for i in range(n_vars):
        for k in range(n_vars):
            if i == k:
                continue
            comm = compute_mat_sub(compute_mat_mul(z_ops[k], z_ops[i]), compute_mat_mul(z_ops[i], z_ops[k]))
            for jp in range(num_blocks):
                for l_idx in range(n_vars):
                    row_idx = jp * n_vars + l_idx
                    for col_idx in range(dim_top):
                        if l_idx == i:
                            expected = r0_ops[k][jp][col_idx]
                        elif l_idx == k:
                            expected = -r0_ops[i][jp][col_idx]
                        else:
                            expected = Fraction(0)
                        if comm[row_idx][col_idx] != expected:
                            return False, "slice_recovery_failed"

    # 3. Cubic identity R_{0, i} Z_k == R_{0, k} Z_i
    for i in range(n_vars):
        for k in range(i + 1, n_vars):
            if compute_mat_mul(r0_ops[i], z_ops[k]) != compute_mat_mul(r0_ops[k], z_ops[i]):
                return False, "cubic_identity_failed"

    return True, "ok"


def verify_vanishing_ideal_reduction_and_border_split():
    # Example A: Univariate companion matrices on (1,2,3) vs (1,2,4)
    mons_1d = [(0,), (1,), (2,)]
    last_cols = []
    for pts_1d in [[Fraction(1), Fraction(2), Fraction(3)], [Fraction(1), Fraction(2), Fraction(4)]]:
        y_tab = [pts_1d]
        e_mat = build_eval_matrix([(p,) for p in pts_1d], mons_1d)
        e_inv = compute_mat_inverse(e_mat)
        diag_0 = [[pts_1d[c] if c == r else Fraction(0) for c in range(3)] for r in range(3)]
        a_0 = compute_mat_mul(compute_mat_mul(e_inv, diag_0), e_mat)
        ok_1d, b_cnt = check_reduction_operator_identities_predicate(y_tab, mons_1d, e_mat, [a_0])
        assert ok_1d and b_cnt == 1
        last_cols.append([a_0[u][2] for u in range(3)])
    assert last_cols == [[Fraction(6), Fraction(-11), Fraction(6)], [Fraction(8), Fraction(-14), Fraction(7)]]

    # Example B: H_3 quotient failure of formal compression (Q_f = 36, rank = 8, xi = 9/2)
    h3_pts = [[Fraction(compute_walsh_entry(i, c)) for i in range(8)] for c in range(8)]
    deg2_mons = generate_monomials_homog(8, 2)
    assert len(deg2_mons) == 36
    e_h3_deg2 = build_eval_matrix(h3_pts, deg2_mons)
    rk_h3, _, _ = compute_rref_and_rank(e_h3_deg2)
    assert rk_h3 == 8

    # Example C: Clean staircase V_{\le 1} in n = 3 variables on b = 4 strict Walsh perturbed points
    # Rows are binary basis 1, 2, 4 in F_2^3; columns 0, 1, 2, 3 (4 points)
    # Use H_3(2^i, c) * (c + 1)^{2^i + 1} to get strict Walsh signs and nonsingular E
    y_stair = [
        [Fraction(compute_walsh_entry(1 << i, c)) * Fraction((c + 1) ** (i + 1)) for c in range(4)]
        for i in range(3)
    ]
    basis_stair = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
    pts_stair = [[y_stair[i][c] for i in range(3)] for c in range(4)]
    e_stair = build_eval_matrix(pts_stair, basis_stair)
    e_stair_inv = compute_mat_inverse(e_stair)
    a_stair = []
    for i in range(3):
        diag_i = [[y_stair[i][c] if c == r else Fraction(0) for c in range(4)] for r in range(4)]
        a_stair.append(compute_mat_mul(compute_mat_mul(e_stair_inv, diag_i), e_stair))
    ok_st, b_st = check_reduction_operator_identities_predicate(y_stair, basis_stair, e_stair, a_stair)
    assert ok_st and b_st == 9

    # Verify exact factorization B_i = R_bd * Sigma_i and full rank rho = rank(R_bd) = 4
    border_mons = sorted(set(
        v[:i] + (v[i] + 1,) + v[i + 1:]
        for i in range(3) for v in basis_stair
        if (v[:i] + (v[i] + 1,) + v[i + 1:]) not in basis_stair
    ))
    assert len(border_mons) == 6  # all degree-2 monomials in 3 vars
    e_bd = build_eval_matrix(pts_stair, border_mons)
    r_bd = compute_mat_mul(e_stair_inv, e_bd)
    rho_stair, _, _ = compute_rref_and_rank(r_bd)
    assert rho_stair == 4  # full rank = b
    bd_index = {m: idx for idx, m in enumerate(border_mons)}
    for i in range(3):
        # Build Sigma_i: 6 x 4 formal border shift
        sigma_i = [[Fraction(0) for _ in range(4)] for _ in range(6)]
        s_shift_i = [[Fraction(0) for _ in range(4)] for _ in range(4)]
        for v_idx, v_mon in enumerate(basis_stair):
            prod = v_mon[:i] + (v_mon[i] + 1,) + v_mon[i + 1:]
            if prod in basis_stair:
                s_shift_i[basis_stair.index(prod)][v_idx] = Fraction(1)
            else:
                sigma_i[bd_index[prod]][v_idx] = Fraction(1)
        b_i = compute_mat_mul(r_bd, sigma_i)
        recombined = [[s_shift_i[r][c] + b_i[r][c] for c in range(4)] for r in range(4)]
        assert recombined == a_stair[i]

    # Example D: NEW Degree-1 Complete-Block Reduction Theorem (e = 1, L_0 = 3)
    # n = 3, B_0 = 2 complete blocks, D_0 = 4, b = 8 strict Walsh points in F_2^3
    n_d1 = 3
    b0_d1 = 2
    b_d1 = b0_d1 * (n_d1 + 1)
    assert b_d1 == 8
    y_d1 = [
        [Fraction(compute_walsh_entry(1 << i, c)) * Fraction((c + 1) ** (5 ** i)) for c in range(b_d1)]
        for i in range(n_d1)
    ]
    # Order basis as G_0 first (x_0^{3j}), then G_1 (x_0^{3j} x_k)
    g0_mons = [(3 * j, 0, 0) for j in range(b0_d1)]
    g1_mons = [
        (3 * j + (1 if k == 0 else 0), 1 if k == 1 else 0, 1 if k == 2 else 0)
        for j in range(b0_d1) for k in range(n_d1)
    ]
    basis_d1 = g0_mons + g1_mons
    assert len(set(basis_d1)) == b_d1
    pts_d1 = [[y_d1[i][c] for i in range(n_d1)] for c in range(b_d1)]
    e_d1 = build_eval_matrix(pts_d1, basis_d1)
    e_d1_inv = compute_mat_inverse(e_d1)
    a_d1 = []
    for i in range(n_d1):
        diag_i = [[y_d1[i][c] if c == r else Fraction(0) for c in range(b_d1)] for r in range(b_d1)]
        a_d1.append(compute_mat_mul(compute_mat_mul(e_d1_inv, diag_i), e_d1))
    ok_d1, bd_d1 = check_reduction_operator_identities_predicate(y_d1, basis_d1, e_d1, a_d1)
    assert ok_d1 and bd_d1 == n_d1 * len(g1_mons)  # every top column reduces
    # Check joint border matrix R_bd on complete blocks has full rank b_d1 = 8
    d1_border_mons = sorted(set(
        v[:i] + (v[i] + 1,) + v[i + 1:]
        for i in range(n_d1) for v in g1_mons
    ))
    assert len(d1_border_mons) == b0_d1 * compute_binom(n_d1 + 1, 2)  # 2 * 6 = 12 distinct border products
    e_d1_bd = build_eval_matrix(pts_d1, d1_border_mons)
    r_d1_bd = compute_mat_mul(e_d1_inv, e_d1_bd)
    rk_d1_bd, _, _ = compute_rref_and_rank(r_d1_bd)
    assert rk_d1_bd == b_d1  # full border rank = 8
    # Verify exact rank of R_{0, k} equals B_0 = 2 for each k
    for k_idx in range(n_d1):
        rk_r0_k, _, _ = compute_rref_and_rank([a_d1[k_idx][r][b0_d1:] for r in range(b0_d1)])
        assert rk_r0_k == b0_d1

    # Extract 2x2 block decomposition: A_i = [[0, R_{0,i}], [S_i, Z_i]]
    r0_d1 = []
    z_d1 = []
    for i in range(n_d1):
        # Top-left G_0 -> G_0 must be identically 0
        for r in range(b0_d1):
            for c in range(b0_d1):
                assert a_d1[i][r][c] == 0
        # Bottom-left G_0 -> G_1 must be I_{B_0} otimes e_i
        for jp in range(b0_d1):
            for l_idx in range(n_d1):
                for j in range(b0_d1):
                    expected = Fraction(1) if (jp == j and l_idx == i) else Fraction(0)
                    assert a_d1[i][b0_d1 + jp * n_d1 + l_idx][j] == expected
        r0_d1.append([a_d1[i][r][b0_d1:] for r in range(b0_d1)])
        z_d1.append([a_d1[i][b0_d1 + r][b0_d1:] for r in range(b0_d1 * n_d1)])

    ok_slice, msg_slice = check_deg1_block_symmetry_and_slice_predicate(z_d1, r0_d1, n_d1, b0_d1)
    assert ok_slice and msg_slice == "ok"

    # Reconstruct full A_i from Z_i ONLY via single-slice commutator recovery
    a_recovered = []
    for k in range(n_d1):
        partner_i = (k + 1) % n_d1
        comm_ki = compute_mat_sub(
            compute_mat_mul(z_d1[k], z_d1[partner_i]),
            compute_mat_mul(z_d1[partner_i], z_d1[k]),
        )
        r0_rec_k = [comm_ki[jp * n_d1 + partner_i] for jp in range(b0_d1)]
        assert r0_rec_k == r0_d1[k]
        mat_rec = [[Fraction(0) for _ in range(b_d1)] for _ in range(b_d1)]
        for jp in range(b0_d1):
            for c in range(b0_d1 * n_d1):
                mat_rec[jp][b0_d1 + c] = r0_rec_k[jp][c]
            mat_rec[b0_d1 + jp * n_d1 + k][jp] = Fraction(1)
        for r in range(b0_d1 * n_d1):
            for c in range(b0_d1 * n_d1):
                mat_rec[b0_d1 + r][b0_d1 + c] = z_d1[k][r][c]
        assert mat_rec == a_d1[k]
        a_recovered.append(mat_rec)

    # Check commutator ranks B_0 <= rank([Z_k, Z_i]) <= 2 B_0 and concat rank >= (n-1) B_0
    comm_ranks_d1 = []
    for i in range(n_d1):
        for k in range(n_d1):
            if i != k:
                comm = compute_mat_sub(compute_mat_mul(z_d1[k], z_d1[i]), compute_mat_mul(z_d1[i], z_d1[k]))
                rk, _, _ = compute_rref_and_rank(comm)
                assert b0_d1 <= rk <= 2 * b0_d1
                comm_ranks_d1.append(rk)
    concat_ranks_d1 = []
    for i in range(n_d1):
        hcat = []
        others = [k for k in range(n_d1) if k != i]
        comms_i = [
            compute_mat_sub(compute_mat_mul(z_d1[k], z_d1[i]), compute_mat_mul(z_d1[i], z_d1[k]))
            for k in others
        ]
        for r in range(b0_d1 * n_d1):
            row = []
            for cm in comms_i:
                row.extend(cm[r])
            hcat.append(row)
        rk_cat, _, _ = compute_rref_and_rank(hcat)
        assert (n_d1 - 1) * b0_d1 <= rk_cat <= n_d1 * b0_d1
        concat_ranks_d1.append(rk_cat)

    # Verify simultaneous left-eigenvector equations and binary column label decoding
    decoded_labels = []
    for c in range(b_d1):
        row_vec = e_d1[c]
        sign_bits = 0
        for i in range(n_d1):
            # row_vec * A_recovered[i] == Y_{i, c} * row_vec
            prod = [sum((row_vec[r] * a_recovered[i][r][col] for r in range(b_d1)), Fraction(0)) for col in range(b_d1)]
            eig_val = y_d1[i][c]
            assert prod == [eig_val * val for val in row_vec]
            if eig_val < 0:
                sign_bits |= (1 << i)
        decoded_labels.append(sign_bits)
    assert decoded_labels == list(range(8))

    # Example E: General e = 2 complete block (n = 3, D_0 = 10, points (z, z^4, z^{16}), z=1..10)
    n_e2 = 3
    g0_e2 = generate_monomials_homog(n_e2, 0)
    g1_e2 = generate_monomials_homog(n_e2, 1)
    g2_e2 = generate_monomials_homog(n_e2, 2)
    g3_e2 = generate_monomials_homog(n_e2, 3)
    basis_e2 = g0_e2 + g1_e2 + g2_e2
    assert len(basis_e2) == 10
    pts_e2 = [(Fraction(z), Fraction(z ** 4), Fraction(z ** 16)) for z in range(1, 11)]
    y_e2 = [[pts_e2[c][i] for c in range(10)] for i in range(n_e2)]
    e_e2 = build_eval_matrix(pts_e2, basis_e2)
    e_e2_inv = compute_mat_inverse(e_e2)
    a_e2 = []
    for i in range(n_e2):
        diag_i = [[y_e2[i][c] if c == r else Fraction(0) for c in range(10)] for r in range(10)]
        a_e2.append(compute_mat_mul(compute_mat_mul(e_e2_inv, diag_i), e_e2))
    # Top coordinates are indices 4..9 (len 6), discarded are indices 0..3 (len 4)
    z_e2 = [[a_e2[i][4 + r][4:] for r in range(6)] for i in range(n_e2)]
    comm_ranks_e2 = []
    for i in range(n_e2):
        for j in range(n_e2):
            if i != j:
                cm = compute_mat_sub(compute_mat_mul(z_e2[i], z_e2[j]), compute_mat_mul(z_e2[j], z_e2[i]))
                rk, _, _ = compute_rref_and_rank(cm)
                comm_ranks_e2.append(rk)
    assert comm_ranks_e2 == [5, 5, 5, 5, 5, 5]
    # Check descending recovery (16) for a = 2 -> R_1 (3x10 -> 30 unknowns) and a = 1 -> R_0 (1x10 -> 10 unknowns)
    g3_idx = {m: idx for idx, m in enumerate(g3_e2)}
    g2_idx = {m: idx for idx, m in enumerate(g2_e2)}
    g1_idx = {m: idx for idx, m in enumerate(g1_e2)}
    # Extract R_2: 6 x 10 from Z_i
    r2_mat = [[Fraction(0) for _ in range(10)] for _ in range(6)]
    for i in range(n_e2):
        for u_idx, u_mon in enumerate(g2_e2):
            v_mon = u_mon[:i] + (u_mon[i] + 1,) + u_mon[i + 1:]
            v_idx = g3_idx[v_mon]
            for row in range(6):
                r2_mat[row][v_idx] = z_e2[i][row][u_idx]
    # Solve (16) for R_1 (size 3 x 10 = 30 unknowns): X_i R_1 X_j u - X_j R_1 X_i u = R_2 X_j Z_i u - R_2 X_i Z_j u
    sys_a1 = []
    sys_b1 = []
    for i in range(n_e2):
        for j in range(i + 1, n_e2):
            for u_idx, u_mon in enumerate(g2_e2):
                vj = g3_idx[u_mon[:j] + (u_mon[j] + 1,) + u_mon[j + 1:]]
                vi = g3_idx[u_mon[:i] + (u_mon[i] + 1,) + u_mon[i + 1:]]
                # RHS = Z_j Z_i u - Z_i Z_j u (since R_2 X_j = Z_j)
                rhs_vec = [
                    sum((z_e2[j][r][w] * z_e2[i][w][u_idx] - z_e2[i][r][w] * z_e2[j][w][u_idx] for w in range(6)), Fraction(0))
                    for r in range(6)
                ]
                for w_idx, w_mon in enumerate(g2_e2):
                    row_eq = [Fraction(0) for _ in range(30)]
                    # X_i R_1 e_{vj} contributes at w_mon if w_mon[i] > 0
                    if w_mon[i] > 0:
                        pre = w_mon[:i] + (w_mon[i] - 1,) + w_mon[i + 1:]
                        row_eq[g1_idx[pre] * 10 + vj] += Fraction(1)
                    if w_mon[j] > 0:
                        pre = w_mon[:j] + (w_mon[j] - 1,) + w_mon[j + 1:]
                        row_eq[g1_idx[pre] * 10 + vi] -= Fraction(1)
                    sys_a1.append(row_eq)
                    sys_b1.append(rhs_vec[w_idx])
    rk_sys1, _, _ = compute_rref_and_rank(sys_a1)
    assert rk_sys1 == 30
    sol_r1_flat = solve_full_col_rank_system(sys_a1, sys_b1)
    r1_rec = [[sol_r1_flat[r * 10 + c] for c in range(10)] for r in range(3)]
    # Compare with actual degree-1 rows (indices 1..3) of A_i on top columns (4..9)
    for i in range(n_e2):
        for u_idx, u_mon in enumerate(g2_e2):
            vi = g3_idx[u_mon[:i] + (u_mon[i] + 1,) + u_mon[i + 1:]]
            for r in range(3):
                assert r1_rec[r][vi] == a_e2[i][1 + r][4 + u_idx]

    # Solve (16) for R_0 (size 1 x 10 = 10 unknowns): X_i R_0 X_j u - X_j R_0 X_i u = R_1 X_j Z_i u - R_1 X_i Z_j u
    sys_a0 = []
    sys_b0 = []
    for i in range(n_e2):
        for j in range(i + 1, n_e2):
            for u_idx, u_mon in enumerate(g2_e2):
                vj = g3_idx[u_mon[:j] + (u_mon[j] + 1,) + u_mon[j + 1:]]
                vi = g3_idx[u_mon[:i] + (u_mon[i] + 1,) + u_mon[i + 1:]]
                rhs_vec = []
                for r in range(3):
                    val = Fraction(0)
                    for w_idx, w_mon in enumerate(g2_e2):
                        wj = g3_idx[w_mon[:j] + (w_mon[j] + 1,) + w_mon[j + 1:]]
                        wi = g3_idx[w_mon[:i] + (w_mon[i] + 1,) + w_mon[i + 1:]]
                        val += r1_rec[r][wj] * z_e2[i][w_idx][u_idx] - r1_rec[r][wi] * z_e2[j][w_idx][u_idx]
                    rhs_vec.append(val)
                unit_i = tuple(1 if t == i else 0 for t in range(n_e2))
                unit_j = tuple(1 if t == j else 0 for t in range(n_e2))
                for r_idx in range(3):
                    row_eq = [Fraction(0) for _ in range(10)]
                    if r_idx == g1_idx[unit_i]:
                        row_eq[vj] += Fraction(1)
                    if r_idx == g1_idx[unit_j]:
                        row_eq[vi] -= Fraction(1)
                    sys_a0.append(row_eq)
                    sys_b0.append(rhs_vec[r_idx])
    rk_sys0, _, _ = compute_rref_and_rank(sys_a0)
    assert rk_sys0 == 10
    sol_r0 = solve_full_col_rank_system(sys_a0, sys_b0)
    for i in range(n_e2):
        for u_idx, u_mon in enumerate(g2_e2):
            vi = g3_idx[u_mon[:i] + (u_mon[i] + 1,) + u_mon[i + 1:]]
            assert sol_r0[vi] == a_e2[i][0][4 + u_idx]

    # Example F: Staircase bound binom(n + e, e) >= 2^{min(n, e)} and n*e/(n+e) <= m
    stair_checks = 0
    for m_val in range(1, 17):
        cap_2m = 1 << m_val
        for n_v in range(1, m_val + 4):
            for e_v in range(1, m_val + 4):
                b_v = compute_binom(n_v + e_v, e_v)
                assert b_v >= (1 << min(n_v, e_v))
                if b_v <= cap_2m:
                    assert Fraction(n_v * e_v, n_v + e_v) <= Fraction(m_val)
                    stair_checks += 1

    return {
        "stair_border_polys": b_st,
        "stair_border_rank": rho_stair,
        "deg1_comm_ranks": comm_ranks_d1,
        "deg1_concat_ranks": concat_ranks_d1,
        "e2_recovery_ranks": (rk_sys1, rk_sys0),
        "staircase_ceiling_checks": stair_checks,
    }


# ---------------------------------------------------------------------------
# 7. Boundary controls (B1, B2, B8, B10) and 20 working negative controls
# ---------------------------------------------------------------------------
def check_clean_boundary_predicate(basis_mons, n_vars):
    """Return True iff every v in B has either all x_i v in B or all x_i v notin B."""
    b_set = set(basis_mons)
    for v_mon in basis_mons:
        in_count = 0
        for i in range(n_vars):
            prod = v_mon[:i] + (v_mon[i] + 1,) + v_mon[i + 1:]
            if prod in b_set:
                in_count += 1
        if in_count != 0 and in_count != n_vars:
            return False
    return True


def check_two_sided_four_piece_bound_predicate(e_left, e_right, proposed_bound):
    """Check whether proposed_bound dominates all four folded pieces {0, e_right, e_left, e_left+e_right}."""
    four_pieces = [Fraction(0), e_right, e_left, e_left + e_right]
    return all(proposed_bound >= piece for piece in four_pieces)


def check_common_zero_column_predicate(cost_rows):
    cols = len(cost_rows[0])
    for c in range(cols):
        if all(row[c] == 0 for row in cost_rows):
            return True
    return False


def check_pure_tier_dag_predicate(dep_edges, node_tiers, target_node):
    """Verify no excluded tier enters target_node transitively."""
    excluded = {"Tier(c1)", "Tier(c2)", "Pathway2", "Tier(c-SA)"}
    visited = set()
    stack = [target_node]
    while stack:
        cur = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        if node_tiers[cur] in excluded:
            return False, cur
        for prereq in dep_edges.get(cur, []):
            stack.append(prereq)
    return True, "clean"


def compute_t_eta_walsh_transform(eta_val, x_bit, y_bit):
    """Exact unnormalized 2-bit Walsh transform of T_eta(a, b) on 1-bit domain."""
    z_bit = x_bit ^ y_bit
    table = [
        [
            (Fraction(compute_walsh_entry(a, z_bit)) + (eta_val if a == x_bit else Fraction(0)))
            * (Fraction(compute_walsh_entry(b, z_bit)) + (eta_val if b == y_bit else Fraction(0)))
            for b in range(2)
        ]
        for a in range(2)
    ]
    w_hat = [[Fraction(0) for _ in range(2)] for _ in range(2)]
    for u in range(2):
        for v in range(2):
            acc = Fraction(0)
            for a in range(2):
                for b in range(2):
                    acc += table[a][b] * compute_walsh_entry(a, u) * compute_walsh_entry(b, v)
            # Also check closed formula (2[u=z] + eta H_1(u,x))(2[v=z] + eta H_1(v,y))
            closed = (
                (Fraction(2) if u == z_bit else Fraction(0)) + eta_val * compute_walsh_entry(u, x_bit)
            ) * (
                (Fraction(2) if v == z_bit else Fraction(0)) + eta_val * compute_walsh_entry(v, y_bit)
            )
            assert acc == closed
            w_hat[u][v] = acc
    return w_hat


def check_t_eta_support_preserved_predicate(eta_val):
    """Check whether total support across all 4 (x, y) pairs stays equal to 4."""
    total_support = 0
    for x_bit in range(2):
        for y_bit in range(2):
            z_bit = x_bit ^ y_bit
            w_hat = compute_t_eta_walsh_transform(eta_val, x_bit, y_bit)
            max_abs = abs(w_hat[z_bit][z_bit])
            for u in range(2):
                for v in range(2):
                    if w_hat[u][v] != 0:
                        total_support += 1
                    if (u, v) != (z_bit, z_bit):
                        assert abs(w_hat[u][v]) < max_abs
    return total_support == 4, total_support


def check_rank_of_gauged_walsh_predicate(m_bits, expected_rank):
    """Build diag(1+x) H_m diag(2+y) and check its exact rank against expected_rank."""
    size = 1 << m_bits
    mat = [
        [Fraction((1 + x) * (2 + y) * compute_walsh_entry(x, y)) for y in range(size)]
        for x in range(size)
    ]
    rk, _, _ = compute_rref_and_rank(mat)
    return rk == expected_rank, rk


def verify_boundary_controls_and_negative_controls():
    results = []

    def record_control(name, valid_ok, mutated_ok):
        assert valid_ok is True, "Valid fixture failed for " + name
        assert mutated_ok is False, "Mutated fixture was NOT rejected for " + name
        results.append(name)

    # NC1a: Discarded output row with old area on first-row-ones table (W18-02 review defect!)
    ok_valid, _ = check_section13_disjoint_reading_predicate(
        4, 8, 2, 4, 1, Fraction(8), [[Fraction(2)] for _ in range(4)], 1, Fraction(1), area_height_used=1
    )
    ok_mut, reason_1a = check_section13_disjoint_reading_predicate(
        4, 8, 2, 4, 1, Fraction(8), [[Fraction(2)] for _ in range(4)], 1, Fraction(1), area_height_used=4
    )
    assert reason_1a == "first_inequality_failed"
    record_control("NC1a_discarded_row_old_area_first_row_ones", ok_valid, ok_mut)

    # NC1b: Discarded output row with old area on strict Walsh panel (review note!)
    ok_valid, _ = check_section13_disjoint_reading_predicate(
        4, 8, 2, 4, 1, Fraction(32), [[Fraction(2)] for _ in range(4)], 1, Fraction(1), area_height_used=1
    )
    ok_mut, reason_1b = check_section13_disjoint_reading_predicate(
        4, 8, 2, 4, 1, Fraction(32), [[Fraction(2)] for _ in range(4)], 1, Fraction(1), area_height_used=4
    )
    assert reason_1b == "first_inequality_failed"
    record_control("NC1b_discarded_row_old_area_strict_walsh", ok_valid, ok_mut)

    # NC2: Singular evaluation matrix E (perturbed H_2 passes on {1, x_0^2}; unperturbed H_2 is singular)
    col_roots = [(Fraction(-1), Fraction(-7)), (Fraction(-3), Fraction(-17)),
                 (Fraction(-5), Fraction(-11)), (Fraction(-13), Fraction(-29))]
    row_roots = [(Fraction(-2), Fraction(-31)), (Fraction(-19), Fraction(-23)),
                 (Fraction(-8), Fraction(-37)), (Fraction(-9), Fraction(-4))]
    h2 = [[Fraction(compute_walsh_entry(x, y)) for y in range(4)] for x in range(4)]
    x_pert = build_perturbed_table(h2, col_roots, row_roots, Fraction(1))
    e_pert_1x2 = build_eval_matrix([(x_pert[0][0],), (x_pert[0][1],)], [(0,), (2,)])
    e_raw_1x2 = build_eval_matrix([(h2[0][0],), (h2[0][1],)], [(0,), (2,)])
    record_control(
        "NC2_singular_evaluation_E",
        compute_det_exact(e_pert_1x2) != 0,
        compute_det_exact(e_raw_1x2) != 0,
    )

    # NC3: One independently conjugated border operator (unrelated conjugator E_0 != E)
    y_stair = [
        [Fraction(compute_walsh_entry(1 << i, c)) * Fraction((c + 1) ** (i + 1)) for c in range(4)]
        for i in range(3)
    ]
    basis_stair = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
    pts_stair = [[y_stair[i][c] for i in range(3)] for c in range(4)]
    e_shared = build_eval_matrix(pts_stair, basis_stair)
    e_shared_inv = compute_mat_inverse(e_shared)
    a_shared = [
        compute_mat_mul(
            compute_mat_mul(
                e_shared_inv,
                [[y_stair[i][c] if c == r else Fraction(0) for c in range(4)] for r in range(4)],
            ),
            e_shared,
        )
        for i in range(3)
    ]
    ok_valid, _ = check_reduction_operator_identities_predicate(y_stair, basis_stair, e_shared, a_shared)
    # Build unrelated conjugator E_alt differing from E_shared
    e_alt = [row[:] for row in e_shared]
    e_alt[0][1] += Fraction(1)
    e_alt_inv = compute_mat_inverse(e_alt)
    a_bad_0 = compute_mat_mul(
        compute_mat_mul(
            e_alt_inv,
            [[y_stair[0][c] if c == r else Fraction(0) for c in range(4)] for r in range(4)],
        ),
        e_alt,
    )
    # Confirm independently conjugated operator also fails commutation [a_bad_0, a_shared[1]] != 0
    assert compute_mat_mul(a_bad_0, a_shared[1]) != compute_mat_mul(a_shared[1], a_bad_0)
    ok_mut, reason_nc3 = check_reduction_operator_identities_predicate(
        y_stair, basis_stair, e_shared, [a_bad_0, a_shared[1], a_shared[2]]
    )
    assert reason_nc3 == "eval_intertwining_failed"
    record_control("NC3_independently_conjugated_border_operator", ok_valid, ok_mut)

    # NC4: Clearing rational denominators misstated as degree r = 1 instead of r = 15 (256 > 155)
    record_control(
        "NC4_compression_false_degree_1_vs_15",
        check_compression_bound_predicate(16, 16, 31, 15),
        check_compression_bound_predicate(16, 16, 31, 1),
    )

    # NC5: Evaluated quotient rank (8) substituted for formal dimension (36) on H_3 (64 > 32)
    record_control(
        "NC5_quotient_rank_substituting_formal_dim",
        check_compression_bound_predicate(8, 8, 36, 1),
        check_compression_bound_predicate(8, 8, 8, 1),
    )

    # NC6: Removing exponent 16 from U_+ before differentiation in (10)
    ok_valid, _ = verify_commutator_10_predicate(2, 16, 16, include_top_cap=True, include_both_bits=True)
    ok_mut, _ = verify_commutator_10_predicate(2, 16, 16, include_top_cap=False, include_both_bits=True)
    record_control("NC6_drop_cap16_before_derivative", ok_valid, ok_mut)

    # NC7: Dropping second value of bit wire in (10)
    ok_valid, _ = verify_commutator_10_predicate(4, 2, 2, include_top_cap=True, include_both_bits=True)
    ok_mut, _ = verify_commutator_10_predicate(4, 2, 2, include_top_cap=True, include_both_bits=False)
    record_control("NC7_drop_bit_wire_value_in_comm10", ok_valid, ok_mut)

    # NC8: Dropping second coupling term in actual 256-entry opposite-orientation reader (4)
    def check_coupled_reader_256_predicate(num_terms_kept):
        l_mats = {}
        r_mats = {}
        for i in range(2):
            for j in range(2):
                for nu in range(2):
                    l_mats[(i, j, nu)] = [
                        [Fraction(1 + i + j) if (u == nu and s == nu) else Fraction(0) for s in range(2)]
                        for u in range(2)
                    ]
                    r_mats[(i, j, nu)] = [
                        [Fraction(2 + i + 2 * j) if (v == nu and z == nu) else Fraction(0) for z in range(2)]
                        for v in range(2)
                    ]
        mismatches = 0
        for i in range(2):
            for i_p in range(2):
                for j in range(2):
                    for j_p in range(2):
                        for u in range(2):
                            for v in range(2):
                                for s in range(2):
                                    for z in range(2):
                                        target = Fraction(0)
                                        built = Fraction(0)
                                        if i == i_p and j == j_p:
                                            for nu in range(2):
                                                target += l_mats[(i, j, nu)][u][s] * r_mats[(i, j, nu)][v][z]
                                            for nu in range(num_terms_kept):
                                                built += l_mats[(i, j, nu)][u][s] * r_mats[(i, j, nu)][v][z]
                                        if target != built:
                                            mismatches += 1
        return mismatches == 0

    record_control(
        "NC8_drop_second_coupling_term",
        check_coupled_reader_256_predicate(2),
        check_coupled_reader_256_predicate(1),
    )

    # NC9: Repeated denominator root across columns breaks distinct-roots predicate
    bad_col_roots = list(col_roots)
    bad_col_roots[1] = (Fraction(-1), Fraction(-17))
    record_control(
        "NC9_repeated_denominator_root",
        check_distinct_roots_predicate(col_roots),
        check_distinct_roots_predicate(bad_col_roots),
    )

    # NC10: Positive control table masquerading as strict Walsh signing
    ones4 = [[Fraction(1) for _ in range(4)] for _ in range(4)]
    x_pos = build_perturbed_table(ones4, col_roots, row_roots, Fraction(1))
    record_control(
        "NC10_positive_control_fails_walsh_signs",
        check_strict_walsh_signs_predicate(x_pert, 2),
        check_strict_walsh_signs_predicate(x_pos, 2),
    )

    # NC11: B10 positive rank-one multiplier preserves full Walsh rank 8 on H_3 (reject rank 1)
    ok_rk8, rk_val = check_rank_of_gauged_walsh_predicate(3, 8)
    ok_rk1, _ = check_rank_of_gauged_walsh_predicate(3, 1)
    assert rk_val == 8
    record_control("NC11_B10_rank_one_multiplier_preserves_full_rank", ok_rk8, ok_rk1)

    # NC12: B8 T_eta Fourier dominance fails unchanged-support test (support jumps 4 -> 16)
    ok_eta0, sup0 = check_t_eta_support_preserved_predicate(Fraction(0))
    ok_etahalf, sup_half = check_t_eta_support_preserved_predicate(Fraction(1, 2))
    assert sup0 == 4 and sup_half == 16
    record_control("NC12_B8_T_eta_support_expansion", ok_eta0, ok_etahalf)

    # NC13: B1 quantifier swap (common zero column exists vs only individual zeros)
    record_control(
        "NC13_B1_quantifier_swap_common_choice",
        check_common_zero_column_predicate([[0, 1], [0, 1]]),
        check_common_zero_column_predicate([[0, 1], [1, 0]]),
    )

    # NC14: B2 tier isolation (injecting Tier(c2) behind W17-02 transfer fails purity check)
    dep_clean = {
        "Theorem_U": ["Sec8_Comm", "W17_02_Transfer", "ETG_ATG_Base"],
        "Sec8_Comm": ["ETG_ATG_Base"],
        "W17_02_Transfer": ["ETG_ATG_Base"],
        "ETG_ATG_Base": [],
    }
    tiers_clean = {
        "Theorem_U": "Tier(a)/(b)",
        "Sec8_Comm": "Tier(a)/(b)",
        "W17_02_Transfer": "Tier(a)/(b)",
        "ETG_ATG_Base": "Tier(b)",
    }
    ok_clean, _ = check_pure_tier_dag_predicate(dep_clean, tiers_clean, "Theorem_U")
    dep_dirty = dict(dep_clean)
    dep_dirty["W17_02_Transfer"] = ["ETG_ATG_Base", "Injected_c2"]
    tiers_dirty = dict(tiers_clean)
    tiers_dirty["Injected_c2"] = "Tier(c2)"
    ok_dirty, _ = check_pure_tier_dag_predicate(dep_dirty, tiers_dirty, "Theorem_U")
    record_control("NC14_B2_tier_contamination_rejected", ok_clean, ok_dirty)

    # NC15: Mutating one entry of Z_i breaks degree-1 symmetry / single-slice recovery
    y_d1 = [
        [Fraction(compute_walsh_entry(1 << i, c)) * Fraction((c + 1) ** (5 ** i)) for c in range(8)]
        for i in range(3)
    ]
    g0_mons = [(3 * j, 0, 0) for j in range(2)]
    g1_mons = [
        (3 * j + (1 if k == 0 else 0), 1 if k == 1 else 0, 1 if k == 2 else 0)
        for j in range(2) for k in range(3)
    ]
    basis_d1 = g0_mons + g1_mons
    pts_d1 = [[y_d1[i][c] for i in range(3)] for c in range(8)]
    e_d1 = build_eval_matrix(pts_d1, basis_d1)
    e_d1_inv = compute_mat_inverse(e_d1)
    a_d1 = [
        compute_mat_mul(
            compute_mat_mul(e_d1_inv, [[y_d1[i][c] if c == r else Fraction(0) for c in range(8)] for r in range(8)]),
            e_d1,
        )
        for i in range(3)
    ]
    r0_d1 = [[a_d1[i][r][2:] for r in range(2)] for i in range(3)]
    z_d1 = [[a_d1[i][2 + r][2:] for r in range(6)] for i in range(3)]
    ok_valid, _ = check_deg1_block_symmetry_and_slice_predicate(z_d1, r0_d1, 3, 2)
    z_mut = [[row[:] for row in mat] for mat in z_d1]
    z_mut[0][0][1] += Fraction(1)
    ok_mut, _ = check_deg1_block_symmetry_and_slice_predicate(z_mut, r0_d1, 3, 2)
    record_control("NC15_deg1_mutated_Z_breaks_symmetry_and_slice", ok_valid, ok_mut)

    # NC16: Two-copy evaluation & normalization check on (1, z), z=1,2,3 (charge M_0*Q_0 = 36, not 9)
    def check_two_copy_eval_and_bill_predicate(billed_area):
        y_2x3 = [[Fraction(1), Fraction(1), Fraction(1)], [Fraction(1), Fraction(2), Fraction(3)]]
        m0_pairs = 2 * 2  # 4 ordered row pairs on two copies
        q0_pairs = 3 * 3  # 9 ordered col pairs on two copies
        selected_row_pairs = [(0, 0), (0, 1), (1, 1)]
        # Diagonal entries on common columns (c, c) for c = 0, 1, 2 form quadratic eval matrix E_2
        e2_mat = [
            [y_2x3[rp[0]][c] * y_2x3[rp[1]][c] for rp in selected_row_pairs]
            for c in range(3)
        ]
        e2_inv = compute_mat_inverse(e2_mat)
        # Verify E_2^{-1} diag(col_c) E_2 recovers standard basis on constant vector (1,1,1)
        ident3 = compute_mat_mul(e2_inv, e2_mat)
        for r in range(3):
            for c in range(3):
                assert ident3[r][c] == (Fraction(1) if r == c else Fraction(0))
        return billed_area >= m0_pairs * q0_pairs

    record_control(
        "NC16_undercharged_two_copy_normalization",
        check_two_copy_eval_and_bill_predicate(36),
        check_two_copy_eval_and_bill_predicate(9),
    )

    # NC17: Uniformly capped squarefree staircase (n=10, e=3, cap=1) violates clean-boundary & (B1-shift)
    # Valid clean-boundary fixtures: V_{<= 1} (n=3) and complete-block e=1 (n=3, B_0=2)
    assert check_clean_boundary_predicate(basis_d1, 3)
    sqfree_10_e3 = []
    for deg in range(4):
        for comb in itertools.combinations(range(10), deg):
            vec = [0] * 10
            for idx in comb:
                vec[idx] = 1
            sqfree_10_e3.append(tuple(vec))
    assert len(sqfree_10_e3) == 176
    # Verify exact rational violation of (B1-shift): log_2(46/176) > (3/5) log_2(10/176) > lambda log_2(10/176)
    assert (Fraction(46, 176) ** 5) > (Fraction(10, 176) ** 3)
    record_control(
        "NC17_capped_staircase_violates_clean_boundary",
        check_clean_boundary_predicate(basis_stair, 3),
        check_clean_boundary_predicate(sqfree_10_e3, 10),
    )

    # NC18: Two-sided four-piece folding requires max(0, E_L) + max(0, E_R), not naive E_L + E_R
    e_l_neg = Fraction(-10)
    e_r_pos = Fraction(4)
    true_max = max(Fraction(0), e_l_neg) + max(Fraction(0), e_r_pos)
    naive_sum = e_l_neg + e_r_pos
    record_control(
        "NC18_two_sided_naive_sum_vs_four_piece_max",
        check_two_sided_four_piece_bound_predicate(e_l_neg, e_r_pos, true_max),
        check_two_sided_four_piece_bound_predicate(e_l_neg, e_r_pos, naive_sum),
    )

    # NC19: 8-bit spanning group rejects duplicate basis element (rank drop 7) and zero element (XOR size 1)
    pool_8_set = {x for x in range(256) if (x & 3) != 3}
    valid_r1 = [(1 << j) ^ 16 for j in range(8) if j != 4] + [16 ^ 4 ^ 8] + [1, 33, 65, 129]
    # Replace last 4 with actual valid coset core avoiding XOR<=3
    used_tmp = set(valid_r1[:8]) | {1 << j for j in range(8)}
    valid_core_r1 = []
    for high in range(16):
        cand = (high << 4) | 1
        if cand == 0 or cand in used_tmp or cand not in pool_8_set:
            continue
        cur = valid_r1[:8] + valid_core_r1
        if all(cand != v for v in cur) and all((u ^ v) != cand for u, v in itertools.combinations(cur, 2)):
            valid_core_r1.append(cand)
            used_tmp.add(cand)
            if len(valid_core_r1) == 4:
                break
    valid_group_r1 = valid_r1[:8] + valid_core_r1
    dup_group_r1 = [(1 << j) ^ 16 for j in range(8) if j != 4] + [16 ^ 32] + valid_core_r1
    zero_group_r0 = [1 << j for j in range(8)] + [0, 48, 80, 144]
    assert not check_8bit_spanning_group_predicate(zero_group_r0, pool_8_set, require_xor_deg3=True)
    record_control(
        "NC19_8bit_group_rejects_duplicate_and_zero_xor",
        check_8bit_spanning_group_predicate(valid_group_r1, pool_8_set, require_xor_deg3=True),
        check_8bit_spanning_group_predicate(dup_group_r1, pool_8_set, require_xor_deg3=True),
    )

    return results


def main():
    r1 = verify_geometry_and_constants()
    r2 = verify_monomial_compression_and_ceilings()
    r3 = verify_both_commutators_and_evaluation_inverse()
    r4 = verify_perturbation_grid_and_disjoint_spanning()
    r5 = verify_section13_corrected_and_row_deletion()
    r6 = verify_vanishing_ideal_reduction_and_border_split()
    nc_list = verify_boundary_controls_and_negative_controls()

    print("PHASE16_W19_LANE03_VERIFICATION_OK")
    print("1_geometry_constants:",
          "w=" + str(r1["w_test"]),
          "r_u=" + str(r1["r_u"]),
          "s_minus=" + str(r1["s_minus"]),
          "s_plus=" + str(r1["s_plus"]),
          "r_g=" + str(r1["r_g"]),
          "s_minus_g=" + str(r1["s_minus_g"]),
          "s_plus_g=" + str(r1["s_plus_g"]),
          "loss_U=" + str(r1["loss_U"]),
          "loss_disjoint=" + str(r1["loss_disjoint"]))
    print("2_compression_ceilings:",
          "pairs=" + str(r2["compression_pairs"]),
          "deg1_input_checks=" + str(r2["deg1_input_bound_checked"]),
          "binom_checks=" + str(r2["binom_ceiling_checks"]),
          "coupled_entries=" + str(r2["coupled_entries"]))
    print("3_commutators_inverse:",
          "weyl_checked=" + str(r3["weyl_checked"]),
          "comm10_counts=" + str(r3["comm10_counts"]),
          "cap16_inverse_ok=" + str(r3["cap16_inverse_ok"]))
    print("4_perturbation_grid:",
          "minors_walsh=" + str(r4["minors_walsh"]),
          "minors_pos=" + str(r4["minors_pos"]),
          "rank_pairs_z1=" + str(r4["rank_pairs_z1"]),
          "rank_pairs_z2=" + str(r4["rank_pairs_z2"]),
          "core_checked=" + str(r4["core_checked"]),
          "grid_entries=" + str(r4["grid_entries"]))
    print("5_section13_corrected:",
          "valid_fixtures=" + str(r5["section13_valid_fixtures"]))
    print("6_vanishing_ideal_reduction:",
          "stair_border_polys=" + str(r6["stair_border_polys"]),
          "stair_border_rank=" + str(r6["stair_border_rank"]),
          "deg1_comm_ranks=" + str(r6["deg1_comm_ranks"]),
          "deg1_concat_ranks=" + str(r6["deg1_concat_ranks"]),
          "e2_recovery_ranks=" + str(r6["e2_recovery_ranks"]),
          "staircase_ceiling_checks=" + str(r6["staircase_ceiling_checks"]))
    print("7_negative_controls_rejected:", len(nc_list))
    for name in nc_list:
        print("  REJECTED_AS_EXPECTED:", name)


if __name__ == "__main__":
    main()
