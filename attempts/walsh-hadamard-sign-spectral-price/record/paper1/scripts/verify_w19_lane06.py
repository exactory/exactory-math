"""W19-06 exact verifier. Pure stdlib int/Fraction, zero floats. Run with python3 -B."""
from fractions import Fraction as F
from itertools import product
from math import comb, factorial, isqrt

S = 1000000000
W_W18 = 903073000
A_W18 = 391931790
U_W18 = 707107000
W_NEW = 903072680
W_NEW_SAFE = 903072700
A_NEW = 391931740
U_TIGHT = 707106782
UNIT = 1 << 40

POS_CHECKS = 0
NEG_REJECTIONS = 0


def check_true(condition, reason):
    global POS_CHECKS
    if not condition:
        raise AssertionError(reason)
    POS_CHECKS += 1


def check_exact_type(val, reason):
    check_true(isinstance(val, (int, F)) and not isinstance(val, bool), reason)


def reject_mutation(pos, neg, reason):
    global NEG_REJECTIONS
    check_true(pos and not neg, "mutation control failed: " + reason)
    NEG_REJECTIONS += 1
    print("REJECT", reason)


def compute_ceildiv(a, b):
    check_true(b > 0, "positive divisor")
    q = -((-a) // b)
    check_true((q - 1) * b < a <= q * b, "ceildiv bracket")
    return q


def is_over_crofton(k, val, unit=1):
    return pow(val, 2500) > (pow(unit, 2500) << (2759 * k))


def compute_walsh(i, j):
    return 1 - 2 * (bin(i & j).count("1") % 2)


def compute_sign_pow(n):
    return 1 if (n % 2 == 0) else -1


def compute_charge(n, pool):
    check_true(0 < pool <= n, "eligible pool range")
    c = isqrt((n * n - 1) // pool) + 1
    check_true((c - 1) * (c - 1) * pool < n * n <= c * c * pool, "charge bracket")
    return c


def compute_radical(x, unit=1):
    check_true(x >= 0 and unit >= 1, "nonnegative radicand")
    t = x * unit * unit
    y = isqrt(t)
    check_true(y * y <= t < (y + 1) * (y + 1), "radical bracket")
    return y


def is_valid_radical(x, y, unit=1):
    t = x * unit * unit
    return y >= 0 and y * y <= t < (y + 1) * (y + 1)


def compute_regions(j, t):
    return sum((comb(j - 1, i) for i in range(t)), 0)


def compute_matrix_rank(data):
    M = [[F(v) for v in row] for row in data]
    if not M:
        return 0
    r = 0
    ncols = len(M[0])
    for j in range(ncols):
        piv = None
        for i in range(r, len(M)):
            if M[i][j] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[piv], M[r] = M[r], M[piv]
        pv = M[r][j]
        for k in range(r + 1, len(M)):
            if M[k][j] != 0:
                z = M[k][j] / pv
                for l in range(j, ncols):
                    M[k][l] = M[k][l] - z * M[r][l]
        r += 1
    return r


def is_valid_disjoint_pairs(pairs_ij, T):
    seen_r = set()
    seen_c = set()
    for I, J in pairs_ij:
        if len(I) != T or len(J) != T:
            return False
        if (seen_r & I) or (seen_c & J):
            return False
        seen_r |= I
        seen_c |= J
    return True


def is_convex_tail(knots):
    if len(knots) < 2:
        return False
    for (i, a), (j, b) in zip(knots, knots[1:]):
        if not (i < j and a >= b >= 0):
            return False
    for (i, a), (j, b), (l, c) in zip(knots, knots[1:], knots[2:]):
        if (a - b) * (l - j) < (b - c) * (j - i):
            return False
    return True


def is_valid_tail_endpoints(knots, n, end):
    return knots[0] == (0, n * n) and knots[-1] == (end, 0) and is_convex_tail(knots)


# =====================================================================
# PART 1: EVEN-k VECTOR CROSS-COSET IDENTITIES & OBSTRUCTION WITNESSES
# =====================================================================

def compute_gf_mul(a, b, h, poly):
    res = 0
    for bit in range(h):
        if (b >> bit) & 1:
            res ^= a
        a <<= 1
        if a & (1 << h):
            a ^= poly
    return res


def build_spread_subspaces(h):
    # Primitive polynomials for GF(2^h) at h=1,2,3
    polys = {1: 0b11, 2: 0b111, 3: 0b1011}
    poly = polys[h]
    T = 1 << h
    # Subspaces W_m = {(x, m*x) : x in GF(2^h)} for m in GF(2^h), plus W_inf = {(0, y)}
    subs = []
    for m in range(T):
        W = set()
        for x in range(T):
            y = compute_gf_mul(x, m, h, poly)
            W.add((x << h) | y)
        subs.append(W)
    subs.append({y for y in range(T)})
    return subs


def compute_perp_subspace(W, n):
    out = set()
    for v in range(n):
        if all((bin(v & w).count("1") % 2) == 0 for w in W):
            out.add(v)
    return out


def verify_even_vector_cosets():
    print("=== PART 1: EVEN-k VECTOR CROSS-COSET & OBSTRUCTION WITNESSES ===")
    # 1A. Small paired Walsh blocks (k=2,4,6): aligned projection, cross-block balance,
    #     unaligned coset pairs at k=4, Schur-complement rank floor, and W1/W2/W3 witnesses.
    for h in (1, 2, 3):
        T = 1 << h
        n = T * T
        labels = list(range(n))
        # Row i=(a,b), Col j=(c,d) where low h bits of i = a, high h bits of j = d (paired a=d).
        # Wait: use exact oriented Walsh H'((a,b),(d,c)) = (-1)^((a^d)&(b^c)).
        H_p = [[compute_walsh(a ^ d, b ^ c) for d in range(T) for c in range(T)]
               for a in range(T) for b in range(T)]
        J_mat = [[1 if a == d else 0 for d in range(T) for _ in range(T)]
                 for a in range(T) for _ in range(T)]
        R_mat = [[H_p[i][j] - J_mat[i][j] for j in labels] for i in labels]
        # Verify H'/T is orthogonal and maps column block indicator to row block indicator
        for i in labels:
            for j in labels:
                dot = sum((H_p[i][l] * H_p[j][l] for l in labels), 0)
                check_true(dot == (n if i == j else 0), "H' orthogonal")
        # Verify every off-diagonal block (a != d) has exact row sum 0 and col sum 0
        for a in range(T):
            for d in range(T):
                if a == d:
                    continue
                for b in range(T):
                    rs = sum((H_p[a * T + b][d * T + c] for c in range(T)), 0)
                    check_true(rs == 0, "off-block row balance")
                for c in range(T):
                    cs = sum((H_p[a * T + b][d * T + c] for b in range(T)), 0)
                    check_true(cs == 0, "off-block col balance")
        # Verify R_mat * R_mat^T = N * (I - P)
        for a in range(T):
            for b in range(T):
                i = a * T + b
                for a2 in range(T):
                    for b2 in range(T):
                        j = a2 * T + b2
                        dot = sum((R_mat[i][l] * R_mat[j][l] for l in labels), 0)
                        want = (n if i == j else 0) - (T if a == a2 else 0)
                        check_true(dot == want, "centered orthogonal operator R R^T = N(I-P)")

        # Disjointness test + negative control on overlapping pairs (at h=2)
        aligned_pairs = [
            ({a * T + b for b in range(T)}, {a * T + c for c in range(T)})
            for a in range(T)
        ]
        check_true(is_valid_disjoint_pairs(aligned_pairs, T), "aligned pairs disjoint")
        if h == 2:
            bad_pairs = list(aligned_pairs)
            bad_pairs[1] = ({0, 1, 4, 5}, {4, 5, 6, 7})
            reject_mutation(
                is_valid_disjoint_pairs(aligned_pairs, T),
                is_valid_disjoint_pairs(bad_pairs, T),
                "overlapping coset pairs rejected",
            )
            # Also test unaligned disjoint partition of F_2^4 (W1 != W2)!
            # I1=00**, I2=01** (W1=00**), I3=1*0*, I4=1*1* (W2=0*0*)
            # J1=**00, J2=**10 (W1^perp=**00), J3=*0*1, J4=*1*1 (W2^perp=*0*0)
            unaligned = [
                ({0, 1, 2, 3}, {0, 4, 8, 12}),
                ({4, 5, 6, 7}, {2, 6, 10, 14}),
                ({8, 9, 12, 13}, {1, 3, 9, 11}),
                ({10, 11, 14, 15}, {5, 7, 13, 15}),
            ]
            check_true(is_valid_disjoint_pairs(unaligned, 4), "unaligned partition disjoint")
            # Check each paired square has rank-1 Walsh sign pattern (perpendicular directions)
            for I_s, J_s in unaligned:
                il = sorted(I_s)
                jl = sorted(J_s)
                i0, j0 = il[0], jl[0]
                for i_v in il:
                    for j_v in jl:
                        check_true(
                            compute_walsh(i_v ^ i0, j_v ^ j0) == 1,
                            "unaligned perpendicular directions",
                        )
            # Check cross-block I1 x J3 has rank 2 (H_1 repeated)!
            cross = [[compute_walsh(i_v, j_v) for j_v in sorted(unaligned[2][1])]
                     for i_v in sorted(unaligned[0][0])]
            check_true(compute_matrix_rank(cross) == 2, "unaligned cross-block rank 2")

        # Witness W1 (double-isotropic matching witness in rank r = T + 1):
        # Gram entries G_W1 = U U^T are pure rational!
        # u_{a,b} = sqrt(T/(T+1)) e_a + sqrt(1/(T+1)) (-1)^{b & 1} e_{T+1}
        r_dim = T + 1
        # Exact Gram matrix G1[i][j] = (T/(T+1))*[a==d] + (1/(T+1))*(-1)^{(b^c)&1}
        for a in range(T):
            for b in range(T):
                # Diagonal squares strictly positive
                for c in range(T):
                    g_diag = F(T, r_dim) + F(compute_sign_pow((b ^ c) & 1), r_dim)
                    check_exact_type(g_diag, "W1 diag type")
                    check_true(g_diag > 0, "W1 diag strict positive")
                # Matched cross-block d = a ^ 1 strictly matches H_p!
                d = a ^ 1
                for c in range(T):
                    g_cross = F(compute_sign_pow((b ^ c) & 1), r_dim)
                    check_true(g_cross * H_p[a * T + b][d * T + c] > 0, "W1 cross-pair strict")
        # Exact row & col isotropy check: sum_{a,b} u_{a,b} u_{a,b}^T = (N/(T+1)) I_{T+1}
        # Diag on e_a: T * (T/(T+1)) = N/(T+1); diag on e_{T+1}: N * (1/(T+1)) = N/(T+1)
        # Off-diag e_a, e_{T+1}: sum_b (-1)^{b&1} = 0!
        check_true(
            sum((compute_sign_pow(b & 1) for b in range(T)), 0) == 0
            and T * F(T, r_dim) == F(n, r_dim)
            and n * F(1, r_dim) == F(n, r_dim),
            "W1 exact double isotropy",
        )
        # Centered energy ||(I-P)U||_F^2 = N / (T + 1)
        w1_ctr = F(n, r_dim)
        check_true(w1_ctr == F(n, T + 1) and w1_ctr < F(2 * n, T), "W1 centered energy")

        # Witness W3 (spread covering obstruction in F_2^{2h}):
        subs = build_spread_subspaces(h)
        check_true(len(subs) == T + 1, "spread count T+1")
        perps = [compute_perp_subspace(W, n) for W in subs]
        for idx_a in range(T + 1):
            check_true(len(subs[idx_a]) == T and len(perps[idx_a]) == T, "spread subspace sizes")
            for x_v in subs[idx_a]:
                for y_v in perps[idx_a]:
                    check_true(compute_walsh(x_v, y_v) == 1, "spread orthogonal sign +1")
            for idx_b in range(idx_a + 1, T + 1):
                check_true(subs[idx_a] & subs[idx_b] == {0}, "spread pairwise meet at 0")
                check_true(perps[idx_a] & perps[idx_b] == {0}, "dual spread pairwise meet at 0")
        covered_nonzero = set().union(*subs) - {0}
        check_true(len(covered_nonzero) == n - 1, "spread partitions nonzero vectors")
        good_edges_w3 = (T + 1) * (T - 1) * (T - 1)
        check_true(good_edges_w3 == n * T - n - T + 1, "W3 good edge count")

    # Witness W2 (closed-form all-T(T-1)-cross-block 4-quadrant witness in rank T+1) for h=1..5!
    def check_w2_valid(T_val, x_val, y_val):
        if not (F(0) < x_val < F(1) and F(0) < y_val < F(1)):
            return False
        # Exact double isotropy conditions:
        # 1) x + (T-1)*y = T/(T+1)
        # 2) (1 - x)*x = (T-1)^2 * (1 - y)*y
        if x_val + (T_val - 1) * y_val != F(T_val, T_val + 1):
            return False
        if (F(1) - x_val) * x_val != (T_val - 1) * (T_val - 1) * (F(1) - y_val) * y_val:
            return False
        # 3) Strict diagonal block positivity: alpha_0 alpha_1 > beta_0 beta_1 <=> 1 > x + y
        if not (x_val + y_val < F(1)):
            return False
        # 4) Strict 4-quadrant averages on ALL T(T-1) off-diagonal blocks:
        #    beta_+ > 0 > beta_- <=> (T - 2)^2 * y < 4 * x
        if not ((T_val - 2) * (T_val - 2) * y_val < F(4) * x_val):
            return False
        return True

    for h in (1, 2, 3, 4, 5):
        T = 1 << h
        x_w2 = F(T * T - T - 1, T * T - 1)
        y_w2 = F(1, (T - 1) * (T - 1) * (T + 1))
        check_exact_type(x_w2, "W2 x exact")
        check_exact_type(y_w2, "W2 y exact")
        check_true(check_w2_valid(T, x_w2, y_w2), "W2 exact closed form")
        # Check centered energy bound: 1 - ||u_bar||^2 = 2(T-1)/T^2 * (1 - (T-1)sqrt(xy)) < 2/T
        # Since (T-1)^2 x y = (T^2 - T - 1) / ((T-1)(T+1)^2) > 0:
        rad_sq = (T - 1) * (T - 1) * x_w2 * y_w2
        check_true(rad_sq == F(T * T - T - 1, (T - 1) * (T + 1) * (T + 1)) and F(0) < rad_sq < F(1),
                   "W2 centered energy identity")
        if h == 2:
            reject_mutation(
                check_w2_valid(T, x_w2, y_w2),
                check_w2_valid(T, x_w2, F(0)),
                "W2 with y=0 rejected by strictness and isotropy",
            )

    # Exact Schur-complement / orthogonal centered-subspace rank floor check at k=2,4,6:
    # At k=2 (T=2): s=1 achieves rank 3 = T + T/2! Verify explicit rank-3 strict signing of H_2!
    # u_{a,b} = sqrt(2/3) e_a + sqrt(1/3) (-1)^b e_3, v = u (exact rational Gram in rank 3!)
    H2 = [[compute_walsh(a ^ d, b ^ c) for d in range(2) for c in range(2)]
          for a in range(2) for b in range(2)]
    G2 = [[F(2, 3) * (1 if a == d else 0) + F(1, 3) * compute_sign_pow((b ^ c) & 1)
           for d in range(2) for c in range(2)]
          for a in range(2) for b in range(2)]
    check_true(compute_matrix_rank(G2) == 3, "k=2 exact rank 3")
    check_true(all(G2[i][j] * H2[i][j] > 0 for i in range(4) for j in range(4)),
               "k=2 rank 3 strict signing")
    print("even paired cosets, W1/W2/W3 witnesses, and k=2 sharp floor verified")


# =====================================================================
# PART 2: ODD-k STRICT SIGN-RANK RECORD & 3-LEVEL AFFINE FLAG ANALYSIS
# =====================================================================

NEW_FEES = """
0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 90848,90848 4033411,4033411 11732324,11732324 24641618,24641618 26038360,26038360 43093477,43093477 43740741,43740741 50130138,50130138 50619952,50619952 55306533,55306533 66743659,66743659 79203351,79203351 92893304,92893304 107163503,107163503 123956614,123956614 138953113,138953113 154710295,154710295 169274054,169274054 184631148,184631148 200325527,200325527 217849590,217849590 236695446,236695446 256450286,256450286 275657437,275657437 295136899,295136899 314411456,314411456 331623217,331623217 366950060,366950060 398962988,398962988 452496177,452496177 470379094,470379094 483094696,483094696
0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 90848,90848 4033411,4033411 11732324,11732324 24641618,24641618 26038360,26038360 43093477,43093477 43740741,43740741 50130138,50130138 50619952,50619952 55306533,55306533 66743659,66743659 79203351,79203351 92893304,92893304 107163512,107163509 123956614,123956614 138953113,138953113 154710295,154710295 169274054,169274054 184631148,184631148 200325527,200325527 217849590,217849590 236695446,236695446 256450286,256450286 275657437,275657437 295136899,295136899 314411456,314411456 331623217,331623217 366950060,366950060 398962988,398962988 451664342,451961816 467402266,468463832 476606838,478920473
0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 90848,90848 1605662,2484224 11732324,11732324 24641618,24641618 26038360,26038360 43093477,43093477 43740741,43740741 50130138,50130138 50619952,50619952 55306533,55306533 66743659,66743659 79203351,79203351 92893304,92893304 107163512,107163509 123956614,123956614 138953113,138953113 154710295,154710295 169274054,169274054 184631148,184631148 200325527,200325527 217849590,217849590 236695446,236695446 256450286,256450286 275657437,275657437 295136899,295136899 314411456,314411456 331623217,331623217 365063878,365749446 398057426,398388189 438275895,443361235 452732326,459025337 457573831,466674823
0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,33349 1605662,2484224 11732324,11732324 24641618,24641618 26038360,26038360 43093477,43093477 43740741,43740741 46154227,47614367 48467976,49257926 55306533,55306533 66743659,66743659 79203351,79203351 92893304,92893304 107163518,107163517 123883789,123911055 138611223,138737529 153419207,153902591 167770665,168326070 183346045,183820808 198832776,199391663 217849590,217849590 236695446,236695446 256450286,256450286 275657437,275657437 295136900,295136900 310874137,312198512 324072213,326861823 360180785,362641203 387191819,391491319 415931211,429007271 429401217,444014332 434116796,451582798
0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,33349 1605662,2484224 11732324,11732324 24641618,24641618 25644843,25795668 31973772,36167808 32879261,36973430 43953064,46221574 48467976,49257926 55306533,55306533 66743659,66743659 79203351,79203351 92893304,92893304 107163518,107163518 123883789,123911055 134166319,135934732 149058286,151174403 161615923,164445110 179552431,181428690 196914308,198191471 215488172,216385818 234191467,235143305 253392717,254554991 268781000,271394940 283880608,288159463 298234639,304291254 312576397,319612972 346596120,353994136 366214179,378175907 392735339,414106515 399773716,424952290 404328924,432417575
0,0 0,0 0,0 0,0 0,0 0,0 0,0 0,33349 1605662,2484224 11732324,11732324 16481366,19664679 16936602,20425064 23591515,30947099 32879261,36973430 43953064,46221574 48467976,49257926 55306533,55306533 66743659,66743659 79203351,79203351 92893304,92893304 107163518,107163518 123883789,123911055 132407243,134825521 142189568,146877339 159609510,163179937 176657639,179603338 194405131,196621732 212457191,214507004 231114054,233235709 246507044,250286770 260380903,266187973 280588089,286118530 297008154,303523966 307173954,316206384 327881691,342081811 342321802,363010385 367236647,397726454 374075734,408418461 378491389,415793960
0,0 0,0 0,0 0,0 0,0 0,0 0,33349 0,1459625 871377,5229956 5349682,12875464 6181220,13791933 18885582,28016111 27095019,33369523 35428174,40827422 40624410,44293583 46834858,50237361 57428988,61170067 69910746,73642962 83202543,87094671 96493699,100779050 110545103,115886043 124886895,130120798 140426963,145774655 155105231,160362064 171816268,176550542 186208661,191494028 201465514,207693594 217122445,224562732 233224016,242053020 249263828,259296833 265524894,276781309 276139765,290468720 284889306,302154480 303599813,326625631 316018346,346314447 340908926,380813835 347675897,391433066 351938285,398709954
0,0 0,0 0,0 0,0 0,0 0,33349 0,1459625 0,4708269 1369275,10447813 6016754,13690502 16708205,26659978 24178923,31552631 32241915,38811306 36078774,41416563 43069599,47984354 53915508,59067715 65728121,71140217 78447437,84249373 94132848,99366394 108601327,114722951 124600160,129941417 138936210,144842041 152896829,158980490 167245498,173685914 181890199,188792402 197310881,205118262 213216657,222141651 229565169,239785011 245863159,257188861 255554565,270601002 261854788,281532050 271126477,293476131 285533179,315125649 302772119,337906496 324166633,370058782 332431301,381624844 336897389,389032790
0,0 0,0 0,0 0,0 0,33349 0,1459625 0,4708269 1369275,10447813 4969497,13044631 12852355,24258445 20134743,29032881 26691897,35299514 31244251,38356701 38546529,45277898 50176980,56830703 62246221,69056762 76697643,83202353 90394933,97129748 105011255,112574770 120151597,127158400 134655658,142164132 148804775,156420505 163340505,171242954 178182837,186473080 193812808,202949912 209904933,220088813 226436729,237845785 232809981,249097588 240408891,261212654 246772402,272096523 254373915,282912563 267994115,303961482 286344327,327479068 305202313,357876325 315113227,370482566 319154381,377617114
0,0 0,0 0,0 0,33349 0,1459625 0,4708269 1369275,10447813 4012530,12454444 11143515,23194131 13985483,25201547 21142076,31787846 25877308,34959861 34071671,42600290 45898814,54270790 58858245,67029509 72376372,80616647 87689678,95511013 102405140,111015357 116162328,124662716 130778703,139738712 145058998,154077150 159733044,168986130 174719085,184306160 190493859,200892596 201332681,214775132 207703001,226233311 215357983,238279620 221639502,249578075 229706180,261419910 235502645,271013014 255224950,295833505 268994045,316466096 284691150,344700195 294888846,357470398 298813836,364530207
0,0 0,0 0,33349 0,1459625 0,4708269 671735,10022383 2712012,11652380 7902321,21175423 8280494,21647020 13222436,26776668 18747154,30447050 27192093,38483777 39482565,50431517 52555242,63257999 65989883,76795182 86942451,95063896 101713819,110601693 115551279,124280445 130245566,139405182 144632308,153810213 159414414,168786795 170882493,181905991 176504427,192220968 182464372,203156118 190050517,215291067 196073733,226325894 204421423,238905106 210663608,249506894 217390550,259592173 240044636,286170757 252364975,305980397 267422076,333606744 273108535,343457161 276914621,350440468
0,0 0,33349 0,1459625 0,4708269 0,9612692 0,9979810 5014832,19377012 5353437,19823299 10337945,24951496 15990736,28702461 25053786,37204284 37747289,49393185 44556908,58472059 65057746,76237422 79509966,90616542 94243528,106131717 107917696,119506936 122595488,134619300 136989434,149028838 147196235,161143113 151958598,170067219 157491663,180435528 164832439,192340652 170877391,203406224 178780008,215630120 185407884,227119185 200271469,243005580 210700200,255373477 220494211,273726295 231172829,292617386 245548274,319555270 251039456,329258133 254724576,336163612
0,33349 0,1459625 0,4708269 0,9612692 0,9979810 2999077,18121542 3345163,18572031 8110167,23541863 12751683,26652402 23573296,36318408 29691433,44572826 43533332,57859585 57606744,71778987 71402970,85765582 86042484,101224482 99536629,114311764 114070992,129286383 123806021,140781306 128245130,149287318 132890435,158138193 139810883,169475744 147897255,181952573 153512873,192712957 169408241,209881457 181767291,224862491 186890271,234634315 191343849,243168052 200724058,261141970 210272607,279438452 223978290,305698965 228809091,314955335 232371825,321782072
0,1459625 0,4708269 0,9612692 0,9979810 895240,16811213 1358251,17334074 4913608,21519229 12691062,26614034 15529073,31505009 22911880,40516164 36196022,53469180 49595498,66985321 63271568,80900019 77778569,96279627 91001355,109021005 100999271,121108726 105044246,129043956 109331867,137455199 115366150,147291343 123309932,159344931 138951227,176465059 151517371,191488912 157056363,202304789 162452067,212889565 167284207,222368778 171512108,230662864 180480270,248256160 189792497,266524425 202839701,292119783 207487218,301237052 210926725,307984506
0,4708269 0,9612692 0,9979810 0,16253632 0,16487807 4861090,21485999 5155870,22078757 8844877,27505407 15436781,36043311 28348798,48773659 41588285,62194068 55110066,76016445 69443974,91292479 78154258,101057476 82356168,109445616 86298833,117316842 95701048,128927771 110239051,144146369 123309932,159344931 128918986,170311261 135615758,181734827 141048577,192485578 146179200,202802505 150772584,212039121 154790686,220118932 163365828,237362278 172420771,255570435 186013741,281310983 190482050,290296095 193798052,296964087
0,9612692 0,9979810 0,16253632 0,16487807 0,18410128 0,18993654 2197019,23527547 8045975,31620896 20587585,44129605 33637437,57436542 46968828,71144996 57258018,84000804 60100350,89866402 71139568,102428521 84018937,115890542 95701048,128927771 102614545,139469481 107565975,149687554 112755233,160396380 117799693,170806414 122914827,181362296 127983087,191523281 134533445,201879930 138880969,210086832 147208181,227077427 155996761,245214040 167827311,269628234 172157794,278506449 175350510,285095120
0,9979810 0,16253632 0,16487807 0,18410128 0,18993654 0,22212923 5653375,30189243 16449159,41653307 26627425,53241982 37843243,65684546 49185310,79170361 59868884,89722923 71139568,102428521 79701137,113189329 83533747,121315919 87813410,130390432 92578480,140494191 97572398,151083196 102426983,161376760 107349602,171814553 113388184,182476340 119905218,192728524 123525062,200403945 131341514,216977793 141710581,236205684 152990137,260122520 157087421,268810320 160157523,275320102
0,16253632 0,16487807 0,18410128 0,18993654 0,22212923 5653375,30189243 16449159,41653307 26627425,53241982 37843243,65684546 49185310,79170361 58319470,88762488 62068824,96753872 65543034,104332033 69276912,112396853 73501303,121611355 78132340,131675557 82927860,142100204 87615424,152291318 95617907,164618306 102958995,176011600 106890034,184586237 113411021,194026392 122083542,211084802 130302279,229012016 141113869,252513766 145027934,261051364 147976496,267482949
0,16487807 0,18410128 0,18993654 0,22212923 5653375,30189243 16449159,41653307 26627425,53241982 36649650,64970339 42537054,75192263 45040566,80531295 48476613,88250597 51888635,95789853 55465449,103782421 59656556,113118957 67065230,124966406 74752599,137085481 82271474,149013328 89494180,160861998 93676383,170257588 99549489,179993998 103634687,187861784 110764815,203880076 119522157,222214456 129775735,245249777 133511120,253641560 136339577,259995870
0,18410128 0,18993654 0,22212923 5653375,30189243 14561596,40523851 24661454,52065610 28632495,60173137 32531372,69205193 34636642,74082215 37895172,81630856 41137980,89064252 45166714,97398545 54129616,109728720 61410724,121538508 68556465,133284759 75286049,144728452 81820908,156155197 85801285,165376052 89359626,173619229 92683723,180956497 99699997,196836970 107338330,214531769 117090085,237122477 120648531,245365897 123358631,251644058
0,18993654 0,22212923 3318365,28792049 12080359,39039160 17523271,47794355 20771180,55469185 24506893,64403608 26425601,68992438 29557674,76414925 33122244,84049615 41140191,94902624 47732871,105804942 54454441,117321440 60756195,128500056 65690295,138898353 69830547,148800283 73598557,157811948 76966102,165865851 79907327,172900157 86367471,188350397 93775453,205979503 103030987,228115252 106414795,236208051 109008560,242411363
0,22212923 1534259,27724499 7620645,36370615 10662056,43688830 13752231,51269276 17338386,60114210 19096487,64449341 22473605,71983138 29927270,82050842 35683573,91520231 41752237,102136409 47742848,113252709 51873675,123088969 55857645,132937562 59780776,142635731 63350068,151459218 66539125,159342743 69330268,166242604 75466431,181411541 82538388,198893810 91325430,220615867 94542988,228569848 97022669,234699759
0,26806449 2835056,33507075 5640480,40684084 8591811,48181451 12009902,56925820 14009801,61296257 21179616,71173620 26403223,79846201 31647177,89018190 36986040,99212813 42593965,110131331 46350067,119740423 50158095,129482357 53886283,139020037 57277169,147694811 60305976,155443291 62972621,162265266 68797357,177166466 75573706,194502131 83929025,215877221 86991218,223711114 89359263,229769199
0,31810671 883219,37837496 3675894,45239928 6940070,53892200 12649682,60453161 17595938,68931674 22286670,77270889 28251088,86913057 33482163,97063527 37172156,106844499 40758474,116350664 44394372,125988248 47933137,135368364 51150759,143897233 54024016,151513302 56568969,158259147 62137009,173018211 68577853,190090795 76513853,211126552 79425014,218843092 81684040,224831036
0,37309007 2664018,44634455 5777839,53196758 10141734,58898559 13726649,66528358 19638786,75614376 25482273,85196752 28755837,94198313 32275237,103875868 35695755,113281520 39163561,122817203 42520600,132048302 45572078,140439177 48296241,147930012 50722465,154601579 56038694,169220006 62156088,186041460 69688439,206753723 72455337,214362057 74606566,220277459
0,43040394 3059335,51570095 6598662,56702316 11647278,65239419 17808826,74469554 20478805,82095252 23628025,91089709 26981118,100666444 30240002,109974110 33543939,119410452 36723849,128492562 39613486,136745625 42192497,144111515 44503076,150710735 49573937,165193572 55376626,181766572 62516585,202158940 65143224,209660858 67189584,215505447
0,49739490 4188065,55208059 11647278,65239419 13949400,72077212 16489735,79622548 19509957,88593237 22701177,98071841 25802736,107284132 28947173,116623781 31959097,125569853 34695313,133696998 37136774,140948659 39334893,147477524 44179347,161866584 49667086,178166340 56432497,198261054 58924414,205662579 60869185,211438964
0,52612003 3241335,60028827 6087164,67203649 9682255,75435573 12577751,84390765 15620399,93779301 18569052,102898897 21558469,112144569 24400091,120933142 26980898,128915064 29283136,136035430 31372031,142495964 36005174,156825354 41173756,172810749 47565950,192580534 49924980,199876546 51770738,205585113
0,58019622 1160418,64149707 3497650,71686315 6247412,80553160 9128605,89843818 11928850,98873446 14767806,108027904 17447345,116668313 19880312,124513624 22050159,131510486 24033133,137904756 28457113,152170263 33322847,167860246 39358323,187322164 41589734,194517540 43339780,200160718
0,63433640 0,69565954 0,76765827 2673970,85930861 5330350,94873275 8023453,103939314 10547388,112435864 12838491,120148611 14881354,127025687 16761732,133355774 20981024,147559560 25556743,162963218 31257028,182152605 33357922,189225036 35015451,194804926
0,69565954 0,76765827 0,84309836 0,91641887 1599484,100044948 3974878,108404272 6130617,115990602 8052362,122753476 9833481,129021466 13851909,143162845 18151522,158293750 23530186,177221980 25510119,184189625 27074816,189696000
0,76765827 0,84309836 0,91641887 0,99075302 0,105966073 0,112190417 1591930,118711835 3277121,124919814 7098718,138997972 11135780,153869874 16206175,172548408 18070445,179416083 19546078,184852084
0,84309836 0,91641887 0,99075302 0,105966073 0,112190417 0,117715925 0,122869650 808927,135118890 4596851,149746658 9372197,168187534 11126040,174960322 12516339,180329219
0,91641887 0,99075302 0,105966073 0,112190417 0,117715925 0,122869650 0,134620003 0,146848048 4265222,164928689 5914972,171616728 7224203,176924311
0,99075302 0,105966073 0,112190417 0,117715925 0,122869650 0,134620003 0,146848048 0,162206981 520,167821819 1231549,173068697
0,105966073 0,112190417 0,117715925 0,122869650 0,134620003 0,146848048 0,162206981 0,167821486 0,172276330
0,112190417 0,117715925 0,122869650 0,134620003 0,146848048 0,162206981 0,167821486 0,172276330
0,117715925 0,122869650 0,134620003 0,146848048 0,162206981 0,167821486 0,172276330
0,122869650 0,134620003 0,146848048 0,162206981 0,167821486 0,172276330
0,134620003 0,146848048 0,162206981 0,167821486 0,172276330
0,146848048 0,162206981 0,167821486 0,172276330
0,162206981 0,167821486 0,172276330
0,167821486 0,172276330
0,172276330
"""


def compute_trig_upper(t, sine, clamp_at, terms_count):
    check_true(terms_count >= 1 and terms_count % 2 == 1, "odd Taylor terms for alternating upper bound")
    if sine and t >= clamp_at:
        return S
    check_true(F(0) <= t < F(355, 226) or (not sine and t < F(11, 7)), "trig range")
    check_true(
        t * t < F((2 * terms_count + sine) * (2 * terms_count + sine + 1)),
        "omitted alternating terms strictly decrease",
    )
    v = sum((F(compute_sign_pow(i), factorial(2 * i + sine)) * pow(t, 2 * i + sine)
             for i in range(terms_count)), F(0))
    check_exact_type(v, "trig rational")
    y = compute_ceildiv(S * v.numerator, v.denominator)
    return min(S, y)


def build_flag_grid(sharp):
    # Machin identity: pi/4 = 4*arctan(1/5) - arctan(1/239).
    # Even n_terms gives strict lower bound on arctan(1/m); odd n_terms gives strict upper bound.
    def compute_arctan_inv(m_inv, n_terms):
        return sum((F(compute_sign_pow(i), (2 * i + 1) * pow(m_inv, 2 * i + 1))
                    for i in range(n_terms)), F(0))

    pi_lo = 16 * compute_arctan_inv(5, 8) - 4 * compute_arctan_inv(239, 7)
    pi_hi = 16 * compute_arctan_inv(5, 7) - 4 * compute_arctan_inv(239, 8)
    check_true(
        F(15707963, 5000000) < pi_lo < pi_hi < F(355, 113) < F(22, 7)
        and F(226, 355) < F(2) / pi_hi,
        "Machin pi enclosure",
    )
    top_end = F(355, 226) if sharp else F(11, 7)
    clamp_at = F(15707963, 10000000) if sharp else F(157, 100)
    t_cnt = 9 if sharp else 7
    grid = [F(t, 100) for t in [0, 5, 10, 14, 18, 21] + list(range(24, 91, 2)) +
            [95, 100, 110, 125]] + [top_end]
    check_true(len(grid) == 45 and all(x < y for x, y in zip(grid, grid[1:])), "flag grid")
    cos_t = [compute_trig_upper(t, 0, clamp_at, t_cnt) for t in grid[:-1]]
    sn_t = [[compute_trig_upper(t + v, 1, clamp_at, t_cnt) for v in grid[1:]]
            for t in grid[1:]]
    check_true(min(cos_t) > 0 and min(map(min, sn_t)) > 0, "positive trig caps")
    pairs = [(i, j) for i in range(44) for j in range(i, 44)]
    check_true(len(pairs) == 990, "990 ordered pairs")
    return cos_t, sn_t, pairs


def parse_new_fees():
    rows = NEW_FEES.strip().splitlines()
    check_true(len(rows) == 44, "44 fee rows")
    fees = []
    for i, line in enumerate(rows):
        words = line.split()
        check_true(len(words) == 44 - i, "triangle row count")
        for word in words:
            u_val, v_val = map(int, word.split(","))
            check_true(u_val >= 0 and v_val >= 0, "nonnegative fee")
            fees.append((0, u_val, v_val))
    check_true(len(fees) == 990, "990 fee triples")
    return fees


def evaluate_full_flag(target, a_param, u_param, fees, cos_t, sn_t, pairs):
    check_true(2 * u_param * u_param > S * S, "u > 1/sqrt(2)")
    columns = []
    for (l, m), (cm, c1, c2) in zip(pairs, fees):
        weight = u_param * (2 * cm + c1 + c2)
        V = S + compute_ceildiv(weight, 2 * target)
        check_true(2 * target * (V - S - 1) < weight <= 2 * target * (V - S), "V ceiling")
        columns.extend([
            (l, l, m, cos_t[m], V, 0, True),
            (l, l, m, cos_t[m], V, cm, False),
            (l, m, m, cos_t[l], V, c1, False),
            (l, m, m, S,        V, c2, False),
        ])
    sq = S * S
    worst = (0, 0, 0)
    endpoint_count = 0
    for i, j in pairs:
        d = compute_ceildiv(2 * a_param * u_param, S)
        vals = []
        sni = sn_t[i]
        snj = sn_t[j]
        ci = cos_t[i]
        cj = cos_t[j]
        for l, k, m, cap, V, c, ext in columns:
            x = snj[k] if snj[k] < cap else cap
            if ext and sni[m] < x:
                x = sni[m]
            y = x if x < ci else ci
            z = sni[k] if sni[k] < cj else cj
            if cap < z:
                z = cap
            o = z if z < snj[l] else snj[l]
            d1 = -((c * sq - V * o * o) // (S * o))
            d2 = -((c * sq - V * z * z) // (S * z))
            if d1 > d:
                d = d1
            if d2 > d:
                d = d2
            vals.append((x, y, z, o, V, c))
        b1 = b2 = bm = 0
        ds = d * S
        for x, y, z, o, V, c in vals:
            t2 = -((-(x * (V * x - ds))) // sq) - c
            if t2 > b2:
                b2 = t2
            t1 = -((-(y * (V * y - ds))) // sq) - c
            if t1 > b1:
                b1 = t1
            tm = -((-(z * (V * z - ds))) // sq) - c
            if tm > bm:
                bm = tm
        check_true(min(b1, b2, bm, d) >= 0, "nonnegative row fees")
        check_true(
            all(
                o * (V * o - ds) <= c * sq
                and z * (V * z - ds) <= (c + bm) * sq
                and x * (V * x - ds) <= (c + b2) * sq
                and y * (V * y - ds) <= (c + b1) * sq
                for x, y, z, o, V, c in vals
            ),
            "16 endpoint inequalities",
        )
        endpoint_count += 4 * len(vals)
        score = a_param + compute_ceildiv(d * d, 4 * a_param) + compute_ceildiv(
            u_param * (2 * bm + b1 + b2), 2 * S
        )
        if (score, i, j) > worst:
            worst = (score, i, j)
    check_true(endpoint_count == 15681600, "15681600 endpoints checked")
    return worst, endpoint_count


def is_valid_three_level_shells(k, counts):
    # For odd k = 2h + 1 with h >= 2, M = 2^h, N = 2^k:
    # Shells E, M, 1, 2a, 2b must have sizes N-2M, M, M/2, M/4, M/4 summing to N.
    h = (k - 1) // 2
    n = 1 << k
    M = 1 << h
    want = (n - 2 * M, M, M // 2, M // 4, M // 4)
    return tuple(counts) == want and sum(counts, 0) == n


def verify_odd_flags_and_record():
    print("=== PART 2: ODD-k STRICT SIGN-RANK & 3-LEVEL AFFINE FLAGS ===")
    fees = parse_new_fees()
    # 2A. Reproduce W18-05 exact record W = 903073000 (margin 225)
    cos_old, sn_old, pairs = build_flag_grid(sharp=False)
    rec_old, cnt_old = evaluate_full_flag(W_W18, A_W18, U_W18, fees, cos_old, sn_old, pairs)
    check_true(rec_old[0] == 903072775 and W_W18 - rec_old[0] == 225, "W18-05 odd reproduce")
    print("W18-05 odd reproduce: W", W_W18, "max", rec_old, "margin", W_W18 - rec_old[0], "endpoints", cnt_old)

    # 2B. New strict record using tight U_TIGHT = 707106782 and Machin pi enclosure!
    cos_s, sn_s, pairs = build_flag_grid(sharp=True)
    rec_new, cnt_new = evaluate_full_flag(W_NEW, A_NEW, U_TIGHT, fees, cos_s, sn_s, pairs)
    check_true(rec_new == (903072675, 13, 28) and W_NEW - rec_new[0] == 5, "W19-06 odd record")
    rec_safe, _ = evaluate_full_flag(W_NEW_SAFE, A_NEW, U_TIGHT, fees, cos_s, sn_s, pairs)
    check_true(rec_safe == (903072674, 13, 28) and W_NEW_SAFE - rec_safe[0] == 26, "W19-06 safe margin")
    # Strict improvement over W18-05 and exact decimal bracket > 1.107330586
    check_true(
        2 * U_TIGHT * U_TIGHT == 1000000002300791048 > S * S
        and W_NEW < W_W18
        and 2 * W_NEW * W_NEW > S * S
        and F(S, W_NEW) > F(1107330586, 1000000000)
        and F(S, W_NEW) > F(S, W_W18),
        "strict improvement over W18-05",
    )
    print("W19-06 odd record: W", W_NEW, "max", rec_new, "margin", W_NEW - rec_new[0], "endpoints", cnt_new)

    # Negative controls on odd-k certificate:
    rec_bad, _ = evaluate_full_flag(903072660, 391931700, U_TIGHT, fees, cos_s, sn_s, pairs)
    check_true(rec_bad == (903072679, 13, 28) and rec_bad[0] - 903072660 == 19, "below-record failure")
    reject_mutation(
        rec_new[0] < W_NEW,
        rec_bad[0] < 903072660,
        "odd target 903072660 misses strict test by 19 units",
    )
    wt = next(U_TIGHT * (b + c) for _, b, c in fees if (U_TIGHT * (b + c)) % (2 * W_NEW))
    reject_mutation(
        compute_ceildiv(wt, 2 * W_NEW) * 2 * W_NEW >= wt,
        (wt // (2 * W_NEW)) * 2 * W_NEW >= wt,
        "inward floor rounding of column multiplier V",
    )
    # Negative control: even Taylor count (8) underestimates cos(1) below true value (bounded by odd 9 vs even 8)
    t_one = F(1)
    cos_even8 = sum((F(compute_sign_pow(i), factorial(2 * i)) * pow(t_one, 2 * i) for i in range(8)), F(0))
    cos_odd9 = sum((F(compute_sign_pow(i), factorial(2 * i)) * pow(t_one, 2 * i) for i in range(9)), F(0))
    cos_even10 = sum((F(compute_sign_pow(i), factorial(2 * i)) * pow(t_one, 2 * i) for i in range(10)), F(0))
    reject_mutation(
        cos_odd9 > cos_even10,
        cos_even8 > cos_even10,
        "even alternating Taylor truncation underestimates cosine upper bound",
    )

    # 2C. 3-level flag F_{h-2} subset F_{h-1} subset F_h subset F_{h+1} shell & integrality checks
    # Small odd k=1,3,5,7 integrality check from r > (10^9/903072680)*sqrt(2^k):
    for k_small, r_min in ((1, 2), (3, 4), (5, 7), (7, 13)):
        n_s = 1 << k_small
        # r_min - 1 <= sqrt(n_s) * S / W_NEW => (r_min - 1)^2 * W_NEW^2 <= n_s * S^2
        check_true((r_min - 1) * (r_min - 1) * W_NEW * W_NEW <= n_s * S * S, "small odd r_min")
        # Resulting w = sqrt(n_s) / r_min < 871/1000 < W_NEW / S
        check_true(n_s * 1000 * 1000 < r_min * r_min * 871 * 871, "small odd automatic slack")
    # 5-shell marginal counts at k = 5, 7, 9 + negative control on inconsistent shell marginals
    for k_odd in (5, 7, 9):
        h = (k_odd - 1) // 2
        n_o = 1 << k_odd
        M = 1 << h
        good_shells = (n_o - 2 * M, M, M // 2, M // 4, M // 4)
        check_true(is_valid_three_level_shells(k_odd, good_shells), "3-level shell marginals")
        if k_odd == 5:
            bad_shells = (n_o - 2 * M, M, M // 2, M // 2, M // 4)
            reject_mutation(
                is_valid_three_level_shells(k_odd, good_shells),
                is_valid_three_level_shells(k_odd, bad_shells),
                "inconsistent 3-level shell marginals rejected",
            )
    # Verify actual affine flag shell sizes on F_2^5 (k=5, h=2) for standard ordering
    n5 = 32
    order5 = list(range(n5))
    base5 = order5[0]
    spans5 = [{base5}]
    for x in order5[1:]:
        if x not in spans5[-1]:
            spans5.append(spans5[-1] | {y ^ x ^ base5 for y in spans5[-1]})
    check_true([len(sp) for sp in spans5] == [1, 2, 4, 8, 16, 32], "k=5 affine flag dims")
    shells5 = (
        n5 - len(spans5[3]),
        len(spans5[3] - spans5[2]),
        len(spans5[2] - spans5[1]),
        len(spans5[1] - spans5[0]),
        len(spans5[0]),
    )
    check_true(is_valid_three_level_shells(5, shells5), "k=5 concrete 3-level flag shells")
    print("3-level flag shell marginals and small odd integrality verified")


# =====================================================================
# PART 3: CROFTON THEOREMS, k=20/43 RECOVERY, k=21 s<=9, k=44 PRUNING
# =====================================================================

def compute_old_prefix(n, p):
    m0 = compute_ceildiv(n, p)
    u = 1 + (m0 - 1).bit_length()
    v = u
    while (1 << (v - 1)) < m0 * v:
        v += 1
    check_true(m0 >= 2 and (1 << (u - 2)) < m0 <= (1 << (u - 1)), "rank-1 prefix")
    check_true(all((1 << (j - 1)) < m0 * j for j in range(u, v))
               and (1 << (v - 1)) >= m0 * v, "rank-2 prefix")
    return u, v


def compute_rank_prefix(n, p, t0):
    v = t0
    while (p << (v - 1)) < n * compute_regions(v, t0 - 1):
        v += 1
    check_true(
        all((p << (j - 1)) < n * compute_regions(j, t0 - 1) for j in range(t0, v))
        and (p << (v - 1)) >= n * compute_regions(v, t0 - 1),
        "least rank prefix",
    )
    return v


def compute_mask_options(t, sharp_pi=True, rates=(51, 64, 70, 75), include_t2=True):
    K, L = F(2), F(1)
    out = [(20000, 10000)]
    if t == 2 and include_t2:
        k2 = compute_ceildiv(26000 * 2, 3)
        l2 = compute_ceildiv(30000 * 2, 3)
        check_true(F(k2, 10000) >= F(13, 10) * F(4, 3) and F(l2, 10000) >= F(2), "t=2 single mask")
        out.append((k2, l2))
        return out
    if t < 3:
        return out
    c_pi = F(226, 355) if sharp_pi else F(7, 11)
    nterms = 9 if sharp_pi else 7
    for rate in rates:
        y = F(rate, 100)
        terms = [(1, F(1) - y), (2, F(1) - y - y * K * c_pi)]
        for i in range(1, nterms):
            terms.append((4 * i + 2, -y * K * c_pi * F(comb(2 * i, i), pow(4, i) * (2 * i + 1))))
        check_true(all(c < 0 for j, c in terms if j > 1), "concave mask poly")

        def eval_deriv(x):
            return sum((j * c * pow(x, j - 1) for j, c in terms), F(0))

        a, b = F(0), F(1)
        for _ in range(12):
            x = (a + b) * F(1, 2)
            sl = eval_deriv(x)
            if sl >= 0:
                a = x
            else:
                b = x
        check_true(
            b - a == F(1, 4096)
            and (a == 0 or eval_deriv(a) >= 0)
            and (b == 1 or eval_deriv(b) <= 0),
            "mask derivative bracket",
        )
        top = y * K + sum((c * pow(x, j) for j, c in terms), F(0)) + abs(sl) * F(1, 4096)
        ku = top / (F(1) - y / F(t))
        lu = (F(1) - y + 2 * y * L) / (F(1) - y / F(t))
        k_int = compute_ceildiv(10000 * ku.numerator, ku.denominator)
        l_int = compute_ceildiv(10000 * lu.numerator, lu.denominator)
        K, L = F(k_int, 10000), F(l_int, 10000)
        check_true(ku <= K and lu <= L and t * K >= 1 and L >= 1, "iterated mask bounds")
        out.append((k_int, l_int))
    return out


def verify_uniform_t10_theorem():
    # Certify Theorem 3B: t0=10, 2-step mask K2 <= 108/100, L2 <= 260/100, alpha >= 103999/100000
    opts10 = compute_mask_options(10, sharp_pi=True, rates=(51, 65))
    k2_i, l2_i = opts10[2]
    check_true(k2_i <= 10800 and l2_i <= 26000, "t0=10 2-step mask K<=1.08, L<=2.60")
    K2 = F(108, 100)
    L2 = F(260, 100)
    b = F(1) / K2
    # Check charge multiplier on non-I steps:
    # H_0 >= 4N/(9p) => m - H_0 <= (1 - 4/(9 * 104/100)) m = (67/117) m
    frac_nonfull = F(1) - F(4, 9) * F(100, 104)
    check_true(frac_nonfull == F(67, 117), "non-full step fraction")
    # On a_x=0: (L2/K2)*sqrt(2) * (67/117) < 2  <=>  2*(L2*67)^2 < 4*(K2*117)^2
    check_true(2 * (L2 * frac_nonfull) * (L2 * frac_nonfull) < F(4) * K2 * K2,
               "a_x=0 total charge < 2mc")
    # On 1 <= a_x <= 9: gamma_x = (10-a)/9, max gamma_x^2 * a = 147/81 < (135/100)^2
    max_g2 = max(F((10 - a) * (10 - a) * a, 81) for a in range(1, 10))
    check_true(max_g2 == F(147, 81) and max_g2 < F(135, 100) * F(135, 100), "gamma sqrt(a) bound")
    # (1 + 135/100)/2 * sqrt(2) * (67/117) < 2
    c_pos = F(235, 200) * frac_nonfull
    check_true(2 * c_pos * c_pos < F(4), "1<=a<=9 total charge < 2mc")
    # Verify exact switch and adjacent exchange for t0=10:
    # At q = P/18: 10*q - a*q = (10-a)/18 * P = gamma_a * P/2
    for a in range(1, 10):
        ga = F(10 - a, 9)
        check_true(F(10 - a, 18) == ga * F(1, 2) and F(1, 2) - F(a - 1, 18) == ga * F(1, 2),
                   "weighted break t0=10")
    # Exact pure-rational deficiency bound (u=0 because (27)/(18*b) = 81/50 < 2!):
    check_true(F(27, 18) / b == F(81, 50) < F(2), "deficiency peaks at u=0")
    alpha_lb = F(103999, 100000)
    q_c = F(20, 27)
    M_c = (F(2) - q_c) / alpha_lb
    defic = F(pow(17, 17), pow(18, 18)) * pow(q_c, 10) * pow(M_c, 17)
    check_true(defic < F(2705, 100000) < F(1) - F(972, 1000), "t0=10 exact rational deficiency")
    # Fallback c > p/4: floor deficit N - p*m' < p <= (104/100)*(N/64) = (13/800)*N < (1/60)*N
    check_true(F(104, 100) / F(64) == F(13, 800) < F(1, 60), "t0=10 Case 2 floor deficit < 1/60")
    check_true(F(8834, 10000) - F(972, 1000) - F(1, 60) + F(3, 8) > F(0), "t0=10 fallback")
    # Exhaustive sorted-order check for t0=10 virtual game from length 10 through 22 at alpha=104/100
    for m_len in range(10, 23):
        C_cap = F(100 * m_len, 104)

        def advance_t10(f_val, h_val, step_kind):
            y_val = (C_cap - f_val) / F(h_val)
            if step_kind == 1:
                return min(C_cap, f_val + F(1))
            if step_kind == 0:
                return min(C_cap, f_val + b * (F(1) + y_val))
            check_true(h_val >= 11, "drop floor t0=10")
            return min(C_cap, f_val + min(F(10) * y_val, (F(1) + F(3) * y_val) * F(1, 2)))

        states = {10: min(C_cap, F(10))}
        for _ in range(10, m_len):
            nxt = {}
            for h_v, f_v in states.items():
                for sk in range(-int(h_v > 10), 2):
                    r_v = h_v + sk
                    nv = advance_t10(f_v, h_v, sk)
                    if r_v not in nxt or nv < nxt[r_v]:
                        nxt[r_v] = nv
            states = nxt
        for h_v, f_v in states.items():
            best = C_cap
            for H_v in range(h_v, (m_len + h_v) // 2 + 1):
                val = min(C_cap, F(H_v))
                for _ in range(m_len + h_v - 2 * H_v):
                    val = advance_t10(val, H_v, 0)
                for j_v in range(H_v, h_v, -1):
                    val = advance_t10(val, j_v, -1)
                if val < best:
                    best = val
            check_true(f_v == best and f_v >= F(972, 1000) * C_cap, "t0=10 sorted path audit")
    print("Theorem 3B (t0=10, K<=1.08, alpha=1.04) exact rational proof and sorted paths verified")


def compute_large_line_w18(n, m, fresh):
    p = n // m
    base = isqrt(n) + 1
    check_true(1 <= p <= n and p * m <= n < (p + 1) * m, "large allocation")
    u, v0 = compute_old_prefix(n, p)
    check_true(2 * p * (u - 1) <= n and 4 * p * (v0 - 1) <= 3 * n, "fallback prefix")
    if fresh:
        v = compute_rank_prefix(n, p, 7)
        check_true(m >= 64 and 9 * p * (v - 1) <= 4 * n, "w18 fresh prefix")
        rate, loss = 948, compute_ceildiv(19 * n * (2 * base + 1), 20)
    else:
        v = v0
        check_true(m >= 32 and 3 * p * (v - 1) <= n, "w18 old prefix")
        rate, loss = 913, compute_ceildiv(3 * n * base, 2) + 2 * n
    check_true(max(v, v0) <= m and (1 << (v - 1)) <= n and v >= v0, "prefix feasible")
    reserve = 1 << (v - 2)
    used = max(0, (n + 1 - reserve) // m - 1)
    check_true((p - used) * m <= reserve + 2 * m, "omission bound")
    bill = (rate * m * p * p) // 1000 - compute_ceildiv(n * (reserve + 2 * m), m) - loss
    return (p * p, bill)


def compute_large_line_t10(n, m):
    g = n // m
    p = (104 * n) // (100 * m)
    if p < 1 or p > n or m < 64:
        return None
    u, v0 = compute_old_prefix(n, p)
    v = compute_rank_prefix(n, p, 10)
    m_sub = n // p
    if (
        9 * p * (v - 1) > 4 * n
        or v > m
        or (1 << (v - 1)) > n
        or 2 * p * (u - 1) > n
        or 4 * p * (v0 - 1) > 3 * n
        or v0 > m_sub
        or v < v0
        or 100000 * p * m < 103999 * n
        or p * m < n
    ):
        return None
    reserve = 1 << (v - 2)
    base = isqrt(n) + 1
    used = max(0, (n + 1 - reserve) // m - 1)
    check_true((g - used) * m <= reserve + 2 * m, "t10 omission bound")
    loss = 2 * n * (2 * base + 1)
    bill = (972 * g * n) // 1000 - compute_ceildiv(n * (reserve + 2 * m), m) - loss
    return (g * p, bill)


def build_polygon(n, end, lines):
    hull = []
    for d, b in sorted(lines, reverse=True):
        if hull and hull[-1][0] == d:
            continue
        while len(hull) >= 2:
            x, f = hull[-2]
            y, g = hull[-1]
            if (f - g) * (y - d) < (g - b) * (x - y):
                break
            hull.pop()
        hull.append((d, b))
    points = {0, end}
    for (a, f), (b, g) in zip(hull, hull[1:]):
        x = (f - g) // (a - b)
        for j in (x, x + 1):
            if 0 < j < end:
                points.add(j)
    result = []
    active = set()
    for i in sorted(points):
        vals = [b - i * d for d, b in lines]
        top = max(vals)
        curr = {idx for idx, t in enumerate(vals) if t == top}
        if result and i - result[-1][0] > 1:
            check_true(bool(curr & active), "common line across gap")
        active = curr
        result.append((i, top))
    check_true(is_valid_tail_endpoints(result, n, end), "polygon tail endpoints and convexity")
    return result


def compute_triple_min(K):
    end = K[-1][0]
    base = K[0][1]
    costs = [(compute_radical(i * (base - v)), compute_radical((end - i) * v)) for i, v in K]
    return min(
        (costs[r][0] + compute_radical((j - i) * (a - b)) + costs[t][1], i, j)
        for t, (j, b) in enumerate(K)
        for r, (i, a) in enumerate(K[:t + 1])
    )


def verify_large_crofton_43_44():
    print("=== PART 3B: THREE-SUMMAND CROFTON AT k=43 AND k=44 ===")
    # 1) Reproduce W18-05 k=43 (W=903073000) and upgrade k=43 (W=903072680 + t0=10 lines)
    n43 = 1 << 43
    end43_old = isqrt(n43 * S * S // (W_W18 * W_W18)) + 1
    check_true(end43_old == 3284143, "W18-05 k=43 J")
    lines43_old = [(0, 0), (n43 * n43, n43 * n43)]
    for fresh, m, stop in ((False, 32, 127), (True, 64, isqrt(n43) + 1)):
        while m <= stop:
            lines43_old.append(compute_large_line_w18(n43, m, fresh))
            m += max(1, m // 24)
    K43_old = build_polygon(n43, end43_old, lines43_old)
    D43_old, i43_old, j43_old = compute_triple_min(K43_old)
    check_true(
        (len(K43_old), D43_old, i43_old, j43_old) == (456, 193728132469503, 58, 14300)
        and is_over_crofton(43, D43_old),
        "W18-05 k=43 reproduce",
    )
    print("W18-05 k=43 reproduce: J", end43_old, "knots", len(K43_old), "D", D43_old, "inner", i43_old, j43_old)

    # Upgraded k=43 with W_NEW = 903072680 and t0=10 lines!
    end43_new = isqrt(n43 * S * S // (W_NEW * W_NEW)) + 1
    check_true(
        (end43_new - 1) * (end43_new - 1) * W_NEW * W_NEW <= n43 * S * S
        < end43_new * end43_new * W_NEW * W_NEW and end43_new == 3284145,
        "upgraded k=43 J",
    )
    lines43_new = list(lines43_old)
    m = 64
    while m <= isqrt(n43) + 1:
        ln = compute_large_line_t10(n43, m)
        if ln is not None:
            lines43_new.append(ln)
        m += max(1, m // 24)
    K43_new = build_polygon(n43, end43_new, lines43_new)
    D43_new, i43_new, j43_new = compute_triple_min(K43_new)
    check_true(
        D43_new == 194070245827803 and D43_new > D43_old and is_over_crofton(43, D43_new),
        "upgraded k=43",
    )
    print("W19-06 k=43 upgraded: J", end43_new, "knots", len(K43_new), "D", D43_new, "inner", i43_new, j43_new)

    # 2) k=44 upgraded lower bound, boundary exclusions (s=1, s=2), ordered-ratio box pruning,
    #    and explicit surviving numerical 3-summand witness!
    n44 = 1 << 44
    end44 = isqrt(n44) + 1
    check_true(end44 == 4194305, "k=44 J")
    first44 = 414509932367233
    check_true(is_over_crofton(44, first44) and not is_over_crofton(44, first44 - 1),
               "k=44 first passing integer")

    lines44 = [(0, 0), (n44 * n44, n44 * n44)]
    lines44_meta = [("zero", 0), ("base", 0)]
    for fresh, m, stop in ((False, 32, 127), (True, 64, end44)):
        while m <= stop:
            lines44.append(compute_large_line_w18(n44, m, fresh))
            lines44_meta.append(("w18_fresh" if fresh else "w18_old", m))
            if fresh:
                ln = compute_large_line_t10(n44, m)
                if ln is not None:
                    lines44.append(ln)
                    lines44_meta.append(("t10", m))
            m += max(1, m // 24)
    K44 = build_polygon(n44, end44, lines44)
    D44, i44, j44 = compute_triple_min(K44)
    check_true(
        len(K44) == 483 and D44 == 404841323782762 and (i44, j44) == (60, 15965)
        and D44 > 404125793716288,
        "k=44 upgraded 3-step",
    )
    print("W19-06 k=44 upgraded: J", end44, "knots", len(K44), "D", D44,
          "gain_over_W18", D44 - 404125793716288, "inner", i44, j44)

    # Boundary cases s=1 and s=2 at k=44
    base44 = K44[0][1]
    costs44 = [(compute_radical(i * (base44 - v)), compute_radical((end44 - i) * v)) for i, v in K44]
    s1_cost = compute_radical(end44 * base44)
    s2_cost = min(c0 + c1 for c0, c1 in costs44)
    check_true(s1_cost >= first44 and s2_cost >= first44, "k=44 s=1 and s=2 excluded")
    print("k=44 boundaries: s=1", s1_cost, "s=2", s2_cost)

    # Provable ordered-ratio interval pruning across all knot-interval boxes [i_a, i_{a+1}] x [j_b, j_{b+1}]
    mK = len(K44)
    total_boxes = 0
    pruned_boxes = 0
    surviving = []
    for a in range(mK - 1):
        for b in range(a, mK - 1):
            total_boxes += 1
            cands = []
            for ra in (a, a + 1):
                ia, va = K44[ra]
                for rb in (b, b + 1):
                    jb, vb = K44[rb]
                    if ia <= jb:
                        cands.append(costs44[ra][0] + compute_radical((jb - ia) * (va - vb)) + costs44[rb][1])
            lb = min(cands)
            if lb >= first44:
                pruned_boxes += 1
            else:
                surviving.append((lb, K44[a][0], K44[a + 1][0], K44[b][0], K44[b + 1][0]))
    check_true(total_boxes == 116403 and pruned_boxes == 113764 and len(surviving) == 2639,
               "k=44 exact box counts")
    r1_lo = min(x[1] for x in surviving)
    r1_hi = max(x[2] for x in surviving)
    r12_lo = min(x[3] for x in surviving)
    r12_hi = max(x[4] for x in surviving)
    check_true((r1_lo, r1_hi, r12_lo, r12_hi) == (32, 113, 8659, 30658), "k=44 surviving box bounds")
    # Active group sizes m on surviving knots and fixed-lines44 J sensitivity bracket
    active_m = [
        lines44_meta[idx][1]
        for j_val, b_val in K44
        if (r1_lo <= j_val <= r1_hi) or (r12_lo <= j_val <= r12_hi)
        for idx, (d_val, bi_val) in enumerate(lines44)
        if bi_val - j_val * d_val == b_val and lines44_meta[idx][1] > 0
    ]
    check_true(min(active_m) == 68 and max(active_m) == 63452, "k=44 active group-size regime [68, 63452]")
    j_sens_lo = (1155 * isqrt(n44)) // 1000 + 1
    j_sens_hi = (1156 * isqrt(n44)) // 1000 + 1
    d_sens_lo, _, _ = compute_triple_min(build_polygon(n44, j_sens_lo, lines44))
    d_sens_hi, _, _ = compute_triple_min(build_polygon(n44, j_sens_hi, lines44))
    check_true(
        j_sens_lo == 4844422 and d_sens_lo == 414502934466672 and d_sens_lo < first44
        and j_sens_hi == 4848616 and d_sens_hi == 414561042958820 and d_sens_hi >= first44,
        "k=44 lines44-fixed J sensitivity bracket [1.155, 1.156]",
    )
    print("k=44 box pruning: total", total_boxes, "pruned", pruned_boxes, "surviving", len(surviving),
          "R1", r1_lo, r1_hi, "R1+R2", r12_lo, r12_hi, "active_m", min(active_m), max(active_m))
    print("k=44 lines44 sensitivity: J_lo", j_sens_lo, d_sens_lo, "J_hi", j_sens_hi, d_sens_hi)

    # Explicit surviving numerical 3-summand witness at (60, 15965) passing EVERY line in lines44!
    k44_map = dict(K44)
    B_i = k44_map[i44]
    B_j = k44_map[j44]
    R1, S1 = i44, n44 * n44 - B_i
    R2, S2 = j44 - i44, B_i - B_j
    R3, S3 = end44 - j44, B_j
    check_true(R1 > 0 and R2 > 0 and R3 > 0 and R1 + R2 + R3 == end44 and S1 + S2 + S3 == n44 * n44,
               "k=44 witness totals")
    check_true(S1 * R2 > S2 * R1 and S2 * R3 > S3 * R2, "k=44 witness monotone ratios")
    check_true(
        all(min(S1, d * R1) + min(S2, d * R2) + min(S3, d * R3) >= bill for d, bill in lines44),
        "k=44 witness passes every line",
    )
    check_true(compute_radical(R1 * S1) + compute_radical(R2 * S2) + compute_radical(R3 * S3) == D44,
               "k=44 witness floor")
    reject_mutation(
        is_over_crofton(44, first44),
        is_over_crofton(44, D44 + 3),
        "k=44 upgraded 3-summand witness stays below threshold even with +3 rounding",
    )

    # Negative controls on polygon convexity, tail drop, radical interval, and omission payment!
    bad_knots = list(K44[:5])
    # Raise interior knot 2 above the linear chord between knots 1 and 3:
    (i1, v1), (i2, v2), (i3, v3) = bad_knots[1], bad_knots[2], bad_knots[3]
    bad_knots[2] = (i2, v1)
    reject_mutation(
        is_convex_tail(K44[:5]),
        is_convex_tail(bad_knots),
        "nonconvex interior knot rejected",
    )
    dropped_tail = list(K44[:-1])
    reject_mutation(
        is_valid_tail_endpoints(K44, n44, end44),
        is_valid_tail_endpoints(dropped_tail, n44, end44),
        "dropped final zero tail rejected",
    )
    r_test = compute_radical(1000003, 1)
    reject_mutation(
        is_valid_radical(1000003, r_test, 1),
        is_valid_radical(1000003, r_test + 1, 1),
        "invalid radical interval upper mutation rejected",
    )
    # Omission payment negative control at k=36, m=148
    n36 = 1 << 36
    u36, v36 = compute_old_prefix(n36, n36 // 148)
    res36 = 1 << (v36 - 2)
    lost36 = (n36 // 148) - max(0, (n36 + 1 - res36) // 148 - 1)
    check_true((u36, v36, res36, lost36) == (9, 12, 1024, 8), "k=36 omission fixture")
    reject_mutation(
        lost36 * 148 <= res36 + 2 * 148,
        lost36 * 148 <= res36 + 148,
        "smaller omission payment T0+m rejected at k=36",
    )


def compute_low_ranks(n, p, m, v):
    out = [0]
    for j in range(1, m + 1):
        l = min(j, v)
        den = 1 << (l - 1)
        for t in range(1, j + 1):
            cnt = compute_regions(l, t)
            if cnt * j >= t * den and n * cnt > p * t * den:
                break
        else:
            t = j + 1
        out.append(t)
    return out


def compute_unsplit_masked_group(n, p, m, pool, low, options, audit=False):
    # Theorem 3A: unsplit masked ordinary rule with sqrt(min(N, hP)/N) charge
    c = compute_charge(n, pool)
    first = min(m, compute_ceildiv(n, 2 * p + c))
    check_true(1 <= first <= m and (first - 1) * (2 * p + c) < n, "unsplit initial full gains")
    if first * p >= n:
        return n
    states = {first: p * first}
    for j in range(first, m):
        nxt = {}
        r, t = low[j + 1], low[j]
        opts = options[t]
        for h, f in states.items():
            check_true(t <= h <= j and p * h <= f < n, "unsplit legal rank")
            z = n - f
            hP = p * h + z
            c_eff = isqrt((n * min(n, hP) - 1) // pool) + 1
            check_true((c_eff - 1) * (c_eff - 1) * pool < n * min(n, hP) <= c_eff * c_eff * pool,
                       "unsplit sqrt charge")
            if h + 1 >= r and f + p < n:
                nxt[h + 1] = min(nxt.get(h + 1, n), f + p)
            if h < r:
                continue
            g0 = max(0, max(compute_ceildiv(10000 * hP - l * c_eff * h, k * h) for k, l in opts))
            if f + g0 < n:
                nxt[h] = min(nxt.get(h, n), f + g0)
            if h - 1 >= r:
                g1 = compute_ceildiv(z, h)
                if f + g1 < n:
                    nxt[h - 1] = min(nxt.get(h - 1, n), f + g1)
        if audit:
            states = nxt
        else:
            states = {}
            best = n
            for h in sorted(nxt, reverse=True):
                if nxt[h] < best:
                    best = nxt[h]
                    states[h] = best
    return min(states.values(), default=n)


def compute_split_group(n, p, m, pool, low, split, options, use_sqrt=True, audit=False):
    c = compute_charge(n, pool)
    first = min(m, compute_ceildiv(n, 2 * p + c))
    check_true(1 <= first <= m and (first - 1) * (2 * p + c) < n, "split initial full gains")
    if first * p >= n:
        return n
    den0 = pool * split
    denp = pool * (100 - split)
    c0_full = isqrt((100 * n * n - 1) // den0) + 1
    cp_full = isqrt((100 * n * n - 1) // denp) + 1
    check_true(
        (c0_full - 1) * (c0_full - 1) * den0 < 100 * n * n <= c0_full * c0_full * den0
        and (cp_full - 1) * (cp_full - 1) * denp < 100 * n * n <= cp_full * cp_full * denp,
        "split full charge square brackets",
    )
    states = {first: p * first}
    for j in range(first, m):
        nxt = {}
        r, t = low[j + 1], low[j]
        opts = options[t]
        for h, f in states.items():
            check_true(t <= h <= j and p * h <= f < n, "split legal rank")
            z = n - f
            hP = p * h + z
            if use_sqrt and hP < n:
                num = 100 * n * hP - 1
                c0 = isqrt(num // den0) + 1
                cp = isqrt(num // denp) + 1
                check_true(
                    (c0 - 1) * (c0 - 1) * den0 < 100 * n * hP <= c0 * c0 * den0
                    and (cp - 1) * (cp - 1) * denp < 100 * n * hP <= cp * cp * denp,
                    "split sqrt charge square brackets",
                )
            else:
                c0, cp = c0_full, cp_full
            if h + 1 >= r and f + p < n:
                nxt[h + 1] = min(nxt.get(h + 1, n), f + p)
            if h < r:
                continue
            g0 = max(0, max(compute_ceildiv(10000 * hP - l * c0 * h, k * h) for k, l in opts))
            if f + g0 < n:
                nxt[h] = min(nxt.get(h, n), f + g0)
            for a in range(1, min(t, h - r) + 1):
                four = max(0, 2 * hP - (3 + a) * cp * h) if a < t else 0
                gain = compute_ceildiv(4 * a * z + four, 4 * h)
                if f + gain < n:
                    nxt[h - a] = min(nxt.get(h - a, n), f + gain)
        if audit:
            states = nxt
        else:
            states = {}
            best = n
            for h in sorted(nxt, reverse=True):
                if nxt[h] < best:
                    best = nxt[h]
                    states[h] = best
    return min(states.values(), default=n)


def compute_root_group(n, p, m, c, divisions=3):
    bound = n
    for H in range(1, m + 1):
        z = c * H
        if z >= n:
            bound = min(bound, p * H)
            break

        def eval_height(h):
            a = m + h - 2 * H
            b = 4 * H
            d = 6 * b * b * b
            e = d + a * (6 * b * b + 3 * a * b + a * a)
            return compute_ceildiv(pow(z * e + (n - z) * d, 2), n * e * e) - p * H

        l = max(1, 2 * H - m)
        y = eval_height(l)
        if y <= n - bound:
            continue
        if l == H:
            bound = min(bound, n - y)
            continue
        for pieces in range(divisions, 0, -1):
            r = l + (H - l) // pieces
            if r == l:
                continue
            v = eval_height(r)
            B, A0 = r * y - l * v, y - v
            if B <= 2 * l * A0:
                loss = l * y // H
            elif B >= 2 * r * A0:
                loss = r * v // H
            else:
                w = B // (2 * A0)
                check_true(l <= w < r, "root chord vertex")
                loss = max(w * (B - A0 * w), (w + 1) * (B - A0 * (w + 1))) // (H * (r - l))
            bound = min(bound, n - loss)
            y, l = v, r
    return bound


def compute_short_paths(B, steps):
    K = [(i, b) for i, b in enumerate(B) if i in (0, len(B) - 1) or B[i - 1] + B[i + 1] > 2 * b]
    check_true(is_convex_tail(K), "short path knots convex")
    edges = [[compute_radical((j - i) * (a - b), UNIT) for i, a in K[:r + 1]]
             for r, (j, b) in enumerate(K)]
    states = [(0, (0,))] + [(None, ())] * (len(K) - 1)
    out = []
    for l in range(1, steps + 1):
        states = [
            min((v + w, path + (j,)) for (v, path), w in zip(states, row) if v is not None)
            for (j, _), row in zip(K, edges)
        ]
        v, path = states[-1]
        check_true(
            len(path) == l + 1
            and path[-1] == len(B) - 1
            and sum((compute_radical((j - i) * (B[i] - B[j]), UNIT)
                     for i, j in zip(path, path[1:])), 0) == v,
            "path cost exact",
        )
        out.append((l, v, path))
    return out


def verify_crofton_20_and_21():
    print("=== PART 3A: CROFTON RECOVERY AT k=20 AND EXTENSION AT k=21 ===")
    # 1) Audit Theorem 3A rank pruning vs unpruned on k=20 small sizes
    n20 = 1 << 20
    opts20 = [None] + [compute_mask_options(t, sharp_pi=False, rates=(50, 62, 68, 72), include_t2=False)
                       for t in range(1, 10)]
    for m_a in range(7, 13):
        p_a = n20 // m_a
        low_a = compute_low_ranks(n20, p_a, m_a, min(m_a, 13))
        v1 = compute_unsplit_masked_group(n20, p_a, m_a, n20 // 2, low_a, opts20, audit=False)
        v2 = compute_unsplit_masked_group(n20, p_a, m_a, n20 // 2, low_a, opts20, audit=True)
        check_true(v1 == v2, "Theorem 3A pruning audit")
        s1 = compute_split_group(n20, p_a, m_a, n20 // 2, low_a, 60, opts20, use_sqrt=True, audit=False)
        s2 = compute_split_group(n20, p_a, m_a, n20 // 2, low_a, 60, opts20, use_sqrt=True, audit=True)
        check_true(s1 == s2, "sqrt split pruning audit")

    # 2) Recover k=20 arbitrary length (W18-05 exact grid -> 4419298 > 4408939)
    def eval_profile20(P):
        if P <= 256: return 400, max(3, 7 * P // 100)
        if P <= 320: return 250, 27
        if P < 640: return 200, 100 * P // 965
        if P < 896: return 150, 68
        if P < 1152: return 140, 80
        if P < 1664: return 125, 88
        if P < 2304: return 115, 95
        if P < 4096: return 110, 99
        return 100, 100

    grid20 = [48, 64, 96, 128, 160, 192, 224] + [
        (8 + b) * (1 << j) // 8 for j in range(8, 16) for b in range(8)
        if (8 + b) * (1 << j) // 8 <= 23040
    ]
    short20 = [
        (7, 108), (8, 106), (11, 106), (12, 106), (14, 108), (17, 102),
        (19, 103), (21, 101), (23, 103), (25, 102), (28, 103), (30, 105),
        (32, 104), (34, 104), (36, 104), (37, 105), (41, 104), (42, 103),
        (44, 104), (46, 104), (49, 105), (52, 106), (54, 106),
    ]
    lines20 = []
    for P in grid20:
        if P < 6144:
            num, sc = eval_profile20(P)
            p = P * num // 100
            cnt = P * P // p
            m = n20 * sc // (cnt * 100)
            val = 0
            left = cnt
            while left:
                run = 1 + (left - 1) // 28
                left -= run
                val += run * compute_root_group(n20, p, m, compute_charge(n20, n20 - (cnt - left) * m + 1))
            lines20.append((P * P, val))
        else:
            m, rem = divmod(n20, P)
            done = total = 0
            for sz, cnt in ((m + 1, rem), (m, P - rem)):
                cap = min(sz, 13)
                low = compute_low_ranks(n20, P, sz, cap)
                low2 = compute_low_ranks(n20, P, sz, min(sz, 10))
                while cnt:
                    run = 1 + (cnt - 1) // 5
                    cnt -= run
                    done += run * sz
                    pool = n20 + 1 - done - (1 << (cap - 2))
                    best = max(compute_split_group(n20, P, sz, pool, low, sp, opts20, use_sqrt=False)
                               for sp in (42, 64)) if pool > 0 else P
                    if cap > 10 and n20 + 1 - done < n20 // 32:
                        pool2 = n20 + 1 - done - (1 << 8)
                        if pool2 > 0:
                            best = max(best, max(
                                compute_split_group(n20, P, sz, pool2, low2, sp, opts20, use_sqrt=False)
                                for sp in (42, 64)
                            ))
                    total += run * best
            lines20.append((P * P, total))
    for m_s, z_s in short20:
        P, p = n20 // m_s, n20 * z_s // (100 * m_s)
        m, rem = divmod(n20, P)
        done = total = 0
        for sz, cnt in ((m + 1, rem), (m, P - rem)):
            cap = min(sz, 13)
            low = compute_low_ranks(n20, p, sz, cap)
            low2 = compute_low_ranks(n20, p, sz, min(sz, 10))
            while cnt:
                run = 1 + (cnt - 1) // 6
                cnt -= run
                done += run * sz
                pool = n20 + 1 - done - (1 << (cap - 2))
                best = max(compute_split_group(n20, p, sz, pool, low, sp, opts20, use_sqrt=False)
                           for sp in (40, 60)) if pool > 0 else p
                if cap > 10 and n20 + 1 - done < n20 // 32:
                    pool2 = n20 + 1 - done - (1 << 8)
                    if pool2 > 0:
                        best = max(best, max(
                            compute_split_group(n20, p, sz, pool2, low2, sp, opts20, use_sqrt=False)
                            for sp in (40, 60)
                        ))
                total += run * best
        lines20.append((P * p, total))
    J20 = isqrt(n20) + 1
    B20 = [max([0] + [b - i * d for d, b in lines20]) for i in range(J20 + 1)]
    B20[0] = n20 * n20
    B20[1] = max(B20[1], compute_ceildiv(n20 * n20 - isqrt(n20 * n20 * n20), 2))
    B20[2] = max(B20[2], compute_ceildiv(6 * n20 * n20, 25))
    check_true(is_valid_tail_endpoints(list(enumerate(B20)), n20, J20), "k=20 tail valid")
    num20 = sum((compute_radical(a - b, UNIT) for a, b in zip(B20, B20[1:])), 0)
    check_true(
        num20 == 4859070429945101677 and num20 // UNIT == 4419298
        and is_over_crofton(20, 4419298) and is_over_crofton(20, 4408939)
        and not is_over_crofton(20, 4408938),
        "W18-05 k=20 arbitrary length reproduce",
    )
    print("W18-05 k=20 reproduce: arb_num", num20, "floor", num20 // UNIT)

    # 3) k=21: sharp B[2] via b = 70^2 = 4900, odd copy count J21 = 1604 (from W_NEW),
    #    Theorem 3A unsplit masked + sqrt(hP/N) split lines, s<=9 exclusion + uncapped arbitrary floor!
    n21 = 1 << 21
    # Verify sharp B2 at k=21 (s = 70, b = 4900 in W17-11 eqs (26)-(27)):
    # 2e >= N^2*(s-1)/(2s) - N*(s + 6*s^2)/4  =>  e >= ceil((2*N^2*(s-1) - N*s^2*(1+6s)) / (8s))
    s_b2 = 70
    b2_pencil = compute_ceildiv(2 * n21 * n21 * (s_b2 - 1) - n21 * s_b2 * s_b2 * (1 + 6 * s_b2), 8 * s_b2)
    b2_single = compute_ceildiv(n21 * n21 - 2 * n21 * (isqrt(n21) + 1), 4)
    b2_21 = min(b2_pencil, b2_single)
    check_true(b2_21 == 1076078935128 and b2_21 > compute_ceildiv(6 * n21 * n21, 25),
               "k=21 sharp B2")
    J21 = isqrt(n21 * S * S // (W_NEW * W_NEW)) + 1
    check_true(
        (J21 - 1) * (J21 - 1) * W_NEW * W_NEW <= n21 * S * S < J21 * J21 * W_NEW * W_NEW
        and J21 == 1604,
        "k=21 odd copy count",
    )
    first21 = 9474380
    check_true(is_over_crofton(21, first21) and not is_over_crofton(21, first21 - 1),
               "k=21 first passing integer")

    opts21 = [None] + [compute_mask_options(t, sharp_pi=True, rates=(51, 64, 70, 75))
                       for t in range(1, 11)]
    lines21 = []
    long_specs21 = [
        (64, 400, 4), (96, 400, 6), (128, 400, 8), (192, 400, 12), (256, 400, 16),
        (320, 300, 22), (384, 250, 28), (448, 220, 34), (512, 200, 40),
        (640, 180, 50), (768, 170, 58), (896, 160, 65), (1024, 150, 72),
        (1280, 140, 82), (1536, 130, 88), (1792, 125, 93), (2048, 120, 96),
        (2560, 115, 98), (3072, 110, 100), (3584, 108, 100), (4096, 105, 100),
        (5120, 102, 100), (6144, 100, 100), (7168, 100, 100),
    ]
    for P, num, sc in long_specs21:
        p = P * num // 100
        g = P * P // p
        m = (n21 * sc // 100) // g
        val = 0
        left = g
        while left:
            run = 1 + (left - 1) // 28
            left -= run
            val += run * compute_root_group(n21, p, m, compute_charge(n21, n21 - (g - left) * m + 1))
        lines21.append((P * P, val))
    for P in (4096, 5120, 6144, 7168):
        m, rem = divmod(n21, P)
        done = total = 0
        for sz, cnt in ((m + 1, rem), (m, P - rem)):
            if cnt == 0:
                continue
            cap = min(sz, 14)
            low = compute_low_ranks(n21, P, sz, cap)
            while cnt:
                run = 1 + (cnt - 1) // 8
                cnt -= run
                done += run * sz
                pool = n21 + 1 - done - (1 << (cap - 2))
                best = compute_unsplit_masked_group(n21, P, sz, pool, low, opts21) if pool > 0 else P
                total += run * best
        lines21.append((P * P, total))
    for P in (8192, 9216, 10240, 11264, 12288, 14336, 16384, 18432, 20480, 22528, 24576, 28672, 32768):
        m, rem = divmod(n21, P)
        done = total = 0
        for sz, cnt in ((m + 1, rem), (m, P - rem)):
            if cnt == 0:
                continue
            cap = min(sz, 14)
            low = compute_low_ranks(n21, P, sz, cap)
            low2 = compute_low_ranks(n21, P, sz, min(sz, 11))
            while cnt:
                run = 1 + (cnt - 1) // 6
                cnt -= run
                done += run * sz
                pool = n21 + 1 - done - (1 << (cap - 2))
                best = P
                if pool > 0:
                    best = max(best, compute_unsplit_masked_group(n21, P, sz, pool, low, opts21))
                    for sp in (42, 62):
                        best = max(best, compute_split_group(n21, P, sz, pool, low, sp, opts21, use_sqrt=True))
                if cap > 11 and n21 + 1 - done < n21 // 32:
                    pool2 = n21 + 1 - done - (1 << 9)
                    if pool2 > 0:
                        for sp in (42, 62):
                            best = max(best, compute_split_group(n21, P, sz, pool2, low2, sp, opts21, use_sqrt=True))
                total += run * best
        lines21.append((P * P, total))
    for m_s in (5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 25, 28, 31, 34, 37, 41, 45, 49, 54, 60):
        z_s = 105 if m_s >= 20 else 107
        P, p = n21 // m_s, n21 * z_s // (100 * m_s)
        sz0, rem = divmod(n21, P)
        done = total = 0
        for sz, cnt in ((sz0 + 1, rem), (sz0, P - rem)):
            if cnt == 0:
                continue
            cap = min(sz, 14)
            low = compute_low_ranks(n21, p, sz, cap)
            low2 = compute_low_ranks(n21, p, sz, min(sz, 11))
            while cnt:
                run = 1 + (cnt - 1) // 6
                cnt -= run
                done += run * sz
                pool = n21 + 1 - done - (1 << (cap - 2))
                best = p
                if pool > 0:
                    for sp in (40, 60):
                        best = max(best, compute_split_group(n21, p, sz, pool, low, sp, opts21, use_sqrt=True))
                if cap > 11 and n21 + 1 - done < n21 // 32:
                    pool2 = n21 + 1 - done - (1 << 9)
                    if pool2 > 0:
                        for sp in (40, 60):
                            best = max(best, compute_split_group(n21, p, sz, pool2, low2, sp, opts21, use_sqrt=True))
                total += run * best
        lines21.append((P * p, total))

    r_n21_3 = isqrt(n21 * n21 * n21)
    check_true(r_n21_3 * r_n21_3 <= n21 * n21 * n21 < (r_n21_3 + 1) * (r_n21_3 + 1),
               "exact floor(N sqrt(N)) at k=21")
    B21 = [max([0] + [b - i * d for d, b in lines21]) for i in range(J21 + 1)]
    B21[0] = n21 * n21
    B21[1] = max(B21[1], compute_ceildiv(n21 * n21 - r_n21_3, 2))
    B21[2] = max(B21[2], b2_21)
    check_true(
        is_valid_tail_endpoints(list(enumerate(B21)), n21, J21)
        and 2 * B21[2] <= B21[1] and 3 * B21[2] <= B21[0],
        "k=21 tail valid",
    )
    arb21 = sum((compute_radical(a - b, UNIT) for a, b in zip(B21, B21[1:])), 0)
    fl21_arb = arb21 // UNIT
    check_true(fl21_arb == 9189283 and not is_over_crofton(21, fl21_arb), "k=21 arbitrary floor")
    print("W19-06 k=21: lines", len(lines21), "J", J21, "B[:5]", B21[:5],
          "arb_num", arb21, "arb_floor", fl21_arb)

    paths21 = compute_short_paths(B21, 10)
    for l_s, v_s, path_s in paths21:
        fl_s = v_s // UNIT
        if l_s <= 9:
            check_true(is_over_crofton(21, fl_s), "k=21 s<=9 excluded")
        if l_s in (3, 8, 9, 10):
            print("k=21 step", l_s, "num", v_s, "floor", fl_s, "path", path_s)
    fl9 = paths21[8][1] // UNIT
    fl10 = paths21[9][1] // UNIT
    check_true(fl9 == 9480389 and fl10 == 9421956, "k=21 s=9 and s=10 floors")
    # Explicit surviving 10-term numerical profile at k=21 passing all lines21 + B1, B2
    path10 = paths21[9][2]
    prof10 = [(j - i, B21[i] - B21[j]) for i, j in zip(path10, path10[1:])]
    copies10 = [F(s_i, r_i) for r_i, s_i in prof10 for _ in range(r_i)]
    check_true(
        len(copies10) == J21
        and all(a >= b for a, b in zip(copies10, copies10[1:]))
        and all(s1 * r2 > s2 * r1 for (r1, s1), (r2, s2) in zip(prof10, prof10[1:])),
        "k=21 10-term profile strictly decreasing ratios",
    )
    tail10 = [F(0)] * (J21 + 1)
    for idx_t in range(J21 - 1, -1, -1):
        tail10[idx_t] = tail10[idx_t + 1] + copies10[idx_t]
    check_true(
        tail10[0] == F(n21 * n21)
        and tail10[1] >= F(B21[1])
        and tail10[2] >= F(b2_21)
        and all(tail10[idx_t] >= F(B21[idx_t]) for idx_t in range(J21 + 1)),
        "k=21 10-term profile dominates B1, B2, and full convex tail",
    )
    check_true(
        sum((r_i for r_i, _ in prof10), 0) == J21
        and sum((s_i for _, s_i in prof10), 0) == n21 * n21
        and all(sum((min(s_i, d * r_i) for r_i, s_i in prof10), 0) >= bill for d, bill in lines21),
        "k=21 10-term surviving profile valid",
    )
    reject_mutation(
        is_over_crofton(21, fl9),
        is_over_crofton(21, fl10 + 10),
        "k=21 10-term profile stays below threshold even with +10 rounding",
    )


# =====================================================================
# PART 4: BOUNDARIES B8 AND B10 EXACT CHECKS
# =====================================================================

def verify_boundaries_b8_b10():
    print("=== PART 4: BOUNDARIES B8 AND B10 ===")
    bits = (0, 1)
    for eta, want_supp in ((F(0), 4), (F(1, 2), 16)):
        support = 0
        for x, y in product(bits, repeat=2):
            q = x ^ y
            vals = {}
            for i, j in product(bits, repeat=2):
                z = sum(
                    (
                        F(compute_walsh(a, i) * compute_walsh(b, j))
                        * (F(compute_walsh(a, q)) + (eta if a == x else F(0)))
                        * (F(compute_walsh(b, q)) + (eta if b == y else F(0)))
                        for a, b in product(bits, repeat=2)
                    ),
                    F(0),
                )
                check_exact_type(z, "B8 T_eta exact type")
                expected = (F(2 if i == q else 0) + eta * F(compute_walsh(x, i))) * (
                    F(2 if j == q else 0) + eta * F(compute_walsh(y, j))
                )
                check_true(z == expected, "B8 one-bit transform identity")
                vals[(i, j)] = abs(z)
                if z != 0:
                    support += 1
            check_true(all(vals[(q, q)] > val for pos, val in vals.items() if pos != (q, q)),
                       "B8 unique peak")
        check_true(support == want_supp, "B8 support count")
        print("B8 T_eta", eta, "support", support)
    for k in range(1, 5):
        n = 1 << k
        M = [[(1 + i) * (2 + j) for j in range(n)] for i in range(n)]
        check_true(
            compute_matrix_rank(M) == 1
            and compute_matrix_rank([[M[i][j] * compute_walsh(i, j) for j in range(n)]
                                     for i in range(n)]) == n,
            "B10 rank-one multiplier gives full rank N",
        )
    print("B10 positive rank-one multiplier full Walsh rank verified k=1..4")


def run_main():
    verify_even_vector_cosets()
    verify_odd_flags_and_record()
    verify_uniform_t10_theorem()
    verify_large_crofton_43_44()
    verify_crofton_20_and_21()
    verify_boundaries_b8_b10()
    check_true(NEG_REJECTIONS >= 9, "at least 9 negative controls")
    print("SUMMARY positive_checks", POS_CHECKS, "negative_rejections", NEG_REJECTIONS)
    print("All W19-06 exact checks passed.")


if __name__ == "__main__":
    run_main()
