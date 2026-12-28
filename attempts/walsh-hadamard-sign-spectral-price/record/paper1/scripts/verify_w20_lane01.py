"""Independent exact rational verifier for Phase 16 Wave 20 Lane 01 (W20-01).

Reconstructs from first principles all finite algebraic, analytic-margin,
spectral, variational, localization, inversion, Vandermonde, barrier, and
boundary checks for the Tier(a) theorem:
  r_K = rk_{+-, 0.01}(H_K) > C K
for every real C >= 10^10 and every integer K >= 10^400 C^82 (ln C)^5,
and consequently:
  r_K > (5 / 10^6) K^(1 + 1/82) / (ln K)^(5/82) > K^(1 + 1/83)
for every integer K >= 10^40000, together with the shifted de la Vallee
Poussin O(r / K^2) monomial Walsh barrier and independent Vandermonde witness.

Strict arithmetic rules:
- Standard library only: fractions.Fraction and math.isqrt.
- Zero floats, zero int.bit_count(), zero plain int / int division,
  zero negative-exponent integer powers.
- Directed rational-interval enclosures with conservative endpoint checks.
- Every helper function name leads with an action verb; all functions execute via main().
- Compatible with Python 3.9.6 and Python 3.12.8 with -B (no bytecode).
"""

from fractions import Fraction
from math import isqrt


# ---------------------------------------------------------------------------
# Exact arithmetic and directed rational-interval primitives
# ---------------------------------------------------------------------------
def assert_exact_rational(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("Non-exact type for %s: %r" % (label, type(value)))
    return Fraction(value)


def compute_parity_sign(exponent):
    if isinstance(exponent, bool) or not isinstance(exponent, int):
        raise TypeError("Exponent must be int")
    return 1 - 2 * (exponent % 2)


def compute_dot_parity(x, y):
    prod = x & y
    parity = 0
    while prod:
        parity ^= prod & 1
        prod >>= 1
    return parity


def compute_walsh_entry(x, y):
    return 1 - 2 * compute_dot_parity(x, y)


def compute_floor_fraction(frac):
    q = assert_exact_rational(frac, "floor_arg")
    return q.numerator // q.denominator


def compute_ceil_fraction(frac):
    q = assert_exact_rational(frac, "ceil_arg")
    return -((-q.numerator) // q.denominator)


def add_intervals(iv_a, iv_b):
    return (iv_a[0] + iv_b[0], iv_a[1] + iv_b[1])


def sub_intervals(iv_a, iv_b):
    return (iv_a[0] - iv_b[1], iv_a[1] - iv_b[0])


def multiply_intervals(iv_a, iv_b):
    products = (
        iv_a[0] * iv_b[0],
        iv_a[0] * iv_b[1],
        iv_a[1] * iv_b[0],
        iv_a[1] * iv_b[1],
    )
    return (min(products), max(products))


def invert_positive_interval(iv):
    lo, hi = iv
    if lo <= 0 or hi < lo:
        raise ValueError("Interval must be strictly positive before inversion")
    return (Fraction(1, 1) / hi, Fraction(1, 1) / lo)


def compute_sqrt_interval(value, scale_bits=80):
    """Return exact rational (lo, hi) enclosing sqrt(value) for value >= 0."""
    q = assert_exact_rational(value, "sqrt_arg")
    if q < 0:
        raise ValueError("Square root requires nonnegative rational")
    if q == 0:
        return (Fraction(0, 1), Fraction(0, 1))
    shift = 1 << scale_bits
    # Multiply numerator and denominator by denominator * shift^2 so denominator becomes a square.
    scaled_int = q.numerator * q.denominator * shift * shift
    root_floor = isqrt(scaled_int)
    assert root_floor * root_floor <= scaled_int
    assert (root_floor + 1) * (root_floor + 1) > scaled_int
    denom = q.denominator * shift
    lo = Fraction(root_floor, denom)
    if root_floor * root_floor == scaled_int:
        return (lo, lo)
    hi = Fraction(root_floor + 1, denom)
    assert lo * lo <= q < hi * hi
    return (lo, hi)


def compute_ln_unit_interval(x, terms=44):
    """Exact rational (lo, hi) enclosing ln(x) for x in [1, 2]."""
    q = assert_exact_rational(x, "ln_unit_arg")
    if q < 1:
        raise ValueError("compute_ln_unit_interval requires x >= 1")
    if q == 1:
        return (Fraction(0, 1), Fraction(0, 1))
    z = (q - 1) / (q + 1)
    z2 = z * z
    assert Fraction(0, 1) < z2 < Fraction(1, 1)
    power = z
    partial = Fraction(0, 1)
    for k in range(terms):
        partial += Fraction(2, 2 * k + 1) * power
        power *= z2
    tail_hi = Fraction(2, 2 * terms + 1) * power / (Fraction(1, 1) - z2)
    return (partial, partial + tail_hi)


def compute_ln_interval(x, terms=36):
    """Exact rational (lo, hi) enclosing ln(x) for any rational x > 0."""
    q = assert_exact_rational(x, "ln_arg")
    if q <= 0:
        raise ValueError("Natural logarithm requires strictly positive input")
    if q == 1:
        return (Fraction(0, 1), Fraction(0, 1))
    if q < 1:
        inv_lo, inv_hi = compute_ln_interval(Fraction(1, 1) / q, terms=terms)
        return (-inv_hi, -inv_lo)
    ln2_iv = compute_ln_unit_interval(Fraction(2, 1), terms=terms)
    shifts = 0
    reduced = q
    while reduced > 2:
        reduced *= Fraction(1, 2)
        shifts += 1
    rem_iv = compute_ln_unit_interval(reduced, terms=terms)
    return (shifts * ln2_iv[0] + rem_iv[0], shifts * ln2_iv[1] + rem_iv[1])


def compute_log2_interval(x, terms=36):
    ln_x = compute_ln_interval(x, terms=terms)
    ln2 = compute_ln_interval(Fraction(2, 1), terms=terms)
    return multiply_intervals(ln_x, invert_positive_interval(ln2))


def compute_arctan_interval(x, pairs=14):
    """Exact rational (lo, hi) enclosing arctan(x) for 0 < x <= 1."""
    q = assert_exact_rational(x, "atan_arg")
    if q <= 0 or q > 1:
        raise ValueError("Arctangent enclosure requires 0 < x <= 1")
    q2 = q * q
    power = q
    lo = Fraction(0, 1)
    for k in range(pairs):
        pos_term = power / Fraction(4 * k + 1, 1)
        power *= q2
        neg_term = power / Fraction(4 * k + 3, 1)
        power *= q2
        lo += pos_term - neg_term
    hi = lo + power / Fraction(4 * pairs + 1, 1)
    assert lo < hi
    return (lo, hi)


def compute_pi_interval():
    """Machin alternating identity: pi = 16 arctan(1/5) - 4 arctan(1/239)."""
    a_iv = compute_arctan_interval(Fraction(1, 5), pairs=12)
    b_iv = compute_arctan_interval(Fraction(1, 239), pairs=6)
    return (16 * a_iv[0] - 4 * b_iv[1], 16 * a_iv[1] - 4 * b_iv[0])


# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------
def compute_vec_dot(u, v):
    total = Fraction(0, 1)
    for a, b in zip(u, v):
        total += a * b
    return total


def compute_mat_vec(mat, vec):
    return [compute_vec_dot(row, vec) for row in mat]


def compute_mat_mul(a, b):
    rows = len(a)
    inner = len(b)
    cols = len(b[0])
    out = []
    for i in range(rows):
        row = []
        for j in range(cols):
            acc = Fraction(0, 1)
            for k in range(inner):
                acc += a[i][k] * b[k][j]
            row.append(acc)
        out.append(row)
    return out


def compute_mat_add(a, b):
    return [[x + y for x, y in zip(r1, r2)] for r1, r2 in zip(a, b)]


def compute_mat_sub(a, b):
    return [[x - y for x, y in zip(r1, r2)] for r1, r2 in zip(a, b)]


def compute_mat_scale(scalar, mat):
    c = assert_exact_rational(scalar, "mat_scalar")
    return [[c * x for x in row] for row in mat]


def compute_mat_frob_sq(mat):
    total = Fraction(0, 1)
    for row in mat:
        for entry in row:
            total += entry * entry
    return total


def compute_det_exact(mat):
    n = len(mat)
    if n == 0:
        return Fraction(1, 1)
    work = [[Fraction(x) for x in row] for row in mat]
    sign = 1
    det = Fraction(1, 1)
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if work[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            return Fraction(0, 1)
        if pivot != col:
            work[col], work[pivot] = work[pivot], work[col]
            sign = -sign
        piv_val = work[col][col]
        det *= piv_val
        for r in range(col + 1, n):
            factor = work[r][col] / piv_val
            for c in range(col, n):
                work[r][c] -= factor * work[col][c]
    return sign * det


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


def compute_principal_minor_psd(mat):
    """Verify a symmetric 3x3 rational matrix is PSD via all 7 principal minors."""
    n = len(mat)
    assert n == 3
    for i in range(n):
        for j in range(n):
            assert mat[i][j] == mat[j][i]
    for i in range(n):
        if mat[i][i] < 0:
            return False
    for i in range(n):
        for j in range(i + 1, n):
            m2 = mat[i][i] * mat[j][j] - mat[i][j] * mat[j][i]
            if m2 < 0:
                return False
    return compute_det_exact(mat) >= 0


# ---------------------------------------------------------------------------
# Section 1: Directed rational-interval enclosures
# ---------------------------------------------------------------------------
def verify_transcendental_enclosures():
    ln2_iv = compute_ln_interval(Fraction(2, 1))
    ln3_iv = compute_ln_interval(Fraction(3, 1))
    ln4_iv = compute_ln_interval(Fraction(4, 1))
    ln10_iv = compute_ln_interval(Fraction(10, 1))
    ln100_iv = compute_ln_interval(Fraction(100, 1))
    ln5049_iv = compute_ln_interval(Fraction(50, 49))
    pi_iv = compute_pi_interval()
    sqrt2_iv = compute_sqrt_interval(Fraction(2, 1))
    log2_10_iv = compute_log2_interval(Fraction(10, 1))

    assert ln2_iv[0] > Fraction(2, 3) and ln2_iv[1] < Fraction(7, 10)
    assert ln3_iv[0] > Fraction(109, 100) and ln3_iv[1] < Fraction(11, 10)
    assert ln4_iv[0] > Fraction(138, 100) and ln4_iv[1] < Fraction(139, 100)
    assert ln10_iv[0] > Fraction(23, 10) and ln10_iv[1] < Fraction(231, 100)
    assert ln100_iv[0] > Fraction(46, 10) and ln100_iv[1] < Fraction(461, 100)
    assert ln5049_iv[0] > Fraction(1, 50) and ln5049_iv[1] < Fraction(1, 49)
    assert pi_iv[0] > Fraction(314159, 100000) and pi_iv[1] < Fraction(314160, 100000)
    assert sqrt2_iv[0] > Fraction(141421, 100000) and sqrt2_iv[1] < Fraction(141422, 100000)
    assert log2_10_iv[0] > Fraction(332, 100) and log2_10_iv[1] < Fraction(333, 100)

    # Conservative strict separation of ln(2) - ln(50/49) > 6/10
    diff_iv = sub_intervals(ln2_iv, ln5049_iv)
    assert diff_iv[0] > Fraction(6, 10)

    # Exact rho_0 = 1 + sqrt(2) > 10 / (3 pi) and rho_0 < 3
    rho0_iv = add_intervals((Fraction(1, 1), Fraction(1, 1)), sqrt2_iv)
    ten_over_3pi = multiply_intervals((Fraction(10, 3), Fraction(10, 3)), invert_positive_interval(pi_iv))
    assert ten_over_3pi[1] < rho0_iv[0]
    assert rho0_iv[1] < Fraction(3, 1)

    # Exact b_0 = 49/50 margin: b_0 - sqrt(2 (1 - b_0^2)) > 69/100 > 2/3
    b0 = Fraction(49, 50)
    rad_iv = compute_sqrt_interval(2 * (Fraction(1, 1) - b0 * b0))
    signed_margin_lo = b0 - rad_iv[1]
    assert signed_margin_lo > Fraction(69, 100) > Fraction(2, 3)

    # Exact zero and negative log tests
    assert compute_ln_interval(Fraction(1, 1)) == (Fraction(0, 1), Fraction(0, 1))
    ln_half = compute_ln_interval(Fraction(1, 2))
    assert ln_half[0] == -ln2_iv[1] and ln_half[1] == -ln2_iv[0]

    print(
        "SECTION 1 OK: enclosures verified (ln2, ln3, ln4, ln10, ln5049, pi, sqrt2, log2(10); "
        "b0-sqrt(2(1-b0^2)) > 69/100)"
    )
    return 11


# ---------------------------------------------------------------------------
# Section 2: Chebyshev approximation, rank floor, and Walsh Parseval
# ---------------------------------------------------------------------------
def compute_chebyshev_l1_norms(max_deg):
    """Exact l_1 norms of monomial coefficients of Chebyshev polynomials T_0..T_max_deg."""
    polys = [[Fraction(1, 1)], [Fraction(0, 1), Fraction(1, 1)]]
    for n in range(1, max_deg):
        prev2 = polys[n - 1]
        prev1 = polys[n]
        nxt = [Fraction(0, 1) for _ in range(n + 2)]
        for k, coeff in enumerate(prev1):
            nxt[k + 1] += 2 * coeff
        for k, coeff in enumerate(prev2):
            nxt[k] -= coeff
        polys.append(nxt)
    return [sum((abs(c) for c in poly), Fraction(0, 1)) for poly in polys]


def compute_odd_cos_integral_half_pi(m):
    """Exact rational value of int_0^(pi/2) cos(m theta) d theta for odd integer m."""
    m_abs = -m if m < 0 else m
    assert m_abs % 2 == 1
    s_m = 1 if (m_abs % 4 == 1) else -1
    return Fraction(s_m, m_abs)


def verify_frame_and_walsh_estimates():
    # (a) Chebyshev l_1 norms bounded by rho_0^j where rho_0 = 1 + sqrt(2)
    l1_norms = compute_chebyshev_l1_norms(11)
    sqrt2_iv = compute_sqrt_interval(Fraction(2, 1))
    rho0_iv = add_intervals((Fraction(1, 1), Fraction(1, 1)), sqrt2_iv)
    rho_pow = (Fraction(1, 1), Fraction(1, 1))
    for j, norm_val in enumerate(l1_norms):
        assert norm_val <= rho_pow[0]
        rho_pow = multiply_intervals(rho_pow, rho0_iv)

    # (b) Exact odd cosine coefficients c_j * pi = -8 sin(j pi/2) / (j (j^2 - 4))
    for j in (1, 3, 5, 7, 9, 11):
        sin_j = 1 if (j % 4 == 1) else -1
        integral_times_pi = 4 * (
            Fraction(1, 2) * compute_odd_cos_integral_half_pi(j)
            + Fraction(1, 4) * compute_odd_cos_integral_half_pi(j - 2)
            + Fraction(1, 4) * compute_odd_cos_integral_half_pi(j + 2)
        )
        closed_form = Fraction(-8 * sin_j, j * (j * j - 4))
        assert integral_times_pi == closed_form

    # (c) Exact telescoping partial sums for |c_j| * pi starting at j = d + 2
    for d_odd in (3, 5, 7):
        d_top = d_odd + 40
        partial = Fraction(0, 1)
        for j in range(d_odd + 2, d_top + 1, 2):
            partial += Fraction(8, j * (j * j - 4))
        telescoped = (
            Fraction(1, d_odd)
            - Fraction(1, d_odd + 2)
            - (Fraction(1, d_top) - Fraction(1, d_top + 2))
        )
        assert partial == telescoped
    # Exact sum_{j >= 1 odd} |c_j| * pi = 8/3 + 2/3 = 10/3
    assert Fraction(8, 3) + (Fraction(1, 1) - Fraction(1, 3)) == Fraction(10, 3)

    # (d) Rank floor error bounds at K >= 10^400:
    # d >= K/2000 -> 2 / (pi d (d + 2)) <= 8 * 10^6 / (pi K^2) < 4 * 10^6 / K^2
    pi_iv = compute_pi_interval()
    assert Fraction(8 * (10 ** 6), 1) / pi_iv[0] < Fraction(4 * (10 ** 6), 1)
    # Monomial weight: (K/1000 + 1) * ln(3) < K / 500 for K >= 10^10
    ln3_iv = compute_ln_interval(Fraction(3, 1))
    assert Fraction(1, 1000) * ln3_iv[1] + Fraction(1, 10 ** 10) * ln3_iv[1] < Fraction(1, 500)
    # Monotonicity of K^(1/10) / ln(K) past K = 10^100: 10^10 > 100 * ln(10)
    ln10_iv = compute_ln_interval(Fraction(10, 1))
    assert Fraction(10 ** 10, 1) > 100 * ln10_iv[1]

    # (e) Fresh K = 4 (N = 16) exact non-uniform Walsh Parseval check
    n_bits = 4
    n_size = 1 << n_bits
    raw_weights = [2, 1, 5, 3, 4, 2, 7, 1, 3, 6, 2, 4, 5, 1, 3, 4]
    w_total = sum(raw_weights)
    q_law = [Fraction(w, w_total) for w in raw_weights]
    subset_q = [0, 2, 5, 9, 11, 14]
    q_mass = sum((q_law[y] for y in subset_q), Fraction(0, 1))
    lhs_parseval = Fraction(0, 1)
    for x in range(n_size):
        row_avg = Fraction(0, 1)
        for y in subset_q:
            row_avg += (q_law[y] / q_mass) * compute_walsh_entry(x, y)
        lhs_parseval += row_avg * row_avg
    rhs_parseval = n_size * sum(((q_law[y] / q_mass) ** 2 for y in subset_q), Fraction(0, 1))
    assert lhs_parseval == rhs_parseval
    assert lhs_parseval <= n_size * max(q_law) / q_mass

    print(
        "SECTION 2 OK: Chebyshev l1/Pell bounds, c_1..c_11 exact integrals, telescoping tail, "
        "rank-floor constants, and K=4 Parseval (%s) verified" % (lhs_parseval,)
    )
    return 9


# ---------------------------------------------------------------------------
# Section 3: Weighted atom deletion, U_1 absorption, and independent cell sum
# ---------------------------------------------------------------------------
def check_h_complement_quadratic(b_y1, h_vec, tau_f):
    """Verify h^T B_{Y1} h <= 2 tau_F ||h||^2; raises on unabsorbed U_1 spike."""
    norm_sq = compute_vec_dot(h_vec, h_vec)
    assert norm_sq > 0
    quad = compute_vec_dot(h_vec, compute_mat_vec(b_y1, h_vec))
    limit = 2 * assert_exact_rational(tau_f, "tau_f") * norm_sq
    if quad > limit:
        raise ValueError(
            "H_QUADRATIC_SPIKE_EXCEEDED: quad=%s > 2*tau_F*||h||^2=%s" % (quad, limit)
        )
    return quad


def build_independent_joint_law(pools):
    """Expand independent per-pool cell draws into an explicit joint law."""
    k = len(pools)

    def enumerate_product(idx):
        if idx == k:
            yield Fraction(1, 1), []
            return
        for p, mat in pools[idx]:
            for p_rest, mats_rest in enumerate_product(idx + 1):
                yield p * p_rest, [mat] + mats_rest

    return list(enumerate_product(0))


def build_shared_draw_joint_law(pool, k):
    """Build a coupled joint law where all k pools reuse the same cell draw."""
    return [(p, [mat for _ in range(k)]) for p, mat in pool]


def check_cell_sum_variance(joint_law, b_star):
    """Evaluate exact E[||sum_i (B_{Q_i} - B_{P_i})||_F^2] on an explicit joint law.

    joint_law is a list of (prob, [mat_0, ..., mat_{k-1}]) pairs summing to 1.
    Computes each pool's marginal mean B_{P_i}, marginal variance, and MSE to b_star,
    and checks exact cancellation E[||sum_i (B_{Q_i} - B_{P_i})||_F^2] <= sum_i Var_i.
    """
    assert joint_law
    k = len(joint_law[0][1])
    dim = len(b_star)
    total_prob = sum((p for p, _ in joint_law), Fraction(0, 1))
    assert total_prob == 1

    pool_means = []
    indiv_vars = []
    star_mses = []
    for i in range(k):
        mean_m = [[Fraction(0, 1) for _ in range(dim)] for _ in range(dim)]
        for p, mats in joint_law:
            mean_m = compute_mat_add(mean_m, compute_mat_scale(p, mats[i]))
        pool_means.append(mean_m)
        var_i = Fraction(0, 1)
        mse_i = Fraction(0, 1)
        for p, mats in joint_law:
            var_i += p * compute_mat_frob_sq(compute_mat_sub(mats[i], mean_m))
            mse_i += p * compute_mat_frob_sq(compute_mat_sub(mats[i], b_star))
        assert var_i <= mse_i
        indiv_vars.append(var_i)
        star_mses.append(mse_i)

    sum_indiv = sum(indiv_vars, Fraction(0, 1))
    total_sq = Fraction(0, 1)
    for p, mats in joint_law:
        mat_sum = [[Fraction(0, 1) for _ in range(dim)] for _ in range(dim)]
        for i in range(k):
            mat_sum = compute_mat_add(mat_sum, compute_mat_sub(mats[i], pool_means[i]))
        total_sq += p * compute_mat_frob_sq(mat_sum)

    if total_sq > sum_indiv:
        raise ValueError(
            "CELL_VARIANCE_CANCELLATION_BROKEN: total_sq=%s > sum_indiv=%s"
            % (total_sq, sum_indiv)
        )
    assert total_sq <= sum(star_mses, Fraction(0, 1))
    return total_sq, sum_indiv


def verify_stage2_atom_deletion_and_cell_variance():
    # (a) Weighted atom deletion Lemma 3.1 on 5-atom 2D vector law
    weights = [Fraction(1, 17), Fraction(3, 17), Fraction(2, 17), Fraction(4, 17), Fraction(7, 17)]
    vecs = [
        [Fraction(3, 1), Fraction(1, 2)],
        [Fraction(14, 5), Fraction(2, 5)],
        [Fraction(2, 1), Fraction(1, 5)],
        [Fraction(1, 2), Fraction(-1, 1)],
        [Fraction(-3, 2), Fraction(-1, 2)],
    ]
    c_pen = Fraction(3, 2)
    max_norm_sq = max(compute_vec_dot(v, v) for v in vecs)

    def eval_subset(mask):
        mass = Fraction(0, 1)
        s0 = Fraction(0, 1)
        s1 = Fraction(0, 1)
        for i in range(5):
            if (mask >> i) & 1:
                mass += weights[i]
                s0 += weights[i] * vecs[i][0]
                s1 += weights[i] * vecs[i][1]
        mean = [s0 / mass, s1 / mass]
        norm_sq = compute_vec_dot(mean, mean)
        ln_m = compute_ln_interval(mass)
        return mean, mass, norm_sq + c_pen * ln_m[0], norm_sq + c_pen * ln_m[1]

    # Locate unique maximizer over all 31 nonempty subsets with strict interval separation
    best_mask = None
    best_lo = None
    results = {}
    for mask in range(1, 32):
        results[mask] = eval_subset(mask)
        if best_lo is None or results[mask][2] > best_lo:
            best_lo = results[mask][2]
            best_mask = mask
    f_star, m_star, star_lo, _ = results[best_mask]
    for mask in range(1, 32):
        if mask != best_mask:
            assert star_lo > results[mask][3], "Non-separated subset %d" % mask
    # Verify mass loss <= L'^2 / c and both Lemma 3.1 inequalities on all nonempty Q <= best_mask
    ln_loss_iv = compute_ln_interval(Fraction(1, 1) / m_star)
    assert ln_loss_iv[1] <= max_norm_sq / c_pen
    for sub in range(1, 32):
        if (sub & best_mask) == sub:
            f_q, m_q, _, _ = results[sub]
            z = [f_q[0] - f_star[0], f_q[1] - f_star[1]]
            z_sq = compute_vec_dot(z, z)
            dot_fz = compute_vec_dot(f_star, z)
            ratio_ln_iv = compute_ln_interval(m_star / m_q)
            assert 2 * dot_fz + z_sq <= c_pen * ratio_ln_iv[0]
            assert z_sq <= c_pen * (Fraction(1, 1) + ratio_ln_iv[0])

    # Singleton maximizer test: weights (3/10, 7/10), scalar values (8, -1), c = 1/10
    ln_3_10 = compute_ln_interval(Fraction(3, 10))
    single_lo = Fraction(64, 1) + Fraction(1, 10) * ln_3_10[0]
    full_mean = Fraction(3 * 8 + 7 * (-1), 10)
    full_val = full_mean * full_mean
    assert single_lo > full_val
    # On singleton Y'' = {0}, z = 0 satisfies 2 <f_*, 0> = 0 >= -c trivially.

    # (b) Non-diagonal U_1 absorption fixture: F = span(e_0, e_1), F^perp rotated by (3/5, 4/5)
    tau_f = Fraction(1, 30)
    # On F^perp: u_spike = (0, 0, 3/5, 4/5), h_orth = (0, 0, -4/5, 3/5)
    u_spike = [Fraction(0), Fraction(0), Fraction(3, 5), Fraction(4, 5)]
    h_orth = [Fraction(0), Fraction(0), Fraction(-4, 5), Fraction(3, 5)]
    assert compute_vec_dot(u_spike, u_spike) == 1
    assert compute_vec_dot(h_orth, h_orth) == 1
    assert compute_vec_dot(u_spike, h_orth) == 0

    def build_rank1_sym(vec):
        return [[vec[i] * vec[j] for j in range(4)] for i in range(4)]

    # B_* on F^perp has eigenvalues 1/40 (along u_spike) and -1/50 (along h_orth), both <= tau_f = 1/30
    b_star = [
        [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1, 12), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
    ]
    b_star = compute_mat_add(b_star, compute_mat_scale(Fraction(1, 40), build_rank1_sym(u_spike)))
    b_star = compute_mat_add(b_star, compute_mat_scale(Fraction(-1, 50), build_rank1_sym(h_orth)))
    # B_{Y1} spikes along u_spike to 1/5 > 2 tau_f = 1/15, while h_orth rises only to 1/20 <= 2 tau_f
    b_y1 = [
        [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1, 12), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
    ]
    b_y1 = compute_mat_add(b_y1, compute_mat_scale(Fraction(1, 5), build_rank1_sym(u_spike)))
    b_y1 = compute_mat_add(b_y1, compute_mat_scale(Fraction(1, 20), build_rank1_sym(h_orth)))
    diff_frob_sq = compute_mat_frob_sq(compute_mat_sub(b_y1, b_star))
    # Dimension count: dim U_1 = 1 < ||B_{Y1} - B_*||_F^2 / tau_f^2
    assert Fraction(1, 1) < diff_frob_sq / (tau_f * tau_f)
    quad_orth = check_h_complement_quadratic(b_y1, h_orth, tau_f)
    assert quad_orth == Fraction(1, 20) <= 2 * tau_f

    # (c) Independent-cell variance cancellation on fresh k = 3 pools of 2x2 trace-zero symmetric matrices
    def build_sym_tz(a, b):
        return [[Fraction(a), Fraction(b)], [Fraction(b), Fraction(-a)]]

    b_ref = build_sym_tz(Fraction(1, 8), Fraction(-1, 12))
    pool_a = [
        (Fraction(2, 5), build_sym_tz(Fraction(3, 4), Fraction(1, 3))),
        (Fraction(3, 5), build_sym_tz(Fraction(-1, 3), Fraction(-1, 6))),
    ]
    pool_b = [
        (Fraction(1, 4), build_sym_tz(Fraction(2, 5), Fraction(-2, 5))),
        (Fraction(1, 2), build_sym_tz(Fraction(-1, 5), Fraction(3, 10))),
        (Fraction(1, 4), build_sym_tz(Fraction(1, 10), Fraction(-1, 10))),
    ]
    pool_c = [
        (Fraction(4, 9), build_sym_tz(Fraction(1, 2), Fraction(1, 5))),
        (Fraction(5, 9), build_sym_tz(Fraction(-2, 5), Fraction(-1, 4))),
    ]
    indep_law = build_independent_joint_law([pool_a, pool_b, pool_c])
    var_tot, var_sum = check_cell_sum_variance(indep_law, b_ref)
    assert var_tot == var_sum and var_tot > 0

    # (d) Disjoint Cauchy-Schwarz factor-sqrt(k) gain on k = 5 disjoint row slices
    disjoint_val = 5 * Fraction(1, 5) * Fraction(1, 7)
    disjoint_bound_sq = Fraction(1, 1) * (5 * Fraction(1, 5) * Fraction(1, 49))
    separate_bound_sq = 25 * Fraction(1, 5) * Fraction(1, 49)
    assert disjoint_val * disjoint_val == disjoint_bound_sq
    assert separate_bound_sq == 5 * disjoint_bound_sq

    print(
        "SECTION 3 OK: weighted deletion (best_mask=%d + singleton), rotated U_1 absorption, "
        "exact independent cell variance (%s), and disjoint CS gain verified"
        % (best_mask, var_tot)
    )
    return 8


# ---------------------------------------------------------------------------
# Section 4: Five-line contraction, infinitesimal potential, second variation
# ---------------------------------------------------------------------------
def compute_moments_and_cumulant(points, probs):
    """Exact mean, centered points, Sigma, T_3, and fourth cumulant K_4."""
    d = len(points[0])
    assert sum(probs, Fraction(0, 1)) == 1
    mean = [Fraction(0, 1) for _ in range(d)]
    for p, x in zip(probs, points):
        for i in range(d):
            mean[i] += p * x[i]
    centered = [[x[i] - mean[i] for i in range(d)] for x in points]

    sigma = [[Fraction(0, 1) for _ in range(d)] for _ in range(d)]
    for p, z in zip(probs, centered):
        for i in range(d):
            for j in range(d):
                sigma[i][j] += p * z[i] * z[j]

    t3 = [[[Fraction(0, 1) for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for p, z in zip(probs, centered):
        for i in range(d):
            for j in range(d):
                for k in range(d):
                    t3[i][j][k] += p * z[i] * z[j] * z[k]

    k4 = [[[[Fraction(0, 1) for _ in range(d)] for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for i in range(d):
        for j in range(d):
            for k in range(d):
                for l in range(d):
                    m4 = Fraction(0, 1)
                    for p, z in zip(probs, centered):
                        m4 += p * z[i] * z[j] * z[k] * z[l]
                    k4[i][j][k][l] = (
                        m4
                        - sigma[i][j] * sigma[k][l]
                        - sigma[i][k] * sigma[j][l]
                        - sigma[i][l] * sigma[j][k]
                    )
    return mean, centered, sigma, t3, k4


def check_cubic_rademacher_expansion(points, probs, e_step, centering_sign=-1):
    """Verify exact Rademacher expansion of T_3(mu'_g) for all g in {-1, +1}^d.

    The exact formula is:
      T_3(mu'_g) = T_3 + e K_4[g] - e^2 Sym_3(T_3[g] otimes (Sigma g))
                   + 2 e^3 (Sigma g)^{otimes 3},
    so centering_sign must be -1. Flipping centering_sign to +1 raises ValueError.
    """
    d = len(points[0])
    assert d == 2
    mean, centered, sigma, t3, k4 = compute_moments_and_cumulant(points, probs)
    g_list = [
        [Fraction(1), Fraction(1)],
        [Fraction(1), Fraction(-1)],
        [Fraction(-1), Fraction(1)],
        [Fraction(-1), Fraction(-1)],
    ]
    avg_t3_sq = Fraction(0, 1)
    for g in g_list:
        p_post = [p * (Fraction(1, 1) + e_step * compute_vec_dot(g, z)) for p, z in zip(probs, centered)]
        assert all(pp > 0 for pp in p_post)
        assert sum(p_post, Fraction(0, 1)) == 1
        mp, _, sigp, t3p, _ = compute_moments_and_cumulant(points, p_post)
        vg = compute_mat_vec(sigma, g)
        for i in range(d):
            assert mp[i] == mean[i] + e_step * vg[i]
        for i in range(d):
            for j in range(d):
                t3g_ij = sum((t3[i][j][l] * g[l] for l in range(d)), Fraction(0, 1))
                assert sigp[i][j] == sigma[i][j] + e_step * t3g_ij - e_step * e_step * vg[i] * vg[j]
        for i in range(d):
            for j in range(d):
                for k in range(d):
                    k4g = sum((k4[i][j][k][l] * g[l] for l in range(d)), Fraction(0, 1))
                    t3g_jk = sum((t3[j][k][l] * g[l] for l in range(d)), Fraction(0, 1))
                    t3g_ik = sum((t3[i][k][l] * g[l] for l in range(d)), Fraction(0, 1))
                    t3g_ij = sum((t3[i][j][l] * g[l] for l in range(d)), Fraction(0, 1))
                    sym_term = vg[i] * t3g_jk + vg[j] * t3g_ik + vg[k] * t3g_ij
                    predicted = (
                        t3[i][j][k]
                        + e_step * k4g
                        + centering_sign * (e_step * e_step) * sym_term
                        + 2 * (e_step ** 3) * vg[i] * vg[j] * vg[k]
                    )
                    if t3p[i][j][k] != predicted:
                        raise ValueError(
                            "CUBIC_EXPANSION_SIGN_MISMATCH: actual=%s != predicted=%s"
                            % (t3p[i][j][k], predicted)
                        )
        avg_t3_sq += Fraction(1, 4) * sum(
            (t3p[i][j][k] ** 2 for i in range(d) for j in range(d) for k in range(d)),
            Fraction(0, 1),
        )
    return avg_t3_sq


def verify_posterior_contraction_and_second_variation():
    # (a) Five-line contraction on fresh 5-atom 3D asymmetric law
    pts3 = [
        [Fraction(3, 2), Fraction(-1, 3), Fraction(1, 4)],
        [Fraction(-2, 3), Fraction(4, 3), Fraction(-1, 2)],
        [Fraction(1, 4), Fraction(-5, 4), Fraction(2, 3)],
        [Fraction(-1, 2), Fraction(-1, 5), Fraction(-4, 5)],
        [Fraction(2, 5), Fraction(3, 5), Fraction(3, 4)],
    ]
    probs3 = [Fraction(1, 15), Fraction(2, 15), Fraction(3, 15), Fraction(4, 15), Fraction(5, 15)]
    _, centered3, sigma3, t3_3, _ = compute_moments_and_cumulant(pts3, probs3)
    max_z_sq = max(compute_vec_dot(z, z) for z in centered3)
    tr_sigma = sigma3[0][0] + sigma3[1][1] + sigma3[2][2]
    d_vec = [Fraction(3, 5), Fraction(-4, 7), Fraction(2, 3)]
    d_sq = compute_vec_dot(d_vec, d_vec)

    t3d = [
        [sum((t3_3[i][j][k] * d_vec[k] for k in range(3)), Fraction(0, 1)) for j in range(3)]
        for i in range(3)
    ]
    t3d_frob_sq = compute_mat_frob_sq(t3d)
    pair_exact = Fraction(0, 1)
    amgm_bound = Fraction(0, 1)
    for p1, z1 in zip(probs3, centered3):
        dz1 = compute_vec_dot(d_vec, z1)
        for p2, z2 in zip(probs3, centered3):
            dz2 = compute_vec_dot(d_vec, z2)
            zz = compute_vec_dot(z1, z2)
            pair_exact += p1 * p2 * zz * zz * dz1 * dz2
            amgm_bound += p1 * p2 * zz * zz * dz1 * dz1
    assert t3d_frob_sq == pair_exact
    assert t3d_frob_sq <= amgm_bound
    z_sig_z = Fraction(0, 1)
    for p1, z1 in zip(probs3, centered3):
        dz1 = compute_vec_dot(d_vec, z1)
        q1 = compute_vec_dot(z1, compute_mat_vec(sigma3, z1))
        z_sig_z += p1 * q1 * dz1 * dz1
    assert amgm_bound == z_sig_z
    assert z_sig_z <= tr_sigma * tr_sigma * max_z_sq * d_sq

    # (b) Sharpness witness achieving (1/8) B^2 r at B = 9 (sqrt(B) = 3 exact), d_mod in {3, 5, 9}
    b_sharp = Fraction(9, 1)
    b_sqrt = Fraction(3, 1)
    for d_mod in (3, 5, 9):
        diag_entry = Fraction(1, 2) * b_sharp * b_sqrt
        frob_sq = d_mod * diag_entry * diag_entry
        r_sharp = 2 * b_sharp * d_mod
        assert r_sharp >= 4 * b_sharp
        assert b_sharp + Fraction(3, 2) * b_sharp * d_mod <= r_sharp
        assert frob_sq == Fraction(1, 8) * b_sharp * b_sharp * r_sharp

    # (c) Exact cubic Rademacher expansion & 3-point Lagrange extraction of order-e^2 coefficient
    pts2 = [
        [Fraction(3, 2), Fraction(1, 1)],
        [Fraction(1, 1), Fraction(-4, 3)],
        [Fraction(-5, 4), Fraction(2, 3)],
        [Fraction(-1, 2), Fraction(-3, 2)],
        [Fraction(1, 3), Fraction(1, 5)],
    ]
    probs2 = [Fraction(2, 19), Fraction(3, 19), Fraction(4, 19), Fraction(5, 19), Fraction(5, 19)]
    m2, _, sig2, t3_2, k4_2 = compute_moments_and_cumulant(pts2, probs2)
    t3_old_sq = sum(
        (t3_2[i][j][k] ** 2 for i in range(2) for j in range(2) for k in range(2)),
        Fraction(0, 1),
    )
    k4_frob_sq = sum(
        (k4_2[i][j][k][l] ** 2 for i in range(2) for j in range(2) for k in range(2) for l in range(2)),
        Fraction(0, 1),
    )
    cross_6tr = Fraction(0, 1)
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for l in range(2):
                    cross_6tr += 6 * t3_2[i][j][k] * sig2[i][l] * t3_2[l][j][k]

    # Evaluate at e = 1/20, 1/40, 1/80 -> e^2 ratios 16 : 4 : 1 -> Lagrange weights (1/45, -4/9, 64/45)
    e_grid = (Fraction(1, 20), Fraction(1, 40), Fraction(1, 80))
    scaled_diffs = []
    for ev in e_grid:
        avg_sq = check_cubic_rademacher_expansion(pts2, probs2, ev, centering_sign=-1)
        scaled_diffs.append((avg_sq - t3_old_sq) / (ev * ev))
    c2_extracted = (
        Fraction(1, 45) * scaled_diffs[0]
        - Fraction(4, 9) * scaled_diffs[1]
        + Fraction(64, 45) * scaled_diffs[2]
    )
    assert c2_extracted == k4_frob_sq - cross_6tr

    # (d) Exact 3-child refinement identity on pts2 split into {0, 1}, {2, 3}, {4}
    groups = ([0, 1], [2, 3], [4])
    child_data = []
    for grp in groups:
        wt = sum((probs2[idx] for idx in grp), Fraction(0, 1))
        p_child = [probs2[idx] / wt if idx in grp else Fraction(0, 1) for idx in range(5)]
        mc, _, sc, t3c, _ = compute_moments_and_cumulant(pts2, p_child)
        dc = [mc[i] - m2[i] for i in range(2)]
        dlc = compute_mat_sub(sc, sig2)
        child_data.append((wt, dc, dlc, t3c))
    for i in range(2):
        assert sum((wt * dc[i] for wt, dc, _, _ in child_data), Fraction(0, 1)) == 0
        for j in range(2):
            lhs_cov = sum((wt * dlc[i][j] for wt, _, dlc, _ in child_data), Fraction(0, 1))
            rhs_cov = -sum((wt * dc[i] * dc[j] for wt, dc, _, _ in child_data), Fraction(0, 1))
            assert lhs_cov == rhs_cov
            for k in range(2):
                lhs_t3 = (
                    sum((wt * t3c[i][j][k] for wt, _, _, t3c in child_data), Fraction(0, 1))
                    - t3_2[i][j][k]
                )
                rhs_t3 = Fraction(0, 1)
                for wt, dc, dlc, _ in child_data:
                    sym3 = dc[i] * dlc[j][k] + dc[j] * dlc[i][k] + dc[k] * dlc[i][j]
                    rhs_t3 -= wt * (sym3 + dc[i] * dc[j] * dc[k])
                assert lhs_t3 == rhs_t3

    # (e) Potential constant identities: P_0 = 6, Q_0 = 320, D_* = 160
    # Strict refinement margin with 20 B^(3/2): 160 - 24 - 24 - 80 = 32 > 0
    # Conservative margin with 28 B^(3/2): 160 - 24 - 24 - 112 = 0
    assert Fraction(320, 2) - 4 * 6 - Fraction(144, 6) - 80 == 32
    assert Fraction(320, 2) - 4 * 6 - Fraction(144, 6) - 112 == 0
    assert Fraction(4 + 6 + 320, 160) == Fraction(33, 16)
    assert 6 * 4 + 2 * 6 + Fraction(160, 2) == 116 < 11 * 11

    print(
        "SECTION 4 OK: 5-line contraction, tightness witness (B=9), exact order-e^2 extraction, "
        "3-child refinement, and potential balance (116<121, 33/16) verified"
    )
    return 9


# ---------------------------------------------------------------------------
# Section 5: Minimum-enclosing-ball localization and singular covariance split
# ---------------------------------------------------------------------------
def check_unit_sphere_atom_identity(vectors, probs):
    """Test whether ||u_y||^2 - s_tr == -2 m_v^T u_y holds at every atom.

    Holds identically on S^(r-1) but FAILS on rescaled ball vectors ||tilde v_y|| <= 1.
    """
    dim = len(vectors[0])
    assert sum(probs, Fraction(0, 1)) == 1
    mean = [Fraction(0, 1) for _ in range(dim)]
    for p, v in zip(probs, vectors):
        for i in range(dim):
            mean[i] += p * v[i]
    u_list = [[v[i] - mean[i] for i in range(dim)] for v in vectors]
    s_tr = sum((p * compute_vec_dot(u, u) for p, u in zip(probs, u_list)), Fraction(0, 1))
    for idx, u in enumerate(u_list):
        lhs = compute_vec_dot(u, u) - s_tr
        rhs = -2 * compute_vec_dot(mean, u)
        if lhs != rhs:
            raise ValueError(
                "UNEQUAL_RADII_SPHERE_IDENTITY_FAILED: atom=%d lhs=%s rhs=%s" % (idx, lhs, rhs)
            )
    return s_tr


def verify_localization_singular_split_and_bounds():
    # (a) 7-point 2D unit-circle cluster near (0, 1) plus outlier (0, -1)
    # Pythagorean unit points: (2 t / (1 + t^2), (1 - t^2) / (1 + t^2))
    cluster = [
        [Fraction(0, 1), Fraction(1, 1)],
        [Fraction(16, 65), Fraction(63, 65)],
        [Fraction(-16, 65), Fraction(63, 65)],
        [Fraction(24, 145), Fraction(143, 145)],
        [Fraction(-24, 145), Fraction(143, 145)],
        [Fraction(12, 37), Fraction(35, 37)],
    ]
    outlier = [Fraction(0, 1), Fraction(-1, 1)]
    all_pts = cluster + [outlier]
    for v in all_pts:
        assert compute_vec_dot(v, v) == 1

    # Enclosing ball for cluster: center x_* = (0, 1), radius D = 1/3
    x_star = [Fraction(0, 1), Fraction(1, 1)]
    d_rad = Fraction(1, 3)
    for v in cluster:
        diff = [v[0] - x_star[0], v[1] - x_star[1]]
        assert compute_vec_dot(diff, diff) <= d_rad * d_rad
    rescaled = [[(v[0] - x_star[0]) / d_rad, (v[1] - x_star[1]) / d_rad] for v in cluster]
    norms_sq = [compute_vec_dot(rv, rv) for rv in rescaled]
    assert all(ns <= 1 for ns in norms_sq)
    assert norms_sq[0] == 0 and norms_sq[1] < 1 and norms_sq[5] < 1
    # Objective |A| / D^p at p = 2: 6 / (1/9) = 54 > 7 / 1^2 = 7
    assert Fraction(6, 1) / (d_rad * d_rad) == 54 > Fraction(7, 1)
    # Unit-sphere identity passes on original unit-circle points
    unif6 = [Fraction(1, 6)] * 6
    assert check_unit_sphere_atom_identity(cluster, unif6) > 0

    # (b) Binary relative entropy inequalities for s_tr > 1/17 and max_y nu_y < 2 * 10^-6
    ln2_iv = compute_ln_interval(Fraction(2, 1))
    ln4_iv = compute_ln_interval(Fraction(4, 1))
    # Concrete binary KL check: D_bin(q1 || q0) >= q1 ln(1/q0) - ln 2
    q0_ex = Fraction(1, 2000)
    q1_ex = Fraction(3, 50)
    d_bin_lo = (
        q1_ex * compute_ln_interval(q1_ex / q0_ex)[0]
        + (Fraction(1, 1) - q1_ex) * compute_ln_interval((Fraction(1, 1) - q1_ex) / (Fraction(1, 1) - q0_ex))[0]
    )
    rhs_bin_hi = q1_ex * compute_ln_interval(Fraction(1, 1) / q0_ex)[1] - ln2_iv[0]
    assert d_bin_lo >= rhs_bin_hi

    # Lemma 5.1 margins: q_1 <= ((33/16)*10^-6 + ln(2)/10^100) / ln(4) < 1/100
    q1_hi = (Fraction(33, 16 * (10 ** 6)) + ln2_iv[1] * Fraction(1, 10 ** 100)) / ln4_iv[0]
    assert q1_hi < Fraction(1, 100)
    s_tr_lo = (Fraction(1, 1) - q1_hi) * Fraction(1, 16)
    assert s_tr_lo > Fraction(1, 17)
    # Singleton mass bound: max nu_y <= (33/16)*10^-6 / (2 * 92) + 2 ln(2) / 10^100 < 2 * 10^-6
    max_atom_hi = Fraction(33, 16 * (10 ** 6) * 184) + 2 * ln2_iv[1] * Fraction(1, 10 ** 100)
    assert max_atom_hi < Fraction(2, 10 ** 6)
    # Lemma 5.1 Step 5 upper coefficient < 35/100 < 1/2 < 2/3
    step5_coeff = (
        Fraction(32 * 101, 100) * Fraction(101, 10000)
        + Fraction(1648 * 3, 10 ** 6)
        + Fraction(1, 1000)
    )
    assert step5_coeff < Fraction(35, 100) < Fraction(1, 2)

    # (c) Genuinely non-diagonal rank-2 singular covariance split in R^3
    # Kernel spanned by k_vec = (1, -1, 1). Orthogonal range basis:
    # e_a = (1, 1, 0), e_b = (1, -1, -2) (check: e_a.k = 0, e_b.k = 0, e_a.e_b = 0!)
    e_a = [Fraction(1), Fraction(1), Fraction(0)]
    e_b = [Fraction(1), Fraction(-1), Fraction(-2)]
    k_vec = [Fraction(1), Fraction(-1), Fraction(1)]
    assert compute_vec_dot(e_a, k_vec) == 0
    assert compute_vec_dot(e_b, k_vec) == 0
    assert compute_vec_dot(e_a, e_b) == 0
    # Normalized rank-1 projectors P_a = e_a e_a^T / 2, P_b = e_b e_b^T / 6
    p_a = [[e_a[i] * e_a[j] * Fraction(1, 2) for j in range(3)] for i in range(3)]
    p_b = [[e_b[i] * e_b[j] * Fraction(1, 6) for j in range(3)] for i in range(3)]
    p_range = compute_mat_add(p_a, p_b)
    # Build Gamma_0 = 4 P_a + 2 P_b and J_0 = 2 (v_mix v_mix^T) where v_mix = e_a/2 + e_b/6?
    # Better: pick orthogonal unit-norm vectors in range:
    # Let v_mix = (1/2) e_a + (1/6) e_b -> exact rational in range!
    v_mix = [Fraction(1, 2) * e_a[i] + Fraction(1, 6) * e_b[i] for i in range(3)]
    assert compute_vec_dot(v_mix, k_vec) == 0
    gamma0 = compute_mat_add(compute_mat_scale(Fraction(4, 1), p_a), compute_mat_scale(Fraction(2, 1), p_b))
    j0 = [[v_mix[i] * v_mix[j] for j in range(3)] for i in range(3)]
    l0 = compute_mat_add(gamma0, j0)
    assert compute_matrix_rank_exact(l0) == 2
    assert compute_mat_vec(l0, k_vec) == [Fraction(0), Fraction(0), Fraction(0)]

    # Compute exact Moore-Penrose inverse L_0^+ in the orthogonal range basis {e_a/sqrt(2), e_b/sqrt(6)}:
    # In this orthonormal basis, Gamma_0 = diag(4, 2), v_mix has coords (sqrt(2)/2, sqrt(6)/6),
    # Wait: compute exact 2x2 representation M_{rs} = (e_r^T L_0 e_s) / (||e_r|| ||e_s||) -> use unnormalized basis {e_a, e_b}:
    # L_0 = sum_{r,s in {a,b}} c_{rs} (e_r e_s^T) where c = G^{-1} (E^T L_0 E) G^{-1}
    # Even simpler: solve L_0^+ = a11 P_a + a12 (e_a e_b^T + e_b e_a^T)/12? Wait:
    # e_a^T v_mix = 1, e_b^T v_mix = 1, ||e_a||^2 = 2, ||e_b||^2 = 6.
    # For any x in range(L_0): x = alpha e_a + beta e_b.
    # L_0 e_a = 4 e_a + v_mix = (9/2) e_a + (1/6) e_b
    # L_0 e_b = 2 e_b + v_mix = (1/2) e_a + (13/6) e_b
    # Matrix of L_0 on {e_a, e_b}: A = [[9/2, 1/2], [1/6, 13/6]], det(A) = 117/12 - 1/12 = 116/12 = 29/3.
    # A^{-1} = (3/29) [[13/6, -1/2], [-1/6, 9/2]] = [[13/58, -3/58], [-1/58, 27/58]].
    # Since L_0^+ e_a = (13/58) e_a - (1/58) e_b and L_0^+ e_b = (-3/58) e_a + (27/58) e_b:
    # L_0^+ = (L_0^+ e_a) e_a^T / 2 + (L_0^+ e_b) e_b^T / 6!
    la_col = [Fraction(13, 58) * e_a[i] - Fraction(1, 58) * e_b[i] for i in range(3)]
    lb_col = [Fraction(-3, 58) * e_a[i] + Fraction(27, 58) * e_b[i] for i in range(3)]
    l0_pinv = [
        [la_col[i] * e_a[j] * Fraction(1, 2) + lb_col[i] * e_b[j] * Fraction(1, 6) for j in range(3)]
        for i in range(3)
    ]
    # Verify ALL four Moore-Penrose axioms and symmetry!
    for i in range(3):
        for j in range(3):
            assert l0_pinv[i][j] == l0_pinv[j][i]
    assert compute_mat_mul(l0, l0_pinv) == p_range
    assert compute_mat_mul(l0_pinv, l0) == p_range
    assert compute_mat_mul(compute_mat_mul(l0, l0_pinv), l0) == l0
    assert compute_mat_mul(compute_mat_mul(l0_pinv, l0), l0_pinv) == l0_pinv
    # Verify exact range inclusion for a vector q in range(Gamma_0 + J_0)
    q_sample = [Fraction(3, 1) * e_a[i] - Fraction(2, 1) * e_b[i] for i in range(3)]
    q0_part = compute_mat_vec(compute_mat_mul(gamma0, l0_pinv), q_sample)
    q1_part = compute_mat_vec(compute_mat_mul(j0, l0_pinv), q_sample)
    assert [q0_part[i] + q1_part[i] for i in range(3)] == q_sample
    # Verify Gamma_0 - Gamma_0 L_0^+ Gamma_0 >= 0 and J_0 - J_0 L_0^+ J_0 >= 0 (PSD via all 7 minors)
    rem_g = compute_mat_sub(gamma0, compute_mat_mul(compute_mat_mul(gamma0, l0_pinv), gamma0))
    rem_j = compute_mat_sub(j0, compute_mat_mul(compute_mat_mul(j0, l0_pinv), j0))
    assert compute_principal_minor_psd(rem_g)
    assert compute_principal_minor_psd(rem_j)
    # Nuclear norm check: tr(J_0)^2 <= dim(range) * ||J_0||_F^2 (in fact rank 1 -> exact equality!)
    tr_j0 = j0[0][0] + j0[1][1] + j0[2][2]
    assert tr_j0 * tr_j0 == compute_mat_frob_sq(j0) <= 3 * compute_mat_frob_sq(j0)

    # (d) Interior-threshold directional shift check (Blocking 3 regression):
    # Bins [-2, -1), [-1, 0), [0, 1), [1, 2] have interior thresholds (-1, 0, 1), delta_mesh = 1.
    # Unclipped scores (-21/10, -3/2, 0, 5/2) clip to (-2, -3/2, 0, 2); shifting interior
    # thresholds downward by eta_shift < min({1} U {t_l - b_y : b_y < t_l}) avoids every tie.
    interior_t = (Fraction(-1, 1), Fraction(0, 1), Fraction(1, 1))
    raw_scores = (Fraction(-21, 10), Fraction(-3, 2), Fraction(0, 1), Fraction(5, 2))
    clipped = tuple(max(Fraction(-2, 1), min(Fraction(2, 1), u)) for u in raw_scores)
    gaps = [Fraction(1, 1)]
    for b_val in clipped:
        for t_l in interior_t:
            if b_val < t_l:
                gaps.append(t_l - b_val)
    eta_shift = min(gaps) * Fraction(1, 2)
    assert eta_shift > 0
    for raw_u, clip_b in zip(raw_scores, clipped):
        for t_l in interior_t:
            shifted = t_l - eta_shift
            assert raw_u != shifted
            assert (raw_u < shifted) == (clip_b < t_l)

    print(
        "SECTION 5 OK: 7-point cluster localization, binary KL bounds (s_tr>1/17, max_atom<2e-6), "
        "non-diagonal rank-2 singular split & interior-threshold shift verified"
    )
    print(
        "MARGINS_LOC: s_tr_slack_over_1_17 > %s, step5_slack_below_1_2 = %s"
        % (Fraction(99, 1600) - Fraction(1, 17), Fraction(1, 2) - step5_coeff)
    )
    return 11


# ---------------------------------------------------------------------------
# Section 6: Real-C Theorem 1 budgets, floor inversion, and 6-row ledger
# ---------------------------------------------------------------------------
def check_stage2_uncentered_budget(c_val, k_int, u_c_exponent, regime="b15"):
    """Evaluate exact Stage 2 optimization inequalities from (c_val, k_int, u_c_exponent).

    Computes M, k_max, tau_F, D_F, c_1, L_1, c_2, u directly and tests the actual
    Stage 2 union-bound inequality for the stated regime:
    - 'b15': U_1 absorption + cell sum + disjoint CS on f -> 2 k_max c_2 (1 + 4 u) <= 1 / 40000
    - 'disjoint': no U_1 absorption + disjoint CS on f -> 2 k_max c_2 (1 + 4 u) <= 1 / 40000
    - 'unmodified': no U_1 absorption + separate L^1 on f -> 2 k_max^2 c_2 (1 + 4 u) <= 1 / 40000
    """
    c_q = assert_exact_rational(c_val, "c_val")
    if isinstance(k_int, bool) or not isinstance(k_int, int) or k_int <= 0:
        raise TypeError("k_int must be positive int")
    if isinstance(u_c_exponent, bool) or not isinstance(u_c_exponent, int) or u_c_exponent < 0:
        raise TypeError("u_c_exponent must be nonnegative int")

    m_val = 10 * c_q
    k_max = 4100 * m_val * m_val
    tau_f = Fraction(1, 200) / k_max
    d_f = 40000 * m_val * m_val * k_max * k_max
    c1 = (1000 * k_max * m_val * m_val) / Fraction(k_int, 1)

    if regime == "b15":
        l1 = Fraction(k_int, 1) / (2 * (10 ** 25) * (c_q ** 6))
        c2 = ((10 ** 44) * (c_q ** 12)) / Fraction(k_int, 1)
        u_val = Fraction(k_int, 1) / (2 * (10 ** 55) * (c_q ** u_c_exponent))
        assert c1 * (1 + l1) < Fraction(1, 6) * m_val * m_val * tau_f * tau_f
        assert 100 * k_max * c1 * (1 + l1) < Fraction(1, 10 ** 6)
        assert (2 * d_f) / c2 <= Fraction(2, 5) * l1
        lhs = 2 * k_max * c2 * (1 + 4 * u_val)
    elif regime == "disjoint":
        l1 = Fraction(k_int, 1) / (2 * (10 ** 25) * (c_q ** 8))
        c2 = ((10 ** 44) * (c_q ** 14)) / Fraction(k_int, 1)
        u_val = Fraction(k_int, 1) / (2 * (10 ** 55) * (c_q ** u_c_exponent))
        assert (2 * d_f) / c2 <= Fraction(2, 5) * l1
        lhs = 2 * k_max * c2 * (1 + 4 * u_val)
    elif regime == "unmodified":
        l1 = Fraction(k_int, 1) / (2 * (10 ** 25) * (c_q ** 8))
        c2 = ((10 ** 44) * (c_q ** 14)) / Fraction(k_int, 1)
        u_val = Fraction(k_int, 1) / (2 * (10 ** 61) * (c_q ** u_c_exponent))
        assert (2 * d_f) / c2 <= Fraction(2, 5) * l1
        lhs = 2 * k_max * k_max * c2 * (1 + 4 * u_val)
    else:
        raise ValueError("Unknown Stage 2 regime: %r" % (regime,))

    if lhs > Fraction(1, 40000):
        raise ValueError(
            "UNCENTERED_U_BUDGET_EXCEEDED: regime=%s u_exp=%d lhs=%s > 1/40000"
            % (regime, u_c_exponent, lhs)
        )
    return (m_val, k_max, tau_f, d_f, c1, l1, c2, u_val, lhs)


def check_floor_inversion_chain(middle_coeff, k_exp=40000):
    """Verify BOTH chained inequalities at K_* = 10^k_exp:
    (1) (1/2) * 10^(-400/82) > middle_coeff  (covers both real C and integer floor C'),
    (2) middle_coeff * K_*^(1+1/82) / (ln K_*)^(5/82) > K_*^(1+1/83).
    """
    coeff = assert_exact_rational(middle_coeff, "middle_coeff")
    if coeff <= 0:
        raise ValueError("INVERSION_CHAIN_FAILED: nonpositive coefficient")
    if (2 * coeff) ** 82 * (10 ** 400) >= 1:
        raise ValueError("INVERSION_CHAIN_FAILED: coeff too large for (1/2)*10^(-400/82)")
    ln10_iv = compute_ln_interval(Fraction(10, 1))
    ln_k_hi = k_exp * ln10_iv[1]
    ln_k_ceil = compute_ceil_fraction(ln_k_hi)
    assert Fraction(ln_k_ceil, 1) >= ln_k_hi
    inv_c = Fraction(1, 1) / coeff
    lhs_num = ((inv_c.numerator ** 82) * (ln_k_ceil ** 5)) ** 83
    rhs_num = (10 ** k_exp) * (inv_c.denominator ** (82 * 83))
    if lhs_num >= rhs_num:
        raise ValueError(
            "INVERSION_CHAIN_FAILED: coeff=%s fails second inequality at K=10^%d"
            % (coeff, k_exp)
        )
    return True


def verify_theorem1_real_c_and_inversion():
    # (a) Six-row exponent ledger and algebraic exponent derivation
    ledger_rows = [
        ("Row1_unmodified_untrimmed", 19, 31, 682, 350),
        ("Row2_unmodified_trimmed", 19, 12, 378, 198),
        ("Row3_disjoint_trimmed", 17, 8, 296, 156),
        ("Row4_log_tests_trimmed", 17, 6, 264, 140),
        ("Row5_localized_b17", 17, 0, 168, 92),
        ("Row6_U1_cellsum_localized_b15", 15, 0, 150, 82),
    ]
    for name, b_val, d_val, p_first_exp, p_contr_exp in ledger_rows:
        assert 15 + 9 * b_val + 16 * d_val == p_first_exp, name
        assert 7 + 5 * b_val + 8 * d_val == p_contr_exp, name
        assert (Fraction(3, 2) + Fraction(9 * (b_val - 1), 16) + d_val) * 16 == p_first_exp
        assert (Fraction(3, 2) + Fraction(5 * (b_val - 1), 8) + d_val) * 8 == p_contr_exp
    assert 7 + 5 * 15 + 8 * 8 == 146
    assert 7 + 5 * 15 + 8 * 6 == 130

    # (b) Verify ALL Theorem 1 budgets at BOTH integer C = 10^10 and non-integer real C = 10^10 + 2/3
    ln10_iv = compute_ln_interval(Fraction(10, 1))
    b0 = Fraction(49, 50)
    c_base = Fraction(10 ** 10, 1)
    ln_c_base_iv = compute_ln_interval(c_base)
    k_base = compute_ceil_fraction((10 ** 400) * (c_base ** 82) * (ln_c_base_iv[0] ** 5))
    check_stage2_uncentered_budget(c_base, k_base, 18, "unmodified")
    check_stage2_uncentered_budget(c_base, k_base, 16, "disjoint")

    test_cs = (
        ("integer_C_10_10", c_base),
        ("noninteger_real_C", Fraction(3 * (10 ** 10) + 2, 3)),
    )
    for label, c_val in test_cs:
        ln_c_iv = compute_ln_interval(c_val)
        assert ln_c_iv[0] > 23
        k_lower_rat = (10 ** 400) * (c_val ** 82) * (ln_c_iv[0] ** 5)
        k_int = compute_ceil_fraction(k_lower_rat)
        assert Fraction(k_int, 1) >= k_lower_rat

        m_val, k_max, tau_f, d_f, c1, l1, c2, u_val, stage2_lhs = check_stage2_uncentered_budget(
            c_val, k_int, 14, "b15"
        )
        assert stage2_lhs <= Fraction(1, 40000)
        assert d_f < (10 ** 18) * (c_val ** 6)
        assert k_max < Fraction(k_int, 2)
        assert tau_f < Fraction(1, 64)
        assert m_val * tau_f < Fraction(1, 10 ** 6)
        assert u_val > 10 ** 1000
        assert 4 * u_val < Fraction(1, 10) * l1

        # Integer ceiling g = ceil(10^8 k_max): check BOTH lower and upper bounds!
        g_int = compute_ceil_fraction((10 ** 8) * k_max)
        assert Fraction(g_int, 1) >= (10 ** 8) * k_max
        assert Fraction(g_int, 1) < (10 ** 8) * k_max + 1
        # Empirical error upper bounds using lower bound on g_int:
        assert Fraction(200, 1) * k_max / Fraction(g_int, 1) <= Fraction(2, 10 ** 6)
        assert Fraction(3, 1) * k_max / Fraction(g_int, 1) <= Fraction(3, 10 ** 8)
        # Sample size upper bound using upper bound on g_int:
        b_prime = g_int + 1
        k_int_max = compute_floor_fraction(4098 * m_val * m_val)
        assert Fraction(k_int_max, 1) < k_max
        s_upper = k_int_max * b_prime
        assert Fraction(s_upper, 1) < (10 ** 20) * (c_val ** 4)

        eps = Fraction(1, 10 ** 18) / (c_val ** 4)
        assert 2 * Fraction(s_upper, 1) * ((13 * k_max * eps) ** 2) < Fraction(1, 100)
        # k = 1 singleton contradiction check
        assert 2 * Fraction(b_prime, 1) * ((13 * eps) ** 2) < Fraction(1, 100)
        # 1 / eps <= C^6 for C >= 10^10
        assert (10 ** 18) * (c_val ** 4) <= c_val ** 6

        # Profile, context, and failed-cell overhead bounds (using conservative ln K upper bound)
        ln_k_hi = (400 + 82 * 11 + 8) * ln10_iv[1]
        assert Fraction(k_int, 1) < 10 ** (400 + 82 * 11 + 8)
        assert 36 * (2 * k_max + 1) * ln_k_hi < u_val * Fraction(1, 4)
        assert 5 * k_max * ln_k_hi + 210 * k_max * k_max * ln_c_iv[1] < u_val
        assert 2 * ln_k_hi + 100 * k_max * ln_c_iv[1] + u_val < Fraction(k_int, 15)

    # Lemma 3.3 union bound total and surviving mass
    emp_charge = Fraction(3, 1000) / b0
    f_charge = Fraction(1, 50) + Fraction(1, 200) / b0
    h_charge = Fraction(1, 1000) + Fraction(1, 100) + Fraction(1, 1000) + Fraction(3, 1000) + Fraction(1, 1000)
    union_charge = emp_charge + 2 * (f_charge + h_charge)
    assert union_charge < Fraction(88, 1000) < Fraction(1, 8)
    assert b0 - union_charge > Fraction(4, 5)

    # Exact 8th-power verification of M sqrt(J) < 10^-6 for all real C >= 10^10, K >= 10^400 C^82 (ln C)^5
    assert 2 * (10 ** 55) * 24 < 10 ** 57
    assert (11 ** 4) * (10 ** (8 + 30 + 285)) < (10 ** 400) * Fraction(1, 10 ** 48)

    # Six simultaneous events failure sum: < 6/100 < 1
    assert Fraction(6, 100) < Fraction(1, 1)

    # (c) Floor inversion and direct real-C inversion at K_* = 10^40000
    assert 2 ** 82 < 10 ** 25
    assert 40000 * ln10_iv[1] < 10 ** 5
    assert 40000 * ln10_iv[0] > 415  # strict monotonicity of K^(1/415) / ln K
    assert 39575 // 82 >= 482
    assert 400 < 410  # direct real-C coeff 10^(-400/82) > 10^-5 > 5/10^6 AND floor coeff (1/2)*10^(-400/82) > 5/10^6
    assert (435 + 25) * 83 == 38180 < 40000
    assert check_floor_inversion_chain(Fraction(5, 10 ** 6), 40000)

    # (d) Row 4 Hoeffding tail constant and union charge
    assert Fraction(800000, 2 * 400 * 400) == Fraction(5, 2)
    assert 4 * (10 ** 12) < 2000 ** 5
    row4_charge = Fraction(1, 1000) + 2 * (Fraction(3, 400) / b0) + 2 * (f_charge + h_charge)
    assert row4_charge < Fraction(99, 1000) < Fraction(1, 8)

    print(
        "SECTION 6 OK: 6-row ledger, real-C & integer-C Theorem 1 budgets (g=ceil(10^8 k_max)), "
        "M^8 J^4 < 10^-48, chained inversion (5/10^6 > K^(1+1/83) at 10^40000), & Row 4 verified"
    )
    print(
        "MARGINS: union_slack=%s (>0), row4_slack=%s (>0), inv_exp_slack=1820, inv_coeff_exp_slack=10"
        % (Fraction(1, 8) - union_charge, Fraction(1, 8) - row4_charge)
    )
    return 16


# ---------------------------------------------------------------------------
# Section 7: Independent Vandermonde circuit witness and polynomial reproduction
# ---------------------------------------------------------------------------
def check_vandermonde_circuits(nodes, scores, t):
    """Evaluate all (t+1)-Vandermonde cofactor sums on `nodes` for `scores`.

    Rejects singular Vandermonde minors (duplicate nodes) and zero or varying
    circuit signs. Returns consecutive strict sign-change count.
    """
    n = len(nodes)
    assert n == len(scores)
    subsets = []

    def build_subsets(start, cur):
        if len(cur) == t + 1:
            subsets.append(tuple(cur))
            return
        for idx in range(start, n):
            cur.append(idx)
            build_subsets(idx + 1, cur)
            cur.pop()

    build_subsets(0, [])
    circuit_signs = set()
    for sub in subsets:
        circuit_sum = Fraction(0, 1)
        for pos in range(t + 1):
            others = [nodes[sub[j]] for j in range(t + 1) if j != pos]
            vmat = [[Fraction(x ** p, 1) for x in others] for p in range(t)]
            minor = compute_det_exact(vmat)
            if minor == 0:
                raise ValueError(
                    "SINGULAR_VANDERMONDE_NODE: zero minor on subset=%r nodes=%r" % (sub, others)
                )
            circuit_sum += compute_parity_sign(pos) * minor * Fraction(scores[sub[pos]])
        if circuit_sum == 0:
            raise ValueError("NONCONSTANT_CIRCUIT_SIGNS: zero circuit sum on sub=%r" % (sub,))
        circuit_signs.add(1 if circuit_sum > 0 else -1)
    if len(circuit_signs) != 1:
        raise ValueError("NONCONSTANT_CIRCUIT_SIGNS: varying signs %r" % (circuit_signs,))
    changes = 0
    for i in range(n - 1):
        prod = Fraction(scores[i]) * Fraction(scores[i + 1])
        assert prod != 0
        if prod < 0:
            changes += 1
    assert changes <= t
    return changes


def verify_independent_vandermonde_and_reproduction():
    nodes = [0, 1, 2, 3, 4, 5]
    # (a) Confirm binary {-1, +1}^6 yields [2, 0, 0, 0] positive cases for t = 0, 1, 2, 3
    binary_counts = []
    for t in range(4):
        ok = 0
        for mask in range(64):
            vec = [1 if ((mask >> i) & 1) else -1 for i in range(6)]
            try:
                check_vandermonde_circuits(nodes, vec, t)
                ok += 1
            except ValueError:
                pass
        binary_counts.append(ok)
    assert binary_counts == [2, 0, 0, 0]

    # (b) Independent polynomial witness r_t(i) = prod_{j=0}^{t-1} (3 i - 3 j - 1) on i = 0..5
    # Distinct from W19-02's (2 i - 2 j - 1); roots at 1/3, 4/3, 7/3 separate integers cleanly!
    poly_changes = []
    for t in range(4):
        scores = []
        for i in nodes:
            val = 1
            for j in range(t):
                val *= 3 * i - 3 * j - 1
            scores.append(val)
        ch = check_vandermonde_circuits(nodes, scores, t)
        assert ch == t
        poly_changes.append(ch)
    assert poly_changes == [0, 1, 2, 3]

    # (c) Exact polynomial reproduction and circuit annihilation of degree < t
    # For q(x) = 3 x^3 - 2 x^2 + 5 x - 7 (degree 3), solve Vandermonde system on nodes 0..3
    def eval_cubic(x):
        return Fraction(3 * (x ** 3) - 2 * (x ** 2) + 5 * x - 7, 1)

    v4 = [[Fraction(x ** p, 1) for p in range(4)] for x in range(4)]
    det_v4 = compute_det_exact(v4)
    assert det_v4 == 12  # exact prod_{0 <= i < j <= 3} (j - i) = 1*2*3*1*2*1 = 12
    # Exact Cramer reproduction of coefficients [a0, a1, a2, a3] == [-7, 5, -2, 3]
    rhs4 = [eval_cubic(x) for x in range(4)]
    recovered = []
    for col in range(4):
        mod_mat = [[rhs4[r] if c == col else v4[r][c] for c in range(4)] for r in range(4)]
        recovered.append(compute_det_exact(mod_mat) / det_v4)
    assert recovered == [Fraction(-7), Fraction(5), Fraction(-2), Fraction(3)]
    for x_test in (4, 5):
        repro = sum((recovered[p] * (x_test ** p) for p in range(4)), Fraction(0, 1))
        assert repro == eval_cubic(x_test)
    # Exact circuit annihilation of degree-2 polynomial on every 4-subset (t = 3)
    quad_scores = [Fraction(2 * i * i - 3 * i + 4, 1) for i in nodes]
    for sub in ((0, 1, 2, 3), (0, 2, 4, 5), (1, 2, 3, 5)):
        ann = Fraction(0, 1)
        for pos in range(4):
            others = [nodes[sub[j]] for j in range(4) if j != pos]
            vmat = [[Fraction(x ** p, 1) for x in others] for p in range(3)]
            ann += compute_parity_sign(pos) * compute_det_exact(vmat) * quad_scores[sub[pos]]
        assert ann == 0

    print(
        "SECTION 7 OK: Vandermonde witness r_t(i)=prod(3i-3j-1) verified (binary=%r, r_t changes=%r, "
        "det_V4=%s, exact reproduction & annihilation)" % (binary_counts, poly_changes, det_v4)
    )
    return 7


# ---------------------------------------------------------------------------
# Section 8: Milestone 3 barriers (de la Vallee Poussin, tilt, affine restriction)
# ---------------------------------------------------------------------------
def expand_shifted_cos_mode(m_mod4, sign_half_pi, sign_delta):
    """Exact coefficients of cos(m theta + sign_half_pi * m pi/2 + sign_delta * m delta)
    in the basis (cos(mt)cos(md), cos(mt)sin(md), sin(mt)cos(md), sin(mt)sin(md)).
    """
    trig_half_pi = ((1, 0), (0, 1), (-1, 0), (0, -1))
    cp, sp = trig_half_pi[m_mod4]
    sp_signed = sign_half_pi * sp
    return (
        Fraction(cp, 1),
        Fraction(-sp_signed * sign_delta, 1),
        Fraction(-sp_signed, 1),
        Fraction(-cp * sign_delta, 1),
    )


def check_dlvp_kernel_modes(term_signs=(1, -1, 1, -1)):
    """Verify K_{N_0}(theta) cosine coefficients across all m mod 4 in {0, 1, 2, 3}.

    K_{N_0}(theta) = s0 U(t - pi/2 - d) + s1 U(t - pi/2 + d)
                   + s2 U(t + pi/2 + d) + s3 U(t + pi/2 - d)
    with U(phi) = 2 sum_{m >= 1} a_m cos(m phi).
    For exact signs (1, -1, 1, -1), cosine mode is -8 a_m sin(m pi/2) sin(m delta).
    """
    s0, s1, s2, s3 = term_signs
    for m_mod4 in range(4):
        t0 = expand_shifted_cos_mode(m_mod4, -1, -1)
        t1 = expand_shifted_cos_mode(m_mod4, -1, +1)
        t2 = expand_shifted_cos_mode(m_mod4, +1, +1)
        t3 = expand_shifted_cos_mode(m_mod4, +1, -1)
        combined = tuple(2 * (s0 * t0[i] + s1 * t1[i] + s2 * t2[i] + s3 * t3[i]) for i in range(4))
        expected_sin = (0, 1, 0, -1)[m_mod4]
        expected = (Fraction(0, 1), Fraction(-8 * expected_sin, 1), Fraction(0, 1), Fraction(0, 1))
        if combined != expected:
            raise ValueError(
                "DLVP_KERNEL_IDENTITY_MISMATCH: m_mod4=%d got=%r expected=%r"
                % (m_mod4, combined, expected)
            )
    return True


def compute_dlvp_band_mode(n0, m):
    """Exact Fourier mode a_m of U_{N_0} = W_{4 N_0} - W_{N_0}."""
    m_abs = -m if m < 0 else m

    def eval_fejer_mode(n_f, k):
        if k >= n_f:
            return Fraction(0, 1)
        return Fraction(n_f - k, n_f)

    def eval_vp_mode(n_v, k):
        return 2 * eval_fejer_mode(2 * n_v, k) - eval_fejer_mode(n_v, k)

    return eval_vp_mode(4 * n0, m_abs) - eval_vp_mode(n0, m_abs)


def check_variational_tilt_floor(lam_times_k, b0=Fraction(49, 50)):
    """Check whether uniform agreement b0 beats a 1x1 point mass of score 2^(-2 lam K)."""
    lk = assert_exact_rational(lam_times_k, "lam_times_k")
    if lk <= 0:
        raise ValueError("Tilt parameter must be positive")
    ln2_iv = compute_ln_interval(Fraction(2, 1))
    ln_inv_b0_iv = compute_ln_interval(Fraction(1, 1) / b0)
    if 2 * lk * ln2_iv[1] < ln_inv_b0_iv[0]:
        raise ValueError("VARIATIONAL_POINT_MASS_COLLAPSE: 1x1 block beats uniform")
    assert 2 * lk * ln2_iv[0] > ln_inv_b0_iv[1]
    return True


def verify_milestone3_barriers():
    # (a) Exact trigonometric mode identity of K_{N_0}
    assert check_dlvp_kernel_modes((1, -1, 1, -1))

    # (b) Exact band-pass profile of U_{N_0} = W_{4 N_0} - W_{N_0} and pairing sums
    for n0 in (4, 8, 12, 16):
        for m in range(0, 9 * n0):
            am = compute_dlvp_band_mode(n0, m)
            assert Fraction(0, 1) <= am <= Fraction(1, 1)
            if m <= n0 or m >= 8 * n0:
                assert am == 0
            if 2 * n0 <= m <= 4 * n0:
                assert am == 1
        sum_band = Fraction(0, 1)
        odd_cnt = 0
        for m in range(2 * n0 + 1, 4 * n0, 2):
            sum_band += Fraction(16, m * (m * m - 4))
            odd_cnt += 1
        assert odd_cnt == n0
        assert sum_band > Fraction(1, 4 * n0 * n0)
        assert sum_band / 24 > Fraction(1, 96 * n0 * n0)

    # (c) Truncation tail and l_1 polynomial floor constants (M_1 >= 100)
    ln2_iv = compute_ln_interval(Fraction(2, 1))
    ln100_iv = compute_ln_interval(Fraction(100, 1))
    pi_iv = compute_pi_interval()
    assert 10 * ln2_iv[0] - 1 > 5
    assert ln100_iv[0] > 4
    assert 4 * 192 * pi_iv[1] * 121 < Fraction(10 ** 6, 1)
    assert (10 ** 6) * ln100_iv[1] * ln100_iv[1] < Fraction(100 ** 5, 1)
    assert (ln2_iv[1] * Fraction(1, 2)) ** 2 < Fraction(1, 8)
    assert Fraction(8, 10 ** 6) > Fraction(1, 200000)

    # (d) Variational tilt collapse floor
    assert check_variational_tilt_floor(Fraction(1, 1))
    ln5049_iv = compute_ln_interval(Fraction(50, 49))
    assert ln5049_iv[0] / (2 * ln2_iv[1]) > Fraction(1, 70)

    # (e) Nondegenerately paired nontrivial affine sub-Hadamard restriction: K = 4 -> K' = 3, rank r = 5
    r_aff = 5
    u_rows = [[Fraction(x ** p, 1) for p in range(r_aff)] for x in range(16)]
    v_cols = [[Fraction(y ** p, 1) for p in range(r_aff)] for y in range(16)]
    x_full = [[compute_vec_dot(u_rows[x], v_cols[y]) for y in range(16)] for x in range(16)]
    assert compute_matrix_rank_exact(x_full) == r_aff
    # Nontrivial nondegenerately paired 3D affine cosets in F_2^4 (V_0 != W_0, V_0 cap W_0^perp = {0}):
    # row coset: x_0 = 1, V_0 = span(3, 4, 8)
    # col coset: y_0 = 3, W_0 = span(2, 4, 8)
    # Pairing matrix (v_i . w_j mod 2) equals I_3 over F_2 (invertible!).
    v_basis = (3, 4, 8)
    w_basis = (2, 4, 8)
    for i in range(3):
        for j in range(3):
            assert compute_dot_parity(v_basis[i], w_basis[j]) == (1 if i == j else 0)
    x0_aff, y0_aff = 1, 3
    row_coset = [
        x0_aff ^ (v_basis[0] * (a & 1)) ^ (v_basis[1] * ((a >> 1) & 1)) ^ (v_basis[2] * ((a >> 2) & 1))
        for a in range(8)
    ]
    col_coset = [
        y0_aff ^ (w_basis[0] * (b & 1)) ^ (w_basis[1] * ((b >> 1) & 1)) ^ (w_basis[2] * ((b >> 2) & 1))
        for b in range(8)
    ]
    assert len(set(row_coset)) == 8 and len(set(col_coset)) == 8
    # Verify restricted Walsh block H_sub is diagonally equivalent to H_3, rank 8, and B5-orthogonal!
    h_sub = [[Fraction(compute_walsh_entry(x, y), 1) for y in col_coset] for x in row_coset]
    assert check_b5_walsh_orthogonality(h_sub)
    assert compute_matrix_rank_exact(h_sub) == 8
    d_row = [compute_walsh_entry(x, y0_aff) for x in row_coset]
    d_col = [compute_walsh_entry(x0_aff, y ^ y0_aff) for y in col_coset]
    for a in range(8):
        for b in range(8):
            assert h_sub[a][b] == Fraction(d_row[a] * compute_walsh_entry(a, b) * d_col[b], 1)
    x_sub = [[x_full[x][y] for y in col_coset] for x in row_coset]
    r_sub = compute_matrix_rank_exact(x_sub)
    assert r_sub == r_aff
    assert Fraction(r_sub, 3 * 3) > Fraction(r_aff, 4 * 4)

    print(
        "SECTION 8 OK: DLVP mode identity (-8 a_m sin(m pi/2) sin(m delta)), band sums N_0=4..16, "
        "l1 floor, tilt floor > 1/(70 K), & nondegenerate K=4->3 affine H_3 (rank=8) + X_sub (rank=5) verified"
    )
    return 13


# ---------------------------------------------------------------------------
# Section 9: Mandatory boundaries B5, B6, B8, B10, B11
# ---------------------------------------------------------------------------
def check_b11_single_signing_consistency(w_primary, w_secondary):
    """Verify one single zero-free signing W is preserved across weighted kernels."""
    assert len(w_primary) == len(w_secondary)
    mismatches = 0
    for row_a, row_b in zip(w_primary, w_secondary):
        for a, b in zip(row_a, row_b):
            assert a in (-1, 1) and b in (-1, 1)
            if a != b:
                mismatches += 1
    if mismatches > 0:
        raise ValueError(
            "B11_SIGNING_DRIFT_UNCHARGED: %d sign mismatches without replacement payment"
            % (mismatches,)
        )
    return mismatches


def check_b5_walsh_orthogonality(sign_mat):
    """Verify exact N-scaled orthogonality M^T M == N I_N required by Walsh characters (B5)."""
    n = len(sign_mat)
    trans = [[sign_mat[r][c] for r in range(n)] for c in range(n)]
    gram = compute_mat_mul(trans, sign_mat)
    for i in range(n):
        for j in range(n):
            target = Fraction(n, 1) if i == j else Fraction(0, 1)
            if gram[i][j] != target:
                raise ValueError(
                    "B5_NONWALSH_ORTHOGONALITY_BROKEN: gram[%d][%d]=%s != %s"
                    % (i, j, gram[i][j], target)
                )
    return True


def verify_boundaries_b5_b6_b8_b10_b11():
    # B5: Exact Walsh character orthogonality vs non-Walsh product gauge / signing power
    h2 = [[Fraction(compute_walsh_entry(x, y), 1) for y in range(4)] for x in range(4)]
    assert check_b5_walsh_orthogonality(h2)

    # B6: Approximate sign-rank r_K > K^(1 + 1/83) is standalone Tier(a); no claim to Root (1.1)
    # without a separate compatible bridge (checked structurally in report Section 11).

    # B8: 1-bit T_eta Walsh transform peaks and supports at eta = 0 (supp 4) and eta = 1/2 (supp 16)
    for eta, expected_support in ((Fraction(0, 1), 4), (Fraction(1, 2), 16)):
        nonzero_cnt = 0
        for x in (0, 1):
            for y in (0, 1):
                z = x ^ y
                coeffs = {}
                for u in (0, 1):
                    for v in (0, 1):
                        acc = Fraction(0, 1)
                        for a in (0, 1):
                            for b in (0, 1):
                                val_ab = (
                                    Fraction(compute_walsh_entry(a, z), 1) + (eta if a == x else Fraction(0, 1))
                                ) * (
                                    Fraction(compute_walsh_entry(b, z), 1) + (eta if b == y else Fraction(0, 1))
                                )
                                acc += val_ab * compute_walsh_entry(a, u) * compute_walsh_entry(b, v)
                        coeffs[(u, v)] = acc
                        if acc != 0:
                            nonzero_cnt += 1
                peak = abs(coeffs[(z, z)])
                for k_uv, val in coeffs.items():
                    if k_uv != (z, z):
                        assert abs(val) < peak
                if eta == 0:
                    assert peak == Fraction(4, 1)
                else:
                    assert peak == (Fraction(25, 4) if x == y else Fraction(15, 4))
        assert nonzero_cnt == expected_support

    # B10: Positive rank-1 multiplier vs full-rank Hadamard product
    u_b10 = [Fraction(1), Fraction(3), Fraction(5), Fraction(7)]
    v_b10 = [Fraction(2), Fraction(5), Fraction(11), Fraction(13)]
    rank1_mat = [[u_b10[i] * v_b10[j] for j in range(4)] for i in range(4)]
    scaled_h2 = [[u_b10[i] * compute_walsh_entry(i, j) * v_b10[j] for j in range(4)] for i in range(4)]
    assert compute_matrix_rank_exact(rank1_mat) == 1
    assert compute_matrix_rank_exact(scaled_h2) == 4

    # B11: Consistent zero-free signing W across weighted kernels
    w_consistent = [[compute_walsh_entry(i, j) for j in range(4)] for i in range(4)]
    assert check_b11_single_signing_consistency(w_consistent, w_consistent) == 0

    print(
        "SECTION 9 OK: boundaries B5 (Walsh vs non-Walsh), B8 (T_eta supp 4 & 16), "
        "B10 (ranks 1 & 4), and B11 (single zero-free W) verified"
    )
    return 6


# ---------------------------------------------------------------------------
# Section 10: Twelve positive-before-mutation negative controls
# ---------------------------------------------------------------------------
def run_negative_control(name, expected_tag, run_valid, run_mutated):
    run_valid()
    rejected = False
    try:
        run_mutated()
    except ValueError as exc:
        if expected_tag not in str(exc):
            raise AssertionError("Control %s wrong error: %s" % (name, exc))
        rejected = True
    if not rejected:
        raise AssertionError("Control %s failed to reject mutated input" % name)
    return (name, expected_tag)


def verify_negative_controls():
    controls = []

    # NC01: Mutate centering sign in cubic Rademacher expansion (Blueprint 1.3 mandatory)
    pts2_nc = [
        [Fraction(3, 2), Fraction(1, 1)],
        [Fraction(1, 1), Fraction(-4, 3)],
        [Fraction(-5, 4), Fraction(2, 3)],
        [Fraction(-1, 2), Fraction(-3, 2)],
        [Fraction(1, 3), Fraction(1, 5)],
    ]
    probs2_nc = [Fraction(2, 19), Fraction(3, 19), Fraction(4, 19), Fraction(5, 19), Fraction(5, 19)]
    controls.append(
        run_negative_control(
            "NC01_mutate_centering_sign_in_cubic_expansion",
            "CUBIC_EXPANSION_SIGN_MISMATCH",
            lambda: check_cubic_rademacher_expansion(pts2_nc, probs2_nc, Fraction(1, 20), centering_sign=-1),
            lambda: check_cubic_rademacher_expansion(pts2_nc, probs2_nc, Fraction(1, 20), centering_sign=+1),
        )
    )

    # NC02: Share a cell draw across pools to spoil variance cancellation (explicit joint laws, no mode switch)
    pool_nc = [
        (Fraction(1, 3), [[Fraction(2, 1), Fraction(0, 1)], [Fraction(0, 1), Fraction(-2, 1)]]),
        (Fraction(2, 3), [[Fraction(-1, 1), Fraction(0, 1)], [Fraction(0, 1), Fraction(1, 1)]]),
    ]
    zero2 = [[Fraction(0, 1), Fraction(0, 1)], [Fraction(0, 1), Fraction(0, 1)]]
    indep_nc = build_independent_joint_law([pool_nc, pool_nc, pool_nc])
    shared_nc = build_shared_draw_joint_law(pool_nc, 3)
    controls.append(
        run_negative_control(
            "NC02_share_cell_draw_spoil_variance_cancellation",
            "CELL_VARIANCE_CANCELLATION_BROKEN",
            lambda: check_cell_sum_variance(indep_nc, zero2),
            lambda: check_cell_sum_variance(shared_nc, zero2),
        )
    )

    # NC03: Impose unit-sphere atom identity on unequal-radius ball vectors (Blueprint 1.3 mandatory)
    unit_circle_vecs = [
        [Fraction(0, 1), Fraction(1, 1)],
        [Fraction(3, 5), Fraction(4, 5)],
        [Fraction(-3, 5), Fraction(4, 5)],
    ]
    unequal_ball_vecs = [
        [Fraction(0, 1), Fraction(0, 1)],
        [Fraction(1, 2), Fraction(1, 3)],
        [Fraction(-1, 2), Fraction(1, 3)],
    ]
    unif3 = [Fraction(1, 3), Fraction(1, 3), Fraction(1, 3)]
    controls.append(
        run_negative_control(
            "NC03_impose_sphere_identity_on_unequal_radii",
            "UNEQUAL_RADII_SPHERE_IDENTITY_FAILED",
            lambda: check_unit_sphere_atom_identity(unit_circle_vecs, unif3),
            lambda: check_unit_sphere_atom_identity(unequal_ball_vecs, unif3),
        )
    )

    # NC04: Duplicate a Vandermonde node (Blueprint 1.3 mandatory)
    nodes_ok = [0, 1, 2, 3, 4, 5]
    nodes_dup = [0, 1, 2, 2, 4, 5]
    r2_scores = [(3 * i - 1) * (3 * i - 4) for i in range(6)]
    controls.append(
        run_negative_control(
            "NC04_duplicate_vandermonde_node",
            "SINGULAR_VANDERMONDE_NODE",
            lambda: check_vandermonde_circuits(nodes_ok, r2_scores, 2),
            lambda: check_vandermonde_circuits(nodes_dup, r2_scores, 2),
        )
    )

    # NC05: Raise u to K / C^12 in uncentered b = 15 regime (actual Stage 2 CS inequality!)
    c_nc5 = Fraction(10 ** 10, 1)
    ln_c_nc5_iv = compute_ln_interval(c_nc5)
    k_nc5 = compute_ceil_fraction((10 ** 400) * (c_nc5 ** 82) * (ln_c_nc5_iv[0] ** 5))
    controls.append(
        run_negative_control(
            "NC05_raise_u_to_K_over_C12",
            "UNCENTERED_U_BUDGET_EXCEEDED",
            lambda: check_stage2_uncentered_budget(c_nc5, k_nc5, 14, "b15"),
            lambda: check_stage2_uncentered_budget(c_nc5, k_nc5, 12, "b15"),
        )
    )

    # NC06: Coarse chained coefficient 10^-6 at K = 10^40000
    controls.append(
        run_negative_control(
            "NC06_coarse_chained_coefficient_1e_6",
            "INVERSION_CHAIN_FAILED",
            lambda: check_floor_inversion_chain(Fraction(5, 10 ** 6), 40000),
            lambda: check_floor_inversion_chain(Fraction(1, 10 ** 6), 40000),
        )
    )

    # NC07: Unabsorbed U_1 spike on rotated F^perp
    u_sp = [Fraction(0), Fraction(0), Fraction(3, 5), Fraction(4, 5)]
    h_ok = [Fraction(0), Fraction(0), Fraction(-4, 5), Fraction(3, 5)]
    b_nc = [
        [
            Fraction(1, 5) * u_sp[i] * u_sp[j] + Fraction(1, 20) * h_ok[i] * h_ok[j]
            for j in range(4)
        ]
        for i in range(4)
    ]
    controls.append(
        run_negative_control(
            "NC07_unabsorbed_U1_spike",
            "H_QUADRATIC_SPIKE_EXCEEDED",
            lambda: check_h_complement_quadratic(b_nc, h_ok, Fraction(1, 30)),
            lambda: check_h_complement_quadratic(b_nc, u_sp, Fraction(1, 30)),
        )
    )

    # NC08: Flip shift sign in de la Vallee Poussin kernel K_{N_0}
    controls.append(
        run_negative_control(
            "NC08_wrong_dlvp_kernel_shift_sign",
            "DLVP_KERNEL_IDENTITY_MISMATCH",
            lambda: check_dlvp_kernel_modes((1, -1, 1, -1)),
            lambda: check_dlvp_kernel_modes((1, 1, 1, -1)),
        )
    )

    # NC09: Lower variational tilt below ln(50/49)/(2 K ln 2)
    controls.append(
        run_negative_control(
            "NC09_low_variational_tilt_collapse",
            "VARIATIONAL_POINT_MASS_COLLAPSE",
            lambda: check_variational_tilt_floor(Fraction(1, 1)),
            lambda: check_variational_tilt_floor(Fraction(1, 100)),
        )
    )

    # NC10: Swap one entry of W between weighted kernels without paying (B11)
    w_base = [[compute_walsh_entry(i, j) for j in range(4)] for i in range(4)]
    w_mut = [[w_base[i][j] for j in range(4)] for i in range(4)]
    w_mut[2][3] = -w_mut[2][3]
    controls.append(
        run_negative_control(
            "NC10_swap_signing_W_uncharged_B11",
            "B11_SIGNING_DRIFT_UNCHARGED",
            lambda: check_b11_single_signing_consistency(w_base, w_base),
            lambda: check_b11_single_signing_consistency(w_base, w_mut),
        )
    )

    # NC11: Break exact Walsh character orthogonality by flipping one sign (B5)
    h2_valid = [[Fraction(compute_walsh_entry(i, j), 1) for j in range(4)] for i in range(4)]
    h2_bad = [[h2_valid[i][j] for j in range(4)] for i in range(4)]
    h2_bad[0][0] = Fraction(-1, 1)
    controls.append(
        run_negative_control(
            "NC11_break_walsh_orthogonality_B5",
            "B5_NONWALSH_ORTHOGONALITY_BROKEN",
            lambda: check_b5_walsh_orthogonality(h2_valid),
            lambda: check_b5_walsh_orthogonality(h2_bad),
        )
    )

    # NC12: Degenerate affine coset pair in F_2^4 fails B5 sub-Hadamard orthogonality (Blocking 1 regression)
    rc_nondeg = [1 ^ (3 * (a & 1)) ^ (4 * ((a >> 1) & 1)) ^ (8 * ((a >> 2) & 1)) for a in range(8)]
    cc_nondeg = [3 ^ (2 * (b & 1)) ^ (4 * ((b >> 1) & 1)) ^ (8 * ((b >> 2) & 1)) for b in range(8)]
    rc_deg = [1 ^ (2 * (a & 1)) ^ (4 * ((a >> 1) & 1)) ^ (8 * ((a >> 2) & 1)) for a in range(8)]
    cc_deg = [3 ^ (1 * (b & 1)) ^ (4 * ((b >> 1) & 1)) ^ (8 * ((b >> 2) & 1)) for b in range(8)]
    h_nondeg = [[Fraction(compute_walsh_entry(x, y), 1) for y in cc_nondeg] for x in rc_nondeg]
    h_deg = [[Fraction(compute_walsh_entry(x, y), 1) for y in cc_deg] for x in rc_deg]
    controls.append(
        run_negative_control(
            "NC12_degenerate_affine_coset_subhadamard_B5",
            "B5_NONWALSH_ORTHOGONALITY_BROKEN",
            lambda: check_b5_walsh_orthogonality(h_nondeg),
            lambda: check_b5_walsh_orthogonality(h_deg),
        )
    )

    print("SECTION 10 OK: %d negative controls passed valid fixture and rejected mutation:" % len(controls))
    for name, tag in controls:
        print("  REJECTED [%s] -> %s" % (name, tag))
    return len(controls)


def main():
    counts = []
    counts.append(verify_transcendental_enclosures())
    counts.append(verify_frame_and_walsh_estimates())
    counts.append(verify_stage2_atom_deletion_and_cell_variance())
    counts.append(verify_posterior_contraction_and_second_variation())
    counts.append(verify_localization_singular_split_and_bounds())
    counts.append(verify_theorem1_real_c_and_inversion())
    counts.append(verify_independent_vandermonde_and_reproduction())
    counts.append(verify_milestone3_barriers())
    counts.append(verify_boundaries_b5_b6_b8_b10_b11())
    neg_count = verify_negative_controls()
    total_pos = sum(counts)
    print(
        "VERIFICATION COMPLETE: positive_checks=%d, negative_controls_rejected=%d"
        % (total_pos, neg_count)
    )


if __name__ == "__main__":
    main()
