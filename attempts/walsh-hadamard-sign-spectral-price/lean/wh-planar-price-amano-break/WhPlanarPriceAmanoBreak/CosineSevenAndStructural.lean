import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Base
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.Complex.ExponentialBounds
import Mathlib.Data.Matrix.Block
import Mathlib.Data.Nat.Log
import Mathlib.Data.Fin.Tuple.Sort
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.Symmetric
import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.LinearAlgebra.Matrix.ToLinearEquiv
import Mathlib.LinearAlgebra.Matrix.Block
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-!
# Cosine-Seven Certification, Degree-1 Structural Algebra, B6 Closure, and Low-Rank Escape

This module formalizes four core mathematical pillars from the certified Wave 19 and Wave 20
reports (`W19-03`, `W20-03`, `W19-04`, `W20-04`, `W19-05`, `W20-05`):

1. **Exact algebraic and trigonometric certification of `cos(2 * pi / 7) > c_gold`**
   (`W19-03` Proposition 3.1, Theorem 5.2, Theorem 6.1, Corollary 6.2):
   proves the minimal cubic `8 x^3 + 4 x^2 - 4 x - 1 = 0` at `x = cos(2 * pi / 7)`,
   strictly isolates `0.62348980 < cos(2 * pi / 7) < 0.62348981` (to 16 digits), proves
   `cos(2 * pi / 7) - (sqrt 5 - 1) / 2 > 0.00545`, verifies the reader half-perimeter identity
   `B(1 - cos(2 * pi / 7)) = 1 + cos(2 * pi / 7)`, and formalizes the `O(log_2 log_2 m)`
   commutator-folding and disjoint-batch transfer yielding the unrestricted `-51` lower bound.

2. **Degree-1 complete-block 2x2 commutator recovery and sign-sensitive trace-form inertia**
   (`W19-03` Theorem 9.2 and `W20-03` Lemma 3.1, Proposition 4.3):
   proves the exact 2x2 block commutator equivalence and zero-solve single-slice recovery
   `([Z'_k, Z'_i])_{(j', i), (j, r)} = (R_{0, k})_{j', (j, r)}`, then formalizes symmetry,
   trace representation, quadratic-form congruence, congruence invariance, Sylvester inertia
   for `H_p = E^T diag(d_p) E`, positive-magnitude invariance, exact single sign-flip
   sensitivity, and nonlinearity of the signature.

3. **Quantified `alpha < 1 / 82` (and `alpha < 1 / 52`) B6 closing criterion above `k >= 73984`**
   (`W20-04` Theorems 2.1 and 2.2):
   proves the uniform slow-window shell threshold `16 * ceil(log_2 k) <= floor(sqrt k)` for all
   `k >= 73984` (and its failure at `k = 70000`), the monotone threshold transfer for
   `K^(1/q - alpha) / (ln K)^beta`, the closed-form effective threshold at `q = 82`, the
   parametric `q = 52` specialization, and the closing contradiction forcing
   `(sigma_2(H_m) - 2 m) / log_2 m -> +infty`.

4. **Simultaneous low-rank escape, sharp `(s+1)/(s+2)` cutoffs, and `d_{Z_0}^2 > x / 133`**
   (`W20-05` Theorems 2.1, 3.3, and 4.1):
   proves `|2^(g_f(X')/2) - 2^(g_f(X_0)/2)| <= s`, the effective price drift `< 2^(-26)` at
   `s <= m^(3/10)` for `m >= 2^8192`, the sharp translated `(s+1) x (s+1)` and untranslated
   all-ones `(s+2) x (s+2)` minor cutoffs (both vanishing at rank `<= s` and escaping at rank
   `s + 1`), and the two-branch `y_0 = 35/64` proof of `d_{Z_0}^2 > x / 133`.
-/

namespace WhPlanarPriceAmanoBreak.CosineSevenAndStructural

open scoped Matrix
open Matrix

/-! ## Section 1: Exact Certification of `cos(2 * pi / 7)` and W19-03 Transfer -/

/-- The unrestricted spectral exponent `lambda = cos(2 * pi / 7)`. -/
noncomputable def lambdaSeven : ℝ := Real.cos (2 * Real.pi / 7)

/-- The golden-ratio threshold `c_gold = (sqrt 5 - 1) / 2`. -/
noncomputable def cGold : ℝ := (Real.sqrt 5 - 1) / 2

/-- The minimal cubic polynomial satisfied by `cos(2 * pi / 7)`. -/
def cubicSeven (x : ℝ) : ℝ := 8 * x ^ 3 + 4 * x ^ 2 - 4 * x - 1

/-- The Euclidean plane reader half-perimeter `B(y)` for `y in [0, 1]`. -/
noncomputable def readerHalfPerim (y : ℝ) : ℝ :=
  (1 + Real.sqrt (1 + y ^ 2) + Real.sqrt (1 + (1 - y) ^ 2)) / 2

/-- `cos(2 * pi / 7)` lies strictly inside `(1 / 2, 1)`. -/
theorem lambdaSeven_mem_Ioo : (1 / 2 : ℝ) < lambdaSeven ∧ lambdaSeven < 1 := by
  have hpi : 0 < Real.pi := Real.pi_pos
  have h1 : (0 : ℝ) < 2 * Real.pi / 7 := by positivity
  have h2 : 2 * Real.pi / 7 < Real.pi / 3 := by linarith
  have h3 : Real.pi / 3 ≤ Real.pi := by linarith
  have h_gt : (1 / 2 : ℝ) < lambdaSeven := by
    rw [← Real.cos_pi_div_three]
    exact Real.strictAntiOn_cos ⟨by linarith, by linarith⟩ ⟨by linarith, h3⟩ h2
  have h_lt : lambdaSeven < 1 := by
    rw [← Real.cos_zero]
    exact Real.strictAntiOn_cos ⟨le_refl 0, by linarith⟩ ⟨by linarith, by linarith⟩ h1
  exact ⟨h_gt, h_lt⟩

/-- Minimal cubic identity `8 cos^3(2 pi / 7) + 4 cos^2(2 pi / 7) - 4 cos(2 pi / 7) - 1 = 0`. -/
theorem cubicSeven_lambdaSeven_eq_zero :
    8 * (Real.cos (2 * Real.pi / 7)) ^ 3 + 4 * (Real.cos (2 * Real.pi / 7)) ^ 2 -
      4 * Real.cos (2 * Real.pi / 7) - 1 = 0 := by
  set θ : ℝ := 2 * Real.pi / 7
  have h_sym : Real.cos (4 * θ) = Real.cos (3 * θ) := by
    have h_angle : 4 * θ = 2 * Real.pi - 3 * θ := by
      dsimp [θ]
      ring
    rw [h_angle, Real.cos_two_pi_sub]
  have h_cos4 : Real.cos (4 * θ) = 8 * (Real.cos θ) ^ 4 - 8 * (Real.cos θ) ^ 2 + 1 := by
    rw [show 4 * θ = 2 * (2 * θ) by ring, Real.cos_two_mul, Real.cos_two_mul]
    ring
  have h_cos3 : Real.cos (3 * θ) = 4 * (Real.cos θ) ^ 3 - 3 * Real.cos θ :=
    Real.cos_three_mul θ
  have h_prod :
      (Real.cos θ - 1) *
        (8 * (Real.cos θ) ^ 3 + 4 * (Real.cos θ) ^ 2 - 4 * Real.cos θ - 1) = 0 := by
    linarith [h_sym, h_cos4, h_cos3]
  have h_ne : Real.cos θ - 1 ≠ 0 := by
    have h_lt : Real.cos θ < 1 := lambdaSeven_mem_Ioo.2
    linarith
  exact (mul_eq_zero.mp h_prod).resolve_left h_ne

/-- `cubicSeven` is strictly increasing on `[1 / 2, +infty)`. -/
theorem cubicSeven_strictMonoOn : StrictMonoOn cubicSeven (Set.Ici (1 / 2 : ℝ)) := by
  intro a ha b hb hab
  have ha' : (1 / 2 : ℝ) ≤ a := ha
  have hb' : (1 / 2 : ℝ) ≤ b := hb
  have h_diff :
      cubicSeven b - cubicSeven a =
        (b - a) * (8 * (b ^ 2 + a * b + a ^ 2) + 4 * (b + a) - 4) := by
    unfold cubicSeven
    ring
  have h_pos_factor : 0 < 8 * (b ^ 2 + a * b + a ^ 2) + 4 * (b + a) - 4 := by
    nlinarith
  have h_pos : 0 < cubicSeven b - cubicSeven a := by
    rw [h_diff]
    exact mul_pos (sub_pos.mpr hab) h_pos_factor
  linarith

/-- Root isolation helper on `[1 / 2, +infty)`. -/
theorem lambdaSeven_gt_of_cubicSeven_neg {a : ℝ} (ha : (1 / 2 : ℝ) ≤ a)
    (hneg : cubicSeven a < 0) : a < lambdaSeven := by
  by_contra h_le
  push Not at h_le
  have h_zero : cubicSeven lambdaSeven = 0 := cubicSeven_lambdaSeven_eq_zero
  rcases eq_or_lt_of_le h_le with rfl | h_lt
  · linarith
  · have := cubicSeven_strictMonoOn lambdaSeven_mem_Ioo.1.le ha h_lt
    linarith

/-- Upper root isolation helper on `[1 / 2, +infty)`. -/
theorem lambdaSeven_lt_of_cubicSeven_pos {b : ℝ} (hb : (1 / 2 : ℝ) ≤ b)
    (hpos : 0 < cubicSeven b) : lambdaSeven < b := by
  by_contra h_le
  push Not at h_le
  have h_zero : cubicSeven lambdaSeven = 0 := cubicSeven_lambdaSeven_eq_zero
  rcases eq_or_lt_of_le h_le with rfl | h_lt
  · linarith
  · have := cubicSeven_strictMonoOn hb lambdaSeven_mem_Ioo.1.le h_lt
    linarith

/-- Exact 16-digit rational enclosure of `cos(2 * pi / 7)` (`W19-03` Proposition 3.1). -/
theorem lambdaSeven_enclosure_16 :
    (6234898018587335 / 10 ^ 16 : ℝ) < lambdaSeven ∧
      lambdaSeven < (6234898018587336 / 10 ^ 16 : ℝ) := by
  constructor
  · apply lambdaSeven_gt_of_cubicSeven_neg (by norm_num)
    unfold cubicSeven
    norm_num
  · apply lambdaSeven_lt_of_cubicSeven_pos (by norm_num)
    unfold cubicSeven
    norm_num

/-- Strict 8-digit lower certification `0.62348980 < cos(2 * pi / 7)`. -/
theorem lambdaSeven_gt_062348980 : (0.62348980 : ℝ) < Real.cos (2 * Real.pi / 7) := by
  have h := lambdaSeven_enclosure_16.1
  unfold lambdaSeven at h
  linarith

/-- Strict 8-digit upper certification `cos(2 * pi / 7) < 0.62348981`. -/
theorem lambdaSeven_lt_062348981 : Real.cos (2 * Real.pi / 7) < (0.62348981 : ℝ) := by
  have h := lambdaSeven_enclosure_16.2
  unfold lambdaSeven at h
  linarith

/-- Useful rational upper bound `cos(2 * pi / 7) < 5 / 8`. -/
theorem lambdaSeven_lt_five_eighths : lambdaSeven < 5 / 8 := by
  have h := lambdaSeven_enclosure_16.2
  linarith

/-- `cos(2 * pi / 7)` strictly beats the golden ratio `(sqrt 5 - 1) / 2` by more than `0.00545`. -/
theorem lambdaSeven_sub_cGold_gt :
    Real.cos (2 * Real.pi / 7) - (Real.sqrt 5 - 1) / 2 > (0.00545 : ℝ) := by
  have h_sqrt5 : Real.sqrt 5 < (2.236068 : ℝ) := by
    rw [Real.sqrt_lt' (by norm_num)]
    norm_num
  have h_lam : (0.62348980 : ℝ) < Real.cos (2 * Real.pi / 7) := lambdaSeven_gt_062348980
  linarith

/-- Strict golden-ratio beat `cos(2 * pi / 7) > (sqrt 5 - 1) / 2`. -/
theorem lambdaSeven_gt_cGold : Real.cos (2 * Real.pi / 7) > (Real.sqrt 5 - 1) / 2 := by
  linarith [lambdaSeven_sub_cGold_gt]

/-- Exact geometric reader half-perimeter identity `B(1 - cos(2 pi / 7)) = 1 + cos(2 pi / 7)`
(`W19-03` Proposition 3.1 item 2). -/
theorem readerHalfPerim_one_sub_lambdaSeven :
    readerHalfPerim (1 - lambdaSeven) = 1 + lambdaSeven := by
  set x : ℝ := lambdaSeven
  have hx_pos : (1 / 2 : ℝ) < x := lambdaSeven_mem_Ioo.1
  have hcub : 8 * x ^ 3 + 4 * x ^ 2 - 4 * x - 1 = 0 := cubicSeven_lambdaSeven_eq_zero
  have h_poly : (x ^ 2 + 3 * x - 1) ^ 2 = (1 + x ^ 2) * (1 + (1 - x) ^ 2) := by
    have h_alg :
        (x ^ 2 + 3 * x - 1) ^ 2 - (1 + x ^ 2) * (1 + (1 - x) ^ 2) =
          8 * x ^ 3 + 4 * x ^ 2 - 4 * x - 1 := by ring
    linarith
  have h_mid_nonneg : 0 ≤ x ^ 2 + 3 * x - 1 := by nlinarith
  have h_prod_sqrt :
      Real.sqrt (1 + (1 - x) ^ 2) * Real.sqrt (1 + x ^ 2) = x ^ 2 + 3 * x - 1 := by
    rw [← Real.sqrt_mul (by positivity)]
    have h_comm : (1 + (1 - x) ^ 2) * (1 + x ^ 2) = (x ^ 2 + 3 * x - 1) ^ 2 := by
      linarith
    rw [h_comm, Real.sqrt_sq h_mid_nonneg]
  have h_sum_sq :
      (Real.sqrt (1 + (1 - x) ^ 2) + Real.sqrt (1 + x ^ 2)) ^ 2 = (1 + 2 * x) ^ 2 := by
    have h1 : Real.sqrt (1 + (1 - x) ^ 2) ^ 2 = 1 + (1 - x) ^ 2 :=
      Real.sq_sqrt (by positivity)
    have h2 : Real.sqrt (1 + x ^ 2) ^ 2 = 1 + x ^ 2 :=
      Real.sq_sqrt (by positivity)
    nlinarith [h_prod_sqrt, h1, h2]
  have h_sum : Real.sqrt (1 + (1 - x) ^ 2) + Real.sqrt (1 + x ^ 2) = 1 + 2 * x := by
    have h_lhs_nn : 0 ≤ Real.sqrt (1 + (1 - x) ^ 2) + Real.sqrt (1 + x ^ 2) := by positivity
    have h_rhs_nn : 0 ≤ 1 + 2 * x := by linarith
    nlinarith [h_sum_sq, h_lhs_nn, h_rhs_nn]
  unfold readerHalfPerim
  have h_sub : 1 - (1 - x) = x := by ring
  rw [h_sub]
  linarith

/-- Helper bound `2 / 3 < ln 2` derived from `Real.exp_one_lt_d9`. -/
theorem two_div_three_lt_log_two : (2 / 3 : ℝ) < Real.log 2 := by
  have h_e1 : Real.exp 1 < 2.7182818286 := Real.exp_one_lt_d9
  have h_e2 : Real.exp 2 < 8 := by
    rw [show (2 : ℝ) = 1 + 1 by norm_num, Real.exp_add]
    nlinarith [Real.exp_pos 1]
  have h_log8 : (2 : ℝ) < Real.log 8 := by
    rw [← Real.log_exp 2]
    exact Real.log_lt_log (Real.exp_pos 2) h_e2
  have h_eq : Real.log (8 : ℝ) = 3 * Real.log 2 := by
    rw [show (8 : ℝ) = (2 : ℝ) ^ (3 : ℕ) by norm_num, Real.log_pow]
    ring
  linarith

/-- Helper bound `2 < ln 10` derived from `Real.exp_one_lt_d9`. -/
theorem two_lt_log_ten : (2 : ℝ) < Real.log 10 := by
  have h_e1 : Real.exp 1 < 2.7182818286 := Real.exp_one_lt_d9
  have h_e2 : Real.exp 2 < 10 := by
    rw [show (2 : ℝ) = 1 + 1 by norm_num, Real.exp_add]
    nlinarith [Real.exp_pos 1]
  rw [← Real.log_exp 2]
  exact Real.log_lt_log (Real.exp_pos 2) h_e2

/-- Exact rational-logarithm bound `4 * log_2 (10 / 9) < 3 / 4` (`W19-03` Proposition 3.1). -/
theorem four_mul_logb_ten_div_nine_lt : 4 * Real.logb 2 (10 / 9 : ℝ) < 3 / 4 := by
  have h_pow : ((10 / 9 : ℝ) ^ (16 : ℕ)) < (2 : ℝ) ^ (3 : ℕ) := by norm_num
  have h_log := Real.logb_lt_logb (b := 2) (by norm_num) (by positivity) h_pow
  rw [Real.logb_pow, Real.logb_pow, Real.logb_self_eq_one (by norm_num)] at h_log
  norm_num at h_log
  linarith

/-- Exact rational-logarithm bound `log_2 ((31 / 32)^2) > -1 / 10` (`W19-03` Corollary 6.2). -/
theorem logb_sq_thirtyone_div_thirtytwo_gt :
    -(1 / 10 : ℝ) < Real.logb 2 ((31 / 32 : ℝ) ^ 2) := by
  have h_pow : ((32 / 31 : ℝ) ^ (20 : ℕ)) < (2 : ℝ) ^ (1 : ℕ) := by norm_num
  have h_log := Real.logb_lt_logb (b := 2) (by norm_num) (by positivity) h_pow
  rw [Real.logb_pow, Real.logb_pow, Real.logb_self_eq_one (by norm_num)] at h_log
  have h_inv : Real.logb 2 ((31 / 32 : ℝ) ^ 2) = -(2 * Real.logb 2 (32 / 31 : ℝ)) := by
    rw [Real.logb_pow, show (31 / 32 : ℝ) = (32 / 31 : ℝ)⁻¹ by norm_num, Real.logb_inv]
    ring
  norm_num at h_log
  linarith

/-- Degree-1 decay exponent bound `1 / 2 - 1 / (2 * sqrt 2) > 1 / 7` (`W19-03` Proposition 3.1). -/
theorem half_sub_inv_two_sqrt_two_gt_one_seventh :
    (1 / 2 : ℝ) - 1 / (2 * Real.sqrt 2) > 1 / 7 := by
  have h_sqrt2 : (1.4 : ℝ) < Real.sqrt 2 := by
    rw [Real.lt_sqrt (by norm_num)]
    norm_num
  have h_pos : 0 < 2 * Real.sqrt 2 := by positivity
  rw [gt_iff_lt, sub_eq_add_neg, lt_add_neg_iff_add_lt]
  have h_inv : 1 / (2 * Real.sqrt 2) < 5 / 14 := by
    rw [div_lt_div_iff₀ h_pos (by norm_num)]
    nlinarith
  linarith

/-- Exact cap-16 commutator-folding margin step (`W19-03` Theorem 5.2):
for `0 <= eta <= 1/2` and `eta <= 1 / (128 * sqrt r)`, a window drop
`f_prev - f_curr >= 1 / (32 * sqrt r)` survives the cap-16 ratio `sqrt(1 / (1 - eta))`
with margin at least `1 / (64 * sqrt r)`. -/
theorem commutator_folding_margin_bound
    {r f_prev f_curr eta : ℝ}
    (hr : 0 < r)
    (hf_nn : 0 ≤ f_curr) (hf_le : f_curr ≤ 1)
    (hdrop : 1 / (32 * Real.sqrt r) ≤ f_prev - f_curr)
    (heta_nn : 0 ≤ eta) (heta_half : eta ≤ 1 / 2)
    (heta_small : eta ≤ 1 / (128 * Real.sqrt r)) :
    1 / (64 * Real.sqrt r) ≤ f_prev - f_curr * Real.sqrt (1 / (1 - eta)) := by
  have h_one_sub : 0 < 1 - eta := by linarith
  have h_sq_ineq : 1 / (1 - eta) ≤ (1 + 2 * eta) ^ 2 := by
    rw [div_le_iff₀ h_one_sub]
    have h_poly : (1 + 2 * eta) ^ 2 * (1 - eta) - 1 = eta * (3 - 4 * eta ^ 2) := by ring
    have h_nn : 0 ≤ eta * (3 - 4 * eta ^ 2) := by nlinarith
    linarith
  have h_sqrt_le : Real.sqrt (1 / (1 - eta)) ≤ 1 + 2 * eta := by
    calc Real.sqrt (1 / (1 - eta))
        ≤ Real.sqrt ((1 + 2 * eta) ^ 2) := Real.sqrt_le_sqrt h_sq_ineq
      _ = 1 + 2 * eta := Real.sqrt_sq (by linarith)
  have h_prod : f_curr * Real.sqrt (1 / (1 - eta)) ≤ f_curr + 2 * eta := by
    calc f_curr * Real.sqrt (1 / (1 - eta))
        ≤ f_curr * (1 + 2 * eta) := mul_le_mul_of_nonneg_left h_sqrt_le hf_nn
      _ = f_curr + 2 * eta * f_curr := by ring
      _ ≤ f_curr + 2 * eta * 1 := by nlinarith
      _ = f_curr + 2 * eta := by ring
  have h_sr : 0 < Real.sqrt r := Real.sqrt_pos.mpr hr
  have h_half_drop : 1 / (32 * Real.sqrt r) - 2 * (1 / (128 * Real.sqrt r)) =
      1 / (64 * Real.sqrt r) := by
    field_simp
    ring
  linarith

/-- Witness packaging the short-window commutator lower bound and disjoint-batch transfer
from `W19-03` Theorem 5.2 and Corollary 6.2. -/
structure CosineSevenFoldingWitness (m g_h : ℝ) where
  /-- Base-2 logarithm validity `m >= 4` so `log_2 m >= 2 > 1`. -/
  hm : 4 ≤ m
  /-- Window degree parameter `r = floor(w - 2 log_2 w)`. -/
  r : ℝ
  /-- Selected short-window variable-count exponent `t in (s_-, s_+]`. -/
  t : ℝ
  /-- Normalized evaluation excess `e_h(Y)` at window index `t`. -/
  eY : ℝ
  /-- Combined disjoint-batch success probability factor `>= (31 / 32)^2`. -/
  succ : ℝ
  hr_pos : 0 < r
  hr_le : r ≤ Real.logb 2 m
  hr_ge : Real.logb 2 m - 2 * Real.logb 2 (Real.logb 2 m) - 1 ≤ r
  ht_pos : 0 < t
  ht_le : t ≤ (10 / 9 : ℝ) * Real.logb 2 m
  h_mult_lb : lambdaSeven * r - 14 - 2 * (1 - lambdaSeven) - Real.logb 2 r ≤ eY
  h_succ_ge : (31 / 32 : ℝ) ^ 2 ≤ succ
  h_batch_transfer : eY - 2 * Real.logb 2 (2 ^ 17 * t ^ 2) + Real.logb 2 succ ≤ g_h

/-- Unrestricted `O(log_2 log_2 m)` lower bound with sharpened constant 51
(`W19-03` Corollary 6.2):
`g_h >= cos(2 pi / 7) log_2 m - (5 + 2 cos(2 pi / 7)) log_2 log_2 m - 51`. -/
theorem cosineSeven_unrestricted_lower_bound {m g_h : ℝ}
    (W : CosineSevenFoldingWitness m g_h) :
    Real.cos (2 * Real.pi / 7) * Real.logb 2 m -
      (5 + 2 * Real.cos (2 * Real.pi / 7)) * Real.logb 2 (Real.logb 2 m) - 51 ≤ g_h := by
  set w : ℝ := Real.logb 2 m
  have hw_ge_two : (2 : ℝ) ≤ w := by
    have h4 : (2 : ℝ) ^ (2 : ℕ) ≤ m := by linarith [W.hm]
    have hlog := Real.logb_le_logb_of_le (b := 2) (by norm_num) (by positivity) h4
    rw [Real.logb_pow, Real.logb_self_eq_one (by norm_num)] at hlog
    norm_num at hlog
    exact hlog
  have hw_pos : 0 < w := by linarith
  have h_lam_pos : 0 < lambdaSeven := by linarith [lambdaSeven_mem_Ioo.1]
  have h_logr : Real.logb 2 W.r ≤ Real.logb 2 w :=
    Real.logb_le_logb_of_le (by norm_num) W.hr_pos W.hr_le
  have h_logt : Real.logb 2 W.t ≤ Real.logb 2 ((10 / 9 : ℝ) * w) :=
    Real.logb_le_logb_of_le (by norm_num) W.ht_pos W.ht_le
  have h_logt_split :
      Real.logb 2 ((10 / 9 : ℝ) * w) = Real.logb 2 (10 / 9 : ℝ) + Real.logb 2 w :=
    Real.logb_mul (by norm_num) (ne_of_gt hw_pos)
  have h_batch_term :
      2 * Real.logb 2 (2 ^ 17 * W.t ^ 2) = 34 + 4 * Real.logb 2 W.t := by
    have ht_sq_ne : W.t ^ 2 ≠ 0 := pow_ne_zero 2 (ne_of_gt W.ht_pos)
    rw [Real.logb_mul (by norm_num) ht_sq_ne,
      Real.logb_pow, Real.logb_pow, Real.logb_self_eq_one (by norm_num)]
    ring
  have h_succ_log : Real.logb 2 ((31 / 32 : ℝ) ^ 2) ≤ Real.logb 2 W.succ :=
    Real.logb_le_logb_of_le (by norm_num) (by positivity) W.h_succ_ge
  have h_lam_r :
      lambdaSeven * (w - 2 * Real.logb 2 w - 1) ≤ lambdaSeven * W.r :=
    mul_le_mul_of_nonneg_left W.hr_ge (le_of_lt h_lam_pos)
  have h_const_ten_nine : 4 * Real.logb 2 (10 / 9 : ℝ) < 3 / 4 :=
    four_mul_logb_ten_div_nine_lt
  have h_const_succ : -(1 / 10 : ℝ) < Real.logb 2 ((31 / 32 : ℝ) ^ 2) :=
    logb_sq_thirtyone_div_thirtytwo_gt
  have h_lam_lo : (0.62348980 : ℝ) < lambdaSeven := lambdaSeven_gt_062348980
  have h_step1 :
      lambdaSeven * W.r - 14 - 2 * (1 - lambdaSeven) - Real.logb 2 W.r -
        (34 + 4 * Real.logb 2 W.t) + Real.logb 2 W.succ ≤ g_h := by
    linarith [W.h_mult_lb, W.h_batch_transfer, h_batch_term]
  change lambdaSeven * w - (5 + 2 * lambdaSeven) * Real.logb 2 w - 51 ≤ g_h
  linarith [h_step1, h_lam_r, h_logr, h_logt, h_logt_split, h_succ_log,
    h_const_ten_nine, h_const_succ, h_lam_lo]

/-- Pointwise real-to-complex B1 infimum transfer (`W19-03` Section 6):
if a fixed complex system `h` satisfies `h_val X <= P_val X` on every strict real parent `X`
and every `X` has a `CosineSevenFoldingWitness`, then `sigma_2 - 2 m` obeys the same
unrestricted `-51` lower bound. -/
theorem sigma2_lower_bound_of_pointwise_witness
    {StrictParent : Type*} [Nonempty StrictParent]
    {m : ℝ} (h_val P_val : StrictParent → ℝ)
    (h_le : ∀ X, h_val X ≤ P_val X)
    (h_wit : ∀ X, CosineSevenFoldingWitness m (h_val X - 2 * m)) :
    Real.cos (2 * Real.pi / 7) * Real.logb 2 m -
      (5 + 2 * Real.cos (2 * Real.pi / 7)) * Real.logb 2 (Real.logb 2 m) - 51 ≤
      sInf (Set.range P_val) - 2 * m := by
  have h_mem_bound : ∀ X : StrictParent,
      Real.cos (2 * Real.pi / 7) * Real.logb 2 m -
        (5 + 2 * Real.cos (2 * Real.pi / 7)) * Real.logb 2 (Real.logb 2 m) - 51 + 2 * m ≤
        P_val X := by
    intro X
    have hw := cosineSeven_unrestricted_lower_bound (h_wit X)
    linarith [h_le X]
  have h_inf :
      Real.cos (2 * Real.pi / 7) * Real.logb 2 m -
        (5 + 2 * Real.cos (2 * Real.pi / 7)) * Real.logb 2 (Real.logb 2 m) - 51 + 2 * m ≤
        sInf (Set.range P_val) := by
    apply le_csInf (Set.range_nonempty P_val)
    rintro _ ⟨X, rfl⟩
    exact h_mem_bound X
  linarith

/-! ## Section 2: Degree-1 2x2 Commutator Recovery and Trace-Form Inertia -/

/-- The degree-1 standard shift block `S_i = I_{B_0} otimes e_i` mapping `G_0` into `G_1`. -/
def shiftBlock {B₀ n₁ : ℕ} (i : Fin n₁) : Matrix (Fin B₀ × Fin n₁) (Fin B₀) ℝ :=
  Matrix.of fun p j => if p.1 = j ∧ p.2 = i then 1 else 0

/-- The exact 2x2 block representation `A_i = [[0, R_{0, i}], [S_i, Z'_i]]` on
`G_0 sqcup G_1` (`W19-03` Theorem 9.2 item 1). -/
def deg1BlockOp {B₀ n₁ : ℕ}
    (R₀ : Fin n₁ → Matrix (Fin B₀) (Fin B₀ × Fin n₁) ℝ)
    (Z' : Fin n₁ → Matrix (Fin B₀ × Fin n₁) (Fin B₀ × Fin n₁) ℝ)
    (i : Fin n₁) :
    Matrix (Fin B₀ ⊕ (Fin B₀ × Fin n₁)) (Fin B₀ ⊕ (Fin B₀ × Fin n₁)) ℝ :=
  Matrix.fromBlocks 0 (R₀ i) (shiftBlock i) (Z' i)

/-- Exact entrywise action of left multiplication by `shiftBlock i`. -/
theorem shiftBlock_mul_apply {B₀ n₁ : ℕ} (i : Fin n₁)
    (R : Matrix (Fin B₀) (Fin B₀ × Fin n₁) ℝ) (j' j : Fin B₀) (l r : Fin n₁) :
    (shiftBlock (B₀ := B₀) i * R) (j', l) (j, r) = if l = i then R j' (j, r) else 0 := by
  simp only [Matrix.mul_apply, shiftBlock, Matrix.of_apply]
  by_cases hli : l = i
  · subst hli
    simp
  · simp [hli]

/-- Exact entrywise action of right multiplication by `shiftBlock k`. -/
theorem mul_shiftBlock_apply {B₀ n₁ : ℕ} {α : Type*}
    (M : Matrix α (Fin B₀ × Fin n₁) ℝ) (k : Fin n₁) (u : α) (j : Fin B₀) :
    (M * shiftBlock (B₀ := B₀) k) u j = M u (j, k) := by
  simp only [Matrix.mul_apply, shiftBlock, Matrix.of_apply, mul_ite, mul_one, mul_zero]
  rw [Finset.sum_eq_single (j, k)]
  · simp
  · intro p _ hp
    have : ¬ (p.1 = j ∧ p.2 = k) := by
      rintro ⟨h1, h2⟩
      exact hp (Prod.ext h1 h2)
    simp [this]
  · intro h
    exact absurd (Finset.mem_univ (j, k)) h

/-- Exact 2x2 block product formula for `A_i * A_k`. -/
theorem deg1BlockOp_mul {B₀ n₁ : ℕ}
    (R₀ : Fin n₁ → Matrix (Fin B₀) (Fin B₀ × Fin n₁) ℝ)
    (Z' : Fin n₁ → Matrix (Fin B₀ × Fin n₁) (Fin B₀ × Fin n₁) ℝ)
    (i k : Fin n₁) :
    deg1BlockOp R₀ Z' i * deg1BlockOp R₀ Z' k =
      Matrix.fromBlocks
        (R₀ i * shiftBlock k)
        (R₀ i * Z' k)
        (Z' i * shiftBlock k)
        (shiftBlock i * R₀ k + Z' i * Z' k) := by
  unfold deg1BlockOp
  rw [Matrix.fromBlocks_multiply]
  simp

/-- Complete 2x2 block characterization of `[A_i, A_k] = 0` (`W19-03` Theorem 9.2 item 1). -/
theorem deg1BlockOp_comm_iff {B₀ n₁ : ℕ}
    (R₀ : Fin n₁ → Matrix (Fin B₀) (Fin B₀ × Fin n₁) ℝ)
    (Z' : Fin n₁ → Matrix (Fin B₀ × Fin n₁) (Fin B₀ × Fin n₁) ℝ)
    (i k : Fin n₁) :
    deg1BlockOp R₀ Z' i * deg1BlockOp R₀ Z' k =
        deg1BlockOp R₀ Z' k * deg1BlockOp R₀ Z' i ↔
      (R₀ i * shiftBlock k = R₀ k * shiftBlock i) ∧
      (R₀ i * Z' k = R₀ k * Z' i) ∧
      (Z' i * shiftBlock k = Z' k * shiftBlock i) ∧
      (Z' k * Z' i - Z' i * Z' k = shiftBlock i * R₀ k - shiftBlock k * R₀ i) := by
  rw [deg1BlockOp_mul, deg1BlockOp_mul, Matrix.fromBlocks_inj]
  constructor
  · rintro ⟨h1, h2, h3, h4⟩
    refine ⟨h1, h2, h3, ?_⟩
    calc Z' k * Z' i - Z' i * Z' k
        = (shiftBlock k * R₀ i + Z' k * Z' i) - shiftBlock k * R₀ i - Z' i * Z' k := by abel
      _ = (shiftBlock i * R₀ k + Z' i * Z' k) - shiftBlock k * R₀ i - Z' i * Z' k := by rw [← h4]
      _ = shiftBlock i * R₀ k - shiftBlock k * R₀ i := by abel
  · rintro ⟨h1, h2, h3, h4⟩
    refine ⟨h1, h2, h3, ?_⟩
    calc shiftBlock i * R₀ k + Z' i * Z' k
        = shiftBlock k * R₀ i + (shiftBlock i * R₀ k - shiftBlock k * R₀ i) + Z' i * Z' k := by
            abel
      _ = shiftBlock k * R₀ i + (Z' k * Z' i - Z' i * Z' k) + Z' i * Z' k := by rw [← h4]
      _ = shiftBlock k * R₀ i + Z' k * Z' i := by abel

/-- Exact entrywise commutator slice identity `(Slice)` from `W19-03` Theorem 9.2 item 1(b). -/
theorem deg1_commutator_slice_identity {B₀ n₁ : ℕ}
    {R₀ : Fin n₁ → Matrix (Fin B₀) (Fin B₀ × Fin n₁) ℝ}
    {Z' : Fin n₁ → Matrix (Fin B₀ × Fin n₁) (Fin B₀ × Fin n₁) ℝ}
    {i k : Fin n₁}
    (hcomm : deg1BlockOp R₀ Z' i * deg1BlockOp R₀ Z' k =
      deg1BlockOp R₀ Z' k * deg1BlockOp R₀ Z' i)
    (j' j : Fin B₀) (l r : Fin n₁) :
    (Z' k * Z' i - Z' i * Z' k) (j', l) (j, r) =
      (if l = i then R₀ k j' (j, r) else 0) - (if l = k then R₀ i j' (j, r) else 0) := by
  have h4 := ((deg1BlockOp_comm_iff R₀ Z' i k).mp hcomm).2.2.2
  rw [h4, Matrix.sub_apply, shiftBlock_mul_apply, shiftBlock_mul_apply]

/-- Zero-solve single-slice recovery: for `i != k`, the `l = i` row slice of `[Z'_k, Z'_i]`
recovers `R_{0, k}` identically (`W19-03` Theorem 9.2 item 1(b)). -/
theorem deg1_single_slice_recovery {B₀ n₁ : ℕ}
    {R₀ : Fin n₁ → Matrix (Fin B₀) (Fin B₀ × Fin n₁) ℝ}
    {Z' : Fin n₁ → Matrix (Fin B₀ × Fin n₁) (Fin B₀ × Fin n₁) ℝ}
    {i k : Fin n₁} (hik : i ≠ k)
    (hcomm : deg1BlockOp R₀ Z' i * deg1BlockOp R₀ Z' k =
      deg1BlockOp R₀ Z' k * deg1BlockOp R₀ Z' i)
    (j' j : Fin B₀) (r : Fin n₁) :
    (Z' k * Z' i - Z' i * Z' k) (j', i) (j, r) = R₀ k j' (j, r) := by
  rw [deg1_commutator_slice_identity hcomm]
  simp [hik]

/-- Zero support off `{i, k}` for the degree-1 block commutator (`W19-03` Theorem 9.2). -/
theorem deg1_commutator_off_support_zero {B₀ n₁ : ℕ}
    {R₀ : Fin n₁ → Matrix (Fin B₀) (Fin B₀ × Fin n₁) ℝ}
    {Z' : Fin n₁ → Matrix (Fin B₀ × Fin n₁) (Fin B₀ × Fin n₁) ℝ}
    {i k l : Fin n₁} (hli : l ≠ i) (hlk : l ≠ k)
    (hcomm : deg1BlockOp R₀ Z' i * deg1BlockOp R₀ Z' k =
      deg1BlockOp R₀ Z' k * deg1BlockOp R₀ Z' i)
    (j' j : Fin B₀) (r : Fin n₁) :
    (Z' k * Z' i - Z' i * Z' k) (j', l) (j, r) = 0 := by
  rw [deg1_commutator_slice_identity hcomm]
  simp [hli, hlk]

/-- Reversed commutator `(Slice-rev)` gives `-R_{0, k}` at the `l = i` slice (`W20-03` NC1). -/
theorem deg1_reversed_commutator_neg_slice {B₀ n₁ : ℕ}
    {R₀ : Fin n₁ → Matrix (Fin B₀) (Fin B₀ × Fin n₁) ℝ}
    {Z' : Fin n₁ → Matrix (Fin B₀ × Fin n₁) (Fin B₀ × Fin n₁) ℝ}
    {i k : Fin n₁} (hik : i ≠ k)
    (hcomm : deg1BlockOp R₀ Z' i * deg1BlockOp R₀ Z' k =
      deg1BlockOp R₀ Z' k * deg1BlockOp R₀ Z' i)
    (j' j : Fin B₀) (r : Fin n₁) :
    (Z' i * Z' k - Z' k * Z' i) (j', i) (j, r) = -R₀ k j' (j, r) := by
  have h := deg1_single_slice_recovery hik hcomm j' j r
  have hneg : (Z' i * Z' k - Z' k * Z' i) (j', i) (j, r) =
      -(Z' k * Z' i - Z' i * Z' k) (j', i) (j, r) := by
    simp [Matrix.sub_apply]
  linarith

/-- The sign-sensitive trace-form matrix `H_p = E^T diag(d_p) E` (`W20-03` Lemma 3.1). -/
def traceForm {b : ℕ} (E : Matrix (Fin b) (Fin b) ℝ) (d : Fin b → ℝ) :
    Matrix (Fin b) (Fin b) ℝ :=
  Eᵀ * Matrix.diagonal d * E

/-- Every trace form `H_p = E^T diag(d_p) E` is real symmetric. -/
theorem traceForm_isSymm {b : ℕ} (E : Matrix (Fin b) (Fin b) ℝ) (d : Fin b → ℝ) :
    (traceForm E d).IsSymm := by
  unfold Matrix.IsSymm traceForm
  rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose,
    Matrix.diagonal_transpose, Matrix.mul_assoc]

/-- Exact trace representation `tr(g_a(A) g_{b'}(A) D_p) = (E^T diag(d_p) E)_{a, b'}`
(`W20-03` Lemma 3.1 equation `(Cong)`). -/
theorem traceForm_eq_trace_of_inv {b : ℕ}
    (E Einv : Matrix (Fin b) (Fin b) ℝ) (hR : E * Einv = 1) (d : Fin b → ℝ)
    (a b' : Fin b) :
    Matrix.trace
      ((Einv * Matrix.diagonal (fun c => E c a) * E) *
       (Einv * Matrix.diagonal (fun c => E c b') * E) *
       (Einv * Matrix.diagonal d * E)) =
      traceForm E d a b' := by
  have h_prod :
      (Einv * Matrix.diagonal (fun c => E c a) * E) *
        (Einv * Matrix.diagonal (fun c => E c b') * E) *
        (Einv * Matrix.diagonal d * E) =
      Einv * Matrix.diagonal (fun c => E c a * E c b' * d c) * E := by
    calc (Einv * Matrix.diagonal (fun c => E c a) * E) *
            (Einv * Matrix.diagonal (fun c => E c b') * E) *
            (Einv * Matrix.diagonal d * E)
        = Einv * Matrix.diagonal (fun c => E c a) * (E * Einv) *
            Matrix.diagonal (fun c => E c b') * (E * Einv) *
            Matrix.diagonal d * E := by simp [Matrix.mul_assoc]
      _ = Einv * Matrix.diagonal (fun c => E c a * E c b' * d c) * E := by
            simp [hR, Matrix.mul_assoc, Matrix.diagonal_mul_diagonal]
  rw [h_prod, Matrix.trace_mul_cycle, hR, Matrix.one_mul, Matrix.trace_diagonal]
  unfold traceForm
  rw [Matrix.mul_apply]
  refine Finset.sum_congr rfl fun c _ => ?_
  rw [Matrix.mul_diagonal, Matrix.transpose_apply]
  ring

/-- Factorization `H_p = H_empty * D_p` (`W20-03` Lemma 3.1). -/
theorem traceForm_eq_empty_mul {b : ℕ}
    (E Einv : Matrix (Fin b) (Fin b) ℝ) (hR : E * Einv = 1) (d : Fin b → ℝ) :
    traceForm E d = traceForm E (fun _ => 1) * (Einv * Matrix.diagonal d * E) := by
  unfold traceForm
  simp only [Matrix.diagonal_one, Matrix.mul_one]
  calc Eᵀ * Matrix.diagonal d * E
      = Eᵀ * 1 * Matrix.diagonal d * E := by simp
    _ = Eᵀ * (E * Einv) * Matrix.diagonal d * E := by rw [hR]
    _ = Eᵀ * E * (Einv * Matrix.diagonal d * E) := by simp [Matrix.mul_assoc]

/-- Exact quadratic-form congruence `v^T H_p v = sum_c d_p(c) * (E v)_c^2`. -/
theorem traceForm_quadForm {b : ℕ} (E : Matrix (Fin b) (Fin b) ℝ)
    (d : Fin b → ℝ) (v : Fin b → ℝ) :
    v ⬝ᵥ (traceForm E d *ᵥ v) = ∑ c : Fin b, d c * (E *ᵥ v) c ^ 2 := by
  unfold traceForm
  rw [Matrix.mul_assoc, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec,
    Matrix.vecMul_transpose, ← Matrix.mulVec_mulVec]
  simp only [dotProduct, Matrix.mulVec_diagonal]
  refine Finset.sum_congr rfl fun c _ => ?_
  ring

/-- Strict positive definiteness of `traceForm E d` when `E` is invertible and `d > 0`
(in particular `H_empty = E^T E`). -/
theorem traceForm_posDef_of_pos {b : ℕ} {E : Matrix (Fin b) (Fin b) ℝ}
    (hE : IsUnit E.det) {d : Fin b → ℝ} (hd : ∀ c, 0 < d c) :
    (traceForm E d).PosDef := by
  rw [Matrix.posDef_iff_dotProduct_mulVec]
  refine ⟨?_, ?_⟩
  · ext i j
    simp only [Matrix.conjTranspose_apply, star_trivial]
    exact congr_fun (congr_fun (traceForm_isSymm E d) i) j
  · intro v hv
    simp only [star_trivial]
    rw [traceForm_quadForm]
    have hEv_ne : E *ᵥ v ≠ 0 := by
      intro h0
      have h_eq : v = 0 := by
        have h_inv : E⁻¹ * E = 1 := Matrix.nonsing_inv_mul E hE
        calc v = (1 : Matrix (Fin b) (Fin b) ℝ) *ᵥ v := by simp
          _ = (E⁻¹ * E) *ᵥ v := by rw [h_inv]
          _ = E⁻¹ *ᵥ (E *ᵥ v) := by rw [Matrix.mulVec_mulVec]
          _ = 0 := by rw [h0, Matrix.mulVec_zero]
      exact hv h_eq
    obtain ⟨c₀, hc₀⟩ : ∃ c₀, (E *ᵥ v) c₀ ≠ 0 := Function.ne_iff.mp hEv_ne
    apply Finset.sum_pos'
    · intro c _
      exact mul_nonneg (le_of_lt (hd c)) (sq_nonneg _)
    · exact ⟨c₀, Finset.mem_univ c₀, mul_pos (hd c₀) (sq_pos_of_ne_zero hc₀)⟩

/-- Positive-definite subspace predicate for a real quadratic form. -/
def IsPosDefOn {b : ℕ} (H : Matrix (Fin b) (Fin b) ℝ)
    (V : Submodule ℝ (Fin b → ℝ)) : Prop :=
  ∀ v ∈ V, v ≠ 0 → 0 < v ⬝ᵥ (H *ᵥ v)

/-- Negative-definite subspace predicate for a real quadratic form. -/
def IsNegDefOn {b : ℕ} (H : Matrix (Fin b) (Fin b) ℝ)
    (V : Submodule ℝ (Fin b → ℝ)) : Prop :=
  ∀ v ∈ V, v ≠ 0 → v ⬝ᵥ (H *ᵥ v) < 0

/-- Exact count of strictly positive diagonal entries. -/
noncomputable def posCount {b : ℕ} (d : Fin b → ℝ) : ℕ :=
  (Finset.univ.filter (fun c => 0 < d c)).card

/-- Exact count of strictly negative diagonal entries. -/
noncomputable def negCount {b : ℕ} (d : Fin b → ℝ) : ℕ :=
  (Finset.univ.filter (fun c => d c < 0)).card

/-- Exact count of zero diagonal entries. -/
noncomputable def zeroCount {b : ℕ} (d : Fin b → ℝ) : ℕ :=
  (Finset.univ.filter (fun c => d c = 0)).card

/-- Exact Sylvester signature `n_+ - n_-` of a diagonal weight vector. -/
noncomputable def diagSignature {b : ℕ} (d : Fin b → ℝ) : ℤ :=
  (posCount d : ℤ) - (negCount d : ℤ)

/-- Invertible congruence preserves positive-definite subspace dimensions. -/
theorem congruence_preserves_posDef_dim {b : ℕ} (H P : Matrix (Fin b) (Fin b) ℝ)
    (hP : IsUnit P.det) {V : Submodule ℝ (Fin b → ℝ)} (hV : IsPosDefOn H V) :
    ∃ W : Submodule ℝ (Fin b → ℝ),
      IsPosDefOn (Pᵀ * H * P) W ∧ Module.finrank ℝ W = Module.finrank ℝ V := by
  let e : (Fin b → ℝ) ≃ₗ[ℝ] (Fin b → ℝ) :=
    Matrix.toLinearEquiv' P (Matrix.invertibleOfIsUnitDet P hP)
  refine ⟨V.map e.symm.toLinearMap, ?_, ?_⟩
  · intro w hw hw_ne
    rcases Submodule.mem_map.mp hw with ⟨v, hv, rfl⟩
    simp only [LinearEquiv.coe_coe] at hw_ne ⊢
    have hv_ne : v ≠ 0 := by
      intro h0
      apply hw_ne
      simp [h0]
    have hPv : P *ᵥ e.symm v = v := e.apply_symm_apply v
    have h_quad : e.symm v ⬝ᵥ ((Pᵀ * H * P) *ᵥ e.symm v) = v ⬝ᵥ (H *ᵥ v) := by
      rw [Matrix.mul_assoc, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec,
        Matrix.dotProduct_mulVec, Matrix.vecMul_transpose, hPv]
    rw [h_quad]
    exact hV v hv hv_ne
  · exact LinearEquiv.finrank_map_eq e.symm V

/-- Invertible congruence preserves negative-definite subspace dimensions. -/
theorem congruence_preserves_negDef_dim {b : ℕ} (H P : Matrix (Fin b) (Fin b) ℝ)
    (hP : IsUnit P.det) {V : Submodule ℝ (Fin b → ℝ)} (hV : IsNegDefOn H V) :
    ∃ W : Submodule ℝ (Fin b → ℝ),
      IsNegDefOn (Pᵀ * H * P) W ∧ Module.finrank ℝ W = Module.finrank ℝ V := by
  have hneg : IsPosDefOn (-H) V := by
    intro v hv hv_ne
    have := hV v hv hv_ne
    rw [Matrix.neg_mulVec, dotProduct_neg]
    linarith
  obtain ⟨W, hW, hdim⟩ := congruence_preserves_posDef_dim (-H) P hP hneg
  refine ⟨W, ?_, hdim⟩
  intro w hw hw_ne
  have := hW w hw hw_ne
  have h_eq : Pᵀ * (-H) * P = -(Pᵀ * H * P) := by
    rw [Matrix.mul_neg, Matrix.neg_mul]
  rw [h_eq, Matrix.neg_mulVec, dotProduct_neg] at this
  linarith

/-- Helper: coordinate subspace supported on a decidable predicate has `finrank` equal to
its filter cardinality. -/
private theorem coordSubmodule_finrank {b : ℕ} (p : Fin b → Prop) [DecidablePred p] :
    Module.finrank ℝ
      ({ carrier := { w : Fin b → ℝ | ∀ c, ¬ p c → w c = 0 },
         add_mem' := fun ha hb c hc => by simp [ha c hc, hb c hc],
         zero_mem' := fun c _ => rfl,
         smul_mem' := fun r x hx c hc => by simp [hx c hc] } : Submodule ℝ (Fin b → ℝ)) =
      (Finset.univ.filter p).card := by
  let S : Submodule ℝ (Fin b → ℝ) :=
    { carrier := { w : Fin b → ℝ | ∀ c, ¬ p c → w c = 0 }
      add_mem' := fun ha hb c hc => by simp [ha c hc, hb c hc]
      zero_mem' := fun c _ => rfl
      smul_mem' := fun r x hx c hc => by simp [hx c hc] }
  let φ : S ≃ₗ[ℝ] ({ c : Fin b // p c } → ℝ) :=
    { toFun := fun w c => w.1 c.1
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl
      invFun := fun f =>
        ⟨fun c => if h : p c then f ⟨c, h⟩ else 0,
         fun c hc => by simp [hc]⟩
      left_inv := fun w => by
        ext c
        by_cases h : p c
        · simp [h]
        · simp [h, w.2 c h]
      right_inv := fun f => by
        ext c
        simp [c.2] }
  rw [LinearEquiv.finrank_eq φ, Module.finrank_fintype_fun_eq_card, Fintype.card_subtype]

/-- Sylvester's Law of Inertia (positive index) for `H_p = E^T diag(d_p) E`
(`W20-03` Lemma 3.1 item 2): the maximum dimension of a subspace on which `H_p` is
strictly positive definite equals `posCount d`. -/
theorem traceForm_sylvester_pos_inertia {b : ℕ}
    {E : Matrix (Fin b) (Fin b) ℝ} (hE : IsUnit E.det) (d : Fin b → ℝ) :
    (∃ V : Submodule ℝ (Fin b → ℝ),
        IsPosDefOn (traceForm E d) V ∧ Module.finrank ℝ V = posCount d) ∧
    (∀ V : Submodule ℝ (Fin b → ℝ),
        IsPosDefOn (traceForm E d) V → Module.finrank ℝ V ≤ posCount d) := by
  let e : (Fin b → ℝ) ≃ₗ[ℝ] (Fin b → ℝ) :=
    Matrix.toLinearEquiv' E (Matrix.invertibleOfIsUnitDet E hE)
  let Wpos : Submodule ℝ (Fin b → ℝ) :=
    { carrier := { w : Fin b → ℝ | ∀ c, ¬ (0 < d c) → w c = 0 }
      add_mem' := fun ha hb c hc => by simp [ha c hc, hb c hc]
      zero_mem' := fun c _ => rfl
      smul_mem' := fun r x hx c hc => by simp [hx c hc] }
  let Wnonpos : Submodule ℝ (Fin b → ℝ) :=
    { carrier := { w : Fin b → ℝ | ∀ c, ¬ ¬ (0 < d c) → w c = 0 }
      add_mem' := fun ha hb c hc => by simp [ha c hc, hb c hc]
      zero_mem' := fun c _ => rfl
      smul_mem' := fun r x hx c hc => by simp [hx c hc] }
  have hWpos_dim : Module.finrank ℝ Wpos = posCount d :=
    coordSubmodule_finrank (fun c => 0 < d c)
  have hWnonpos_dim : Module.finrank ℝ Wnonpos = (Finset.univ.filter (fun c => ¬ (0 < d c))).card :=
    coordSubmodule_finrank (fun c => ¬ (0 < d c))
  constructor
  · refine ⟨Wpos.map e.symm.toLinearMap, ?_, ?_⟩
    · intro v hv hv_ne
      rcases Submodule.mem_map.mp hv with ⟨w, hw, rfl⟩
      simp only [LinearEquiv.coe_coe] at hv_ne ⊢
      have hw_ne : w ≠ 0 := by
        intro h0
        apply hv_ne
        simp [h0]
      have hEv : E *ᵥ e.symm w = w := e.apply_symm_apply w
      rw [traceForm_quadForm, hEv]
      obtain ⟨c₀, hc₀⟩ : ∃ c₀, w c₀ ≠ 0 := Function.ne_iff.mp hw_ne
      have hd₀ : 0 < d c₀ := by
        by_contra hnot
        exact hc₀ (hw c₀ hnot)
      apply Finset.sum_pos'
      · intro c _
        by_cases hpos : 0 < d c
        · exact mul_nonneg (le_of_lt hpos) (sq_nonneg _)
        · simp [hw c hpos]
      · exact ⟨c₀, Finset.mem_univ c₀, mul_pos hd₀ (sq_pos_of_ne_zero hc₀)⟩
    · rw [LinearEquiv.finrank_map_eq, hWpos_dim]
  · intro V hV
    let V' : Submodule ℝ (Fin b → ℝ) := V.map e.toLinearMap
    have h_inf : V' ⊓ Wnonpos = ⊥ := by
      rw [Submodule.eq_bot_iff]
      intro w ⟨hwV', hwN⟩
      rcases Submodule.mem_map.mp hwV' with ⟨v, hv, rfl⟩
      simp only [LinearEquiv.coe_coe] at hwN ⊢
      by_contra h_ne
      have hv_ne : v ≠ 0 := by
        intro h0
        apply h_ne
        simp [h0]
      have h_pos : 0 < v ⬝ᵥ (traceForm E d *ᵥ v) := hV v hv hv_ne
      rw [traceForm_quadForm] at h_pos
      have h_le : ∑ c : Fin b, d c * (E *ᵥ v) c ^ 2 ≤ 0 := by
        apply Finset.sum_nonpos
        intro c _
        by_cases hc : 0 < d c
        · have h0 : (E *ᵥ v) c = 0 := hwN c (not_not.mpr hc)
          simp [h0]
        · exact mul_nonpos_of_nonpos_of_nonneg (le_of_not_gt hc) (sq_nonneg _)
      linarith
    have h_sum := Submodule.finrank_sup_add_finrank_inf_eq V' Wnonpos
    rw [h_inf, finrank_bot, add_zero] at h_sum
    have h_sup_le : Module.finrank ℝ ↥(V' ⊔ Wnonpos) ≤ b := by
      calc Module.finrank ℝ ↥(V' ⊔ Wnonpos)
          ≤ Module.finrank ℝ (Fin b → ℝ) := Submodule.finrank_le (V' ⊔ Wnonpos)
        _ = b := by rw [Module.finrank_fintype_fun_eq_card, Fintype.card_fin]
    have h_part : posCount d + (Finset.univ.filter (fun c => ¬ (0 < d c))).card = b := by
      unfold posCount
      rw [Finset.card_filter_add_card_filter_not, Finset.card_fin]
    have hV'_dim : Module.finrank ℝ V' = Module.finrank ℝ V :=
      LinearEquiv.finrank_map_eq e V
    omega

/-- Sylvester's Law of Inertia (negative index) for `H_p = E^T diag(d_p) E`
(`W20-03` Lemma 3.1 item 2). -/
theorem traceForm_sylvester_neg_inertia {b : ℕ}
    {E : Matrix (Fin b) (Fin b) ℝ} (hE : IsUnit E.det) (d : Fin b → ℝ) :
    (∃ V : Submodule ℝ (Fin b → ℝ),
        IsNegDefOn (traceForm E d) V ∧ Module.finrank ℝ V = negCount d) ∧
    (∀ V : Submodule ℝ (Fin b → ℝ),
        IsNegDefOn (traceForm E d) V → Module.finrank ℝ V ≤ negCount d) := by
  have hpos := traceForm_sylvester_pos_inertia hE (-d)
  have h_cnt : posCount (-d) = negCount d := by
    unfold posCount negCount
    congr 1
    ext c
    simp [Pi.neg_apply]
  have h_neg_form : traceForm E (-d) = -traceForm E d := by
    unfold traceForm
    have h_diag : Matrix.diagonal (-d) = -Matrix.diagonal d := by
      ext i j
      by_cases h : i = j <;> simp [h]
    rw [h_diag, Matrix.mul_neg, Matrix.neg_mul]
  have h_iff : ∀ V : Submodule ℝ (Fin b → ℝ),
      IsPosDefOn (traceForm E (-d)) V ↔ IsNegDefOn (traceForm E d) V := by
    intro V
    constructor
    · intro h v hv hv_ne
      have := h v hv hv_ne
      rw [h_neg_form, Matrix.neg_mulVec, dotProduct_neg] at this
      linarith
    · intro h v hv hv_ne
      have := h v hv hv_ne
      rw [h_neg_form, Matrix.neg_mulVec, dotProduct_neg]
      linarith
  rw [h_cnt] at hpos
  exact ⟨by obtain ⟨V, hV, hdim⟩ := hpos.1; exact ⟨V, (h_iff V).mp hV, hdim⟩,
         fun V hV => hpos.2 V ((h_iff V).mpr hV)⟩

/-- Kernel nullity of `H_p = E^T diag(d_p) E` equals `zeroCount d`. -/
theorem traceForm_ker_finrank {b : ℕ}
    {E : Matrix (Fin b) (Fin b) ℝ} (hE : IsUnit E.det) (d : Fin b → ℝ) :
    Module.finrank ℝ (LinearMap.ker (traceForm E d).mulVecLin) = zeroCount d := by
  let e : (Fin b → ℝ) ≃ₗ[ℝ] (Fin b → ℝ) :=
    Matrix.toLinearEquiv' E (Matrix.invertibleOfIsUnitDet E hE)
  have hEt : IsUnit Eᵀ.det := by
    rw [Matrix.det_transpose]
    exact hE
  let eT : (Fin b → ℝ) ≃ₗ[ℝ] (Fin b → ℝ) :=
    Matrix.toLinearEquiv' Eᵀ (Matrix.invertibleOfIsUnitDet Eᵀ hEt)
  let Wzero : Submodule ℝ (Fin b → ℝ) :=
    { carrier := { w : Fin b → ℝ | ∀ c, ¬ (d c = 0) → w c = 0 }
      add_mem' := fun ha hb c hc => by simp [ha c hc, hb c hc]
      zero_mem' := fun c _ => rfl
      smul_mem' := fun r x hx c hc => by simp [hx c hc] }
  have h_eq : LinearMap.ker (traceForm E d).mulVecLin = Wzero.map e.symm.toLinearMap := by
    ext v
    simp only [LinearMap.mem_ker, Matrix.mulVecLin_apply, Submodule.mem_map]
    constructor
    · intro hv
      refine ⟨E *ᵥ v, ?_, ?_⟩
      · intro c hdc
        have h_mul : eT (Matrix.diagonal d *ᵥ (E *ᵥ v)) = 0 := by
          change Eᵀ *ᵥ (Matrix.diagonal d *ᵥ (E *ᵥ v)) = 0
          rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec]
          exact hv
        have h_diag : Matrix.diagonal d *ᵥ (E *ᵥ v) = 0 := eT.injective (by simpa using h_mul)
        have hc := congr_fun h_diag c
        rw [Matrix.mulVec_diagonal] at hc
        exact (mul_eq_zero.mp hc).resolve_left hdc
      · exact e.symm_apply_apply v
    · rintro ⟨w, hw, rfl⟩
      simp only [LinearEquiv.coe_coe]
      have hEv : E *ᵥ e.symm w = w := e.apply_symm_apply w
      unfold traceForm
      rw [Matrix.mul_assoc, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, hEv]
      have h_diag : Matrix.diagonal d *ᵥ w = 0 := by
        ext c
        rw [Matrix.mulVec_diagonal]
        by_cases hdc : d c = 0
        · simp [hdc]
        · simp [hw c hdc]
      rw [h_diag, Matrix.mulVec_zero]
  rw [h_eq, LinearEquiv.finrank_map_eq]
  exact coordSubmodule_finrank (fun c => d c = 0)

/-- Complete invariance of inertia under arbitrary positive magnitude rescalings
(`W20-03` Lemma 3.1 item 2). -/
theorem inertia_invariant_under_pos_scaling {b : ℕ} (d m : Fin b → ℝ)
    (hm : ∀ c, 0 < m c) :
    posCount (fun c => m c * d c) = posCount d ∧
    negCount (fun c => m c * d c) = negCount d ∧
    zeroCount (fun c => m c * d c) = zeroCount d := by
  refine ⟨?_, ?_, ?_⟩
  · unfold posCount
    congr 1; ext c
    simp [mul_pos_iff_of_pos_left (hm c)]
  · unfold negCount
    congr 1; ext c
    simp [mul_neg_iff, hm c, not_lt.mpr (le_of_lt (hm c))]
  · unfold zeroCount
    congr 1; ext c
    simp [ne_of_gt (hm c)]

/-- Exact single sign-flip sensitivity: flipping one positive weight `d c_0 > 0` to `-d c_0 < 0`
raises `negCount` by 1, drops `posCount` by 1, and flips the quadratic form on `v = E^-1 e_{c_0}`
from strictly positive to strictly negative. -/
theorem single_sign_flip_shifts_inertia {b : ℕ}
    {E : Matrix (Fin b) (Fin b) ℝ} (hE : IsUnit E.det)
    (d : Fin b → ℝ) (c₀ : Fin b) (hc₀ : 0 < d c₀) :
    let d' : Fin b → ℝ := Function.update d c₀ (-d c₀)
    negCount d' = negCount d + 1 ∧
    posCount d' + 1 = posCount d ∧
    ∃ v : Fin b → ℝ,
      0 < v ⬝ᵥ (traceForm E d *ᵥ v) ∧
      v ⬝ᵥ (traceForm E d' *ᵥ v) < 0 := by
  intro d'
  have hc₀_not_neg : c₀ ∉ Finset.univ.filter (fun c => d c < 0) := by
    simp [not_lt.mpr (le_of_lt hc₀)]
  have h_neg_eq :
      Finset.univ.filter (fun c => d' c < 0) =
        insert c₀ (Finset.univ.filter (fun c => d c < 0)) := by
    ext c
    by_cases h : c = c₀
    · subst h
      simp [d', hc₀]
    · simp [d', h]
  have h_pos_eq :
      Finset.univ.filter (fun c => 0 < d c) =
        insert c₀ (Finset.univ.filter (fun c => 0 < d' c)) := by
    ext c
    by_cases h : c = c₀
    · subst h
      simp [d', hc₀]
    · simp [d', h]
  have hc₀_not_pos' : c₀ ∉ Finset.univ.filter (fun c => 0 < d' c) := by
    simp [d', not_lt.mpr (le_of_lt (neg_lt_zero.mpr hc₀))]
  refine ⟨?_, ?_, ?_⟩
  · unfold negCount
    rw [h_neg_eq, Finset.card_insert_of_notMem hc₀_not_neg]
  · unfold posCount
    rw [h_pos_eq, Finset.card_insert_of_notMem hc₀_not_pos']
  · let e : (Fin b → ℝ) ≃ₗ[ℝ] (Fin b → ℝ) :=
      Matrix.toLinearEquiv' E (Matrix.invertibleOfIsUnitDet E hE)
    refine ⟨e.symm (Pi.single c₀ 1), ?_, ?_⟩
    · have hEv : E *ᵥ e.symm (Pi.single c₀ 1) = Pi.single c₀ 1 :=
        e.apply_symm_apply (Pi.single c₀ 1)
      rw [traceForm_quadForm, hEv]
      rw [Finset.sum_eq_single c₀]
      · simp [hc₀]
      · intro c _ hne
        simp [Pi.single_eq_of_ne hne]
      · intro h
        exact absurd (Finset.mem_univ c₀) h
    · have hEv : E *ᵥ e.symm (Pi.single c₀ 1) = Pi.single c₀ 1 :=
        e.apply_symm_apply (Pi.single c₀ 1)
      rw [traceForm_quadForm, hEv]
      rw [Finset.sum_eq_single c₀]
      · simp [d', hc₀]
      · intro c _ hne
        simp [Pi.single_eq_of_ne hne]
      · intro h
        exact absurd (Finset.mem_univ c₀) h

/-- Unconditional nonlinearity of signature (`W20-03` Proposition 4.3 item 3):
for every `b >= 1`, `sig(2 H_empty) = b != 2 b` and `sig(H_empty + H_empty) = b != 2 b`. -/
theorem signature_nonhomogeneous_and_nonadditive {b : ℕ} (hb : 1 ≤ b) :
    diagSignature (fun _ : Fin b => (2 : ℝ)) = (b : ℤ) ∧
    diagSignature (fun _ : Fin b => (1 : ℝ)) = (b : ℤ) ∧
    diagSignature (fun _ : Fin b => (2 : ℝ)) ≠ 2 * diagSignature (fun _ : Fin b => (1 : ℝ)) := by
  have h1 : diagSignature (fun _ : Fin b => (1 : ℝ)) = (b : ℤ) := by
    unfold diagSignature posCount negCount
    have hp : (Finset.univ.filter (fun _ : Fin b => (0 : ℝ) < 1)).card = b := by
      simp
    have hn : (Finset.univ.filter (fun _ : Fin b => (1 : ℝ) < 0)).card = 0 := by
      simp
    rw [hp, hn]
    omega
  have h2 : diagSignature (fun _ : Fin b => (2 : ℝ)) = (b : ℤ) := by
    unfold diagSignature posCount negCount
    have hp : (Finset.univ.filter (fun _ : Fin b => (0 : ℝ) < 2)).card = b := by
      simp
    have hn : (Finset.univ.filter (fun _ : Fin b => (2 : ℝ) < 0)).card = 0 := by
      simp
    rw [hp, hn]
    omega
  refine ⟨h2, h1, ?_⟩
  omega

/-! ## Section 3: Quantified `alpha < 1/82` (and `1/52`) B6 Criterion above `k >= 73984` -/

/-- Dyadic-shell induction: `256 * (e + 1)^2 <= 2^e` for every `e >= 17` (`W20-04` Theorem 2.1). -/
theorem two_pow_ge_256_mul_sq_succ : ∀ e : ℕ, 17 ≤ e → 256 * (e + 1) ^ 2 ≤ 2 ^ e := by
  intro e he
  induction e, he using Nat.le_induction with
  | base => norm_num
  | succ e he ih =>
    have h_step : 256 * (e + 2) ^ 2 ≤ 2 * (256 * (e + 1) ^ 2) := by
      nlinarith
    calc 256 * (e + 1 + 1) ^ 2
        = 256 * (e + 2) ^ 2 := by ring
      _ ≤ 2 * (256 * (e + 1) ^ 2) := h_step
      _ ≤ 2 * 2 ^ e := Nat.mul_le_mul_left 2 ih
      _ = 2 ^ (e + 1) := by ring

/-- Uniform slow-window shell bound `16 * ceil(log_2 k) <= floor(sqrt k)` for ALL `k >= 73984`
(`W20-04` Theorem 2.1 item 3). -/
theorem slowWindow_db_le_K (k : ℕ) (hk : 73984 ≤ k) :
    16 * Nat.clog 2 k ≤ Nat.sqrt k := by
  by_cases h_shell : k ≤ 2 ^ 17
  · have h_clog : Nat.clog 2 k ≤ 17 := (Nat.clog_le_iff_le_pow (by norm_num)).mpr h_shell
    have h_sqrt : 272 ≤ Nat.sqrt k := by
      rw [Nat.le_sqrt]
      omega
    omega
  · push Not at h_shell
    have hk_gt_one : 1 < k := by omega
    have h_clog_gt : 17 < Nat.clog 2 k := by
      by_contra h_le
      push Not at h_le
      have := (Nat.clog_le_iff_le_pow (by norm_num)).mp h_le
      omega
    set e : ℕ := Nat.clog 2 k - 1
    have he17 : 17 ≤ e := by omega
    have he_succ : e + 1 = Nat.clog 2 k := by omega
    have h_pow_lt : 2 ^ e < k := Nat.pow_pred_clog_lt_self (by norm_num) hk_gt_one
    have h_ind : 256 * (e + 1) ^ 2 ≤ 2 ^ e := two_pow_ge_256_mul_sq_succ e he17
    rw [Nat.le_sqrt]
    calc 16 * Nat.clog 2 k * (16 * Nat.clog 2 k)
        = 256 * (e + 1) ^ 2 := by rw [← he_succ]; ring
      _ ≤ 2 ^ e := h_ind
      _ ≤ k := le_of_lt h_pow_lt

/-- Exact counterexample at `k = 70000` showing why the discontinuous jump of `ceil(log_2 k)`
at `2^16 + 1 = 65537` necessitates the uniform threshold `k >= 73984` (`W20-04` NC21). -/
theorem slowWindow_db_gt_K_at_70000 : 16 * Nat.clog 2 70000 > Nat.sqrt 70000 := by
  have h_clog : 17 ≤ Nat.clog 2 70000 := by
    by_contra h_lt
    push Not at h_lt
    have h16 : Nat.clog 2 70000 ≤ 16 := by omega
    have := (Nat.clog_le_iff_le_pow (by norm_num)).mp h16
    norm_num at this
  have h_sqrt : Nat.sqrt 70000 < 265 := by
    rw [Nat.sqrt_lt']
    norm_num
  omega

/-- Window count lower bound `sqrt k < 5 * n_win` for every `k >= 73984`
(`W20-04` Theorem 2.1 item 3). -/
theorem slowWindow_five_nwin_gt_sqrt (k : ℕ) (hk : 73984 ≤ k) :
    Real.sqrt k < 5 * (((k / 2) / (2 * Nat.sqrt k) : ℕ) : ℝ) := by
  set K : ℕ := Nat.sqrt k
  set n_win : ℕ := (k / 2) / (2 * K)
  have hK272 : 272 ≤ K := by
    rw [Nat.le_sqrt]
    omega
  have hK_sq : K * K ≤ k := Nat.sqrt_le k
  have hK_pos : 0 < 2 * K := by omega
  have h_div : k / 2 < 2 * K * (n_win + 1) := by
    have := Nat.lt_mul_div_succ (k / 2) hK_pos
    simpa [n_win, mul_comm, mul_left_comm, mul_assoc] using this
  have h_nat_gt : K + 1 < 5 * n_win := by
    have h_half : K * K ≤ 2 * (k / 2) + 1 := by omega
    nlinarith
  have h_real_lt : Real.sqrt (k : ℝ) < (K + 1 : ℝ) := by
    rw [Real.sqrt_lt' (by positivity)]
    have h_lt : k < (K + 1) * (K + 1) := Nat.lt_succ_sqrt k
    have h_cast : (k : ℝ) < ((K + 1 : ℕ) : ℝ) * ((K + 1 : ℕ) : ℝ) := by exact_mod_cast h_lt
    push_cast at h_cast
    nlinarith
  have h_nat_cast : ((K + 1 : ℕ) : ℝ) < (5 * n_win : ℕ) := by exact_mod_cast h_nat_gt
  push_cast at h_nat_cast
  linarith

/-- Monotone ratio `Phi_{q, beta, alpha}(K) = K^(1/q - alpha) / (ln K)^beta`
from `W20-04` Theorem 2.2, parameterized by `q > 0` (covering both `q = 82` and `q = 52`). -/
noncomputable def b6MonotoneRatio (q β α K : ℝ) : ℝ :=
  K ^ (1 / q - α) / (Real.log K) ^ β

/-- Strict monotonicity of `b6MonotoneRatio q beta alpha` on the region
`ln K > q * beta / (1 - q * alpha)` (proved directly via `Real.log_le_sub_one_of_pos`). -/
theorem b6MonotoneRatio_strictMonoOn {q β α : ℝ}
    (hq : 0 < q) (hβ : 0 ≤ β) (hα : α < 1 / q) :
    StrictMonoOn (b6MonotoneRatio q β α)
      { K : ℝ | 1 < K ∧ q * β / (1 - q * α) < Real.log K } := by
  intro K₁ hK₁ K₂ hK₂ hlt
  have hγ : 0 < 1 - q * α := by
    have : q * α < 1 := by
      have := mul_lt_mul_of_pos_left hα hq
      field_simp at this
      linarith
    linarith
  have h_exp : 1 / q - α = (1 - q * α) / q := by
    field_simp
  have hK₁_pos : 0 < K₁ := by linarith [hK₁.1]
  have hK₂_pos : 0 < K₂ := by linarith [hK₂.1]
  have hu₁ : 0 < Real.log K₁ := Real.log_pos hK₁.1
  have hu₂ : 0 < Real.log K₂ := Real.log_pos hK₂.1
  have hu_lt : Real.log K₁ < Real.log K₂ := Real.log_lt_log hK₁_pos hlt
  have h_log_step :
      β * (Real.log (Real.log K₂) - Real.log (Real.log K₁)) <
        (1 / q - α) * (Real.log K₂ - Real.log K₁) := by
    have h_ratio_pos : 0 < Real.log K₂ / Real.log K₁ := div_pos hu₂ hu₁
    have h_le1 : Real.log (Real.log K₂) - Real.log (Real.log K₁) ≤
        (Real.log K₂ - Real.log K₁) / Real.log K₁ := by
      rw [← Real.log_div (ne_of_gt hu₂) (ne_of_gt hu₁)]
      have := Real.log_le_sub_one_of_pos h_ratio_pos
      have h_sub : Real.log K₂ / Real.log K₁ - 1 = (Real.log K₂ - Real.log K₁) / Real.log K₁ := by
        field_simp
      linarith
    have h_slope : β / Real.log K₁ < 1 / q - α := by
      rw [h_exp, div_lt_div_iff₀ hu₁ hq]
      have h_mul := (div_lt_iff₀ hγ).mp hK₁.2
      linarith
    calc β * (Real.log (Real.log K₂) - Real.log (Real.log K₁))
        ≤ β * ((Real.log K₂ - Real.log K₁) / Real.log K₁) :=
          mul_le_mul_of_nonneg_left h_le1 hβ
      _ = (β / Real.log K₁) * (Real.log K₂ - Real.log K₁) := by ring
      _ < (1 / q - α) * (Real.log K₂ - Real.log K₁) :=
          mul_lt_mul_of_pos_right h_slope (sub_pos.mpr hu_lt)
  have h_log_phi :
      Real.log (b6MonotoneRatio q β α K₁) < Real.log (b6MonotoneRatio q β α K₂) := by
    unfold b6MonotoneRatio
    rw [Real.log_div (ne_of_gt (Real.rpow_pos_of_pos hK₁_pos _))
          (ne_of_gt (Real.rpow_pos_of_pos hu₁ _)),
        Real.log_div (ne_of_gt (Real.rpow_pos_of_pos hK₂_pos _))
          (ne_of_gt (Real.rpow_pos_of_pos hu₂ _)),
        Real.log_rpow hK₁_pos, Real.log_rpow hu₁,
        Real.log_rpow hK₂_pos, Real.log_rpow hu₂]
    linarith
  have h_pos1 : 0 < b6MonotoneRatio q β α K₁ :=
    div_pos (Real.rpow_pos_of_pos hK₁_pos _) (Real.rpow_pos_of_pos hu₁ _)
  have h_pos2 : 0 < b6MonotoneRatio q β α K₂ :=
    div_pos (Real.rpow_pos_of_pos hK₂_pos _) (Real.rpow_pos_of_pos hu₂ _)
  exact (Real.log_lt_log_iff h_pos1 h_pos2).mp h_log_phi

/-- Quantified monotone threshold transfer (`W20-04` Theorem 2.2):
once `K_0` lies past `ln K_0 > q * beta / (1 - q * alpha)` and beats `D / c_0`,
every `K >= K_0` satisfies `c_0 * K^(1 + 1/q) / (ln K)^beta > D * K^(1 + alpha)`. -/
theorem b6_monotone_threshold_transfer {q β c₀ D α K₀ K : ℝ}
    (hq : 0 < q) (hβ : 0 ≤ β) (hc₀ : 0 < c₀) (hα : α < 1 / q)
    (hK₀_gt1 : 1 < K₀) (hK₀_mono : q * β / (1 - q * α) < Real.log K₀)
    (hK₀_beat : D < c₀ * b6MonotoneRatio q β α K₀)
    (hK : K₀ ≤ K) :
    D * K ^ (1 + α) < c₀ * K ^ (1 + 1 / q) / (Real.log K) ^ β := by
  have hK_gt1 : 1 < K := lt_of_lt_of_le hK₀_gt1 hK
  have hK_pos : 0 < K := by linarith
  have hK_mono : q * β / (1 - q * α) < Real.log K :=
    lt_of_lt_of_le hK₀_mono (Real.log_le_log (by linarith) hK)
  have h_ratio_le : b6MonotoneRatio q β α K₀ ≤ b6MonotoneRatio q β α K := by
    rcases eq_or_lt_of_le hK with rfl | h_lt
    · exact le_refl _
    · exact le_of_lt (b6MonotoneRatio_strictMonoOn hq hβ hα
        ⟨hK₀_gt1, hK₀_mono⟩ ⟨hK_gt1, hK_mono⟩ h_lt)
  have h_beat : D < c₀ * b6MonotoneRatio q β α K := by
    calc D < c₀ * b6MonotoneRatio q β α K₀ := hK₀_beat
      _ ≤ c₀ * b6MonotoneRatio q β α K := mul_le_mul_of_nonneg_left h_ratio_le (le_of_lt hc₀)
  have h_pow_pos : 0 < K ^ (1 + α) := Real.rpow_pos_of_pos hK_pos _
  have h_mul := mul_lt_mul_of_pos_right h_beat h_pow_pos
  have h_rpow_combine : K ^ (1 / q - α) * K ^ (1 + α) = K ^ (1 + 1 / q) := by
    rw [← Real.rpow_add hK_pos]
    congr 1
    ring
  unfold b6MonotoneRatio at h_mul
  calc D * K ^ (1 + α)
      < c₀ * (K ^ (1 / q - α) / (Real.log K) ^ β) * K ^ (1 + α) := h_mul
    _ = c₀ * (K ^ (1 / q - α) * K ^ (1 + α)) / (Real.log K) ^ β := by ring
    _ = c₀ * K ^ (1 + 1 / q) / (Real.log K) ^ β := by rw [h_rpow_combine]

/-- Closed-form effective threshold certification at `q = 82`, `beta = 5 / 82`,
`c_0 = 5 * 10^(-6) = 1 / 200000` (`W20-04` Theorem 2.2 item 1(b)). -/
theorem b6_effective_threshold_82 {D α K : ℝ}
    (hD : 0 < D) (hα0 : 0 ≤ α) (hα : α < 1 / 82) (hK_pos : 0 < K)
    (hK_ge : (164 / (1 - 82 * α)) * Real.log (max 1 (200000 * D)) +
        (10 / (1 - 82 * α)) * Real.log (10 / (1 - 82 * α)) ≤ Real.log K) :
    5 / (1 - 82 * α) < Real.log K ∧
      D * K ^ (1 + α) <
        (1 / 200000 : ℝ) * K ^ (1 + 1 / 82 : ℝ) / (Real.log K) ^ (5 / 82 : ℝ) := by
  set γ : ℝ := 1 - 82 * α
  set M_D : ℝ := max 1 (200000 * D)
  set u : ℝ := Real.log K
  have hγ_pos : 0 < γ := by linarith
  have hγ_le1 : γ ≤ 1 := by linarith
  have hMD_ge1 : 1 ≤ M_D := le_max_left _ _
  have hMD_ge : 200000 * D ≤ M_D := le_max_right _ _
  have h_logMD_nn : 0 ≤ Real.log M_D := Real.log_nonneg hMD_ge1
  have h_ten_div_ge : (10 : ℝ) ≤ 10 / γ := by
    rw [le_div_iff₀ hγ_pos]
    linarith
  have h_log_ten_div : (2 : ℝ) < Real.log (10 / γ) :=
    lt_of_lt_of_le two_lt_log_ten (Real.log_le_log (by norm_num) h_ten_div_ge)
  have hu_gt : 5 / γ < u := by
    have h1 : 0 ≤ (164 / γ) * Real.log M_D := by positivity
    have h2 : 20 / γ < (10 / γ) * Real.log (10 / γ) := by
      have h_mul : (10 / γ) * 2 < (10 / γ) * Real.log (10 / γ) :=
        mul_lt_mul_of_pos_left h_log_ten_div (by positivity)
      have h_eq : (10 / γ) * 2 = 20 / γ := by ring
      linarith
    have h3 : 5 / γ < 20 / γ := by
      rw [div_lt_div_iff₀ hγ_pos hγ_pos]
      linarith
    linarith
  have hu_pos : 0 < u := lt_trans (by positivity) hu_gt
  have hK_gt1 : 1 < K := by
    by_contra h_le
    push Not at h_le
    have h_log_np : Real.log K ≤ 0 := Real.log_nonpos (le_of_lt hK_pos) h_le
    linarith
  have h_five_log_u :
      5 * Real.log u ≤ (γ / 2) * u - 5 + 5 * Real.log (10 / γ) := by
    have ht_pos : 0 < γ * u / 10 := by positivity
    have h_split : u = (γ * u / 10) * (10 / γ) := by field_simp
    have h_log_split : Real.log u = Real.log (γ * u / 10) + Real.log (10 / γ) := by
      conv_lhs => rw [h_split]
      exact Real.log_mul (ne_of_gt ht_pos) (by positivity)
    have h_le := Real.log_le_sub_one_of_pos ht_pos
    linarith
  have h_slack : 82 * Real.log (200000 * D) + 5 ≤ γ * u - 5 * Real.log u := by
    have h_half : 82 * Real.log M_D + 5 * Real.log (10 / γ) ≤ (γ / 2) * u := by
      have h_mul := mul_le_mul_of_nonneg_left hK_ge (le_of_lt (half_pos hγ_pos))
      have h_lhs :
          (γ / 2) * ((164 / γ) * Real.log M_D + (10 / γ) * Real.log (10 / γ)) =
            82 * Real.log M_D + 5 * Real.log (10 / γ) := by
        field_simp
        ring
      linarith
    have h_log_le : Real.log (200000 * D) ≤ Real.log M_D :=
      Real.log_le_log (by positivity) hMD_ge
    linarith
  have h_log_phi_gt :
      Real.log (200000 * D) < Real.log (b6MonotoneRatio 82 (5 / 82) α K) := by
    have hK_pos : 0 < K := by linarith
    unfold b6MonotoneRatio
    rw [Real.log_div (ne_of_gt (Real.rpow_pos_of_pos hK_pos _))
          (ne_of_gt (Real.rpow_pos_of_pos hu_pos _)),
        Real.log_rpow hK_pos, Real.log_rpow hu_pos]
    have h_exp : 1 / (82 : ℝ) - α = γ / 82 := by dsimp [γ]; ring
    rw [h_exp]
    linarith
  have h_phi_gt : 200000 * D < b6MonotoneRatio 82 (5 / 82) α K := by
    have hK_pos : 0 < K := by linarith
    have h_pos_phi : 0 < b6MonotoneRatio 82 (5 / 82) α K :=
      div_pos (Real.rpow_pos_of_pos hK_pos _) (Real.rpow_pos_of_pos hu_pos _)
    exact (Real.log_lt_log_iff (by positivity) h_pos_phi).mp h_log_phi_gt
  refine ⟨hu_gt, ?_⟩
  have h_beat : D < (1 / 200000 : ℝ) * b6MonotoneRatio 82 (5 / 82) α K := by linarith
  have h_mono82 : (82 : ℝ) * (5 / 82) / (1 - 82 * α) < Real.log K := by
    have : (82 : ℝ) * (5 / 82) / (1 - 82 * α) = 5 / γ := by dsimp [γ]; ring
    rw [this]
    exact hu_gt
  exact b6_monotone_threshold_transfer (q := 82) (β := 5 / 82) (c₀ := 1 / 200000)
    (by norm_num) (by norm_num) (by norm_num) hα hK_gt1 h_mono82
    h_beat (le_refl K)

/-- Parametric `alpha < 1 / 52` threshold transfer (matching `W20-02` improved exponent):
any rank bound `D * K^(1 + alpha)` with `alpha < 1 / 52` is strictly beaten by
`c_0 * K^(1 + 1/52) / (ln K)^beta` above the monotone threshold. -/
theorem b6_monotone_threshold_transfer_52 {β c₀ D α K₀ K : ℝ}
    (hβ : 0 ≤ β) (hc₀ : 0 < c₀) (hα : α < 1 / 52)
    (hK₀_gt1 : 1 < K₀) (hK₀_mono : 52 * β / (1 - 52 * α) < Real.log K₀)
    (hK₀_beat : D < c₀ * b6MonotoneRatio 52 β α K₀)
    (hK : K₀ ≤ K) :
    D * K ^ (1 + α) < c₀ * K ^ (1 + 1 / 52 : ℝ) / (Real.log K) ^ β :=
  b6_monotone_threshold_transfer (q := 52) (by norm_num) hβ hc₀ hα hK₀_gt1 hK₀_mono hK₀_beat hK

/-- B6 Closing Contradiction Theorem (`W20-04` Theorem 2.2 item 2):
if any bounded failure of `(sigma_2(H_m) - 2 m) / log_2 m -> +infty` above `k >= 73984`
yields a compatible polynomial-rank extraction `r_K <= D * K^(1 + alpha)` (`0 <= alpha < 1/q`)
along an unbounded sequence `K -> +infty`, while the polynomial approximate sign-rank lower bound
`c_0 * K^(1 + 1/q) / (ln K)^beta < r_K` holds for all large `K`, then
`(sigma_2(H_m) - 2 m) / log_2 m -> +infty`. -/
theorem b6_closing_forces_root_divergence
    {q β c₀ : ℝ} (hq : 0 < q) (hβ : 0 ≤ β) (hc₀ : 0 < c₀)
    (sigma2 : ℕ → ℝ) (approxSignRank : ℕ → ℝ) (K_min : ℕ)
    (h_signRank_lb : ∀ K : ℕ, K_min ≤ K →
      c₀ * (K : ℝ) ^ (1 + 1 / q) / (Real.log (K : ℝ)) ^ β < approxSignRank K)
    (h_extract : ∀ D₀ : ℝ,
      (∀ N : ℕ, ∃ k ≥ max 73984 N, sigma2 k - 2 * (k : ℝ) ≤ D₀ * Real.logb 2 (k : ℝ)) →
      ∃ D > 0, ∃ α : ℝ, α < 1 / q ∧
        (∀ M : ℕ, ∃ K ≥ M, approxSignRank K ≤ D * (K : ℝ) ^ (1 + α))) :
    Filter.Tendsto (fun m : ℕ => (sigma2 m - 2 * (m : ℝ)) / Real.logb 2 (m : ℝ))
      Filter.atTop Filter.atTop := by
  rw [Filter.tendsto_atTop_atTop]
  intro D₀
  by_contra h_not_ev
  push Not at h_not_ev
  have h_unbdd : ∀ N : ℕ,
      ∃ k ≥ max 73984 N, sigma2 k - 2 * (k : ℝ) ≤ D₀ * Real.logb 2 (k : ℝ) := by
    intro N
    obtain ⟨k, hk_ge, hk_lt⟩ := h_not_ev (max 73984 N)
    have hk_ge2 : (2 : ℝ) ≤ (k : ℝ) := by
      have : 73984 ≤ k := le_trans (le_max_left _ _) hk_ge
      exact_mod_cast (show 2 ≤ k by omega)
    have hlog_pos : 0 < Real.logb 2 (k : ℝ) := by
      have h1 : (1 : ℝ) < (k : ℝ) := by linarith
      exact Real.logb_pos (by norm_num) h1
    refine ⟨k, hk_ge, ?_⟩
    exact le_of_lt ((div_lt_iff₀ hlog_pos).mp hk_lt)
  obtain ⟨D, hD_pos, α, hα_lt, h_ext_seq⟩ := h_extract D₀ h_unbdd
  -- Find an explicit K₀ large enough to enter the monotone region and beat D / c₀
  set γ : ℝ := 1 - q * α
  have hγ_pos : 0 < γ := by
    have := mul_lt_mul_of_pos_left hα_lt hq
    field_simp at this
    linarith
  -- Construct u₀ > max(1, q*β/γ) such that (γ/q)*u₀ - β*ln(u₀) > ln(D/c₀)
  -- Using ln(u) <= u / (2 * A) + ln(2 * A) for any A > 0
  set A : ℝ := max 1 (2 * q * β / γ)
  have hA_pos : 0 < A := lt_of_lt_of_le zero_lt_one (le_max_left _ _)
  set u₀ : ℝ := max (q * β / γ + 1)
    ((2 * q / γ) * (max 0 (Real.log (D / c₀)) + β * Real.log (2 * A) + 1))
  have hu₀_mono : q * β / γ < u₀ := by
    have : q * β / γ < q * β / γ + 1 := by linarith
    exact lt_of_lt_of_le this (le_max_left _ _)
  have hu₀_pos : 0 < u₀ := lt_of_le_of_lt (by positivity) hu₀_mono
  set K₀ : ℝ := Real.exp u₀
  have hK₀_gt1 : 1 < K₀ := Real.one_lt_exp_iff.mpr hu₀_pos
  have hK₀_log : Real.log K₀ = u₀ := Real.log_exp u₀
  have hK₀_beat : D < c₀ * b6MonotoneRatio q β α K₀ := by
    have hK₀_pos : 0 < K₀ := by linarith
    have h_log_u₀ : β * Real.log u₀ ≤ (γ / (2 * q)) * u₀ + β * Real.log (2 * A) := by
      have h_le := Real.log_le_sub_one_of_pos (div_pos hu₀_pos (show 0 < 2 * A by positivity))
      have h_split : Real.log u₀ = Real.log (u₀ / (2 * A)) + Real.log (2 * A) := by
        rw [← Real.log_mul (ne_of_gt (div_pos hu₀_pos (by positivity))) (by positivity)]
        congr 1
        field_simp
      have h_coef : β / (2 * A) ≤ γ / (2 * q) := by
        have hA_ge : 2 * q * β / γ ≤ A := le_max_right _ _
        rw [div_le_div_iff₀ (by positivity) (by positivity)]
        have := (div_le_iff₀ hγ_pos).mp hA_ge
        nlinarith
      have h_mul : β * (u₀ / (2 * A)) ≤ (γ / (2 * q)) * u₀ := by
        calc β * (u₀ / (2 * A)) = (β / (2 * A)) * u₀ := by ring
          _ ≤ (γ / (2 * q)) * u₀ := mul_le_mul_of_nonneg_right h_coef (le_of_lt hu₀_pos)
      nlinarith
    have hu₀_ge2 :
        (2 * q / γ) * (max 0 (Real.log (D / c₀)) + β * Real.log (2 * A) + 1) ≤ u₀ :=
      le_max_right _ _
    have h_half_u :
        max 0 (Real.log (D / c₀)) + β * Real.log (2 * A) + 1 ≤ (γ / (2 * q)) * u₀ := by
      have h1 := mul_le_mul_of_nonneg_left hu₀_ge2 (le_of_lt (show 0 < γ / (2 * q) by positivity))
      have h2 : (γ / (2 * q)) * ((2 * q / γ) *
          (max 0 (Real.log (D / c₀)) + β * Real.log (2 * A) + 1)) =
          max 0 (Real.log (D / c₀)) + β * Real.log (2 * A) + 1 := by
        field_simp
      linarith
    have h_log_gt : Real.log (D / c₀) < Real.log (b6MonotoneRatio q β α K₀) := by
      unfold b6MonotoneRatio
      rw [Real.log_div (ne_of_gt (Real.rpow_pos_of_pos hK₀_pos _))
            (ne_of_gt (Real.rpow_pos_of_pos (by rwa [hK₀_log]) _)),
          Real.log_rpow hK₀_pos, Real.log_rpow (by rwa [hK₀_log]), hK₀_log]
      have h_exp : 1 / q - α = γ / q := by dsimp [γ]; field_simp
      rw [h_exp]
      have h_max : Real.log (D / c₀) ≤ max 0 (Real.log (D / c₀)) := le_max_right _ _
      have h_split_u : γ / q * u₀ = γ / (2 * q) * u₀ + γ / (2 * q) * u₀ := by ring
      linarith
    have h_phi_pos : 0 < b6MonotoneRatio q β α K₀ :=
      div_pos (Real.rpow_pos_of_pos hK₀_pos _) (Real.rpow_pos_of_pos (by rwa [hK₀_log]) _)
    have h_div_lt := (Real.log_lt_log_iff (div_pos hD_pos hc₀) h_phi_pos).mp h_log_gt
    exact (div_lt_iff₀ hc₀).mp h_div_lt |>.trans_eq (mul_comm _ _)
  obtain ⟨K, hK_ge, hK_ub⟩ := h_ext_seq (max K_min (Nat.ceil K₀))
  have hK_ge_min : K_min ≤ K := le_trans (le_max_left _ _) hK_ge
  have hK_ge_K₀ : K₀ ≤ (K : ℝ) :=
    le_trans (Nat.le_ceil K₀) (by exact_mod_cast le_trans (le_max_right _ _) hK_ge)
  have h_lb := h_signRank_lb K hK_ge_min
  have h_sep := b6_monotone_threshold_transfer hq hβ hc₀ hα_lt hK₀_gt1
    (by rwa [hK₀_log]) hK₀_beat hK_ge_K₀
  linarith

/-! ## Section 4: Low-Rank Escape, Sharp `(s+1)/(s+2)` Cutoffs, and `d_{Z_0}^2 > x / 133` -/

/-- Additive rank-`s` escape stability `|U(X_0 + sum_{j < s} R_j) / N - U(X_0) / N| <= s`
derived directly from unit-square folding subadditivity (`W20-05` Theorem 2.1 item 1). -/
theorem low_rank_escape_abs_sub_le
    {α : Type*} [AddCommGroup α]
    (U : α → ℝ) (N : ℝ) (hN : 0 < N)
    (h_subadd : ∀ A B : α, U (A + B) ≤ U A + U B)
    (h_neg : ∀ A : α, U (-A) = U A)
    {s : ℕ} (X₀ : α) (R : Fin s → α) (hR : ∀ j, U (R j) ≤ N) :
    |U (X₀ + ∑ j : Fin s, R j) / N - U X₀ / N| ≤ (s : ℝ) := by
  have h_sum_ub : ∀ (k : ℕ) (A : α) (f : Fin k → α), (∀ j, U (f j) ≤ N) →
      U (A + ∑ j : Fin k, f j) ≤ U A + (k : ℝ) * N := by
    intro k
    induction k with
    | zero =>
      intro A f _
      simp
    | succ k ih =>
      intro A f hf
      rw [Fin.sum_univ_castSucc, ← add_assoc]
      calc U ((A + ∑ j : Fin k, f j.castSucc) + f (Fin.last k))
          ≤ U (A + ∑ j : Fin k, f j.castSucc) + U (f (Fin.last k)) := h_subadd _ _
        _ ≤ (U A + (k : ℝ) * N) + N :=
            add_le_add (ih A (fun j => f j.castSucc) (fun j => hf j.castSucc)) (hf (Fin.last k))
        _ = U A + ((k + 1 : ℕ) : ℝ) * N := by push_cast; ring
  have h_fwd : U (X₀ + ∑ j : Fin s, R j) ≤ U X₀ + (s : ℝ) * N := h_sum_ub s X₀ R hR
  have h_rev : U X₀ ≤ U (X₀ + ∑ j : Fin s, R j) + (s : ℝ) * N := by
    have h_split : X₀ = (X₀ + ∑ j : Fin s, R j) + ∑ j : Fin s, (-R j) := by
      simp [Finset.sum_neg_distrib]
    conv_lhs => rw [h_split]
    exact h_sum_ub s (X₀ + ∑ j : Fin s, R j) (fun j => -R j) (fun j => by rw [h_neg]; exact hR j)
  have h_fwd_div : U (X₀ + ∑ j : Fin s, R j) / N ≤ U X₀ / N + (s : ℝ) := by
    have h1 := div_le_div_of_nonneg_right h_fwd (le_of_lt hN)
    rw [add_div, mul_div_cancel_right₀ _ (ne_of_gt hN)] at h1
    exact h1
  have h_rev_div : U X₀ / N ≤ U (X₀ + ∑ j : Fin s, R j) / N + (s : ℝ) := by
    have h1 := div_le_div_of_nonneg_right h_rev (le_of_lt hN)
    rw [add_div, mul_div_cancel_right₀ _ (ne_of_gt hN)] at h1
    exact h1
  rw [abs_le]
  exact ⟨by linarith, by linarith⟩

/-- The explicit low-rank escape drift quantity `eta_m(s)` from `W20-05` equation `(4)`. -/
noncomputable def etaLowRank (m s : ℝ) : ℝ :=
  s * (2 : ℝ) ^ (51 / 2 : ℝ) * (Real.logb 2 m) ^ ((5 + 2 * lambdaSeven) / 2) *
    m ^ (-lambdaSeven / 2)

/-- Price drift upper bound `g' - g_0 <= 2 log_2(1 + eta_m(s))` from `|2^(g'/2) - 2^(g_0/2)| <= s`
and the `W19-03` `-51` unrestricted lower bound (`W20-05` Theorem 2.1 item 3). -/
theorem low_rank_escape_price_drift_le {m s g₀ g' : ℝ}
    (hm : 4 ≤ m) (hs : 0 ≤ s)
    (h_fold : (2 : ℝ) ^ (g' / 2) ≤ (2 : ℝ) ^ (g₀ / 2) + s)
    (h_lb : lambdaSeven * Real.logb 2 m - (5 + 2 * lambdaSeven) * Real.logb 2 (Real.logb 2 m) -
      51 ≤ g₀) :
    g' - g₀ ≤ 2 * Real.logb 2 (1 + etaLowRank m s) := by
  have hm_pos : 0 < m := by linarith
  have hL_ge2 : (2 : ℝ) ≤ Real.logb 2 m := by
    have h4 : (2 : ℝ) ^ (2 : ℕ) ≤ m := by linarith
    have hlog := Real.logb_le_logb_of_le (b := 2) (by norm_num) (by positivity) h4
    rw [Real.logb_pow, Real.logb_self_eq_one (by norm_num)] at hlog
    norm_num at hlog
    exact hlog
  have hL_pos : 0 < Real.logb 2 m := by linarith
  have h_base_pos : 0 < (2 : ℝ) ^ (g₀ / 2) := Real.rpow_pos_of_pos (by norm_num) _
  have h_ratio_le : (2 : ℝ) ^ ((g' - g₀) / 2) ≤ 1 + s * (2 : ℝ) ^ (-g₀ / 2) := by
    have h_div := div_le_div_of_nonneg_right h_fold (le_of_lt h_base_pos)
    rw [add_div, div_self (ne_of_gt h_base_pos)] at h_div
    have h_lhs : (2 : ℝ) ^ (g' / 2) / (2 : ℝ) ^ (g₀ / 2) = (2 : ℝ) ^ ((g' - g₀) / 2) := by
      rw [← Real.rpow_sub (by norm_num)]
      congr 1; ring
    have h_rhs : s / (2 : ℝ) ^ (g₀ / 2) = s * (2 : ℝ) ^ (-g₀ / 2) := by
      rw [div_eq_mul_inv, ← Real.rpow_neg (by norm_num)]
      congr 2; ring
    linarith
  have h_inv_le : (2 : ℝ) ^ (-g₀ / 2) ≤
      (2 : ℝ) ^ (51 / 2 : ℝ) * (Real.logb 2 m) ^ ((5 + 2 * lambdaSeven) / 2) *
        m ^ (-lambdaSeven / 2) := by
    have h_exp_le : -g₀ / 2 ≤
        51 / 2 + ((5 + 2 * lambdaSeven) / 2) * Real.logb 2 (Real.logb 2 m) +
          (-lambdaSeven / 2) * Real.logb 2 m := by
      linarith
    have h_rpow_le : (2 : ℝ) ^ (-g₀ / 2) ≤
        (2 : ℝ) ^ (51 / 2 + ((5 + 2 * lambdaSeven) / 2) * Real.logb 2 (Real.logb 2 m) +
          (-lambdaSeven / 2) * Real.logb 2 m) :=
      Real.rpow_le_rpow_of_exponent_le (by norm_num) h_exp_le
    rw [Real.rpow_add (by norm_num), Real.rpow_add (by norm_num),
      mul_comm ((5 + 2 * lambdaSeven) / 2), Real.rpow_mul (by norm_num),
      Real.rpow_logb (by norm_num) (by norm_num) hL_pos,
      mul_comm (-lambdaSeven / 2), Real.rpow_mul (by norm_num),
      Real.rpow_logb (by norm_num) (by norm_num) hm_pos] at h_rpow_le
    exact h_rpow_le
  have h_step : (2 : ℝ) ^ ((g' - g₀) / 2) ≤ 1 + etaLowRank m s := by
    unfold etaLowRank
    have := mul_le_mul_of_nonneg_left h_inv_le hs
    linarith
  have h_log := Real.logb_le_logb_of_le (b := 2) (by norm_num)
    (Real.rpow_pos_of_pos (by norm_num) _) h_step
  rw [Real.logb_rpow (by norm_num) (by norm_num)] at h_log
  linarith

/-- Two-sided price drift bound `|g' - g_0| <= 2 log_2(1 + eta_m(s))` when both `X_0` and `X'`
are strict signings obeying the `W19-03` lower bound (`W20-05` equation `(6)`). -/
theorem low_rank_escape_abs_price_drift {m s g₀ g' : ℝ}
    (hm : 4 ≤ m) (hs : 0 ≤ s)
    (h_abs : |(2 : ℝ) ^ (g' / 2) - (2 : ℝ) ^ (g₀ / 2)| ≤ s)
    (h_lb₀ : lambdaSeven * Real.logb 2 m - (5 + 2 * lambdaSeven) * Real.logb 2 (Real.logb 2 m) -
      51 ≤ g₀)
    (h_lb' : lambdaSeven * Real.logb 2 m - (5 + 2 * lambdaSeven) * Real.logb 2 (Real.logb 2 m) -
      51 ≤ g') :
    |g' - g₀| ≤ 2 * Real.logb 2 (1 + etaLowRank m s) := by
  have h1 : (2 : ℝ) ^ (g' / 2) ≤ (2 : ℝ) ^ (g₀ / 2) + s := by linarith [(abs_le.mp h_abs).2]
  have h2 : (2 : ℝ) ^ (g₀ / 2) ≤ (2 : ℝ) ^ (g' / 2) + s := by linarith [(abs_le.mp h_abs).1]
  have hu1 := low_rank_escape_price_drift_le hm hs h1 h_lb₀
  have hu2 := low_rank_escape_price_drift_le hm hs h2 h_lb'
  rw [abs_le]
  exact ⟨by linarith, hu1⟩

/-- Effective decay certification (`W20-05` Theorem 2.1 item 4, equation `(8)`):
for every `m >= 2^8192` and `0 <= s <= m^(3/10)` (in particular `s = floor(m^(3/10))`),
`eta_m(s) < 2^(-28)` and `2 log_2(1 + eta_m(s)) < 2^(-26)`. -/
theorem low_rank_escape_drift_lt_two_pow_neg_26 {m s : ℝ}
    (hm : (2 : ℝ) ^ (8192 : ℕ) ≤ m)
    (hs_nn : 0 ≤ s) (hs_le : s ≤ m ^ (3 / 10 : ℝ)) :
    etaLowRank m s < (2 : ℝ) ^ (-28 : ℝ) ∧
      2 * Real.logb 2 (1 + etaLowRank m s) < (2 : ℝ) ^ (-26 : ℝ) := by
  have hm_pos : 0 < m := lt_of_lt_of_le (by positivity) hm
  set L : ℝ := Real.logb 2 m
  have hL_ge : (8192 : ℝ) ≤ L := by
    have hlog := Real.logb_le_logb_of_le (b := 2) (by norm_num) (by positivity) hm
    rw [Real.logb_pow, Real.logb_self_eq_one (by norm_num)] at hlog
    norm_num at hlog
    exact hlog
  have hL_pos : 0 < L := by linarith
  have h_delta : (1 / 86 : ℝ) < lambdaSeven / 2 - 3 / 10 := by
    have := lambdaSeven_gt_062348980
    unfold lambdaSeven
    linarith
  have h_expL : (5 + 2 * lambdaSeven) / 2 < 25 / 8 := by
    linarith [lambdaSeven_lt_five_eighths]
  have h_eta_lt : etaLowRank m s < (2 : ℝ) ^ (-28 : ℝ) := by
    by_cases hs0 : s = 0
    · simp only [etaLowRank, hs0, zero_mul]
      exact Real.rpow_pos_of_pos (by norm_num) _
    · have hs_pos : 0 < s := lt_of_le_of_ne hs_nn (Ne.symm hs0)
      have h_eta_pos : 0 < etaLowRank m s := by
        unfold etaLowRank
        positivity
      have h_log_eta : Real.logb 2 (etaLowRank m s) < -28 := by
        have h_logs : Real.logb 2 s ≤ (3 / 10 : ℝ) * L := by
          have := Real.logb_le_logb_of_le (b := 2) (by norm_num) hs_pos hs_le
          rwa [Real.logb_rpow_eq_mul_logb_of_pos hm_pos] at this
        have h_eq :
            Real.logb 2 (etaLowRank m s) =
              Real.logb 2 s + 51 / 2 + ((5 + 2 * lambdaSeven) / 2) * Real.logb 2 L +
                (-lambdaSeven / 2) * L := by
          unfold etaLowRank
          rw [Real.logb_mul (by positivity) (by positivity),
            Real.logb_mul (by positivity) (by positivity),
            Real.logb_mul (ne_of_gt hs_pos) (by positivity),
            Real.logb_rpow (by norm_num) (by norm_num),
            Real.logb_rpow_eq_mul_logb_of_pos hL_pos,
            Real.logb_rpow_eq_mul_logb_of_pos hm_pos]
        have h_logL_pos : 0 < Real.logb 2 L := Real.logb_pos (by norm_num) (by linarith)
        have h_ub_E :
            Real.logb 2 (etaLowRank m s) < 26 + (25 / 8 : ℝ) * Real.logb 2 L - L / 86 := by
          have h1 : ((5 + 2 * lambdaSeven) / 2) * Real.logb 2 L < (25 / 8 : ℝ) * Real.logb 2 L :=
            mul_lt_mul_of_pos_right h_expL h_logL_pos
          have h2 : (3 / 10 - lambdaSeven / 2) * L < -(L / 86) := by nlinarith
          linarith
        -- Show E(L) <= E(8192) = -9849 / 344 < -28 using Real.log_le_sub_one_of_pos
        have h_E_decr :
            26 + (25 / 8 : ℝ) * Real.logb 2 L - L / 86 ≤
              26 + (25 / 8 : ℝ) * Real.logb 2 8192 - 8192 / 86 := by
          have h_diff_log :
              Real.logb 2 L - Real.logb 2 8192 ≤ (3 / 2 : ℝ) * ((L - 8192) / 8192) := by
            have h_div_pos : 0 < L / 8192 := by positivity
            have h_ln := Real.log_le_sub_one_of_pos h_div_pos
            have h_ln2 := two_div_three_lt_log_two
            have h_sub : Real.logb 2 L - Real.logb 2 8192 = Real.log (L / 8192) / Real.log 2 := by
              simp only [Real.logb]
              rw [← sub_div, ← Real.log_div (ne_of_gt hL_pos) (by norm_num)]
            rw [h_sub]
            have h_ln_nn : 0 ≤ Real.log (L / 8192) :=
              Real.log_nonneg (by rw [one_le_div (by norm_num)]; exact hL_ge)
            have h_step1 : Real.log (L / 8192) / Real.log 2 ≤ Real.log (L / 8192) / (2 / 3) :=
              div_le_div_of_nonneg_left h_ln_nn (by norm_num) (le_of_lt h_ln2)
            have h_step2 : Real.log (L / 8192) / (2 / 3) ≤ (L / 8192 - 1) / (2 / 3) :=
              div_le_div_of_nonneg_right h_ln (by norm_num)
            have h_alg : (L / 8192 - 1) / (2 / 3 : ℝ) = (3 / 2 : ℝ) * ((L - 8192) / 8192) := by
              ring
            linarith
          nlinarith
        have h_log8192 : Real.logb 2 (8192 : ℝ) = 13 := by
          rw [show (8192 : ℝ) = (2 : ℝ) ^ (13 : ℕ) by norm_num,
            Real.logb_pow, Real.logb_self_eq_one (by norm_num)]
          norm_num
        rw [h_log8192] at h_E_decr
        linarith
      have h_pow_log : Real.logb 2 ((2 : ℝ) ^ (-28 : ℝ)) = -28 :=
        Real.logb_rpow (by norm_num) (by norm_num)
      rw [← h_pow_log] at h_log_eta
      exact (Real.logb_lt_logb_iff (by norm_num) h_eta_pos
        (Real.rpow_pos_of_pos (by norm_num) _)).mp h_log_eta
  refine ⟨h_eta_lt, ?_⟩
  have h_eta_nn : 0 ≤ etaLowRank m s := by
    unfold etaLowRank
    positivity
  have h_ln1 : Real.log (1 + etaLowRank m s) ≤ etaLowRank m s := by
    have := Real.log_le_sub_one_of_pos (show 0 < 1 + etaLowRank m s by linarith)
    linarith
  have h_ln2 : (2 / 3 : ℝ) < Real.log 2 := two_div_three_lt_log_two
  have h_logb_le : 2 * Real.logb 2 (1 + etaLowRank m s) ≤ 3 * etaLowRank m s := by
    simp only [Real.logb]
    have h_nn : 0 ≤ Real.log (1 + etaLowRank m s) := Real.log_nonneg (by linarith)
    have h1 : Real.log (1 + etaLowRank m s) / Real.log 2 ≤
        Real.log (1 + etaLowRank m s) / (2 / 3) :=
      div_le_div_of_nonneg_left h_nn (by norm_num) (le_of_lt h_ln2)
    have h2 : Real.log (1 + etaLowRank m s) / (2 / 3) ≤ etaLowRank m s / (2 / 3) :=
      div_le_div_of_nonneg_right h_ln1 (by norm_num)
    linarith
  have h_three_lt : (3 : ℝ) * (2 : ℝ) ^ (-28 : ℝ) < (2 : ℝ) ^ (-26 : ℝ) := by
    have h_eq : (2 : ℝ) ^ (-26 : ℝ) = 4 * (2 : ℝ) ^ (-28 : ℝ) := by
      rw [show (-26 : ℝ) = 2 + (-28 : ℝ) by norm_num, Real.rpow_add (by norm_num)]
      norm_num
    have h_pos : 0 < (2 : ℝ) ^ (-28 : ℝ) := Real.rpow_pos_of_pos (by norm_num) _
    linarith
  linarith

/-- Rank-factorization determinant vanishing: any `d x d` product `A * B` factoring through
`s < d` coordinates has zero determinant. -/
theorem det_mul_eq_zero_of_lt {d s : ℕ} (hs : s < d)
    (A : Matrix (Fin d) (Fin s) ℝ) (B : Matrix (Fin s) (Fin d) ℝ) :
    (A * B).det = 0 := by
  rw [← Matrix.exists_mulVec_eq_zero_iff]
  have h_not_inj : ¬ Function.Injective B.mulVecLin := by
    intro hinj
    have h_le := LinearMap.finrank_le_finrank_of_injective hinj
    rw [Module.finrank_fintype_fun_eq_card, Module.finrank_fintype_fun_eq_card,
      Fintype.card_fin, Fintype.card_fin] at h_le
    omega
  have h_ker_ne : LinearMap.ker B.mulVecLin ≠ ⊥ := by
    rwa [ne_eq, LinearMap.ker_eq_bot]
  obtain ⟨v, hv_ker, hv_ne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot h_ker_ne
  refine ⟨v, hv_ne, ?_⟩
  rw [← Matrix.mulVec_mulVec]
  have hBv : B *ᵥ v = 0 := hv_ker
  rw [hBv, Matrix.mulVec_zero]

/-- Sharp translated `(s + 1) x (s + 1)` minor cutoff (`W20-05` Theorem 3.3 item 1):
every `(s + 1) x (s + 1)` minor of `X' - X_0 = t U V^T` vanishes identically on every
rank-at-most-`s` update. -/
theorem translated_minor_vanishes_on_rank_le_s {N s : ℕ}
    (X₀ : Matrix (Fin N) (Fin N) ℝ)
    (U V : Matrix (Fin N) (Fin s) ℝ) (t : ℝ)
    (I J : Fin (s + 1) → Fin N) :
    (((X₀ + t • (U * Vᵀ)) - X₀).submatrix I J).det = 0 := by
  have h_eq :
      ((X₀ + t • (U * Vᵀ)) - X₀).submatrix I J =
        (t • U.submatrix I id) * (V.submatrix J id)ᵀ := by
    ext a b
    simp [Matrix.submatrix_apply, Matrix.mul_apply, Finset.mul_sum, mul_assoc]
  rw [h_eq]
  exact det_mul_eq_zero_of_lt (Nat.lt_succ_self s) _ _

/-- Sharpness of the translated `(s + 1)` cutoff: at rank `s + 1`, the `(s + 1) x (s + 1)`
minor escapes with determinant `1 != 0` for any injective index selections `I, J`. -/
theorem translated_minor_escapes_at_rank_s_add_one {N s : ℕ}
    (I J : Fin (s + 1) → Fin N)
    (hI : Function.Injective I) (hJ : Function.Injective J) :
    ∃ U V : Matrix (Fin N) (Fin (s + 1)) ℝ,
      ((U * Vᵀ).submatrix I J).det = 1 := by
  let U : Matrix (Fin N) (Fin (s + 1)) ℝ := Matrix.of fun x r => if x = I r then 1 else 0
  let V : Matrix (Fin N) (Fin (s + 1)) ℝ := Matrix.of fun y r => if y = J r then 1 else 0
  refine ⟨U, V, ?_⟩
  have h_one : (U * Vᵀ).submatrix I J = 1 := by
    ext a b
    simp only [Matrix.submatrix_apply, Matrix.mul_apply, Matrix.transpose_apply,
      U, V, Matrix.of_apply, Matrix.one_apply]
    rw [Finset.sum_eq_single a]
    · simp [hJ.eq_iff, eq_comm]
    · intro r _ hra
      have hIa : I a ≠ I r := fun h => hra (hI h).symm
      simp [hIa]
    · intro h
      exact absurd (Finset.mem_univ a) h
  rw [h_one, Matrix.det_one]

/-- Sharp untranslated `(s + 2) x (s + 2)` minor cutoff (`W20-05` Theorem 3.3 item 2):
whenever `X_0` restricts to the all-ones block on `I x J` (such as `H_m[V, V^perp]`),
every `(s + 2) x (s + 2)` minor of `X_0 + t U V^T` vanishes identically for all rank-`<= s`
updates. -/
theorem untranslated_all_ones_minor_vanishes_on_rank_le_s {N s : ℕ}
    (X₀ : Matrix (Fin N) (Fin N) ℝ)
    (U V : Matrix (Fin N) (Fin s) ℝ) (t : ℝ)
    (I J : Fin (s + 2) → Fin N)
    (h_ones : X₀.submatrix I J = Matrix.of (fun _ _ => (1 : ℝ))) :
    ((X₀ + t • (U * Vᵀ)).submatrix I J).det = 0 := by
  let A : Matrix (Fin (s + 2)) (Fin (s + 1)) ℝ :=
    Matrix.of fun a r => Fin.cases 1 (fun r' => t * U (I a) r') r
  let B : Matrix (Fin (s + 1)) (Fin (s + 2)) ℝ :=
    Matrix.of fun r b => Fin.cases 1 (fun r' => V (J b) r') r
  have h_eq : (X₀ + t • (U * Vᵀ)).submatrix I J = A * B := by
    ext a b
    have hX : X₀ (I a) (J b) = 1 := congr_fun (congr_fun h_ones a) b
    simp only [Matrix.submatrix_apply, Matrix.add_apply, Matrix.smul_apply, smul_eq_mul,
      Matrix.mul_apply, Matrix.transpose_apply, hX, A, B, Matrix.of_apply,
      Fin.sum_univ_succ, Fin.cases_zero, Fin.cases_succ, mul_one, Finset.mul_sum, mul_assoc]
  rw [h_eq]
  exact det_mul_eq_zero_of_lt (Nat.lt_succ_self (s + 1)) A B

/-- Sharpness of the untranslated `(s + 2)` cutoff: at rank `s + 1`, the `(s + 2) x (s + 2)`
all-ones submatrix escapes with determinant `1 != 0`. -/
theorem untranslated_all_ones_minor_escapes_at_rank_s_add_one {N s : ℕ}
    (X₀ : Matrix (Fin N) (Fin N) ℝ)
    (I J : Fin (s + 2) → Fin N)
    (hI : Function.Injective I) (hJ : Function.Injective J)
    (h_ones : X₀.submatrix I J = Matrix.of (fun _ _ => (1 : ℝ))) :
    ∃ U V : Matrix (Fin N) (Fin (s + 1)) ℝ,
      ((X₀ + U * Vᵀ).submatrix I J).det = 1 := by
  let U : Matrix (Fin N) (Fin (s + 1)) ℝ := Matrix.of fun x r => if x = I r.succ then 1 else 0
  let V : Matrix (Fin N) (Fin (s + 1)) ℝ := Matrix.of fun y r => if y = J r.succ then 1 else 0
  refine ⟨U, V, ?_⟩
  let M : Matrix (Fin (s + 2)) (Fin (s + 2)) ℝ := (X₀ + U * Vᵀ).submatrix I J
  let L : Matrix (Fin (s + 2)) (Fin (s + 2)) ℝ :=
    Matrix.of fun a b => (if a = b then 1 else 0) - (if a ≠ 0 ∧ b = 0 then 1 else 0)
  have hM_entry : ∀ a b : Fin (s + 2),
      M a b = 1 + if a = b ∧ a ≠ 0 then 1 else 0 := by
    intro a b
    have hX : X₀ (I a) (J b) = 1 := congr_fun (congr_fun h_ones a) b
    simp only [M, Matrix.submatrix_apply, Matrix.add_apply, Matrix.mul_apply,
      Matrix.transpose_apply, hX, U, V, Matrix.of_apply]
    congr 1
    refine Fin.cases ?_ ?_ a
    · simp only [ne_eq, not_true_eq_false, and_false, ↓reduceIte]
      apply Finset.sum_eq_zero
      intro r _
      have hne : I 0 ≠ I r.succ := fun h => Fin.succ_ne_zero r (hI h).symm
      simp [hne]
    · intro a'
      rw [Finset.sum_eq_single a']
      · by_cases hab : a'.succ = b
        · subst hab
          simp [Fin.succ_ne_zero]
        · have hne : J b ≠ J a'.succ := fun h => hab (hJ h).symm
          simp [hab, hne]
      · intro r _ hra
        have hne : I a'.succ ≠ I r.succ := fun h => hra (Fin.succ_injective _ (hI h)).symm
        simp [hne]
      · intro h
        exact absurd (Finset.mem_univ a') h
  have hL_lower : L.BlockTriangular OrderDual.toDual := by
    intro a b hab
    have hlt : a < b := hab
    have hne : a ≠ b := ne_of_lt hlt
    have hb0 : b ≠ 0 := by
      intro h0
      subst h0
      exact not_lt_of_ge (Fin.zero_le a) hlt
    simp [L, hne, hb0]
  have hL_det : L.det = 1 := by
    rw [Matrix.det_of_isLowerTriangular L hL_lower]
    apply Finset.prod_eq_one
    intro a _
    by_cases ha : a = 0
    · simp [L, ha]
    · simp [L, ha]
  have hLM_entry : ∀ a b : Fin (s + 2),
      (L * M) a b = if a = 0 then 1 else if a = b then 1 else 0 := by
    intro a b
    simp only [Matrix.mul_apply, L, Matrix.of_apply, sub_mul, Finset.sum_sub_distrib]
    have h1 : (∑ c : Fin (s + 2), (if a = c then (1 : ℝ) else 0) * M c b) = M a b := by
      rw [Finset.sum_eq_single a]
      · simp
      · intro c _ hca; simp [Ne.symm hca]
      · intro h; exact absurd (Finset.mem_univ a) h
    have h2 : (∑ c : Fin (s + 2), (if a ≠ 0 ∧ c = 0 then (1 : ℝ) else 0) * M c b) =
        if a ≠ 0 then M 0 b else 0 := by
      rw [Finset.sum_eq_single 0]
      · by_cases ha : a = 0 <;> simp [ha]
      · intro c _ hc0; simp [hc0]
      · intro h; exact absurd (Finset.mem_univ 0) h
    rw [h1, h2, hM_entry a b, hM_entry 0 b]
    by_cases ha : a = 0
    · simp [ha]
    · by_cases hab : a = b <;> simp [ha, hab]
  have hLM_upper : (L * M).BlockTriangular id := by
    intro a b hab
    have hgt : b < a := hab
    have ha0 : a ≠ 0 := by
      intro h0
      subst h0
      exact not_lt_of_ge (Fin.zero_le b) hgt
    have hab' : a ≠ b := ne_of_gt hgt
    rw [hLM_entry]
    simp [ha0, hab']
  have hLM_det : (L * M).det = 1 := by
    rw [Matrix.det_of_isUpperTriangular hLM_upper]
    apply Finset.prod_eq_one
    intro a _
    rw [hLM_entry]
    by_cases ha : a = 0 <;> simp [ha]
  have h_mul_det : L.det * M.det = (L * M).det := (Matrix.det_mul L M).symm
  rw [hL_det, hLM_det, one_mul] at h_mul_det
  exact h_mul_det

/-- Exact discrete column-gauge split at `y_0 = 35 / 64` (`W20-05` Theorem 4.1 item 2):
for `B = 128 * q` (`q >= 1`) and any `c' : Fin B -> R`, either some value `c_*` occurs on at
least `70 * q = (35 / 64) B` columns, or there exists a threshold `theta` with strictly more than
`29 * q = (29 / 128) B` columns on each strict side `c' v < theta` and `theta < c' v`. -/
theorem column_gauge_split_35_64 {q : ℕ} (hq : 1 ≤ q) (c' : Fin (128 * q) → ℝ) :
    (∃ c_star : ℝ, 70 * q ≤ (Finset.univ.filter (fun v => c' v = c_star)).card) ∨
    (∃ θ : ℝ,
      29 * q < (Finset.univ.filter (fun v => c' v < θ)).card ∧
      29 * q < (Finset.univ.filter (fun v => θ < c' v)).card) := by
  by_cases h_heavy : ∃ c_star : ℝ, 70 * q ≤ (Finset.univ.filter (fun v => c' v = c_star)).card
  · exact Or.inl h_heavy
  · right
    push Not at h_heavy
    let σ : Equiv.Perm (Fin (128 * q)) := Tuple.sort c'
    have h_mono : Monotone (c' ∘ σ) := Tuple.monotone_sort c'
    let i₁ : Fin (128 * q) := ⟨29 * q, by omega⟩
    let i₂ : Fin (128 * q) := ⟨99 * q - 1, by omega⟩
    have hi₁_le_i₂ : i₁ ≤ i₂ := by
      show 29 * q ≤ 99 * q - 1
      omega
    have h_lt : c' (σ i₁) < c' (σ i₂) := by
      have h_le : c' (σ i₁) ≤ c' (σ i₂) := h_mono hi₁_le_i₂
      rcases lt_or_eq_of_le h_le with hlt | heq
      · exact hlt
      · exfalso
        have h_sub : (Finset.Icc i₁ i₂).image σ ⊆
            Finset.univ.filter (fun v => c' v = c' (σ i₁)) := by
          intro v hv
          rcases Finset.mem_image.mp hv with ⟨k, hk, rfl⟩
          rw [Finset.mem_Icc] at hk
          rw [Finset.mem_filter]
          refine ⟨Finset.mem_univ _, ?_⟩
          have h1 : c' (σ i₁) ≤ c' (σ k) := h_mono hk.1
          have h2 : c' (σ k) ≤ c' (σ i₂) := h_mono hk.2
          linarith
        have h_card_icc : (Finset.Icc i₁ i₂).card = 70 * q := by
          rw [Fin.card_Icc]
          show 99 * q - 1 + 1 - 29 * q = 70 * q
          omega
        have h_card_img : ((Finset.Icc i₁ i₂).image σ).card = 70 * q := by
          rw [Finset.card_image_of_injective _ σ.injective, h_card_icc]
        have h_le_card : 70 * q ≤ (Finset.univ.filter (fun v => c' v = c' (σ i₁))).card := by
          rw [← h_card_img]
          exact Finset.card_le_card h_sub
        exact not_lt_of_ge h_le_card (h_heavy (c' (σ i₁)))
    refine ⟨(c' (σ i₁) + c' (σ i₂)) / 2, ?_, ?_⟩
    · have h_sub : (Finset.Iic i₁).image σ ⊆
          Finset.univ.filter (fun v => c' v < (c' (σ i₁) + c' (σ i₂)) / 2) := by
        intro v hv
        rcases Finset.mem_image.mp hv with ⟨k, hk, rfl⟩
        rw [Finset.mem_Iic] at hk
        rw [Finset.mem_filter]
        have hk' : c' (σ k) ≤ c' (σ i₁) := h_mono hk
        exact ⟨Finset.mem_univ _, by linarith⟩
      have h_card : ((Finset.Iic i₁).image σ).card = 29 * q + 1 := by
        rw [Finset.card_image_of_injective _ σ.injective, Fin.card_Iic]
      have := Finset.card_le_card h_sub
      omega
    · have h_sub : (Finset.Ici i₂).image σ ⊆
          Finset.univ.filter (fun v => (c' (σ i₁) + c' (σ i₂)) / 2 < c' v) := by
        intro v hv
        rcases Finset.mem_image.mp hv with ⟨k, hk, rfl⟩
        rw [Finset.mem_Ici] at hk
        rw [Finset.mem_filter]
        have hk' : c' (σ i₂) ≤ c' (σ k) := h_mono hk
        exact ⟨Finset.mem_univ _, by linarith⟩
      have h_card : ((Finset.Ici i₂).image σ).card = 29 * q + 1 := by
        rw [Finset.card_image_of_injective _ σ.injective, Fin.card_Ici]
        show 128 * q - (99 * q - 1) = 29 * q + 1
        omega
      have := Finset.card_le_card h_sub
      omega

/-- Exact rational certificate for Branch 2 of `d_{Z_0}^2 > x / 133` (`W20-05` Theorem 4.1 item 2):
with `p_0 = 2^(-22)` and `chi <= p_0 / 8`, `(29 / 4096 - 2 * chi) / (1 + p_0) > (15 / 16) / 133`. -/
theorem dZ0_sq_branch2_rational_cert {chi : ℝ} (hchi : chi ≤ (2 : ℝ) ^ (-22 : ℤ) / 8) :
    (15 / 16 : ℝ) / 133 < (29 / 4096 - 2 * chi) / (1 + (2 : ℝ) ^ (-22 : ℤ)) := by
  have hp_pos : (0 : ℝ) < 1 + (2 : ℝ) ^ (-22 : ℤ) := by positivity
  rw [lt_div_iff₀ hp_pos]
  have h_exact :
      ((15 / 16 : ℝ) / 133) * (1 + (2 : ℝ) ^ (-22 : ℤ)) <
        29 / 4096 - 2 * ((2 : ℝ) ^ (-22 : ℤ) / 8) := by
    norm_num
  linarith

/-- Full two-branch continuous separation `d_{Z_0}^2 > x / 133` (and hence `> x / 144`)
on `4096 * chi <= x <= 15 / 16` (`W20-05` Theorem 4.1 item 2). -/
theorem dZ0_sq_gt_x_div_133 {q : ℕ} (hq : 1 ≤ q)
    {chi x Z₀ F_D : ℝ} (hchi_nn : 0 ≤ chi) (hchi_le : chi ≤ (2 : ℝ) ^ (-22 : ℤ) / 8)
    (hx_lo : 4096 * chi ≤ x) (hx_hi : x ≤ 15 / 16) (hZ₀ : 0 < Z₀)
    (a c' : Fin (128 * q) → ℝ) (ha : ∀ u, 0 < a u)
    (R_agree : Finset (Fin (128 * q)))
    (hR_agree : ((1 - x) * (128 * q : ℝ)) ≤ (R_agree.card : ℝ))
    (h_branch1 : ∀ c_star : ℝ,
      let V := Finset.univ.filter (fun v => c' v = c_star)
      let y : ℝ := (V.card : ℝ) / (128 * q : ℝ)
      (35 / 64 : ℝ) ≤ y → 2048 * chi ≤ x * y → x * y * Z₀ / 72 < F_D)
    (h_branch2 : ∀ (R_sub C_sub : Finset (Fin (128 * q))),
      (4 * q : ℝ) ≤ (R_sub.card : ℝ) →
      (29 * q : ℝ) < (C_sub.card : ℝ) →
      ((∀ u ∈ R_sub, ∀ v ∈ C_sub, 0 < 1 - a u * c' v) ∨
       (∀ u ∈ R_sub, ∀ v ∈ C_sub, 1 - a u * c' v < 0)) →
      ((29 / 4096 - 2 * chi) / (1 + (2 : ℝ) ^ (-22 : ℤ))) * Z₀ ≤ F_D) :
    x / 133 < F_D / Z₀ ∧ x / 144 < F_D / Z₀ := by
  have hx_nn : 0 ≤ x := by linarith
  have hB_pos : (0 : ℝ) < (128 * q : ℝ) := by positivity
  have h_gt133 : x / 133 < F_D / Z₀ := by
    rcases column_gauge_split_35_64 hq c' with ⟨c_star, hV⟩ | ⟨θ, hC_lt, hC_gt⟩
    · set V := Finset.univ.filter (fun v => c' v = c_star)
      set y : ℝ := (V.card : ℝ) / (128 * q : ℝ)
      have hy_ge : (35 / 64 : ℝ) ≤ y := by
        dsimp [y]
        rw [div_le_div_iff₀ (by norm_num) hB_pos]
        have hV_r : (70 * q : ℝ) ≤ (V.card : ℝ) := by exact_mod_cast hV
        linarith
      have hxy : 2048 * chi ≤ x * y := by
        nlinarith
      have hFD := h_branch1 c_star hy_ge hxy
      have h_div := (div_lt_div_iff_of_pos_right hZ₀).mpr hFD
      have h_simp : x * y * Z₀ / 72 / Z₀ = x * y / 72 := by
        field_simp
      rw [h_simp] at h_div
      by_cases hx0 : x = 0
      · subst hx0
        simpa using h_div
      · have hx_pos : 0 < x := lt_of_le_of_ne hx_nn (Ne.symm hx0)
        calc x / 133 < x * y / 72 := by nlinarith
          _ < F_D / Z₀ := h_div
    · -- Branch 2: partition agreement rows around theta
      let R_hi := R_agree.filter (fun u => θ ≤ (a u)⁻¹)
      let R_lo := R_agree.filter (fun u => (a u)⁻¹ < θ)
      have h_agree_ge : (8 * q : ℝ) ≤ (R_agree.card : ℝ) := by nlinarith
      have h_sum_cards : R_hi.card + R_lo.card = R_agree.card := by
        have h_eq : R_lo = R_agree.filter (fun u => ¬ (θ ≤ (a u)⁻¹)) := by
          ext u; simp [R_lo, not_le]
        rw [h_eq, Finset.card_filter_add_card_filter_not]
      have h_sum_r : (R_hi.card : ℝ) + (R_lo.card : ℝ) = (R_agree.card : ℝ) := by
        exact_mod_cast h_sum_cards
      have h_FD_ge : ((29 / 4096 - 2 * chi) / (1 + (2 : ℝ) ^ (-22 : ℤ))) * Z₀ ≤ F_D := by
        by_cases h_half : (4 * q : ℝ) ≤ (R_hi.card : ℝ)
        · apply h_branch2 R_hi (Finset.univ.filter (fun v => c' v < θ)) h_half
            (by exact_mod_cast hC_lt)
          left
          intro u hu v hv
          rw [Finset.mem_filter] at hu hv
          have hau : 0 < a u := ha u
          have h_mul : a u * c' v < a u * (a u)⁻¹ :=
            mul_lt_mul_of_pos_left (lt_of_lt_of_le hv.2 hu.2) hau
          rw [mul_inv_cancel₀ (ne_of_gt hau)] at h_mul
          linarith
        · have h_lo_ge : (4 * q : ℝ) ≤ (R_lo.card : ℝ) := by linarith
          apply h_branch2 R_lo (Finset.univ.filter (fun v => θ < c' v)) h_lo_ge
            (by exact_mod_cast hC_gt)
          right
          intro u hu v hv
          rw [Finset.mem_filter] at hu hv
          have hau : 0 < a u := ha u
          have h_mul : a u * (a u)⁻¹ < a u * c' v :=
            mul_lt_mul_of_pos_left (lt_trans hu.2 hv.2) hau
          rw [mul_inv_cancel₀ (ne_of_gt hau)] at h_mul
          linarith
      have h_cert := dZ0_sq_branch2_rational_cert hchi_le
      have h_div : (29 / 4096 - 2 * chi) / (1 + (2 : ℝ) ^ (-22 : ℤ)) ≤ F_D / Z₀ := by
        rwa [le_div_iff₀ hZ₀]
      calc x / 133 ≤ (15 / 16 : ℝ) / 133 := by linarith
        _ < (29 / 4096 - 2 * chi) / (1 + (2 : ℝ) ^ (-22 : ℤ)) := h_cert
        _ ≤ F_D / Z₀ := h_div
  exact ⟨h_gt133, by linarith⟩

end WhPlanarPriceAmanoBreak.CosineSevenAndStructural
