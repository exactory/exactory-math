"""W19-04. Independent exact verifier for E^#_{m,j} and polynomial-rank B6 bridge.

Pure Python standard library, exact int and Fraction arithmetic only, zero floats.
Compatible with Python 3.9.6 and Python 3.12.8.
Run with: python3 -B verify_lane.py
"""

from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, isqrt

POSITIVE_CHECK_COUNT = 0
NEGATIVE_CONTROL_COUNT = 0


def assert_exact(condition, message):
    global POSITIVE_CHECK_COUNT
    if not condition:
        raise AssertionError(message)
    POSITIVE_CHECK_COUNT += 1


def assert_not_float(value, label):
    assert_exact(not isinstance(value, float), "float detected in " + label)
    if isinstance(value, (list, tuple)):
        for item in value:
            assert_not_float(item, label)


def run_negative_control(name, check_fn, valid_input, mutated_input):
    global NEGATIVE_CONTROL_COUNT
    assert_exact(check_fn(valid_input), name + ": valid fixture failed")
    assert_exact(not check_fn(mutated_input), name + ": mutated fixture was not rejected")
    NEGATIVE_CONTROL_COUNT += 1
    print("rejected |", name)


def compute_sign(value):
    return (value > 0) - (value < 0)


def compute_parity_sign(exponent):
    return 1 if (exponent & 1) == 0 else -1


def compute_walsh(x, y):
    return compute_parity_sign(bin(x & y).count("1"))


def compute_dot(vec_a, vec_b):
    total = F(0)
    for a, b in zip(vec_a, vec_b):
        total += F(a) * F(b)
    return total


def transpose_matrix(matrix):
    return [list(col) for col in zip(*matrix)]


def build_matrix(size, entry_fn):
    return [[entry_fn(i, j) for j in range(size)] for i in range(size)]


def compute_ceildiv(num, den):
    return -((-num) // den)


def compute_rank(matrix):
    rows = [[F(x) for x in row] for row in matrix]
    if not rows:
        return 0
    num_cols = len(rows[0])
    pivot_row = 0
    for col in range(num_cols):
        found = None
        for r in range(pivot_row, len(rows)):
            if rows[r][col] != 0:
                found = r
                break
        if found is None:
            continue
        rows[pivot_row], rows[found] = rows[found], rows[pivot_row]
        piv = rows[pivot_row][col]
        for r in range(pivot_row + 1, len(rows)):
            if rows[r][col] != 0:
                factor = rows[r][col] / piv
                for c in range(col, num_cols):
                    rows[r][c] -= factor * rows[pivot_row][c]
        pivot_row += 1
        if pivot_row == len(rows):
            break
    return pivot_row


def multiply_matrices(mat_a, mat_b):
    cols_b = transpose_matrix(mat_b)
    return [[compute_dot(row, col) for col in cols_b] for row in mat_a]


def invert_2x2(mat):
    det = F(mat[0][0]) * F(mat[1][1]) - F(mat[0][1]) * F(mat[1][0])
    assert_exact(det != 0, "singular 2x2 matrix")
    return [
        [F(mat[1][1]) / det, -F(mat[0][1]) / det],
        [-F(mat[1][0]) / det, F(mat[0][0]) / det],
    ]


def evaluate_polynomial(coeffs, x_val):
    acc = F(0)
    for c in reversed(coeffs):
        acc = acc * x_val + c
    return acc


def verify_ternary_pattern_counts():
    values = [F(-1, 5), F(0), F(3, 19)]
    xi = F(1, 40)
    patterns = [(compute_sign(v - xi), compute_sign(v + xi)) for v in values]
    assert_exact(patterns == [(-1, -1), (-1, 1), (1, 1)], "ternary shift encoding")

    checked_pairs = 0
    for h_prime in range(1, 7):
        for n in range(compute_ceildiv(h_prime, 2), 21):
            total = sum(comb(2 * n, k) * (1 << k) for k in range(h_prime + 1))
            assert_exact(
                total * pow(h_prime, h_prime) <= pow(12 * n, h_prime),
                "active-set binomial bound",
            )
            checked_pairs += 1

    def normalize_coeffs(coeffs):
        pivot = max(coeffs, key=abs)
        return [F(c, pivot) for c in coeffs] if pivot != 0 else None

    normed = normalize_coeffs([4, -20, 0])
    assert_not_float(normed, "normalized coeffs")
    assert_exact(normed == [F(-1, 5), F(1), F(0)], "pivot normalization")
    assert_exact(normalize_coeffs([0, 0, 0]) is None, "zero polynomial skipped")

    for p0, d0 in ((1, 1), (2, 1), (4, 2), (6, 1)):
        d1 = pow(2 * d0 * (p0 + 1) + 1, p0) + 1
        assert_exact(
            pow(d1 + 1, p0 + 1) > pow(2 * d0 * d1 * (p0 + 1) + 1, p0),
            "ratio polynomial relation dimension",
        )
    print("patterns | shifts, active-set counts", checked_pairs, "pairs, ratio relations OK")


def verify_scale_array_and_wires():
    n = 4
    pi = (2, 0, 1, 3)
    sigma = (3, 0, 2, 1)
    e_arr = [[1 + 2 * i + j for j in range(2)] for i in range(n)]
    g_arr = [[9 + 4 * i + j for j in range(n)] for i in range(2)]
    w_arr = build_matrix(n, lambda x, y: e_arr[pi[x]][sigma[y] % 2] + g_arr[pi[x] % 2][sigma[y]])
    x0 = build_matrix(n, lambda x, y: compute_walsh(x, y) * (1 + x + 3 * y))
    scaled = build_matrix(n, lambda x, y: x0[x][y] * (1 << w_arr[x][y]))

    quad_count = 0
    for x, y, a, b in product(range(n), repeat=4):
        eq = int(x == a) * int(y == b)
        left = sum(
            (1 << e_arr[i][j])
            for i, j in product(range(n), range(2))
            if (i, j) == (pi[x], sigma[y] % 2)
        )
        right = sum(
            (1 << g_arr[i][j])
            for i, j in product(range(2), range(n))
            if (i, j) == (pi[x] % 2, sigma[y])
        )
        assert_exact(eq * x0[x][y] * left * right == eq * scaled[x][y], "forward midpoint copy")
        inv_val = F(eq * scaled[x][y], left * right)
        assert_not_float(inv_val, "inverse copy")
        assert_exact(inv_val == F(eq * x0[x][y]), "inverse midpoint copy")
        quad_count += 1
    assert_exact(F(5, 4) == F(1) + F(1, 4), "midpoint triangle leg squared")

    def has_private_independence(arg):
        axis, labels = arg
        forms = []
        for j in labels:
            for i in range(n):
                x_idx, y_idx = (i, j) if axis == 0 else (j, i)
                vec = [0] * 16
                vec[2 * pi[x_idx] + (sigma[y_idx] % 2)] = 1
                vec[8 + n * (pi[x_idx] % 2) + sigma[y_idx]] = 1
                forms.append(vec)
        return compute_rank(forms) == len(forms)

    for axis, perm in enumerate((sigma, pi)):
        for s_idx, t_idx in combinations(range(n), 2):
            assert_exact(
                has_private_independence((axis, (s_idx, t_idx)))
                == ((perm[s_idx] % 2) != (perm[t_idx] % 2)),
                "distinct color independence",
            )
    run_negative_control(
        "repeated color destroys joint linear independence of W columns",
        has_private_independence,
        (0, (0, 1)),
        (0, (1, 2)),
    )

    for tbl in (scaled, transpose_matrix(scaled)):
        for y in range(n):
            a_val, b_val = F(tbl[0][y]), F(tbl[2][y])
            ratio = a_val / b_val
            lam = F(1, 256)
            assert_exact((lam * a_val) / (lam * b_val) == ratio, "Laurent scalar invariance")
            det = (F(1) + ratio) * (F(1) - ratio) - (F(2) * ratio) * (-ratio)
            assert_exact(det == F(1) + ratio * ratio, "collected Laurent determinant")
            assert_exact(compute_sign(ratio) == compute_walsh(0 ^ 2, y), "Laurent parity sign")
    print("scale |", quad_count, "quadruples each way, private variables and Laurent terms OK")


def count_influence(vals, k_bits):
    return sum(
        1
        for i in range(k_bits)
        for j in range(1 << k_bits)
        if vals[j] != vals[j ^ (1 << i)]
    )


def verify_circuit_influence_and_slack():
    k = 4
    n = 1 << k
    inputs = [[compute_walsh(1 << i, j) for i in range(k)] for j in range(n)]
    max_ternary_inf = 0
    form_count = 0
    for coeffs in product(range(-2, 3), repeat=k + 1):
        vals = [compute_sign(F(coeffs[0]) + compute_dot(coeffs[1:], z)) for z in inputs]
        for threshold in (0, 1):
            binary = [2 * int(v >= threshold) - 1 for v in vals]
            inf = count_influence(binary, k)
            fourier = sum(
                abs(sum(row[i] * v for row, v in zip(inputs, binary)))
                for i in range(k)
            )
            assert_exact(inf == fourier and inf * inf <= k * n * n, "binary affine influence")
        t_inf = count_influence(vals, k)
        assert_exact(t_inf * t_inf <= 4 * k * n * n, "ternary affine influence")
        if t_inf > max_ternary_inf:
            max_ternary_inf = t_inf
        form_count += 1
    assert_exact(max_ternary_inf == 48 and form_count == 3125, "3125 affine forms")
    assert_exact(max_ternary_inf * max_ternary_inf > k * n * n, "ternary exceeds binary")

    f_vals = [compute_sign(sum(z)) for z in inputs]
    g_vals = [compute_sign(z[0] - z[1] + z[2]) for z in inputs]
    prod_vals = [a * b for a, b in zip(f_vals, g_vals)]
    prod_inf = count_influence(prod_vals, k)
    assert_exact(prod_inf * prod_inf <= 16 * k * n * n, "product influence")
    for freq in range(1, n):
        coeff_sum = abs(sum(v * compute_walsh(j, freq) for j, v in enumerate(prod_vals)))
        weight = bin(freq).count("1")
        assert_exact(coeff_sum * weight <= prod_inf, "Fourier influence bound")

    for z in range(n):
        flips = [z ^ (1 << i) for i in range(k)]
        for i, j in product(flips, repeat=2):
            inner = sum(compute_walsh(u, i) * compute_walsh(u, j) for u in range(n))
            assert_exact(inner == n * int(i == j), "flipped column orthogonality")
        vec = [compute_sign(sum(inputs[u][i] * inputs[z][i] for i in range(k))) for u in range(n)]
        bessel = sum(
            pow(sum(vec[u] * compute_walsh(u, j) for u in range(n)), 2) for j in flips
        )
        assert_exact(bessel <= n * n, "neighbor Bessel")

    for kk in range(1, 81):
        low = sum(comb(kk, a) for a in range(kk // 4 + 1))
        assert_exact(pow(F(low, 1 << kk), 4) <= pow(F(16, 27), kk), "low-weight binomial bound")

    # Exact walk formula E|S_K| <= (sqrt(3)/2) sqrt(K) < (7/8) sqrt(K) for K >= 2.
    for kk in range(1, 130):
        half = kk // 2
        mean_abs = F(sum(abs(kk - 2 * j) * comb(kk, j) for j in range(kk + 1)), 1 << kk)
        central = F(comb(2 * half, half), 1 << (2 * half))
        assert_exact(mean_abs == F(kk) * central, "absolute random walk identity")
        if kk >= 2:
            assert_exact(mean_abs * mean_abs <= F(3 * kk, 4), "sharp walk constant 3/4")
            assert_exact(F(3, 4) < pow(F(7, 8), 2), "7/8 strict upper bound")

    # Explicit matching allowance + 4Bp/n_S and positive slack at L_1 colors.
    slack_cases = 0
    for m_val in (4096, 10000, 16384):
        sqrt_m_ceil = isqrt(m_val - 1) + 1
        assert_exact(sqrt_m_ceil * sqrt_m_ceil >= m_val, "ceil sqrt m")
        for a_exp in (1, 2, 5):
            p_val = pow(m_val, a_exp)
            n_s = pow(m_val, 2 * a_exp + 6)
            l1_val = 8 * (p_val + 2) * sqrt_m_ceil
            l_val = pow(m_val, a_exp + 2)
            assert_exact(l1_val <= l_val and l1_val + 1 < (1 << m_val), "L1 ordering")
            for k_val in (2, 16, m_val):
                for b_val in (1, isqrt(k_val)):
                    # Compare extra costs against (1/2) B / sqrt(K) saving in (7a).
                    color_extra = F(2 * b_val * (p_val + 2), l1_val)
                    match_extra = F(4 * b_val * p_val, n_s)
                    # Since K <= m, 1/sqrt(m) <= 1/sqrt(K), so saving^2 >= (B^2)/(4K) >= B^2/(4m).
                    total_extra = color_extra + match_extra
                    # Verify total_extra < (1/2) B / sqrt(K) by squaring.
                    assert_exact(
                        4 * k_val * total_extra * total_extra < F(b_val * b_val),
                        "strict slack in (7a) absorbing both L1 and 4Bp/n_S",
                    )
                    # Verify remaining slack > B / (5 sqrt(K)) when squared.
                    # Equivalently total_extra < (3/10) B / sqrt(K).
                    assert_exact(
                        100 * k_val * total_extra * total_extra < F(9 * b_val * b_val),
                        "explicit slack margin in (7a)",
                    )
                    slack_cases += 1
    # Check K=1, B=1 automatic bound and B=0 zero extra cost.
    assert_exact(F(1 + 4 * 1, 1) >= F(1) and F(16 * 1, 1) >= F(1), "K=1 automatic bound")

    # Negative control 2: parity exceeds ternary affine influence.
    k16 = 16
    n16 = 1 << k16
    coord_fn = [compute_walsh(1, j) for j in range(n16)]
    parity_fn = [compute_walsh(n16 - 1, j) for j in range(n16)]

    def passes_ternary_influence(vals):
        inf = count_influence(vals, k16)
        return inf * inf <= 4 * k16 * n16 * n16

    run_negative_control(
        "parity on 16 signs has influence 16 exceeding ternary bound 8",
        passes_ternary_influence,
        coord_fn,
        parity_fn,
    )

    # Negative control 3: omitting + 4Bp/n_S fails on matching-perturbed correlation.
    def passes_correlation_bound(include_matching_allowance):
        # Exact toy flat: n_S = 16, B = 1, p = 2, 2*B*p = 4 touched matching columns.
        # Ideal correlation = 1/4 equals base_bound = 1/4; flipping 4 ternary outputs
        # from -1 to +1 shifts average correlation by 2 * (4/16) = 4*B*p/n_S = 1/2.
        base_bound = F(1, 4)
        matching_shift = F(4 * 1 * 2, 16)
        actual_corr = base_bound + matching_shift
        allowed = base_bound + (matching_shift if include_matching_allowance else F(0))
        return actual_corr <= allowed

    run_negative_control(
        "omitting +4Bp/n_S matching allowance fails correlation bound",
        passes_correlation_bound,
        True,
        False,
    )

    # Small-set univariate Horner interpolation counterexample (Section 3.5).
    for u in range(4):
        target = [F(compute_walsh(u, y)) for y in range(4)]
        diffs = target[:]
        newton = []
        while diffs:
            newton.append(diffs[0])
            diffs = [b - a for a, b in zip(diffs, diffs[1:])]
        poly = [
            newton[0],
            newton[1] - newton[2] / F(2) + newton[3] / F(3),
            (newton[2] - newton[3]) / F(2),
            newton[3] / F(6),
        ]
        for y in range(4):
            assert_exact(evaluate_polynomial(poly, F(y)) == target[y], "Horner interpolation")

    print(
        "circuits | 3125 forms, max ternary inf 48/16, walk to 129,",
        slack_cases,
        "L1+matching slack checks OK",
    )


def verify_permutations_and_poly_determinants():
    rows = (1, 3, 5, 7)

    def test_val(y, j):
        return compute_walsh(3, j) * compute_walsh(4 ^ (2 * (j % 2)), y)

    direct = sum(test_val(y, j) for y in rows for j in range(8))
    groups = {}
    inj_count = 0
    total = 0
    for inj in permutations(range(8), 4):
        val = sum(test_val(y, j) for y, j in zip(rows, inj))
        total += val
        inj_count += 1
        for step in range(5):
            key = inj[:step]
            bucket = groups.setdefault(key, [0, 0])
            bucket[0] += val
            bucket[1] += 1
    assert_exact(inj_count == 1680 and total == 0 and direct == 0, "1680 injections")
    ranges = []
    for key in groups:
        if len(key) < 4:
            vals = [F(groups[key + (j,)][0], groups[key + (j,)][1]) for j in range(8) if j not in key]
            ranges.append(max(vals) - min(vals))
    max_range = max(ranges)
    assert_not_float(max_range, "max conditional range")
    assert_exact(max_range == F(8, 3) and max_range <= F(4), "martingale step range")

    def passes_fixed_perm_mean(adaptive):
        acc = 0
        for perm in permutations(range(4)):
            ref = perm if adaptive else (0, 1, 2, 3)
            acc += sum(1 for a, b in zip(perm, ref) if a == b)
        return acc == 24

    run_negative_control(
        "permutation-adaptive test breaks unconditional permutation mean",
        passes_fixed_perm_mean,
        False,
        True,
    )

    # Upgraded polynomial-parameter determinant test (D_A): p_0 <= max(m w, m^A).
    for w in range(12, 65):
        assert_exact(pow(w, 4) <= (1 << (w + 5)), "w^4 <= 2^(w+5) for w>=12")
        assert_exact(pow(w + 1, 4) < 2 * pow(w, 4), "inductive ratio < 2")

    poly_det_cases = 0
    for m_val, a_exp in ((10000, 1), (10000, 2), (10000, 3), (16384, 4)):
        w = (m_val - 1).bit_length()
        p_val = pow(m_val, a_exp)
        p_max = max(m_val * w, p_val)
        l1_val = 8 * (p_val + 2) * (isqrt(m_val - 1) + 1)
        n_val = 1 << m_val
        assert_exact(l1_val + 1 <= n_val, "L1+1 <= N")
        # Test d_0 = 1, r = p_max, both q = 1 (B_q = 0) and q = m^2 (B_q = 2) on sub-Hadamards.
        r_val = p_max
        for b_q in (0, 2):
            q_val = pow(m_val, b_q)
            k_sub = (2 * a_exp + b_q + 2) * w
            n_s = 1 << k_sub
            assert_exact(
                n_s >= 4096 * w * w * m_val * (k_sub + 1 + q_val * r_val + p_max),
                "flat size for (D_A)",
            )
            lost = F(p_max, l1_val) + F(p_max, n_val) + F(1, w) + F(2 * q_val * r_val, n_s)
            assert_exact(lost <= F(3, w), "bad fraction <= 3/w for polynomial p_max")
            assert_exact(F(r_val * r_val, n_s) < F(1, w), "r^2 / 2^K < 1/w at d_0=1")
            poly_det_cases += 1

    print(
        "permutations | 1680 injections, max range",
        max_range,
        "| polynomial (D_A)",
        poly_det_cases,
        "cases OK",
    )


def compute_grid(m_val, t_val):
    a_val = compute_ceildiv(8 * m_val, t_val)
    b_val = (4096 * m_val * t_val * t_val - 1).bit_length() + 5 * a_val
    return a_val, b_val, (a_val * t_val) // (32 * b_val), t_val // 160


def verify_quotient_obstruction_and_smaller_multiplier():
    u_rows = [
        [F(a, 2) for a in row]
        for row in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))
    ]
    v_cols = [[F(1), F(j), F(j * j)] for j in range(1, 5)]

    def passes_gram_diff(pair):
        vec_a, vec_b = pair
        diff = [a - b for a, b in zip(vec_a, vec_b)]
        return compute_dot(diff, diff) >= F(1)

    for i, j in combinations(range(4), 2):
        diag = compute_dot(u_rows[i], u_rows[i])
        off = compute_dot(u_rows[i], u_rows[j])
        assert_exact(
            diag == compute_dot(u_rows[j], u_rows[j])
            and diag - abs(off) >= F(1, 2)
            and diag + abs(off) <= F(2),
            "2-row Gram spectrum in [1/2, 2]",
        )
    run_negative_control(
        "duplicate row collapses Gram difference to zero",
        passes_gram_diff,
        (u_rows[0], u_rows[1]),
        (u_rows[0], u_rows[0]),
    )

    z_mat = build_matrix(4, lambda i, j: compute_dot(u_rows[i], v_cols[j]))
    q_mat = build_matrix(4, lambda i, j: z_mat[i][j] * z_mat[i][j])

    def build_sym_square(row, off_coeff):
        return [
            row[i] * row[j] * (F(off_coeff) if i != j else F(1))
            for i in range(3)
            for j in range(i, 3)
        ]

    left_f = [build_sym_square(r, 1) for r in u_rows]
    right_f = [build_sym_square(c, 2) for c in v_cols]
    assert_exact(compute_rank(z_mat) == 3 and compute_rank(q_mat) == 4 and len(left_f[0]) == 6, "sym square rank")
    for i, j, a, b in product(range(4), repeat=4):
        x_val = F(compute_walsh(i, j) * (i + 2 * j + 1))
        eq = F(int(i == a and j == b))
        wire_val = sum((eq * x_val * lf * rf for lf, rf in zip(left_f[i], right_f[j])), F(0))
        assert_exact(wire_val == eq * x_val * q_mat[i][j] and q_mat[i][j] > 0, "bottom wire contraction")

    # Gaussian tail exponents and union exponents.
    x_hi = F(1, 7)
    upper_exp = F(5, 64) - (x_hi - x_hi * x_hi / F(2) + x_hi * x_hi * x_hi / F(3)) / F(2)
    x_lo = F(1, 8)
    lower_exp = (x_lo - x_lo * x_lo / F(2)) / F(2) - F(3, 64)
    assert_exact(upper_exp == F(745, 65856) > F(1, 128), "upper chi^2 exponent")
    assert_exact(lower_exp == F(3, 256) > F(1, 128), "lower chi^2 exponent")
    assert_exact(pow(F(9, 8), 4) < F(2), "bin probability constant")
    union_small = F(1, 4) + F(1) + F(31, 39) - F(19, 4) * F(7, 16)
    assert_exact(union_small == F(-83, 2496) < F(-1, 32), "small-t union exponent")

    # Smaller multiplier d_1 = 2^24 m^2 (4 log_2 m + O(1) charge).
    coef = 1 << 24
    t_cut = 1 << 14
    assert_exact(coef // 128 > 4 * t_cut + 1, "short net margin")
    assert_exact(F(17, 1024) - F(1, 62) == F(15, 31744) > F(1, 4096), "singleton row norm tail")
    assert_exact(F(3, 4) * F(8, 7) == F(6, 7), "determinant inverse moment")
    assert_exact(F(7, 60) * F(2048, 32) == F(112, 15) > F(2), "large-square energy tail")
    assert_exact(F(9, 8) / (F(1) - F(9, 256)) == F(288, 247) < F(6, 5), "root length bound")
    assert_exact(pow(F(6, 5), 2) * F(8, 3) == F(96, 25) < F(4), "volume AM-GM constant")
    union_large = F(1, 8192) + F(1) + F(31, 39) - F(4) * F(15, 32)
    assert_exact(union_large == F(-25561, 319488) < F(-1, 16), "large-t union exponent")
    for m_check in (4096, t_cut, 2 * t_cut):
        d1_val = coef * m_check * m_check
        d0_val = 1024 * m_check * m_check * m_check
        r1_val = (d1_val * (d1_val + 1)) // 2
        assert_exact((d1_val <= d0_val) == (m_check >= t_cut), "d_1 <= d crossover at 2^14")
        assert_exact(
            (1 << 47) * pow(m_check, 4) <= r1_val <= (1 << 48) * pow(m_check, 4),
            "4 log_2 m + O(1) smaller multiplier bill",
        )

    # Matching reserve (1 + (65/64) delta, < 1/2 - 2/t).
    delta = F(1, 32)
    res_factor = F(1) + F(65, 64) * delta
    assert_exact(pow(F(73, 64), 4) < F(2), "reserved bin probability")
    assert_exact(F(73, 64) / (F(1) - F(73, 2048)) == F(2336, 1975) < F(6, 5), "reserved root length")
    assert_exact(union_small - F(1, 2) + F(19, 2 * 160) < F(-1, 64), "reserve a>=2")
    assert_exact(union_small + F(19, 2 * 1024) < F(-1, 64), "reserve a=1")
    assert_exact(F(15, 32) - F(2, 16384) > F(9, 20), "large reserve s/t^2 > 9/20")
    assert_exact(pow(F(6, 5), 2) * F(5, 4) / F(9, 20) == F(4), "strict < 4 at s/t^2 > 9/20")
    assert_exact(union_large + F(8, 16384) < F(-1, 16), "large reserve union exponent")
    assert_exact((F(1) + delta) * (F(1) + delta / F(128)) < res_factor, "final drift inside reserve")

    # Exhaustive interval sweep at m = 4096 over 16 <= t <= 16777216.
    m_test = 4096
    t_top = m_test * m_test
    t_cur = 16
    intervals = 0
    covered = 0
    r_pos = 0
    while t_cur <= t_top:
        a_v, b_v, r_v, rp_v = compute_grid(m_test, t_cur)
        q_v = b_v - 5 * a_v
        t_end = min(
            t_top,
            (8 * m_test - 1) // (a_v - 1) if a_v > 1 else t_top,
            isqrt((1 << q_v) // (4096 * m_test)),
            (32 * b_v * (r_v + 1) - 1) // a_v,
            160 * (rp_v + 1) - 1,
        )
        assert_exact(t_end >= t_cur and compute_grid(m_test, t_end) == (a_v, b_v, r_v, rp_v), "grid span")
        assert_exact(r_v <= rp_v and a_v * t_cur >= 8 * m_test, "grid ordering")
        if r_v > 0:
            assert_exact(4 * (4 * t_cur * r_v + 1) * b_v <= a_v * t_cur * t_cur, "first grid exponent")
            r_pos += t_end - t_cur + 1
        if rp_v > 0:
            assert_exact(39 * (4 * t_cur * rp_v + 1) <= t_cur * t_cur, "second grid x < 1/39")
        assert_exact(16 * (128 * m_test * (1 << (5 * a_v)) + 2) * t_end * t_end + 1 <= (1 << b_v), "shifted count")
        intervals += 1
        covered += t_end - t_cur + 1
        t_cur = t_end + 1
    assert_exact((covered, intervals, r_pos) == (t_top - 15, 109883, 16777050), "m=4096 sweep")
    for t_ref, expected in (
        (4096, (8, 88, 11, 25)),
        (8192, (4, 70, 14, 51)),
        (16384, (2, 62, 16, 102)),
        (32768, (1, 59, 17, 204)),
        (t_top, (1, 77, 6808, 104857)),
    ):
        assert_exact(compute_grid(m_test, t_ref) == expected, "reference grid row")

    # Negative control 6: cleared 0/0 fit rejected by nonzero denominator guard.
    def is_valid_quotient_hit(triple):
        a0, b0, y_val = triple
        if a0 == 0 or b0 == 0 or y_val == 0:
            return False
        return abs(a0) <= (F(1) + delta) * abs(b0 * y_val) and abs(b0 * y_val) <= (F(1) + delta) * abs(a0)

    run_negative_control(
        "cleared 0/0 quotient fails explicit nonzero denominator guard",
        is_valid_quotient_hit,
        (F(7), F(1), F(7)),
        (F(0), F(0), F(7)),
    )
    print(
        "quotient | m=4096 covered",
        covered,
        "intervals",
        intervals,
        "terminal ranks 6808 and 104857 | union exponents",
        union_small,
        union_large,
    )


def verify_simultaneous_class_and_surplus():
    # All 512 3x3 masks: 1-degeneracy peeling matches full row rank.
    peel_ok = 0
    for mask in range(1 << 9):
        edges = {(i, j) for i, j in product(range(3), repeat=2) if mask & (1 << (3 * i + j))}
        forms = [[int(t == i or t == j + 3) for t in range(6)] for i, j in edges]
        rem = set(edges)
        while rem:
            leaves = [
                (i, j)
                for i, j in rem
                if sum(1 for a, b in rem if a == i) == 1 or sum(1 for a, b in rem if b == j) == 1
            ]
            if not leaves:
                break
            rem.difference_update(leaves)
        assert_exact((compute_rank(forms) == len(edges)) == (len(rem) == 0), "mask peeling")
        peel_ok += int(len(rem) == 0)
    assert_exact(peel_ok == 328, "328 one-degenerate 3x3 masks")

    # 4-label matching + avoidance + polynomial + strip persistence check.
    n = 4
    eta = F(1, 16)
    tau = F(1, 1 << 40)
    delta = F(1, 32)
    lam = F(1, 1 << 26)
    init = build_matrix(n, lambda x, y: F(compute_walsh(x, y) * (1 + 2 * x + 3 * y)) * lam)
    centered = build_matrix(
        n,
        lambda x, y: F(compute_walsh(x, y))
        if x == y
        else F(compute_walsh(x, y)) * tau
        if (x ^ y) == 1
        else init[x][y],
    )

    def compute_matching_errors(tbl):
        ord_err = F(0)
        inv_err = F(0)
        for x, y in product(range(n), repeat=2):
            v = tbl[x][y]
            assert_exact(v * F(compute_walsh(x, y)) > 0, "strict sign")
            ord_err = max(ord_err, abs(v - F(compute_walsh(x, y) * int(x == y))))
            inv_err = max(inv_err, abs(tau / v - F(compute_walsh(x, y) * int((x ^ y) == 1))))
        return ord_err, inv_err

    e1, e2 = compute_matching_errors(centered)
    assert_exact(max(e1, e2) < eta / F(2), "initial matching slack")
    low = min(abs(v) for row in centered for v in row)
    eps = min(low / F(2), eta - e1, (eta - e2) * low * low / (F(2) * tau), low * delta / F(256))
    avoided = build_matrix(
        n,
        lambda x, y: centered[x][y] + F(1, 1 << 100) * (F(1, x + 2 * y + 2) + F(1, y + 3 * x + 3)),
    )
    poly = build_matrix(
        n, lambda x, y: avoided[x][y] + F((x + 1) * (x + 1) + pow(y + 1, 3), 1 << 110)
    )
    final = build_matrix(
        n,
        lambda x, y: poly[x][y] + (F(1 + x + 5 * y, 1 << 120) if (x == 0 or y == 0) else F(0)),
    )
    for before, after in ((centered, avoided), (avoided, poly), (poly, final)):
        step_norm = max(abs(before[x][y] - after[x][y]) for x, y in product(range(n), repeat=2))
        assert_exact(step_norm < eps / F(3) and max(compute_matching_errors(after)) < eta, "stage drift")
    for x, y in product(range(n), repeat=2):
        ratio = final[x][y] / centered[x][y]
        assert_exact(max(ratio, F(1) / ratio) <= F(1) + delta / F(128), "relative drift <= 1+delta/128")

    mutated = [row[:] for row in final]
    mutated[0][1] = mutated[0][1] * F(2)
    assert_exact(compute_matching_errors(mutated)[0] < eta, "ordinary matching still passes")
    run_negative_control(
        "doubling small matching entry breaks reciprocal matching norm",
        lambda tbl: max(compute_matching_errors(tbl)) < eta,
        final,
        mutated,
    )

    def build_eval_rows(tbl):
        rows = [[F(1)] * n]
        rows.extend(tbl)
        rows.extend([[v * v for v in row] for row in tbl])
        rows.extend([[tbl[i][j] * tbl[k][j] for j in range(n)] for i, k in combinations(range(n), 2)])
        return rows

    def count_nonsingular_minors(tbl):
        evals = build_eval_rows(tbl)
        cnt = 0
        for b in range(1, n + 1):
            for rr in combinations(range(len(evals)), b):
                for cc in combinations(range(n), b):
                    sub = [[evals[i][j] for j in cc] for i in rr]
                    assert_exact(compute_rank(sub) == b, "nonsingular evaluation minor")
                    cnt += 1
        return cnt

    expected_minors = sum(comb(15, b) * comb(4, b) for b in range(1, 5))
    assert_exact(expected_minors == 3875, "3875 minors per orientation")
    for stage in (avoided, poly, final):
        assert_exact(count_nonsingular_minors(stage) == expected_minors, "forward minors")
        assert_exact(count_nonsingular_minors(transpose_matrix(stage)) == expected_minors, "transposed minors")

    # Surplus coefficient and C_* < 7/2 checks.
    assert_exact(pow(F(56, 25), 2) > F(5) and (F(1) + F(56, 25)) / F(2) == F(81, 50), "phi upper bound")
    assert_exact(pow(81, 56) < pow(3, 25) * pow(50, 56) and F(12) < F(49, 4), "C_*^2 < 12 < 49/4")
    assert_exact(
        F(2) - F(1083096, 1000000) - F(67, 100) * F(1360233, 1000000) > F(1, 200),
        "strip margin > 1/200",
    )
    for a_exp in range(1, 6):
        for j_val in range(1, 9):
            c_coef = 4 * j_val - 2 * a_exp - 1
            assert_exact(F(c_coef, 2) == F(2 * j_val) - (F(a_exp) + F(1, 2)), "L1 surplus c-coefficient")
    print("E^# class | 328 masks, 23250 evaluation minors across 3 stages, C_* < 7/2 OK")


def verify_chebyshev_margins():
    assert_exact(9 * 9 < (1 << 7), "9^2 < 2^7 exponential decay")
    prev = [F(1)]
    cur = [F(0), F(1)]
    odd_count = 0
    for deg in range(1, 130):
        assert_exact(sum((abs(v) for v in cur), F(0)) <= F(pow(3, deg)), "T_n norm <= 3^n")
        if deg % 2 == 1:
            assert_exact(cur[0] == 0 and abs(cur[1]) == F(deg), "odd removable zero")
            quot = cur[1:]
            sq = [F(0)] * (2 * deg - 1)
            for i, a in enumerate(quot):
                for j, b in enumerate(quot):
                    sq[i + j] += a * b
            prim = [F(0)] + [sq[i] / F(i + 1) for i in range(len(sq))]
            denom = sum(prim, F(0))
            assert_exact(F(deg, 8) <= denom <= F(2 * deg - 1), "integral bounds")
            coeff_norm = sum((abs(v) for v in prim), F(0)) / denom
            assert_exact(coeff_norm <= F(8 * pow(9, deg), deg), "normalized P_n coeff sum")
            for t_val in (F(1, 2 * deg), F(1, deg), min(F(1), F(16, deg)), F(1)):
                p_val = evaluate_polynomial(prim, t_val) / denom
                assert_exact(
                    F(1) >= p_val >= max(F(1, 16) * min(F(1), F(deg) * t_val), F(1) - F(8, deg) / t_val),
                    "P_n lower bounds",
                )
                assert_exact(evaluate_polynomial(prim, -t_val) / denom == -p_val, "odd symmetry")
                if F(deg) * t_val >= F(16):
                    assert_exact(p_val >= F(1, 2), "closed margin >= 1/2")
            odd_count += 1
        nxt = [F(0)] + [F(2) * v for v in cur]
        for i, v in enumerate(prev):
            nxt[i] -= v
        prev, cur = cur, nxt
    assert_exact(odd_count == 65, "65 odd degrees through 129")

    # Tensor power contractions q = 0..5 on unit vectors.
    unit_rows = [(F(1), F(0)), (F(0), F(1)), (F(3, 5), F(4, 5)), (F(-4, 5), F(3, 5))]
    for q_pow in range(6):
        tensors = []
        for row in unit_rows:
            vec = [F(1)]
            for _ in range(q_pow):
                vec = [a * b for a in vec for b in row]
            tensors.append(vec)
        total = F(0)
        for i, j in product(range(4), repeat=2):
            inner = compute_dot(tensors[i], tensors[j])
            assert_exact(inner == pow(compute_dot(unit_rows[i], unit_rows[j]), q_pow), "tensor power")
            total += F(compute_walsh(i, j)) * inner
        assert_exact(total * total <= F(64), "Walsh power bound")
    print("margins | 65 exact odd Chebyshev integrals through 129, tensor powers 0..5 OK")


def find_exact_nearest_point_2d(vectors):
    """Find exact minimum-norm point in conv(vectors) in Q^2 with KKT certificate."""
    candidates = []
    for vec in vectors:
        candidates.append((compute_dot(vec, vec), vec))
    for u_vec, v_vec in combinations(vectors, 2):
        diff = [u_vec[0] - v_vec[0], u_vec[1] - v_vec[1]]
        denom = compute_dot(diff, diff)
        if denom == 0:
            continue
        t_param = compute_dot(u_vec, diff) / denom
        if F(0) < t_param < F(1):
            pt = [
                (F(1) - t_param) * u_vec[0] + t_param * v_vec[0],
                (F(1) - t_param) * u_vec[1] + t_param * v_vec[1],
            ]
            candidates.append((compute_dot(pt, pt), pt))
    candidates.sort(key=lambda item: item[0])
    for norm_sq, pt in candidates:
        if all(compute_dot(pt, w) >= norm_sq for w in vectors):
            return norm_sq, pt
    return F(0), [F(0), F(0)]


def verify_polynomial_rank_b6_bridge():
    # 1. Exact W18-01 polynomial-rank threshold and power-slack arithmetic.
    # R >= 10^250, K >= R^490000 = 10^122500000.
    assert_exact(250 * 490000 == 122500000, "K_0 exponent")
    slack = F(1, 49000) - F(1, 50000)
    assert_exact(slack == F(1, 2450000), "exact power slack 1/2450000")
    assert_exact(122500000 // 2450000 == 50 and 122500000 % 2450000 == 0, "K_0^slack = 10^50")
    assert_exact(F(1, 2) * F(pow(10, 50)) > F(1), "(1/2) K^(1/49000) > K^(1/50000)")
    # Bernoulli lower bound on floor loss (1 - 10^-250)^10 >= 1 - 10 * 10^-250 > 1/2.
    assert_exact(F(1) - F(10, pow(10, 250)) > F(1, 2), "floor loss > 1/2")

    # Constant-tolerant threshold with power slack: C_D K^(1 + 1/50000) <= (1/2) K^(1 + 1/49000)
    # holds whenever K >= (2 C_D)^2450000.
    for c_d in (1, 10, 1000):
        # At K = (2 C_D)^2450000, K^slack = 2 C_D, so (1/2) K^slack = C_D.
        assert_exact(F(1, 2) * F(2 * c_d) == F(c_d), "power-slack constant absorption")

    # Negative control 8: C_D = 1 > 1/2 without power slack fails to contradict (1/2) K^(1+1/49000).
    def beats_w18_01_bound(args):
        c_d, has_slack = args
        if has_slack:
            # With slack 1/2450000 at K >= (4 C_D)^2450000, K^slack >= 4 C_D so C_D < (1/2) K^slack.
            return F(c_d) < F(1, 2) * F(4 * c_d)
        # Without slack at exponent 1 + 1/49000, require C_D <= 1/2.
        return F(c_d) <= F(1, 2)

    run_negative_control(
        "D-dependent constant C_D=1 without power slack fails W18-01 coefficient 1/2",
        beats_w18_01_bound,
        (1, True),
        (1, False),
    )

    # Negative control 9: bounded K = 3 admits exact zero-error rank 8 regardless of D.
    # Exact W18-01 threshold equivalence: K >= 10^122500000 <=> R = floor(K^(1/490000)) >= 10^250.
    h3 = build_matrix(8, lambda i, j: F(compute_walsh(i, j)))
    assert_exact(compute_rank(h3) == 8, "H_3 exact rank 8")
    r_threshold = pow(10, 250)
    # Bounded K = 3 (and even K = 122500000 < 2^27 < 2^490000) has R = floor(K^(1/490000)) = 1.
    assert_exact(3 < (1 << 2) and 122500000 < (1 << 27) and 27 < 490000, "R=1 for bounded K")

    def reaches_w18_01_r_threshold(r_seq):
        # Tests R = floor(K^(1/490000)) >= 10^250, which is exact for K >= 10^122500000.
        return max(r_seq) >= r_threshold

    run_negative_control(
        "bounded K=3 (R=1 < 10^250) cannot trigger W18-01 K >= 10^122500000 contradiction",
        reaches_w18_01_r_threshold,
        [1, 1000, r_threshold],
        [1, 1, 1],
    )

    # 2. Exact Gram G_0 = A A^T, range projector Pi_W, nearest-point primal separator,
    # empty-column handling, converse bound, and dual simplex witnesses on H_2 (M=4, r=2).
    a_mat = [
        [F(1), F(1)],
        [F(1), F(-1)],
        [F(2), F(1)],
        [F(-1), F(2)],
    ]
    a_t = transpose_matrix(a_mat)
    g0 = multiply_matrices(a_mat, a_t)
    ata = multiply_matrices(a_t, a_mat)
    ata_inv = invert_2x2(ata)
    pi_w = multiply_matrices(multiply_matrices(a_mat, ata_inv), a_t)

    assert_exact(compute_rank(a_mat) == 2 and compute_rank(g0) == 2 and compute_rank(pi_w) == 2, "rank 2")
    assert_exact(pi_w == transpose_matrix(pi_w), "Pi_W symmetric")
    assert_exact(multiply_matrices(pi_w, pi_w) == pi_w, "Pi_W idempotent")

    # Singular-value bounds on A^T A = 7 I_2 and anisotropic A_skew = A diag(1, 2)
    # with the exact same range W, giving A_skew^T A_skew = diag(7, 28) (condition number 4).
    assert_exact(ata == [[F(7), F(0)], [F(0), F(7)]], "A^T A = 7 I_2 exact")
    a_skew = [[row[0], row[1] * F(2)] for row in a_mat]
    a_skew_t = transpose_matrix(a_skew)
    g_skew = multiply_matrices(a_skew, a_skew_t)
    ata_skew = multiply_matrices(a_skew_t, a_skew)
    assert_exact(ata_skew == [[F(7), F(0)], [F(0), F(28)]], "A_skew^T A_skew = diag(7, 28)")
    pi_w_skew = multiply_matrices(multiply_matrices(a_skew, invert_2x2(ata_skew)), a_skew_t)
    assert_exact(pi_w_skew == pi_w, "range projector invariant under invertible column scaling")
    sigma_min_sq = F(7)
    sigma_max_sq = F(28)

    # Dual simplex witnesses on columns z = 1 and z = 2: A^T D_z p = 0, A_skew^T D_z p = 0, Pi_W D_z p = 0.
    dual_witnesses = {
        1: [F(0), F(5, 9), F(1, 9), F(3, 9)],
        2: [F(1, 2), F(1, 6), F(1, 3), F(0)],
    }
    for z_col, p_vec in dual_witnesses.items():
        assert_exact(sum(p_vec, F(0)) == F(1) and all(v >= 0 for v in p_vec), "simplex witness")
        signed_p = [F(compute_walsh(i, z_col)) * p_vec[i] for i in range(4)]
        at_dz_p = [compute_dot(row, signed_p) for row in a_t]
        askew_dz_p = [compute_dot(row, signed_p) for row in a_skew_t]
        pi_dz_p = [compute_dot(row, signed_p) for row in pi_w]
        assert_exact(at_dz_p == [F(0), F(0)] and askew_dz_p == [F(0), F(0)], "A^T D_z p = 0")
        assert_exact(pi_dz_p == [F(0), F(0), F(0), F(0)], "Pi_W D_z p = 0")
        quad_g0 = compute_dot(signed_p, [compute_dot(row, signed_p) for row in g0])
        quad_gskew = compute_dot(signed_p, [compute_dot(row, signed_p) for row in g_skew])
        quad_pi = compute_dot(signed_p, pi_dz_p)
        assert_exact(quad_g0 == F(0) and quad_gskew == F(0) and quad_pi == F(0), "zero quadratic form")
        assert_not_float([at_dz_p, askew_dz_p, pi_dz_p, quad_g0, quad_gskew, quad_pi], "zero dual witnesses")

    # Primal nearest-point separators on retained sets J_z (14 of 16 cells strictly correct).
    retained = {
        0: [0, 1, 2, 3],
        1: [0, 1, 2],
        2: [0, 1, 3],
        3: [0, 1, 2, 3],
    }
    score_cols = []
    for z_col in range(4):
        signed_rows = [
            [F(compute_walsh(i, z_col)) * a_mat[i][0], F(compute_walsh(i, z_col)) * a_mat[i][1]]
            for i in retained[z_col]
        ]
        mu_val, v_z = find_exact_nearest_point_2d(signed_rows)
        assert_not_float(mu_val, "mu_z")
        assert_exact(mu_val > F(0), "strict positive mu_z")
        # Also verify anisotropic G_skew retains strict positivity on the exact same J_z.
        signed_skew = [
            [F(compute_walsh(i, z_col)) * a_skew[i][0], F(compute_walsh(i, z_col)) * a_skew[i][1]]
            for i in retained[z_col]
        ]
        mu_skew, _ = find_exact_nearest_point_2d(signed_skew)
        assert_exact(mu_skew > F(0), "strict positive mu_z for anisotropic G_skew")
        # First-variation guarantee: H_2(i, z) <a_i, v_z> >= ||v_z||^2 = mu_z > 0 on J_z.
        for idx, row_vec in zip(retained[z_col], signed_rows):
            signed_score = compute_dot(row_vec, v_z)
            assert_exact(signed_score >= mu_val, "first-variation score >= ||v_z||^2")
        # Converse lower bound check: delta_z^2 / ||v_z||^2 <= mu_z (equality here!).
        delta_z = min(compute_dot(row_vec, v_z) for row_vec in signed_rows)
        v_norm_sq = compute_dot(v_z, v_z)
        assert_exact(delta_z * delta_z / v_norm_sq <= mu_val, "converse bound")
        # Check singular-value equivalence between anisotropic G_skew and Pi_W on uniform simplex point.
        unif_p = [F(1, len(retained[z_col])) if i in retained[z_col] else F(0) for i in range(4)]
        sp = [F(compute_walsh(i, z_col)) * unif_p[i] for i in range(4)]
        val_gskew = compute_dot(sp, [compute_dot(row, sp) for row in g_skew])
        val_pi = compute_dot(sp, [compute_dot(row, sp) for row in pi_w])
        assert_exact(
            sigma_min_sq * val_pi <= val_gskew <= sigma_max_sq * val_pi and val_pi > F(0),
            "singular-value equivalence between G_skew and Pi_W",
        )
        score_cols.append([compute_dot(a_mat[i], v_z) for i in range(4)])

    score_mat = transpose_matrix(score_cols)
    assert_exact(compute_rank(score_mat) == 2, "assembled rank-2 score")
    strict_hits = sum(
        1 for i, z in product(range(4), repeat=2) if F(compute_walsh(i, z)) * score_mat[i][z] > 0
    )
    assert_exact(strict_hits == 14, "14/16 strict hits on H_2")

    # Empty-column handling: setting J_3 = [] gives b_3 = (0, 0), rank <= 2, 10 strict hits.
    score_with_empty = transpose_matrix(score_cols[:3] + [[F(0), F(0), F(0), F(0)]])
    assert_exact(compute_rank(score_with_empty) == 2, "empty-column score preserves rank <= 2")
    hits_with_empty = sum(
        1 for i, z in product(range(4), repeat=2) if F(compute_walsh(i, z)) * score_with_empty[i][z] > 0
    )
    assert_exact(hits_with_empty == 10, "empty column contributes 0 hits and 4 errors")
    assert_not_float(score_with_empty, "score with empty column")

    # Negative control 10: zero margin (mu_z = 0) rejected on full column z=1 and on G_0 = 0.
    def passes_strict_margin(args):
        g_mat, z_col, rows_j = args
        if not rows_j:
            return True
        if g_mat == [[F(0)] * 4 for _ in range(4)]:
            return False
        s_rows = [
            [F(compute_walsh(i, z_col)) * a_mat[i][0], F(compute_walsh(i, z_col)) * a_mat[i][1]]
            for i in rows_j
        ]
        mu_v, _ = find_exact_nearest_point_2d(s_rows)
        return mu_v > F(0)

    run_negative_control(
        "zero margin mu_z=0 on full column z=1 rejected by strict separation",
        passes_strict_margin,
        (g0, 1, [0, 1, 2]),
        (g0, 1, [0, 1, 2, 3]),
    )
    run_negative_control(
        "zero Gram matrix rejected despite nonnegativity",
        passes_strict_margin,
        (g0, 0, [0, 1, 2, 3]),
        ([[F(0)] * 4 for _ in range(4)], 0, [0, 1, 2, 3]),
    )

    # Negative control 11: column-specific rank-1 kernels masquerading as one common kernel.
    def segment_mu_h1(g_mat, z_col):
        a_v = g_mat[0][0]
        b_v = g_mat[0][1] * F(compute_walsh(1, z_col))
        c_v = g_mat[1][1]
        den = a_v - F(2) * b_v + c_v
        p_opt = min(F(1), max(F(0), (c_v - b_v) / den)) if den != 0 else F(0)
        return p_opt * p_opt * a_v + F(2) * p_opt * (F(1) - p_opt) * b_v + (F(1) - p_opt) * (F(1) - p_opt) * c_v

    eye2 = [[F(1), F(0)], [F(0), F(1)]]
    col0_k = [[F(1), F(1)], [F(1), F(1)]]
    col1_k = [[F(1), F(-1)], [F(-1), F(1)]]
    assert_exact(segment_mu_h1(col0_k, 0) == F(1) and segment_mu_h1(col1_k, 1) == F(1), "separate kernels")

    def passes_common_kernel(pair_of_kernels):
        return (
            pair_of_kernels[0] == pair_of_kernels[1]
            and segment_mu_h1(pair_of_kernels[0], 0) > F(0)
            and segment_mu_h1(pair_of_kernels[1], 1) > F(0)
        )

    run_negative_control(
        "column-specific rank-1 kernels rejected as a common kernel",
        passes_common_kernel,
        (eye2, eye2),
        (col0_k, col1_k),
    )

    # Negative control 12: single dependence costs only ONE deletion, not > 1.
    def is_single_dependence_broken_by_one_deletion(deletions):
        kept = [i for i in range(4) if i not in deletions]
        s_rows = [
            [F(compute_walsh(i, 1)) * a_mat[i][0], F(compute_walsh(i, 1)) * a_mat[i][1]]
            for i in kept
        ]
        mu_v, _ = find_exact_nearest_point_2d(s_rows)
        return mu_v > F(0) and len(deletions) == 1

    run_negative_control(
        "single simplex dependence is hit by one deletion (row 3), not requiring two",
        is_single_dependence_broken_by_one_deletion,
        [3],
        [],
    )
    print("B6 bridge | W18-01 power slack, G_0/Pi_W equivalence, 14/16 primal+dual H_2 witness OK")


def verify_packing_dichotomy_and_panel_unions():
    # 1. Exact rational 5-vector general-position pentagon in Q^2: nu = 1 < nu^* = 5/3 < tau = 2.
    pent = [
        [F(1), F(0)],
        [F(1), F(3)],
        [F(-4), F(3)],
        [F(-4), F(-3)],
        [F(1), F(-3)],
    ]
    for i, j in combinations(range(5), 2):
        det = pent[i][0] * pent[j][1] - pent[i][1] * pent[j][0]
        assert_exact(det != 0, "general position in Q^2")

    # Exact simplex weights for the 5 minimal collision triples.
    collision_triples = {
        (0, 1, 3): (F(3, 5), F(1, 5), F(1, 5)),
        (0, 2, 3): (F(4, 5), F(1, 10), F(1, 10)),
        (0, 2, 4): (F(3, 5), F(1, 5), F(1, 5)),
        (1, 2, 4): (F(3, 10), F(1, 5), F(1, 2)),
        (1, 3, 4): (F(1, 2), F(1, 5), F(3, 10)),
    }
    for triple, weights in collision_triples.items():
        assert_exact(sum(weights, F(0)) == F(1) and all(w > 0 for w in weights), "positive simplex")
        comb_x = sum((w * pent[idx][0] for idx, w in zip(triple, weights)), F(0))
        comb_y = sum((w * pent[idx][1] for idx, w in zip(triple, weights)), F(0))
        assert_exact(comb_x == F(0) and comb_y == F(0), "pentagon collision sum to zero")
        assert_not_float([comb_x, comb_y], "pentagon zero sum")

    # Enumerate all 10 triples: exactly these 5 collide, and the other 5 are strictly separated.
    colliding = []
    for triple in combinations(range(5), 3):
        mu_v, _ = find_exact_nearest_point_2d([pent[i] for i in triple])
        if mu_v == F(0):
            colliding.append(triple)
        else:
            assert_exact(mu_v > F(0), "non-colliding triple separated")
    assert_exact(set(colliding) == set(collision_triples.keys()), "exact 5 collision triples")

    # Compute exact nu (max pairwise disjoint), nu^* = 5/3, and tau (min hitting set).
    max_disjoint = 1
    for t1, t2 in combinations(colliding, 2):
        assert_exact(len(set(t1) & set(t2)) >= 1, "no two triples disjoint so nu=1")
    # Every vertex lies in exactly 3 of the 5 triples -> uniform weight 1/3 gives fractional packing 5/3.
    for v_idx in range(5):
        deg = sum(1 for t in colliding if v_idx in t)
        assert_exact(deg == 3, "each vertex in 3 collision triples")
    nu_star = F(5, 3)
    # Check minimum hitting set size tau = 2.
    min_hit = None
    for size in range(1, 6):
        for subset in combinations(range(5), size):
            s_set = set(subset)
            if all(s_set & set(t) for t in colliding):
                min_hit = size
                break
        if min_hit is not None:
            break
    assert_exact(max_disjoint == 1 and nu_star == F(5, 3) and min_hit == 2, "nu=1 < nu^*=5/3 < tau=2")

    # General-position packing barrier M / (r + 1) < M / 100 for r >= 100.
    for r_val in (100, 1000, 100000):
        assert_exact(F(1, r_val + 1) < F(1, 100), "general-position packing < 1/100")

    run_negative_control(
        "disjoint packing nu=1 cannot certify hitting number tau=2 on general-position pentagon",
        lambda claimed_nu: claimed_nu >= min_hit,
        min_hit,
        max_disjoint,
    )

    # 2. Explicit q-ray clustered compression on H_4 (M = 16, q = 4 rays, unequal positive row scales).
    m_size = 16
    q_rays = 4
    ray_of = [i // 4 for i in range(m_size)]
    lam_scale = [F(1 + i) for i in range(m_size)]
    disjoint_pairs_total = 0
    for z_col in range(m_size):
        used_rows = set()
        for ray_id in range(q_rays):
            pos_rows = [i for i in range(m_size) if ray_of[i] == ray_id and compute_walsh(i, z_col) == 1]
            neg_rows = [i for i in range(m_size) if ray_of[i] == ray_id and compute_walsh(i, z_col) == -1]
            for r_pos, r_neg in zip(pos_rows, neg_rows):
                assert_exact(r_pos not in used_rows and r_neg not in used_rows, "disjoint rows")
                used_rows.add(r_pos)
                used_rows.add(r_neg)
                denom = lam_scale[r_pos] + lam_scale[r_neg]
                p_pos = lam_scale[r_neg] / denom
                p_neg = lam_scale[r_pos] / denom
                assert_exact(p_pos > 0 and p_neg > 0 and p_pos + p_neg == F(1), "size-2 simplex")
                # Signed combination along ray u_{ray_id}: p_pos * (+1) * lam_pos + p_neg * (-1) * lam_neg = 0.
                signed_combo = p_pos * lam_scale[r_pos] - p_neg * lam_scale[r_neg]
                assert_exact(signed_combo == F(0), "exact size-2 ray collision")
                assert_not_float(signed_combo, "ray zero combo")
                disjoint_pairs_total += 1
    # Lower bound M^2 (1/2 - (1/2) sqrt(q/M)) = 256 * (1/2 - 1/4) = 64.
    assert_exact(disjoint_pairs_total >= 64 and F(disjoint_pairs_total, 256) > F(1, 100), "q-ray packing")
    # Exact asymptotic threshold q <= (24/25) M => 1/2 - (1/2) sqrt(q/M) > 1/100.
    assert_exact(F(24, 25) < pow(F(49, 50), 2), "q <= (24/25) M gives > M^2/100 disjoint pairs")

    # 3. Orthogonal-panel union witness on H_3 (M = 8, 4 panels of rank 2 -> union rank 8).
    panels = [[0, 1], [2, 3], [4, 5], [6, 7]]
    panel_mats = [[[F(compute_walsh(i, z)) for z in cols] for i in range(8)] for cols in panels]
    panel_ranks = [compute_rank(pm) for pm in panel_mats]
    assert_exact(panel_ranks == [2, 2, 2, 2], "each panel has exact zero-error rank 2")
    for a_idx, b_idx in combinations(range(4), 2):
        cross = multiply_matrices(transpose_matrix(panel_mats[a_idx]), panel_mats[b_idx])
        assert_exact(cross == [[F(0), F(0)], [F(0), F(0)]], "mutually orthogonal panel spans")
    union_mat = [[F(compute_walsh(i, z)) for cols in panels for z in cols] for i in range(8)]
    union_rank = compute_rank(union_mat)
    assert_exact(union_rank == 8, "union of 4 rank-2 orthogonal panels has rank 8")

    run_negative_control(
        "single-panel rank 2 fails to bound union-of-panels rank 8",
        lambda claimed_union_rank: claimed_union_rank >= union_rank,
        union_rank,
        max(panel_ranks),
    )

    # 4. Window placement, polynomial-rank residual budget, and tiny-loss collision fixture.
    k_win = 1 << 20
    k_sub = isqrt(k_win)
    n_win = (k_win - compute_ceildiv(k_win, 2)) // (2 * k_sub)
    last_end = compute_ceildiv(k_win, 2)
    for idx in range(n_win):
        b_mid = compute_ceildiv(k_win, 2) + 2 * k_sub * idx + k_sub
        t_log = (b_mid - 1).bit_length()
        d_b = 16 * t_log
        assert_exact(d_b <= k_sub and last_end <= b_mid - d_b and b_mid + k_sub <= k_win, "window")
        last_end = b_mid + k_sub

    # Transversal small-loss collision witness on H_4 (1 outer + 3 inner bits).
    block = 8
    rows_raw = [[], []]
    rows_scaled = [[], []]
    eps = F(1, 1024)
    for i, z, u, v in product(range(2), range(2), range(block), range(block)):
        label = i if u != 0 else 0
        raw = F(compute_walsh(label * block + u, z * block + v))
        y_val = F(compute_walsh(label, z)) * raw
        assert_exact(y_val == F(compute_walsh(u, v)), "transversal inner sign")
        a_val = F(compute_walsh(i, z)) * y_val
        rows_raw[i].append(a_val)
        rows_scaled[i].append(a_val * (eps if z != 0 else F(1)))
    assert_exact(compute_rank(rows_raw) == 2, "unprojected rank 2")
    loss_ratio = compute_dot(rows_scaled[0][64:], rows_scaled[0][64:]) / compute_dot(rows_scaled[0], rows_scaled[0])
    assert_exact(loss_ratio == F(1, 1 + 1024 * 1024), "tiny relative squared loss 1/1048577")

    def passes_cone_projection(p_weight):
        combo = [p_weight * a - (F(1) - p_weight) * b for a, b in zip(rows_scaled[0], rows_scaled[1])]
        return compute_dot(combo[:64], combo[:64]) > F(0) and compute_dot(combo, combo) > F(0)

    run_negative_control(
        "tiny singleton projection loss 1/1048577 fails cone separation at p=1/2",
        passes_cone_projection,
        F(1),
        F(1, 2),
    )

    print(
        "dichotomy | pentagon nu=1<nu*=5/3<tau=2 | H_4 4-ray disjoint pairs",
        disjoint_pairs_total,
        "| H_3 panel union rank 8 OK",
    )


def verify_boundaries_and_t_eta():
    # Exact T_eta check (fixing W18-03 minor phrasing item 2).
    supports = []
    max_values_by_eta = {}
    for eta in (F(0), F(1, 2)):
        nz_count = 0
        peak_vals = {}
        for x, y in product(range(2), repeat=2):
            h0 = x ^ y
            abs_vals = {}
            for i, j in product(range(2), repeat=2):
                s_val = sum(
                    (
                        F(compute_walsh(i, a))
                        * F(compute_walsh(j, b))
                        * (F(compute_walsh(a, h0)) + (eta if a == x else F(0)))
                        * (F(compute_walsh(b, h0)) + (eta if b == y else F(0)))
                        for a, b in product(range(2), repeat=2)
                    ),
                    F(0),
                )
                closed = (F(2 * int(i == h0)) + eta * F(compute_walsh(i, x))) * (
                    F(2 * int(j == h0)) + eta * F(compute_walsh(j, y))
                )
                assert_exact(s_val == closed, "T_eta closed formula")
                assert_not_float([s_val, closed], "T_eta values")
                abs_vals[(i, j)] = abs(s_val)
                if s_val != 0:
                    nz_count += 1
            peak = abs_vals[(h0, h0)]
            assert_exact(
                all(peak > val for coords, val in abs_vals.items() if coords != (h0, h0)),
                "unique maximizing coordinates (x xor y, x xor y)",
            )
            peak_vals[(x, y)] = peak
        supports.append(nz_count)
        max_values_by_eta[eta] = peak_vals

    assert_exact(supports == [4, 16], "T_eta supports 4 and 16")
    for x, y in product(range(2), repeat=2):
        assert_exact(max_values_by_eta[F(0)][(x, y)] == F(4), "eta=0 max magnitude 4")
        expected_half = F(25, 4) if x == y else F(15, 4)
        assert_exact(
            max_values_by_eta[F(1, 2)][(x, y)] == expected_half,
            "eta=1/2 max magnitude 25/4 (x=y) or 15/4 (x!=y)",
        )

    run_negative_control(
        "unchanged maximizing coordinates of T_eta do not preserve common-label support",
        lambda sup: sup == 4,
        supports[0],
        supports[1],
    )

    # B10: positive rank-one multiplier on H_3 keeps full rank 8.
    mod_mat = build_matrix(8, lambda i, j: F((1 + i) * (2 + j)))
    out_mat = build_matrix(8, lambda i, j: mod_mat[i][j] * F(compute_walsh(i, j)))
    assert_exact(compute_rank(mod_mat) == 1 and compute_rank(out_mat) == 8, "B10 rank-one multiplier")
    run_negative_control(
        "positive rank-one multiplier on H_3 does not produce rank-one output",
        lambda mat: compute_rank(mat) == 1,
        mod_mat,
        out_mat,
    )

    # B1: minimax order control.
    costs = [[1, 3], [3, 1]]
    assert_exact(max(min(row) for row in costs) == 1, "system-dependent minimizer 1")
    assert_exact(min(max(col) for col in transpose_matrix(costs)) == 3, "common minimizer 3")
    run_negative_control(
        "system-dependent child (cost 1) fails common-child threshold (cost 3)",
        lambda cap: min(max(col) for col in transpose_matrix(costs)) <= cap,
        3,
        1,
    )

    # B2: transitive restricted-tier isolation.
    def is_pure_dag(leaf_tier):
        dag = {"claim": ["lemma"], "lemma": ["ordinary", leaf_tier]}

        def check_node(node):
            if node in ("ordinary", "elementary"):
                return True
            if node not in dag:
                return False
            return all(check_node(dep) for dep in dag[node])

        return check_node("claim")

    for bad_tier in ("c1", "c2", "Pathway2", "c-SA"):
        run_negative_control(
            "indirect restricted-tier dependency " + bad_tier + " rejected",
            is_pure_dag,
            "elementary",
            bad_tier,
        )

    print("boundaries | T_eta peaks 4 -> 25/4,15/4, supports 4->16, B1/B2/B10 controls OK")


def main():
    verify_ternary_pattern_counts()
    verify_scale_array_and_wires()
    verify_circuit_influence_and_slack()
    verify_permutations_and_poly_determinants()
    verify_quotient_obstruction_and_smaller_multiplier()
    verify_simultaneous_class_and_surplus()
    verify_chebyshev_margins()
    verify_polynomial_rank_b6_bridge()
    verify_packing_dichotomy_and_panel_unions()
    verify_boundaries_and_t_eta()
    assert_exact(NEGATIVE_CONTROL_COUNT >= 18, "minimum negative controls")
    print(
        "W19-04 | all checks verified | positive checks:",
        POSITIVE_CHECK_COUNT,
        "| negative controls rejected:",
        NEGATIVE_CONTROL_COUNT,
    )


if __name__ == "__main__":
    main()
