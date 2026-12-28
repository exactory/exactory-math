# WhSuperlinearSignRank (Lean 4 Formalization)

Lean toolchain: `leanprover/lean4:v4.35.0` with Mathlib `v4.35.0` (exact commit pinned in `lake-manifest.json`).
Total size: 6,978 lines across three proof modules plus the root import file (`WhSuperlinearSignRank.lean`).

## Build and Verification

```bash
lake exe cache get
lake build
```

All modules compile with zero `sorry`, zero `admit`, zero `native_decide`, and zero custom global `axiom` declarations. Every theorem depends strictly on Lean's three kernel axioms (`propext`, `Classical.choice`, `Quot.sound`). Deep analytic inputs from the paper (the pooled variational-cumulant `C`-threshold bound, the 3-angle 5-shell affine flag moment inequalities, and the Crofton linear-mask geometry) are packaged explicitly as Lean `structure`s so every deduction and certificate check is kernel-verified without global axioms.

## Module Inventory

1. `WhSuperlinearSignRank/PolyApproxSignRank.lean` (2,288 lines):
   - Exact pooled variational-cumulant charge-balance arithmetic, LP dual identity `P(alpha_u) - 52 = 5(alpha_c - 6) + 5(alpha_u - alpha_c - 2)`, uniqueness of `(6, 8, 2, 52)` (`joint_barrier_unique_det_optimum`), eight-row exponent ledger (`eight_row_exponent_ledger`), and Hilbert-space weighted atom deletion (`weighted_atom_deletion_with_linear_term`).
   - Unconditional real-analysis threshold inversions via `Real.rpow` and `Real.log`: `poly_approx_sign_rank_P52` (`K >= 10^{30000} -> r_K > 10^{-8} K^{1+1/52}/(ln K)^{5/52} > K^{1+1/53}`), `poly_approx_sign_rank_P72`, `poly_approx_sign_rank_P82`, and `effective_threshold_dominance_alpha_lt_1_82`.
   - Eckart-Young-Mirsky singular-value tail floor transfer under arbitrary positive diagonal row and column scalings (`walsh_singular_value_tail_floor_P52`).
   - Shifted de la Vallee Poussin monomial Walsh barrier (`l1_poly_approx_floor_from_dvp`, `monomial_walsh_barrier`) and nondegenerate affine sub-Hadamard pairing equivalence (`nondegenerate_pairing_iff_gram_isUnit`, `affine_subHadamard_diag_equiv`).
2. `WhSuperlinearSignRank/OddStrictSignRank.lean` (2,858 lines):
   - Odd-`k` strict sign-rank dual transfer (`odd_strict_sign_rank_w20_record`: `rank(X) > (40000 / 36071) sqrt(N) > 1.108924066 sqrt(N)`), exact dual slack positivity (`901771251 + 3749 = 901775000`), Machin `pi` enclosure, 5-shell cardinality and projection identities, and integer ceiling soundness bridges.
   - Even-`k` Schur-complement rank additivity over any field (`rank_fromBlocks_eq_add_schur`), matched-block rank floor `even_k_schur_rank_floor` (`r >= (3/2) T + 1` for even `k >= 4`, sharp `k2_sharp_rank_three`), `degree2_four_cycle_exclusion`, `cross_matching_six_cycle_exclusion`, and `different_shift_half_block_leakage`.
   - Parametrized explicit integer PSD separating family `W_4 = W_coupled` for all `h >= 2` (`T = 2^h`): exact rank `2^h + 1` (`w4Mat_rank_and_psd`), diagonal and matched-block strictness (`w4Mat_diag_and_w1_matched`), all `T(T-1)` four-quadrant strict averages (`w4Mat_w2_four_quadrant_sums_pos`), closed-form pivot inverse and determinant (`w4Pivot_invertible_and_det`), rank-1 zero-mean Schur complement with 4/6-cycle identities (`w4Schur_closed_form_and_properties`), and exact `T^2 / 2` unmatched Walsh sign failures (`w4Mat_unmatched_fails_half`).
3. `WhSuperlinearSignRank/CroftonAndBarriers.lean` (1,829 lines):
   - Concrete balanced 64-bucket unconditional disproof of Premise P over `GF(2^6)^2` (`concrete64_unconditional_disproof_premise_P`, `premise_P_param_suite_all_C`).
   - `P = 49000` cross-family inversion theorem (`cross_family_inversion_49000`, `half_49000_gt_50000`) and sharpness of the `1/2` floor factor.
   - Crofton masked inequality deductions (`crofton_thm3A_unsplit_mask_gain`, `gen3b_case2_deduction`, `gen3b_all_seven_certified`, `bernstein22_bilinear_lower_bound`, `sqrt_mul_concave`) and exact integer certificates for `k <= 20`, `k = 21` (`s <= 9` and `0.31%` `s = 10` gap), `k <= 43` (3-summand), and `k = 44` (`s = 1, 2` and depth-4 box ratio `2596 / 116403`).
