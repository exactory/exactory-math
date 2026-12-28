# WhPlanarPriceAmanoBreak (Lean 4 Formalization)

Lean toolchain: `leanprover/lean4:v4.35.0` with Mathlib `v4.35.0` (exact commit pinned in `lake-manifest.json`).
Total size: 7,250 lines across three proof modules plus the root import file (`WhPlanarPriceAmanoBreak.lean`).

## Build and Verification

```bash
lake exe cache get
lake build
```

All modules compile with zero `sorry`, zero `admit`, zero `native_decide`, and zero custom global `axiom` declarations. Every theorem depends strictly on Lean's three kernel axioms (`propext`, `Classical.choice`, `Quot.sound`). External inputs from the Euclidean spectral-price framework (OpenAI ETG/ATG) and finite contraction interfaces are packaged explicitly as Lean `structure`s (`U28ConstructiveWitness`, `CosineSevenFoldingWitness`).

## Module Inventory

1. `WhPlanarPriceAmanoBreak/AmanoBreakUpperBound.lean` (1,541 lines):
   - Exact calculus-based hyperbolic logarithm enclosures (`hypLogSum_le_log`, `log_le_hypLogSum_add_tail`), Amano barrier enclosure (`bStar_gt`, `bStar_lt`), and unconditional constructive slope certificates `betaSlope_28_p0_lt` (`< 2315141645 / 10^9`) and `betaSlope_28_p0_breaks_amano` (`< b_* - 5088 / 100000`).
   - Explicit quaternion `U = 28` recurrence matrix `K28`: `K28_mul_transpose`, `K28_add_transpose`, `K28_four_spin_quartic_identity`, exact Binet closed form, and unconditional exponent-span bound `expSpan_lt_eCap_mul_Q_pow`.
   - All-size `k >= 1` deterministic block decomposition (`exists_block_decomp`), half-bit shift-list and 4D probe-count bounds, certified additive remainder `remainder_const_lt_17`, small-`k` single-hub and two-hub envelopes, and headline theorem `all_size_amano_break_upper_bound`.
2. `WhPlanarPriceAmanoBreak/UniversalDetEntropyObstruction.lean` (3,735 lines):
   - Exact quartic binary KL lower bound (`klBin2_ge_quartic`), open-angle tangent envelope (`open_angle_cost_tangent_lb`), uniform scalar pressure floor (`scalarPressure_universal_lb`), and global proof `betaDetEntropy_gt_231507` (`beta(x, p) > 231507 / 100000`).
   - Orthogonal matrix theory, full Gram-Schmidt QR factorization (`exists_qr_of_det_ne_zero`, `qr_diag_le_col_norm`, `qr_prod_diag_eq_abs_det`), reverse-order conditional-entropy and variance chain rule over arbitrary correlated probability laws `Q` (`triangular_revelation_lb`), and finite/asymptotic obstruction `universal_det_entropy_asymptotic_obstruction`.
   - Full proof for all orthogonal-frame sequences `u_i in O(d)` (`B_frame_col_norm_sq_lt_one`, `B_frame_submatrix_abs_det`, `orthogonal_frame_beta_gt_231507`), concrete `U = 25` `(6, 5)` non-alternating unit shear exclusion (`u25_unit_shear_beta_gt_231507`), `c = 6` right shear difference-operator floor `betaDetEntropy_c6_shear_gt_24603` (`> 2.4603`), and exact multi-trial barriers `Tstar_four_eq_three` and `Tstar_five_eq_three`.
3. `WhPlanarPriceAmanoBreak/CosineSevenAndStructural.lean` (1,971 lines):
   - Minimal cubic `cubicSeven_lambdaSeven_eq_zero` (`8 cos^3(2 pi/7) + 4 cos^2(2 pi/7) - 4 cos(2 pi/7) - 1 = 0`), 16-digit enclosure `lambdaSeven_enclosure_16`, `lambdaSeven_gt_cGold`, and unrestricted `O(log_2 log_2 m)` transfer `cosineSeven_unrestricted_lower_bound` and `sigma2_lower_bound_of_pointwise_witness`.
   - Degree-1 2x2 block commutator recovery (`deg1_single_slice_recovery`) and symmetric trace-form Sylvester inertia (`traceForm_sylvester_pos_inertia`, `traceForm_sylvester_neg_inertia`, `single_sign_flip_shifts_inertia`).
   - Quantified `alpha < 1/82` and `alpha < 1/52` slow-window closing theorems (`b6_closing_forces_root_divergence` above `k >= 73984`).
   - Simultaneous low-rank escape (`low_rank_escape_drift_lt_two_pow_neg_26`), sharp `(s + 1)` and `(s + 2)` polynomial escape cutoffs (`translated_minor_escapes_at_rank_s_add_one`, `untranslated_all_ones_minor_escapes_at_rank_s_add_one`), and two-branch proof of `dZ0_sq_gt_x_div_133`.
