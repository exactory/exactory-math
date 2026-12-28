#!/usr/bin/env python3
"""Exact stdlib verifier for Phase 16 Wave 20 Lane 05 (W20-05).

Pure integer and fractions.Fraction arithmetic only.
Compatible with Python 3.9.6 (/usr/bin/python3 -B) and
Python 3.12.8 (/opt/homebrew/bin/python3.12 -B).
"""

from fractions import Fraction
import itertools


def compute_parity_sign(n):
    """Return (-1)^n for any integer n without negative-exponent powers."""
    return 1 - 2 * (n % 2)


def compute_popcount(n):
    """Count 1-bits of nonnegative integer n without int.bit_count()."""
    if n < 0:
        raise ValueError("popcount requires nonnegative integer")
    count = 0
    val = n
    while val:
        val &= val - 1
        count += 1
    return count


def compute_walsh_entry(x, y):
    """Return H_m(x, y) = (-1)^(x . y) as +1 or -1."""
    return compute_parity_sign(compute_popcount(x & y))


def build_walsh_matrix(m):
    """Return N by N Walsh-Hadamard matrix H_m with exact Fraction entries."""
    size = 1 << m
    return [
        [Fraction(compute_walsh_entry(x, y)) for y in range(size)]
        for x in range(size)
    ]


def eval_lambda_cubic(x):
    """Evaluate f(x) = 8 x^3 + 4 x^2 - 4 x - 1 exactly."""
    return 8 * (x ** 3) + 4 * (x ** 2) - 4 * x - 1


def eval_lambda_cubic_deriv(x):
    """Evaluate f'(x) = 4 (6 x^2 + 2 x - 1) exactly."""
    return 4 * (6 * (x ** 2) + 2 * x - 1)


def enclose_ln2(num_terms):
    """Return rigorous (lo, hi) Fraction interval for ln(2).

    Uses ln(2) = 2 * sum_{j=0}^{infty} (1 / ((2 j + 1) * 3^(2 j + 1)))
    with positive terms and geometric tail bound at ratio 1/9.
    """
    if num_terms < 1:
        raise ValueError("num_terms must be at least 1")
    partial = Fraction(0)
    pow3 = 3
    for j in range(num_terms):
        denom = (2 * j + 1) * pow3
        partial += Fraction(2, denom)
        pow3 *= 9
    # Tail = 2 * sum_{j>=num_terms} 1 / ((2 j + 1) * 3^(2 j + 1))
    # Bounded above by (2 / ((2*num_terms + 1) * 3^(2*num_terms + 1))) * (1 / (1 - 1/9))
    tail_first = Fraction(2, (2 * num_terms + 1) * pow3)
    tail_upper = tail_first * Fraction(9, 8)
    return partial, partial + tail_upper


def check_decay_exponent(gamma, lambda_lo, lambda_hi):
    """Check strictly that gamma < lambda / 2 using conservative interval endpoints."""
    half_lo = lambda_lo * Fraction(1, 2)
    half_hi = lambda_hi * Fraction(1, 2)
    if gamma < half_lo:
        return True, half_lo - gamma, "certified_below_lambda_over_2"
    if gamma >= half_hi:
        return False, half_hi - gamma, "exceeds_or_equals_lambda_over_2"
    return False, Fraction(0), "unresolved_interval_overlap"


# ---------------------------------------------------------------------------
# Exact multivariate polynomial engine over Q in N^2 matrix entries
# A polynomial is dict[tuple[tuple[int, int], ...], Fraction], sorted var indices.
# ---------------------------------------------------------------------------


def make_const_poly(val):
    """Return constant multivariate polynomial."""
    fval = Fraction(val)
    if fval == 0:
        return {}
    return {(): fval}


def make_var_poly(var_idx, coeff=1):
    """Return single-variable monomial coeff * T_{var_idx}."""
    fval = Fraction(coeff)
    if fval == 0:
        return {}
    return {((var_idx, 1),): fval}


def add_poly(p, q):
    """Return exact sum p + q."""
    res = dict(p)
    for mon, coeff in q.items():
        new_c = res.get(mon, Fraction(0)) + coeff
        if new_c == 0:
            if mon in res:
                del res[mon]
        else:
            res[mon] = new_c
    return res


def scale_poly(p, scalar):
    """Return exact scalar multiple scalar * p."""
    s = Fraction(scalar)
    if s == 0:
        return {}
    return {mon: coeff * s for mon, coeff in p.items()}


def sub_poly(p, q):
    """Return exact difference p - q."""
    return add_poly(p, scale_poly(q, -1))


def multiply_monomials(m1, m2):
    """Multiply two sorted sparse exponent tuples."""
    counts = dict(m1)
    for var_idx, exp in m2:
        counts[var_idx] = counts.get(var_idx, 0) + exp
    return tuple(sorted(counts.items()))


def mul_poly(p, q):
    """Return exact product p * q."""
    if not p or not q:
        return {}
    res = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            mon = multiply_monomials(m1, m2)
            new_c = res.get(mon, Fraction(0)) + c1 * c2
            if new_c == 0:
                if mon in res:
                    del res[mon]
            else:
                res[mon] = new_c
    return res


def pow_poly(p, exp):
    """Return exact integer power p^exp for exp >= 0."""
    if exp < 0:
        raise ValueError("polynomial exponent must be nonnegative")
    res = make_const_poly(1)
    base = p
    e = exp
    while e > 0:
        if e % 2 == 1:
            res = mul_poly(res, base)
        e //= 2
        if e > 0:
            base = mul_poly(base, base)
    return res


def eval_poly(p, flat_vals):
    """Evaluate multivariate polynomial p at flat sequence flat_vals."""
    total = Fraction(0)
    for mon, coeff in p.items():
        term = coeff
        for var_idx, exp in mon:
            term *= flat_vals[var_idx] ** exp
        total += term
    return total


def flatten_matrix(mat):
    """Flatten row-major matrix into list of Fraction."""
    out = []
    for row in mat:
        for val in row:
            out.append(Fraction(val))
    return out


def translate_poly(p, flat_x0):
    """Return exact translated polynomial tilde_F(Z) = F(X_0 + Z)."""
    res = {}
    for mon, coeff in p.items():
        term_poly = make_const_poly(coeff)
        for var_idx, exp in mon:
            lin = add_poly(make_const_poly(flat_x0[var_idx]), make_var_poly(var_idx))
            term_poly = mul_poly(term_poly, pow_poly(lin, exp))
        res = add_poly(res, term_poly)
    return res


def compute_monomial_degree(mon):
    """Return total degree of sparse monomial tuple."""
    deg = 0
    for _, exp in mon:
        deg += exp
    return deg


def extract_lowest_homogeneous(translated_poly):
    """Return (order_e, F_e) for nonzero translated polynomial."""
    if not translated_poly:
        return None, {}
    min_deg = min(compute_monomial_degree(mon) for mon in translated_poly)
    lowest = {
        mon: coeff
        for mon, coeff in translated_poly.items()
        if compute_monomial_degree(mon) == min_deg
    }
    return min_deg, lowest


def compute_gradient_at_point(p, flat_x0):
    """Compute exact gradient nabla F(X_0) as list of Fraction."""
    nvars = len(flat_x0)
    grad = [Fraction(0) for _ in range(nvars)]
    for mon, coeff in p.items():
        mon_dict = dict(mon)
        for var_idx, exp in mon:
            term = coeff * exp * (flat_x0[var_idx] ** (exp - 1))
            for other_idx, other_exp in mon_dict.items():
                if other_idx != var_idx:
                    term *= flat_x0[other_idx] ** other_exp
            grad[var_idx] += term
    return grad


def multiply_matrices(a_mat, b_mat):
    """Exact matrix product A * B over Fraction."""
    rows = len(a_mat)
    inner = len(a_mat[0])
    cols = len(b_mat[0])
    out = [[Fraction(0) for _ in range(cols)] for _ in range(rows)]
    for i in range(rows):
        for k in range(inner):
            aik = a_mat[i][k]
            if aik != 0:
                for j in range(cols):
                    out[i][j] += aik * b_mat[k][j]
    return out


def transpose_matrix(mat):
    """Return exact transpose of mat."""
    rows = len(mat)
    cols = len(mat[0])
    return [[mat[i][j] for i in range(rows)] for j in range(cols)]


def add_scaled_matrix(x0, delta, t_val):
    """Return X_0 + t * delta over Fraction."""
    t_f = Fraction(t_val)
    rows = len(x0)
    cols = len(x0[0])
    return [
        [x0[i][j] + t_f * delta[i][j] for j in range(cols)]
        for i in range(rows)
    ]


def compose_univariate_in_t(poly_t_mat, x0, delta):
    """Compute exact univariate polynomial p(t) = F(X_0 + t * delta) as dict[deg, Fraction]."""
    flat_x0 = flatten_matrix(x0)
    flat_d = flatten_matrix(delta)
    res = {}
    for mon, coeff in poly_t_mat.items():
        cur = {0: coeff}
        for var_idx, exp in mon:
            x_val = flat_x0[var_idx]
            d_val = flat_d[var_idx]
            lin = {}
            if x_val != 0:
                lin[0] = x_val
            if d_val != 0:
                lin[1] = d_val
            # Multiply cur by lin^exp
            for _ in range(exp):
                nxt = {}
                for k1, v1 in cur.items():
                    for k2, v2 in lin.items():
                        deg = k1 + k2
                        nv = nxt.get(deg, Fraction(0)) + v1 * v2
                        if nv == 0:
                            if deg in nxt:
                                del nxt[deg]
                        else:
                            nxt[deg] = nv
                cur = nxt
                if not cur:
                    break
        for deg, val in cur.items():
            nv = res.get(deg, Fraction(0)) + val
            if nv == 0:
                if deg in res:
                    del res[deg]
            else:
                res[deg] = nv
    return res


def eval_univariate_poly(upoly, t_val):
    """Evaluate univariate polynomial dict[deg, Fraction] at t_val."""
    t_f = Fraction(t_val)
    total = Fraction(0)
    for deg, coeff in upoly.items():
        total += coeff * (t_f ** deg)
    return total


def compute_cauchy_root_radius(upoly):
    """Return (order, radius_or_none) where p(t) != 0 on 0 < |t| < radius.

    Returns (None, Fraction(0)) if upoly is identically zero.
    Returns (order, None) if upoly is a single nonzero monomial (infinite radius).
    """
    if not upoly:
        return None, Fraction(0)
    order = min(upoly.keys())
    c0_abs = abs(upoly[order])
    higher = [abs(v) for k, v in upoly.items() if k > order]
    if not higher:
        return order, None
    max_hi = max(higher)
    return order, c0_abs / (c0_abs + max_hi)


def compute_sign_margin_radius(x0, h_mat, delta):
    """Return (min_margin, max_delta, t_sign_or_none) for strict Walsh sign preservation."""
    rows = len(x0)
    cols = len(x0[0])
    min_margin = None
    max_delta = Fraction(0)
    for i in range(rows):
        for j in range(cols):
            signed_val = h_mat[i][j] * x0[i][j]
            if min_margin is None or signed_val < min_margin:
                min_margin = signed_val
            d_abs = abs(delta[i][j])
            if d_abs > max_delta:
                max_delta = d_abs
    if min_margin is None or min_margin <= 0:
        return min_margin, max_delta, Fraction(0)
    if max_delta == 0:
        return min_margin, max_delta, None
    return min_margin, max_delta, min_margin / max_delta


def check_strict_walsh_orthant(x_mat, h_mat):
    """Check whether X odot H > 0 entrywise strictly."""
    rows = len(x_mat)
    cols = len(x_mat[0])
    for i in range(rows):
        for j in range(cols):
            if h_mat[i][j] * x_mat[i][j] <= 0:
                return False, "sign_violation_at_%d_%d" % (i, j)
    return True, "strict_walsh_ok"


def check_minor_escape(x0, h_mat, u_mat, v_mat, t_val, row_ids, col_ids):
    """Verify rank-s update preserves strict Walsh signs and makes det(X'[row_ids, col_ids]) != 0."""
    delta = multiply_matrices(u_mat, transpose_matrix(v_mat))
    x_prime = add_scaled_matrix(x0, delta, t_val)
    ok_sign, sign_msg = check_strict_walsh_orthant(x_prime, h_mat)
    if not ok_sign:
        return False, Fraction(0), "sign_crossed:" + sign_msg
    sub = [[x_prime[r][c] for c in col_ids] for r in row_ids]
    det_val = compute_exact_det(sub)
    if det_val == 0:
        return False, det_val, "minor_vanished"
    return True, det_val, "minor_escaped"


def check_simultaneous_escape(x0, h_mat, u_mat, v_mat, t_val, forbidden_polys):
    """Real checker: verify rank-s update preserves strict Walsh signs and escapes all polys."""
    delta = multiply_matrices(u_mat, transpose_matrix(v_mat))
    x_prime = add_scaled_matrix(x0, delta, t_val)
    ok_sign, sign_msg = check_strict_walsh_orthant(x_prime, h_mat)
    if not ok_sign:
        return False, "sign_crossed:" + sign_msg
    flat_xp = flatten_matrix(x_prime)
    for idx, poly in enumerate(forbidden_polys):
        val = eval_poly(poly, flat_xp)
        if val == 0:
            return False, "poly_vanished_idx_%d" % idx
    return True, "escape_ok"


# ---------------------------------------------------------------------------
# Exact linear algebra: determinant, rank, normal form, linear solve
# ---------------------------------------------------------------------------


def compute_exact_det(mat):
    """Compute exact determinant of square Fraction matrix by Gaussian elimination."""
    n = len(mat)
    a = [[Fraction(mat[i][j]) for j in range(n)] for i in range(n)]
    sign = 1
    det = Fraction(1)
    for col in range(n):
        piv = None
        for r in range(col, n):
            if a[r][col] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != col:
            a[col], a[piv] = a[piv], a[col]
            sign = -sign
        piv_val = a[col][col]
        det *= piv_val
        for r in range(col + 1, n):
            if a[r][col] != 0:
                factor = a[r][col] / piv_val
                for c in range(col + 1, n):
                    a[r][c] -= factor * a[col][c]
                a[r][col] = Fraction(0)
    return det * sign


def compute_exact_rank(mat):
    """Compute exact rank of rectangular Fraction matrix."""
    rows = len(mat)
    if rows == 0:
        return 0
    cols = len(mat[0])
    a = [[Fraction(mat[i][j]) for j in range(cols)] for i in range(rows)]
    rank = 0
    for col in range(cols):
        piv = None
        for r in range(rank, rows):
            if a[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        a[rank], a[piv] = a[piv], a[rank]
        piv_val = a[rank][col]
        for c in range(col, cols):
            a[rank][c] = a[rank][c] / piv_val
        for r in range(rows):
            if r != rank and a[r][col] != 0:
                factor = a[r][col]
                for c in range(col, cols):
                    a[r][c] -= factor * a[rank][c]
        rank += 1
        if rank == rows:
            break
    return rank


def compute_rank_normal_form(mat):
    """Return (r0, P, Q) with P, Q invertible such that P * mat * Q = diag(I_r0, 0)."""
    q = len(mat)
    a = [[Fraction(mat[i][j]) for j in range(q)] for i in range(q)]
    p_mat = [[Fraction(1 if i == j else 0) for j in range(q)] for i in range(q)]
    q_mat = [[Fraction(1 if i == j else 0) for j in range(q)] for i in range(q)]
    r0 = 0
    for step in range(q):
        piv_r = None
        piv_c = None
        for i in range(r0, q):
            for j in range(r0, q):
                if a[i][j] != 0:
                    piv_r, piv_c = i, j
                    break
            if piv_r is not None:
                break
        if piv_r is None:
            break
        if piv_r != r0:
            a[r0], a[piv_r] = a[piv_r], a[r0]
            p_mat[r0], p_mat[piv_r] = p_mat[piv_r], p_mat[r0]
        if piv_c != r0:
            for i in range(q):
                a[i][r0], a[i][piv_c] = a[i][piv_c], a[i][r0]
                q_mat[i][r0], q_mat[i][piv_c] = q_mat[i][piv_c], q_mat[i][r0]
        piv_val = a[r0][r0]
        for j in range(q):
            a[r0][j] = a[r0][j] / piv_val
            p_mat[r0][j] = p_mat[r0][j] / piv_val
        # Eliminate column r0 below and above
        for i in range(q):
            if i != r0 and a[i][r0] != 0:
                fac = a[i][r0]
                for j in range(q):
                    a[i][j] -= fac * a[r0][j]
                    p_mat[i][j] -= fac * p_mat[r0][j]
        # Eliminate row r0 to the right
        for j in range(q):
            if j != r0 and a[r0][j] != 0:
                fac = a[r0][j]
                for i in range(q):
                    a[i][j] -= fac * a[i][r0]
                    q_mat[i][j] -= fac * q_mat[i][r0]
        r0 += 1
    return r0, p_mat, q_mat


def solve_linear_system(a_mat, b_vec):
    """Solve square invertible Fraction linear system A x = b exactly."""
    n = len(a_mat)
    aug = [[Fraction(a_mat[i][j]) for j in range(n)] + [Fraction(b_vec[i])] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if aug[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular linear system")
        aug[col], aug[piv] = aug[piv], aug[col]
        piv_val = aug[col][col]
        for c in range(col, n + 1):
            aug[col][c] = aug[col][c] / piv_val
        for r in range(n):
            if r != col and aug[r][col] != 0:
                fac = aug[r][col]
                for c in range(col, n + 1):
                    aug[r][c] -= fac * aug[col][c]
    return [aug[i][n] for i in range(n)]


def build_minor_poly(size_n, row_ids, col_ids):
    """Build exact multivariate polynomial det(T[row_ids, col_ids])."""
    q = len(row_ids)
    assert q == len(col_ids)
    poly = {}
    for perm in itertools.permutations(range(q)):
        # Compute permutation sign via inversion count
        inv = 0
        for i in range(q):
            for j in range(i + 1, q):
                if perm[i] > perm[j]:
                    inv += 1
        sgn = compute_parity_sign(inv)
        term = make_const_poly(sgn)
        for i in range(q):
            var_idx = row_ids[i] * size_n + col_ids[perm[i]]
            term = mul_poly(term, make_var_poly(var_idx))
        poly = add_poly(poly, term)
    return poly


def build_translated_minor_poly(size_n, row_ids, col_ids, x0):
    """Build exact multivariate polynomial det((T - X_0)[row_ids, col_ids])."""
    q = len(row_ids)
    assert q == len(col_ids)
    poly = {}
    for perm in itertools.permutations(range(q)):
        inv = 0
        for i in range(q):
            for j in range(i + 1, q):
                if perm[i] > perm[j]:
                    inv += 1
        sgn = compute_parity_sign(inv)
        term = make_const_poly(sgn)
        for i in range(q):
            r = row_ids[i]
            c = col_ids[perm[i]]
            var_idx = r * size_n + c
            entry_poly = sub_poly(make_var_poly(var_idx), make_const_poly(x0[r][c]))
            term = mul_poly(term, entry_poly)
        poly = add_poly(poly, term)
    return poly


def build_cross_ratio_binomial(size_n, x_idx, y_idx, x0):
    """Build P_{x, y}(T) = T_{x, y} T_{0, 0} - kappa_{x, y}(X_0) T_{x, 0} T_{0, y}."""
    kappa = (x0[x_idx][y_idx] * x0[0][0]) / (x0[x_idx][0] * x0[0][y_idx])
    t_xy = make_var_poly(x_idx * size_n + y_idx)
    t_00 = make_var_poly(0)
    t_x0 = make_var_poly(x_idx * size_n + 0)
    t_0y = make_var_poly(y_idx)
    return sub_poly(mul_poly(t_xy, t_00), scale_poly(mul_poly(t_x0, t_0y), kappa))


def build_cusp_polynomial(size_n, e1, e2, x0, sigma):
    """Build multihomogeneous cusp polynomial C(T) of V_cusp(X_0)."""
    p_11 = build_cross_ratio_binomial(size_n, e1, e1, x0)
    p_12 = build_cross_ratio_binomial(size_n, e1, e2, x0)
    t_e1_0 = make_var_poly(e1 * size_n + 0)
    t_0_e1 = make_var_poly(e1)
    t_0_e2 = make_var_poly(e2)
    left = mul_poly(mul_poly(t_e1_0, pow_poly(t_0_e2, 3)), pow_poly(p_11, 2))
    right = scale_poly(mul_poly(pow_poly(t_0_e1, 2), pow_poly(p_12, 3)), sigma)
    return sub_poly(left, right)


def build_smooth_comb_polynomial(size_n, c1, c2, x0, a1, a2):
    """Build multihomogeneous P_comb(T) for smooth non-rigid variety V_smooth(X_0).

    Requires c1 = (r1, k1), c2 = (r2, k2) with r1 == r2 (or general multidegree clearing).
    For c1 = (e1, e1), c2 = (e1, e2):
      P_comb(T) = (a1 / kappa_1) T_{0, e2} P_{c1}(T) + (a2 / kappa_2) T_{0, e1} P_{c2}(T).
    For c1 = (e1, e1), c2 = (e2, e1):
      P_comb(T) = (a1 / kappa_1) T_{e2, 0} P_{c1}(T) + (a2 / kappa_2) T_{e1, 0} P_{c2}(T).
    """
    r1, k1 = c1
    r2, k2 = c2
    p1 = build_cross_ratio_binomial(size_n, r1, k1, x0)
    p2 = build_cross_ratio_binomial(size_n, r2, k2, x0)
    kap1 = (x0[r1][k1] * x0[0][0]) / (x0[r1][0] * x0[0][k1])
    kap2 = (x0[r2][k2] * x0[0][0]) / (x0[r2][0] * x0[0][k2])
    if r1 == r2:
        t_0_k2 = make_var_poly(k2)
        t_0_k1 = make_var_poly(k1)
        term1 = scale_poly(mul_poly(t_0_k2, p1), a1 / kap1)
        term2 = scale_poly(mul_poly(t_0_k1, p2), a2 / kap2)
        return add_poly(term1, term2)
    if k1 == k2:
        t_r2_0 = make_var_poly(r2 * size_n)
        t_r1_0 = make_var_poly(r1 * size_n)
        term1 = scale_poly(mul_poly(t_r2_0, p1), a1 / kap1)
        term2 = scale_poly(mul_poly(t_r1_0, p2), a2 / kap2)
        return add_poly(term1, term2)
    raise ValueError("c1 and c2 must share a row or column for 3-factor multihomogeneity")


def check_multihomogeneity(poly, size_n):
    """Return (is_multihom, row_degrees, col_degrees) for polynomial in size_n^2 vars."""
    if not poly:
        return True, [0] * size_n, [0] * size_n
    first_row = None
    first_col = None
    for mon in poly:
        rdeg = [0] * size_n
        cdeg = [0] * size_n
        for var_idx, exp in mon:
            rdeg[var_idx // size_n] += exp
            cdeg[var_idx % size_n] += exp
        if first_row is None:
            first_row = rdeg
            first_col = cdeg
        elif rdeg != first_row or cdeg != first_col:
            return False, first_row, first_col
    return True, first_row, first_col


def build_support_rank_factors(lowest_poly, size_n, s_rank):
    """Implement Theorem 3.1 item 1 constructively: restrict to support S of one nonzero monomial.

    Returns (U, V, witness_val) with U, V of shape size_n x s_rank and lowest_poly(U V^T) != 0.
    """
    mon = sorted(lowest_poly.keys())[0]
    supp = [var_idx for var_idx, _ in mon]
    q = len(supp)
    if q > s_rank:
        raise ValueError("monomial support exceeds rank budget s")
    e_deg = compute_monomial_degree(mon)
    # Search finite grid {1, ..., e_deg + 1}^q (guaranteed nonzero point by degree bound)
    grid_vals = [Fraction(v) for v in range(1, e_deg + 2)]
    for vals in itertools.product(grid_vals, repeat=q):
        u_mat = [[Fraction(0) for _ in range(s_rank)] for _ in range(size_n)]
        v_mat = [[Fraction(0) for _ in range(s_rank)] for _ in range(size_n)]
        for col_idx, var_idx in enumerate(supp):
            r = var_idx // size_n
            c = var_idx % size_n
            u_mat[r][col_idx] = vals[col_idx]
            v_mat[c][col_idx] = Fraction(1)
        z_mat = multiply_matrices(u_mat, transpose_matrix(v_mat))
        ev = eval_poly(lowest_poly, flatten_matrix(z_mat))
        if ev != 0:
            return u_mat, v_mat, ev
    raise AssertionError("support restriction failed to find nonzero point")


def check_radical_separation(u_val, v_val, w_val):
    """Verify strictly sqrt(u) > sqrt(v) + sqrt(w) via exact rational inequalities."""
    if u_val <= 0 or v_val < 0 or w_val < 0:
        return False, Fraction(0), "nonpositive_input"
    diff = u_val - v_val - w_val
    if diff <= 0:
        return False, diff, "linear_margin_nonpositive"
    quad_margin = diff * diff - 4 * v_val * w_val
    if quad_margin <= 0:
        return False, quad_margin, "quadratic_margin_nonpositive"
    return True, quad_margin, "radical_separated"


def check_branch2_product_gauge(y0_num, y0_den, c_denom, p0, chi_max):
    """Verify Branch 2 of Theorem 4.1 item 2 (sharpening W19-05 Corollary 4.3).

    Checks that ((1 - y0) / 2) * (1 / 32) adjusted by chi_max and p0
    strictly exceeds (15 / 16) / c_denom.
    """
    y0 = Fraction(y0_num, y0_den)
    a_frac = (Fraction(1) - y0) * Fraction(1, 2)
    area_frac = Fraction(1, 32) * a_frac
    lhs = (area_frac - 2 * chi_max) / (Fraction(1) + p0)
    rhs = Fraction(15, 16 * c_denom)
    if lhs > rhs:
        return True, lhs - rhs, "branch2_ok"
    return False, lhs - rhs, "branch2_failed"


def check_gauge_balance(x_mat, h_mat):
    """Verify exact gauge balance sum_y |X_{x,y}| = N and sum_x |X_{x,y}| = N."""
    n = len(x_mat)
    target = Fraction(n)
    for i in range(n):
        rsum = Fraction(0)
        for j in range(n):
            rsum += h_mat[i][j] * x_mat[i][j]
        if rsum != target:
            return False, "row_sum_mismatch_%d" % i
    for j in range(n):
        csum = Fraction(0)
        for i in range(n):
            csum += h_mat[i][j] * x_mat[i][j]
        if csum != target:
            return False, "col_sum_mismatch_%d" % j
    return True, "gauge_balanced"


def check_cusp_membership(t_mat, x0, e1, e2, sigma):
    """Verify T lies in V_cusp(X_0) cap O_m (exact cross-ratio equations)."""
    n = len(x0)
    for i in range(1, n):
        for j in range(1, n):
            p_val = (
                t_mat[i][j] * t_mat[0][0]
                - ((x0[i][j] * x0[0][0]) / (x0[i][0] * x0[0][j]))
                * t_mat[i][0]
                * t_mat[0][j]
            )
            if (i, j) not in ((e1, e1), (e1, e2)):
                if p_val != 0:
                    return False, "off_cusp_binomial_%d_%d" % (i, j)
    r11 = (t_mat[e1][e1] * t_mat[0][0]) / (t_mat[e1][0] * t_mat[0][e1]) - (
        x0[e1][e1] * x0[0][0]
    ) / (x0[e1][0] * x0[0][e1])
    r12 = (t_mat[e1][e2] * t_mat[0][0]) / (t_mat[e1][0] * t_mat[0][e2]) - (
        x0[e1][e2] * x0[0][0]
    ) / (x0[e1][0] * x0[0][e2])
    if sigma * r12 < 0:
        return False, "cusp_sign_domain_violated"
    if r11 * r11 != (sigma * r12) ** 3:
        return False, "cusp_equation_violated"
    return True, "cusp_ok"


def check_two_sided_stationarity(l0_mat, rel_velocity):
    """Check first-order two-sided J-stationarity <L_0 - 11^T, U>_F == 0."""
    n = len(l0_mat)
    ip = Fraction(0)
    for i in range(n):
        for j in range(n):
            ip += (l0_mat[i][j] - Fraction(1)) * rel_velocity[i][j]
    if ip == 0:
        return True, ip, "stationary_zero"
    return False, ip, "nonzero_first_variation"


def compute_weighted_schur_projection(l0_mat, u_mat):
    """Minimize sum_{x, y} L_{0, x, y} (U_{x, y} + a_x + b_y)^2 over a, b with b_0 = 0.

    Returns (a_vec, b_vec, q_val_before, q_val_after).
    """
    n = len(l0_mat)
    # Unknowns: a_0, ..., a_{n-1}, b_1, ..., b_{n-1} (dimension 2n - 1)
    dim = 2 * n - 1
    gram = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
    rhs = [Fraction(0) for _ in range(dim)]
    # Basis vectors in R^{n x n}: e_x (row x), f_y (col y, y >= 1)
    for x in range(n):
        rsum = Fraction(0)
        ur = Fraction(0)
        for y in range(n):
            rsum += l0_mat[x][y]
            ur += l0_mat[x][y] * u_mat[x][y]
        gram[x][x] = rsum
        rhs[x] = -ur
        for y in range(1, n):
            gram[x][n + y - 1] = l0_mat[x][y]
            gram[n + y - 1][x] = l0_mat[x][y]
    for y in range(1, n):
        csum = Fraction(0)
        uc = Fraction(0)
        for x in range(n):
            csum += l0_mat[x][y]
            uc += l0_mat[x][y] * u_mat[x][y]
        gram[n + y - 1][n + y - 1] = csum
        rhs[n + y - 1] = -uc
    sol = solve_linear_system(gram, rhs)
    a_vec = sol[:n]
    b_vec = [Fraction(0)] + sol[n:]
    q_before = Fraction(0)
    q_after = Fraction(0)
    for x in range(n):
        for y in range(n):
            q_before += l0_mat[x][y] * (u_mat[x][y] ** 2)
            shifted = u_mat[x][y] + a_vec[x] + b_vec[y]
            q_after += l0_mat[x][y] * (shifted ** 2)
    return a_vec, b_vec, q_before, q_after, gram


def compute_exp_hessian_quadform(poly, x0, rel_u):
    """Compute nabla^2(P o exp_{X_0})(0)[U, U] = 2 * [t^2] P(X_0 odot (1 + t U + (1/2) t^2 U^2))."""
    flat_x0 = flatten_matrix(x0)
    flat_u = flatten_matrix(rel_u)
    coeff_t2 = Fraction(0)
    for mon, coeff in poly.items():
        # Truncated polynomial mod t^3 represented as (c0, c1, c2)
        c0, c1, c2 = coeff, Fraction(0), Fraction(0)
        for var_idx, exp in mon:
            xv = flat_x0[var_idx]
            uv = flat_u[var_idx]
            # Factor is xv * (1 + t uv + (1/2) t^2 uv^2)
            a0 = xv
            a1 = xv * uv
            a2 = xv * (uv * uv) * Fraction(1, 2)
            for _ in range(exp):
                n0 = c0 * a0
                n1 = c0 * a1 + c1 * a0
                n2 = c0 * a2 + c1 * a1 + c2 * a0
                c0, c1, c2 = n0, n1, n2
        coeff_t2 += c2
    return 2 * coeff_t2


def check_pure_dag_tiers(edges, node_tiers, root_node):
    """Reject any forbidden tier reachable from root_node in dependency DAG (B2)."""
    forbidden = {"Tier(c1)", "Tier(c2)", "Pathway2", "Tier(c-SA)"}
    visited = set()
    stack = [root_node]
    while stack:
        cur = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        tier = node_tiers[cur]
        if tier in forbidden:
            return False, "forbidden_tier_%s_at_%s" % (tier, cur)
        for dep in edges.get(cur, []):
            stack.append(dep)
    return True, "pure_dag_ok"


def check_common_child_threshold(cost_matrix, threshold):
    """Check whether ONE common column achieves cost <= threshold across ALL rows (B1)."""
    num_rows = len(cost_matrix)
    num_cols = len(cost_matrix[0])
    for col in range(num_cols):
        if all(cost_matrix[r][col] <= threshold for r in range(num_rows)):
            return True, col, "common_child_exists"
    return False, None, "no_common_child"


def check_simultaneous_panel_compatibility(constraints_a, constraints_b, weight_vec):
    """Check whether ONE nonnegative weight vector satisfies both panel constraints (B12)."""
    if any(w < 0 for w in weight_vec):
        return False, "negative_weight"
    if sum(weight_vec, Fraction(0)) != Fraction(1):
        return False, "unnormalized_weights"
    for idx, (row, bound) in enumerate(constraints_a):
        val = sum((row[i] * weight_vec[i] for i in range(len(weight_vec))), Fraction(0))
        if val > bound:
            return False, "panel_a_violated_%d" % idx
    for idx, (row, bound) in enumerate(constraints_b):
        val = sum((row[i] * weight_vec[i] for i in range(len(weight_vec))), Fraction(0))
        if val > bound:
            return False, "panel_b_violated_%d" % idx
    return True, "simultaneous_compatible"


def check_additive_update_rank(delta, max_rank):
    """Check whether additive update matrix has rank <= max_rank (B10)."""
    rk = compute_exact_rank(delta)
    if rk <= max_rank:
        return True, rk, "rank_within_budget"
    return False, rk, "additive_rank_exceeds_budget"


def check_balanced_slope_bound(m_out_alpha, delta_bound):
    """Check balanced anchor-group slope condition |M_out * alpha(J_j) - 1| <= delta_bound (B11)."""
    diff = abs(m_out_alpha - Fraction(1))
    if diff <= delta_bound:
        return True, diff, "slope_balanced"
    return False, diff, "slope_jump_exceeds_tolerance"


def compute_axis_polygon_half_perimeter(vertices):
    """Compute exact half-perimeter W(S) of an axis-aligned planar polygon or segment (B4).

    For two endpoints (a segment), returns Euclidean length; for a closed polygon of >= 3
    vertices, returns half the sum of boundary edge lengths.
    """
    n_verts = len(vertices)
    if n_verts < 2:
        return Fraction(0)
    if n_verts == 2:
        dx = vertices[1][0] - vertices[0][0]
        dy = vertices[1][1] - vertices[0][1]
        assert dx == 0 or dy == 0
        dist = abs(dx) + abs(dy)
        assert dist * dist == dx * dx + dy * dy
        return Fraction(dist)
    perim = Fraction(0)
    for idx in range(n_verts):
        p0 = vertices[idx]
        p1 = vertices[(idx + 1) % n_verts]
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        assert dx == 0 or dy == 0
        edge = abs(dx) + abs(dy)
        assert edge * edge == dx * dx + dy * dy
        perim += Fraction(edge)
    return perim * Fraction(1, 2)


def check_square_direct_sum_folding(h_a, h_b, h_sum, vertices):
    """Verify direct-sum folding 2^(h_sum / W) <= 2^(h_a / W) + 2^(h_b / W) from vertex geometry (B4)."""
    half_perim = compute_axis_polygon_half_perimeter(vertices)
    if half_perim <= 0 or half_perim.denominator != 1:
        return False, Fraction(0), Fraction(0), "invalid_half_perimeter"
    w_int = half_perim.numerator
    if (h_a % w_int != 0) or (h_b % w_int != 0) or (h_sum % w_int != 0):
        return False, Fraction(0), Fraction(0), "non_integer_exponent_ratio"
    lhs = Fraction(1 << (h_sum // w_int))
    rhs = Fraction(1 << (h_a // w_int)) + Fraction(1 << (h_b // w_int))
    if lhs > rhs:
        return False, lhs, rhs, "folding_subadditivity_violated"
    return True, lhs, rhs, "unit_square_folding_ok"


# ---------------------------------------------------------------------------
# Verification sections
# ---------------------------------------------------------------------------


def verify_section2_constants_and_decay():
    """Verify lambda = cos(2 pi / 7), ln(2), decay exponent, and effective threshold."""
    checks = 0

    # 1. Isolate lambda = cos(2 pi / 7) from f(x) = 8 x^3 + 4 x^2 - 4 x - 1
    assert eval_lambda_cubic_deriv(Fraction(1, 2)) == Fraction(6)
    checks += 1
    lambda_lo = Fraction(6234898018, 10 ** 10)
    lambda_hi = Fraction(6234898019, 10 ** 10)
    assert eval_lambda_cubic(Fraction(3, 5)) == Fraction(-29, 125)
    assert eval_lambda_cubic(Fraction(5, 8)) == Fraction(1, 64)
    assert eval_lambda_cubic(lambda_lo) < 0
    assert eval_lambda_cubic(lambda_hi) > 0
    assert lambda_lo > Fraction(6234898, 10 ** 7)
    assert lambda_hi < Fraction(5, 8)
    checks += 6

    # 2. Verify 3/10 < 31174/100000 < lambda / 2 and exponent gap > 1/86
    half_lo = lambda_lo * Fraction(1, 2)
    assert half_lo > Fraction(31174, 100000)
    assert Fraction(3, 10) < Fraction(31174, 100000)
    ok_dec, delta_lo, msg_dec = check_decay_exponent(Fraction(3, 10), lambda_lo, lambda_hi)
    assert ok_dec and msg_dec == "certified_below_lambda_over_2"
    assert delta_lo > Fraction(117449, 10 ** 7)
    assert delta_lo > Fraction(1, 86)
    checks += 5

    # 3. Remark 2.2 bottom-wire refinement: 3/5 < lambda
    assert lambda_lo - Fraction(3, 5) > Fraction(234898, 10 ** 7)
    assert lambda_lo - Fraction(3, 5) > Fraction(1, 43)
    checks += 2

    # 4. Logarithmic exponent (5 + 2 lambda) / 2 < 25 / 8
    log_exp_hi = (Fraction(5) + 2 * lambda_hi) * Fraction(1, 2)
    assert log_exp_hi < Fraction(25, 8)
    checks += 1

    # 5. Enclose ln(2) via exact odd series
    ln2_lo, ln2_hi = enclose_ln2(8)
    assert ln2_lo > Fraction(693147, 10 ** 6)
    assert ln2_hi < Fraction(693148, 10 ** 6)
    assert ln2_lo > Fraction(2, 3)
    assert Fraction(2) / ln2_lo < Fraction(3)
    checks += 4

    # 6. Monotonicity and effective threshold L >= 512, L_0 = 8192 = 2^13
    # E(L) = 26 + (25/8) log_2(L) - L / 86
    # E(L + 1) - E(L) <= (25/8) * (1 / (L ln 2)) - 1/86 < 75 / (16 L) - 1/86
    assert Fraction(75, 16 * 512) < Fraction(1, 86)
    # Check exact threshold L = 8192 = 2^13 (so log_2(L) = 13)
    e_8192 = Fraction(26) + Fraction(25, 8) * 13 - Fraction(8192, 86)
    assert e_8192 == Fraction(-9849, 344)
    assert e_8192 < Fraction(-28)
    # Consequently eta_m < 2^(-28), and 2 log_2(1 + eta_m) <= (2 / ln 2) eta_m < 3 * 2^(-28) < 2^(-26) < 2^(-23)
    eta_upper = Fraction(1, 1 << 28)
    price_drift_upper = (Fraction(2) / ln2_lo) * eta_upper
    assert price_drift_upper < Fraction(1, 1 << 26)
    assert price_drift_upper < Fraction(1, 1 << 23)
    checks += 5

    # 7. Exact binomial proof of 2^(2^(-22)) < 1 + 2^(-22)
    n_p0 = 1 << 22
    # (1 + 1/n)^n >= 1 + 1 + (n - 1) / (2 n) > 2
    binom_trunc = Fraction(2) + Fraction(n_p0 - 1, 2 * n_p0)
    assert binom_trunc > Fraction(2)
    checks += 1

    # 8. Exact test of s = floor(m^(3/10)) at concrete integer m = 10^10 and 2^30
    assert 1000 ** 10 == (10 ** 10) ** 3
    assert (1 << 9) ** 10 == (1 << 30) ** 3
    checks += 2

    print("SECTION 2 [constants_and_decay]: OK (checks=%d; lambda_lo=%s, delta_lo=%s > 1/86, E(8192)=%s < -28, drift<%s)" % (
        checks, lambda_lo, delta_lo, e_8192, Fraction(1, 1 << 26)
    ))
    return checks, lambda_lo, lambda_hi


def build_balanced_fixture_x0():
    """Build doubly-balanced non-uniform strict 4x4 Walsh signing X_0 = H_2 odot L_0."""
    h2 = build_walsh_matrix(2)
    l0 = [
        [Fraction(1), Fraction(1), Fraction(1), Fraction(1)],
        [Fraction(3, 4), Fraction(5, 4), Fraction(3, 2), Fraction(1, 2)],
        [Fraction(5, 4), Fraction(3, 4), Fraction(1, 2), Fraction(3, 2)],
        [Fraction(1), Fraction(1), Fraction(1), Fraction(1)],
    ]
    x0 = [[h2[i][j] * l0[i][j] for j in range(4)] for i in range(4)]
    return h2, l0, x0


def verify_section3_escape_and_sharp_cutoff():
    """Verify polynomial translation, lowest terms, binomials, minors, coupled blocks, and sharp cutoff."""
    checks = 0
    h2, l0, x0 = build_balanced_fixture_x0()
    ok_sign, _ = check_strict_walsh_orthant(x0, h2)
    ok_bal, _ = check_gauge_balance(x0, h2)
    assert ok_sign and ok_bal
    checks += 2

    flat_x0 = flatten_matrix(x0)

    # 1. All 9 cross-ratio binomials of V(X_0): ord = 1 and exact gradient formula
    binomials_vx0 = []
    for x in range(1, 4):
        for y in range(1, 4):
            p_xy = build_cross_ratio_binomial(4, x, y, x0)
            assert eval_poly(p_xy, flat_x0) == 0
            tp = translate_poly(p_xy, flat_x0)
            ord_e, lowest = extract_lowest_homogeneous(tp)
            assert ord_e == 1
            grad = compute_gradient_at_point(p_xy, flat_x0)
            # Check exact gradient formula (a - b) * v0 / X0_{r, c}
            v0 = x0[x][y] * x0[0][0]
            assert grad[x * 4 + y] == v0 / x0[x][y]
            assert grad[0] == v0 / x0[0][0]
            assert grad[x * 4 + 0] == -v0 / x0[x][0]
            assert grad[y] == -v0 / x0[0][y]
            binomials_vx0.append(p_xy)
            checks += 6

    # 2. Higher-degree cleared Laurent binomial vanishing at X_0:
    # B(T) = c1 T_{1,1}^2 T_{2,3} - c2 T_{0,0} T_{1,2} T_{3,3}
    val_a = (x0[1][1] ** 2) * x0[2][3]
    val_b = x0[0][0] * x0[1][2] * x0[3][3]
    assert val_a != 0 and val_b != 0
    mon_a = mul_poly(pow_poly(make_var_poly(1 * 4 + 1), 2), make_var_poly(2 * 4 + 3))
    mon_b = mul_poly(mul_poly(make_var_poly(0), make_var_poly(1 * 4 + 2)), make_var_poly(3 * 4 + 3))
    high_binom = sub_poly(scale_poly(mon_a, val_b), scale_poly(mon_b, val_a))
    assert eval_poly(high_binom, flat_x0) == 0
    tp_hb = translate_poly(high_binom, flat_x0)
    ord_hb, lowest_hb = extract_lowest_homogeneous(tp_hb)
    assert ord_hb == 1
    grad_hb = compute_gradient_at_point(high_binom, flat_x0)
    v0_hb = val_a * val_b
    assert grad_hb[1 * 4 + 1] == 2 * v0_hb / x0[1][1]
    assert grad_hb[2 * 4 + 3] == v0_hb / x0[2][3]
    assert grad_hb[0] == -v0_hb / x0[0][0]
    u_hb, v_hb, ev_hb = build_support_rank_factors(lowest_hb, 4, 1)
    assert ev_hb != 0
    checks += 7

    # 3. Singular cusp polynomial C(T) of V_cusp(X_0): ord = 2, nabla C(X_0) = 0, e_1(C) = 2
    cusp_poly = build_cusp_polynomial(4, 1, 2, x0, 1)
    is_mh_c, rdeg_c, cdeg_c = check_multihomogeneity(cusp_poly, 4)
    assert is_mh_c and rdeg_c == [5, 3, 0, 0] and cdeg_c == [3, 2, 3, 0]
    assert eval_poly(cusp_poly, flat_x0) == 0
    grad_c = compute_gradient_at_point(cusp_poly, flat_x0)
    assert all(g == 0 for g in grad_c)
    tp_c = translate_poly(cusp_poly, flat_x0)
    ord_c, lowest_c = extract_lowest_homogeneous(tp_c)
    assert ord_c == 2
    # Constructive support restriction at s = 2
    _, _, ev_c2 = build_support_rank_factors(lowest_c, 4, 2)
    assert ev_c2 != 0
    # Explicit rank-1 border-preserving witness u = v = (0, 1, 1, 1)^T escapes ALL 9 binomials AND C(T)!
    u_rk1 = [[Fraction(0)], [Fraction(1)], [Fraction(1)], [Fraction(1)]]
    v_rk1 = [[Fraction(0)], [Fraction(1)], [Fraction(1)], [Fraction(1)]]
    d_rk1 = multiply_matrices(u_rk1, transpose_matrix(v_rk1))
    assert compute_exact_rank(d_rk1) == 1
    # Check exact linear escape P_{x, y}(X_0 + t u v^T) = t * X_{0, 0, 0}
    for p_xy in binomials_vx0:
        up = compose_univariate_in_t(p_xy, x0, d_rk1)
        assert up == {1: x0[0][0]}
        checks += 1
    up_cusp = compose_univariate_in_t(cusp_poly, x0, d_rk1)
    ord_up_c, rad_up_c = compute_cauchy_root_radius(up_cusp)
    assert ord_up_c == 2 and rad_up_c > 0
    _, _, t_sign_rk1 = compute_sign_margin_radius(x0, h2, d_rk1)
    t_rk1 = min(t_sign_rk1, rad_up_c) * Fraction(1, 2)
    ok_esc_rk1, _ = check_simultaneous_escape(
        x0, h2, u_rk1, v_rk1, t_rk1, binomials_vx0 + [cusp_poly]
    )
    assert ok_esc_rk1
    checks += 10

    # 4. Singular rank constraints (order = rank defect) plus overlapping and disjoint blocks.
    # Build strict 4x4 Walsh signing X_sing with overlapping singular minors:
    #   B1 = {0, 1, 2} x {0, 1, 2} has rank 2 (rank defect 1, row 2 = row 0 - row 1 on B1);
    #   B2 = {2, 3} x {1, 3} has rank 1 (rank defect 1, row 3 = -row 2 on B2).
    # Separately below, H_2 provides disjoint rank-1 blocks D1 = {0, 1} x {0, 2},
    # D2 = {2, 3} x {1, 3}, and overlapping rank-1 block O1 = {0, 2} x {0, 1}.
    x_sing = [
        [Fraction(2), Fraction(3), Fraction(1), Fraction(1)],
        [Fraction(1), Fraction(-1), Fraction(2), Fraction(-1)],
        [Fraction(1), Fraction(4), Fraction(-1), Fraction(-1)],
        [Fraction(2), Fraction(-4), Fraction(-1), Fraction(1)],
    ]
    ok_xs, _ = check_strict_walsh_orthant(x_sing, h2)
    assert ok_xs
    b1_rows, b1_cols = [0, 1, 2], [0, 1, 2]
    b2_rows, b2_cols = [2, 3], [1, 3]
    sub_b1 = [[x_sing[r][c] for c in b1_cols] for r in b1_rows]
    sub_b2 = [[x_sing[r][c] for c in b2_cols] for r in b2_rows]
    r0_b1, p_b1, q_b1 = compute_rank_normal_form(sub_b1)
    assert r0_b1 == 2
    nf_b1 = multiply_matrices(multiply_matrices(p_b1, sub_b1), q_b1)
    assert nf_b1 == [
        [Fraction(1), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0)],
    ]
    r0_b2, p_b2, q_b2 = compute_rank_normal_form(sub_b2)
    assert r0_b2 == 1
    nf_b2 = multiply_matrices(multiply_matrices(p_b2, sub_b2), q_b2)
    assert nf_b2 == [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(0)]]
    poly_b1 = build_minor_poly(4, b1_rows, b1_cols)
    poly_b2 = build_minor_poly(4, b2_rows, b2_cols)
    ord_b1, low_b1 = extract_lowest_homogeneous(translate_poly(poly_b1, flatten_matrix(x_sing)))
    ord_b2, low_b2 = extract_lowest_homogeneous(translate_poly(poly_b2, flatten_matrix(x_sing)))
    assert ord_b1 == 3 - r0_b1 == 1
    assert ord_b2 == 2 - r0_b2 == 1
    checks += 7

    # Also test a rank-1 3x3 block (rank defect d_0 = 2!) inside a 4x4 matrix X_d2 (zero-free)
    # and inside genuine strict Walsh H_4 (16x16)!
    # On X_d2 = [[1,1,1,2], [2,2,2,1], [3,3,3,-1], [1,2,3,4]] (zero-free, {0,1,2}x{0,1,2} has rank 1, defect 2):
    x_d2 = [
        [Fraction(1), Fraction(1), Fraction(1), Fraction(2)],
        [Fraction(2), Fraction(2), Fraction(2), Fraction(1)],
        [Fraction(3), Fraction(3), Fraction(3), Fraction(-1)],
        [Fraction(1), Fraction(2), Fraction(3), Fraction(4)],
    ]
    sub_d2 = [[x_d2[r][c] for c in [0, 1, 2]] for r in [0, 1, 2]]
    r0_d2, p_d2, q_d2 = compute_rank_normal_form(sub_d2)
    assert r0_d2 == 1
    ord_d2, low_d2 = extract_lowest_homogeneous(translate_poly(poly_b1, flatten_matrix(x_d2)))
    assert ord_d2 == 3 - r0_d2 == 2
    # Verify exact normal-form lowest term matches det((P Z Q)_22) / (det P det Q) on test Z
    u_d2, v_d2, ev_d2 = build_support_rank_factors(low_d2, 4, 2)
    assert ev_d2 != 0
    z_d2 = multiply_matrices(u_d2, transpose_matrix(v_d2))
    z_sub = [[z_d2[r][c] for c in [0, 1, 2]] for r in [0, 1, 2]]
    w_d2 = multiply_matrices(multiply_matrices(p_d2, z_sub), q_d2)
    w22 = [[w_d2[r][c] for c in [1, 2]] for r in [1, 2]]
    nf_pred = compute_exact_det(w22) / (compute_exact_det(p_d2) * compute_exact_det(q_d2))
    assert ev_d2 == nf_pred
    checks += 4

    # 5. Simultaneous escape on H_2 across ALL:
    #    - 9 cross-ratio binomials of V(H_2)
    #    - disjoint 2x2 singular minors D1 = {0,1}x{0,2}, D2 = {2,3}x{1,3} (rank 1, defect 1 each)
    #    - overlapping 2x2 singular minor O1 = {0,2}x{0,1} (rank 1, defect 1)
    #    - coupled product polynomial G(T) = det(T[D1]) * det(T[D2]) (order 2 > s=1, yet e_1(G) = 2 < infty!)
    poly_d1 = build_minor_poly(4, [0, 1], [0, 2])
    poly_d2 = build_minor_poly(4, [2, 3], [1, 3])
    poly_o1 = build_minor_poly(4, [0, 2], [0, 1])
    poly_prod = mul_poly(poly_d1, poly_d2)
    binoms_h2 = [build_cross_ratio_binomial(4, x, y, h2) for x in range(1, 4) for y in range(1, 4)]
    all_h2_polys = binoms_h2 + [poly_d1, poly_d2, poly_o1, poly_prod]
    flat_h2 = flatten_matrix(h2)
    for poly in all_h2_polys:
        assert eval_poly(poly, flat_h2) == 0
    ord_prod, _ = extract_lowest_homogeneous(translate_poly(poly_prod, flat_h2))
    assert ord_prod == 2
    # ONE common rank-1 pair (u_comm, v_comm) escaping ALL 13 polynomials simultaneously (including order-2 product)!
    u_comm = [[Fraction(1)], [Fraction(2)], [Fraction(3)], [Fraction(5)]]
    v_comm = [[Fraction(1)], [Fraction(3)], [Fraction(7)], [Fraction(11)]]
    d_comm = multiply_matrices(u_comm, transpose_matrix(v_comm))
    assert compute_exact_rank(d_comm) == 1
    _, _, t_sign_c = compute_sign_margin_radius(h2, h2, d_comm)
    radii = [t_sign_c]
    for poly in all_h2_polys:
        up = compose_univariate_in_t(poly, h2, d_comm)
        ord_u, rad_u = compute_cauchy_root_radius(up)
        assert ord_u is not None
        if rad_u is not None:
            radii.append(rad_u)
    t_star = min(radii)
    assert t_star > 0
    t_choice = t_star * Fraction(1, 2)
    ok_all, _ = check_simultaneous_escape(h2, h2, u_comm, v_comm, t_choice, all_h2_polys)
    assert ok_all
    x_h2_prime = add_scaled_matrix(h2, d_comm, t_choice)
    flat_h2_prime = flatten_matrix(x_h2_prime)
    for poly in all_h2_polys:
        up = compose_univariate_in_t(poly, h2, d_comm)
        assert eval_univariate_poly(up, t_choice) == eval_poly(poly, flat_h2_prime)
        checks += 1
    checks += 16

    # Also test ONE common rank-2 pair on X_sing escaping its 9 binomials + overlapping B1, B2
    binoms_xs = [build_cross_ratio_binomial(4, x, y, x_sing) for x in range(1, 4) for y in range(1, 4)]
    all_xs_polys = binoms_xs + [poly_b1, poly_b2]
    u_rk2 = [
        [Fraction(1), Fraction(0)],
        [Fraction(2), Fraction(1)],
        [Fraction(3), Fraction(4)],
        [Fraction(5), Fraction(2)],
    ]
    v_rk2 = [
        [Fraction(1), Fraction(2)],
        [Fraction(3), Fraction(1)],
        [Fraction(5), Fraction(7)],
        [Fraction(2), Fraction(3)],
    ]
    d_rk2 = multiply_matrices(u_rk2, transpose_matrix(v_rk2))
    assert compute_exact_rank(d_rk2) == 2
    _, _, t_sign_2 = compute_sign_margin_radius(x_sing, h2, d_rk2)
    radii2 = [t_sign_2]
    for poly in all_xs_polys:
        up = compose_univariate_in_t(poly, x_sing, d_rk2)
        ord_u, rad_u = compute_cauchy_root_radius(up)
        assert ord_u is not None
        if rad_u is not None:
            radii2.append(rad_u)
    t_choice2 = min(radii2) * Fraction(1, 2)
    ok_xs_esc, _ = check_simultaneous_escape(x_sing, h2, u_rk2, v_rk2, t_choice2, all_xs_polys)
    assert ok_xs_esc
    checks += 4

    # 6. Sharp Degree Cutoff Obstruction:
    # (a) Translated (s + 1) x (s + 1) minor det((T - X_0)[I, J]) vanishes on EVERY rank-<=s update
    for s_cut in (1, 2, 3):
        ids = list(range(s_cut + 1))
        trans_minor = build_translated_minor_poly(4, ids, ids, x0)
        tp_tm = translate_poly(trans_minor, flat_x0)
        ord_tm, _ = extract_lowest_homogeneous(tp_tm)
        assert ord_tm == s_cut + 1
        # Test across 12 distinct rational rank-<=s_cut pairs (U, V)
        for seed in range(1, 13):
            u_test = [
                [Fraction((seed * (i + 1) + j * 3) % 7 - 3) for j in range(s_cut)]
                for i in range(4)
            ]
            v_test = [
                [Fraction((seed * (j + 2) + i * 5) % 11 - 5) for j in range(s_cut)]
                for i in range(4)
            ]
            d_test = multiply_matrices(u_test, transpose_matrix(v_test))
            x_test = add_scaled_matrix(x0, d_test, Fraction(1, 100))
            assert eval_poly(trans_minor, flatten_matrix(x_test)) == 0
            checks += 1
        # Contrast: rank s_cut + 1 escapes immediately (identity block on ids)
        u_esc = [[Fraction(1 if i == j else 0) for j in range(s_cut + 1)] for i in range(4)]
        v_esc = [[Fraction(1 if i == j else 0) for j in range(s_cut + 1)] for i in range(4)]
        d_esc = multiply_matrices(u_esc, transpose_matrix(v_esc))
        x_esc = add_scaled_matrix(x0, d_esc, Fraction(1, 100))
        assert eval_poly(trans_minor, flatten_matrix(x_esc)) == Fraction(1, 100) ** (s_cut + 1)
        checks += 2

    # (b) Untranslated multihomogeneous 4x4 minor on H_4[V, V^perp] (V={0,1,2,3}, V^perp={0,4,8,12}):
    # H_4[V, V^perp] is 4x4 all-ones (rank 1, defect 3 = s + 1 at s = 2)
    h4 = build_walsh_matrix(4)
    v_sub = [0, 1, 2, 3]
    vp_sub = [0, 4, 8, 12]
    h4_block = [[h4[r][c] for c in vp_sub] for r in v_sub]
    assert all(h4_block[i][j] == Fraction(1) for i in range(4) for j in range(4))
    assert compute_exact_rank(h4_block) == 1
    # Every rank-<=2 update leaves 4x4 determinant identically zero
    for seed in range(1, 13):
        u16 = [
            [Fraction((seed * (i + 1) + 2 * j + 1) % 9 - 4) for j in range(2)]
            for i in range(16)
        ]
        v16 = [
            [Fraction((seed * (i + 3) + 5 * j + 2) % 13 - 6) for j in range(2)]
            for i in range(16)
        ]
        d16 = multiply_matrices(u16, transpose_matrix(v16))
        x16 = add_scaled_matrix(h4, d16, Fraction(1, 1000))
        sub16 = [[x16[r][c] for c in vp_sub] for r in v_sub]
        assert compute_exact_det(sub16) == 0
        checks += 1
    # Rank-3 update escapes det(T[V, V^perp]) != 0 while staying in O_4
    u16_3 = [[Fraction(0) for _ in range(3)] for _ in range(16)]
    v16_3 = [[Fraction(0) for _ in range(3)] for _ in range(16)]
    for idx in range(3):
        u16_3[v_sub[idx + 1]][idx] = Fraction(1)
        v16_3[vp_sub[idx + 1]][idx] = Fraction(1)
    d16_3 = multiply_matrices(u16_3, transpose_matrix(v16_3))
    x16_3 = add_scaled_matrix(h4, d16_3, Fraction(1, 10))
    ok_h4, _ = check_strict_walsh_orthant(x16_3, h4)
    assert ok_h4
    sub16_3 = [[x16_3[r][c] for c in vp_sub] for r in v_sub]
    assert compute_exact_det(sub16_3) == Fraction(1, 1000)
    checks += 4

    print("SECTION 3 [escape_and_sharp_cutoff]: OK (checks=%d; t_star_H2=%s, t_star_Xsing=%s, H4_block_rank=1)" % (
        checks, t_star, min(radii2)
    ))
    return checks


def verify_section4_covers_and_stability():
    """Verify weighted covers, sharpened d_{Z_0}^2 > x/133, half-budget windows, and transversal rank."""
    checks = 0
    p0 = Fraction(1, 1 << 22)
    tau = Fraction(1, 1 << 12)
    chi_max = p0 * Fraction(1, 8)
    u_val = (Fraction(172, 25) / (Fraction(1) + p0)) * Fraction(2044, 2048)

    # 1. Re-verify all 4 W19-05 cover constants under combined gap p0/2 + p0/2 = p0
    # Uniform cover (1/70)
    v_unif = Fraction(6) * (Fraction(1) + 2 * tau)
    ok_u, _, _ = check_radical_separation(u_val, v_unif, Fraction(2, 70))
    assert ok_u
    checks += 1

    # General overlapping / partial covers: kappa = 2 (1/72), 16 (1/80), 256 (1/5000)
    for kap, c_den in ((2, 72), (16, 80), (256, 5000)):
        v_gen = Fraction(6) + Fraction(kap) * (12 * tau + 6 * p0) + Fraction(24, 2048)
        ok_g, _, _ = check_radical_separation(u_val, v_gen, Fraction(2, c_den))
        assert ok_g
        checks += 1
    # Verify C_2 = 71 fails at kappa = 2 (confirming 72 is sharp integer denominator)
    v_kap2 = Fraction(6) + Fraction(2) * (12 * tau + 6 * p0) + Fraction(24, 2048)
    ok_71, _, _ = check_radical_separation(u_val, v_kap2, Fraction(2, 71))
    assert not ok_71
    checks += 1

    # 2. Re-verify W19-05 d_{Z_0}^2 > x/144 (y0 = 1/2) AND sharpened d_{Z_0}^2 > x/133 (y0 = 35/64)
    ok_144, m144, _ = check_branch2_product_gauge(1, 2, 144, p0, chi_max)
    assert ok_144 and m144 > 0
    # Sharpened split y0 = 35/64:
    # Branch 1: kappa = 64/35 < 2, x y >= (35/64)*4096 chi_t = 2240 chi_t >= 2048 chi_t,
    #           (35/64) / 72 = 35/4608 > 1/133 (and > 1/132)
    assert Fraction(35, 64) * 4096 >= 2048
    assert Fraction(35, 64 * 72) > Fraction(1, 133)
    # Branch 2: a/B = 29/128, area >= 29/4096, strictly exceeds (15/16) / 133 = 15/2128
    ok_133, m133, _ = check_branch2_product_gauge(35, 64, 133, p0, chi_max)
    assert ok_133 and m133 > 0
    checks += 4

    # 3. Exhaustive fencepost check for y0 = 35/64 on B = 128 columns (a = 29, threshold < 70)
    b_cols = 128
    a_tail = 29
    limit_level = 70  # (35/64) * 128
    hist_total = 0
    hist_branch2 = 0
    for n0 in range(b_cols + 1):
        for n1 in range(b_cols - n0 + 1):
            n2 = b_cols - n0 - n1
            hist_total += 1
            if max(n0, n1, n2) < limit_level:
                hist_branch2 += 1
                # Sorted array of length 128 with values 0 (n0 times), 1 (n1 times), 2 (n2 times)
                # 1-indexed positions a_tail+1 = 30 (0-idx 29) and B-a_tail = 99 (0-idx 98)
                pos_lo = 0 if 29 < n0 else (1 if 29 < n0 + n1 else 2)
                pos_hi = 0 if 98 < n0 else (1 if 98 < n0 + n1 else 2)
                assert pos_lo < pos_hi
                thresh = Fraction(pos_lo + pos_hi, 2)
                cnt_below = (n0 if 0 < thresh else 0) + (n1 if 1 < thresh else 0)
                cnt_above = (n1 if 1 > thresh else 0) + (n2 if 2 > thresh else 0)
                assert cnt_below >= a_tail + 1
                assert cnt_above >= a_tail + 1
                checks += 1
    assert hist_total == 8385 and hist_branch2 > 0
    checks += 2

    # 4. Half-budget slow-window density check (q_div = 2^24 > 2^23 * D at D = 1)
    q_div = 1 << 24
    p_half = Fraction(1, 1 << 23)
    d_const = Fraction(1)
    n0_s = 25
    nr_s = 125
    density_lb = Fraction(1) - (d_const * (nr_s + 1)) / (q_div * p_half * (nr_s - n0_s))
    assert density_lb == Fraction(37, 100)
    assert density_lb > Fraction(1, 3)
    checks += 2

    # 5. Direct stacked-pair restriction ceiling vs folding ceiling
    stack_floor = Fraction(2) * (Fraction(1) - Fraction(2, 2048)) / (Fraction(1) + p0)
    fold_floor = Fraction(4) * (Fraction(1) - Fraction(2, 2048)) / (Fraction(1) + p0)
    assert stack_floor > Fraction(199, 100)
    assert stack_floor > Fraction(139, 70)
    assert fold_floor > Fraction(399, 100)
    assert fold_floor > Fraction(279, 70)
    # Multiplicity blindness width
    mult_width_lim = 3 * tau + 5 * p0
    mult_width_full = mult_width_lim + Fraction(18, 2048)
    assert mult_width_full < Fraction(1, 100)
    assert mult_width_lim < Fraction(1, 1360)
    checks += 6

    # 6. Exact transversal perturbation rank check (s = 2 on B = 4, M_out = 2 -> N = 8)
    # Verify row-gauge difference E_pert has rank <= s (not 2 s!), while product-gauge has rank <= 2 s
    s_test = 2
    u_8 = [[Fraction((i + 1) * (r + 1) + r) for r in range(s_test)] for i in range(8)]
    v_8 = [[Fraction((j + 2) * (r + 1) - i_off) for r, i_off in enumerate((1, 3))] for j in range(8)]
    pert_8 = multiply_matrices(u_8, transpose_matrix(v_8))
    # Anchor j = 1 (outer bit 1 -> cols 4..7), f(u) = u % 2, g(u) = 1 - (u % 2)
    a_row = [Fraction(2), Fraction(3), Fraction(5), Fraction(7)]
    c_col = [Fraction(1), Fraction(2), Fraction(4), Fraction(8)]
    e_row_gauge = []
    e_prod_gauge = []
    for u_in in range(4):
        fu = u_in % 2
        gu = 1 - fu
        sf = compute_walsh_entry(fu, 1)
        sg = compute_walsh_entry(gu, 1)
        row_r = []
        row_p = []
        for v_in in range(4):
            val_f = sf * pert_8[fu * 4 + u_in][1 * 4 + v_in]
            val_g = sg * pert_8[gu * 4 + u_in][1 * 4 + v_in]
            row_r.append(val_f - a_row[u_in] * val_g)
            row_p.append(val_f - a_row[u_in] * c_col[v_in] * val_g)
        e_row_gauge.append(row_r)
        e_prod_gauge.append(row_p)
    assert compute_exact_rank(e_row_gauge) <= s_test
    assert compute_exact_rank(e_prod_gauge) <= 2 * s_test
    checks += 2

    print("SECTION 4 [covers_and_stability]: OK (checks=%d; margin_144=%s, margin_133=%s, branch2_hist=%d/%d)" % (
        checks, m144, m133, hist_branch2, hist_total
    ))
    return checks


def verify_section5_second_variation():
    """Verify second-variation arcs, multipliers, Schur complements, and singular cusp."""
    checks = 0
    h2, l0, x0 = build_balanced_fixture_x0()
    flat_x0 = flatten_matrix(x0)

    # 1. Smooth gauge-rigid V(X_0): Jacobian rank 9, all 16 Lagrange eqs, Sylvester minors
    binoms = {}
    jac_rows = []
    for x in range(1, 4):
        for y in range(1, 4):
            p_xy = build_cross_ratio_binomial(4, x, y, x0)
            binoms[(x, y)] = p_xy
            jac_rows.append(compute_gradient_at_point(p_xy, flat_x0))
    assert compute_exact_rank(jac_rows) == 9
    mu_vx0 = {
        (x, y): (l0[x][y] - Fraction(1)) / (x0[x][y] * x0[0][0])
        for x in range(1, 4)
        for y in range(1, 4)
    }
    for x in range(4):
        for y in range(4):
            idx = x * 4 + y
            rhs_val = Fraction(0)
            for key, p_xy in binoms.items():
                g = compute_gradient_at_point(p_xy, flat_x0)
                rhs_val += mu_vx0[key] * x0[x][y] * g[idx]
            assert rhs_val == l0[x][y] - Fraction(1)
            checks += 1

    # 2. Smooth non-rigid V_smooth(X_0) with c1 = (1, 1), c2 = (1, 2), a1 = 1/4, a2 = 1/2
    c1, c2 = (1, 1), (1, 2)
    a1 = l0[1][1] - Fraction(1)
    a2 = l0[1][2] - Fraction(1)
    assert a1 == Fraction(1, 4) and a2 == Fraction(1, 2)
    p_comb = build_smooth_comb_polynomial(4, c1, c2, x0, a1, a2)
    is_mh_pc, rdeg_pc, cdeg_pc = check_multihomogeneity(p_comb, 4)
    assert is_mh_pc and rdeg_pc == [2, 1, 0, 0] and cdeg_pc == [1, 1, 1, 0]
    smooth_eqs = [binoms[(x, y)] for x in range(1, 4) for y in range(1, 4) if (x, y) not in (c1, c2)]
    smooth_eqs.append(p_comb)
    jac_smooth = [compute_gradient_at_point(eq, flat_x0) for eq in smooth_eqs]
    assert compute_exact_rank(jac_smooth) == 8
    checks += 4

    # Exact Lagrange multipliers on V_smooth(X_0)
    mu_comb = Fraction(1) / (x0[1][0] * x0[0][1] * x0[0][2])
    smooth_mus = [mu_vx0[(x, y)] for x in range(1, 4) for y in range(1, 4) if (x, y) not in (c1, c2)]
    smooth_mus.append(mu_comb)
    for x in range(4):
        for y in range(4):
            idx = x * 4 + y
            rhs_val = Fraction(0)
            for eq_idx, g in enumerate(jac_smooth):
                rhs_val += smooth_mus[eq_idx] * x0[x][y] * g[idx]
            assert rhs_val == l0[x][y] - Fraction(1)
            checks += 1

    # Exact rank-1 feasible arc gamma(t) leaving V(X_0) inside V_smooth(X_0) cap O_2
    delta_arc = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    delta_arc[1][1] = a2 * x0[1][1]
    delta_arc[1][2] = -a1 * x0[1][2]
    assert compute_exact_rank(delta_arc) == 1
    for num in range(-4, 5):
        t_val = Fraction(num, 10)
        g_t = add_scaled_matrix(x0, delta_arc, t_val)
        ok_s, _ = check_strict_walsh_orthant(g_t, h2)
        assert ok_s
        flat_gt = flatten_matrix(g_t)
        for eq in smooth_eqs:
            assert eval_poly(eq, flat_gt) == 0
        if num != 0:
            assert eval_poly(binoms[c1], flat_gt) != 0
            assert eval_poly(binoms[c2], flat_gt) != 0
        checks += 1

    # Tangent U, logarithmic acceleration W, exact Q_{X_0}(U) = a1^2 + a2^2 = 5/16
    u_arc = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    u_arc[1][1] = a2
    u_arc[1][2] = -a1
    w_arc = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    w_arc[1][1] = -(a2 ** 2)
    w_arc[1][2] = -(a1 ** 2)
    # Cartesian acceleration = (W + U^{odot 2}) odot X_0 == 0
    for x in range(4):
        for y in range(4):
            assert w_arc[x][y] + (u_arc[x][y] ** 2) == 0
    ok_st, _, _ = check_two_sided_stationarity(l0, u_arc)
    assert ok_st
    # Compute constrained curvature DIRECTLY from the 8 polynomials via nabla^2(P_a o exp_{X_0})(0)[U, U]
    curv_direct = Fraction(0)
    for eq_idx, eq_poly in enumerate(smooth_eqs):
        curv_direct += smooth_mus[eq_idx] * compute_exp_hessian_quadform(eq_poly, x0, u_arc)
    curv_formula = a1 * a2 * (a1 + a2)
    w_linear_term = sum(((l0[x][y] - Fraction(1)) * w_arc[x][y] for x in range(4) for y in range(4)), Fraction(0))
    assert curv_direct == curv_formula == Fraction(3, 32)
    assert w_linear_term == -curv_direct
    a_opt, b_opt, q_l0_raw, q_l0_schur, gram_7 = compute_weighted_schur_projection(l0, u_arc)
    assert q_l0_raw == Fraction(13, 32)
    q_x0_u = q_l0_raw - curv_direct
    assert q_x0_u == a1 * a1 + a2 * a2 == Fraction(5, 16)
    # Direct polynomial verification of W19-05 (21a) gauge-equivariance on U_opt = U + a_opt (+) b_opt
    u_opt = [[u_arc[x][y] + a_opt[x] + b_opt[y] for y in range(4)] for x in range(4)]
    ok_st_opt, _, _ = check_two_sided_stationarity(l0, u_opt)
    assert ok_st_opt
    curv_opt_direct = Fraction(0)
    for eq_idx, eq_poly in enumerate(smooth_eqs):
        curv_opt_direct += smooth_mus[eq_idx] * compute_exp_hessian_quadform(eq_poly, x0, u_opt)
    assert curv_opt_direct == curv_direct
    q_schur_constrained = q_l0_schur - curv_opt_direct
    assert q_schur_constrained == q_l0_schur + w_linear_term
    assert Fraction(0) < q_schur_constrained < q_x0_u
    # Verify (21a) fails on ambient non-tangent direction E_{11} shifted by gauge row e_1
    e11_mat = [[Fraction(1 if (x == 1 and y == 1) else 0) for y in range(4)] for x in range(4)]
    e11_gauge = [[e11_mat[x][y] + Fraction(1 if x == 1 else 0) for y in range(4)] for x in range(4)]
    assert compute_exp_hessian_quadform(binoms[(1, 1)], x0, e11_mat) != compute_exp_hessian_quadform(
        binoms[(1, 1)], x0, e11_gauge
    )
    # Verify Sylvester leading principal minors of 7x7 gauge Gram matrix > 0
    for k_dim in range(1, 8):
        lead = [[gram_7[i][j] for j in range(k_dim)] for i in range(k_dim)]
        assert compute_exact_det(lead) > 0
        checks += 1
    # Verify normal equations sum_y L_{0,x,y}(U_{x,y} + a_x + b_y) = 0 and col sums = 0
    for x in range(4):
        assert sum((l0[x][y] * u_opt[x][y] for y in range(4)), Fraction(0)) == 0
    for y in range(4):
        assert sum((l0[x][y] * u_opt[x][y] for x in range(4)), Fraction(0)) == 0
    # Verify unweighted projection Pi_0 gives strictly larger L_0-weighted form than Schur
    u_pi0 = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    for x in range(4):
        for y in range(4):
            r_avg = sum((u_arc[x][yp] for yp in range(4)), Fraction(0)) * Fraction(1, 4)
            c_avg = sum((u_arc[xp][y] for xp in range(4)), Fraction(0)) * Fraction(1, 4)
            g_avg = sum((u_arc[xp][yp] for xp in range(4) for yp in range(4)), Fraction(0)) * Fraction(1, 16)
            u_pi0[x][y] = u_arc[x][y] - r_avg - c_avg + g_avg
    q_pi0_l0 = sum((l0[x][y] * (u_pi0[x][y] ** 2) for x in range(4) for y in range(4)), Fraction(0))
    assert q_l0_schur < q_pi0_l0
    checks += 14

    # 3. Zero-curvature smooth non-rigid variety c1=(1,1), c2'=(2,1) (a1=1/4, a2'=-1/4)
    c2_zc = (2, 1)
    a2_zc = l0[2][1] - Fraction(1)
    assert a1 + a2_zc == 0
    p_comb_zc = build_smooth_comb_polynomial(4, c1, c2_zc, x0, a1, a2_zc)
    is_mh_zc, _, _ = check_multihomogeneity(p_comb_zc, 4)
    assert is_mh_zc
    zc_eqs = [binoms[(x, y)] for x in range(1, 4) for y in range(1, 4) if (x, y) not in (c1, c2_zc)]
    zc_eqs.append(p_comb_zc)
    mu_comb_zc = Fraction(1) / (x0[1][0] * x0[2][0] * x0[0][1])
    zc_mus = [mu_vx0[(x, y)] for x in range(1, 4) for y in range(1, 4) if (x, y) not in (c1, c2_zc)]
    zc_mus.append(mu_comb_zc)
    jac_zc = [compute_gradient_at_point(eq, flat_x0) for eq in zc_eqs]
    assert compute_exact_rank(jac_zc) == 8
    for x in range(4):
        for y in range(4):
            idx = x * 4 + y
            rhs_val = sum((zc_mus[k] * x0[x][y] * jac_zc[k][idx] for k in range(8)), Fraction(0))
            assert rhs_val == l0[x][y] - Fraction(1)
            checks += 1
    u_zc = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    u_zc[1][1] = a2_zc
    u_zc[2][1] = -a1
    _, _, q_zc_raw, q_zc_schur, _ = compute_weighted_schur_projection(l0, u_zc)
    curv_zc_direct = sum(
        (zc_mus[k] * compute_exp_hessian_quadform(zc_eqs[k], x0, u_zc) for k in range(8)),
        Fraction(0),
    )
    assert curv_zc_direct == 0
    assert q_zc_schur > 0 and q_zc_schur < q_zc_raw
    checks += 5

    # 4. Singular cusp V_cusp(X_0): s-parametrization, acceleration, one-sided variation
    cusp_poly = build_cusp_polynomial(4, 1, 2, x0, 1)
    cusp_binoms = [binoms[(x, y)] for x in range(1, 4) for y in range(1, 4) if (x, y) not in ((1, 1), (1, 2))]
    jac_cusp = [compute_gradient_at_point(eq, flat_x0) for eq in cusp_binoms]
    assert compute_exact_rank(jac_cusp) == 7
    assert all(g == 0 for g in compute_gradient_at_point(cusp_poly, flat_x0))
    kap11 = (x0[1][1] * x0[0][0]) / (x0[1][0] * x0[0][1])
    kap12 = (x0[1][2] * x0[0][0]) / (x0[1][0] * x0[0][2])
    assert kap11 == Fraction(-5, 3) and kap12 == Fraction(2)
    # Test realized cusp arc gamma_cusp(s) at 7 rational s values
    for s_num in (-3, -2, -1, 0, 1, 2, 3):
        s_val = Fraction(s_num, 10)
        gc = [[x0[i][j] for j in range(4)] for i in range(4)]
        gc[1][1] = x0[1][1] * (Fraction(1) + (s_val ** 3) / kap11)
        gc[1][2] = x0[1][2] * (Fraction(1) + (s_val ** 2) / kap12)
        ok_cs, _ = check_strict_walsh_orthant(gc, h2)
        ok_cm, _ = check_cusp_membership(gc, x0, 1, 2, 1)
        assert ok_cs and ok_cm
        assert eval_poly(cusp_poly, flatten_matrix(gc)) == 0
        checks += 1
    # Exact s-parametrization acceleration W_s = (2 / kap12) E_{1,2} = E_{1,2}
    # d^2/ds^2 J(|gamma_cusp(s)|)|_{s=0} = <L_0 - 11^T, W_s>_F = (3/2 - 1) * 1 = 1/2 > 0
    w_cusp = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    w_cusp[1][2] = Fraction(2) / kap12
    d2_cusp = sum(((l0[i][j] - Fraction(1)) * w_cusp[i][j] for i in range(4) for j in range(4)), Fraction(0))
    assert d2_cusp == Fraction(1, 2)
    # One-sided half-branch U_cusp = (1 / kap12) E_{1,2}: strictly positive first variation 1/4 > 0
    u_cusp = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    u_cusp[1][2] = Fraction(1) / kap12
    ok_st_c, ip_cusp, _ = check_two_sided_stationarity(l0, u_cusp)
    assert (not ok_st_c) and ip_cusp == Fraction(1, 4)
    checks += 5

    print("SECTION 5 [second_variation]: OK (checks=%d; Q_X0=%s, Q_Schur=%s, Q_Pi0_L0=%s, Q_zc_Schur=%s, d2_cusp=%s)" % (
        checks, q_x0_u, q_schur_constrained, q_pi0_l0, q_zc_schur, d2_cusp
    ))
    return checks


def verify_negative_controls(lambda_lo, lambda_hi):
    """Run 18 working non-hardcoded negative controls passing valid fixtures and rejecting mutations."""
    h2, l0, x0 = build_balanced_fixture_x0()
    h3 = build_walsh_matrix(3)
    h4 = build_walsh_matrix(4)
    p11 = build_cross_ratio_binomial(4, 1, 1, x0)
    cusp_poly = build_cusp_polynomial(4, 1, 2, x0, 1)
    p0 = Fraction(1, 1 << 22)
    chi_max = p0 * Fraction(1, 8)
    rejected = 0

    # NC1: Nongeneric (U, V) pair failing escape (valid generic pair passes, mutated nongeneric pair rejected)
    u_good = [[Fraction(0)], [Fraction(1)], [Fraction(1)], [Fraction(1)]]
    v_good = [[Fraction(0)], [Fraction(1)], [Fraction(1)], [Fraction(1)]]
    ok_v, _ = check_simultaneous_escape(x0, h2, u_good, v_good, Fraction(1, 100), [p11])
    assert ok_v
    # Mutate to nongeneric pair u_bad = e_2, v_bad = e_3 supported outside {0, 1} x {0, 1}, leaving P_{11} = 0
    u_bad = [[Fraction(0)], [Fraction(0)], [Fraction(1)], [Fraction(0)]]
    v_bad = [[Fraction(0)], [Fraction(0)], [Fraction(0)], [Fraction(1)]]
    ok_m, msg_m = check_simultaneous_escape(x0, h2, u_bad, v_bad, Fraction(1, 100), [p11])
    assert (not ok_m) and msg_m == "poly_vanished_idx_0"
    print("REJECT [NC1 nongeneric_pair]: %s" % msg_m)
    rejected += 1

    # NC2: Sign-crossing step t (valid t = 1/100 passes, mutated t = 2 crosses strict Walsh sign)
    ok_m, msg_m = check_simultaneous_escape(x0, h2, u_good, v_good, Fraction(2), [p11])
    assert (not ok_m) and msg_m.startswith("sign_crossed:")
    print("REJECT [NC2 sign_crossing_step]: %s" % msg_m)
    rejected += 1

    # NC3: Root-hitting step t inside sign-preserving range but outside Cauchy radius
    z11_poly = sub_poly(make_var_poly(5), make_const_poly(x0[1][1]))
    f_root = sub_poly(z11_poly, scale_poly(pow_poly(z11_poly, 2), 10))
    ok_v, _ = check_simultaneous_escape(x0, h2, u_good, v_good, Fraction(1, 20), [f_root])
    assert ok_v
    ok_m, msg_m = check_simultaneous_escape(x0, h2, u_good, v_good, Fraction(1, 10), [f_root])
    assert (not ok_m) and msg_m == "poly_vanished_idx_0"
    print("REJECT [NC3 root_hitting_step]: %s" % msg_m)
    rejected += 1

    # NC4: Sharp degree cutoff (translated 3x3 minor at s = 2 fails escape; passes at s = 3)
    tm3 = build_translated_minor_poly(4, [0, 1, 2], [0, 1, 2], x0)
    u3_pass = [[Fraction(1 if i == j else 0) for j in range(3)] for i in range(4)]
    v3_pass = [[Fraction(1 if i == j else 0) for j in range(3)] for i in range(4)]
    ok_v, _ = check_simultaneous_escape(x0, h2, u3_pass, v3_pass, Fraction(1, 100), [tm3])
    assert ok_v
    u2_fail = [[Fraction(1), Fraction(2)], [Fraction(3), Fraction(1)], [Fraction(2), Fraction(5)], [Fraction(1), Fraction(1)]]
    v2_fail = [[Fraction(2), Fraction(1)], [Fraction(1), Fraction(4)], [Fraction(3), Fraction(2)], [Fraction(1), Fraction(1)]]
    ok_m, msg_m = check_simultaneous_escape(x0, h2, u2_fail, v2_fail, Fraction(1, 100), [tm3])
    assert (not ok_m) and msg_m == "poly_vanished_idx_0"
    print("REJECT [NC4 translated_minor_cutoff]: %s" % msg_m)
    rejected += 1

    # NC5: Cusp Zariski tangents E_{11} and -E_{12} treated as real feasible arcs
    gc_valid = [[x0[i][j] for j in range(4)] for i in range(4)]
    gc_valid[1][1] = x0[1][1] * (Fraction(1) + Fraction(1, 1000) / Fraction(-5, 3))
    gc_valid[1][2] = x0[1][2] * (Fraction(1) + Fraction(1, 100) / Fraction(2))
    ok_v, _ = check_cusp_membership(gc_valid, x0, 1, 2, 1)
    assert ok_v and eval_poly(cusp_poly, flatten_matrix(gc_valid)) == 0
    gc_bad_e11 = [[x0[i][j] for j in range(4)] for i in range(4)]
    gc_bad_e11[1][1] += Fraction(1, 100)
    ok_m1, msg_m1 = check_cusp_membership(gc_bad_e11, x0, 1, 2, 1)
    assert (not ok_m1) and msg_m1 == "cusp_equation_violated"
    assert eval_poly(cusp_poly, flatten_matrix(gc_bad_e11)) != 0
    gc_bad_neg12 = [[x0[i][j] for j in range(4)] for i in range(4)]
    gc_bad_neg12[1][2] -= Fraction(1, 100)
    ok_m2, msg_m2 = check_cusp_membership(gc_bad_neg12, x0, 1, 2, 1)
    assert (not ok_m2) and msg_m2 == "cusp_sign_domain_violated"
    print("REJECT [NC5 cusp_zariski_tangents]: %s; %s" % (msg_m1, msg_m2))
    rejected += 1

    # NC6: Two-sided stationarity checker passes smooth tangent U_arc, rejects cusp half-branch U_cusp
    u_arc = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    u_arc[1][1] = Fraction(1, 2)
    u_arc[1][2] = Fraction(-1, 4)
    ok_v, _, _ = check_two_sided_stationarity(l0, u_arc)
    assert ok_v
    u_cusp = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    u_cusp[1][2] = Fraction(1, 2)
    ok_m, ip_m, msg_m = check_two_sided_stationarity(l0, u_cusp)
    assert (not ok_m) and ip_m == Fraction(1, 4) and msg_m == "nonzero_first_variation"
    print("REJECT [NC6 cusp_two_sided_stationarity]: %s (ip=%s)" % (msg_m, ip_m))
    rejected += 1

    # NC7: Exact gauge balance does NOT transfer from X_0 to escaped near-minimizer X' = X_0 + t u v^T
    ok_v, _ = check_gauge_balance(x0, h2)
    assert ok_v
    d_good = multiply_matrices(u_good, transpose_matrix(v_good))
    x_escaped = add_scaled_matrix(x0, d_good, Fraction(1, 100))
    ok_m, msg_m = check_gauge_balance(x_escaped, h2)
    assert (not ok_m) and msg_m.startswith("row_sum_mismatch_")
    print("REJECT [NC7 escaped_gauge_balance]: %s" % msg_m)
    rejected += 1

    # NC8: Over-tightened cover constant 1/132 on y0 = 35/64 fails Branch 2 (1/133 passes)
    ok_v, _, _ = check_branch2_product_gauge(35, 64, 133, p0, chi_max)
    assert ok_v
    ok_m, m132, msg_m = check_branch2_product_gauge(35, 64, 132, p0, chi_max)
    assert (not ok_m) and msg_m == "branch2_failed"
    print("REJECT [NC8 overtight_cover_132]: %s (margin=%s)" % (msg_m, m132))
    rejected += 1

    # NC9 (B10): Entrywise rank-1 multiplier charged as additive rank-1 update on H_3
    u_m = [Fraction(i + 1) for i in range(8)]
    v_m = [Fraction(j + 2) for j in range(8)]
    add_rk1 = [[u_m[i] * v_m[j] for j in range(8)] for i in range(8)]
    ok_v, rk_v, _ = check_additive_update_rank(add_rk1, 1)
    assert ok_v and rk_v == 1
    mult_pert = [[u_m[i] * h3[i][j] * v_m[j] for j in range(8)] for i in range(8)]
    ok_m, rk_m, msg_m = check_additive_update_rank(mult_pert, 1)
    assert (not ok_m) and rk_m == 8 and msg_m == "additive_rank_exceeds_budget"
    print("REJECT [NC9 B10_mult_as_additive]: %s (rank=%d)" % (msg_m, rk_m))
    rejected += 1

    # NC10 (B1): System-dependent child X'(h) promoted as a common output for P
    good_costs = [[Fraction(1), Fraction(3)], [Fraction(1), Fraction(3)]]
    ok_v, _, _ = check_common_child_threshold(good_costs, Fraction(2))
    assert ok_v
    bad_costs = [[Fraction(1), Fraction(3)], [Fraction(3), Fraction(1)]]
    ok_m, _, msg_m = check_common_child_threshold(bad_costs, Fraction(2))
    assert (not ok_m) and msg_m == "no_common_child"
    print("REJECT [NC10 B1_common_child_swap]: %s" % msg_m)
    rejected += 1

    # NC11 (B2): Transitive exclusion of Tier(c1), Tier(c2), Pathway2, Tier(c-SA)
    base_edges = {"W20-05": ["W19-05", "W19-03", "W19-04"], "W19-05": ["ETG", "ATG"]}
    base_tiers = {
        "W20-05": "Tier(a)/(b)",
        "W19-05": "Tier(a)/(b)",
        "W19-03": "Tier(a)/(b)",
        "W19-04": "Tier(a)/(b)",
        "ETG": "Tier(b)",
        "ATG": "Tier(b)",
    }
    ok_v, _ = check_pure_dag_tiers(base_edges, base_tiers, "W20-05")
    assert ok_v
    b2_msgs = []
    for bad_tier in ("Tier(c1)", "Tier(c2)", "Pathway2", "Tier(c-SA)"):
        mut_tiers = dict(base_tiers)
        mut_tiers["ATG"] = bad_tier
        ok_m, msg_m = check_pure_dag_tiers(base_edges, mut_tiers, "W20-05")
        assert (not ok_m) and msg_m.startswith("forbidden_tier_")
        b2_msgs.append(msg_m)
    print("REJECT [NC11 B2_transitive_tiers]: %d/4 blocked (%s)" % (len(b2_msgs), b2_msgs[0]))
    rejected += 1

    # NC12 (B5): Positive table |X_0| submitted as strict Walsh signing
    ok_v, _ = check_strict_walsh_orthant(x0, h2)
    assert ok_v
    ok_m, msg_m = check_strict_walsh_orthant(l0, h2)
    assert (not ok_m) and msg_m.startswith("sign_violation_")
    print("REJECT [NC12 B5_positive_not_walsh]: %s" % msg_m)
    rejected += 1

    # NC13 (B11): Supporting column slope jump > 99/1000 violates balanced slope bound delta_m <= p0/8
    delta_tol = p0 * Fraction(1, 8)
    ok_v, _, _ = check_balanced_slope_bound(Fraction(1) + delta_tol, delta_tol)
    assert ok_v
    jumped_slope = Fraction(11, 10)
    assert jumped_slope - (Fraction(1) + delta_tol) > Fraction(99, 1000)
    ok_m, diff_m, msg_m = check_balanced_slope_bound(jumped_slope, delta_tol)
    assert (not ok_m) and msg_m == "slope_jump_exceeds_tolerance"
    print("REJECT [NC13 B11_slope_jump]: %s (diff=%s)" % (msg_m, diff_m))
    rejected += 1

    # NC14 (B12): Incompatible per-panel duals combined simultaneously (same weight [3/4, 1/4])
    w_panel = [Fraction(3, 4), Fraction(1, 4)]
    ok_v, _ = check_simultaneous_panel_compatibility(
        [([Fraction(-1), Fraction(0)], Fraction(-1, 4))],
        [([Fraction(0), Fraction(-1)], Fraction(-1, 4))],
        w_panel,
    )
    assert ok_v
    ok_m, msg_m = check_simultaneous_panel_compatibility(
        [([Fraction(-1), Fraction(0)], Fraction(-3, 4))],
        [([Fraction(0), Fraction(-1)], Fraction(-3, 4))],
        w_panel,
    )
    assert (not ok_m) and msg_m == "panel_b_violated_0"
    print("REJECT [NC14 B12_panel_dual_conflict]: %s" % msg_m)
    rejected += 1

    # NC15: Over-budget rank exponent gamma = 1/3 > lambda / 2 rejected by decay checker
    ok_v, _, _ = check_decay_exponent(Fraction(3, 10), lambda_lo, lambda_hi)
    assert ok_v
    ok_m, _, msg_m = check_decay_exponent(Fraction(1, 3), lambda_lo, lambda_hi)
    assert (not ok_m) and msg_m == "exceeds_or_equals_lambda_over_2"
    print("REJECT [NC15 overbudget_rank_exponent]: %s" % msg_m)
    rejected += 1

    # NC16 (B4): Direct-sum folding 2^(h_sum / W) <= 2^(h_a / W) + 2^(h_b / W) at h_a = h_b = 0, h_sum = 2
    # Passes on unit-square corners (computed W = 2: 2 <= 2); fails when mutated to unit segment (W = 1: 4 > 2)
    square_verts = [(0, 0), (1, 0), (1, 1), (0, 1)]
    seg_verts = [(0, 0), (1, 0)]
    ok_v, lhs_v, rhs_v, _ = check_square_direct_sum_folding(0, 0, 2, square_verts)
    assert ok_v and lhs_v == Fraction(2) and rhs_v == Fraction(2)
    ok_m, lhs_m, rhs_m, msg_m = check_square_direct_sum_folding(0, 0, 2, seg_verts)
    assert (not ok_m) and lhs_m == Fraction(4) and rhs_m == Fraction(2) and msg_m == "folding_subadditivity_violated"
    print("REJECT [NC16 B4_unit_square_folding]: %s (lhs=%s > rhs=%s)" % (msg_m, lhs_m, rhs_m))
    rejected += 1

    # NC17 (Untranslated sharp cutoff on H_4): rank-3 update escapes det(T[V, V^perp]); rank-2 fails
    v_sub, vp_sub = [0, 1, 2, 3], [0, 4, 8, 12]
    u16_ok = [[Fraction(0) for _ in range(3)] for _ in range(16)]
    v16_ok = [[Fraction(0) for _ in range(3)] for _ in range(16)]
    for idx in range(3):
        u16_ok[v_sub[idx + 1]][idx] = Fraction(1)
        v16_ok[vp_sub[idx + 1]][idx] = Fraction(1)
    ok_v, det_v, _ = check_minor_escape(h4, h4, u16_ok, v16_ok, Fraction(1, 10), v_sub, vp_sub)
    assert ok_v and det_v == Fraction(1, 1000)
    u16_bad = [[Fraction(i + 1), Fraction((i % 3) + 1)] for i in range(16)]
    v16_bad = [[Fraction((j % 5) + 1), Fraction(j + 2)] for j in range(16)]
    ok_m, det_m, msg_m = check_minor_escape(h4, h4, u16_bad, v16_bad, Fraction(1, 1000), v_sub, vp_sub)
    assert (not ok_m) and det_m == 0 and msg_m == "minor_vanished"
    print("REJECT [NC17 untranslated_H4_minor_cutoff]: %s" % msg_m)
    rejected += 1

    # NC18 (B6): Low-rank additive escape on H_3 preserves high rank >= 7 (fails claimed rank <= 6 compression)
    low_rk_valid = multiply_matrices(
        [[Fraction(i + 1), Fraction((i % 2) + 1)] for i in range(8)],
        transpose_matrix([[Fraction(j + 1), Fraction((j % 3) + 1)] for j in range(8)]),
    )
    ok_v, rk_lv, _ = check_additive_update_rank(low_rk_valid, 6)
    assert ok_v and rk_lv <= 6
    h3_pert = add_scaled_matrix(h3, add_rk1, Fraction(1, 100))
    ok_m, rk_h3p, msg_m = check_additive_update_rank(h3_pert, 6)
    assert (not ok_m) and rk_h3p >= 7 and msg_m == "additive_rank_exceeds_budget"
    print("REJECT [NC18 B6_no_rank_collapse]: %s (rank=%d)" % (msg_m, rk_h3p))
    rejected += 1

    print("NEGATIVE CONTROLS: OK (%d/%d mutated fixtures rejected at intended predicates)" % (
        rejected, 18
    ))
    return rejected


def run_all_checks():
    """Run full W20-05 exact verification suite."""
    c2, lambda_lo, lambda_hi = verify_section2_constants_and_decay()
    c3 = verify_section3_escape_and_sharp_cutoff()
    c4 = verify_section4_covers_and_stability()
    c5 = verify_section5_second_variation()
    nc = verify_negative_controls(lambda_lo, lambda_hi)
    total = c2 + c3 + c4 + c5
    print("ALL W20-05 EXACT CHECKS VERIFIED (exact_positive_checks=%d, negative_controls_rejected=%d/18, floats_used=0)" % (
        total, nc
    ))


if __name__ == "__main__":
    run_all_checks()
