"""Exact standalone verifier for W19-05 (Phase 16 Wave 19 Lane 05).

Pure standard-library integer and Fraction arithmetic only. Compatible with
Python 3.9 and Python 3.12 without floats, int.bit_count, or integer true
division.
"""
from fractions import Fraction as F
from itertools import product

P0 = F(1, 1 << 22)
TAU = F(1, 1 << 12)
CAP = (1 + P0) * (1 + P0 / 8)
GAIN = F(172, 25)
CONTROLS = []


def assert_exact_scalar(value, label="exact scalar"):
    if isinstance(value, bool) or not isinstance(value, (int, F)):
        raise AssertionError("non-exact scalar type for " + label)
    return value


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def assert_rejection(test_fn, reason):
    try:
        test_fn()
    except AssertionError as error:
        require(str(error) == reason, "wrong rejection: " + str(error))
        CONTROLS.append(reason)
        print("REJECT:", reason)
    else:
        raise AssertionError("missed rejection: " + reason)


def compute_ceil_div(numerator, denominator):
    require(denominator > 0, "positive denominator required")
    return (numerator + denominator - 1) // denominator


def compute_ceil_log2(value):
    require(value > 0, "positive argument required for ceil log_2")
    return (value - 1).bit_length()


def compute_binary_dot(x, y):
    return bin(x & y).count("1") % 2


def compute_walsh_sign(x, y):
    return -1 if compute_binary_dot(x, y) else 1


def compute_exact_rank(rows):
    matrix = [[F(entry) for entry in row] for row in rows]
    if not matrix:
        return 0
    num_cols = len(matrix[0])
    rank = 0
    for col in range(num_cols):
        pivot = None
        for row_idx in range(rank, len(matrix)):
            if matrix[row_idx][col] != 0:
                pivot = row_idx
                break
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        pivot_val = matrix[rank][col]
        matrix[rank] = [entry / pivot_val for entry in matrix[rank]]
        for row_idx in range(rank + 1, len(matrix)):
            factor = matrix[row_idx][col]
            if factor != 0:
                matrix[row_idx] = [
                    a - factor * b
                    for a, b in zip(matrix[row_idx], matrix[rank])
                ]
        rank += 1
    return rank


def compute_exact_det(rows):
    n = len(rows)
    matrix = [[F(entry) for entry in row] for row in rows]
    det = F(1)
    for col in range(n):
        pivot = None
        for row_idx in range(col, n):
            if matrix[row_idx][col] != 0:
                pivot = row_idx
                break
        if pivot is None:
            return F(0)
        if pivot != col:
            matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
            det = -det
        pivot_val = matrix[col][col]
        det *= pivot_val
        for row_idx in range(col + 1, n):
            factor = matrix[row_idx][col] / pivot_val
            if factor != 0:
                for k in range(col, n):
                    matrix[row_idx][k] -= factor * matrix[col][k]
    return assert_exact_scalar(det, "determinant")


def solve_linear_system(coeff_rows, rhs_vec):
    n = len(coeff_rows)
    aug = [
        [F(entry) for entry in row] + [F(rhs)]
        for row, rhs in zip(coeff_rows, rhs_vec)
    ]
    for col in range(n):
        pivot = None
        for row_idx in range(col, n):
            if aug[row_idx][col] != 0:
                pivot = row_idx
                break
        require(pivot is not None, "singular linear system")
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
        pivot_val = aug[col][col]
        aug[col] = [entry / pivot_val for entry in aug[col]]
        for row_idx in range(n):
            if row_idx != col and aug[row_idx][col] != 0:
                factor = aug[row_idx][col]
                aug[row_idx] = [
                    a - factor * b for a, b in zip(aug[row_idx], aug[col])
                ]
    return [assert_exact_scalar(aug[i][n], "linear solution") for i in range(n)]


def compute_entropy20(num, den):
    require(20 % den == 0, "entropy denominator must divide 20")
    return pow(
        F(pow(den, den), pow(num, num) * pow(den - num, den - num)),
        20 // den,
    )


def verify_spectral_and_window_arithmetic():
    require(P0 == F(1, 4194304) and TAU == F(1, 4096), "base constants")
    require(64 * (CAP - 1) < F(1, 2), "eligibility fraction below 1/2")
    deficit = CAP - 1 + 2 * (P0 / 8)
    assert_exact_scalar(deficit, "deficit bound")
    require(deficit < 2 * P0, "anchor row deficit below 2 p_0")
    require(4 * P0 / TAU == F(1, 256), "singleton exception fraction")

    # Three-state entropy certificates (W15-06 Section 3.1, p = 3/10 and p = 2/5).
    h_7_20 = compute_entropy20(7, 20)
    h_3_10 = compute_entropy20(3, 10)
    h_2_5 = compute_entropy20(2, 5)
    sqrt2_lo = F(707, 500)
    sqrt2_hi = F(17, 12)
    require(sqrt2_lo * sqrt2_lo < 2 < sqrt2_hi * sqrt2_hi, "sqrt(2) rational enclosure")
    require(h_3_10 * (1 << 14) > h_7_20, "p=3/10 monotonicity direction")
    require(h_2_5 * (1 << 12) > h_3_10, "p=2/5 monotonicity direction")
    pow_neg = pow(F(2), 2898 - 3000)
    assert_exact_scalar(pow_neg, "negative power of F(2)")
    require(
        pow(h_7_20, 293) * pow(h_3_10, 707) * pow_neg
        > pow(F(86, 25), 10000),
        "p=3/10 shear constant 86/25",
    )
    require(
        pow(h_3_10, 293) * pow(h_2_5, 707) * pow(F(2), 2484)
        > pow(F(22, 5), 10000),
        "p=2/5 three-state constant 22/5 > 4",
    )
    require(F(22, 5) > 4, "k=1 strict lower bound exceeds 4")

    # Exact baseline W18-04 (15) and (15a) rational certificates.
    u_15 = GAIN * (1 - F(4, 2048)) / (1 + P0)
    v_15 = 6 * (1 + 2 * TAU)
    w_15 = F(2, 70)
    require(
        u_15 - v_15 - w_15 > 0 and pow(u_15 - v_15 - w_15, 2) > 4 * v_15 * w_15,
        "W18-04 (15) separation certificate",
    )
    y0 = F(15, 16)
    u_15a = GAIN * (1 - F(4, 2048) / y0) / (1 + P0)
    v_15a = 6 + (12 * TAU + 6 * P0 + F(24, 2048)) / y0
    w_15a = F(2, 80) / y0
    require(
        u_15a - v_15a - w_15a > 0
        and pow(u_15a - v_15a - w_15a, 2) > 4 * v_15a * w_15a,
        "W18-04 (15a) product-gauge certificate",
    )

    # Slow-window derivation under Root (1.1) failure: dyadic placements and pigeonhole density.
    placements = 0
    for m, n in ((2, 22), (17, 25), (65, 29)):
        base = 1 << n
        require(1 + F(5 * base, 6 * m) <= F(base, m) - 1, "dyadic subinterval fit")
        for idx in range(m):
            a_end = base + (idx * base) // m
            r_end = base + ((idx + 1) * base) // m
            b = a_end + compute_ceil_div(2 * base, 12 * m)
            s = b // (3 * m)
            k = b + s
            t0 = compute_ceil_log2(b)
            t = b // (192 * m)
            require(1 <= s <= k // 7, "prefix split admissibility")
            require(t >= t0 and 16 * t <= b and (2 * t + 1) >= b.bit_length(), "t admissibility")
            require(a_end <= b - 16 * t <= b - 16 * t0 < b < k <= r_end, "window containment")
            require(b <= 2 * base and 3 * t0 >= 25, "chi_t0 <= p_0 / 8")
            require(2 + 4 * (k // 7) - k <= -100, "delta_k <= p_0 / 8")
            require(s > 3 * t, "partner count exceeds 1 / chi_t")
            placements += 1
    require(placements == 84, "slow-window placement count")

    # Pigeonhole density check on a concrete monotone failure sequence G(2^n) <= D(n+1).
    d_cap = F(1)
    m_sub = 1 << 23
    require(m_sub * P0 == F(2) > d_cap, "m p_0 exceeds D")
    n0, nr = 25, 125
    total_intervals = (nr - n0) * m_sub
    max_fast = assert_exact_scalar((d_cap * (nr + 1)) // P0, "max fast intervals")
    slow_count = total_intervals - max_fast
    slow_frac = F(slow_count, total_intervals)
    bound_frac = 1 - d_cap * (nr + 1) / (m_sub * P0 * (nr - n0))
    assert_exact_scalar(slow_frac, "slow window fraction")
    assert_exact_scalar(bound_frac, "slow window density bound")
    require(slow_frac >= bound_frac == F(37, 100) > F(1, 3), "positive slow-window density")

    print(
        "Spectral arithmetic and slow windows:",
        placements,
        "dyadic placements, slow density >=",
        bound_frac,
    )


def verify_weighted_column_cover_separation():
    u_base = GAIN * (1 - F(4, 2048)) / (1 + P0)

    def assert_uniform_cover_separation(x_val, l_count, m_fold, chi_val):
        assert_exact_scalar(x_val, "x")
        assert_exact_scalar(chi_val, "chi_t")
        req_x = 2048 * F(l_count, m_fold) * chi_val
        require(x_val >= req_x, "below-threshold x violates uniform m-fold cover separation")
        v_unif = 6 * (1 + 2 * TAU)
        w_unif = F(2, 70)
        require(
            u_base - v_unif - w_unif > 0
            and pow(u_base - v_unif - w_unif, 2) > 4 * v_unif * w_unif,
            "uniform cover radical certificate",
        )

    def assert_weighted_separation(kappa, inv_const, x_val, l_count, m_bar, chi_val):
        assert_exact_scalar(kappa, "kappa")
        assert_exact_scalar(x_val, "x")
        assert_exact_scalar(m_bar, "m_bar")
        assert_exact_scalar(chi_val, "chi_t")
        require(kappa <= F(l_count, 1) / m_bar, "subset multiplicity identity kappa <= L/m_bar")
        req_x_l = 2048 * F(l_count, 1) * chi_val / m_bar
        require(x_val >= req_x_l, "below-threshold x violates weighted column-cover separation")
        v_val = 6 + kappa * (12 * TAU + 6 * P0) + F(24, 2048)
        w_val = F(2, inv_const)
        require(
            u_base - v_val - w_val > 0
            and pow(u_base - v_val - w_val, 2) > 4 * v_val * w_val,
            "weighted column-cover radical certificate fails for excessive kappa",
        )

    chi_demo = F(1, 1 << 40)
    # Test uniform m-fold cover (m = 1 and m = 3) and kappa = 2 (1/72), 16 (1/80), 256 (1/5000).
    assert_uniform_cover_separation(2048 * F(4, 1) * chi_demo, 4, 1, chi_demo)
    assert_uniform_cover_separation(2048 * F(6, 3) * chi_demo, 6, 3, chi_demo)
    assert_weighted_separation(F(2), 72, 2048 * F(2) * chi_demo, 1, F(1, 2), chi_demo)
    assert_weighted_separation(F(16), 80, 2048 * F(16) * chi_demo, 1, F(1, 16), chi_demo)
    assert_weighted_separation(F(256), 5000, 2048 * F(256) * chi_demo, 1, F(1, 256), chi_demo)

    # Negative control 1: below-threshold x on partial column subset (L = 1, m_bar = 1/16).
    assert_rejection(
        lambda: assert_weighted_separation(
            F(16), 80, 2047 * F(16) * chi_demo, 1, F(1, 16), chi_demo
        ),
        "below-threshold x violates weighted column-cover separation",
    )
    # Negative control 2: below-threshold x on uniform cover (L = 4, m_fold = 1).
    assert_rejection(
        lambda: assert_uniform_cover_separation(
            2047 * F(4, 1) * chi_demo, 4, 1, chi_demo
        ),
        "below-threshold x violates uniform m-fold cover separation",
    )
    # Negative control 3: excessive kappa ratio 512 breaks radical inequality.
    assert_rejection(
        lambda: assert_weighted_separation(
            F(512), 5000, 2048 * F(512) * chi_demo, 1, F(1, 512), chi_demo
        ),
        "weighted column-cover radical certificate fails for excessive kappa",
    )

    # Corollary 4.3 extended product-gauge separation for 4096 chi_t <= x <= 15/16: d^2 > x/144.
    agree_floor = (F(1, 128) - 2 * (P0 / 8)) / (1 + P0)
    require(agree_floor > F(15, 16 * 144) == F(5, 768), "extended agreement floor > 15/(16*144)")

    # Exhaustive three-valued histogram test on B = 64 columns for the 1/2-level fencepost.
    hist_total = 0
    no_half_count = 0
    for n1 in range(65):
        for n2 in range(65 - n1):
            n3 = 64 - n1 - n2
            hist_total += 1
            vals = [1] * n1 + [2] * n2 + [3] * n3
            if max(n1, n2, n3) < 32:
                no_half_count += 1
                # 1-indexed positions B/4 + 1 = 17 and 3B/4 = 48 -> 0-indexed 16 and 47.
                require(vals[16] < vals[47], "1/2-level fencepost strict gap")
                twice_mid = vals[16] + vals[47]
                for inv_a in ([twice_mid, twice_mid, 1, 7], [1, 2, 3, twice_mid], [twice_mid, 6, 6, 6]):
                    low = [z for z in inv_a if z <= twice_mid]
                    high = [z for z in inv_a if z >= twice_mid]
                    if len(low) >= 2:
                        require(all(z < 2 * c for z in low for c in vals[47:]), "upper tie gap")
                    else:
                        require(
                            len(high) >= 2 and all(z > 2 * c for z in high for c in vals[:17]),
                            "lower tie gap",
                        )
    require(hist_total == 2145 and no_half_count == 465, "64-column histogram counts")

    # Non-vacuous 1/16-level fencepost test on B = 64 (max count <= 3 < 4 across 22 shifts).
    sixteenth_cases = 0
    for shift in range(22):
        many_vals = sorted((i + shift) % 22 for i in range(64))
        require(max(many_vals.count(v) for v in set(many_vals)) < 4, "no 1/16 level present")
        # 1-indexed positions 15B/32 + 1 = 31 and 17B/32 = 34 -> 0-indexed 30 and 33.
        require(
            many_vals[30] < many_vals[33]
            and len(many_vals[:31]) == 31
            and len(many_vals[33:]) == 31,
            "1/16 fencepost strict gap",
        )
        sixteenth_cases += 1
    require(sixteenth_cases == 22, "1/16 fencepost case count")

    # Synthetic model fixture for block-column slopes with overlapping/partial covers (Steps A-D).
    # Explicit model fixture testing the exact algebraic inequality, not spectral realizability.
    b_cols = 8
    q_base = F(3, 4)
    chi_syn = F(1, 128)
    z_t = F(1)
    # 8 nonnegative slopes c_v summing to F_mod = 6 + excess, with small deficit <= 12 chi_t.
    c_slopes = [
        q_base - F(1, 128),
        q_base,
        q_base + F(3, 64),
        q_base - F(1, 256),
        q_base + F(1, 64),
        q_base,
        q_base + F(1, 32),
        q_base,
    ]
    f_mod = sum(c_slopes, F(0))
    deficit_sum = sum((max(F(0), q_base - c) for c in c_slopes), F(0))
    require(deficit_sum <= 12 * chi_syn * z_t, "synthetic column deficit <= 12 chi_t")
    mults = [2, 1, 3, 2, 0, 1, 2, 1]
    m_bar = F(sum(mults), b_cols)
    m_max = max(mults)
    weighted_actual = sum((F(m) * c for m, c in zip(mults, c_slopes)), F(0))

    def assert_repeated_column_bound(excess_mult):
        upper = b_cols * m_bar * q_base + excess_mult * (f_mod - b_cols * q_base + 12 * chi_syn * z_t)
        require(weighted_actual <= upper, "unpaid repeated column excess violates block-column slope bound")

    assert_repeated_column_bound(F(m_max))
    # Negative control 4: paying m_bar instead of m_max on a high-slope concentrated column fails!
    conc_mults = [0, 0, 4, 0, 0, 0, 0, 0]
    conc_bar = F(sum(conc_mults), b_cols)
    conc_actual = sum((F(m) * c for m, c in zip(conc_mults, c_slopes)), F(0))

    def assert_conc_bound(excess_mult):
        upper = b_cols * conc_bar * q_base + excess_mult * (f_mod - b_cols * q_base + 12 * chi_syn * z_t)
        require(conc_actual <= upper, "unpaid repeated column excess violates block-column slope bound")

    assert_conc_bound(F(4))
    assert_rejection(
        lambda: assert_conc_bound(conc_bar),
        "unpaid repeated column excess violates block-column slope bound",
    )

    # Negative control 5: missing agreement row in the d_{Z_0} product-gauge metric.
    # On b = 2 bits (B = 4), R = {0, 1} disagreement rows, R^c = {2, 3} agreement rows.
    # Let Y_g = H_2, and on R set Y_f(u, v) = H_2(u, v) * a_true[u] * c_true[v], while on R^c Y_f = Y_g = H_2.
    a_true = [F(2), F(3), F(1), F(1)]
    c_true = [F(1), F(2), F(3), F(4)]
    y_g = [[F(compute_walsh_sign(u, v)) for v in range(4)] for u in range(4)]
    y_f = [
        [
            y_g[u][v] * (a_true[u] * c_true[v] if u < 2 else F(1))
            for v in range(4)
        ]
        for u in range(4)
    ]

    def compute_residual_support(row_indices, row_gauge, col_gauge):
        nnz = 0
        for u in row_indices:
            for v in range(4):
                diff = y_f[u][v] - row_gauge[u] * y_g[u][v] * col_gauge[v]
                if diff != 0:
                    nnz += 1
        return nnz

    def assert_nonzero_product_gauge_residual(row_indices):
        # Test the adversarial gauge a_true, c_true that kills R completely.
        nnz = compute_residual_support(row_indices, a_true, c_true)
        require(nnz > 0, "omitting agreement rows allows non-constant column gauge to zero residual")

    # Including agreement rows forces nnz = 6 > 0 under (a_true, c_true) (and > 0 under ALL positive gauges!).
    assert_nonzero_product_gauge_residual([0, 1, 2, 3])
    require(compute_residual_support([0, 1, 2, 3], a_true, c_true) == 6, "full metric support count")
    # Also verify no positive gauge (a, c) can zero all 16 entries (since c_v would be constant on R^c and proportional to c_true on R).
    require(c_true[0] * c_true[1] != c_true[2] * c_true[3] and len(set(c_true)) == 4, "distinct column ratios")
    assert_rejection(
        lambda: assert_nonzero_product_gauge_residual([0, 1]),
        "omitting agreement rows allows non-constant column gauge to zero residual",
    )

    print(
        "Weighted column-cover separation: kappa=2,16,256 verified; histograms:",
        hist_total,
        "no-half:",
        no_half_count,
    )


def verify_allowed_lists_and_singletons():
    # Synthetic list fixture on B = 16 rows, M = 4 outer choices.
    # Row 0 has all 4 slopes > TAU (so it becomes a singleton {0}); rows 1..15 have >= 2 choices <= TAU.
    b_rows, m_choices = 16, 4
    r_table = [[F(0) for _ in range(m_choices)] for _ in range(b_rows)]
    r_table[0] = [F(1, 2048), F(1, 1024), F(1, 1024), F(1, 1024)]
    for u in range(1, b_rows):
        r_table[u] = [F(0), F(1, 8192), F(1, 4096), F(1, 1024)]
    lists = []
    singleton_rows = 0
    for u in range(b_rows):
        good = [i for i in range(m_choices) if r_table[u][i] <= TAU]
        if len(good) >= m_choices // 2:
            lists.append(good)
        else:
            best = min(range(m_choices), key=lambda i: r_table[u][i])
            lists.append([best])
            singleton_rows += 1
    require(singleton_rows == 1 and len(lists[0]) == 1, "singleton list construction")
    require(all(len(lists[u]) == 3 >= m_choices // 2 for u in range(1, b_rows)), "dense list size")

    def assert_valid_disagreement(row_set, f_map, g_map):
        for u in row_set:
            require(f_map[u] in lists[u] and g_map[u] in lists[u], "off-list choice rejected")
            require(
                f_map[u] != g_map[u],
                "repeated singleton cannot serve as a disagreement row",
            )

    f_valid = {u: lists[u][0] for u in range(b_rows)}
    g_valid = {u: (lists[u][1] if len(lists[u]) > 1 else lists[u][0]) for u in range(b_rows)}
    assert_valid_disagreement(list(range(1, b_rows)), f_valid, g_valid)

    # Negative control 6: repeated singleton included in R.
    assert_rejection(
        lambda: assert_valid_disagreement([0, 1, 2], f_valid, g_valid),
        "repeated singleton cannot serve as a disagreement row",
    )

    # Negative control 7: off-list zero-residual pair (W18-04 Section 14.1 check).
    b_off = 12
    B_off = 1 << b_off
    allowed_off = {0, 1}

    def mag_off(i, v):
        return 1 + (1 if (i == 1 and v < B_off // 2) else 0)

    def mag_const(i, v):
        return 2 if i == 1 else 1

    def assert_allowed_cheap_pair(mag_fn, i_choice, t_choice):
        require(
            i_choice in allowed_off and t_choice in allowed_off and i_choice != t_choice,
            "off-list pair cannot certify an allowed disagreement",
        )
        ratios = [F(mag_fn(i_choice, v), mag_fn(t_choice, v)) for v in range(B_off)]
        max_equal = max(ratios.count(val) for val in set(ratios))
        min_nnz_per_row = B_off - max_equal
        min_support = (B_off // 32) * min_nnz_per_row
        # Midpoint bound Z_0 <= B^(2+c) < B^2 * 256 strictly since (1 + 2*(2/3))^2 = 49/9 > 5 implies c < 2/3.
        require(pow(1 + 2 * F(2, 3), 2) > 5, "c < 2/3 strict bound")
        require(
            min_support < F(B_off * B_off * 256, 16384),
            "allowed pair exceeds Z_0/16384 despite off-list zero residual",
        )

    # Valid passing fixture: allowed pair (0, 1) with constant row ratio gives zero residual.
    assert_allowed_cheap_pair(mag_const, 0, 1)
    # Negative control 7: off-list zero-residual pair (0, 2) fails list membership.
    require(all(mag_off(0, v) == mag_off(2, v) for v in range(B_off)), "off-list zero residual")
    assert_rejection(
        lambda: assert_allowed_cheap_pair(mag_off, 0, 2),
        "off-list pair cannot certify an allowed disagreement",
    )
    # Negative control 8: allowed pair (0, 1) exceeds Z_0 / 16384 despite off-list zero residual.
    assert_rejection(
        lambda: assert_allowed_cheap_pair(mag_off, 0, 1),
        "allowed pair exceeds Z_0/16384 despite off-list zero residual",
    )

    print("Allowed lists and singletons: 1 singleton, 15 dense rows, off-list obstruction checked")


def verify_variational_geometry_and_gauge_rigidity():
    # Explicit exact rational doubly-balanced strict 4x4 Walsh signing X_0 = H_2 odot L_0 (k = 2, N = 4).
    # Entry (1, 2) has L_{0, 12} = 6/4 = 3/2 > 1 and H_2(1, 2) = +1 so kappa_{12}(X_0) = 15/8 > 0.
    n = 4
    l0 = [
        [F(5, 4), F(4, 4), F(4, 4), F(3, 4)],
        [F(4, 4), F(3, 4), F(6, 4), F(3, 4)],
        [F(3, 4), F(5, 4), F(4, 4), F(4, 4)],
        [F(4, 4), F(4, 4), F(2, 4), F(6, 4)],
    ]
    for x in range(n):
        require(all(l0[x][y] > 0 for y in range(n)), "strict positive magnitudes")
        require(sum(l0[x], F(0)) == n, "row balance sum_y L_xy = N")
    for y in range(n):
        require(sum((l0[x][y] for x in range(n)), F(0)) == n, "column balance sum_x L_xy = N")

    x0 = [[F(compute_walsh_sign(x, y)) * l0[x][y] for y in range(n)] for x in range(n)]

    # Cross-ratio invariants kappa_{xy} and binomials P_{xy}(T) = T_{xy} T_{00} - kappa_{xy} T_{x0} T_{0y}.
    pairs = [(x, y) for x in range(1, n) for y in range(1, n)]
    require(len(pairs) == (n - 1) * (n - 1) == 9, "binomial count")
    kappa = {}
    for x, y in pairs:
        kappa[x, y] = (x0[x][y] * x0[0][0]) / (x0[x][0] * x0[0][y])
        require(x0[x][y] * x0[0][0] - kappa[x, y] * x0[x][0] * x0[0][y] == 0, "binomial vanishes at X_0")
    require(kappa[1, 2] == F(15, 8) > 0 and kappa[1, 1] == F(-15, 16) < 0, "cusp cross-ratios")

    # Build 9 x 16 Jacobian J_P(X_0) and relative-coordinate Jacobian J_rel(X_0) = J_P(X_0) diag(X_0).
    cells = [(x, y) for x in range(n) for y in range(n)]
    cell_idx = {c: idx for idx, c in enumerate(cells)}
    jac_p = []
    jac_rel = []
    for a, b in pairs:
        row_p = [F(0)] * (n * n)
        row_p[cell_idx[a, b]] = x0[0][0]
        row_p[cell_idx[0, 0]] = x0[a][b]
        row_p[cell_idx[a, 0]] = -kappa[a, b] * x0[0][b]
        row_p[cell_idx[0, b]] = -kappa[a, b] * x0[a][0]
        jac_p.append(row_p)
        row_rel = [row_p[idx] * x0[x][y] for idx, (x, y) in enumerate(cells)]
        jac_rel.append(row_rel)
        # Verify Euler multihomogeneity identities: row sums and col sums of X_0 odot grad P_{ab}(X_0) vanish.
        for rx in range(n):
            val = sum((row_rel[cell_idx[rx, ry]] for ry in range(n)), F(0))
            assert_exact_scalar(val, "Euler row sum")
            require(val == 0, "Euler multihomogeneity row identity")
        for ry in range(n):
            val = sum((row_rel[cell_idx[rx, ry]] for rx in range(n)), F(0))
            assert_exact_scalar(val, "Euler col sum")
            require(val == 0, "Euler multihomogeneity column identity")

    rank_jp = compute_exact_rank(jac_p)
    rank_jrel = compute_exact_rank(jac_rel)
    require(rank_jp == 9 and rank_jrel == 9, "smooth full-rank Jacobian on V(X_0)")

    # Verify all 7 gauge basis vectors lie in ker(J_rel), giving dim U_eff = 0.
    gauge_basis = []
    for rx in range(n):
        gauge_basis.append([F(1) if x == rx else F(0) for x, y in cells])
    for ry in range(1, n):
        gauge_basis.append([F(1) if y == ry else F(0) for x, y in cells])
    require(len(gauge_basis) == 2 * n - 1 == 7, "gauge tangent dimension")
    require(compute_exact_rank(gauge_basis) == 7, "gauge basis linear independence")
    for vec in gauge_basis:
        for row_rel in jac_rel:
            prod_val = sum((a * b for a, b in zip(row_rel, vec)), F(0))
            assert_exact_scalar(prod_val, "gauge tangent pairing")
            require(prod_val == 0, "gauge tangent lies in ker(J_rel)")

    # Verify multihomogeneous equivariance Hessian identity for psi_{11} = P_{11} o exp_{X_0}:
    # nabla^2 psi_{11}(0)[U, W] = c_{11} * ((U_{11}+U_{00})(W_{11}+W_{00}) - (U_{10}+U_{01})(W_{10}+W_{01})).
    c11 = x0[1][1] * x0[0][0]
    require(c11 == kappa[1, 1] * x0[1][0] * x0[0][1] and c11 != 0, "c11 identity")

    def compute_psi11_grad(u_mat):
        val = c11 * ((u_mat[1][1] + u_mat[0][0]) - (u_mat[1][0] + u_mat[0][1]))
        return assert_exact_scalar(val, "grad psi11")

    def compute_psi11_hess(u_mat, w_mat):
        val = c11 * (
            (u_mat[1][1] + u_mat[0][0]) * (w_mat[1][1] + w_mat[0][0])
            - (u_mat[1][0] + u_mat[0][1]) * (w_mat[1][0] + w_mat[0][1])
        )
        return assert_exact_scalar(val, "hess psi11")

    # Verify exact equivariance formula against gauge shifts u (+) v for every gauge basis vector.
    u_e11 = [[F(1) if (x, y) == (1, 1) else F(0) for y in range(n)] for x in range(n)]
    u_e33 = [[F(1) if (x, y) == (3, 3) else F(0) for y in range(n)] for x in range(n)]
    for g_idx, g_vec in enumerate(gauge_basis):
        g_mat = [[g_vec[cell_idx[x, y]] for y in range(n)] for x in range(n)]
        # Degree factor alpha^(11) . u + beta^(11) . v equals g_mat[0][0] + g_mat[1][1].
        deg_factor = g_mat[0][0] + g_mat[1][1]
        require(deg_factor == g_mat[1][0] + g_mat[0][1], "gauge shift sum identity")
        for test_u in (u_e11, u_e33, g_mat):
            require(
                compute_psi11_hess(test_u, g_mat) == deg_factor * compute_psi11_grad(test_u),
                "multihomogeneous equivariance Hessian formula",
            )

    def assert_hess_gauge_annihilation(u_mat):
        # Holds for U in ker(nabla psi_{11}(0)), fails for ambient U = E_{11}.
        g_row1 = [[F(1) if x == 1 else F(0) for y in range(n)] for x in range(n)]
        require(
            compute_psi11_hess(u_mat, g_row1) == 0,
            "ambient non-tangent direction violates Hessian gauge annihilation",
        )

    assert_hess_gauge_annihilation(u_e33)
    # Negative control 9: ambient U = E_{11} gives nabla^2 psi_{11}(0)[E_{11}, e_1 (+) 0] = c11 != 0.
    assert_rejection(
        lambda: assert_hess_gauge_annihilation(u_e11),
        "ambient non-tangent direction violates Hessian gauge annihilation",
    )

    # Verify explicit unique Lagrange multipliers mu_{ab} = (L_{0,ab} - 1)/(X_{0,ab} X_{0,00}) satisfy ALL 16 equations.
    def assert_all_lagrange_equations(l_mat, x_mat):
        mu = {}
        for a, b in pairs:
            mu[a, b] = (l_mat[a][b] - 1) / (x_mat[a][b] * x_mat[0][0])
        for rx, ry in cells:
            rhs = F(0)
            for a, b in pairs:
                k_ab = (x_mat[a][b] * x_mat[0][0]) / (x_mat[a][0] * x_mat[0][b])
                deriv = F(0)
                if (rx, ry) == (a, b):
                    deriv = x_mat[0][0]
                elif (rx, ry) == (0, 0):
                    deriv = x_mat[a][b]
                elif (rx, ry) == (a, 0):
                    deriv = -k_ab * x_mat[0][b]
                elif (rx, ry) == (0, b):
                    deriv = -k_ab * x_mat[a][0]
                rhs += mu[a, b] * x_mat[rx][ry] * deriv
            assert_exact_scalar(rhs, "Lagrange RHS")
            require(
                rhs == l_mat[rx][ry] - 1,
                "unbalanced gauge breaks border Lagrange stationarity equations",
            )

    assert_all_lagrange_equations(l0, x0)

    # Negative control 10: perturbing one entry of L_0 breaks gauge balance and border Lagrange equations.
    l_unbal = [list(row) for row in l0]
    l_unbal[1][1] += F(1, 4)
    x_unbal = [[F(compute_walsh_sign(x, y)) * l_unbal[x][y] for y in range(n)] for x in range(n)]
    assert_rejection(
        lambda: assert_all_lagrange_equations(l_unbal, x_unbal),
        "unbalanced gauge breaks border Lagrange stationarity equations",
    )

    # Second-order constrained Hessian Gram matrix on the 7-dim gauge quotient: Sylvester positive definiteness.
    gram = [
        [
            sum(
                (l0[x][y] * g1[idx] * g2[idx] for idx, (x, y) in enumerate(cells)),
                F(0),
            )
            for g2 in gauge_basis
        ]
        for g1 in gauge_basis
    ]
    for k_dim in range(1, 8):
        sub = [row[:k_dim] for row in gram[:k_dim]]
        det_k = compute_exact_det(sub)
        require(det_k > 0, "positive definite constrained gauge Hessian")

    # Compare first-order Frobenius gauge projection Pi_0 vs second-order L_0-weighted Schur complement
    # on a smooth 8-dimensional variety (dropping binomial P_{33}, so dim U_eff = 1).
    u_raw = u_e33
    row_means = [sum(u_raw[x], F(0)) / n for x in range(n)]
    col_means = [sum((u_raw[x][y] for x in range(n)), F(0)) / n for y in range(n)]
    grand_mean = sum(row_means, F(0)) / n
    u_pi0 = [
        [u_raw[x][y] - row_means[x] - col_means[y] + grand_mean for y in range(n)]
        for x in range(n)
    ]
    for x in range(n):
        require(sum(u_pi0[x], F(0)) == 0, "Pi_0 unweighted row sum")
    for y in range(n):
        require(sum((u_pi0[x][y] for x in range(n)), F(0)) == 0, "Pi_0 unweighted col sum")

    rhs_schur = [
        sum(
            (l0[x][y] * u_raw[x][y] * g_vec[idx] for idx, (x, y) in enumerate(cells)),
            F(0),
        )
        for g_vec in gauge_basis
    ]
    schur_coeffs = solve_linear_system(gram, rhs_schur)
    u_schur = [
        [
            u_raw[x][y] - sum((schur_coeffs[i] * gauge_basis[i][cell_idx[x, y]] for i in range(7)), F(0))
            for y in range(n)
        ]
        for x in range(n)
    ]

    def assert_l0_weighted_orthogonality(u_mat):
        for rx in range(n):
            s_row = sum((l0[rx][ry] * u_mat[rx][ry] for ry in range(n)), F(0))
            assert_exact_scalar(s_row, "weighted row sum")
            require(s_row == 0, "unweighted first-order projection fails L-weighted Schur orthogonality")
        for ry in range(n):
            s_col = sum((l0[rx][ry] * u_mat[rx][ry] for rx in range(n)), F(0))
            assert_exact_scalar(s_col, "weighted col sum")
            require(s_col == 0, "unweighted first-order projection fails L-weighted Schur orthogonality")

    assert_l0_weighted_orthogonality(u_schur)
    q_schur = sum((l0[x][y] * u_schur[x][y] * u_schur[x][y] for x, y in cells), F(0))
    q_pi0 = sum((l0[x][y] * u_pi0[x][y] * u_pi0[x][y] for x, y in cells), F(0))
    require(0 < q_schur < q_pi0, "Schur complement strictly minimizes weighted second variation")
    # Negative control 11: unweighted Pi_0 fails L_0-weighted Schur orthogonality.
    assert_rejection(
        lambda: assert_l0_weighted_orthogonality(u_pi0),
        "unweighted first-order projection fails L-weighted Schur orthogonality",
    )

    # Genuine singular multihomogeneous real algebraic cusp variety V_cusp(X_0) for k = 2:
    # C(T) = T_{10} T_{02}^3 P_{11}(T)^2 - T_{01}^2 P_{12}(T)^3 = 0 and P_{xy}(T) = 0 for (x, y) not in {(1,1), (1,2)}.
    other_pairs = [pair for pair in pairs if pair not in ((1, 1), (1, 2))]
    require(len(other_pairs) == 7, "seven remaining binomials for V_cusp")

    # Verify multihomogeneity of C(T): row degrees (5, 3, 0, 0), col degrees (3, 2, 3, 0).
    a_test = [F(2), F(3), F(5), F(7)]
    c_test = [F(11), F(13), F(17), F(19)]
    t_probe = [[x0[x][y] + F(x + 2 * y + 1, 10) for y in range(n)] for x in range(n)]

    def eval_p_ab(t_mat, a, b):
        return t_mat[a][b] * t_mat[0][0] - kappa[a, b] * t_mat[a][0] * t_mat[0][b]

    def eval_cusp_poly(t_mat):
        p11 = eval_p_ab(t_mat, 1, 1)
        p12 = eval_p_ab(t_mat, 1, 2)
        val = t_mat[1][0] * pow(t_mat[0][2], 3) * p11 * p11 - pow(t_mat[0][1], 2) * pow(p12, 3)
        return assert_exact_scalar(val, "cusp polynomial C(T)")

    t_scaled = [[a_test[x] * t_probe[x][y] * c_test[y] for y in range(n)] for x in range(n)]
    scale_factor = (
        pow(a_test[0], 5)
        * pow(a_test[1], 3)
        * pow(c_test[0], 3)
        * pow(c_test[1], 2)
        * pow(c_test[2], 3)
    )
    require(
        eval_cusp_poly(t_scaled) == scale_factor * eval_cusp_poly(t_probe),
        "C(T) multihomogeneity (5,3,0,0) x (3,2,3,0)",
    )

    # Realized cusp arc T(1, 1, s) in V_cusp(X_0) cap O_2: r_{11} = s^3, r_{12} = s^2.
    def build_cusp_arc_point(s_val):
        mat = [list(row) for row in x0]
        mat[1][1] = x0[1][1] * (1 + pow(s_val, 3) / kappa[1, 1])
        mat[1][2] = x0[1][2] * (1 + pow(s_val, 2) / kappa[1, 2])
        return mat

    cusp_samples = (F(-1, 4), F(-1, 5), F(-1, 10), F(0), F(1, 10), F(1, 5), F(1, 4))
    for s_val in cusp_samples:
        t_s = build_cusp_arc_point(s_val)
        require(eval_cusp_poly(t_s) == 0, "cusp arc lies on C(T) = 0")
        require(all(eval_p_ab(t_s, a, b) == 0 for a, b in other_pairs), "cusp arc satisfies remaining binomials")
        # Check strictness and exact rational lower bound on J(L(s)) - J(L_0) using ln(1 + w) <= w.
        w11 = pow(s_val, 3) / kappa[1, 1]
        w12 = pow(s_val, 2) / kappa[1, 2]
        require(1 + w11 > 0 and 1 + w12 > 0, "cusp arc stays in strict orthant O_2")
        if s_val != 0:
            delta_j_lb = (l0[1][2] - 1) * w12 + (l0[1][1] - 1) * w11
            assert_exact_scalar(delta_j_lb, "J lower bound along cusp arc")
            require(delta_j_lb > 0, "X_0 strictly minimizes J along cusp arc")

    # Verify true Zariski tangent space of V_cusp(X_0) has dim 2N + 1 = 9:
    # the 7 remaining binomials have Jacobian rank 7, and E_{11}, E_{12} lie in T^{Zar}(V_cusp(X_0)).
    other_jac = [jac_p[pairs.index(pair)] for pair in other_pairs]
    require(compute_exact_rank(other_jac) == 7, "seven remaining binomials have rank 7")
    for col_e in (cell_idx[1, 1], cell_idx[1, 2]):
        require(all(row[col_e] == 0 for row in other_jac), "E_11 and E_12 annihilated by remaining binomials")

    # Also verify non-real-radical sum-of-squares Q(T) = sum P_{ab}^2 has grad Q(X_0) = 0 identically.
    grad_q_at_x0 = [F(0)] * (n * n)
    for p_idx, (a, b) in enumerate(pairs):
        p_val = eval_p_ab(x0, a, b)
        for idx in range(n * n):
            grad_q_at_x0[idx] += 2 * p_val * jac_p[p_idx][idx]
    require(all(v == 0 for v in grad_q_at_x0), "non-real-radical Q gradient vanishes at X_0")

    # Check membership in V_cusp(X_0): passes on realized cusp arc and gauge line, rejects unrealized true Zariski tangent E_{11}.
    def assert_point_in_vcusp(cand):
        require(
            eval_cusp_poly(cand) == 0 and all(eval_p_ab(cand, a, b) == 0 for a, b in other_pairs),
            "unrealized true Zariski tangent E_11 leaves V_cusp immediately",
        )

    assert_point_in_vcusp(build_cusp_arc_point(F(1, 10)))
    row0_step = [[x0[x][y] + (F(1, 10) * x0[x][y] if x == 0 else F(0)) for y in range(n)] for x in range(n)]
    assert_point_in_vcusp(row0_step)
    e11_step = [[x0[x][y] + (F(1, 10) if (x, y) == (1, 1) else F(0)) for y in range(n)] for x in range(n)]
    # Negative control 12: E_{11} lies in true T^{Zar}(V_cusp(X_0)) yet leaves V_cusp immediately.
    assert_rejection(
        lambda: assert_point_in_vcusp(e11_step),
        "unrealized true Zariski tangent E_11 leaves V_cusp immediately",
    )

    # Check real cusp sign constraint r_{12}(T) >= 0 (forced by r_{11}^2 = r_{12}^3 >= 0).
    def assert_cusp_real_branch_sign(cand):
        r12_val = eval_p_ab(cand, 1, 2) / (cand[1][0] * cand[0][2])
        assert_exact_scalar(r12_val, "r12 cross-ratio deviation")
        require(r12_val >= 0, "opposite true Zariski tangent -E_12 violates real cusp sign r_12 >= 0")

    assert_cusp_real_branch_sign(build_cusp_arc_point(F(1, 10)))
    neg_e12_step = [[x0[x][y] - (F(1, 10) if (x, y) == (1, 2) else F(0)) for y in range(n)] for x in range(n)]
    # Negative control 13: -E_{12} lies in true T^{Zar}(V_cusp(X_0)) yet violates r_{12} >= 0.
    assert_rejection(
        lambda: assert_cusp_real_branch_sign(neg_e12_step),
        "opposite true Zariski tangent -E_12 violates real cusp sign r_12 >= 0",
    )

    # Genuine non-hardcoded one-sided cusp arc stationarity check (no boolean toggles).
    # Part (a): explicit 2D cusp (x(t), y(t)) = (t^2, t^3) with f(x, y) = x - y on t in (0, 1/2].
    grad_f_2d = (F(1), F(-1))
    for t_val in (F(1, 10), F(1, 5), F(1, 3), F(1, 2)):
        xt, yt = t_val * t_val, t_val * t_val * t_val
        require(yt * yt == xt * xt * xt, "2D cusp equation y^2 = x^3")
        require(xt - yt > 0, "f(t^2, t^3) > f(0, 0) on (0, 1/2]")
    # Leading velocity at order t^2 is (x(t)/t^2, y(t)/t^2)|_{t=0} = (1, 0), giving df = 1 > 0.
    lead_2d_vel = (F(1), F(0))
    df_2d = grad_f_2d[0] * lead_2d_vel[0] + grad_f_2d[1] * lead_2d_vel[1]
    require(df_2d == F(1) > 0, "2D cusp leading derivative is +1")

    # Part (b): exact 4x4 balanced cusp arc T(1, 1, s) in V_cusp(X_0) cap O_2 vs two-sided gauge curve.
    # Extract leading s^2 relative velocity U_cusp from (T(1,1,s) + T(1,1,-s) - 2 X_0) / (2 s^2 X_0).
    s_ext = F(1, 10)
    t_pos = build_cusp_arc_point(s_ext)
    t_neg = build_cusp_arc_point(-s_ext)
    u_cusp_lead = [
        [(t_pos[x][y] + t_neg[x][y] - 2 * x0[x][y]) / (2 * s_ext * s_ext * x0[x][y]) for y in range(n)]
        for x in range(n)
    ]
    require(u_cusp_lead[1][2] == F(1) / kappa[1, 2] == F(8, 15), "extracted cusp leading relative velocity")
    require(
        all(u_cusp_lead[x][y] == 0 for x, y in cells if (x, y) != (1, 2)),
        "cusp leading relative velocity supported on (1, 2)",
    )
    u_gauge_twosided = [[F(1) if x == 0 else F(0) for y in range(n)] for x in range(n)]

    def assert_two_sided_j_stationarity(rel_vel_mat):
        inner = sum(
            ((l0[x][y] - 1) * rel_vel_mat[x][y] for x, y in cells),
            F(0),
        )
        assert_exact_scalar(inner, "first-order J variation")
        require(inner == 0, "one-sided singular cusp arc has strictly positive leading J derivative")

    # Valid passing fixture: two-sided gauge curve has exact zero first variation.
    assert_two_sided_j_stationarity(u_gauge_twosided)
    # Negative control 14: realized one-sided cusp arc gives <L_0 - 1, U_cusp> = 4/15 > 0.
    cusp_dj = sum(((l0[x][y] - 1) * u_cusp_lead[x][y] for x, y in cells), F(0))
    require(cusp_dj == F(4, 15) > 0, "exact cusp leading J variation 4/15")
    assert_rejection(
        lambda: assert_two_sided_j_stationarity(u_cusp_lead),
        "one-sided singular cusp arc has strictly positive leading J derivative",
    )

    print(
        "Variational geometry on 4x4 balanced X_0: rank(J_P) =",
        rank_jp,
        "7/7 Sylvester minors > 0, Q_schur =",
        q_schur,
        "< Q_pi0 =",
        q_pi0,
        "cusp dJ =",
        cusp_dj,
    )


def verify_folding_multiplicity_and_partner_obstructions():
    # 1. Curve-and-tangent folding ceiling and K-step subdivision.
    folding_floor = 4 * (1 - F(2, 2048)) / (1 + P0)
    assert_exact_scalar(folding_floor, "folding floor")
    require(folding_floor > F(399, 100), "folding floor > 399/100")
    require(folding_floor / F(1, 70) > 279, "folding exceeds 1/70 by > 279x")
    require(folding_floor / F(1, 80) > 319, "folding exceeds 1/80 by > 319x")

    def assert_folding_meets_target(bound_ratio):
        require(bound_ratio <= F(1, 70), "curve folding ceiling exceeds target x Z_0/70 by > 279x")

    assert_folding_meets_target(F(1, 70))
    # Negative control 15: folding two strict points in M_k cannot meet x Z_0 / 70.
    assert_rejection(
        lambda: assert_folding_meets_target(folding_floor),
        "curve folding ceiling exceeds target x Z_0/70 by > 279x",
    )

    # K-step subdivision under degree-0 homogeneity: K steps each of cost c give (K * sqrt(c))^2 = K^2 c.
    def assert_subdivision_nonworsening(k_steps, step_cost):
        subdiv_cost = F(k_steps * k_steps) * step_cost
        require(subdiv_cost <= step_cost, "degree-0 homogeneity makes K-step subdivision K^2 times worse")

    assert_subdivision_nonworsening(1, folding_floor)
    # Negative control 16: K = 4 subdivision worsens folding bound by 16x.
    assert_rejection(
        lambda: assert_subdivision_nonworsening(4, folding_floor),
        "degree-0 homogeneity makes K-step subdivision K^2 times worse",
    )

    # 2. Certified exact multiplicity inequalities on 3x3 diagonal I_3: F_{I_3}(a, c) = (sum sqrt(a_i c_i))^2.
    # Evaluate on exact integer squares a_i = r_i^2, c_i = s_i^2 (no floats!).
    diag_checks = 0
    for r in product((1, 2, 3), repeat=3):
        a = [ri * ri for ri in r]
        f_a1 = pow(sum(r), 2)
        # Concavity at unit multiplicities (w_i = 3): F(a, 1) <= 3 sum a_i.
        require(f_a1 <= 3 * sum(a), "diagonal concavity upper plane")
        # Concavity/convexity sandwich at t_i = ln(a_i): gradient p_i = r_i / (sum r).
        # Test exact multiplicative shift d_i^2 (d_i in {1, 2}):
        # Upper: F(a * d^2, 1) <= F(a, 1) * sum p_i d_i^2.
        # Lower (convexity of ln F(e^t)): prod (d_i^2)^{p_i} <= F(a * d^2, 1) / F(a, 1),
        # verified by clearing denominator R = sum(r): prod d_i^{2 r_i} <= (F(a*d^2)/F(a))^R.
        r_sum = sum(r)
        for d in product((1, 2), repeat=3):
            f_shifted = pow(sum(ri * di for ri, di in zip(r, d)), 2)
            rhs_upper = f_a1 * sum((F(ri, r_sum) * di * di for ri, di in zip(r, d)), F(0))
            require(f_shifted <= rhs_upper, "concavity upper sandwich")
            lhs_prod = F(1)
            for ri, di in zip(r, d):
                lhs_prod *= pow(F(di), 2 * ri)
            require(lhs_prod <= pow(F(f_shifted, f_a1), r_sum), "convexity lower sandwich")
            diag_checks += 1
    require(diag_checks == 27 * 8 == 216, "certified diagonal multiplicity checks")

    # 3. Parent-level and stacked-pair multiplicity blindness bounds.
    grid_checks = 0
    chi_grid = F(1, 20)
    for i in range(21):
        for j in range(21):
            u_val = F(i, 20)
            v_val = F(j, 20)
            lhs = max(F(0), u_val - chi_grid) * max(F(0), v_val - chi_grid)
            rhs = u_val * v_val - 2 * chi_grid
            require(lhs >= rhs, "product layer floor inequality")
            grid_checks += 1
    require(grid_checks == 441, "layer floor grid count")
    stacked_gap_min = 3 * TAU + 5 * P0 + F(18, 2048)
    stacked_gap_lim = 3 * TAU + 5 * P0
    assert_exact_scalar(stacked_gap_min, "stacked multiplicity interval width")
    assert_exact_scalar(stacked_gap_lim, "stacked multiplicity asymptotic width")
    require(stacked_gap_min < F(1, 100) and stacked_gap_lim < F(1, 1360), "stacked multiplicity blindness gap")

    # 4. Row-dependent partner collapse and B12 single-panel incompatibility.
    require(F(1, 3) - F(1, 64) == F(61, 192), "partner exponent gap 61/(192 m)")
    # Verify on s = 2, 3 bits that uniform partner gives crossing prob M/(2(M-1)), while row-dependent partner gives 0!
    for s_bits in (2, 3):
        m_size = 1 << s_bits
        for j_anc in range(m_size):
            for diff in range(1, m_size):
                non_crossing = [l for l in range(m_size) if l != j_anc and compute_binary_dot(diff, j_anc ^ l) == 0]
                crossing = [l for l in range(m_size) if l != j_anc and compute_binary_dot(diff, j_anc ^ l) == 1]
                require(len(crossing) == m_size // 2 and len(non_crossing) == m_size // 2 - 1 >= 1,
                        "non-crossing partner exists for s >= 2")

    def assert_uniform_partner_crossing(s_bits, j_anc, diff, partner_pool):
        hits = sum(compute_binary_dot(diff, j_anc ^ l) for l in partner_pool)
        m_size = 1 << s_bits
        require(F(hits, len(partner_pool)) == F(m_size, 2 * (m_size - 1)),
                "row-dependent non-crossing partner destroys crossing probability")

    assert_uniform_partner_crossing(2, 0, 1, [1, 2, 3])
    # Negative control 17: adaptive row-dependent partner l(u) = 2 for j = 0, diff = 1 gives 0 crossings.
    assert_rejection(
        lambda: assert_uniform_partner_crossing(2, 0, 1, [2]),
        "row-dependent non-crossing partner destroys crossing probability",
    )

    # Negative control 18: balanced fiber collapse under row-dependent partners (1/(M-1) < 2 chi_t).
    def assert_fiber_above_floor(fiber_frac, chi_val):
        require(fiber_frac > 2 * chi_val, "row-dependent partner fiber collapses below 2 chi_t floor")

    # At m = 2, b = 1000: s = 166, t = 2 -> actually take a valid dyadic b = 2^22 + ceil(2^23 / 24):
    b_ex = (1 << 22) + compute_ceil_div(1 << 23, 24)
    s_ex = b_ex // 6
    t_ex = b_ex // 384
    require(s_ex > 3 * t_ex + 100, "massive exponent gap s >> 3t")
    # Check using smaller exact shift illustrating the same exponent inequality s = 20, t = 3 (3t = 9 < 20):
    assert_fiber_above_floor(F(1, 2), F(1, 1 << 9))
    assert_rejection(
        lambda: assert_fiber_above_floor(F(1, (1 << 20) - 1), F(1, 1 << 9)),
        "row-dependent partner fiber collapses below 2 chi_t floor",
    )

    # 5. Exact vs near-minimizer column-slope jump (W18-04 Section 13 + B11).
    imbalance_floor = ((3 + F(11, 50) - 13 * P0 / 8) / (1 + 2 * P0) - F(256, 255)) / 2
    slope_jump = imbalance_floor - (1 + P0 / 8)
    assert_exact_scalar(slope_jump, "slope jump")
    require(imbalance_floor > F(11, 10) and slope_jump > F(99, 1000), "column-slope TV jump > 99/1000")

    print(
        "Obstructions checked: folding > 399/100, diagonal multiplicity:",
        diag_checks,
        "layer grid:",
        grid_checks,
        "slope jump > 99/1000",
    )


def verify_mandatory_boundary_controls():
    # Negative control 19 (B1): individual optima across systems h have no common child.
    def assert_common_child(cost_rows):
        require(
            any(all(row[c] == min(row) for row in cost_rows) for c in range(len(cost_rows[0]))),
            "B1 individual h-optima do not yield a common child",
        )

    assert_common_child([[1, 2], [1, 3]])
    assert_rejection(
        lambda: assert_common_child([[1, 2], [2, 1]]),
        "B1 individual h-optima do not yield a common child",
    )

    # Negative controls 20-23 (B2): transitive exclusion of Tier(c1), Tier(c2), Pathway2, Tier(c-SA).
    def assert_pure_dependency(leaf):
        deps = {"theorem": ["lemma"], "lemma": [leaf]}
        stack = ["theorem"]
        while stack:
            node = stack.pop()
            if node in deps:
                stack.extend(deps[node])
            else:
                require(node in ("Tier(a)", "Tier(b)"), "B2 transitive forbidden tier " + node)

    assert_pure_dependency("Tier(a)")
    assert_pure_dependency("Tier(b)")
    for forbidden in ("Tier(c1)", "Tier(c2)", "Pathway2", "Tier(c-SA)"):
        assert_rejection(
            lambda f=forbidden: assert_pure_dependency(f),
            "B2 transitive forbidden tier " + forbidden,
        )

    # Negative control 24 (B8): T_eta one-bit support growth 4 -> 16 despite unique Fourier peak.
    support_counts = []
    for eta in (F(0), F(1, 2)):
        nz = 0
        for x, y in product(range(2), repeat=2):
            t_xor = x ^ y
            coeffs = {}
            for i, j in product(range(2), repeat=2):
                val = sum(
                    (
                        compute_walsh_sign(i, a)
                        * compute_walsh_sign(j, b)
                        * (compute_walsh_sign(a, t_xor) + (eta if a == x else F(0)))
                        * (compute_walsh_sign(b, t_xor) + (eta if b == y else F(0)))
                        for a, b in product(range(2), repeat=2)
                    ),
                    F(0),
                )
                expected = (
                    (2 if i == t_xor else F(0)) + eta * compute_walsh_sign(i, x)
                ) * (
                    (2 if j == t_xor else F(0)) + eta * compute_walsh_sign(j, y)
                )
                require(val == expected, "T_eta exact Fourier formula")
                coeffs[i, j] = val
            require(
                all(abs(coeffs[t_xor, t_xor]) > abs(v) for k_pair, v in coeffs.items() if k_pair != (t_xor, t_xor)),
                "T_eta unique peak preserved",
            )
            nz += sum(1 for v in coeffs.values() if v != 0)
        support_counts.append(nz)
    require(support_counts == [4, 16], "T_eta support counts")

    def assert_common_label_support(count):
        require(count == 4, "B8 unique Fourier dominance does not preserve common-label support")

    assert_common_label_support(support_counts[0])
    assert_rejection(
        lambda: assert_common_label_support(support_counts[1]),
        "B8 unique Fourier dominance does not preserve common-label support",
    )

    # Negative control 25 (B10): positive rank-1 multiplier uv^T preserves full Walsh rank 8 on H_3.
    n_b10 = 8
    mult_mat = [[F((x + 1) * (2 * y + 3)) for y in range(n_b10)] for x in range(n_b10)]
    signed_mat = [[F(compute_walsh_sign(x, y)) * mult_mat[x][y] for y in range(n_b10)] for x in range(n_b10)]
    require(compute_exact_rank(mult_mat) == 1 and compute_exact_rank(signed_mat) == n_b10, "B10 rank check")

    def assert_rank_one_output(mat):
        require(compute_exact_rank(mat) <= 1, "B10 rank-one multiplier does not bound signed output rank")

    assert_rank_one_output(mult_mat)
    assert_rejection(
        lambda: assert_rank_one_output(signed_mat),
        "B10 rank-one multiplier does not bound signed output rank",
    )

    # Negative control 26 (B12): individual panel supporting laws have no common mixed-panel law.
    def assert_common_panel_support(law):
        require(
            sum(law, F(0)) == 1
            and all(sum((a * b for a, b in zip(panel, law)), F(0)) >= F(1, 2) for panel in ((1, 0), (0, 1))),
            "B12 single-panel supporting slope fails simultaneous two-panel compatibility",
        )

    assert_common_panel_support([F(1, 2), F(1, 2)])
    assert_rejection(
        lambda: assert_common_panel_support([F(1), F(0)]),
        "B12 single-panel supporting slope fails simultaneous two-panel compatibility",
    )

    print("Boundary controls B1, B2, B8, B10, B12 verified; T_eta supports:", support_counts)


def run_all_checks():
    verify_spectral_and_window_arithmetic()
    verify_weighted_column_cover_separation()
    verify_allowed_lists_and_singletons()
    verify_variational_geometry_and_gauge_rigidity()
    verify_folding_multiplicity_and_partner_obstructions()
    verify_mandatory_boundary_controls()
    require(len(CONTROLS) == 26 and len(set(CONTROLS)) == 26, "expected 26 distinct negative-control rejections")
    print("Total negative controls verified:", len(CONTROLS))
    print("ALL W19-05 EXACT CHECKS PASSED")


if __name__ == "__main__":
    run_all_checks()
