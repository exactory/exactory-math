import Mathlib.Analysis.Real.Sqrt
import Mathlib.Data.ZMod.Basic
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.LinearAlgebra.Matrix.SchurComplement
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.LinearAlgebra.Pi
import Mathlib.LinearAlgebra.Prod
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.LinearAlgebra.FiniteDimensional.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Odd-k Strict Sign-Rank Transfer, Even-k Schur Rank Floor, and Separating Family W4

This module formalizes the core unconditional theorems and algebraic witnesses from
W19-06 and W20-06:

1. **Odd-k strict sign-rank transfer and nested affine-flag LP dual core**:
   - Exact rational and real inequalities certifying
     `10^9 / 901775000 = 40000 / 36071 > 1.108924066`, the improvement over W19-06
     (`903072680`), the `3749` dual slack margin, the tight upper bound
     `707106782 / 10^9 > 1 / sqrt 2`, Machin's rational enclosure of `pi`, small odd
     cases (`k = 1, 3, 5, 7`, including a direct `2 x 2` determinant proof for `k = 1`),
     and the worst-cell `(0, 3, 5, 34)` ceiling bracket from W20-06.
   - Five-shell nested affine flag partition (`E, M, 1, 2a, 2b`), conditional
     expected-square nonnegativity on first-level cells (Proposition 2.1.1),
     convexity-based score-cap envelope, AM-GM weighted Frobenius pairing
     (Proposition 2.1.2), standard `<=` LP weak duality, exact integer-to-real ceiling
     soundness bridges, and `AffineFlagMomentWitness` yielding
     `rank > (40000 / 36071) * sqrt N > 1.108924066 * sqrt N`.

2. **Even-k Schur-complement rank floor and coupled 4/6-cycle obstructions**:
   - Guttman's exact Schur-complement rank additivity for block matrices over any field,
     shared-pivot rank bound `b0 + rank(S) <= r`, and rank-at-most-1 outer-product
     factorization.
   - Full proof of the even-k Schur-complement rank floor `r >= (3 / 2) * T + 1`
     (`2 * r >= 3 * T + 2`) for even `T >= 4` (`k >= 4` even) from a row-isotropic
     matched-block Schur witness, together with exact sharpness at `k = 2` (`r = 3`).
   - Exact elementary pivot-transition algebraic identities (Theorem 4.1), degree-2
     four-cycle block exclusion (Theorem 4.2), cross-matching six-cycle `F_2`-parity
     exclusion with zero-branching collapse (Theorem 4.3), and different-shift
     half-block leakage on `T^2 / 2` entries (Theorem 4.4).

3. **Explicit separating witness family `W4 = W_coupled`**:
   - Closed-form integer matrix construction over `F_2^h x F_2^h` for every `h >= 2`
     (`T = 2^h >= 4`, `N = T^2 = 2^(2h)`).
   - Explicit integer factorization `U * V` with inner dimension `T + 1`, symmetric
     positive semidefinite factorization `B * B^T`, exact rank `T + 1`, strict diagonal
     positivity (`>= T`), W1 pointwise matched-block signs, W2 all-`T(T-1)` strict
     four-quadrant sums, invertible block-mean pivot `M` with exact inverse and
     determinant `det(M) = (3T)^(T-1) * (3T + T * z_bar^2) > 0`, exact rank-1 Schur
     complement `S` with zero-mean block conservation and 4/6-cycle consistency, and
     exact failure of strict Walsh signs on `T^2 / 2` entries of every unmatched block.
-/

namespace WhSuperlinearSignRank.OddStrictSignRank

open scoped BigOperators Matrix

/-! ## Section 1: Exact Constants, Rational Bounds, Machin Enclosure, and Small Odd Cases -/

/-- Common integer scaling factor `S = 10^9` used across W19-06 and W20-06. -/
def scaleS : ℕ := 1000000000

/-- W19-06 certified reciprocal rank numerator `W_W19 = 903072680`. -/
def wW19 : ℕ := 903072680

/-- W19-06 pairing parameter `A_W19 = 391931740`. -/
def aW19 : ℕ := 391931740

/-- W19-06 worst row score across all 990 cells (`margin = 5`). -/
def wW19MaxScore : ℕ := 903072675

/-- W20-06 certified reciprocal rank numerator `W_NEW = 901775000`. -/
def wNew : ℕ := 901775000

/-- W20-06 pairing parameter `A_NEW = 398449692`. -/
def aNew : ℕ := 398449692

/-- W20-06 worst row score at cell `(0, 3, 5, 34)` across 1,248 cells (`margin = 3749`). -/
def wNewMaxScore : ℕ := 901771251

/-- Exact integer dual slack margin `W_NEW - 901771251 = 3749`. -/
def wNewDualMargin : ℕ := 3749

/-- Tight rational upper bound numerator `U_TIGHT = 707106782` for `10^9 / sqrt 2`. -/
def uTight : ℕ := 707106782

/-- Exact reduced rational form `10^9 / 901775000 = 40000 / 36071` over `ℝ`. -/
theorem wNew_ratio_eq :
    ((scaleS : ℝ) / (wNew : ℝ)) = (40000 : ℝ) / (36071 : ℝ) := by
  unfold scaleS wNew
  norm_num

/-- Exact decimal lower bound `40000 / 36071 > 1.108924066`. -/
theorem wNew_ratio_gt_decimal :
    (40000 : ℝ) / (36071 : ℝ) > (1.108924066 : ℝ) := by
  norm_num

/-- Combined W20-06 decimal lower bound `10^9 / 901775000 > 1.108924066`. -/
theorem wNew_scale_ratio_gt_decimal :
    ((scaleS : ℝ) / (wNew : ℝ)) > (1.108924066 : ℝ) := by
  rw [wNew_ratio_eq]
  exact wNew_ratio_gt_decimal

/-- W19-06 baseline decimal lower bound `10^9 / 903072680 > 1.107330586`. -/
theorem wW19_ratio_gt_decimal :
    ((scaleS : ℝ) / (wW19 : ℝ)) > (1.107330586 : ℝ) := by
  unfold scaleS wW19
  norm_num

/-- W20-06 strictly improves W19-06 by `1,297,680` scaled units. -/
theorem wNew_strictly_improves_wW19 :
    wW19 - wNew = 1297680 ∧ ((scaleS : ℝ) / (wNew : ℝ)) > ((scaleS : ℝ) / (wW19 : ℝ)) := by
  unfold scaleS wW19 wNew
  constructor
  · norm_num
  · norm_num

/-- Exact positivity and decomposition of the W20-06 dual slack margin `3749`. -/
theorem wNew_dual_slack_pos :
    wNewMaxScore + wNewDualMargin = wNew ∧
    0 < wNewDualMargin ∧
    ((wNewMaxScore : ℝ) / (scaleS : ℝ)) + ((wNewDualMargin : ℝ) / (scaleS : ℝ)) =
      ((wNew : ℝ) / (scaleS : ℝ)) := by
  unfold wNewMaxScore wNewDualMargin wNew scaleS
  refine ⟨by norm_num, by norm_num, by norm_num⟩

/-- Exact verification that `707106782 / 10^9 > 1 / sqrt 2`. -/
theorem uTight_gt_inv_sqrt_two :
    (1 : ℝ) / Real.sqrt 2 < (uTight : ℝ) / (scaleS : ℝ) := by
  have hsq2 : (0 : ℝ) < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
  rw [div_lt_div_iff₀ hsq2 (by unfold scaleS; norm_num)]
  have hmul : (scaleS : ℝ) ^ 2 < ((uTight : ℝ) * Real.sqrt 2) ^ 2 := by
    rw [mul_pow, Real.sq_sqrt (by norm_num)]
    unfold scaleS uTight
    norm_num
  have hnonneg : (0 : ℝ) ≤ (uTight : ℝ) * Real.sqrt 2 := by
    unfold uTight
    positivity
  nlinarith [sq_nonneg ((scaleS : ℝ) - (uTight : ℝ) * Real.sqrt 2)]

/-- Alternating Taylor partial sum of `arctan(1 / m)` with `n` terms. -/
def arctanInvPartial (m n : ℕ) : ℚ :=
  ∑ i ∈ Finset.range n, ((-1 : ℚ) ^ i) / (((2 * i + 1 : ℕ) : ℚ) * (m : ℚ) ^ (2 * i + 1))

/-- Machin lower rational truncation of `pi` used in W19-06 and W20-06. -/
def machinPiLo : ℚ :=
  16 * arctanInvPartial 5 8 - 4 * arctanInvPartial 239 7

/-- Machin upper rational truncation of `pi` used in W19-06 and W20-06. -/
def machinPiHi : ℚ :=
  16 * arctanInvPartial 5 7 - 4 * arctanInvPartial 239 8

/-- Exact rational verification of Machin's enclosure of `pi` from `verify_w20_lane06.py`. -/
theorem machin_pi_enclosure :
    (15707963 : ℚ) / 5000000 < machinPiLo ∧
    machinPiLo < machinPiHi ∧
    machinPiHi < (355 : ℚ) / 113 ∧
    (355 : ℚ) / 113 < (22 : ℚ) / 7 ∧
    (226 : ℚ) / 355 < 2 / machinPiHi := by
  unfold machinPiLo machinPiHi arctanInvPartial
  norm_num [Finset.sum_range_succ]

/-- Exact single-step ceiling bracket at W20-06 worst cell `(0, 3, 5, 34)`,
confirming both upper soundness and that inward floor rounding fails. -/
theorem w20_worst_cell_v_ceiling_bracket :
    let S : ℤ := 1000000000
    let W : ℤ := 901775000
    let A : ℤ := 398449692
    let U : ℤ := 707106782
    let c1 : ℤ := 181013310
    let c2a : ℤ := 182319311
    let c2b : ℤ := 182317858
    let e : ℤ := 1001111031
    let numV : ℤ := 4 * S * S * (W - A) + 4 * A * e * e + U * S * (2 * c1 + c2a + c2b)
    let denV : ℤ := 4 * S * W
    let V : ℤ := (numV + denV - 1) / denV
    denV * (V - 1) < numV ∧ numV ≤ denV * V ∧ (numV / denV) * denV < numV := by
  norm_num

/-- Helper converting a squared integer inequality into a strict `Real.sqrt` bound. -/
lemma gt_ratio_mul_sqrt_of_sq {r N : ℕ} {p q : ℕ} (hq : 0 < q)
    (hsq : N * p ^ 2 < r ^ 2 * q ^ 2) :
    ((p : ℝ) / (q : ℝ)) * Real.sqrt (N : ℝ) < (r : ℝ) := by
  have hqR : (0 : ℝ) < (q : ℝ) := Nat.cast_pos.mpr hq
  have hrR : (0 : ℝ) ≤ (r : ℝ) := Nat.cast_nonneg r
  have hsqR : ((p : ℝ) * Real.sqrt (N : ℝ)) ^ 2 < ((r : ℝ) * (q : ℝ)) ^ 2 := by
    rw [mul_pow, mul_pow, Real.sq_sqrt (Nat.cast_nonneg N)]
    have hcast : ((N * p ^ 2 : ℕ) : ℝ) < ((r ^ 2 * q ^ 2 : ℕ) : ℝ) := Nat.cast_lt.mpr hsq
    push_cast at hcast
    linarith
  have hlt : (p : ℝ) * Real.sqrt (N : ℝ) < (r : ℝ) * (q : ℝ) := by
    have h1 : (0 : ℝ) ≤ (p : ℝ) * Real.sqrt (N : ℝ) := by positivity
    have h2 : (0 : ℝ) ≤ (r : ℝ) * (q : ℝ) := by positivity
    nlinarith
  rw [div_mul_eq_mul_div, div_lt_iff₀ hqR]
  exact hlt

/-- Small odd integrality bounds for `k = 1, 3, 5, 7` (from `verify_w20_lane06.py`). -/
theorem small_odd_rank_bounds :
    ((40000 : ℝ) / 36071) * Real.sqrt (2 ^ 1 : ℕ) < (2 : ℝ) ∧
    ((40000 : ℝ) / 36071) * Real.sqrt (2 ^ 3 : ℕ) < (4 : ℝ) ∧
    ((40000 : ℝ) / 36071) * Real.sqrt (2 ^ 5 : ℕ) < (7 : ℝ) ∧
    ((40000 : ℝ) / 36071) * Real.sqrt (2 ^ 7 : ℕ) < (13 : ℝ) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · exact gt_ratio_mul_sqrt_of_sq (by norm_num) (by norm_num)
  · exact gt_ratio_mul_sqrt_of_sq (by norm_num) (by norm_num)
  · exact gt_ratio_mul_sqrt_of_sq (by norm_num) (by norm_num)
  · exact gt_ratio_mul_sqrt_of_sq (by norm_num) (by norm_num)

/-- Direct unconditional proof for `k = 1`: every `2 x 2` real matrix with strict
Walsh signs `H_1` has negative determinant, hence rank `2 > (40000 / 36071) * sqrt 2`. -/
theorem odd_strict_sign_rank_k1 (X : Matrix (Fin 2) (Fin 2) ℝ)
    (h00 : 0 < X 0 0) (h01 : 0 < X 0 1) (h10 : 0 < X 1 0) (h11 : X 1 1 < 0) :
    X.det < 0 ∧ X.rank = 2 ∧ ((40000 : ℝ) / 36071) * Real.sqrt 2 < (X.rank : ℝ) := by
  have hdet : X.det < 0 := by
    rw [Matrix.det_fin_two]
    nlinarith
  have hrank : X.rank = 2 := by
    have hne : X.det ≠ 0 := ne_of_lt hdet
    simpa using Matrix.rank_of_det_ne_zero hne
  refine ⟨hdet, hrank, ?_⟩
  rw [hrank]
  simpa using small_odd_rank_bounds.1

/-- Full-rank case for any odd `k >= 1`: if `rank(X) = 2^k`, then `rank(X) > (40000/36071) * sqrt(2^k)`. -/
theorem full_rank_gt_wNew_bound {k : ℕ} (hk : 1 ≤ k) :
    ((40000 : ℝ) / 36071) * Real.sqrt ((2 ^ k : ℕ) : ℝ) < ((2 ^ k : ℕ) : ℝ) := by
  have h2k : (2 : ℕ) ≤ 2 ^ k := by
    calc (2 : ℕ) = 2 ^ 1 := by norm_num
      _ ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) hk
  have hsq : (2 ^ k) * 40000 ^ 2 < (2 ^ k) ^ 2 * 36071 ^ 2 := by
    have hmul : (40000 ^ 2 : ℕ) < 2 * 36071 ^ 2 := by norm_num
    have hpos : 0 < 2 ^ k := by positivity
    calc (2 ^ k) * 40000 ^ 2
        < (2 ^ k) * (2 * 36071 ^ 2) := Nat.mul_lt_mul_of_pos_left hmul hpos
      _ ≤ (2 ^ k) * ((2 ^ k) * 36071 ^ 2) := by
            gcongr
      _ = (2 ^ k) ^ 2 * 36071 ^ 2 := by ring
  exact gt_ratio_mul_sqrt_of_sq (by norm_num) hsq

/-! ## Section 2: Five-Shell Affine Flag Partition and Odd-k Dual LP Transfer -/

/-- The five disjoint shells of the three-level nested affine flag
`F_{h-2} ⊆ F_{h-1} ⊆ F_h ⊆ F_{h+1} ⊆ F_2^k` for odd `k = 2h + 1 >= 5`. -/
inductive FlagShell : Type
  | E | M | s1 | s2a | s2b
  deriving DecidableEq, Repr

instance : Fintype FlagShell where
  elems := {.E, .M, .s1, .s2a, .s2b}
  complete := by
    intro s
    cases s <;> decide

/-- Expansion of a finite sum over the five flag shells. -/
lemma sum_flagShell {α : Type*} [AddCommMonoid α] (f : FlagShell → α) :
    ∑ s : FlagShell, f s = f .E + f .M + f .s1 + f .s2a + f .s2b := by
  change ({FlagShell.E, .M, .s1, .s2a, .s2b} : Finset FlagShell).sum f = _
  simp [add_assoc]

/-- Relative shell weights inside `M = 2^h` for the three fee-bearing shells `1, 2a, 2b`. -/
noncomputable def shellWeight : FlagShell → ℝ
  | .E => 0
  | .M => 0
  | .s1 => 1 / 2
  | .s2a => 1 / 4
  | .s2b => 1 / 4

/-- Helper identity `2^n = 2 * 2^(n - 1)` for `1 <= n`. -/
lemma pow_two_succ_pred {n : ℕ} (hn : 1 ≤ n) : 2 ^ n = 2 * 2 ^ (n - 1) := by
  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le' hn
  simp [pow_succ, mul_comm]

/-- Helper identity `2^n = 4 * 2^(n - 2)` for `2 <= n`. -/
lemma pow_two_sub_two {n : ℕ} (hn : 2 ≤ n) : 2 ^ n = 4 * 2 ^ (n - 2) := by
  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le' hn
  simp [pow_add, mul_comm]

/-- Exact integer cardinality of each shell for odd `k = 2h + 1` (`h >= 2`). -/
def fiveShellCard (h : ℕ) : FlagShell → ℕ
  | .E => 2 ^ (2 * h + 1) - 2 * 2 ^ h
  | .M => 2 ^ h
  | .s1 => 2 ^ (h - 1)
  | .s2a => 2 ^ (h - 2)
  | .s2b => 2 ^ (h - 2)

/-- Exact five-shell cardinality sum (`= 2^(2h+1)`) and 5-shell to 4-shell projection
(`|2a| + |2b| = |1| = M/2`) for all `h >= 2`. -/
theorem fiveShellCard_sum_and_projection {h : ℕ} (hh : 2 ≤ h) :
    (∑ s : FlagShell, fiveShellCard h s = 2 ^ (2 * h + 1)) ∧
    (fiveShellCard h .s2a + fiveShellCard h .s2b = 2 ^ (h - 1)) ∧
    (∀ s : FlagShell, 0 < fiveShellCard h s) := by
  have hm1 : 2 ^ (h - 1) = 2 * 2 ^ (h - 2) := pow_two_succ_pred (by omega)
  have hm : 2 ^ h = 2 * 2 ^ (h - 1) := pow_two_succ_pred (by omega)
  have hle : 2 * 2 ^ h < 2 ^ (2 * h + 1) := by
    have hpow : 2 * 2 ^ h = 2 ^ (h + 1) := by rw [pow_succ, mul_comm]
    rw [hpow]
    exact Nat.pow_lt_pow_right (by norm_num) (by omega)
  refine ⟨?_, ?_, ?_⟩
  · rw [sum_flagShell]
    simp only [fiveShellCard]
    omega
  · simp only [fiveShellCard]
    omega
  · intro s
    cases s <;> simp only [fiveShellCard]
    · omega
    · positivity
    · positivity
    · positivity
    · positivity

/-- Proposition 2.1 Item 1: conditional expected-square nonnegativity on any first-level
cell with balanced parity indicator `Z ∈ {+1, -1}` (`∑ Z = 0`) and real scores `x`. -/
theorem conditional_expected_square_nonneg {ι : Type*} [Fintype ι] [Nonempty ι]
    (Z x : ι → ℝ) (hZ_mean : ∑ i : ι, Z i = 0) (c0 c1 : ℝ) :
    let n : ℝ := (Fintype.card ι : ℝ)
    let μx : ℝ := (∑ i : ι, x i) / n
    let varZ : ℝ := (∑ i : ι, (Z i) ^ 2) / n
    let covZx : ℝ := (∑ i : ι, Z i * (x i - μx)) / n
    let varX : ℝ := (∑ i : ι, (x i - μx) ^ 2) / n
    0 ≤ c0 ^ 2 * varZ + 2 * c0 * c1 * covZx + c1 ^ 2 * varX := by
  intro n μx varZ covZx varX
  have hn : 0 < n := Nat.cast_pos.mpr Fintype.card_pos
  have hident :
      c0 ^ 2 * varZ + 2 * c0 * c1 * covZx + c1 ^ 2 * varX =
      (∑ i : ι, (c0 * Z i + c1 * (x i - μx)) ^ 2) / n := by
    have hsum :
        ∑ i : ι, (c0 * Z i + c1 * (x i - μx)) ^ 2 =
        c0 ^ 2 * (∑ i : ι, (Z i) ^ 2) +
        2 * c0 * c1 * (∑ i : ι, Z i * (x i - μx)) +
        c1 ^ 2 * (∑ i : ι, (x i - μx) ^ 2) := by
      have hterm : ∀ i : ι, (c0 * Z i + c1 * (x i - μx)) ^ 2 =
          c0 ^ 2 * (Z i) ^ 2 + 2 * c0 * c1 * (Z i * (x i - μx)) +
          c1 ^ 2 * (x i - μx) ^ 2 := fun i => by ring
      simp_rw [hterm, Finset.sum_add_distrib, ← Finset.mul_sum]
    simp only [varZ, covZx, varX, hsum]
    field_simp [ne_of_gt hn]
  rw [hident]
  have _ := hZ_mean
  exact div_nonneg (Finset.sum_nonneg fun i _ => sq_nonneg _) (le_of_lt hn)

/-- Convexity and affine-envelope score-cap lemma from W20-06 Section 3:
for `v >= 0`, `b + c >= 0`, and `0 <= x <= u`, checking the quadratic inequality at
the upper endpoint `u` implies it at every `x ∈ [0, u]`. -/
theorem convex_quadratic_cap_of_endpoint {v d e b c u x : ℝ}
    (hv : 0 ≤ v) (hbc : 0 ≤ b + c) (hx0 : 0 ≤ x) (hxu : x ≤ u)
    (hend : v * u ^ 2 - d * e * u ≤ b + c) :
    v * x ^ 2 - d * e * x ≤ b + c := by
  by_cases hu : u = 0
  · subst hu
    have hx : x = 0 := le_antisymm hxu hx0
    subst hx
    simpa using hbc
  · have hu_pos : 0 < u := lt_of_le_of_ne (le_trans hx0 hxu) (Ne.symm hu)
    set t : ℝ := x / u
    have ht0 : 0 ≤ t := div_nonneg hx0 (le_of_lt hu_pos)
    have ht1 : t ≤ 1 := (div_le_one hu_pos).mpr hxu
    have hxt : x = t * u := (div_mul_cancel₀ x (ne_of_gt hu_pos)).symm
    have ht_sq : t ^ 2 ≤ t := by nlinarith
    have h1 : v * x ^ 2 - d * e * x ≤ t * (v * u ^ 2 - d * e * u) := by
      rw [hxt]
      have hterm : v * (t * u) ^ 2 ≤ v * (t * u ^ 2) := by
        have : (t * u) ^ 2 ≤ t * u ^ 2 := by nlinarith [sq_nonneg u]
        exact mul_le_mul_of_nonneg_left this hv
      linarith
    have h2 : t * (v * u ^ 2 - d * e * u) ≤ t * (b + c) :=
      mul_le_mul_of_nonneg_left hend ht0
    have h3 : t * (b + c) ≤ b + c := by nlinarith
    linarith

/-- Proposition 2.1 Item 2 (AM-GM weighted Frobenius pairing core):
for `a > 0` and real `A, B`, `A * B <= A^2 / (4 * a) + a * B^2`. -/
theorem weighted_frobenius_am_gm {a A B : ℝ} (ha : 0 < a) :
    A * B ≤ A ^ 2 / (4 * a) + a * B ^ 2 := by
  have hsq : 0 ≤ (A - 2 * a * B) ^ 2 := sq_nonneg _
  have hdiv : 0 ≤ (A - 2 * a * B) ^ 2 / (4 * a) := div_nonneg hsq (by positivity)
  have heq : (A - 2 * a * B) ^ 2 / (4 * a) = A ^ 2 / (4 * a) + a * B ^ 2 - A * B := by
    field_simp [ne_of_gt ha]
    ring
  linarith

/-- Standard `<=` primal-dual LP weak duality theorem (matching `is_valid_standard_lp_dual`
in `verify_w20_lane06.py`): if `x >= 0`, `A *ᵥ x <= b`, `y >= 0`, `Aᵀ *ᵥ y >= c`,
and `b ⬝ᵥ y < target`, then `c ⬝ᵥ x < target`. -/
theorem standard_lp_weak_duality {ι κ : Type*} [Fintype ι] [Fintype κ]
    (A : Matrix ι κ ℝ) (b : ι → ℝ) (c : κ → ℝ) (x : κ → ℝ) (y : ι → ℝ) (target : ℝ)
    (hx : ∀ j, 0 ≤ x j) (hprimal : ∀ i, (A *ᵥ x) i ≤ b i)
    (hy : ∀ i, 0 ≤ y i) (hdual : ∀ j, c j ≤ (Aᵀ *ᵥ y) j)
    (hobj : dotProduct b y < target) :
    dotProduct c x < target := by
  have h1 : dotProduct c x ≤ dotProduct (Aᵀ *ᵥ y) x := by
    simp only [dotProduct]
    exact Finset.sum_le_sum fun j _ => mul_le_mul_of_nonneg_right (hdual j) (hx j)
  have h2 : dotProduct (Aᵀ *ᵥ y) x = dotProduct y (A *ᵥ x) := by
    simp only [dotProduct, Matrix.mulVec, Matrix.transpose_apply]
    simp_rw [Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
    ring
  have h3 : dotProduct y (A *ᵥ x) ≤ dotProduct b y := by
    simp only [dotProduct]
    refine Finset.sum_le_sum fun i _ => ?_
    rw [mul_comm (b i) (y i)]
    exact mul_le_mul_of_nonneg_left (hprimal i) (hy i)
  linarith

/-- Packaged three-angle five-shell nested affine-flag moment and dual LP certificate
from W20-06 Sections 2 and 3. Any odd-`k` realization with cell partition `Cell`
admitting such a witness satisfies `rank > (1 / w0) * sqrt N`. -/
structure AffineFlagMomentWitness (Cell : Type*) [Fintype Cell] where
  /-- Matrix dimension `N = 2^k`. -/
  N : ℕ
  /-- Realization rank `r = rank(X)`. -/
  r : ℕ
  hN_pos : 0 < N
  hr_pos : 0 < r
  /-- Target reciprocal rank ratio `w0 = W / S`. -/
  w0 : ℝ
  /-- AM-GM pairing parameter `a = A / S`. -/
  a : ℝ
  /-- Tight upper bound `mu_u = U_TIGHT / S > 1 / sqrt 2`. -/
  mu_u : ℝ
  /-- Strict positive dual slack margin (in W20-06, `3749 / 10^9`). -/
  margin : ℝ
  hw0_pos : 0 < w0
  ha_pos : 0 < a
  hmargin_pos : 0 < margin
  /-- Row and column cell probability marginals. -/
  p : Cell → ℝ
  q : Cell → ℝ
  hp_nonneg : ∀ σ, 0 ≤ p σ
  hq_nonneg : ∀ τ, 0 ≤ q τ
  hp_sum : ∑ σ : Cell, p σ = 1
  hq_sum : ∑ τ : Cell, q τ = 1
  /-- `N * T`-normalized empirical moments `m1`, `m2` and shell-pair masses `muNT`. -/
  m1 : Cell → FlagShell → Cell → FlagShell → ℝ
  m2 : Cell → FlagShell → Cell → FlagShell → ℝ
  muNT : Cell → FlagShell → Cell → FlagShell → ℝ
  /-- Row-isotropy second-moment identity (`w = sqrt N / r`). -/
  h_isotropy : ∀ τ, ∑ σ : Cell, ∑ s : FlagShell, ∑ t : FlagShell, m2 σ s τ t =
    (Real.sqrt (N : ℝ) / (r : ℝ)) * q τ
  /-- Row shell marginal bounds `sum_{τ, t} muNT(σ, s; τ, t) <= mu_u * w_s * p(σ)` for fee shells. -/
  h_row_shell : ∀ σ (s : FlagShell), s ≠ .E → s ≠ .M →
    ∑ τ : Cell, ∑ t : FlagShell, muNT σ s τ t ≤ mu_u * shellWeight s * p σ
  /-- Column shell marginal bounds `sum_{σ, s} muNT(σ, s; τ, t) <= mu_u * w_t * q(τ)` for fee shells. -/
  h_col_shell : ∀ τ (t : FlagShell), t ≠ .E → t ≠ .M →
    ∑ σ : Cell, ∑ s : FlagShell, muNT σ s τ t ≤ mu_u * shellWeight t * q τ
  /-- Column dual multipliers `v`, positive weights `e`, and nonnegative shell fees `c`. -/
  v : Cell → ℝ
  e : Cell → ℝ
  c : Cell → FlagShell → ℝ
  hv_pos : ∀ τ, 0 < v τ
  he_pos : ∀ τ, 0 < e τ
  hc_nonneg : ∀ τ t, 0 ≤ c τ t
  hc_E : ∀ τ, c τ .E = 0
  hc_M : ∀ τ, c τ .M = 0
  /-- Row dual slopes `d` and nonnegative shell fees `b`. -/
  d : Cell → ℝ
  b : Cell → FlagShell → ℝ
  hd_nonneg : ∀ σ, 0 ≤ d σ
  hb_nonneg : ∀ σ s, 0 ≤ b σ s
  hb_E : ∀ σ, b σ .E = 0
  hb_M : ∀ σ, b σ .M = 0
  /-- Weighted Frobenius-Cauchy-Schwarz pairing (Proposition 2.1 Item 2 divided by `N * T`). -/
  h_pairing :
    ∑ σ : Cell, ∑ s : FlagShell, ∑ τ : Cell, ∑ t : FlagShell, d σ * e τ * m1 σ s τ t ≤
    ∑ σ : Cell, (d σ ^ 2 / (4 * a)) * p σ + ∑ τ : Cell, (a * e τ ^ 2) * q τ
  /-- Pointwise score-cap moment inequalities across all cell-shell pairs. -/
  h_pointwise : ∀ σ s τ t,
    v τ * m2 σ s τ t - d σ * e τ * m1 σ s τ t ≤ (b σ s + c τ t) * muNT σ s τ t
  /-- Column balance inequality enforced by single-step exact ceiling `V_τ`. -/
  h_col_balance : ∀ τ,
    w0 - a ≤ w0 * v τ - a * e τ ^ 2 -
      (mu_u / 4) * (2 * c τ .s1 + c τ .s2a + c τ .s2b)
  /-- Row dual score bound with strict positive slack `margin`. -/
  h_row_score : ∀ σ,
    a + d σ ^ 2 / (4 * a) + (mu_u / 4) * (2 * b σ .s1 + b σ .s2a + b σ .s2b) ≤
      w0 - margin

/-- Core odd-`k` strict sign-rank transfer theorem: any realization satisfying the
five-shell affine-flag moment and dual LP inequalities obeys `rank > (1 / w0) * sqrt N`. -/
theorem odd_strict_sign_rank_of_affine_flag_witness {Cell : Type*} [Fintype Cell]
    (W : AffineFlagMomentWitness Cell) :
    Real.sqrt (W.N : ℝ) / (W.r : ℝ) < W.w0 ∧
    (1 / W.w0) * Real.sqrt (W.N : ℝ) < (W.r : ℝ) := by
  set w : ℝ := Real.sqrt (W.N : ℝ) / (W.r : ℝ)
  have hw_lt : w < W.w0 := by
    by_contra hge
    push Not at hge
    -- Sum the pointwise score-cap inequality over all (σ, s, τ, t).
    have hsum_pt :
        ∑ σ : Cell, ∑ s : FlagShell, ∑ τ : Cell, ∑ t : FlagShell,
          (W.v τ * W.m2 σ s τ t - W.d σ * W.e τ * W.m1 σ s τ t) ≤
        ∑ σ : Cell, ∑ s : FlagShell, ∑ τ : Cell, ∑ t : FlagShell,
          (W.b σ s + W.c τ t) * W.muNT σ s τ t := by
      refine Finset.sum_le_sum fun σ _ => Finset.sum_le_sum fun s _ =>
        Finset.sum_le_sum fun τ _ => Finset.sum_le_sum fun t _ => W.h_pointwise σ s τ t
    -- Split the LHS into the m2 term and the m1 term.
    have hlhs_split :
        ∑ σ : Cell, ∑ s : FlagShell, ∑ τ : Cell, ∑ t : FlagShell,
          (W.v τ * W.m2 σ s τ t - W.d σ * W.e τ * W.m1 σ s τ t) =
        (∑ τ : Cell, W.v τ * (∑ σ : Cell, ∑ s : FlagShell, ∑ t : FlagShell, W.m2 σ s τ t)) -
        (∑ σ : Cell, ∑ s : FlagShell, ∑ τ : Cell, ∑ t : FlagShell,
          W.d σ * W.e τ * W.m1 σ s τ t) := by
      simp_rw [Finset.sum_sub_distrib]
      congr 1
      calc ∑ σ : Cell, ∑ s : FlagShell, ∑ τ : Cell, ∑ t : FlagShell, W.v τ * W.m2 σ s τ t
          = ∑ σ : Cell, ∑ τ : Cell, ∑ s : FlagShell, ∑ t : FlagShell, W.v τ * W.m2 σ s τ t := by
              refine Finset.sum_congr rfl fun σ _ => ?_
              rw [Finset.sum_comm]
        _ = ∑ τ : Cell, ∑ σ : Cell, ∑ s : FlagShell, ∑ t : FlagShell, W.v τ * W.m2 σ s τ t := by
              rw [Finset.sum_comm]
        _ = ∑ τ : Cell, W.v τ * (∑ σ : Cell, ∑ s : FlagShell, ∑ t : FlagShell, W.m2 σ s τ t) := by
              refine Finset.sum_congr rfl fun τ _ => ?_
              simp_rw [Finset.mul_sum]
    -- Apply row isotropy and `w >= W.w0`.
    have hm2_ge :
        ∑ τ : Cell, W.w0 * W.v τ * W.q τ ≤
        ∑ τ : Cell, W.v τ * (∑ σ : Cell, ∑ s : FlagShell, ∑ t : FlagShell, W.m2 σ s τ t) := by
      refine Finset.sum_le_sum fun τ _ => ?_
      rw [W.h_isotropy τ]
      have h1 : W.w0 * (W.v τ * W.q τ) ≤ w * (W.v τ * W.q τ) :=
        mul_le_mul_of_nonneg_right hge (mul_nonneg (le_of_lt (W.hv_pos τ)) (W.hq_nonneg τ))
      linarith
    -- Split the RHS into row-fee and column-fee sums.
    have hrhs_split :
        ∑ σ : Cell, ∑ s : FlagShell, ∑ τ : Cell, ∑ t : FlagShell,
          (W.b σ s + W.c τ t) * W.muNT σ s τ t =
        (∑ σ : Cell, ∑ s : FlagShell, W.b σ s * (∑ τ : Cell, ∑ t : FlagShell, W.muNT σ s τ t)) +
        (∑ τ : Cell, ∑ t : FlagShell, W.c τ t * (∑ σ : Cell, ∑ s : FlagShell, W.muNT σ s τ t)) := by
      simp_rw [add_mul, Finset.sum_add_distrib]
      congr 1
      · refine Finset.sum_congr rfl fun σ _ => Finset.sum_congr rfl fun s _ => ?_
        simp_rw [Finset.mul_sum]
      · calc ∑ σ : Cell, ∑ s : FlagShell, ∑ τ : Cell, ∑ t : FlagShell, W.c τ t * W.muNT σ s τ t
            = ∑ σ : Cell, ∑ τ : Cell, ∑ s : FlagShell, ∑ t : FlagShell, W.c τ t * W.muNT σ s τ t := by
                refine Finset.sum_congr rfl fun σ _ => ?_
                rw [Finset.sum_comm]
          _ = ∑ τ : Cell, ∑ σ : Cell, ∑ s : FlagShell, ∑ t : FlagShell, W.c τ t * W.muNT σ s τ t := by
                rw [Finset.sum_comm]
          _ = ∑ τ : Cell, ∑ σ : Cell, ∑ t : FlagShell, ∑ s : FlagShell, W.c τ t * W.muNT σ s τ t := by
                refine Finset.sum_congr rfl fun τ _ => Finset.sum_congr rfl fun σ _ => ?_
                rw [Finset.sum_comm]
          _ = ∑ τ : Cell, ∑ t : FlagShell, ∑ σ : Cell, ∑ s : FlagShell, W.c τ t * W.muNT σ s τ t := by
                refine Finset.sum_congr rfl fun τ _ => ?_
                rw [Finset.sum_comm]
          _ = ∑ τ : Cell, ∑ t : FlagShell, W.c τ t * (∑ σ : Cell, ∑ s : FlagShell, W.muNT σ s τ t) := by
                refine Finset.sum_congr rfl fun τ _ => Finset.sum_congr rfl fun t _ => ?_
                simp_rw [Finset.mul_sum]
    -- Bound row-fee sum using shell marginals.
    have hrow_fee :
        ∑ σ : Cell, ∑ s : FlagShell, W.b σ s * (∑ τ : Cell, ∑ t : FlagShell, W.muNT σ s τ t) ≤
        ∑ σ : Cell, (W.mu_u / 4) * (2 * W.b σ .s1 + W.b σ .s2a + W.b σ .s2b) * W.p σ := by
      refine Finset.sum_le_sum fun σ _ => ?_
      rw [sum_flagShell, W.hb_E σ, W.hb_M σ]
      simp only [zero_mul, zero_add]
      have h1 := mul_le_mul_of_nonneg_left
        (W.h_row_shell σ .s1 (by decide) (by decide)) (W.hb_nonneg σ .s1)
      have h2a := mul_le_mul_of_nonneg_left
        (W.h_row_shell σ .s2a (by decide) (by decide)) (W.hb_nonneg σ .s2a)
      have h2b := mul_le_mul_of_nonneg_left
        (W.h_row_shell σ .s2b (by decide) (by decide)) (W.hb_nonneg σ .s2b)
      simp only [shellWeight] at h1 h2a h2b
      linarith
    -- Bound column-fee sum using shell marginals.
    have hcol_fee :
        ∑ τ : Cell, ∑ t : FlagShell, W.c τ t * (∑ σ : Cell, ∑ s : FlagShell, W.muNT σ s τ t) ≤
        ∑ τ : Cell, (W.mu_u / 4) * (2 * W.c τ .s1 + W.c τ .s2a + W.c τ .s2b) * W.q τ := by
      refine Finset.sum_le_sum fun τ _ => ?_
      rw [sum_flagShell, W.hc_E τ, W.hc_M τ]
      simp only [zero_mul, zero_add]
      have h1 := mul_le_mul_of_nonneg_left
        (W.h_col_shell τ .s1 (by decide) (by decide)) (W.hc_nonneg τ .s1)
      have h2a := mul_le_mul_of_nonneg_left
        (W.h_col_shell τ .s2a (by decide) (by decide)) (W.hc_nonneg τ .s2a)
      have h2b := mul_le_mul_of_nonneg_left
        (W.h_col_shell τ .s2b (by decide) (by decide)) (W.hc_nonneg τ .s2b)
      simp only [shellWeight] at h1 h2a h2b
      linarith
    -- Combine into column balance <= row score balance.
    have hcomb :
        ∑ τ : Cell, (W.w0 * W.v τ - W.a * W.e τ ^ 2 -
          (W.mu_u / 4) * (2 * W.c τ .s1 + W.c τ .s2a + W.c τ .s2b)) * W.q τ ≤
        ∑ σ : Cell, (W.d σ ^ 2 / (4 * W.a) +
          (W.mu_u / 4) * (2 * W.b σ .s1 + W.b σ .s2a + W.b σ .s2b)) * W.p σ := by
      have hmain :
          (∑ τ : Cell, W.w0 * W.v τ * W.q τ) -
          (∑ σ : Cell, (W.d σ ^ 2 / (4 * W.a)) * W.p σ + ∑ τ : Cell, (W.a * W.e τ ^ 2) * W.q τ) ≤
          (∑ σ : Cell, (W.mu_u / 4) * (2 * W.b σ .s1 + W.b σ .s2a + W.b σ .s2b) * W.p σ) +
          (∑ τ : Cell, (W.mu_u / 4) * (2 * W.c τ .s1 + W.c τ .s2a + W.c τ .s2b) * W.q τ) := by
        linarith [hsum_pt, hlhs_split, hm2_ge, W.h_pairing, hrhs_split, hrow_fee, hcol_fee]
      have hl :
          ∑ τ : Cell, (W.w0 * W.v τ - W.a * W.e τ ^ 2 -
            (W.mu_u / 4) * (2 * W.c τ .s1 + W.c τ .s2a + W.c τ .s2b)) * W.q τ =
          (∑ τ : Cell, W.w0 * W.v τ * W.q τ) -
          (∑ τ : Cell, (W.a * W.e τ ^ 2) * W.q τ) -
          (∑ τ : Cell, (W.mu_u / 4) * (2 * W.c τ .s1 + W.c τ .s2a + W.c τ .s2b) * W.q τ) := by
        simp_rw [sub_mul, Finset.sum_sub_distrib]
      have hr :
          ∑ σ : Cell, (W.d σ ^ 2 / (4 * W.a) +
            (W.mu_u / 4) * (2 * W.b σ .s1 + W.b σ .s2a + W.b σ .s2b)) * W.p σ =
          (∑ σ : Cell, (W.d σ ^ 2 / (4 * W.a)) * W.p σ) +
          (∑ σ : Cell, (W.mu_u / 4) * (2 * W.b σ .s1 + W.b σ .s2a + W.b σ .s2b) * W.p σ) := by
        simp_rw [add_mul, Finset.sum_add_distrib]
      linarith
    -- Lower bound LHS by `w0 - a` using `h_col_balance` and `hq_sum`.
    have hlhs_lb : W.w0 - W.a ≤
        ∑ τ : Cell, (W.w0 * W.v τ - W.a * W.e τ ^ 2 -
          (W.mu_u / 4) * (2 * W.c τ .s1 + W.c τ .s2a + W.c τ .s2b)) * W.q τ := by
      calc W.w0 - W.a = (W.w0 - W.a) * (∑ τ : Cell, W.q τ) := by rw [W.hq_sum, mul_one]
        _ = ∑ τ : Cell, (W.w0 - W.a) * W.q τ := by rw [Finset.mul_sum]
        _ ≤ _ := Finset.sum_le_sum fun τ _ =>
              mul_le_mul_of_nonneg_right (W.h_col_balance τ) (W.hq_nonneg τ)
    -- Upper bound RHS by `w0 - a - margin` using `h_row_score` and `hp_sum`.
    have hrhs_ub :
        ∑ σ : Cell, (W.d σ ^ 2 / (4 * W.a) +
          (W.mu_u / 4) * (2 * W.b σ .s1 + W.b σ .s2a + W.b σ .s2b)) * W.p σ ≤
        W.w0 - W.a - W.margin := by
      calc _ ≤ ∑ σ : Cell, (W.w0 - W.a - W.margin) * W.p σ := by
                refine Finset.sum_le_sum fun σ _ =>
                  mul_le_mul_of_nonneg_right ?_ (W.hp_nonneg σ)
                linarith [W.h_row_score σ]
        _ = (W.w0 - W.a - W.margin) * (∑ σ : Cell, W.p σ) := by rw [← Finset.mul_sum]
        _ = W.w0 - W.a - W.margin := by rw [W.hp_sum, mul_one]
    linarith [W.hmargin_pos]
  refine ⟨hw_lt, ?_⟩
  have hrR : (0 : ℝ) < (W.r : ℝ) := Nat.cast_pos.mpr W.hr_pos
  have h1 : Real.sqrt (W.N : ℝ) < W.w0 * (W.r : ℝ) := (div_lt_iff₀ hrR).mp hw_lt
  rw [one_div_mul_eq_div, div_lt_iff₀ W.hw0_pos]
  linarith

/-- Specialized W20-06 odd-`k` strict sign-rank record corollary:
any affine-flag moment witness at `w0 = 901775000 / 10^9` implies
`rank > (40000 / 36071) * sqrt N > 1.108924066 * sqrt N`. -/
theorem odd_strict_sign_rank_w20_record {Cell : Type*} [Fintype Cell]
    (W : AffineFlagMomentWitness Cell)
    (hw0 : W.w0 = (wNew : ℝ) / (scaleS : ℝ)) :
    ((40000 : ℝ) / (36071 : ℝ)) * Real.sqrt (W.N : ℝ) < (W.r : ℝ) ∧
    (1.108924066 : ℝ) * Real.sqrt (W.N : ℝ) < (W.r : ℝ) := by
  have h := (odd_strict_sign_rank_of_affine_flag_witness W).2
  have hinv : 1 / W.w0 = (40000 : ℝ) / (36071 : ℝ) := by
    rw [hw0, one_div_div, wNew_ratio_eq]
  rw [hinv] at h
  refine ⟨h, ?_⟩
  have hsqrt_pos : 0 < Real.sqrt (W.N : ℝ) := Real.sqrt_pos.mpr (Nat.cast_pos.mpr W.hN_pos)
  have hdec : (1.108924066 : ℝ) * Real.sqrt (W.N : ℝ) <
      ((40000 : ℝ) / (36071 : ℝ)) * Real.sqrt (W.N : ℝ) :=
    mul_lt_mul_of_pos_right wNew_ratio_gt_decimal hsqrt_pos
  linarith

/-- Integer-to-real soundness bridge for the single-step W20-06 column ceiling `V_τ`. -/
theorem int_column_balance_of_ceildiv {S W A U E C1 C2a C2b V : ℤ}
    (hS : 0 < S) (hW : 0 < W)
    (hceil : 4 * S * S * (W - A) + 4 * A * E * E + U * S * (2 * C1 + C2a + C2b) ≤
      4 * S * W * V) :
    ((W : ℝ) / S) - ((A : ℝ) / S) ≤
      ((W : ℝ) / S) * ((V : ℝ) / S) - ((A : ℝ) / S) * ((E : ℝ) / S) ^ 2 -
      (((U : ℝ) / S) / 4) * (2 * ((C1 : ℝ) / S) + ((C2a : ℝ) / S) + ((C2b : ℝ) / S)) := by
  have hSR : (0 : ℝ) < (S : ℝ) := Int.cast_pos.mpr hS
  have hWR : (0 : ℝ) < (W : ℝ) := Int.cast_pos.mpr hW
  have hcast :
      (4 : ℝ) * S * S * (W - A) + 4 * A * E * E + U * S * (2 * C1 + C2a + C2b) ≤
        4 * S * W * V := by
    exact_mod_cast hceil
  have hden : (0 : ℝ) < 4 * (S : ℝ) ^ 3 := by positivity
  have hdiv := div_le_div_of_nonneg_right hcast (le_of_lt hden)
  have hlhs :
      ((4 : ℝ) * S * S * (W - A) + 4 * A * E * E + U * S * (2 * C1 + C2a + C2b)) / (4 * (S : ℝ) ^ 3) =
      ((W : ℝ) / S - (A : ℝ) / S) + ((A : ℝ) / S) * ((E : ℝ) / S) ^ 2 +
      (((U : ℝ) / S) / 4) * (2 * ((C1 : ℝ) / S) + ((C2a : ℝ) / S) + ((C2b : ℝ) / S)) := by
    field_simp [ne_of_gt hSR]
  have hrhs :
      ((4 : ℝ) * S * W * V) / (4 * (S : ℝ) ^ 3) = ((W : ℝ) / S) * ((V : ℝ) / S) := by
    field_simp [ne_of_gt hSR]
  linarith

/-- Integer-to-real soundness bridge for the W20-06 row dual score ceiling bound
with exact strict slack `3749 / 10^9`. -/
theorem int_row_score_of_ceildiv {D B1 B2a B2b qD qB : ℤ}
    (hqD : D * D ≤ 4 * (aNew : ℤ) * qD)
    (hqB : (uTight : ℤ) * (2 * B1 + B2a + B2b) ≤ 4 * (scaleS : ℤ) * qB)
    (hscore : (aNew : ℤ) + qD + qB ≤ (wNewMaxScore : ℤ)) :
    ((aNew : ℝ) / (scaleS : ℝ)) +
      ((D : ℝ) / (scaleS : ℝ)) ^ 2 / (4 * ((aNew : ℝ) / (scaleS : ℝ))) +
      (((uTight : ℝ) / (scaleS : ℝ)) / 4) *
        (2 * ((B1 : ℝ) / (scaleS : ℝ)) + ((B2a : ℝ) / (scaleS : ℝ)) + ((B2b : ℝ) / (scaleS : ℝ))) ≤
      ((wNew : ℝ) / (scaleS : ℝ)) - ((wNewDualMargin : ℝ) / (scaleS : ℝ)) := by
  have hS : (0 : ℝ) < (scaleS : ℝ) := by unfold scaleS; norm_num
  have hA : (0 : ℝ) < (aNew : ℝ) := by unfold aNew; norm_num
  have hqD_R : (D : ℝ) * (D : ℝ) ≤ 4 * (aNew : ℝ) * (qD : ℝ) := by exact_mod_cast hqD
  have hqB_R : (uTight : ℝ) * (2 * (B1 : ℝ) + (B2a : ℝ) + (B2b : ℝ)) ≤
      4 * (scaleS : ℝ) * (qB : ℝ) := by exact_mod_cast hqB
  have hscore_R : (aNew : ℝ) + (qD : ℝ) + (qB : ℝ) ≤ (wNewMaxScore : ℝ) := by
    exact_mod_cast hscore
  have h1 : ((D : ℝ) / (scaleS : ℝ)) ^ 2 / (4 * ((aNew : ℝ) / (scaleS : ℝ))) ≤
      (qD : ℝ) / (scaleS : ℝ) := by
    have h4a : (0 : ℝ) < 4 * (aNew : ℝ) * (scaleS : ℝ) := by positivity
    have heq : ((D : ℝ) / (scaleS : ℝ)) ^ 2 / (4 * ((aNew : ℝ) / (scaleS : ℝ))) =
        ((D : ℝ) * (D : ℝ)) / (4 * (aNew : ℝ) * (scaleS : ℝ)) := by
      field_simp [ne_of_gt hS, ne_of_gt hA]
    rw [heq, div_le_div_iff₀ h4a hS]
    nlinarith
  have h2 : (((uTight : ℝ) / (scaleS : ℝ)) / 4) *
      (2 * ((B1 : ℝ) / (scaleS : ℝ)) + ((B2a : ℝ) / (scaleS : ℝ)) + ((B2b : ℝ) / (scaleS : ℝ))) ≤
      (qB : ℝ) / (scaleS : ℝ) := by
    have h4s : (0 : ℝ) < 4 * (scaleS : ℝ) ^ 2 := by positivity
    have heq : (((uTight : ℝ) / (scaleS : ℝ)) / 4) *
        (2 * ((B1 : ℝ) / (scaleS : ℝ)) + ((B2a : ℝ) / (scaleS : ℝ)) + ((B2b : ℝ) / (scaleS : ℝ))) =
        ((uTight : ℝ) * (2 * (B1 : ℝ) + (B2a : ℝ) + (B2b : ℝ))) / (4 * (scaleS : ℝ) ^ 2) := by
      field_simp [ne_of_gt hS]
    rw [heq, div_le_div_iff₀ h4s hS]
    nlinarith
  have h3 : ((aNew : ℝ) + (qD : ℝ) + (qB : ℝ)) / (scaleS : ℝ) ≤
      (wNewMaxScore : ℝ) / (scaleS : ℝ) :=
    div_le_div_of_nonneg_right hscore_R (le_of_lt hS)
  have h4 := wNew_dual_slack_pos.2.2
  linarith [add_div (aNew : ℝ) (qD : ℝ) (scaleS : ℝ),
    add_div ((aNew : ℝ) + (qD : ℝ)) (qB : ℝ) (scaleS : ℝ)]

/-- Integer-to-real soundness bridge for every one of the 38,937,600 W20-06 endpoint checks:
`U_cap * (V * U_cap - D * E) <= (C + B) * S^2` implies the pointwise quadratic bound
for all real scores `x ∈ [0, U_cap / S]`. -/
theorem int_endpoint_implies_convex_cap {S Ucap V D E B C : ℤ} {x : ℝ}
    (hS : 0 < S) (hV : 0 ≤ V) (hB : 0 ≤ B) (hC : 0 ≤ C)
    (hx0 : 0 ≤ x) (hxu : x ≤ (Ucap : ℝ) / (S : ℝ))
    (hend : Ucap * (V * Ucap - D * E) ≤ (C + B) * S * S) :
    ((V : ℝ) / S) * x ^ 2 - ((D : ℝ) / S) * ((E : ℝ) / S) * x ≤
      ((B : ℝ) / S) + ((C : ℝ) / S) := by
  have hSR : (0 : ℝ) < (S : ℝ) := Int.cast_pos.mpr hS
  have hVR : (0 : ℝ) ≤ (V : ℝ) / S := div_nonneg (by exact_mod_cast hV) (le_of_lt hSR)
  have hBCR : (0 : ℝ) ≤ (B : ℝ) / S + (C : ℝ) / S :=
    add_nonneg (div_nonneg (by exact_mod_cast hB) (le_of_lt hSR))
      (div_nonneg (by exact_mod_cast hC) (le_of_lt hSR))
  have hendR : (Ucap : ℝ) * ((V : ℝ) * Ucap - (D : ℝ) * E) ≤ ((C : ℝ) + B) * S * S := by
    exact_mod_cast hend
  have hend_scaled :
      ((V : ℝ) / S) * ((Ucap : ℝ) / S) ^ 2 - ((D : ℝ) / S) * ((E : ℝ) / S) * ((Ucap : ℝ) / S) ≤
        ((B : ℝ) / S) + ((C : ℝ) / S) := by
    have hS3 : (0 : ℝ) < (S : ℝ) ^ 3 := by positivity
    have hdiv := div_le_div_of_nonneg_right hendR (le_of_lt hS3)
    have hl :
        ((Ucap : ℝ) * ((V : ℝ) * Ucap - (D : ℝ) * E)) / (S : ℝ) ^ 3 =
        ((V : ℝ) / S) * ((Ucap : ℝ) / S) ^ 2 -
          ((D : ℝ) / S) * ((E : ℝ) / S) * ((Ucap : ℝ) / S) := by
      field_simp [ne_of_gt hSR]
    have hr :
        (((C : ℝ) + B) * S * S) / (S : ℝ) ^ 3 = ((B : ℝ) / S) + ((C : ℝ) / S) := by
      field_simp [ne_of_gt hSR]
      ring
    linarith
  exact convex_quadratic_cap_of_endpoint hVR hBCR hx0 hxu hend_scaled

/-! ## Section 3: Guttman's Schur-Complement Rank Additivity and Even-k Rank Floor -/

section SchurRankAdditivity

variable {K : Type*} [Field K]

/-- Linear equivalence between `↥(p.prod q)` and `↥p × ↥q` for submodules. -/
private def submoduleProdEquiv {M N : Type*} [AddCommGroup M] [Module K M]
    [AddCommGroup N] [Module K N] (p : Submodule K M) (q : Submodule K N) :
    ↥(p.prod q) ≃ₗ[K] ↥p × ↥q where
  toFun x := (⟨x.1.1, x.2.1⟩, ⟨x.1.2, x.2.2⟩)
  invFun y := ⟨(y.1.1, y.2.1), y.1.2, y.2.2⟩
  map_add' _ _ := rfl
  map_smul' _ _ := rfl
  left_inv _ := rfl
  right_inv _ := rfl

/-- Rank of a block-diagonal matrix `fromBlocks A 0 0 D` equals `A.rank + D.rank`. -/
theorem rank_fromBlocks_zero_zero {m n : Type*} [Fintype m] [Fintype n]
    (A : Matrix m m K) (D : Matrix n n K) :
    (Matrix.fromBlocks A 0 0 D).rank = A.rank + D.rank := by
  classical
  let e : (m ⊕ n → K) ≃ₗ[K] (m → K) × (n → K) :=
    LinearEquiv.sumArrowLequivProdArrow m n K K
  have hcomp :
      e.toLinearMap.comp ((Matrix.fromBlocks A 0 0 D).mulVecLin.comp e.symm.toLinearMap) =
      LinearMap.prodMap A.mulVecLin D.mulVecLin := by
    refine LinearMap.ext fun ⟨u, v⟩ => Prod.ext (funext fun i => ?_) (funext fun j => ?_)
    · simp only [LinearMap.comp_apply, LinearEquiv.coe_coe, Matrix.mulVecLin_apply,
        LinearMap.prodMap_apply, e, LinearEquiv.sumArrowLequivProdArrow_apply_fst]
      simp [Matrix.mulVec, dotProduct, Fintype.sum_sum_type,
        LinearEquiv.sumArrowLequivProdArrow_symm_apply_inl,
        LinearEquiv.sumArrowLequivProdArrow_symm_apply_inr]
    · simp only [LinearMap.comp_apply, LinearEquiv.coe_coe, Matrix.mulVecLin_apply,
        LinearMap.prodMap_apply, e, LinearEquiv.sumArrowLequivProdArrow_apply_snd]
      simp [Matrix.mulVec, dotProduct, Fintype.sum_sum_type,
        LinearEquiv.sumArrowLequivProdArrow_symm_apply_inl,
        LinearEquiv.sumArrowLequivProdArrow_symm_apply_inr]
  have hrange :
      Module.finrank K (LinearMap.range (Matrix.fromBlocks A 0 0 D).mulVecLin) =
      Module.finrank K (LinearMap.range (LinearMap.prodMap A.mulVecLin D.mulVecLin)) := by
    rw [← hcomp, LinearMap.range_comp, LinearMap.range_comp, LinearEquiv.range,
      Submodule.map_top, LinearEquiv.finrank_map_eq]
  rw [Matrix.rank, hrange, LinearMap.range_prodMap,
    (submoduleProdEquiv (LinearMap.range A.mulVecLin) (LinearMap.range D.mulVecLin)).finrank_eq,
    Module.finrank_prod, Matrix.rank, Matrix.rank]

/-- Guttman's exact Schur-complement rank additivity theorem over any field `K`:
if `A` is invertible, then `rank (fromBlocks A B C D) = |m| + rank (D - C * A⁻¹ * B)`. -/
theorem rank_fromBlocks_eq_add_schur {m n : Type*} [Fintype m] [Fintype n]
    [DecidableEq m] [DecidableEq n]
    (A : Matrix m m K) (B : Matrix m n K) (C : Matrix n m K) (D : Matrix n n K)
    (hA : IsUnit A.det) :
    (Matrix.fromBlocks A B C D).rank = Fintype.card m + (D - C * A⁻¹ * B).rank := by
  let L : Matrix (m ⊕ n) (m ⊕ n) K := Matrix.fromBlocks 1 0 (-(C * A⁻¹)) 1
  let R : Matrix (m ⊕ n) (m ⊕ n) K := Matrix.fromBlocks 1 (-(A⁻¹ * B)) 0 1
  have hLdet : IsUnit L.det := by
    simp [L]
  have hRdet : IsUnit R.det := by
    simp [R]
  have hfac : L * Matrix.fromBlocks A B C D * R =
      Matrix.fromBlocks A 0 0 (D - C * A⁻¹ * B) := by
    have hLmul : L * Matrix.fromBlocks A B C D =
        Matrix.fromBlocks A B 0 (D - C * A⁻¹ * B) := by
      simp only [L, Matrix.fromBlocks_multiply, Matrix.one_mul, Matrix.zero_mul,
        add_zero, Matrix.neg_mul, Matrix.mul_assoc]
      congr 1
      · rw [Matrix.nonsing_inv_mul _ hA, Matrix.mul_one, neg_add_cancel]
      · rw [sub_eq_add_neg, add_comm]
    rw [hLmul]
    simp only [R, Matrix.fromBlocks_multiply, Matrix.mul_one, Matrix.mul_zero,
      Matrix.zero_mul, add_zero, Matrix.mul_neg, ← Matrix.mul_assoc]
    congr 1
    · rw [Matrix.mul_nonsing_inv _ hA, Matrix.one_mul, neg_add_cancel]
    · simp
  have hrank_eq :
      (Matrix.fromBlocks A B C D).rank = (Matrix.fromBlocks A 0 0 (D - C * A⁻¹ * B)).rank := by
    rw [← hfac, Matrix.rank_mul_eq_left_of_isUnit_det R _ hRdet,
      Matrix.rank_mul_eq_right_of_isUnit_det L _ hLdet]
  rw [hrank_eq, rank_fromBlocks_zero_zero,
    Matrix.rank_of_isUnit A ((Matrix.isUnit_iff_isUnit_det A).mpr hA)]

/-- Shared-pivot Schur rank bound (W19-06 Theorem 2.3 and W20-06 Section 4):
if `X = U * Vᵀ` has rank at most `r` (factored through `Fin r`) and `M = Ubar * Vbarᵀ`
is an invertible `m x m` pivot, then `|m| + rank(U * Vᵀ - (U * Vbarᵀ) * M⁻¹ * (Ubar * Vᵀ)) <= r`. -/
theorem shared_pivot_schur_rank_bound {m n : Type*} [Fintype m] [Fintype n]
    [DecidableEq m] [DecidableEq n] {r : ℕ}
    (Ubar : Matrix m (Fin r) K) (Vbar : Matrix m (Fin r) K)
    (U : Matrix n (Fin r) K) (V : Matrix n (Fin r) K)
    (hM : IsUnit (Ubar * Vbarᵀ).det) :
    Fintype.card m +
      (U * Vᵀ - (U * Vbarᵀ) * (Ubar * Vbarᵀ)⁻¹ * (Ubar * Vᵀ)).rank ≤ r := by
  let P : Matrix (m ⊕ n) (Fin r) K := Matrix.of (Sum.elim Ubar U)
  let Q : Matrix (m ⊕ n) (Fin r) K := Matrix.of (Sum.elim Vbar V)
  have hblk : Matrix.fromBlocks (Ubar * Vbarᵀ) (Ubar * Vᵀ) (U * Vbarᵀ) (U * Vᵀ) = P * Qᵀ := by
    ext i j
    cases i <;> cases j <;> simp [P, Q, Matrix.mul_apply, Matrix.fromBlocks, Sum.elim]
  have hle : (Matrix.fromBlocks (Ubar * Vbarᵀ) (Ubar * Vᵀ) (U * Vbarᵀ) (U * Vᵀ)).rank ≤ r := by
    rw [hblk]
    calc (P * Qᵀ).rank ≤ P.rank := Matrix.rank_mul_le_left P Qᵀ
      _ ≤ Fintype.card (Fin r) := Matrix.rank_le_card_width P
      _ = r := Fintype.card_fin r
  rwa [rank_fromBlocks_eq_add_schur _ _ _ _ hM] at hle

/-- Every matrix over a field of rank at most `1` factors as an outer product `vecMulVec p q`. -/
theorem exists_vecMulVec_of_rank_le_one {m n : Type*} [Fintype m] [Fintype n]
    (S : Matrix m n K) (hr : S.rank ≤ 1) :
    ∃ (p : m → K) (q : n → K), S = Matrix.vecMulVec p q := by
  classical
  by_cases h0 : S = 0
  · refine ⟨0, 0, ?_⟩
    ext i j
    simp [h0, Matrix.vecMulVec]
  · have hex : ∃ j0 : n, S.col j0 ≠ 0 := by
      by_contra hall
      push Not at hall
      apply h0
      ext i j
      exact congr_fun (hall j) i
    obtain ⟨j0, hj0⟩ := hex
    let p : m → K := S.col j0
    have hp_mem : p ∈ LinearMap.range S.mulVecLin := by
      refine ⟨Pi.single j0 1, ?_⟩
      ext i
      simp [p, Matrix.mulVec, dotProduct, Matrix.col_apply, Pi.single_apply]
    have hle : K ∙ p ≤ LinearMap.range S.mulVecLin :=
      Submodule.span_singleton_le_iff_mem _ _ |>.mpr hp_mem
    have hspan_dim : Module.finrank K (K ∙ p) = 1 := finrank_span_singleton hj0
    have hrange_dim : Module.finrank K (LinearMap.range S.mulVecLin) = 1 := by
      have hge : 1 ≤ Module.finrank K (LinearMap.range S.mulVecLin) := by
        rw [← hspan_dim]
        exact Submodule.finrank_mono hle
      exact le_antisymm hr hge
    have heq_sub : K ∙ p = LinearMap.range S.mulVecLin :=
      Submodule.eq_of_le_of_finrank_eq hle (by rw [hspan_dim, hrange_dim])
    have hcol : ∀ j : n, ∃ c : K, c • p = S.col j := by
      intro j
      have hmem : S.col j ∈ LinearMap.range S.mulVecLin := by
        refine ⟨Pi.single j 1, ?_⟩
        ext i
        simp [Matrix.mulVec, dotProduct, Matrix.col_apply, Pi.single_apply]
      rw [← heq_sub, Submodule.mem_span_singleton] at hmem
      exact hmem
    choose q hq using hcol
    refine ⟨p, q, ?_⟩
    ext i j
    have hij := congr_fun (hq j) i
    simp only [Pi.smul_apply, smul_eq_mul, Matrix.col_apply] at hij
    simp only [Matrix.vecMulVec_apply]
    rw [← hij, mul_comm]

end SchurRankAdditivity

/-! ### Even-k Matched-Block Schur-Complement Rank Floor `r >= (3 / 2) * T + 1` -/

/-- Elementary Cauchy-Schwarz inequality for `dotProduct` on `Fin s → ℝ`. -/
lemma dotProduct_sq_le {s : ℕ} (u v : Fin s → ℝ) :
    (dotProduct u v) ^ 2 ≤ (dotProduct u u) * (dotProduct v v) := by
  have hnonneg :
      0 ≤ ∑ a : Fin s, ∑ b : Fin s, (u a * v b - u b * v a) ^ 2 :=
    Finset.sum_nonneg fun a _ => Finset.sum_nonneg fun b _ => sq_nonneg _
  have hexp :
      ∑ a : Fin s, ∑ b : Fin s, (u a * v b - u b * v a) ^ 2 =
      2 * ((dotProduct u u) * (dotProduct v v) - (dotProduct u v) ^ 2) := by
    simp only [dotProduct]
    have h1 :
        ∑ a : Fin s, ∑ b : Fin s, (u a * v b - u b * v a) ^ 2 =
        (∑ a : Fin s, ∑ b : Fin s, (u a * u a) * (v b * v b)) -
        2 * (∑ a : Fin s, ∑ b : Fin s, (u a * v a) * (u b * v b)) +
        (∑ a : Fin s, ∑ b : Fin s, (u b * u b) * (v a * v a)) := by
      have hterm : ∀ a b : Fin s, (u a * v b - u b * v a) ^ 2 =
          (u a * u a) * (v b * v b) - 2 * ((u a * v a) * (u b * v b)) +
          (u b * u b) * (v a * v a) := fun a b => by ring
      simp_rw [hterm, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
    have ha :
        ∑ a : Fin s, ∑ b : Fin s, (u a * u a) * (v b * v b) =
        (∑ a : Fin s, u a * u a) * (∑ b : Fin s, v b * v b) := by
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun a _ => by rw [Finset.mul_sum]
    have hb :
        ∑ a : Fin s, ∑ b : Fin s, (u b * u b) * (v a * v a) =
        (∑ a : Fin s, u a * u a) * (∑ b : Fin s, v b * v b) := by
      rw [Finset.sum_comm, Finset.sum_mul]
      refine Finset.sum_congr rfl fun b _ => by rw [Finset.mul_sum]
    have hc :
        ∑ a : Fin s, ∑ b : Fin s, (u a * v a) * (u b * v b) =
        (∑ a : Fin s, u a * v a) ^ 2 := by
      rw [sq, Finset.sum_mul]
      refine Finset.sum_congr rfl fun a _ => by rw [Finset.mul_sum]
    rw [h1, ha, hb, hc]
    ring
  linarith

/-- Equality case of Cauchy-Schwarz for unit vectors in `Fin s → ℝ`:
if `u ⬝ᵥ u = 1`, `v ⬝ᵥ v = 1`, and `(u ⬝ᵥ v)^2 = 1`, then `u = (u ⬝ᵥ v) • v`. -/
lemma eq_smul_of_unit_dotProduct_sq_eq_one {s : ℕ} {u v : Fin s → ℝ}
    (hu : dotProduct u u = 1) (hv : dotProduct v v = 1)
    (huv : (dotProduct u v) ^ 2 = 1) :
    u = (dotProduct u v) • v := by
  let c : ℝ := dotProduct u v
  let w : Fin s → ℝ := u - c • v
  have hw_dot : dotProduct w w = 0 := by
    have hexp : dotProduct w w =
        dotProduct u u - 2 * c * dotProduct u v + c ^ 2 * dotProduct v v := by
      simp only [w, dotProduct, Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
      have : ∀ a : Fin s, (u a - c * v a) * (u a - c * v a) =
          u a * u a - 2 * c * (u a * v a) + c ^ 2 * (v a * v a) := fun a => by ring
      simp_rw [this, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
    rw [hexp, hu, hv]
    have hc2 : c ^ 2 = 1 := huv
    have hcc : c * dotProduct u v = c ^ 2 := by rw [sq]
    nlinarith
  have hw_zero : ∀ a : Fin s, w a = 0 := by
    have hsum : ∑ a : Fin s, (w a) ^ 2 = 0 := by
      simpa [dotProduct, sq] using hw_dot
    have hall := (Finset.sum_eq_zero_iff_of_nonneg (fun a _ => sq_nonneg (w a))).mp hsum
    intro a
    exact sq_eq_zero_iff.mp (hall a (Finset.mem_univ a))
  ext a
  have := hw_zero a
  simp only [w, Pi.sub_apply, Pi.smul_apply, smul_eq_mul] at this
  simp only [Pi.smul_apply, smul_eq_mul]
  linarith

/-- Row-isotropy Frobenius sum identity: if `Uᵀ * U = (N / s) • 1` and every row of `V`
has unit norm, then `∑ i j, (U i ⬝ᵥ V j)^2 = N^2 / s`. -/
lemma sum_sq_dotProduct_of_row_isotropy {N s : ℕ}
    (U V : Matrix (Fin N) (Fin s) ℝ)
    (hiso : Uᵀ * U = ((N : ℝ) / (s : ℝ)) • (1 : Matrix (Fin s) (Fin s) ℝ))
    (hv_unit : ∀ j : Fin N, dotProduct (V j) (V j) = 1) :
    ∑ i : Fin N, ∑ j : Fin N, (dotProduct (U i) (V j)) ^ 2 = (N : ℝ) ^ 2 / (s : ℝ) := by
  have hgram : ∀ a b : Fin s, ∑ i : Fin N, U i a * U i b =
      if a = b then (N : ℝ) / (s : ℝ) else 0 := by
    intro a b
    have h := congr_fun (congr_fun hiso a) b
    simpa [Matrix.mul_apply, Matrix.transpose_apply, Matrix.one_apply] using h
  calc ∑ i : Fin N, ∑ j : Fin N, (dotProduct (U i) (V j)) ^ 2
      = ∑ j : Fin N, ∑ i : Fin N,
          ∑ a : Fin s, ∑ b : Fin s, (U i a * U i b) * (V j a * V j b) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
          simp only [dotProduct, sq, Finset.sum_mul, Finset.mul_sum]
          refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => by ring
    _ = ∑ j : Fin N, ∑ a : Fin s, ∑ b : Fin s,
          (∑ i : Fin N, U i a * U i b) * (V j a * V j b) := by
          refine Finset.sum_congr rfl fun j _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun b _ => ?_
          rw [Finset.sum_mul]
    _ = ∑ j : Fin N, ∑ a : Fin s, ((N : ℝ) / (s : ℝ)) * (V j a * V j a) := by
          refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun a _ => ?_
          simp_rw [hgram a]
          simp
    _ = ∑ j : Fin N, ((N : ℝ) / (s : ℝ)) * (dotProduct (V j) (V j)) := by
          refine Finset.sum_congr rfl fun j _ => by rw [← Finset.mul_sum]; rfl
    _ = ∑ _j : Fin N, ((N : ℝ) / (s : ℝ)) := by
          refine Finset.sum_congr rfl fun j _ => by rw [hv_unit j, mul_one]
    _ = (N : ℝ) ^ 2 / (s : ℝ) := by
          simp [Finset.sum_const, nsmul_eq_mul]
          ring

/-- Matched-block Schur-complement rank witness from W19-06 Theorem 2.3.
Packages the Guttman rank budget `b0 + s <= r`, the unit-norm row-isotropic Schur
representation `(U_hat, V_hat)` in `ℝ^s`, the paired-block set `B` of size `b0 * N`,
strict sign agreement with `H'` outside `B`, and the operator-norm bound `N * T`. -/
structure MatchedBlockSchurWitness (T b0 r s : ℕ) where
  hT_pos : 0 < T
  hs_pos : 0 < s
  hb0_le : b0 ≤ T
  /-- Guttman's Schur-complement rank budget `b0 + s <= r`. -/
  h_guttman : b0 + s ≤ r
  /-- Unit-norm row-isotropic Schur frame `U_hat, V_hat` on `N = T^2` rows and columns. -/
  U_hat : Matrix (Fin (T * T)) (Fin s) ℝ
  V_hat : Matrix (Fin (T * T)) (Fin s) ℝ
  hU_unit : ∀ i, dotProduct (U_hat i) (U_hat i) = 1
  hV_unit : ∀ j, dotProduct (V_hat j) (V_hat j) = 1
  hU_iso : U_hatᵀ * U_hat = (((T * T : ℕ) : ℝ) / (s : ℝ)) • (1 : Matrix (Fin s) (Fin s) ℝ)
  /-- Oriented Walsh sign matrix `H'` (`H'_{i,j} ∈ {+1, -1}`). -/
  H' : Matrix (Fin (T * T)) (Fin (T * T)) ℝ
  hH'_sq : ∀ i j, (H' i j) ^ 2 = 1
  /-- Paired-block indicator `B` of cardinality `b0 * N`. -/
  inB : Fin (T * T) → Fin (T * T) → Bool
  hB_card : (Finset.univ.filter (fun p : Fin (T * T) × Fin (T * T) => inB p.1 p.2 = true)).card =
    b0 * (T * T)
  /-- Strict sign agreement outside `B`. -/
  h_strict_outside : ∀ i j, inB i j = false → 0 < H' i j * dotProduct (U_hat i) (V_hat j)
  /-- Operator-norm / Frobenius upper bound outside `B` (from `||H' - J_B||_op = T`). -/
  h_op_bound :
    ∑ p : Fin (T * T) × Fin (T * T),
      (if inB p.1 p.2 = true then 0 else H' p.1 p.2 * dotProduct (U_hat p.1) (V_hat p.2)) ≤
    ((T * T : ℕ) : ℝ) * (T : ℝ)

/-- W19-06 Theorem 2.3 (Items 1 and 2): general matched-block Schur rank floor
`s >= T^2 / (T + b0)` and `r >= b0 + T^2 / (T + b0)`. -/
theorem schur_complement_rank_floor_general {T b0 r s : ℕ}
    (W : MatchedBlockSchurWitness T b0 r s) :
    ((T * T : ℕ) : ℝ) / ((T : ℝ) + (b0 : ℝ)) ≤ (s : ℝ) ∧
    (b0 : ℝ) + ((T * T : ℕ) : ℝ) / ((T : ℝ) + (b0 : ℝ)) ≤ (r : ℝ) := by
  set N : ℕ := T * T
  have hN_pos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr (Nat.mul_pos W.hT_pos W.hT_pos)
  have hs_pos : (0 : ℝ) < (s : ℝ) := Nat.cast_pos.mpr W.hs_pos
  have hTb_pos : (0 : ℝ) < (T : ℝ) + (b0 : ℝ) := by
    have : (0 : ℝ) < (T : ℝ) := Nat.cast_pos.mpr W.hT_pos
    positivity
  -- Bound every squared inner product by 1 via Cauchy-Schwarz.
  have hsq_le_one : ∀ i j, (dotProduct (W.U_hat i) (W.V_hat j)) ^ 2 ≤ 1 := by
    intro i j
    have h := dotProduct_sq_le (W.U_hat i) (W.V_hat j)
    rw [W.hU_unit i, W.hV_unit j, mul_one] at h
    exact h
  -- Split total squared sum over B and outside B.
  have htot :
      ∑ p : Fin N × Fin N, (dotProduct (W.U_hat p.1) (W.V_hat p.2)) ^ 2 =
      (N : ℝ) ^ 2 / (s : ℝ) := by
    rw [Fintype.sum_prod_type]
    exact sum_sq_dotProduct_of_row_isotropy W.U_hat W.V_hat W.hU_iso W.hV_unit
  have hle_sum :
      ∑ p : Fin N × Fin N, (dotProduct (W.U_hat p.1) (W.V_hat p.2)) ^ 2 ≤
      ∑ p : Fin N × Fin N,
        ((if W.inB p.1 p.2 = true then (1 : ℝ) else 0) +
         (if W.inB p.1 p.2 = true then 0 else W.H' p.1 p.2 * dotProduct (W.U_hat p.1) (W.V_hat p.2))) := by
    refine Finset.sum_le_sum fun p _ => ?_
    cases hb : W.inB p.1 p.2
    · simp only [Bool.false_eq_true, ↓reduceIte, zero_add]
      have hpos := W.h_strict_outside p.1 p.2 hb
      have hsq : (W.H' p.1 p.2 * dotProduct (W.U_hat p.1) (W.V_hat p.2)) ^ 2 =
          (dotProduct (W.U_hat p.1) (W.V_hat p.2)) ^ 2 := by
        rw [mul_pow, W.hH'_sq p.1 p.2, one_mul]
      have hle1 : W.H' p.1 p.2 * dotProduct (W.U_hat p.1) (W.V_hat p.2) ≤ 1 := by
        nlinarith [hsq_le_one p.1 p.2]
      nlinarith
    · simp only [↓reduceIte, add_zero]
      exact hsq_le_one p.1 p.2
  have hB_sum :
      ∑ p : Fin N × Fin N, (if W.inB p.1 p.2 = true then (1 : ℝ) else 0) =
      (b0 : ℝ) * (N : ℝ) := by
    rw [Finset.sum_boole]
    exact_mod_cast W.hB_card
  have hineq : (N : ℝ) ^ 2 / (s : ℝ) ≤ (b0 : ℝ) * (N : ℝ) + (N : ℝ) * (T : ℝ) := by
    rw [Finset.sum_add_distrib, hB_sum] at hle_sum
    linarith [htot, W.h_op_bound]
  have hs_ge : (N : ℝ) / ((T : ℝ) + (b0 : ℝ)) ≤ (s : ℝ) := by
    rw [div_le_iff₀ hTb_pos]
    have h1 : (N : ℝ) ^ 2 ≤ ((b0 : ℝ) * (N : ℝ) + (N : ℝ) * (T : ℝ)) * (s : ℝ) :=
      (div_le_iff₀ hs_pos).mp hineq
    have h2 : (N : ℝ) * (N : ℝ) ≤ (N : ℝ) * (((T : ℝ) + (b0 : ℝ)) * (s : ℝ)) := by
      nlinarith
    nlinarith
  refine ⟨hs_ge, ?_⟩
  have hgutt : (b0 : ℝ) + (s : ℝ) ≤ (r : ℝ) := by exact_mod_cast W.h_guttman
  linarith

/-- W19-06 Theorem 2.3 (Item 3): for `b0 = T` and any even `T >= 4` (in particular
`T = 2^(k/2)` for even `k >= 4`), strictness outside `B` forbids equality `s = T/2`,
forcing `2 * s >= T + 2` and `2 * r >= 3 * T + 2` (i.e., `r >= (3 / 2) * T + 1`). -/
theorem schur_complement_rank_floor_strict {T r s : ℕ}
    (hT_even : Even T) (hT_ge4 : 4 ≤ T)
    (W : MatchedBlockSchurWitness T T r s) :
    T + 2 ≤ 2 * s ∧ 3 * T + 2 ≤ 2 * r ∧ ((3 : ℝ) / 2) * (T : ℝ) + 1 ≤ (r : ℝ) := by
  set N : ℕ := T * T
  have hgen := (schur_complement_rank_floor_general W).1
  have hT_pos : (0 : ℝ) < (T : ℝ) := Nat.cast_pos.mpr W.hT_pos
  have h2s_ge : T ≤ 2 * s := by
    have h1 : (T : ℝ) / 2 ≤ (s : ℝ) := by
      have heq : ((T * T : ℕ) : ℝ) / ((T : ℝ) + (T : ℝ)) = (T : ℝ) / 2 := by
        push_cast
        field_simp [ne_of_gt hT_pos]
        ring
      linarith
    have h2 : (T : ℝ) ≤ (2 * s : ℝ) := by linarith
    exact_mod_cast h2
  -- Eliminate equality `2 * s = T` via Cauchy-Schwarz equality + row-isotropy rank = s >= 2.
  have h2s_ne : 2 * s ≠ T := by
    intro heq_2s
    have hs_ge2 : 2 ≤ s := by omega
    have hN_pos : 0 < N := Nat.mul_pos W.hT_pos W.hT_pos
    have hsq_le_one : ∀ i j, (dotProduct (W.U_hat i) (W.V_hat j)) ^ 2 ≤ 1 := by
      intro i j
      have h := dotProduct_sq_le (W.U_hat i) (W.V_hat j)
      rw [W.hU_unit i, W.hV_unit j, mul_one] at h
      exact h
    let f : Fin N × Fin N → ℝ := fun p => (dotProduct (W.U_hat p.1) (W.V_hat p.2)) ^ 2
    let g : Fin N × Fin N → ℝ := fun p =>
      (if W.inB p.1 p.2 = true then (1 : ℝ) else 0) +
      (if W.inB p.1 p.2 = true then 0 else W.H' p.1 p.2 * dotProduct (W.U_hat p.1) (W.V_hat p.2))
    have hfg : ∀ p : Fin N × Fin N, f p ≤ g p := by
      intro p
      dsimp only [f, g]
      cases hb : W.inB p.1 p.2
      · simp only [Bool.false_eq_true, ↓reduceIte, zero_add]
        have hpos := W.h_strict_outside p.1 p.2 hb
        have hsq : (W.H' p.1 p.2 * dotProduct (W.U_hat p.1) (W.V_hat p.2)) ^ 2 =
            (dotProduct (W.U_hat p.1) (W.V_hat p.2)) ^ 2 := by
          rw [mul_pow, W.hH'_sq p.1 p.2, one_mul]
        have hle1 : W.H' p.1 p.2 * dotProduct (W.U_hat p.1) (W.V_hat p.2) ≤ 1 := by
          nlinarith [hsq_le_one p.1 p.2]
        nlinarith
      · simp only [↓reduceIte, add_zero]
        exact hsq_le_one p.1 p.2
    have hsum_f : ∑ p : Fin N × Fin N, f p = 2 * (N : ℝ) * (T : ℝ) := by
      have htot : ∑ p : Fin N × Fin N, f p = (N : ℝ) ^ 2 / (s : ℝ) := by
        rw [Fintype.sum_prod_type]
        exact sum_sq_dotProduct_of_row_isotropy W.U_hat W.V_hat W.hU_iso W.hV_unit
      have hs_eq : (2 : ℝ) * (s : ℝ) = (T : ℝ) := by exact_mod_cast heq_2s
      have hNR : (N : ℝ) = (T : ℝ) * (T : ℝ) := by push_cast [N]; ring
      rw [htot]
      have hs_posR : (0 : ℝ) < (s : ℝ) := Nat.cast_pos.mpr W.hs_pos
      field_simp [ne_of_gt hs_posR]
      nlinarith
    have hsum_g_le : ∑ p : Fin N × Fin N, g p ≤ 2 * (N : ℝ) * (T : ℝ) := by
      have hB_sum :
          ∑ p : Fin N × Fin N, (if W.inB p.1 p.2 = true then (1 : ℝ) else 0) =
          (T : ℝ) * (N : ℝ) := by
        rw [Finset.sum_boole]
        exact_mod_cast W.hB_card
      have hg_split :
          ∑ p : Fin N × Fin N, g p =
          (∑ p : Fin N × Fin N, (if W.inB p.1 p.2 = true then (1 : ℝ) else 0)) +
          (∑ p : Fin N × Fin N,
            (if W.inB p.1 p.2 = true then 0 else
              W.H' p.1 p.2 * dotProduct (W.U_hat p.1) (W.V_hat p.2))) := by
        simp only [g, Finset.sum_add_distrib]
      linarith [hg_split, hB_sum, W.h_op_bound]
    have hsum_eq : ∑ p : Fin N × Fin N, (g p - f p) = 0 := by
      rw [Finset.sum_sub_distrib]
      have hle := Finset.sum_le_sum fun p (_ : p ∈ Finset.univ) => hfg p
      linarith
    have hpoint_eq : ∀ p : Fin N × Fin N, f p = g p := by
      have h0 := (Finset.sum_eq_zero_iff_of_nonneg
        (fun p _ => sub_nonneg.mpr (hfg p))).mp hsum_eq
      intro p
      linarith [h0 p (Finset.mem_univ p)]
    -- Deduce `(U_hat i ⬝ᵥ V_hat j)^2 = 1` for EVERY pair `(i, j)`.
    have hall_sq_one : ∀ i j : Fin N, (dotProduct (W.U_hat i) (W.V_hat j)) ^ 2 = 1 := by
      intro i j
      have hp := hpoint_eq (i, j)
      dsimp only [f, g] at hp
      cases hb : W.inB i j
      · simp only [hb, Bool.false_eq_true, ↓reduceIte, zero_add] at hp
        have hpos := W.h_strict_outside i j hb
        have hsq : (W.H' i j * dotProduct (W.U_hat i) (W.V_hat j)) ^ 2 =
            (dotProduct (W.U_hat i) (W.V_hat j)) ^ 2 := by
          rw [mul_pow, W.hH'_sq i j, one_mul]
        have h1 : W.H' i j * dotProduct (W.U_hat i) (W.V_hat j) = 1 := by nlinarith
        rw [← hsq, h1, one_pow]
      · simp only [hb, ↓reduceIte, add_zero] at hp
        exact hp
    -- Every row of `U_hat` is collinear with `V_hat 0`, so `U_hat.rank <= 1`.
    let j0 : Fin N := ⟨0, hN_pos⟩
    have hU_vec : W.U_hat = Matrix.vecMulVec (fun i => dotProduct (W.U_hat i) (W.V_hat j0))
        (W.V_hat j0) := by
      ext i a
      have hrow := eq_smul_of_unit_dotProduct_sq_eq_one
        (W.hU_unit i) (W.hV_unit j0) (hall_sq_one i j0)
      have ha := congr_fun hrow a
      simpa [Matrix.vecMulVec_apply, Pi.smul_apply, smul_eq_mul] using ha
    have hU_rank_le : W.U_hat.rank ≤ 1 := by
      rw [hU_vec]
      exact Matrix.rank_vecMulVec_le _ _
    -- Yet row isotropy `U_hatᵀ * U_hat = (N / s) • 1` forces `U_hat.rank = s`.
    have hU_rank_eq : W.U_hat.rank = s := by
      have hcoeff : ((N : ℝ) / (s : ℝ)) ≠ 0 :=
        div_ne_zero (Nat.cast_ne_zero.mpr (Nat.ne_of_gt hN_pos))
          (Nat.cast_ne_zero.mpr (Nat.ne_of_gt W.hs_pos))
      calc W.U_hat.rank = (W.U_hatᵀ * W.U_hat).rank := (Matrix.rank_transpose_mul_self W.U_hat).symm
        _ = (((N : ℝ) / (s : ℝ)) • (1 : Matrix (Fin s) (Fin s) ℝ)).rank := by rw [W.hU_iso]
        _ = (1 : Matrix (Fin s) (Fin s) ℝ).rank :=
              Matrix.rank_smul_of_mem_nonZeroDivisors _ (mem_nonZeroDivisors_of_ne_zero hcoeff)
        _ = Fintype.card (Fin s) := Matrix.rank_one
        _ = s := Fintype.card_fin s
    omega
  -- Since `T` is even and `2 * s > T`, we get `2 * s >= T + 2`.
  obtain ⟨m, rfl⟩ := hT_even
  have h2s_strict : m + m + 2 ≤ 2 * s := by omega
  have h2r_strict : 3 * (m + m) + 2 ≤ 2 * r := by
    have := W.h_guttman
    omega
  refine ⟨h2s_strict, h2r_strict, ?_⟩
  have hcast : ((3 * (m + m) + 2 : ℕ) : ℝ) ≤ ((2 * r : ℕ) : ℝ) := Nat.cast_le.mpr h2r_strict
  push_cast at hcast ⊢
  linarith

/-- Corollary for even `k = 2 * h` with `h >= 2` (`T = 2^h`, `T / 2 = 2^(h - 1)`):
`2 * r >= 3 * T + 2` and `r >= (3 / 2) * T + 1`. -/
theorem even_k_schur_rank_floor {h r s : ℕ} (hh : 2 ≤ h)
    (W : MatchedBlockSchurWitness (2 ^ h) (2 ^ h) r s) :
    3 * 2 ^ h + 2 ≤ 2 * r ∧ ((3 : ℝ) / 2) * ((2 ^ h : ℕ) : ℝ) + 1 ≤ (r : ℝ) := by
  have hEven : Even (2 ^ h) := by
    refine ⟨2 ^ (h - 1), ?_⟩
    have := pow_two_succ_pred (show 1 ≤ h by omega)
    omega
  have hge4 : 4 ≤ 2 ^ h := by
    calc 4 = 2 ^ 2 := by norm_num
      _ ≤ 2 ^ h := Nat.pow_le_pow_right (by norm_num) hh
  have hres := schur_complement_rank_floor_strict hEven hge4 W
  exact ⟨hres.2.1, hres.2.2⟩

/-- Exact sharpness of Theorem 2.3 at `k = 2` (`T = 2`, `N = 4`): explicit symmetric
rank-3 matrix `G2` strictly signing the oriented Walsh matrix `H'_2`. -/
noncomputable def k2SharpMatrix : Matrix (Fin 4) (Fin 4) ℝ :=
  !![1, 1 / 3, 1 / 3, -1 / 3;
     1 / 3, 1, -1 / 3, 1 / 3;
     1 / 3, -1 / 3, 1, 1 / 3;
     -1 / 3, 1 / 3, 1 / 3, 1]

/-- Explicit `4 x 3` factor witnessing `k2SharpMatrix.rank <= 3`. -/
noncomputable def k2SharpFactorU : Matrix (Fin 4) (Fin 3) ℝ :=
  !![2 / 3, 0, 1 / 3;
     2 / 3, 0, -1 / 3;
     0, 2 / 3, 1 / 3;
     0, 2 / 3, -1 / 3]

/-- Explicit `3 x 4` factor witnessing `k2SharpMatrix.rank <= 3`. -/
def k2SharpFactorV : Matrix (Fin 3) (Fin 4) ℝ :=
  !![1, 1, 0, 0;
     0, 0, 1, 1;
     1, -1, 1, -1]

/-- Exact verification that `k2SharpMatrix` has rank `3 = (3 / 2) * 2` and strictly
matches the oriented `k = 2` Walsh signs on all 16 entries. -/
theorem k2_sharp_rank_three :
    k2SharpMatrix = k2SharpFactorU * k2SharpFactorV ∧
    k2SharpMatrix.rank = 3 ∧
    (∀ i j : Fin 4,
      (if (i.val / 2 ≠ j.val / 2) ∧ (i.val % 2 ≠ j.val % 2) then (-1 : ℝ) else 1) *
        k2SharpMatrix i j > 0) := by
  have hfac : k2SharpMatrix = k2SharpFactorU * k2SharpFactorV := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [k2SharpMatrix, k2SharpFactorU, k2SharpFactorV, Matrix.mul_apply, Fin.sum_univ_three] <;>
      norm_num
  have hle : k2SharpMatrix.rank ≤ 3 := by
    rw [hfac]
    calc (k2SharpFactorU * k2SharpFactorV).rank
        ≤ k2SharpFactorU.rank := Matrix.rank_mul_le_left _ _
      _ ≤ Fintype.card (Fin 3) := Matrix.rank_le_card_width _
      _ = 3 := Fintype.card_fin 3
  have hge : 3 ≤ k2SharpMatrix.rank := by
    let sub : Matrix (Fin 3) (Fin 3) ℝ :=
      k2SharpMatrix.submatrix (fun i : Fin 3 => i.castSucc) (fun j : Fin 3 => j.castSucc)
    have hdet : sub.det ≠ 0 := by
      have : sub.det = 16 / 27 := by
        simp only [sub, Matrix.det_fin_three, Matrix.submatrix_apply, k2SharpMatrix]
        norm_num
      rw [this]
      norm_num
    have hsub_rank : sub.rank = 3 := by
      simpa using Matrix.rank_of_det_ne_zero hdet
    rw [← hsub_rank]
    exact Matrix.rank_submatrix_le k2SharpMatrix _ _
  refine ⟨hfac, le_antisymm hle hge, ?_⟩
  intro i j
  fin_cases i <;> fin_cases j <;> simp [k2SharpMatrix] <;> norm_num

/-! ## Section 4: Oriented Walsh Matrices on `F_2^h` and Coupled 4/6-Cycle Obstructions -/

/-- Binary vector space `F_2^h` represented as `Fin h → ZMod 2`. -/
abbrev BinVec (h : ℕ) : Type := Fin h → ZMod 2

/-- Cardinality of `BinVec h` is `2^h`. -/
lemma card_binVec (h : ℕ) : Fintype.card (BinVec h) = 2 ^ h := by
  simp [BinVec, ZMod.card]

/-- Characteristic-2 cancellation in `ZMod 2`. -/
lemma zmod2_add_self (x : ZMod 2) : x + x = 0 := by
  fin_cases x <;> decide

/-- Characteristic-2 cancellation in `BinVec h`. -/
lemma binVec_add_self {h : ℕ} (x : BinVec h) : x + x = 0 := by
  ext i
  exact zmod2_add_self (x i)

/-- In characteristic 2, `x + y = 0` implies `x = y`. -/
lemma binVec_eq_of_add_eq_zero {h : ℕ} {x y : BinVec h} (hxy : x + y = 0) : x = y := by
  have h1 := congr_arg (· + y) hxy
  simpa [add_assoc, binVec_add_self] using h1

/-- Every element of `ZMod 2` is `0` or `1`. -/
lemma zmod2_eq_zero_or_one (x : ZMod 2) : x = 0 ∨ x = 1 := by
  fin_cases x
  · left; rfl
  · right; rfl

/-- In `ZMod 2`, `a + b = c ↔ a = c + b`. -/
lemma zmod2_add_eq_iff (a b c : ZMod 2) : a + b = c ↔ a = c + b := by
  rcases zmod2_eq_zero_or_one a with rfl | rfl <;>
    rcases zmod2_eq_zero_or_one b with rfl | rfl <;>
    rcases zmod2_eq_zero_or_one c with rfl | rfl <;> decide

/-- Inner product with a standard basis vector extracts that coordinate. -/
lemma dotProduct_single_one {h : ℕ} (v : BinVec h) (i : Fin h) :
    dotProduct v (Pi.single i (1 : ZMod 2)) = v i := by
  simp [dotProduct, Pi.single_apply]

lemma single_one_dotProduct {h : ℕ} (i : Fin h) (v : BinVec h) :
    dotProduct (Pi.single i (1 : ZMod 2)) v = v i := by
  simp [dotProduct, Pi.single_apply]

/-- Real Walsh sign character `(-1)^z` on `ZMod 2`. -/
def walshSign (z : ZMod 2) : ℝ :=
  if z = 0 then 1 else -1

@[simp] lemma walshSign_zero : walshSign 0 = 1 := rfl
@[simp] lemma walshSign_one : walshSign 1 = -1 := by simp [walshSign]

lemma walshSign_add (x y : ZMod 2) : walshSign (x + y) = walshSign x * walshSign y := by
  rcases zmod2_eq_zero_or_one x with rfl | rfl <;>
    rcases zmod2_eq_zero_or_one y with rfl | rfl
  · simp [walshSign]
  · simp [walshSign]
  · simp [walshSign]
  · have h11 : (1 : ZMod 2) + 1 = 0 := rfl
    simp [walshSign, h11]

lemma walshSign_sq (x : ZMod 2) : (walshSign x) ^ 2 = 1 := by
  rcases zmod2_eq_zero_or_one x with rfl | rfl <;> simp [walshSign]

lemma walshSign_mul_self (x : ZMod 2) : walshSign x * walshSign x = 1 := by
  rcases zmod2_eq_zero_or_one x with rfl | rfl <;> simp [walshSign]

/-- Oriented even-`k` Walsh sign matrix on `F_2^h x F_2^h`:
`H'((a, b), (d, c)) = (-1)^((a + d) . (b + c))`. -/
def orientedWalsh (h : ℕ) (i j : BinVec h × BinVec h) : ℝ :=
  walshSign (dotProduct (i.1 + j.1) (i.2 + j.2))

/-- `orientedWalsh` equals `+1` identically on every diagonal block `a = d`. -/
lemma orientedWalsh_diag {h : ℕ} (a b c : BinVec h) :
    orientedWalsh h (a, b) (a, c) = 1 := by
  simp [orientedWalsh, binVec_add_self]

/-- On every block `(a, d)`, `orientedWalsh` factors as `s_{a+d}(b) * s_{a+d}(c)`. -/
lemma orientedWalsh_factor {h : ℕ} (a b d c : BinVec h) :
    orientedWalsh h (a, b) (d, c) =
      walshSign (dotProduct (a + d) b) * walshSign (dotProduct (a + d) c) := by
  simp only [orientedWalsh, dotProduct_add, walshSign_add]

/-- Every nonzero linear functional `x ↦ dotProduct v x` on `F_2^h` is exactly balanced:
each fiber `{x | dotProduct v x = s}` has size `2^(h - 1)` (stated via `2 * card = 2^h`). -/
theorem two_mul_card_dotProduct_eq {h : ℕ} (v : BinVec h) (hv : v ≠ 0) (s : ZMod 2) :
    2 * (Finset.univ.filter (fun x : BinVec h => dotProduct v x = s)).card = 2 ^ h := by
  have hex : ∃ i0 : Fin h, v i0 ≠ 0 := by
    by_contra hall
    push Not at hall
    apply hv
    ext i
    exact hall i
  obtain ⟨i0, hi0⟩ := hex
  have hvi0 : v i0 = 1 := by
    rcases zmod2_eq_zero_or_one (v i0) with h0 | h1
    · exact absurd h0 hi0
    · exact h1
  let e : BinVec h := Pi.single i0 (1 : ZMod 2)
  have hve : dotProduct v e = 1 := by
    simp [e, hvi0]
  have hflip : ∀ x : BinVec h, dotProduct v (x + e) = dotProduct v x + 1 := by
    intro x
    rw [dotProduct_add, hve]
  let A0 := Finset.univ.filter (fun x : BinVec h => dotProduct v x = s)
  let A1 := Finset.univ.filter (fun x : BinVec h => dotProduct v x = s + 1)
  have hbij : A0.card = A1.card := by
    refine Finset.card_bij (fun x _ => x + e) ?_ ?_ ?_
    · intro x hx
      simp only [A0, A1, Finset.mem_filter, Finset.mem_univ, true_and] at hx ⊢
      rw [hflip, hx]
    · intro x1 _ x2 _ hxeq
      have := congr_arg (· + e) hxeq
      simpa [add_assoc, binVec_add_self] using this
    · intro y hy
      refine ⟨y + e, ?_, by simp [add_assoc, binVec_add_self]⟩
      simp only [A0, A1, Finset.mem_filter, Finset.mem_univ, true_and] at hy ⊢
      rw [hflip, hy, add_assoc, zmod2_add_self, add_zero]
  have hdisj : Disjoint A0 A1 := by
    rw [Finset.disjoint_left]
    intro x hx0 hx1
    simp only [A0, A1, Finset.mem_filter, Finset.mem_univ, true_and] at hx0 hx1
    have hcontra : s = s + 1 := hx0.symm.trans hx1
    rcases zmod2_eq_zero_or_one s with rfl | rfl <;> exact absurd hcontra (by decide)
  have hunion : A0 ∪ A1 = Finset.univ := by
    ext x
    simp only [A0, A1, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
    have h11 : (1 : ZMod 2) + 1 = 0 := rfl
    rcases zmod2_eq_zero_or_one (dotProduct v x) with hx | hx <;>
      rcases zmod2_eq_zero_or_one s with rfl | rfl <;>
      simp [hx, h11]
  have htot : A0.card + A1.card = 2 ^ h := by
    rw [← Finset.card_union_of_disjoint hdisj, hunion, Finset.card_univ, card_binVec]
  change 2 * A0.card = 2 ^ h
  omega

/-- Joint fiber counting for two linearly independent vectors `e_0` and `δ` (`δ ≠ 0`, `δ ≠ e_0`)
on `F_2^h` (`h >= 2`): each of the 4 joint fibers has exact cardinality `2^(h - 2)`. -/
theorem card_joint_dotProduct_eq {h : ℕ} (hh : 2 ≤ h)
    (δ : BinVec h) (hδ0 : δ ≠ 0) (hδe : δ ≠ Pi.single ⟨0, by omega⟩ (1 : ZMod 2))
    (s0 s1 : ZMod 2) :
    (Finset.univ.filter (fun b : BinVec h =>
      b ⟨0, by omega⟩ = s0 ∧ dotProduct δ b = s1)).card = 2 ^ (h - 2) := by
  let idx0 : Fin h := ⟨0, by omega⟩
  have hex_j : ∃ j0 : Fin h, j0 ≠ idx0 ∧ δ j0 = 1 := by
    by_contra hall
    push Not at hall
    have hother : ∀ j : Fin h, j ≠ idx0 → δ j = 0 := by
      intro j hj
      rcases zmod2_eq_zero_or_one (δ j) with h0 | h1
      · exact h0
      · exact absurd h1 (hall j hj)
    rcases zmod2_eq_zero_or_one (δ idx0) with h0 | h1
    · apply hδ0
      ext j
      by_cases hj : j = idx0
      · subst hj; exact h0
      · exact hother j hj
    · apply hδe
      ext j
      by_cases hj : j = idx0
      · subst hj; simp [idx0, h1]
      · simp [idx0, hj, hother j hj]
  obtain ⟨j0, hj0_ne, hδj0⟩ := hex_j
  let shift1 : BinVec h := Pi.single j0 (1 : ZMod 2)
  let shift0 : BinVec h :=
    Pi.single idx0 (1 : ZMod 2) + if δ idx0 = 1 then shift1 else 0
  have hshift1_0 : shift1 idx0 = 0 := Pi.single_eq_of_ne hj0_ne.symm _
  have hshift1_dot : dotProduct δ shift1 = 1 := by
    simp [shift1, hδj0]
  have hshift0_0 : shift0 idx0 = 1 := by
    simp only [shift0, Pi.add_apply, Pi.single_eq_same]
    split_ifs <;> simp [hshift1_0]
  have hshift0_dot : dotProduct δ shift0 = 0 := by
    simp only [shift0, dotProduct_add]
    have hd0 : dotProduct δ (Pi.single idx0 (1 : ZMod 2)) = δ idx0 := dotProduct_single_one δ idx0
    rw [hd0]
    rcases zmod2_eq_zero_or_one (δ idx0) with h0 | h1
    · simp [h0]
    · simp [h1, hshift1_dot]; decide
  let F : ZMod 2 → ZMod 2 → Finset (BinVec h) := fun u v =>
    Finset.univ.filter (fun b : BinVec h => b idx0 = u ∧ dotProduct δ b = v)
  have hflip_v : ∀ u v, (F u v).card = (F u (v + 1)).card := by
    intro u v
    refine Finset.card_bij (fun b _ => b + shift1) ?_ ?_ ?_
    · intro b hb
      simp only [F, Finset.mem_filter, Finset.mem_univ, true_and] at hb ⊢
      exact ⟨by simp [hb.1, hshift1_0], by rw [dotProduct_add, hb.2, hshift1_dot]⟩
    · intro b1 _ b2 _ heq
      have := congr_arg (· + shift1) heq
      simpa [add_assoc, binVec_add_self] using this
    · intro b hb
      refine ⟨b + shift1, ?_, by simp [add_assoc, binVec_add_self]⟩
      simp only [F, Finset.mem_filter, Finset.mem_univ, true_and] at hb ⊢
      exact ⟨by simp [hb.1, hshift1_0], by
        rw [dotProduct_add, hb.2, hshift1_dot, add_assoc, zmod2_add_self, add_zero]⟩
  have hflip_u : ∀ u v, (F u v).card = (F (u + 1) v).card := by
    intro u v
    refine Finset.card_bij (fun b _ => b + shift0) ?_ ?_ ?_
    · intro b hb
      simp only [F, Finset.mem_filter, Finset.mem_univ, true_and] at hb ⊢
      exact ⟨by simp [hb.1, hshift0_0], by rw [dotProduct_add, hb.2, hshift0_dot, add_zero]⟩
    · intro b1 _ b2 _ heq
      have := congr_arg (· + shift0) heq
      simpa [add_assoc, binVec_add_self] using this
    · intro b hb
      refine ⟨b + shift0, ?_, by simp [add_assoc, binVec_add_self]⟩
      simp only [F, Finset.mem_filter, Finset.mem_univ, true_and] at hb ⊢
      exact ⟨by simp [hb.1, hshift0_0, add_assoc, zmod2_add_self],
        by rw [dotProduct_add, hb.2, hshift0_dot, add_zero]⟩
  have hall_eq : ∀ u v, (F u v).card = (F 0 0).card := by
    intro u v
    rcases zmod2_eq_zero_or_one u with rfl | rfl <;>
      rcases zmod2_eq_zero_or_one v with rfl | rfl
    · rfl
    · simpa using (hflip_v 0 0).symm
    · simpa using (hflip_u 0 0).symm
    · calc (F 1 1).card = (F 0 1).card := by simpa using (hflip_u 0 1).symm
        _ = (F 0 0).card := by simpa using (hflip_v 0 0).symm
  -- Partition `Finset.univ` into the four disjoint fibers.
  have hsum4 : (F 0 0).card + (F 0 1).card + (F 1 0).card + (F 1 1).card = 2 ^ h := by
    have hunion : ((F 0 0 ∪ F 0 1) ∪ (F 1 0 ∪ F 1 1)) = Finset.univ := by
      ext b
      simp only [F, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
      rcases zmod2_eq_zero_or_one (b idx0) with hb0 | hb0 <;>
        rcases zmod2_eq_zero_or_one (dotProduct δ b) with hd | hd <;>
        simp [hb0, hd]
    have hd0 : Disjoint (F 0 0) (F 0 1) := by
      rw [Finset.disjoint_left]; intro b h1 h2
      simp only [F, Finset.mem_filter] at h1 h2
      exact absurd (h1.2.2.symm.trans h2.2.2) (by decide)
    have hd1 : Disjoint (F 1 0) (F 1 1) := by
      rw [Finset.disjoint_left]; intro b h1 h2
      simp only [F, Finset.mem_filter] at h1 h2
      exact absurd (h1.2.2.symm.trans h2.2.2) (by decide)
    have hd01 : Disjoint (F 0 0 ∪ F 0 1) (F 1 0 ∪ F 1 1) := by
      rw [Finset.disjoint_left]; intro b h1 h2
      simp only [F, Finset.mem_union, Finset.mem_filter] at h1 h2
      rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2 <;>
        exact absurd (h1.2.1.symm.trans h2.2.1) (by decide)
    have hcard := congr_arg Finset.card hunion
    rw [Finset.card_union_of_disjoint hd01, Finset.card_union_of_disjoint hd0,
      Finset.card_union_of_disjoint hd1, Finset.card_univ, card_binVec] at hcard
    omega
  have hpow : 2 ^ h = 4 * 2 ^ (h - 2) := pow_two_sub_two hh
  have hF00 : (F 0 0).card = 2 ^ (h - 2) := by
    have h1 := hall_eq 0 1
    have h2 := hall_eq 1 0
    have h3 := hall_eq 1 1
    omega
  simpa [F] using (hall_eq s0 s1).trans hF00

/-! ### Coupled 4-Cycle, 6-Cycle, and Elementary Pivot-Transition Identities -/

/-- Exact 4-cycle alternating product identity, nonnegativity, and rectangular support
for any matrix `S` over `ℝ` of rank at most `1`. -/
theorem schur_rank_le_one_4cycle_and_rect {m n : Type*} [Fintype m] [Fintype n]
    (S : Matrix m n ℝ) (hr : S.rank ≤ 1) (i1 i2 : m) (j1 j2 : n) :
    (S i1 j1 * S i2 j2 = S i1 j2 * S i2 j1) ∧
    (0 ≤ S i1 j1 * S i2 j2 * S i2 j1 * S i1 j2) ∧
    (S i1 j1 ≠ 0 → S i2 j2 ≠ 0 → S i1 j2 ≠ 0 ∧ S i2 j1 ≠ 0) := by
  obtain ⟨p, q, rfl⟩ := exists_vecMulVec_of_rank_le_one S hr
  refine ⟨?_, ?_, ?_⟩
  · simp only [Matrix.vecMulVec_apply]; ring
  · have : Matrix.vecMulVec p q i1 j1 * Matrix.vecMulVec p q i2 j2 *
        Matrix.vecMulVec p q i2 j1 * Matrix.vecMulVec p q i1 j2 =
        (p i1 * p i2 * q j1 * q j2) ^ 2 := by
      simp only [Matrix.vecMulVec_apply]; ring
    rw [this]
    exact sq_nonneg _
  · intro h11 h22
    simp only [Matrix.vecMulVec_apply, mul_ne_zero_iff] at h11 h22 ⊢
    exact ⟨⟨h11.1, h22.2⟩, ⟨h22.1, h11.2⟩⟩

/-- Exact 6-cycle alternating product identity and nonnegativity for any matrix `S`
over `ℝ` of rank at most `1`. -/
theorem schur_rank_le_one_6cycle {m n : Type*} [Fintype m] [Fintype n]
    (S : Matrix m n ℝ) (hr : S.rank ≤ 1) (i1 i2 i3 : m) (j1 j2 j3 : n) :
    (S i1 j1 * S i2 j2 * S i3 j3 = S i1 j2 * S i2 j3 * S i3 j1) ∧
    (0 ≤ S i1 j1 * S i2 j2 * S i3 j3 * S i1 j2 * S i2 j3 * S i3 j1) := by
  obtain ⟨p, q, rfl⟩ := exists_vecMulVec_of_rank_le_one S hr
  refine ⟨?_, ?_⟩
  · simp only [Matrix.vecMulVec_apply]; ring
  · have : Matrix.vecMulVec p q i1 j1 * Matrix.vecMulVec p q i2 j2 *
        Matrix.vecMulVec p q i3 j3 * Matrix.vecMulVec p q i1 j2 *
        Matrix.vecMulVec p q i2 j3 * Matrix.vecMulVec p q i3 j1 =
        (p i1 * p i2 * p i3 * q j1 * q j2 * q j3) ^ 2 := by
      simp only [Matrix.vecMulVec_apply]; ring
    rw [this]
    exact sq_nonneg _

/-- W20-06 Theorem 4.1 algebraic core: exact `2 x 2` determinant transition
`det [[γ, s*γ - δ], [α, β + s*α]] = β*γ + α*δ` and rank-1 Schur update factorization
(valid including the boundary case `δ = 0`). -/
theorem elementary_pivot_transition_algebra {K : Type*} [CommRing K]
    (α β γ δ s p0 p1 q0 q1 v1 u1 : K) :
    (!![γ, s * γ - δ; α, β + s * α] : Matrix (Fin 2) (Fin 2) K).det = β * γ + α * δ ∧
    (δ = p0 * q0 →
      (β * γ + α * δ) * (p1 * q1) - α * (p1 * q0) * (p0 * q1) -
        γ * u1 * (p1 * q0) - β * v1 * (p0 * q1) + δ * v1 * u1 =
      (γ * p1 - p0 * v1) * (β * q1 - q0 * u1)) := by
  refine ⟨?_, ?_⟩
  · simp [Matrix.det_fin_two]
    ring
  · intro hδ
    rw [hδ]
    ring

/-- General rank-2 determinant update identity (W20-06 Theorem 4.1 Item 1):
when `1 + Qᵀ * A₁⁻¹ * P = !![γ, s*γ - δ; α, β + s*α]`, `det (A₁ + P * Qᵀ) = det A₁ * (β*γ + α*δ)`. -/
theorem det_pivot_rank_two_update {m : Type*} [Fintype m] [DecidableEq m]
    (A1 : Matrix m m ℝ) (P : Matrix m (Fin 2) ℝ) (Q : Matrix m (Fin 2) ℝ)
    (α β γ δ s : ℝ) (hA1 : IsUnit A1.det)
    (hM2 : (1 : Matrix (Fin 2) (Fin 2) ℝ) + Qᵀ * A1⁻¹ * P = !![γ, s * γ - δ; α, β + s * α]) :
    (A1 + P * Qᵀ).det = A1.det * (β * γ + α * δ) := by
  rw [Matrix.det_add_mul P Qᵀ hA1, hM2, (elementary_pivot_transition_algebra α β γ δ s 0 0 0 0 0 0).1]

/-- W20-06 Theorem 4.2 (Degree-2 four-cycle block exclusion beyond W1-W3):
for any `h >= 1`, if a Schur complement `S` on `F_2^h x F_2^h` is residual-forced
(`H' * S > 0`) on two distinct column blocks `d1 != d2` in the same row block `a`,
then `S.rank >= 2` (hence any shared-pivot realization with pivot size `T` has `rank >= T + 2`). -/
theorem degree2_four_cycle_exclusion {h : ℕ}
    (S : Matrix (BinVec h × BinVec h) (BinVec h × BinVec h) ℝ)
    (a d1 d2 : BinVec h) (hd : d1 ≠ d2)
    (hforce1 : ∀ b c, 0 < orientedWalsh h (a, b) (d1, c) * S (a, b) (d1, c))
    (hforce2 : ∀ b c, 0 < orientedWalsh h (a, b) (d2, c) * S (a, b) (d2, c)) :
    2 ≤ S.rank := by
  have hsum_ne : d1 + d2 ≠ 0 := fun h0 => hd (binVec_eq_of_add_eq_zero h0)
  have hex : ∃ idx : Fin h, (d1 + d2) idx ≠ 0 := by
    by_contra hall
    push Not at hall
    apply hsum_ne
    ext i
    exact hall i
  obtain ⟨idx, hidx⟩ := hex
  have h1 : (d1 + d2) idx = 1 := by
    rcases zmod2_eq_zero_or_one ((d1 + d2) idx) with h0 | h1
    · exact absurd h0 hidx
    · exact h1
  let b2 : BinVec h := Pi.single idx (1 : ZMod 2)
  have hdot : dotProduct (d1 + d2) b2 = 1 := by
    simp [b2, h1]
  -- Compute the product of the four oriented Walsh signs on the 4-cycle.
  have hw_prod :
      orientedWalsh h (a, 0) (d1, 0) * orientedWalsh h (a, b2) (d2, 0) *
      orientedWalsh h (a, b2) (d1, 0) * orientedWalsh h (a, 0) (d2, 0) = -1 := by
    simp only [orientedWalsh, add_zero, dotProduct_zero, walshSign_zero, one_mul, mul_one,
      ← walshSign_add]
    have hdot_sum : dotProduct (a + d2) b2 + dotProduct (a + d1) b2 = dotProduct (d1 + d2) b2 := by
      rw [← add_dotProduct]
      have hvec : (a + d2) + (a + d1) = d1 + d2 := by
        calc (a + d2) + (a + d1) = (a + a) + (d1 + d2) := by abel
          _ = d1 + d2 := by rw [binVec_add_self, zero_add]
      rw [hvec]
    rw [hdot_sum, hdot, walshSign_one]
  -- Product of the four `S` entries is strictly negative.
  have hS_neg :
      S (a, 0) (d1, 0) * S (a, b2) (d2, 0) * S (a, b2) (d1, 0) * S (a, 0) (d2, 0) < 0 := by
    have hp1 := hforce1 0 0
    have hp2 := hforce2 b2 0
    have hp3 := hforce1 b2 0
    have hp4 := hforce2 0 0
    have hprod_pos :
        0 < (orientedWalsh h (a, 0) (d1, 0) * S (a, 0) (d1, 0)) *
            (orientedWalsh h (a, b2) (d2, 0) * S (a, b2) (d2, 0)) *
            (orientedWalsh h (a, b2) (d1, 0) * S (a, b2) (d1, 0)) *
            (orientedWalsh h (a, 0) (d2, 0) * S (a, 0) (d2, 0)) := by positivity
    have hrearr :
        (orientedWalsh h (a, 0) (d1, 0) * S (a, 0) (d1, 0)) *
        (orientedWalsh h (a, b2) (d2, 0) * S (a, b2) (d2, 0)) *
        (orientedWalsh h (a, b2) (d1, 0) * S (a, b2) (d1, 0)) *
        (orientedWalsh h (a, 0) (d2, 0) * S (a, 0) (d2, 0)) =
        (orientedWalsh h (a, 0) (d1, 0) * orientedWalsh h (a, b2) (d2, 0) *
          orientedWalsh h (a, b2) (d1, 0) * orientedWalsh h (a, 0) (d2, 0)) *
        (S (a, 0) (d1, 0) * S (a, b2) (d2, 0) * S (a, b2) (d1, 0) * S (a, 0) (d2, 0)) := by ring
    rw [hrearr, hw_prod] at hprod_pos
    linarith
  by_contra hlt
  have hle1 : S.rank ≤ 1 := by omega
  have hnonneg := (schur_rank_le_one_4cycle_and_rect S hle1 (a, 0) (a, b2) (d1, 0) (d2, 0)).2.1
  linarith

/-- Exact `F_2` six-cycle parity `P_6` from W20-06 Theorem 4.3. -/
def sixCycleParity {h : ℕ} (a1 a2 a3 d1 d2 d3 b1 b2 b3 y1 y2 y3 : BinVec h) : ZMod 2 :=
  dotProduct (d1 + d2) b1 + dotProduct (d2 + d3) b2 + dotProduct (d3 + d1) b3 +
  dotProduct (a1 + a3) y1 + dotProduct (a1 + a2) y2 + dotProduct (a2 + a3) y3

/-- Exact Walsh 6-cycle sign product equals `walshSign (sixCycleParity ...)`. -/
theorem orientedWalsh_six_cycle_prod {h : ℕ} (a1 a2 a3 d1 d2 d3 b1 b2 b3 y1 y2 y3 : BinVec h) :
    orientedWalsh h (a1, b1) (d1, y1) * orientedWalsh h (a2, b2) (d2, y2) *
    orientedWalsh h (a3, b3) (d3, y3) * orientedWalsh h (a1, b1) (d2, y2) *
    orientedWalsh h (a2, b2) (d3, y3) * orientedWalsh h (a3, b3) (d1, y1) =
    walshSign (sixCycleParity a1 a2 a3 d1 d2 d3 b1 b2 b3 y1 y2 y3) := by
  simp only [orientedWalsh, ← walshSign_add]
  congr 1
  simp only [sixCycleParity, dotProduct_add, add_dotProduct]
  have h0 :
      (dotProduct a1 b1 + dotProduct a1 b1) + (dotProduct d1 y1 + dotProduct d1 y1) +
      (dotProduct a2 b2 + dotProduct a2 b2) + (dotProduct d2 y2 + dotProduct d2 y2) +
      (dotProduct a3 b3 + dotProduct a3 b3) + (dotProduct d3 y3 + dotProduct d3 y3) = 0 := by
    simp [zmod2_add_self]
  calc _ =
      ((dotProduct a1 b1 + dotProduct a1 b1) + (dotProduct d1 y1 + dotProduct d1 y1) +
       (dotProduct a2 b2 + dotProduct a2 b2) + (dotProduct d2 y2 + dotProduct d2 y2) +
       (dotProduct a3 b3 + dotProduct a3 b3) + (dotProduct d3 y3 + dotProduct d3 y3)) +
      ((dotProduct d1 b1 + dotProduct d2 b1) + (dotProduct d2 b2 + dotProduct d3 b2) +
       (dotProduct d3 b3 + dotProduct d1 b3) + (dotProduct a1 y1 + dotProduct a3 y1) +
       (dotProduct a1 y2 + dotProduct a2 y2) + (dotProduct a2 y3 + dotProduct a3 y3)) := by ring
    _ = _ := by rw [h0, zero_add]

/-- W20-06 Theorem 4.3 (Cross-matching six-cycle `F_2`-parity exclusion with zero-branching):
1. If `sixCycleParity = 1` and all six cycle entries are residual-forced, then `S.rank >= 2`.
2. Zero-branching exclusion: if `S.rank <= 1` and the three matched entries are nonzero,
   then none of the three cross-coupling entries can vanish. -/
theorem cross_matching_six_cycle_exclusion {h : ℕ}
    (S : Matrix (BinVec h × BinVec h) (BinVec h × BinVec h) ℝ)
    (a1 a2 a3 d1 d2 d3 b1 b2 b3 y1 y2 y3 : BinVec h) :
    (sixCycleParity a1 a2 a3 d1 d2 d3 b1 b2 b3 y1 y2 y3 = 1 →
      0 < orientedWalsh h (a1, b1) (d1, y1) * S (a1, b1) (d1, y1) →
      0 < orientedWalsh h (a2, b2) (d2, y2) * S (a2, b2) (d2, y2) →
      0 < orientedWalsh h (a3, b3) (d3, y3) * S (a3, b3) (d3, y3) →
      0 < orientedWalsh h (a1, b1) (d2, y2) * S (a1, b1) (d2, y2) →
      0 < orientedWalsh h (a2, b2) (d3, y3) * S (a2, b2) (d3, y3) →
      0 < orientedWalsh h (a3, b3) (d1, y1) * S (a3, b3) (d1, y1) →
      2 ≤ S.rank) ∧
    (S.rank ≤ 1 →
      S (a1, b1) (d1, y1) ≠ 0 →
      S (a2, b2) (d2, y2) ≠ 0 →
      S (a3, b3) (d3, y3) ≠ 0 →
      S (a1, b1) (d2, y2) ≠ 0 ∧ S (a2, b2) (d3, y3) ≠ 0 ∧ S (a3, b3) (d1, y1) ≠ 0) := by
  constructor
  · intro hpar h1 h2 h3 h4 h5 h6
    have hprod_pos :
        0 < (orientedWalsh h (a1, b1) (d1, y1) * S (a1, b1) (d1, y1)) *
            (orientedWalsh h (a2, b2) (d2, y2) * S (a2, b2) (d2, y2)) *
            (orientedWalsh h (a3, b3) (d3, y3) * S (a3, b3) (d3, y3)) *
            (orientedWalsh h (a1, b1) (d2, y2) * S (a1, b1) (d2, y2)) *
            (orientedWalsh h (a2, b2) (d3, y3) * S (a2, b2) (d3, y3)) *
            (orientedWalsh h (a3, b3) (d1, y1) * S (a3, b3) (d1, y1)) := by positivity
    have hrearr :
        (orientedWalsh h (a1, b1) (d1, y1) * S (a1, b1) (d1, y1)) *
        (orientedWalsh h (a2, b2) (d2, y2) * S (a2, b2) (d2, y2)) *
        (orientedWalsh h (a3, b3) (d3, y3) * S (a3, b3) (d3, y3)) *
        (orientedWalsh h (a1, b1) (d2, y2) * S (a1, b1) (d2, y2)) *
        (orientedWalsh h (a2, b2) (d3, y3) * S (a2, b2) (d3, y3)) *
        (orientedWalsh h (a3, b3) (d1, y1) * S (a3, b3) (d1, y1)) =
        (orientedWalsh h (a1, b1) (d1, y1) * orientedWalsh h (a2, b2) (d2, y2) *
          orientedWalsh h (a3, b3) (d3, y3) * orientedWalsh h (a1, b1) (d2, y2) *
          orientedWalsh h (a2, b2) (d3, y3) * orientedWalsh h (a3, b3) (d1, y1)) *
        (S (a1, b1) (d1, y1) * S (a2, b2) (d2, y2) * S (a3, b3) (d3, y3) *
          S (a1, b1) (d2, y2) * S (a2, b2) (d3, y3) * S (a3, b3) (d1, y1)) := by ring
    rw [hrearr, orientedWalsh_six_cycle_prod, hpar, walshSign_one] at hprod_pos
    by_contra hlt
    have hle1 : S.rank ≤ 1 := by omega
    have hnonneg := (schur_rank_le_one_6cycle S hle1
      (a1, b1) (a2, b2) (a3, b3) (d1, y1) (d2, y2) (d3, y3)).2
    linarith
  · intro hle1 h1 h2 h3
    obtain ⟨p, q, rfl⟩ := exists_vecMulVec_of_rank_le_one S hle1
    simp only [Matrix.vecMulVec_apply, mul_ne_zero_iff] at h1 h2 h3 ⊢
    exact ⟨⟨h1.1, h2.2⟩, ⟨h2.1, h3.2⟩, ⟨h3.1, h1.2⟩⟩

/-- W20-06 Theorem 4.4 (Different-shift half-block leakage):
if `S` has rank at most `1` and is residual-forced on two off-diagonal blocks
`(a1, d1)` and `(a2, d2)` with distinct shifts `a1 + d1 ≠ a2 + d2`, then `S` is
nowhere zero on `I_{a1} x J_{d2}` and disagrees in sign with `H'` on exactly
`2^(2*h - 1)` (`= T^2 / 2`) entries of `I_{a1} x J_{d2}`. -/
theorem different_shift_half_block_leakage {h : ℕ} (hh : 1 ≤ h)
    (S : Matrix (BinVec h × BinVec h) (BinVec h × BinVec h) ℝ)
    (hr : S.rank ≤ 1) (a1 d1 a2 d2 : BinVec h) (hshift : a1 + d1 ≠ a2 + d2)
    (hforce1 : ∀ b c, 0 < orientedWalsh h (a1, b) (d1, c) * S (a1, b) (d1, c))
    (hforce2 : ∀ b c, 0 < orientedWalsh h (a2, b) (d2, c) * S (a2, b) (d2, c)) :
    (∀ b c, S (a1, b) (d2, c) ≠ 0) ∧
    (Finset.univ.filter (fun p : BinVec h × BinVec h =>
      orientedWalsh h (a1, p.1) (d2, p.2) * S (a1, p.1) (d2, p.2) < 0)).card = 2 ^ (2 * h - 1) := by
  have hnz1 : ∀ b c, S (a1, b) (d1, c) ≠ 0 := fun b c h0 => by
    have := hforce1 b c; rw [h0, mul_zero] at this; exact lt_irrefl 0 this
  have hnz2 : ∀ b c, S (a2, b) (d2, c) ≠ 0 := fun b c h0 => by
    have := hforce2 b c; rw [h0, mul_zero] at this; exact lt_irrefl 0 this
  have hnz_cross : ∀ b c, S (a1, b) (d2, c) ≠ 0 := fun b c =>
    ((schur_rank_le_one_4cycle_and_rect S hr (a1, b) (a2, 0) (d1, 0) (d2, c)).2.2
      (hnz1 b 0) (hnz2 0 c)).1
  have hnz_ref : S (a2, 0) (d1, 0) ≠ 0 :=
    ((schur_rank_le_one_4cycle_and_rect S hr (a1, 0) (a2, 0) (d1, 0) (d2, 0)).2.2
      (hnz1 0 0) (hnz2 0 0)).2
  refine ⟨hnz_cross, ?_⟩
  -- For every `(b, c)`, compare `H'((a1,b),(d2,c)) * S((a1,b),(d2,c))` against the
  -- reference entry `S((a2,0),(d1,0))` via the rank-1 4-cycle identity.
  let refPos : Bool := decide (0 < S (a2, 0) (d1, 0))
  let targetBit : ZMod 2 := if 0 < S (a2, 0) (d1, 0) then 1 else 0
  have hiff : ∀ b c : BinVec h,
      orientedWalsh h (a1, b) (d2, c) * S (a1, b) (d2, c) < 0 ↔
      dotProduct (d1 + d2) b + dotProduct (a1 + a2) c = targetBit := by
    intro b c
    have h4 := (schur_rank_le_one_4cycle_and_rect S hr (a1, b) (a2, 0) (d1, 0) (d2, c)).1
    have hp1 := hforce1 b 0
    have hp2 := hforce2 0 c
    have hprod_id :
        (orientedWalsh h (a1, b) (d2, c) * S (a1, b) (d2, c)) * S (a2, 0) (d1, 0) =
        walshSign (dotProduct (d1 + d2) b + dotProduct (a1 + a2) c) *
          ((orientedWalsh h (a1, b) (d1, 0) * S (a1, b) (d1, 0)) *
           (orientedWalsh h (a2, 0) (d2, c) * S (a2, 0) (d2, c))) := by
      have hw :
          orientedWalsh h (a1, b) (d2, c) *
            (orientedWalsh h (a1, b) (d1, 0) * orientedWalsh h (a2, 0) (d2, c)) =
          walshSign (dotProduct (d1 + d2) b + dotProduct (a1 + a2) c) := by
        simp only [orientedWalsh, add_zero, zero_add, ← walshSign_add]
        congr 1
        simp only [dotProduct_add, add_dotProduct]
        have hc : ∀ z : ZMod 2, z + z = 0 := zmod2_add_self
        have h0 : (dotProduct a1 b + dotProduct a1 b) + (dotProduct d2 c + dotProduct d2 c) = 0 := by
          simp [hc]
        calc _ = ((dotProduct a1 b + dotProduct a1 b) + (dotProduct d2 c + dotProduct d2 c)) +
            ((dotProduct d1 b + dotProduct d2 b) + (dotProduct a1 c + dotProduct a2 c)) := by ring
          _ = _ := by rw [h0, zero_add]
      have hsq1 := walshSign_mul_self (dotProduct (a1 + d1) (b + 0))
      have hsq2 := walshSign_mul_self (dotProduct (a2 + d2) (0 + c))
      calc (orientedWalsh h (a1, b) (d2, c) * S (a1, b) (d2, c)) * S (a2, 0) (d1, 0)
          = orientedWalsh h (a1, b) (d2, c) * (S (a1, b) (d1, 0) * S (a2, 0) (d2, c)) := by
              rw [mul_assoc, ← h4]
        _ = orientedWalsh h (a1, b) (d2, c) *
              (orientedWalsh h (a1, b) (d1, 0) * orientedWalsh h (a1, b) (d1, 0)) *
              (orientedWalsh h (a2, 0) (d2, c) * orientedWalsh h (a2, 0) (d2, c)) *
              (S (a1, b) (d1, 0) * S (a2, 0) (d2, c)) := by
              simp only [orientedWalsh, hsq1, hsq2, mul_one]
        _ = (orientedWalsh h (a1, b) (d2, c) *
              (orientedWalsh h (a1, b) (d1, 0) * orientedWalsh h (a2, 0) (d2, c))) *
              ((orientedWalsh h (a1, b) (d1, 0) * S (a1, b) (d1, 0)) *
               (orientedWalsh h (a2, 0) (d2, c) * S (a2, 0) (d2, c))) := by ring
        _ = _ := by rw [hw]
    have hpos_rhs : 0 < (orientedWalsh h (a1, b) (d1, 0) * S (a1, b) (d1, 0)) *
        (orientedWalsh h (a2, 0) (d2, c) * S (a2, 0) (d2, c)) := mul_pos hp1 hp2
    by_cases href : 0 < S (a2, 0) (d1, 0)
    · simp only [targetBit, href, ↓reduceIte]
      rcases zmod2_eq_zero_or_one (dotProduct (d1 + d2) b + dotProduct (a1 + a2) c) with h0 | h1
      · rw [h0, walshSign_zero, one_mul] at hprod_id
        rw [h0]
        constructor
        · intro hlt
          have hneg : (orientedWalsh h (a1, b) (d2, c) * S (a1, b) (d2, c)) * S (a2, 0) (d1, 0) < 0 :=
            mul_neg_of_neg_of_pos hlt href
          linarith
        · intro hcontra; exact absurd hcontra (by decide)
      · rw [h1, walshSign_one] at hprod_id
        rw [h1]
        constructor
        · intro _; rfl
        · intro _
          by_contra hge
          push Not at hge
          have hnn : 0 ≤ (orientedWalsh h (a1, b) (d2, c) * S (a1, b) (d2, c)) * S (a2, 0) (d1, 0) :=
            mul_nonneg hge (le_of_lt href)
          linarith
    · have href_neg : S (a2, 0) (d1, 0) < 0 := lt_of_le_of_ne (not_lt.mp href) hnz_ref
      simp only [targetBit, href, ↓reduceIte]
      rcases zmod2_eq_zero_or_one (dotProduct (d1 + d2) b + dotProduct (a1 + a2) c) with h0 | h1
      · rw [h0, walshSign_zero, one_mul] at hprod_id
        rw [h0]
        constructor
        · intro _; rfl
        · intro _
          by_contra hge
          push Not at hge
          have hnp : (orientedWalsh h (a1, b) (d2, c) * S (a1, b) (d2, c)) * S (a2, 0) (d1, 0) ≤ 0 :=
            mul_nonpos_of_nonneg_of_nonpos hge (le_of_lt href_neg)
          linarith
      · rw [h1, walshSign_one] at hprod_id
        rw [h1]
        constructor
        · intro hlt
          have hpos : 0 < (orientedWalsh h (a1, b) (d2, c) * S (a1, b) (d2, c)) * S (a2, 0) (d1, 0) :=
            mul_pos_of_neg_of_neg hlt href_neg
          linarith
        · intro hcontra; exact absurd hcontra (by decide)
  -- Since `a1 + d1 ≠ a2 + d2`, at least one of `d1 + d2` or `a1 + a2` is nonzero.
  have hpair_ne : d1 + d2 ≠ 0 ∨ a1 + a2 ≠ 0 := by
    by_contra hboth
    push Not at hboth
    apply hshift
    rw [binVec_eq_of_add_eq_zero hboth.1, binVec_eq_of_add_eq_zero hboth.2]
  have hfilter_eq :
      (Finset.univ.filter (fun p : BinVec h × BinVec h =>
        orientedWalsh h (a1, p.1) (d2, p.2) * S (a1, p.1) (d2, p.2) < 0)) =
      (Finset.univ.filter (fun p : BinVec h × BinVec h =>
        dotProduct (d1 + d2) p.1 + dotProduct (a1 + a2) p.2 = targetBit)) := by
    ext p
    simp [hiff p.1 p.2]
  rw [hfilter_eq]
  have h2pow : 2 * 2 ^ (2 * h - 1) = 2 ^ h * 2 ^ h := by
    calc 2 * 2 ^ (2 * h - 1) = 2 ^ (2 * h) := (pow_two_succ_pred (by omega)).symm
      _ = 2 ^ h * 2 ^ h := by rw [← pow_add]; congr 1; omega
  have hdouble :
      2 * (Finset.univ.filter (fun p : BinVec h × BinVec h =>
        dotProduct (d1 + d2) p.1 + dotProduct (a1 + a2) p.2 = targetBit)).card =
      2 ^ h * 2 ^ h := by
    rcases hpair_ne with hd_ne | ha_ne
    · have hsum_c :
          (Finset.univ.filter (fun p : BinVec h × BinVec h =>
            dotProduct (d1 + d2) p.1 + dotProduct (a1 + a2) p.2 = targetBit)).card =
          ∑ c : BinVec h, (Finset.univ.filter (fun b : BinVec h =>
            dotProduct (d1 + d2) b = targetBit + dotProduct (a1 + a2) c)).card := by
        rw [Finset.card_filter, Fintype.sum_prod_type_right]
        refine Finset.sum_congr rfl fun c _ => ?_
        rw [Finset.card_filter]
        refine Finset.sum_congr rfl fun b _ => ?_
        exact if_congr (zmod2_add_eq_iff _ _ _) rfl rfl
      rw [hsum_c, Finset.mul_sum]
      calc ∑ c : BinVec h, 2 * (Finset.univ.filter (fun b : BinVec h =>
              dotProduct (d1 + d2) b = targetBit + dotProduct (a1 + a2) c)).card
          = ∑ _c : BinVec h, 2 ^ h := by
              refine Finset.sum_congr rfl fun c _ =>
                two_mul_card_dotProduct_eq (d1 + d2) hd_ne _
        _ = 2 ^ h * 2 ^ h := by simp
    · have hsum_b :
          (Finset.univ.filter (fun p : BinVec h × BinVec h =>
            dotProduct (d1 + d2) p.1 + dotProduct (a1 + a2) p.2 = targetBit)).card =
          ∑ b : BinVec h, (Finset.univ.filter (fun c : BinVec h =>
            dotProduct (a1 + a2) c = targetBit + dotProduct (d1 + d2) b)).card := by
        rw [Finset.card_filter, Fintype.sum_prod_type]
        refine Finset.sum_congr rfl fun b _ => ?_
        rw [Finset.card_filter]
        refine Finset.sum_congr rfl fun c _ => ?_
        have hcond : dotProduct (d1 + d2) b + dotProduct (a1 + a2) c = targetBit ↔
            dotProduct (a1 + a2) c = targetBit + dotProduct (d1 + d2) b := by
          rw [add_comm]
          exact zmod2_add_eq_iff _ _ _
        exact if_congr hcond rfl rfl
      rw [hsum_b, Finset.mul_sum]
      calc ∑ b : BinVec h, 2 * (Finset.univ.filter (fun c : BinVec h =>
              dotProduct (a1 + a2) c = targetBit + dotProduct (d1 + d2) b)).card
          = ∑ _b : BinVec h, 2 ^ h := by
              refine Finset.sum_congr rfl fun b _ =>
                two_mul_card_dotProduct_eq (a1 + a2) ha_ne _
        _ = 2 ^ h * 2 ^ h := by simp
  omega

/-! ## Section 5: Explicit Separating Witness Family `W4 = W_coupled` (All Even `k = 2h >= 4`) -/

/-- First standard basis vector `e_1 = (1, 0, ..., 0)` in `F_2^h` (`h >= 2`). -/
def w4E1 (h : ℕ) (hh : 2 ≤ h) : BinVec h :=
  Pi.single ⟨0, by omega⟩ (1 : ZMod 2)

/-- Integer vector `z ∈ ℤ^T` from W20-06 Theorem 5.1:
`z_0 = T`, `z_b = 1` for `b ≠ 0` with `e_1 . b = 0`, and `z_b = -2` for `e_1 . b = 1`. -/
def w4ZInt (h : ℕ) (hh : 2 ≤ h) (b : BinVec h) : ℤ :=
  if b = 0 then (2 ^ h : ℤ)
  else if b ⟨0, by omega⟩ = 0 then 1
  else -2

/-- Real-valued vector `z ∈ ℝ^T` obtained by casting `w4ZInt`. -/
def w4Z (h : ℕ) (hh : 2 ≤ h) (b : BinVec h) : ℝ :=
  (w4ZInt h hh b : ℝ)

/-- Closed-form integer matrix `W4 = W_coupled` of size `2^(2h) x 2^(2h)`:
`X^{(T)}_{(a, b), (d, c)} = 3 * T * [a = d] + z_b * z_c`. -/
def w4MatInt (h : ℕ) (hh : 2 ≤ h) :
    Matrix (BinVec h × BinVec h) (BinVec h × BinVec h) ℤ :=
  Matrix.of fun i j =>
    (if i.1 = j.1 then 3 * (2 ^ h : ℤ) else 0) + w4ZInt h hh i.2 * w4ZInt h hh j.2

/-- Real-valued `W4` matrix cast from `w4MatInt`. -/
def w4Mat (h : ℕ) (hh : 2 ≤ h) :
    Matrix (BinVec h × BinVec h) (BinVec h × BinVec h) ℝ :=
  (w4MatInt h hh).map Int.cast

/-- Explicit integer left factor `U_int` of shape `N x (T + 1)` witnessing `rank <= T + 1`. -/
def w4FactorUInt (h : ℕ) (hh : 2 ≤ h) :
    Matrix (BinVec h × BinVec h) (BinVec h ⊕ Unit) ℤ :=
  Matrix.of fun i k =>
    match k with
    | Sum.inl a' => if i.1 = a' then 3 * (2 ^ h : ℤ) else 0
    | Sum.inr () => w4ZInt h hh i.2

/-- Explicit integer right factor `V_int` of shape `(T + 1) x N` witnessing `rank <= T + 1`. -/
def w4FactorVInt (h : ℕ) (hh : 2 ≤ h) :
    Matrix (BinVec h ⊕ Unit) (BinVec h × BinVec h) ℤ :=
  Matrix.of fun k j =>
    match k with
    | Sum.inl a' => if a' = j.1 then 1 else 0
    | Sum.inr () => w4ZInt h hh j.2

/-- Symmetric real PSD factor `B` of shape `N x (T + 1)` with `w4Mat = B * Bᵀ`. -/
noncomputable def w4PSDFactor (h : ℕ) (hh : 2 ≤ h) :
    Matrix (BinVec h × BinVec h) (BinVec h ⊕ Unit) ℝ :=
  Matrix.of fun i k =>
    match k with
    | Sum.inl a' => if i.1 = a' then Real.sqrt (3 * (2 ^ h : ℝ)) else 0
    | Sum.inr () => w4Z h hh i.2

/-- Exact integer factorization `w4MatInt = U_int * V_int` with inner dimension `T + 1`. -/
theorem w4MatInt_eq_mul (h : ℕ) (hh : 2 ≤ h) :
    w4MatInt h hh = w4FactorUInt h hh * w4FactorVInt h hh := by
  ext ⟨a, b⟩ ⟨d, c⟩
  simp only [w4MatInt, w4FactorUInt, w4FactorVInt, Matrix.mul_apply, Matrix.of_apply,
    Fintype.sum_sum_type, Fintype.sum_unique]
  simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte, mul_ite, mul_one, mul_zero]

/-- Direct rank upper bound `rank(W4) <= T + 1` from the explicit integer factorization
`w4MatInt = w4FactorUInt * w4FactorVInt` of inner dimension `T + 1 = 2^h + 1`. -/
theorem w4Mat_rank_le_of_int_factorization (h : ℕ) (hh : 2 ≤ h) :
    (w4Mat h hh).rank ≤ 2 ^ h + 1 := by
  have hmul : w4Mat h hh =
      (w4FactorUInt h hh).map (Int.cast : ℤ → ℝ) *
      (w4FactorVInt h hh).map (Int.cast : ℤ → ℝ) := by
    ext i j
    rw [w4Mat, w4MatInt_eq_mul h hh, Matrix.map_apply, Matrix.mul_apply, Matrix.mul_apply]
    simp [Int.cast_sum, Int.cast_mul]
  rw [hmul]
  calc ((w4FactorUInt h hh).map (Int.cast : ℤ → ℝ) *
          (w4FactorVInt h hh).map (Int.cast : ℤ → ℝ)).rank
      ≤ ((w4FactorUInt h hh).map (Int.cast : ℤ → ℝ)).rank := Matrix.rank_mul_le_left _ _
    _ ≤ Fintype.card (BinVec h ⊕ Unit) := Matrix.rank_le_card_width _
    _ = 2 ^ h + 1 := by simp [Fintype.card_sum]

/-- Exact symmetric PSD factorization `w4Mat = B * Bᵀ` with inner dimension `T + 1`. -/
theorem w4Mat_eq_psd_mul_transpose (h : ℕ) (hh : 2 ≤ h) :
    w4Mat h hh = w4PSDFactor h hh * (w4PSDFactor h hh)ᵀ := by
  ext ⟨a, b⟩ ⟨d, c⟩
  simp only [w4Mat, w4MatInt, w4PSDFactor, Matrix.map_apply, Matrix.mul_apply,
    Matrix.transpose_apply, Matrix.of_apply, Fintype.sum_sum_type, Fintype.sum_unique, w4Z]
  have hnonneg : (0 : ℝ) ≤ 3 * (2 ^ h : ℝ) := by positivity
  by_cases had : a = d
  · subst had
    simp only [↓reduceIte, ite_mul, mul_ite, zero_mul, mul_zero,
      Finset.sum_ite_eq, Finset.mem_univ, Real.mul_self_sqrt hnonneg]
    push_cast
    ring
  · simp only [had, ↓reduceIte]
    have hzero : ∑ x : BinVec h,
        (if a = x then Real.sqrt (3 * (2 ^ h : ℝ)) else 0) *
        (if d = x then Real.sqrt (3 * (2 ^ h : ℝ)) else 0) = 0 := by
      refine Finset.sum_eq_zero fun x _ => ?_
      by_cases hax : a = x
      · subst hax; simp [Ne.symm had]
      · simp [hax]
    rw [hzero, zero_add]
    push_cast
    ring

/-- W20-06 Theorem 5.1 Item 1: `w4Mat` is symmetric, positive semidefinite, has explicit
integer rank `<= T + 1`, and has exact rank `T + 1 = 2^h + 1` for every `h >= 2`. -/
theorem w4Mat_rank_and_psd (h : ℕ) (hh : 2 ≤ h) :
    (w4Mat h hh).rank = 2 ^ h + 1 ∧
    (w4Mat h hh)ᵀ = w4Mat h hh ∧
    (∀ x : BinVec h × BinVec h → ℝ, 0 ≤ dotProduct x ((w4Mat h hh) *ᵥ x)) := by
  have hfac := w4Mat_eq_psd_mul_transpose h hh
  have hsymm : (w4Mat h hh)ᵀ = w4Mat h hh := by
    rw [hfac, Matrix.transpose_mul, Matrix.transpose_transpose]
  have hpsd : ∀ x : BinVec h × BinVec h → ℝ, 0 ≤ dotProduct x ((w4Mat h hh) *ᵥ x) := by
    intro x
    rw [hfac, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec, Matrix.mulVec_transpose]
    exact Finset.sum_nonneg fun k _ => mul_self_nonneg _
  -- Linear independence of columns of `w4PSDFactor` (= rows of `(w4PSDFactor)ᵀ`).
  have hli : LinearIndependent ℝ (w4PSDFactor h hh)ᵀ.row := by
    rw [Fintype.linearIndependent_iff]
    intro g hg
    have hpt : ∀ a b : BinVec h,
        g (Sum.inl a) * Real.sqrt (3 * (2 ^ h : ℝ)) + g (Sum.inr ()) * w4Z h hh b = 0 := by
      intro a b
      have hval := congr_fun hg (a, b)
      simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Pi.zero_apply,
        Matrix.row_apply, Matrix.transpose_apply, w4PSDFactor, Matrix.of_apply,
        Fintype.sum_sum_type, Fintype.sum_unique] at hval
      simpa [mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ] using hval
    have hnr : g (Sum.inr ()) = 0 := by
      have h0 := hpt 0 0
      have h1 := hpt 0 (w4E1 h hh)
      have hz0 : w4Z h hh 0 = (2 ^ h : ℝ) := by
        simp [w4Z, w4ZInt]
      have hze1 : w4Z h hh (w4E1 h hh) = -2 := by
        simp [w4Z, w4ZInt, w4E1]
      rw [hz0] at h0
      rw [hze1] at h1
      have hpos : (0 : ℝ) < (2 ^ h : ℝ) + 2 := by positivity
      nlinarith
    intro k
    cases k with
    | inr u => cases u; exact hnr
    | inl a =>
      have h0 := hpt a 0
      rw [hnr, zero_mul, add_zero] at h0
      have hsq_pos : 0 < Real.sqrt (3 * (2 ^ h : ℝ)) :=
        Real.sqrt_pos.mpr (by positivity)
      exact (mul_eq_zero.mp h0).resolve_right (ne_of_gt hsq_pos)
  have hrank : (w4Mat h hh).rank = 2 ^ h + 1 := by
    rw [hfac, Matrix.rank_self_mul_transpose, ← Matrix.rank_transpose, hli.rank_matrix]
    simp [Fintype.card_sum]
  exact ⟨hrank, hsymm, hpsd⟩

/-- Exact sign agreement of `w4Z` with `walshSign (e_1 . b)` for every `b ∈ F_2^h`. -/
lemma w4Z_matched_sign_pos (h : ℕ) (hh : 2 ≤ h) (b : BinVec h) :
    0 < walshSign (dotProduct (w4E1 h hh) b) * w4Z h hh b := by
  have hdot : dotProduct (w4E1 h hh) b = b ⟨0, by omega⟩ :=
    single_one_dotProduct ⟨0, by omega⟩ b
  rw [hdot]
  unfold w4Z w4ZInt
  by_cases hb0 : b = 0
  · subst hb0
    simp only [↓reduceIte, Pi.zero_apply, walshSign_zero, one_mul]
    positivity
  · simp only [hb0, ↓reduceIte]
    rcases zmod2_eq_zero_or_one (b ⟨0, by omega⟩) with h0 | h1
    · simp [h0]
    · simp [h1]

/-- W20-06 Theorem 5.1 Item 2 (Part A): diagonal strictness (`>= T > 0`) and
W1 matched-block pointwise Walsh signs (`d = a + e_1`). -/
theorem w4Mat_diag_and_w1_matched (h : ℕ) (hh : 2 ≤ h) :
    (∀ a b c : BinVec h, (2 ^ h : ℝ) ≤ w4Mat h hh (a, b) (a, c) ∧
      0 < w4Mat h hh (a, b) (a, c)) ∧
    (∀ a b c : BinVec h,
      0 < orientedWalsh h (a, b) (a + w4E1 h hh, c) * w4Mat h hh (a, b) (a + w4E1 h hh, c)) := by
  have hT_ge4 : (4 : ℝ) ≤ (2 ^ h : ℝ) := by
    have : (4 : ℕ) ≤ 2 ^ h := by
      calc 4 = 2 ^ 2 := by norm_num
        _ ≤ 2 ^ h := Nat.pow_le_pow_right (by norm_num) hh
    exact_mod_cast this
  constructor
  · intro a b c
    have hval : w4Mat h hh (a, b) (a, c) = 3 * (2 ^ h : ℝ) + w4Z h hh b * w4Z h hh c := by
      simp [w4Mat, w4MatInt, w4Z]
    have hprod_lb : -(2 * (2 ^ h : ℝ)) ≤ w4Z h hh b * w4Z h hh c := by
      have hz_range : ∀ x : BinVec h,
          w4Z h hh x = (2 ^ h : ℝ) ∨ w4Z h hh x = 1 ∨ w4Z h hh x = -2 := by
        intro x
        unfold w4Z w4ZInt
        split_ifs <;> simp
      rcases hz_range b with hb | hb | hb <;> rcases hz_range c with hc | hc | hc <;>
        rw [hb, hc] <;> nlinarith
    rw [hval]
    exact ⟨by linarith, by linarith⟩
  · intro a b c
    have hne : a ≠ a + w4E1 h hh := by
      intro heq
      have h0 : w4E1 h hh = 0 := by
        have h1 := congr_arg (a + ·) heq
        simp only [← add_assoc, binVec_add_self, zero_add] at h1
        exact h1.symm
      have := congr_fun h0 ⟨0, by omega⟩
      simp [w4E1] at this
    have hval : w4Mat h hh (a, b) (a + w4E1 h hh, c) = w4Z h hh b * w4Z h hh c := by
      simp [w4Mat, w4MatInt, w4Z, hne]
    have hadd : a + (a + w4E1 h hh) = w4E1 h hh := by
      rw [← add_assoc, binVec_add_self, zero_add]
    rw [hval, orientedWalsh_factor, hadd]
    have h1 := w4Z_matched_sign_pos h hh b
    have h2 := w4Z_matched_sign_pos h hh c
    have hrearr :
        walshSign (dotProduct (w4E1 h hh) b) * walshSign (dotProduct (w4E1 h hh) c) *
          (w4Z h hh b * w4Z h hh c) =
        (walshSign (dotProduct (w4E1 h hh) b) * w4Z h hh b) *
        (walshSign (dotProduct (w4E1 h hh) c) * w4Z h hh c) := by ring
    rw [hrearr]
    exact mul_pos h1 h2

/-- Exact 1D signed half-block sum positivity for `w4Z` along any nonzero shift `δ ∈ F_2^h`. -/
lemma w4Z_signed_half_sum_pos (h : ℕ) (hh : 2 ≤ h) (δ : BinVec h) (hδ : δ ≠ 0) (s : ZMod 2) :
    0 < ∑ b ∈ Finset.univ.filter (fun b : BinVec h => dotProduct δ b = s),
          walshSign s * w4Z h hh b := by
  by_cases hδe : δ = w4E1 h hh
  · subst hδe
    have hne : (Finset.univ.filter (fun b : BinVec h => dotProduct (w4E1 h hh) b = s)).Nonempty := by
      have hcard := two_mul_card_dotProduct_eq (w4E1 h hh) hδ s
      have hpos : 0 < (Finset.univ.filter (fun b : BinVec h => dotProduct (w4E1 h hh) b = s)).card := by
        have : 0 < 2 ^ h := by positivity
        omega
      exact Finset.card_pos.mp hpos
    refine Finset.sum_pos (fun b hb => ?_) hne
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hb
    rw [← hb]
    exact w4Z_matched_sign_pos h hh b
  · -- `δ ≠ 0` and `δ ≠ e_1`: split the fiber by `b 0 = 0` vs `b 0 = 1`.
    let idx0 : Fin h := ⟨0, by omega⟩
    let S0 := Finset.univ.filter (fun b : BinVec h => b idx0 = 0 ∧ dotProduct δ b = s)
    let S1 := Finset.univ.filter (fun b : BinVec h => b idx0 = 1 ∧ dotProduct δ b = s)
    have hcard0 : S0.card = 2 ^ (h - 2) := card_joint_dotProduct_eq hh δ hδ hδe 0 s
    have hcard1 : S1.card = 2 ^ (h - 2) := card_joint_dotProduct_eq hh δ hδ hδe 1 s
    have hdisj : Disjoint S0 S1 := by
      rw [Finset.disjoint_left]; intro b h0 h1
      simp only [S0, S1, Finset.mem_filter] at h0 h1
      exact absurd (h0.2.1.symm.trans h1.2.1) (by decide)
    have hunion : S0 ∪ S1 = Finset.univ.filter (fun b : BinVec h => dotProduct δ b = s) := by
      ext b
      simp only [S0, S1, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]
      constructor
      · rintro (⟨_, hd⟩ | ⟨_, hd⟩) <;> exact hd
      · intro hd
        rcases zmod2_eq_zero_or_one (b idx0) with h0 | h1
        · left; exact ⟨h0, hd⟩
        · right; exact ⟨h1, hd⟩
    rw [← hunion, Finset.sum_union hdisj, ← Finset.mul_sum, ← Finset.mul_sum]
    have hsum1 : ∑ b ∈ S1, w4Z h hh b = -(2 : ℝ) * (2 ^ (h - 2) : ℕ) := by
      have hconst : ∀ b ∈ S1, w4Z h hh b = -2 := by
        intro b hb
        simp only [S1, Finset.mem_filter] at hb
        have hne0 : b ≠ 0 := by
          intro hz; subst hz; simp at hb
        have hne_idx : b idx0 ≠ 0 := by rw [hb.2.1]; decide
        simp [w4Z, w4ZInt, hne0, idx0, hne_idx]
      rw [Finset.sum_congr rfl hconst, Finset.sum_const, hcard1, nsmul_eq_mul]
      ring
    rcases zmod2_eq_zero_or_one s with rfl | rfl
    · -- `s = 0`: `0 ∈ S0` has value `2^h`, the remaining `2^(h-2) - 1` elements have value `1`.
      have h0mem : (0 : BinVec h) ∈ S0 := by
        simp [S0]
      have hsum0 : ∑ b ∈ S0, w4Z h hh b = (2 ^ h : ℝ) + ((2 ^ (h - 2) : ℕ) : ℝ) - 1 := by
        rw [← Finset.add_sum_erase _ _ h0mem]
        have hz0 : w4Z h hh 0 = (2 ^ h : ℝ) := by simp [w4Z, w4ZInt]
        have hrest : ∀ b ∈ S0.erase 0, w4Z h hh b = 1 := by
          intro b hb
          rw [Finset.mem_erase] at hb
          simp only [S0, Finset.mem_filter] at hb
          simp [w4Z, w4ZInt, hb.1, idx0, hb.2.2.1]
        rw [hz0, Finset.sum_congr rfl hrest, Finset.sum_const, Finset.card_erase_of_mem h0mem,
          hcard0, nsmul_eq_mul, mul_one]
        have hpos2 : 1 ≤ 2 ^ (h - 2) := Nat.one_le_pow _ _ (by norm_num)
        rw [Nat.cast_sub hpos2, Nat.cast_one]
        ring
      have hpow : (2 ^ h : ℝ) = 4 * ((2 ^ (h - 2) : ℕ) : ℝ) := by
        exact_mod_cast pow_two_sub_two hh
      have hpos2 : (1 : ℝ) ≤ ((2 ^ (h - 2) : ℕ) : ℝ) := by
        exact_mod_cast Nat.one_le_pow (h - 2) 2 (by norm_num)
      rw [hsum0, hsum1, walshSign_zero, one_mul, one_mul, hpow]
      linarith
    · -- `s = 1`: `0 ∉ S0`, so all `2^(h-2)` elements of `S0` have value `1`.
      have hsum0 : ∑ b ∈ S0, w4Z h hh b = ((2 ^ (h - 2) : ℕ) : ℝ) := by
        have hconst : ∀ b ∈ S0, w4Z h hh b = 1 := by
          intro b hb
          simp only [S0, Finset.mem_filter] at hb
          have hne0 : b ≠ 0 := by
            intro hz; subst hz
            simp only [dotProduct_zero] at hb
            exact absurd hb.2.2 (by decide)
          simp [w4Z, w4ZInt, hne0, idx0, hb.2.1]
        rw [Finset.sum_congr rfl hconst, Finset.sum_const, hcard0, nsmul_eq_mul, mul_one]
      have hpos2 : (0 : ℝ) < ((2 ^ (h - 2) : ℕ) : ℝ) := by positivity
      rw [hsum0, hsum1, walshSign_one]
      linarith

/-- W20-06 Theorem 5.1 Item 2 (Part B, W2 property): across every one of the `T(T - 1)`
off-diagonal blocks `a ≠ d`, all four signed quadrant sums of `H' * w4Mat` are
strictly positive simultaneously. -/
theorem w4Mat_w2_four_quadrant_sums_pos (h : ℕ) (hh : 2 ≤ h)
    (a d : BinVec h) (had : a ≠ d) (sr sc : ZMod 2) :
    0 < ∑ b ∈ Finset.univ.filter (fun b : BinVec h => dotProduct (a + d) b = sr),
        ∑ c ∈ Finset.univ.filter (fun c : BinVec h => dotProduct (a + d) c = sc),
          orientedWalsh h (a, b) (d, c) * w4Mat h hh (a, b) (d, c) := by
  have hδ : a + d ≠ 0 := fun h0 => had (binVec_eq_of_add_eq_zero h0)
  have hfac :
      ∑ b ∈ Finset.univ.filter (fun b : BinVec h => dotProduct (a + d) b = sr),
      ∑ c ∈ Finset.univ.filter (fun c : BinVec h => dotProduct (a + d) c = sc),
        orientedWalsh h (a, b) (d, c) * w4Mat h hh (a, b) (d, c) =
      (∑ b ∈ Finset.univ.filter (fun b : BinVec h => dotProduct (a + d) b = sr),
        walshSign sr * w4Z h hh b) *
      (∑ c ∈ Finset.univ.filter (fun c : BinVec h => dotProduct (a + d) c = sc),
        walshSign sc * w4Z h hh c) := by
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun b hb => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun c hc => ?_
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hb hc
    rw [orientedWalsh_factor, hb, hc]
    have hval : w4Mat h hh (a, b) (d, c) = w4Z h hh b * w4Z h hh c := by
      simp [w4Mat, w4MatInt, w4Z, had]
    rw [hval]
    ring
  rw [hfac]
  exact mul_pos (w4Z_signed_half_sum_pos h hh (a + d) hδ sr)
    (w4Z_signed_half_sum_pos h hh (a + d) hδ sc)

/-! ### W4 Shared Invertible Block-Mean Pivot `M` and Rank-1 Schur Complement `S` -/

/-- Exact mean `z_bar = (2^(h-1) - 1) / 2^h > 0` of the W4 vector `z`. -/
noncomputable def w4ZBar (h : ℕ) : ℝ :=
  ((2 ^ (h - 1) : ℝ) - 1) / (2 ^ h : ℝ)

lemma w4ZBar_pos {h : ℕ} (hh : 2 ≤ h) : 0 < w4ZBar h := by
  unfold w4ZBar
  have hge2 : (2 : ℝ) ≤ (2 ^ (h - 1) : ℝ) := by
    have : (2 : ℕ) ≤ 2 ^ (h - 1) := by
      calc 2 = 2 ^ 1 := by norm_num
        _ ≤ 2 ^ (h - 1) := Nat.pow_le_pow_right (by norm_num) (by omega)
    exact_mod_cast this
  exact div_pos (by linarith) (by positivity)

/-- Exact sum of `w4Z` over `F_2^h` equals `2^(h-1) - 1 = T * z_bar`. -/
theorem sum_w4Z (h : ℕ) (hh : 2 ≤ h) :
    ∑ b : BinVec h, w4Z h hh b = (2 ^ (h - 1) : ℝ) - 1 := by
  let idx0 : Fin h := ⟨0, by omega⟩
  let A0 := Finset.univ.filter (fun b : BinVec h => b idx0 = 0)
  let A1 := Finset.univ.filter (fun b : BinVec h => b idx0 = 1)
  have he1_ne : w4E1 h hh ≠ 0 := by
    intro hz; have := congr_fun hz idx0; simp [w4E1, idx0] at this
  have hcard0 : A0.card = 2 ^ (h - 1) := by
    have h1 := two_mul_card_dotProduct_eq (w4E1 h hh) he1_ne 0
    have hfilt : A0 = Finset.univ.filter (fun b : BinVec h => dotProduct (w4E1 h hh) b = 0) := by
      ext b
      simp only [A0, Finset.mem_filter, Finset.mem_univ, true_and]
      rw [show dotProduct (w4E1 h hh) b = b idx0 from single_one_dotProduct idx0 b]
    rw [hfilt]
    have hpow : 2 ^ h = 2 * 2 ^ (h - 1) := pow_two_succ_pred (by omega)
    omega
  have hcard1 : A1.card = 2 ^ (h - 1) := by
    have h1 := two_mul_card_dotProduct_eq (w4E1 h hh) he1_ne 1
    have hfilt : A1 = Finset.univ.filter (fun b : BinVec h => dotProduct (w4E1 h hh) b = 1) := by
      ext b
      simp only [A1, Finset.mem_filter, Finset.mem_univ, true_and]
      rw [show dotProduct (w4E1 h hh) b = b idx0 from single_one_dotProduct idx0 b]
    rw [hfilt]
    have hpow : 2 ^ h = 2 * 2 ^ (h - 1) := pow_two_succ_pred (by omega)
    omega
  have hdisj : Disjoint A0 A1 := by
    rw [Finset.disjoint_left]; intro b h0 h1
    simp only [A0, A1, Finset.mem_filter] at h0 h1
    exact absurd (h0.2.symm.trans h1.2) (by decide)
  have hunion : A0 ∪ A1 = Finset.univ := by
    ext b
    simp only [A0, A1, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
    exact zmod2_eq_zero_or_one (b idx0)
  rw [← hunion, Finset.sum_union hdisj]
  have h0mem : (0 : BinVec h) ∈ A0 := by simp [A0]
  have hsum0 : ∑ b ∈ A0, w4Z h hh b = (2 ^ h : ℝ) + ((2 ^ (h - 1) : ℕ) : ℝ) - 1 := by
    rw [← Finset.add_sum_erase _ _ h0mem]
    have hz0 : w4Z h hh 0 = (2 ^ h : ℝ) := by simp [w4Z, w4ZInt]
    have hrest : ∀ b ∈ A0.erase 0, w4Z h hh b = 1 := by
      intro b hb
      rw [Finset.mem_erase] at hb
      simp only [A0, Finset.mem_filter] at hb
      simp [w4Z, w4ZInt, hb.1, idx0, hb.2.2]
    rw [hz0, Finset.sum_congr rfl hrest, Finset.sum_const, Finset.card_erase_of_mem h0mem,
      hcard0, nsmul_eq_mul, mul_one]
    have hpos1 : 1 ≤ 2 ^ (h - 1) := Nat.one_le_pow _ _ (by norm_num)
    rw [Nat.cast_sub hpos1, Nat.cast_one]
    ring
  have hsum1 : ∑ b ∈ A1, w4Z h hh b = -(2 : ℝ) * ((2 ^ (h - 1) : ℕ) : ℝ) := by
    have hconst : ∀ b ∈ A1, w4Z h hh b = -2 := by
      intro b hb
      simp only [A1, Finset.mem_filter] at hb
      have hne0 : b ≠ 0 := by intro hz; subst hz; simp at hb
      have hne_i : b idx0 ≠ 0 := by rw [hb.2]; decide
      simp [w4Z, w4ZInt, hne0, idx0, hne_i]
    rw [Finset.sum_congr rfl hconst, Finset.sum_const, hcard1, nsmul_eq_mul]
    ring
  have hpow : (2 ^ h : ℝ) = 2 * ((2 ^ (h - 1) : ℕ) : ℝ) := by
    exact_mod_cast pow_two_succ_pred (show 1 ≤ h by omega)
  rw [hsum0, hsum1, hpow]
  push_cast
  ring

/-- Block-mean `T x T` pivot matrix `M` of `W4`. -/
noncomputable def w4Pivot (h : ℕ) (hh : 2 ≤ h) : Matrix (BinVec h) (BinVec h) ℝ :=
  Matrix.of fun a d =>
    (1 / ((2 ^ h : ℝ) * (2 ^ h : ℝ))) *
      ∑ b : BinVec h, ∑ c : BinVec h, w4Mat h hh (a, b) (d, c)

/-- Explicit closed-form inverse `M⁻¹` of `w4Pivot`. -/
noncomputable def w4PivotInv (h : ℕ) : Matrix (BinVec h) (BinVec h) ℝ :=
  Matrix.of fun a d =>
    (if a = d then 1 / (3 * (2 ^ h : ℝ)) else 0) -
      (w4ZBar h) ^ 2 / (3 * (2 ^ h : ℝ) * (3 * (2 ^ h : ℝ) + (2 ^ h : ℝ) * (w4ZBar h) ^ 2))

/-- Row-block average matrix `row_avg` of shape `N x T`. -/
noncomputable def w4RowAvg (h : ℕ) (hh : 2 ≤ h) :
    Matrix (BinVec h × BinVec h) (BinVec h) ℝ :=
  Matrix.of fun i d => (1 / (2 ^ h : ℝ)) * ∑ c : BinVec h, w4Mat h hh i (d, c)

/-- Column-block average matrix `col_avg` of shape `T x N`. -/
noncomputable def w4ColAvg (h : ℕ) (hh : 2 ≤ h) :
    Matrix (BinVec h) (BinVec h × BinVec h) ℝ :=
  Matrix.of fun a j => (1 / (2 ^ h : ℝ)) * ∑ b : BinVec h, w4Mat h hh (a, b) j

/-- Shared-pivot Schur complement `S = W4 - row_avg * M⁻¹ * col_avg`. -/
noncomputable def w4Schur (h : ℕ) (hh : 2 ≤ h) :
    Matrix (BinVec h × BinVec h) (BinVec h × BinVec h) ℝ :=
  w4Mat h hh - w4RowAvg h hh * w4PivotInv h * w4ColAvg h hh

/-- Closed-form formula for `w4Pivot`: `M = 3 * T * I_T + z_bar^2 * J_T`. -/
theorem w4Pivot_apply (h : ℕ) (hh : 2 ≤ h) (a d : BinVec h) :
    w4Pivot h hh a d = (if a = d then 3 * (2 ^ h : ℝ) else 0) + (w4ZBar h) ^ 2 := by
  have hT_ne : (2 ^ h : ℝ) ≠ 0 := by positivity
  simp only [w4Pivot, Matrix.of_apply, w4Mat, w4MatInt, Matrix.map_apply]
  have hsum :
      ∑ b : BinVec h, ∑ c : BinVec h,
        (((if a = d then 3 * (2 ^ h : ℤ) else 0) + w4ZInt h hh b * w4ZInt h hh c : ℤ) : ℝ) =
      (if a = d then 3 * (2 ^ h : ℝ) else 0) * ((2 ^ h : ℝ) * (2 ^ h : ℝ)) +
      (∑ b : BinVec h, w4Z h hh b) * (∑ c : BinVec h, w4Z h hh c) := by
    push_cast
    simp_rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, card_binVec,
      nsmul_eq_mul, w4Z]
    congr 1
    · split_ifs <;> push_cast <;> ring
    · rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun b _ => by rw [Finset.mul_sum]
  rw [hsum, sum_w4Z h hh]
  unfold w4ZBar
  field_simp [hT_ne]

/-- Closed-form formulas for `w4RowAvg` and `w4ColAvg`. -/
lemma w4RowAvg_apply (h : ℕ) (hh : 2 ≤ h) (a b d : BinVec h) :
    w4RowAvg h hh (a, b) d =
      (if a = d then 3 * (2 ^ h : ℝ) else 0) + w4Z h hh b * w4ZBar h := by
  have hT_ne : (2 ^ h : ℝ) ≠ 0 := by positivity
  simp only [w4RowAvg, Matrix.of_apply, w4Mat, w4MatInt, Matrix.map_apply]
  push_cast
  simp_rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, card_binVec,
    nsmul_eq_mul, ← Finset.mul_sum]
  change (1 / (2 ^ h : ℝ)) *
      ((2 ^ h : ℕ) * (if a = d then 3 * (2 ^ h : ℝ) else 0) +
        w4Z h hh b * (∑ c : BinVec h, w4Z h hh c)) = _
  rw [sum_w4Z h hh]
  unfold w4ZBar
  push_cast
  field_simp [hT_ne]

lemma w4ColAvg_apply (h : ℕ) (hh : 2 ≤ h) (a d c : BinVec h) :
    w4ColAvg h hh a (d, c) =
      (if a = d then 3 * (2 ^ h : ℝ) else 0) + w4ZBar h * w4Z h hh c := by
  have hT_ne : (2 ^ h : ℝ) ≠ 0 := by positivity
  simp only [w4ColAvg, Matrix.of_apply, w4Mat, w4MatInt, Matrix.map_apply]
  push_cast
  simp_rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, card_binVec,
    nsmul_eq_mul, ← Finset.sum_mul]
  change (1 / (2 ^ h : ℝ)) *
      ((2 ^ h : ℕ) * (if a = d then 3 * (2 ^ h : ℝ) else 0) +
        (∑ b : BinVec h, w4Z h hh b) * w4Z h hh c) = _
  rw [sum_w4Z h hh]
  unfold w4ZBar
  push_cast
  field_simp [hT_ne]

/-- W20-06 Theorem 5.1 Item 3 (Part A): `w4Pivot` is invertible with exact inverse
`w4PivotInv` and strictly positive determinant
`det(M) = (3 * T)^(T - 1) * (3 * T + T * z_bar^2) > 0`. -/
theorem w4Pivot_invertible_and_det (h : ℕ) (hh : 2 ≤ h) :
    w4Pivot h hh * w4PivotInv h = 1 ∧
    w4PivotInv h * w4Pivot h hh = 1 ∧
    (w4Pivot h hh).det =
      (3 * (2 ^ h : ℝ)) ^ (2 ^ h - 1) *
        (3 * (2 ^ h : ℝ) + (2 ^ h : ℝ) * (w4ZBar h) ^ 2) ∧
    0 < (w4Pivot h hh).det := by
  set T : ℝ := (2 ^ h : ℝ)
  set zb : ℝ := w4ZBar h
  have hT_pos : 0 < T := by positivity
  have hden_pos : 0 < 3 * T + T * zb ^ 2 := by positivity
  have hmul_right : w4Pivot h hh * w4PivotInv h = 1 := by
    ext a d
    simp only [Matrix.mul_apply, Matrix.one_apply, w4Pivot_apply h hh, w4PivotInv, Matrix.of_apply]
    change ∑ x : BinVec h, ((if a = x then 3 * T else 0) + zb ^ 2) *
      ((if x = d then 1 / (3 * T) else 0) - zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) =
      if a = d then 1 else 0
    have hexp :
        ∑ x : BinVec h, ((if a = x then 3 * T else 0) + zb ^ 2) *
          ((if x = d then 1 / (3 * T) else 0) - zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) =
        (if a = d then (1 : ℝ) else 0) - (3 * T) * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) +
        zb ^ 2 * (1 / (3 * T)) - T * (zb ^ 2 * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2)))) := by
      have hterm : ∀ x : BinVec h,
          ((if a = x then 3 * T else 0) + zb ^ 2) *
            ((if x = d then 1 / (3 * T) else 0) - zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) =
          (if a = x then 3 * T else 0) * (if x = d then 1 / (3 * T) else 0) -
          (if a = x then 3 * T else 0) * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) +
          zb ^ 2 * (if x = d then 1 / (3 * T) else 0) -
          zb ^ 2 * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) := fun x => by ring
      simp_rw [hterm, Finset.sum_sub_distrib, Finset.sum_add_distrib, Finset.sum_sub_distrib]
      have hs1 : ∑ x : BinVec h,
          (if a = x then 3 * T else 0) * (if x = d then 1 / (3 * T) else 0) =
          if a = d then 1 else 0 := by
        simp only [ite_mul, zero_mul, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte]
        by_cases had : a = d
        · subst had; simp; field_simp [ne_of_gt hT_pos]
        · simp [had]
      have hs2 : ∑ x : BinVec h,
          (if a = x then 3 * T else 0) * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) =
          (3 * T) * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) := by
        simp [ite_mul, zero_mul]
      have hs3 : ∑ x : BinVec h, zb ^ 2 * (if x = d then 1 / (3 * T) else 0) =
          zb ^ 2 * (1 / (3 * T)) := by
        simp [mul_ite, mul_zero]
      have hs4 : ∑ _x : BinVec h, zb ^ 2 * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) =
          T * (zb ^ 2 * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2)))) := by
        simp [Finset.sum_const, nsmul_eq_mul, T]
      rw [hs1, hs2, hs3, hs4]
    rw [hexp]
    have hzero :
        -(3 * T) * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2))) +
        zb ^ 2 * (1 / (3 * T)) - T * (zb ^ 2 * (zb ^ 2 / (3 * T * (3 * T + T * zb ^ 2)))) = 0 := by
      field_simp [ne_of_gt hT_pos, ne_of_gt hden_pos]
      ring
    linarith
  have hmul_left : w4PivotInv h * w4Pivot h hh = 1 := by
    have hM_symm : (w4Pivot h hh)ᵀ = w4Pivot h hh := by
      ext a d; simp [w4Pivot_apply h hh, eq_comm]
    have hMinv_symm : (w4PivotInv h)ᵀ = w4PivotInv h := by
      ext a d; simp [w4PivotInv, eq_comm]
    calc w4PivotInv h * w4Pivot h hh
        = (w4PivotInv h)ᵀ * (w4Pivot h hh)ᵀ := by rw [hM_symm, hMinv_symm]
      _ = (w4Pivot h hh * w4PivotInv h)ᵀ := (Matrix.transpose_mul _ _).symm
      _ = 1 := by rw [hmul_right, Matrix.transpose_one]
  -- Determinant via `Matrix.det_add_replicateCol_mul_replicateRow`.
  have hdet :
      (w4Pivot h hh).det = (3 * T) ^ (2 ^ h - 1) * (3 * T + T * zb ^ 2) := by
    let D : Matrix (BinVec h) (BinVec h) ℝ := (3 * T) • (1 : Matrix (BinVec h) (BinVec h) ℝ)
    have hD_det : D.det = (3 * T) ^ (2 ^ h) := by
      simp [D]
    have hD_unit : IsUnit D.det := by
      rw [hD_det]
      exact IsUnit.mk0 _ (by positivity)
    have hD_inv : D⁻¹ = (1 / (3 * T)) • (1 : Matrix (BinVec h) (BinVec h) ℝ) := by
      refine Matrix.inv_eq_right_inv ?_
      ext a d
      simp only [D, Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul, Matrix.smul_apply,
        Matrix.one_apply, smul_eq_mul]
      by_cases had : a = d
      · subst had; simp; field_simp [ne_of_gt hT_pos]
      · simp [had]
    have hdecomp : w4Pivot h hh =
        D + Matrix.replicateCol Unit (fun _ : BinVec h => zb) *
            Matrix.replicateRow Unit (fun _ : BinVec h => zb) := by
      ext a d
      rw [w4Pivot_apply h hh a d]
      simp [D, T, zb, Matrix.mul_apply, Matrix.one_apply, Matrix.replicateCol_apply,
        Matrix.replicateRow_apply, sq]
    rw [hdecomp, Matrix.det_add_replicateCol_mul_replicateRow hD_unit, hD_det, hD_inv]
    have h1x1 :
        ((1 : Matrix Unit Unit ℝ) +
          Matrix.replicateRow Unit (fun _ : BinVec h => zb) *
            ((1 / (3 * T)) • (1 : Matrix (BinVec h) (BinVec h) ℝ)) *
          Matrix.replicateCol Unit (fun _ : BinVec h => zb)).det =
        1 + (T * zb ^ 2) / (3 * T) := by
      rw [Matrix.det_unique]
      simp only [Matrix.add_apply, Matrix.one_apply_eq, Matrix.mul_apply, Matrix.smul_apply,
        Matrix.one_apply, Matrix.replicateRow_apply, Matrix.replicateCol_apply, smul_eq_mul,
        mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte,
        Finset.sum_const, Finset.card_univ, card_binVec, nsmul_eq_mul]
      push_cast [T]
      field_simp [ne_of_gt hT_pos]
    rw [h1x1]
    have hpow : (3 * T) ^ (2 ^ h) = (3 * T) ^ (2 ^ h - 1) * (3 * T) := by
      have hge1 : 1 ≤ 2 ^ h := Nat.one_le_pow _ _ (by norm_num)
      conv_lhs => rw [show 2 ^ h = (2 ^ h - 1) + 1 by omega, pow_succ]
    rw [hpow]
    field_simp [ne_of_gt hT_pos]
  have hdet_pos : 0 < (w4Pivot h hh).det := by
    rw [hdet]
    positivity
  exact ⟨hmul_right, hmul_left, hdet, hdet_pos⟩

/-- W20-06 Theorem 5.1 Item 3 (Part B): exact closed-form rank-1 Schur complement formula
`S_{(a,b),(d,c)} = (3 / (3 + z_bar^2)) * (z_b - z_bar) * (z_c - z_bar)`, exact rank 1,
exact zero-mean block conservation, and 4/6-cycle & rectangular-support consistency. -/
theorem w4Schur_closed_form_and_properties (h : ℕ) (hh : 2 ≤ h) :
    (∀ a b d c : BinVec h,
      w4Schur h hh (a, b) (d, c) =
        (3 / (3 + (w4ZBar h) ^ 2)) * (w4Z h hh b - w4ZBar h) * (w4Z h hh c - w4ZBar h)) ∧
    (w4Schur h hh).rank = 1 ∧
    (∀ a d c : BinVec h, ∑ b : BinVec h, w4Schur h hh (a, b) (d, c) = 0) ∧
    (∀ a b d : BinVec h, ∑ c : BinVec h, w4Schur h hh (a, b) (d, c) = 0) ∧
    (∀ i1 i2 i3 j1 j2 j3 : BinVec h × BinVec h,
      w4Schur h hh i1 j1 * w4Schur h hh i2 j2 = w4Schur h hh i1 j2 * w4Schur h hh i2 j1 ∧
      w4Schur h hh i1 j1 * w4Schur h hh i2 j2 * w4Schur h hh i3 j3 =
        w4Schur h hh i1 j2 * w4Schur h hh i2 j3 * w4Schur h hh i3 j1) := by
  set T : ℝ := (2 ^ h : ℝ)
  set zb : ℝ := w4ZBar h
  have hT_pos : 0 < T := by positivity
  have hden_pos : 0 < 3 * T + T * zb ^ 2 := by positivity
  have h3z_pos : 0 < 3 + zb ^ 2 := by positivity
  have hM_mul := (w4Pivot_invertible_and_det h hh).1
  have hM_mul_l := (w4Pivot_invertible_and_det h hh).2.1
  -- Row sum of `w4PivotInv` equals `1 / (3 * T + T * zb^2)`.
  have hMinv_row_sum : ∀ p : BinVec h,
      ∑ q : BinVec h, w4PivotInv h p q = 1 / (3 * T + T * zb ^ 2) := by
    intro p
    simp only [w4PivotInv, Matrix.of_apply, Finset.sum_sub_distrib, Finset.sum_ite_eq,
      Finset.mem_univ, ↓reduceIte, Finset.sum_const, Finset.card_univ, card_binVec, nsmul_eq_mul]
    push_cast [T, zb]
    field_simp [ne_of_gt hT_pos, ne_of_gt hden_pos]
    ring
  have hMinv_tot_sum :
      ∑ p : BinVec h, ∑ q : BinVec h, w4PivotInv h p q = 1 / (3 + zb ^ 2) := by
    simp_rw [hMinv_row_sum]
    simp only [Finset.sum_const, Finset.card_univ, card_binVec, nsmul_eq_mul]
    push_cast [T]
    field_simp [ne_of_gt hT_pos, ne_of_gt hden_pos, ne_of_gt h3z_pos]
  have hclosed : ∀ a b d c : BinVec h,
      w4Schur h hh (a, b) (d, c) =
        (3 / (3 + zb ^ 2)) * (w4Z h hh b - zb) * (w4Z h hh c - zb) := by
    intro a b d c
    set db : ℝ := w4Z h hh b - zb
    set dc : ℝ := w4Z h hh c - zb
    have hrow : ∀ p : BinVec h, w4RowAvg h hh (a, b) p = w4Pivot h hh a p + db * zb := by
      intro p
      rw [w4RowAvg_apply, w4Pivot_apply]
      dsimp only [db, zb]
      ring
    have hcol : ∀ q : BinVec h, w4ColAvg h hh q (d, c) = w4Pivot h hh q d + zb * dc := by
      intro q
      rw [w4ColAvg_apply, w4Pivot_apply]
      dsimp only [dc, zb]
      ring
    -- Compute `(w4RowAvg * w4PivotInv * w4ColAvg) (a, b) (d, c)`.
    have hL :
        (w4RowAvg h hh * w4PivotInv h * w4ColAvg h hh) (a, b) (d, c) =
        w4Pivot h hh a d + zb * dc + db * zb + (zb ^ 2 / (3 + zb ^ 2)) * db * dc := by
      simp only [Matrix.mul_apply]
      have h1 :
          ∑ q : BinVec h, (∑ p : BinVec h, w4RowAvg h hh (a, b) p * w4PivotInv h p q) *
            w4ColAvg h hh q (d, c) =
          ∑ q : BinVec h,
            ((if a = q then (1 : ℝ) else 0) + db * zb * (1 / (3 * T + T * zb ^ 2))) *
            (w4Pivot h hh q d + zb * dc) := by
        refine Finset.sum_congr rfl fun q _ => ?_
        rw [hcol q]
        congr 1
        simp_rw [hrow, add_mul, Finset.sum_add_distrib]
        have hMp : ∑ p : BinVec h, w4Pivot h hh a p * w4PivotInv h p q =
            if a = q then 1 else 0 := by
          have := congr_fun (congr_fun hM_mul a) q
          simpa [Matrix.mul_apply, Matrix.one_apply] using this
        have hMinv_col_sum : ∑ p : BinVec h, w4PivotInv h p q = 1 / (3 * T + T * zb ^ 2) := by
          have hsym : ∀ p, w4PivotInv h p q = w4PivotInv h q p := by
            intro p; simp [w4PivotInv, eq_comm]
          simp_rw [hsym]
          exact hMinv_row_sum q
        rw [hMp, ← Finset.mul_sum, hMinv_col_sum]
      rw [h1]
      have h2 :
          ∑ q : BinVec h,
            ((if a = q then (1 : ℝ) else 0) + db * zb * (1 / (3 * T + T * zb ^ 2))) *
            (w4Pivot h hh q d + zb * dc) =
          (w4Pivot h hh a d + zb * dc) +
          db * zb * (1 / (3 * T + T * zb ^ 2)) *
            (∑ q : BinVec h, (w4Pivot h hh q d + zb * dc)) := by
        calc ∑ q : BinVec h,
                ((if a = q then (1 : ℝ) else 0) + db * zb * (1 / (3 * T + T * zb ^ 2))) *
                (w4Pivot h hh q d + zb * dc)
            = (∑ q : BinVec h, (if a = q then (1 : ℝ) else 0) * (w4Pivot h hh q d + zb * dc)) +
              (∑ q : BinVec h, db * zb * (1 / (3 * T + T * zb ^ 2)) * (w4Pivot h hh q d + zb * dc)) := by
                simp_rw [add_mul, Finset.sum_add_distrib]
          _ = (w4Pivot h hh a d + zb * dc) +
              db * zb * (1 / (3 * T + T * zb ^ 2)) *
                (∑ q : BinVec h, (w4Pivot h hh q d + zb * dc)) := by
                simp [ite_mul, ← Finset.mul_sum]
      have hM_col_sum : ∑ q : BinVec h, w4Pivot h hh q d = 3 * T + T * zb ^ 2 := by
        simp_rw [w4Pivot_apply h hh, Finset.sum_add_distrib]
        simp [Finset.sum_ite_eq', Finset.sum_const, Finset.card_univ, nsmul_eq_mul, T, zb]
      have hsum_q : ∑ q : BinVec h, (w4Pivot h hh q d + zb * dc) =
          (3 * T + T * zb ^ 2) + T * (zb * dc) := by
        rw [Finset.sum_add_distrib, hM_col_sum]
        simp [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, T]
      rw [h2, hsum_q]
      field_simp [ne_of_gt hT_pos, ne_of_gt hden_pos, ne_of_gt h3z_pos]
      ring
    have hX : w4Mat h hh (a, b) (d, c) =
        w4Pivot h hh a d + zb * dc + db * zb + db * dc := by
      rw [w4Pivot_apply h hh a d]
      simp only [w4Mat, w4MatInt, Matrix.map_apply, Matrix.of_apply]
      dsimp only [db, dc, zb, w4Z]
      push_cast
      ring
    simp only [w4Schur, Matrix.sub_apply]
    rw [hX, hL]
    field_simp [ne_of_gt h3z_pos]
    ring
  -- Outer-product form and exact rank 1.
  have hvec : w4Schur h hh =
      Matrix.vecMulVec (fun i => (3 / (3 + zb ^ 2)) * (w4Z h hh i.2 - zb))
        (fun j => w4Z h hh j.2 - zb) := by
    ext ⟨a, b⟩ ⟨d, c⟩
    simpa [Matrix.vecMulVec_apply] using hclosed a b d c
  have hrank_le : (w4Schur h hh).rank ≤ 1 := by
    rw [hvec]
    exact Matrix.rank_vecMulVec_le _ _
  have hrank_eq : (w4Schur h hh).rank = 1 := by
    have hne : w4Schur h hh ≠ 0 := by
      intro h0
      have hval := congr_fun (congr_fun h0 (0, 0)) (0, 0)
      rw [hclosed 0 0 0 0] at hval
      have hz0 : w4Z h hh 0 = T := by simp [w4Z, w4ZInt, T]
      have hzb_lt : zb < T := by
        dsimp only [zb, w4ZBar, T]
        have h1 : (2 ^ (h - 1) : ℝ) - 1 < (2 ^ h : ℝ) * (2 ^ h : ℝ) := by
          have hpow : (2 ^ (h - 1) : ℝ) ≤ (2 ^ h : ℝ) := by
            exact_mod_cast Nat.pow_le_pow_right (by norm_num) (by omega)
          have hge1 : (1 : ℝ) ≤ (2 ^ h : ℝ) := by
            exact_mod_cast Nat.one_le_pow h 2 (by norm_num)
          nlinarith
        exact (div_lt_iff₀ hT_pos).mpr h1
      have hpos : 0 < (3 / (3 + zb ^ 2)) * (w4Z h hh 0 - zb) * (w4Z h hh 0 - zb) := by
        rw [hz0]
        have hsub : 0 < T - zb := by linarith
        positivity
      simp only [Matrix.zero_apply] at hval
      linarith
    have hrank_ne0 : (w4Schur h hh).rank ≠ 0 := by
      intro hr0
      apply hne
      have hrange : LinearMap.range (w4Schur h hh).mulVecLin = ⊥ :=
        Submodule.finrank_eq_zero.mp hr0
      ext i j
      have hmem : (w4Schur h hh).col j ∈ LinearMap.range (w4Schur h hh).mulVecLin := by
        refine ⟨Pi.single j 1, ?_⟩
        ext i'
        simp [Matrix.mulVec, dotProduct, Matrix.col_apply, Pi.single_apply]
      rw [hrange, Submodule.mem_bot] at hmem
      exact congr_fun hmem i
    omega
  -- Zero-mean block conservation.
  have hsum_centered : ∑ b : BinVec h, (w4Z h hh b - zb) = 0 := by
    rw [Finset.sum_sub_distrib, sum_w4Z h hh, Finset.sum_const, Finset.card_univ, card_binVec,
      nsmul_eq_mul]
    dsimp only [zb, w4ZBar]
    push_cast
    field_simp [ne_of_gt hT_pos]
    ring
  refine ⟨hclosed, hrank_eq, ?_, ?_, ?_⟩
  · intro a d c
    simp_rw [hclosed a _ d c, ← Finset.sum_mul, ← Finset.mul_sum, hsum_centered, mul_zero, zero_mul]
  · intro a b d
    simp_rw [hclosed a b d _, ← Finset.mul_sum, hsum_centered, mul_zero]
  · intro i1 i2 i3 j1 j2 j3
    exact ⟨(schur_rank_le_one_4cycle_and_rect (w4Schur h hh) hrank_le i1 i2 j1 j2).1,
      (schur_rank_le_one_6cycle (w4Schur h hh) hrank_le i1 i2 i3 j1 j2 j3).1⟩

/-- W20-06 Theorem 5.1 Item 4 (Separation from Walsh liftability):
on every unmatched off-diagonal block (`a + d ≠ 0` and `a + d ≠ e_1`), `w4Mat` fails
the strict Walsh sign condition `H' * w4Mat > 0` on exact `2^(2*h - 1)` (`= T^2 / 2`) entries. -/
theorem w4Mat_unmatched_fails_half (h : ℕ) (hh : 2 ≤ h)
    (a d : BinVec h) (had : a ≠ d) (hunm : a + d ≠ w4E1 h hh) :
    (Finset.univ.filter (fun p : BinVec h × BinVec h =>
      orientedWalsh h (a, p.1) (d, p.2) * w4Mat h hh (a, p.1) (d, p.2) ≤ 0)).card =
    2 ^ (2 * h - 1) := by
  let v : BinVec h := a + d + w4E1 h hh
  have hv_ne : v ≠ 0 := fun h0 => hunm (binVec_eq_of_add_eq_zero h0)
  have hiff : ∀ b c : BinVec h,
      orientedWalsh h (a, b) (d, c) * w4Mat h hh (a, b) (d, c) ≤ 0 ↔
      dotProduct v (b + c) = 1 := by
    intro b c
    have hval : w4Mat h hh (a, b) (d, c) = w4Z h hh b * w4Z h hh c := by
      simp [w4Mat, w4MatInt, w4Z, had]
    have hpos_b := w4Z_matched_sign_pos h hh b
    have hpos_c := w4Z_matched_sign_pos h hh c
    have hpos_bc :
        0 < (walshSign (dotProduct (w4E1 h hh) b) * w4Z h hh b) *
            (walshSign (dotProduct (w4E1 h hh) c) * w4Z h hh c) := mul_pos hpos_b hpos_c
    have hprod :
        orientedWalsh h (a, b) (d, c) * w4Mat h hh (a, b) (d, c) =
        walshSign (dotProduct v (b + c)) *
          ((walshSign (dotProduct (w4E1 h hh) b) * w4Z h hh b) *
           (walshSign (dotProduct (w4E1 h hh) c) * w4Z h hh c)) := by
      rw [hval, orientedWalsh]
      have hsq : walshSign (dotProduct (w4E1 h hh) (b + c)) *
          walshSign (dotProduct (w4E1 h hh) (b + c)) = 1 := walshSign_mul_self _
      have hsign_eq :
          walshSign (dotProduct (a + d) (b + c)) =
          walshSign (dotProduct v (b + c)) *
            (walshSign (dotProduct (w4E1 h hh) b) * walshSign (dotProduct (w4E1 h hh) c)) := by
        rw [← walshSign_add, ← dotProduct_add, ← walshSign_add, ← add_dotProduct]
        congr 1
        dsimp only [v]
        simp [add_assoc, binVec_add_self]
      rw [hsign_eq]
      ring
    rw [hprod]
    rcases zmod2_eq_zero_or_one (dotProduct v (b + c)) with h0 | h1
    · rw [h0, walshSign_zero, one_mul]
      constructor
      · intro hle; linarith
      · intro hc; exact absurd hc (by decide)
    · rw [h1, walshSign_one]
      constructor
      · intro _; rfl
      · intro _; linarith
  have hfilter_eq :
      (Finset.univ.filter (fun p : BinVec h × BinVec h =>
        orientedWalsh h (a, p.1) (d, p.2) * w4Mat h hh (a, p.1) (d, p.2) ≤ 0)) =
      (Finset.univ.filter (fun p : BinVec h × BinVec h =>
        dotProduct v (p.1 + p.2) = 1)) := by
    ext p
    simp [hiff p.1 p.2]
  rw [hfilter_eq]
  have h2pow : 2 * 2 ^ (2 * h - 1) = 2 ^ h * 2 ^ h := by
    calc 2 * 2 ^ (2 * h - 1) = 2 ^ (2 * h) := (pow_two_succ_pred (by omega)).symm
      _ = 2 ^ h * 2 ^ h := by rw [← pow_add]; congr 1; omega
  have hdouble :
      2 * (Finset.univ.filter (fun p : BinVec h × BinVec h =>
        dotProduct v (p.1 + p.2) = 1)).card = 2 ^ h * 2 ^ h := by
    have hsum_c :
        (Finset.univ.filter (fun p : BinVec h × BinVec h =>
          dotProduct v (p.1 + p.2) = 1)).card =
        ∑ c : BinVec h, (Finset.univ.filter (fun b : BinVec h =>
          dotProduct v b = 1 + dotProduct v c)).card := by
      rw [Finset.card_filter, Fintype.sum_prod_type_right]
      refine Finset.sum_congr rfl fun c _ => ?_
      rw [Finset.card_filter]
      refine Finset.sum_congr rfl fun b _ => ?_
      have hcond : dotProduct v (b + c) = 1 ↔ dotProduct v b = 1 + dotProduct v c := by
        rw [dotProduct_add]
        exact zmod2_add_eq_iff _ _ _
      exact if_congr hcond rfl rfl
    rw [hsum_c, Finset.mul_sum]
    calc ∑ c : BinVec h, 2 * (Finset.univ.filter (fun b : BinVec h =>
            dotProduct v b = 1 + dotProduct v c)).card
        = ∑ _c : BinVec h, 2 ^ h :=
            Finset.sum_congr rfl fun c _ => two_mul_card_dotProduct_eq v hv_ne _
      _ = 2 ^ h * 2 ^ h := by simp
  omega

/-- Concrete W20-06 base instantiations of `W4 = W_coupled` at `T = 4` (`h = 2`) and
`T = 8` (`h = 3`), matching `verify_w20_lane06.py`:
- At `h = 2` (`T = 4`): `rank = 5`, `det(M) = 21168`, `8 / 16` unmatched non-Walsh entries.
- At `h = 3` (`T = 8`): `rank = 9`, `det(M) = 115235094528`, `32 / 64` unmatched non-Walsh entries. -/
theorem w4_concrete_base_sizes :
    ((w4Mat 2 (by omega)).rank = 5 ∧
      (w4Pivot 2 (by omega)).det = 21168 ∧
      (Finset.univ.filter (fun p : BinVec 2 × BinVec 2 =>
        orientedWalsh 2 (0, p.1) (Pi.single ⟨1, by omega⟩ 1, p.2) *
          w4Mat 2 (by omega) (0, p.1) (Pi.single ⟨1, by omega⟩ 1, p.2) ≤ 0)).card = 8) ∧
    ((w4Mat 3 (by omega)).rank = 9 ∧
      (w4Pivot 3 (by omega)).det = 115235094528 ∧
      (Finset.univ.filter (fun p : BinVec 3 × BinVec 3 =>
        orientedWalsh 3 (0, p.1) (Pi.single ⟨1, by omega⟩ 1, p.2) *
          w4Mat 3 (by omega) (0, p.1) (Pi.single ⟨1, by omega⟩ 1, p.2) ≤ 0)).card = 32) := by
  have hdet2 : (w4Pivot 2 (by omega)).det = 21168 := by
    rw [(w4Pivot_invertible_and_det 2 (by omega)).2.2.1]
    unfold w4ZBar
    norm_num
  have hdet3 : (w4Pivot 3 (by omega)).det = 115235094528 := by
    rw [(w4Pivot_invertible_and_det 3 (by omega)).2.2.1]
    unfold w4ZBar
    norm_num
  have h2ne0 : (0 : BinVec 2) ≠ Pi.single ⟨1, by omega⟩ (1 : ZMod 2) := by
    intro h; have := congr_fun h ⟨1, by omega⟩; simp at this
  have h2unm : (0 : BinVec 2) + Pi.single ⟨1, by omega⟩ (1 : ZMod 2) ≠ w4E1 2 (by omega) := by
    intro h; have := congr_fun h ⟨1, by omega⟩; simp [w4E1] at this
  have h3ne0 : (0 : BinVec 3) ≠ Pi.single ⟨1, by omega⟩ (1 : ZMod 2) := by
    intro h; have := congr_fun h ⟨1, by omega⟩; simp at this
  have h3unm : (0 : BinVec 3) + Pi.single ⟨1, by omega⟩ (1 : ZMod 2) ≠ w4E1 3 (by omega) := by
    intro h; have := congr_fun h ⟨1, by omega⟩; simp [w4E1] at this
  refine ⟨⟨?_, hdet2, ?_⟩, ⟨?_, hdet3, ?_⟩⟩
  · simpa using (w4Mat_rank_and_psd 2 (by omega)).1
  · simpa using w4Mat_unmatched_fails_half 2 (by omega) 0 (Pi.single ⟨1, by omega⟩ 1) h2ne0 h2unm
  · simpa using (w4Mat_rank_and_psd 3 (by omega)).1
  · simpa using w4Mat_unmatched_fails_half 3 (by omega) 0 (Pi.single ⟨1, by omega⟩ 1) h3ne0 h3unm

end WhSuperlinearSignRank.OddStrictSignRank
