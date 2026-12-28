import Mathlib.Analysis.SpecialFunctions.Log.Base
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.IntervalCases

/-!
# Constructive All-Size Upper Bound Breaking Amano's Barrier

This module formalizes the constructive `U = 28` planar spectral price upper bound
breaking Amano's barrier `b_* = (3 + sqrt 3) / 2 ≈ 2.3660254` for the Walsh-Hadamard
four-corner tensor `C_X`, following the certified derivations in `w19_lane07_report.md`
and `w20_lane07_report.md`.

Main unconditionally proved results:
1. Tight rational enclosures for Amano's constant `bStar = (3 + sqrt 3) / 2`,
   `Real.log 2`, `QParam 28 = sqrt 7 + 2 * sqrt 2`, and `xParam 28 = log_2(QParam 28)`,
   derived via a general calculus-based hyperbolic logarithm enclosure lemma.
2. Unconditional slope certificates at `U = 28`, `p0 = 29887021 / 10^9`:
   `betaSlope 28 p0 < 2315141645 / 10^9` and `betaSlope 28 p0 < bStar - 5088 / 100000`,
   strictly breaking Amano's barrier by more than `0.05088`, together with the `W18-06`
   Law 1 check `betaSlope 28 pW18 < 2315141651 / 10^9`.
3. Exact verification of the `4 x 4` integer quaternion recurrence matrix `K28`
   (`K28 * K28^T = 28 I_4`, `K28 + K28^T = 10 I_4`, row `L_1` norm `8`, and the
   intra-block four-spin quartic identity `sum (K28 s)_r^4 = 4384 + 480 s_0 s_1 s_2 s_3`),
   Binet's closed form for the recurrence `uSeq`, and the unconditional all-`m`
   coordinate exponent span bound `expSpan m < (31 / 100) * (QParam 28)^m`.
4. All-size `k >= 1` deterministic block decomposition (`k = k0 m + Delta` with
   `6 <= Delta <= 21` for all `k >= 22`), balanced 4D Lagrange probe count bound,
   exact shift-list length bound, exact slope cancellation, small-`k` base-case
   envelopes (`1 <= k <= 21`), and the full theorem:
   `sigma_2(H_k) <= betaSlope 28 p0 * k + (1 + sqrt 2) * (1 + 3 * c / 2) * log_2 k + 17`
   for every `k >= 1` given any `U28ConstructiveWitness sigma2`.
-/

namespace WhPlanarPriceAmanoBreak.AmanoBreakUpperBound

open scoped BigOperators Matrix
open Finset

/-!
## 1. Core Constants, Amano's Barrier, and Constructive Slope Function
-/

/-- Amano's planar spectral price barrier `b_* = (3 + sqrt 3) / 2`. -/
noncomputable def bStar : ℝ := (3 + Real.sqrt 3) / 2

/-- The planar tag-transfer coefficient `c = 3 - 2 sqrt 2 = (sqrt 2 - 1)^2`. -/
noncomputable def cConst : ℝ := 3 - 2 * Real.sqrt 2

/-- Dominant growth root `Q_U = (sqrt U + sqrt (U + 4)) / 2` for integer radix `U`. -/
noncomputable def QParam (U : ℕ) : ℝ := (Real.sqrt (U : ℝ) + Real.sqrt ((U + 4 : ℕ) : ℝ)) / 2

/-- Logarithmic height rate `x_U = log_2(Q_U)`. -/
noncomputable def xParam (U : ℕ) : ℝ := Real.logb 2 (QParam U)

/-- Constructive leading slope `beta_U(p) = (2 + (1 + sqrt 2) (x_U + p)) / (1 + x_U)`. -/
noncomputable def betaSlope (U : ℕ) (p : ℝ) : ℝ :=
  (2 + (1 + Real.sqrt 2) * (xParam U + p)) / (1 + xParam U)

/-- Logarithmic second-order coefficient `(1 + sqrt 2) (1 + 3 c / 2)`. -/
noncomputable def logCoeff : ℝ := (1 + Real.sqrt 2) * (1 + 3 * cConst / 2)

/-- Law 2 stationary four-state Markov edge pressure cap `p_0 = 29887021 / 10^9`. -/
noncomputable def p0 : ℝ := (29887021 : ℝ) / 10 ^ 9

/-- Law 1 independent-edge pressure cap `p_{W18} = 2988703 / 10^8` from W18-06 / W19-07. -/
noncomputable def pW18 : ℝ := (2988703 : ℝ) / 10 ^ 8

/-- Unconditional coordinate exponent span ratio cap `e_cap = 31 / 100`. -/
noncomputable def eCap : ℝ := (31 : ℝ) / 100

lemma sq_sqrt_two : (Real.sqrt 2) ^ 2 = 2 := Real.sq_sqrt (by norm_num)
lemma sq_sqrt_seven : (Real.sqrt 7) ^ 2 = 7 := Real.sq_sqrt (by norm_num)
lemma sq_sqrt_28 : (Real.sqrt 28) ^ 2 = 28 := Real.sq_sqrt (by norm_num)

lemma sqrt_two_pos : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
lemma sqrt_seven_pos : 0 < Real.sqrt 7 := Real.sqrt_pos.mpr (by norm_num)

lemma sqrt_28_eq : Real.sqrt 28 = 2 * Real.sqrt 7 := by
  have h : (28 : ℝ) = 2 ^ 2 * 7 := by norm_num
  rw [h, Real.sqrt_mul (by norm_num), Real.sqrt_sq (by norm_num)]

lemma sqrt_32_eq : Real.sqrt 32 = 4 * Real.sqrt 2 := by
  have h : (32 : ℝ) = 4 ^ 2 * 2 := by norm_num
  rw [h, Real.sqrt_mul (by norm_num), Real.sqrt_sq (by norm_num)]

lemma cConst_eq_sq : cConst = (Real.sqrt 2 - 1) ^ 2 := by
  unfold cConst
  have h2 := sq_sqrt_two
  nlinarith

lemma one_add_sqrt2_mul_cConst : (1 + Real.sqrt 2) * cConst = Real.sqrt 2 - 1 := by
  unfold cConst
  have h2 := sq_sqrt_two
  nlinarith

lemma cConst_pos : 0 < cConst := by
  rw [cConst_eq_sq]
  have h1 : (1 : ℝ) < Real.sqrt 2 := by
    rw [Real.lt_sqrt (by norm_num)]
    norm_num
  positivity

lemma logCoeff_pos : 0 < logCoeff := by
  unfold logCoeff
  have h2 := sqrt_two_pos
  have hc := cConst_pos
  positivity

lemma QParam_28_eq : QParam 28 = Real.sqrt 7 + 2 * Real.sqrt 2 := by
  unfold QParam
  norm_num only
  rw [sqrt_28_eq, sqrt_32_eq]
  ring

lemma QParam_28_pos : 0 < QParam 28 := by
  rw [QParam_28_eq]
  have h7 := sqrt_seven_pos
  have h2 := sqrt_two_pos
  linarith

lemma QParam_28_inv_eq : (QParam 28)⁻¹ = 2 * Real.sqrt 2 - Real.sqrt 7 := by
  rw [QParam_28_eq]
  have hpos : Real.sqrt 7 + 2 * Real.sqrt 2 ≠ 0 := ne_of_gt (by linarith [sqrt_seven_pos, sqrt_two_pos])
  rw [inv_eq_iff_eq_inv]
  symm
  rw [inv_eq_iff_eq_inv]
  apply eq_inv_of_mul_eq_one_right
  have h2 := sq_sqrt_two
  have h7 := sq_sqrt_seven
  nlinarith

lemma QParam_28_sub_inv : QParam 28 - (QParam 28)⁻¹ = Real.sqrt 28 := by
  rw [QParam_28_inv_eq, QParam_28_eq, sqrt_28_eq]
  ring

lemma QParam_28_add_inv : QParam 28 + (QParam 28)⁻¹ = 4 * Real.sqrt 2 := by
  rw [QParam_28_inv_eq, QParam_28_eq]
  ring

lemma QParam_28_sq : (QParam 28) ^ 2 = Real.sqrt 28 * QParam 28 + 1 := by
  have hpos : QParam 28 ≠ 0 := ne_of_gt QParam_28_pos
  have hsub := QParam_28_sub_inv
  have hmul : QParam 28 * (QParam 28 - (QParam 28)⁻¹) = QParam 28 * Real.sqrt 28 :=
    congrArg (QParam 28 * ·) hsub
  have hinv : QParam 28 * (QParam 28)⁻¹ = 1 := mul_inv_cancel₀ hpos
  nlinarith

lemma neg_QParam_28_inv_sq : (-(QParam 28)⁻¹) ^ 2 = Real.sqrt 28 * (-(QParam 28)⁻¹) + 1 := by
  have hpos : QParam 28 ≠ 0 := ne_of_gt QParam_28_pos
  have hsub := QParam_28_sub_inv
  have hmul : (QParam 28)⁻¹ * (QParam 28 - (QParam 28)⁻¹) = (QParam 28)⁻¹ * Real.sqrt 28 :=
    congrArg ((QParam 28)⁻¹ * ·) hsub
  have hinv : (QParam 28)⁻¹ * QParam 28 = 1 := inv_mul_cancel₀ hpos
  nlinarith

/-!
## 2. General Hyperbolic Logarithm Enclosure Lemma
-/

/-- The `n`-term odd-power partial sum `2 * sum_{j=0}^{n-1} v^(2j+1) / (2j+1)` for `log((1+v)/(1-v))`. -/
noncomputable def hypLogSum (n : ℕ) (v : ℝ) : ℝ :=
  2 * ∑ j ∈ Finset.range n, v ^ (2 * j + 1) / (2 * j + 1 : ℝ)

lemma geom_even_sum (n : ℕ) (t : ℝ) :
    (1 - t ^ 2) * ∑ j ∈ Finset.range n, t ^ (2 * j) = 1 - t ^ (2 * n) := by
  induction n with
  | zero => simp
  | succ k ih =>
    rw [Finset.sum_range_succ, mul_add, ih]
    ring

lemma hasDerivAt_hypLogSum (n : ℕ) (t : ℝ) :
    HasDerivAt (hypLogSum n) (2 * ∑ j ∈ Finset.range n, t ^ (2 * j)) t := by
  unfold hypLogSum
  have hsum : HasDerivAt (fun x : ℝ => ∑ j ∈ Finset.range n, x ^ (2 * j + 1) / (2 * j + 1 : ℝ))
      (∑ j ∈ Finset.range n, t ^ (2 * j)) t := by
    have hterm : ∀ j ∈ Finset.range n,
        HasDerivAt (fun x : ℝ => x ^ (2 * j + 1) / (2 * j + 1 : ℝ)) (t ^ (2 * j)) t := by
      intro j _
      have hd := (hasDerivAt_pow (2 * j + 1) t).div_const (2 * j + 1 : ℝ)
      have hne : (2 * (j : ℝ) + 1) ≠ 0 := by positivity
      convert hd using 1
      push_cast
      field_simp [hne]
    simpa using HasDerivAt.fun_sum hterm
  simpa using hsum.const_mul 2

lemma hasDerivAt_log_ratio {t : ℝ} (ht0 : -1 < t) (ht1 : t < 1) :
    HasDerivAt (fun x : ℝ => Real.log (1 + x) - Real.log (1 - x)) (2 / (1 - t ^ 2)) t := by
  have h1 : 1 + t ≠ 0 := by linarith
  have h2 : 1 - t ≠ 0 := by linarith
  have hd1 : HasDerivAt (fun x : ℝ => Real.log (1 + x)) (1 / (1 + t)) t :=
    ((hasDerivAt_id' t).const_add 1).log h1
  have hd2 : HasDerivAt (fun x : ℝ => Real.log (1 - x)) (-1 / (1 - t)) t :=
    ((hasDerivAt_id' t).const_sub 1).log h2
  convert hd1.sub hd2 using 1
  have hsq : 1 - t ^ 2 ≠ 0 := by nlinarith
  field_simp [h1, h2, hsq]
  ring

lemma hypLogSum_le_log {v : ℝ} (hv0 : 0 ≤ v) (hv1 : v < 1) (n : ℕ) :
    hypLogSum n v ≤ Real.log ((1 + v) / (1 - v)) := by
  let f : ℝ → ℝ := fun t => Real.log (1 + t) - Real.log (1 - t) - hypLogSum n t
  have hderiv : ∀ t ∈ Set.Icc (0 : ℝ) v,
      HasDerivAt f (2 * t ^ (2 * n) / (1 - t ^ 2)) t := by
    intro t ht
    have ht0 : -1 < t := by linarith [ht.1]
    have ht1 : t < 1 := by linarith [ht.2]
    have hsq : 1 - t ^ 2 ≠ 0 := by nlinarith [ht.1, ht.2]
    have hd := (hasDerivAt_log_ratio ht0 ht1).sub (hasDerivAt_hypLogSum n t)
    convert hd using 1
    have hgeom := geom_even_sum n t
    field_simp [hsq]
    linarith
  have hcont : ContinuousOn f (Set.Icc 0 v) :=
    fun t ht => (hderiv t ht).continuousAt.continuousWithinAt
  have hdiff : DifferentiableOn ℝ f (interior (Set.Icc 0 v)) := by
    intro t ht
    rw [interior_Icc] at ht
    exact (hderiv t ⟨le_of_lt ht.1, le_of_lt ht.2⟩).differentiableAt.differentiableWithinAt
  have hnonneg : ∀ t ∈ interior (Set.Icc 0 v), 0 ≤ deriv f t := by
    intro t ht
    rw [interior_Icc] at ht
    rw [(hderiv t ⟨le_of_lt ht.1, le_of_lt ht.2⟩).deriv]
    have hden : 0 < 1 - t ^ 2 := by nlinarith [ht.1, ht.2]
    have hnum : 0 ≤ 2 * t ^ (2 * n) := mul_nonneg (by norm_num) (pow_nonneg (le_of_lt ht.1) _)
    exact div_nonneg hnum (le_of_lt hden)
  have hmono : MonotoneOn f (Set.Icc 0 v) :=
    monotoneOn_of_deriv_nonneg (convex_Icc 0 v) hcont hdiff hnonneg
  have h0v : f 0 ≤ f v := hmono ⟨le_rfl, hv0⟩ ⟨hv0, le_rfl⟩ hv0
  have hf0 : f 0 = 0 := by
    simp [f, hypLogSum]
  have hlog : Real.log ((1 + v) / (1 - v)) = Real.log (1 + v) - Real.log (1 - v) :=
    Real.log_div (by linarith) (by linarith)
  rw [hlog]
  dsimp [f] at h0v
  linarith

lemma log_le_hypLogSum_add_tail {v : ℝ} (hv0 : 0 ≤ v) (hv1 : v < 1) (n : ℕ) :
    Real.log ((1 + v) / (1 - v)) ≤
      hypLogSum n v + 2 * v ^ (2 * n + 1) / ((2 * n + 1 : ℝ) * (1 - v ^ 2)) := by
  let C : ℝ := 2 / ((2 * n + 1 : ℝ) * (1 - v ^ 2))
  let f : ℝ → ℝ := fun t =>
    hypLogSum n t + C * t ^ (2 * n + 1) - (Real.log (1 + t) - Real.log (1 - t))
  have hdv : 1 - v ^ 2 ≠ 0 := by nlinarith
  have hderiv : ∀ t ∈ Set.Icc (0 : ℝ) v,
      HasDerivAt f (2 * t ^ (2 * n) * (1 / (1 - v ^ 2) - 1 / (1 - t ^ 2))) t := by
    intro t ht
    have ht0 : -1 < t := by linarith [ht.1]
    have ht1 : t < 1 := by linarith [ht.2]
    have hdt : 1 - t ^ 2 ≠ 0 := by nlinarith [ht.1, ht.2]
    have hd_pow : HasDerivAt (fun x : ℝ => C * x ^ (2 * n + 1)) (2 * t ^ (2 * n) / (1 - v ^ 2)) t := by
      have hp := (hasDerivAt_pow (2 * n + 1) t).const_mul C
      convert hp using 1
      have hne : (2 * (n : ℝ) + 1) ≠ 0 := by positivity
      dsimp [C]
      push_cast
      field_simp [hne, hdv]
    have hd := ((hasDerivAt_hypLogSum n t).add hd_pow).sub (hasDerivAt_log_ratio ht0 ht1)
    convert hd using 1
    have hgeom := geom_even_sum n t
    field_simp [hdv, hdt]
    nlinarith
  have hcont : ContinuousOn f (Set.Icc 0 v) :=
    fun t ht => (hderiv t ht).continuousAt.continuousWithinAt
  have hdiff : DifferentiableOn ℝ f (interior (Set.Icc 0 v)) := by
    intro t ht
    rw [interior_Icc] at ht
    exact (hderiv t ⟨le_of_lt ht.1, le_of_lt ht.2⟩).differentiableAt.differentiableWithinAt
  have hnonneg : ∀ t ∈ interior (Set.Icc 0 v), 0 ≤ deriv f t := by
    intro t ht
    rw [interior_Icc] at ht
    rw [(hderiv t ⟨le_of_lt ht.1, le_of_lt ht.2⟩).deriv]
    have h1 : 0 < 1 - v ^ 2 := by nlinarith
    have h2 : 1 - v ^ 2 ≤ 1 - t ^ 2 := by nlinarith [ht.1, ht.2]
    have hinv : 1 / (1 - t ^ 2) ≤ 1 / (1 - v ^ 2) := one_div_le_one_div_of_le h1 h2
    have hpow : 0 ≤ 2 * t ^ (2 * n) := mul_nonneg (by norm_num) (pow_nonneg (le_of_lt ht.1) _)
    exact mul_nonneg hpow (sub_nonneg.mpr hinv)
  have hmono : MonotoneOn f (Set.Icc 0 v) :=
    monotoneOn_of_deriv_nonneg (convex_Icc 0 v) hcont hdiff hnonneg
  have h0v : f 0 ≤ f v := hmono ⟨le_rfl, hv0⟩ ⟨hv0, le_rfl⟩ hv0
  have hf0 : f 0 = 0 := by
    simp [f, hypLogSum]
  have hlog : Real.log ((1 + v) / (1 - v)) = Real.log (1 + v) - Real.log (1 - v) :=
    Real.log_div (by linarith) (by linarith)
  rw [hlog]
  rw [hf0] at h0v
  dsimp [f, C] at h0v
  have hEq : 2 / ((2 * (n : ℝ) + 1) * (1 - v ^ 2)) * v ^ (2 * n + 1) =
      2 * v ^ (2 * n + 1) / ((2 * (n : ℝ) + 1) * (1 - v ^ 2)) := by ring
  linarith

lemma hypLog_lower_of_gt_one {r : ℝ} (hr : 1 < r) (n : ℕ) :
    hypLogSum n ((r - 1) / (r + 1)) ≤ Real.log r := by
  set v : ℝ := (r - 1) / (r + 1)
  have hv0 : 0 ≤ v := by
    dsimp [v]
    exact div_nonneg (by linarith) (by linarith)
  have hv1 : v < 1 := by
    dsimp [v]
    rw [div_lt_one (by linarith)]
    linarith
  have hratio : (1 + v) / (1 - v) = r := by
    dsimp [v]
    have hne : r + 1 ≠ 0 := by linarith
    field_simp [hne]
    ring
  simpa [hratio] using hypLogSum_le_log hv0 hv1 n

lemma hypLog_upper_of_gt_one {r : ℝ} (hr : 1 < r) (n : ℕ) :
    Real.log r ≤
      hypLogSum n ((r - 1) / (r + 1)) +
        2 * ((r - 1) / (r + 1)) ^ (2 * n + 1) /
          ((2 * n + 1 : ℝ) * (1 - ((r - 1) / (r + 1)) ^ 2)) := by
  set v : ℝ := (r - 1) / (r + 1)
  have hv0 : 0 ≤ v := by
    dsimp [v]
    exact div_nonneg (by linarith) (by linarith)
  have hv1 : v < 1 := by
    dsimp [v]
    rw [div_lt_one (by linarith)]
    linarith
  have hratio : (1 + v) / (1 - v) = r := by
    dsimp [v]
    have hne : r + 1 ≠ 0 := by linarith
    field_simp [hne]
    ring
  simpa [hratio] using log_le_hypLogSum_add_tail hv0 hv1 n

/-!
## 3. Unconditional Enclosures for `bStar`, `Real.log 2`, `xParam 28`, and `betaSlope 28 p0`
-/

lemma sqrt2_gt : (14142135623 : ℝ) / 10 ^ 10 < Real.sqrt 2 := by
  rw [Real.lt_sqrt (by norm_num)]
  norm_num

lemma sqrt2_lt : Real.sqrt 2 < (14142135624 : ℝ) / 10 ^ 10 := by
  rw [Real.sqrt_lt' (by norm_num)]
  norm_num

lemma sqrt3_gt : (17320508 : ℝ) / 10 ^ 7 < Real.sqrt 3 := by
  rw [Real.lt_sqrt (by norm_num)]
  norm_num

lemma sqrt3_lt : Real.sqrt 3 < (17320509 : ℝ) / 10 ^ 7 := by
  rw [Real.sqrt_lt' (by norm_num)]
  norm_num

lemma sqrt5_lt : Real.sqrt 5 < (2236068 : ℝ) / 10 ^ 6 := by
  rw [Real.sqrt_lt' (by norm_num)]
  norm_num

lemma sqrt7_gt : (2645751311 : ℝ) / 10 ^ 9 < Real.sqrt 7 := by
  rw [Real.lt_sqrt (by norm_num)]
  norm_num

lemma sqrt7_lt : Real.sqrt 7 < (2645751312 : ℝ) / 10 ^ 9 := by
  rw [Real.sqrt_lt' (by norm_num)]
  norm_num

/-- Amano's constant `b_* = (3 + sqrt 3) / 2` satisfies `2.366025 < bStar`. -/
theorem bStar_gt : (2366025 : ℝ) / 10 ^ 6 < bStar := by
  unfold bStar
  linarith [sqrt3_gt]

/-- Amano's constant `b_* = (3 + sqrt 3) / 2` satisfies `bStar < 2.366026`. -/
theorem bStar_lt : bStar < (2366026 : ℝ) / 10 ^ 6 := by
  unfold bStar
  linarith [sqrt3_lt]

lemma QParam_28_gt : (547417843 : ℝ) / 10 ^ 8 < QParam 28 := by
  rw [QParam_28_eq]
  linarith [sqrt7_gt, sqrt2_gt]

lemma QParam_28_lt : QParam 28 < (547417844 : ℝ) / 10 ^ 8 := by
  rw [QParam_28_eq]
  linarith [sqrt7_lt, sqrt2_lt]

lemma log_5_div_4_gt : (2231435513 : ℝ) / 10 ^ 10 < Real.log (5 / 4 : ℝ) := by
  have h := hypLog_lower_of_gt_one (r := (5 / 4 : ℝ)) (by norm_num) 5
  unfold hypLogSum at h
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith

lemma log_5_div_4_lt : Real.log (5 / 4 : ℝ) < (2231435514 : ℝ) / 10 ^ 10 := by
  have h := hypLog_upper_of_gt_one (r := (5 / 4 : ℝ)) (by norm_num) 5
  unfold hypLogSum at h
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith

lemma log_128_div_125_gt : (237165265 : ℝ) / 10 ^ 10 < Real.log (128 / 125 : ℝ) := by
  have h := hypLog_lower_of_gt_one (r := (128 / 125 : ℝ)) (by norm_num) 2
  unfold hypLogSum at h
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith

lemma log_128_div_125_lt : Real.log (128 / 125 : ℝ) < (237165267 : ℝ) / 10 ^ 10 := by
  have h := hypLog_upper_of_gt_one (r := (128 / 125 : ℝ)) (by norm_num) 2
  unfold hypLogSum at h
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith

lemma log_two_decomp : Real.log (2 : ℝ) = 3 * Real.log (5 / 4 : ℝ) + Real.log (128 / 125 : ℝ) := by
  have h2 : (2 : ℝ) = (5 / 4 : ℝ) ^ 3 * (128 / 125 : ℝ) := by norm_num
  conv_lhs => rw [h2]
  rw [Real.log_mul (by norm_num) (by norm_num), Real.log_pow]
  norm_num

lemma log_two_gt : (693147180 : ℝ) / 10 ^ 9 < Real.log (2 : ℝ) := by
  rw [log_two_decomp]
  linarith [log_5_div_4_gt, log_128_div_125_gt]

lemma log_two_lt : Real.log (2 : ℝ) < (693147181 : ℝ) / 10 ^ 9 := by
  rw [log_two_decomp]
  linarith [log_5_div_4_lt, log_128_div_125_lt]

lemma log_11_div_10_gt : (953101798 : ℝ) / 10 ^ 10 < Real.log (11 / 10 : ℝ) := by
  have h := hypLog_lower_of_gt_one (r := (11 / 10 : ℝ)) (by norm_num) 4
  unfold hypLogSum at h
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith

lemma log_11_div_10_lt : Real.log (11 / 10 : ℝ) < (953101799 : ℝ) / 10 ^ 10 := by
  have h := hypLog_upper_of_gt_one (r := (11 / 10 : ℝ)) (by norm_num) 4
  unfold hypLogSum at h
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith

lemma log_ratio_Q28_lo : (47058844 : ℝ) / 10 ^ 10 < Real.log ((11 / 2 : ℝ) / ((547417844 : ℝ) / 10 ^ 8)) := by
  have h := hypLog_lower_of_gt_one (r := (11 / 2 : ℝ) / ((547417844 : ℝ) / 10 ^ 8)) (by norm_num) 2
  unfold hypLogSum at h
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith

lemma log_ratio_Q28_hi : Real.log ((11 / 2 : ℝ) / ((547417843 : ℝ) / 10 ^ 8)) < (47058863 : ℝ) / 10 ^ 10 := by
  have h := hypLog_upper_of_gt_one (r := (11 / 2 : ℝ) / ((547417843 : ℝ) / 10 ^ 8)) (by norm_num) 2
  unfold hypLogSum at h
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith

lemma log_QParam_28_eq :
    Real.log (QParam 28) =
      2 * Real.log 2 + Real.log (5 / 4 : ℝ) + Real.log (11 / 10 : ℝ) -
        Real.log ((11 / 2 : ℝ) / QParam 28) := by
  have hQ : 0 < QParam 28 := QParam_28_pos
  have hprod : (11 / 2 : ℝ) = (2 : ℝ) ^ 2 * (5 / 4 : ℝ) * (11 / 10 : ℝ) := by norm_num
  have hdiv : Real.log ((11 / 2 : ℝ) / QParam 28) = Real.log (11 / 2 : ℝ) - Real.log (QParam 28) :=
    Real.log_div (by norm_num) (ne_of_gt hQ)
  have h11 : Real.log (11 / 2 : ℝ) = 2 * Real.log 2 + Real.log (5 / 4 : ℝ) + Real.log (11 / 10 : ℝ) := by
    rw [hprod, Real.log_mul (by norm_num) (by norm_num), Real.log_mul (by norm_num) (by norm_num),
      Real.log_pow]
    norm_num
  linarith

lemma xParam_28_eq :
    xParam 28 =
      2 + (Real.log (5 / 4 : ℝ) + Real.log (11 / 10 : ℝ) -
        Real.log ((11 / 2 : ℝ) / QParam 28)) / Real.log 2 := by
  unfold xParam Real.logb
  rw [log_QParam_28_eq]
  have hl2 : Real.log 2 ≠ 0 := ne_of_gt (by linarith [log_two_gt])
  field_simp [hl2]
  ring

/-- Lower rational enclosure `2.45264245 < xParam 28`. -/
theorem xParam_28_gt : (245264245 : ℝ) / 10 ^ 8 < xParam 28 := by
  rw [xParam_28_eq]
  have hl2_pos : 0 < Real.log 2 := by linarith [log_two_gt]
  have hQ_pos : 0 < QParam 28 := QParam_28_pos
  have hratio_le : (11 / 2 : ℝ) / QParam 28 ≤ (11 / 2 : ℝ) / ((547417843 : ℝ) / 10 ^ 8) := by
    exact div_le_div_of_nonneg_left (by norm_num) (by norm_num) (le_of_lt QParam_28_gt)
  have hlog_ratio : Real.log ((11 / 2 : ℝ) / QParam 28) < (47058863 : ℝ) / 10 ^ 10 :=
    lt_of_le_of_lt (Real.log_le_log (div_pos (by norm_num) hQ_pos) hratio_le) log_ratio_Q28_hi
  have hnum : (3137478448 : ℝ) / 10 ^ 10 <
      Real.log (5 / 4 : ℝ) + Real.log (11 / 10 : ℝ) - Real.log ((11 / 2 : ℝ) / QParam 28) := by
    linarith [log_5_div_4_gt, log_11_div_10_gt, hlog_ratio]
  have hstep : (45264245 : ℝ) / 10 ^ 8 <
      (Real.log (5 / 4 : ℝ) + Real.log (11 / 10 : ℝ) - Real.log ((11 / 2 : ℝ) / QParam 28)) / Real.log 2 := by
    rw [lt_div_iff₀ hl2_pos]
    have hlt := log_two_lt
    nlinarith
  linarith

/-- Upper rational enclosure `xParam 28 < 2.45264247`. -/
theorem xParam_28_lt : xParam 28 < (245264247 : ℝ) / 10 ^ 8 := by
  rw [xParam_28_eq]
  have hl2_pos : 0 < Real.log 2 := by linarith [log_two_gt]
  have hQ_pos : 0 < QParam 28 := QParam_28_pos
  have hratio_ge : (11 / 2 : ℝ) / ((547417844 : ℝ) / 10 ^ 8) ≤ (11 / 2 : ℝ) / QParam 28 := by
    exact div_le_div_of_nonneg_left (by norm_num) hQ_pos (le_of_lt QParam_28_lt)
  have hlog_ratio : (47058844 : ℝ) / 10 ^ 10 < Real.log ((11 / 2 : ℝ) / QParam 28) :=
    lt_of_lt_of_le log_ratio_Q28_lo (Real.log_le_log (by norm_num) hratio_ge)
  have hnum : Real.log (5 / 4 : ℝ) + Real.log (11 / 10 : ℝ) - Real.log ((11 / 2 : ℝ) / QParam 28) <
      (3137478469 : ℝ) / 10 ^ 10 := by
    linarith [log_5_div_4_lt, log_11_div_10_lt, hlog_ratio]
  have hstep : (Real.log (5 / 4 : ℝ) + Real.log (11 / 10 : ℝ) - Real.log ((11 / 2 : ℝ) / QParam 28)) / Real.log 2 <
      (45264247 : ℝ) / 10 ^ 8 := by
    rw [div_lt_iff₀ hl2_pos]
    have hgt := log_two_gt
    nlinarith
  linarith

lemma xParam_28_gt_two : 2 < xParam 28 := by linarith [xParam_28_gt]
lemma xParam_28_lt_three : xParam 28 < 3 := by linarith [xParam_28_lt]

/-- Clean monotonicity of `(2 + (1 + s)(x + p)) / (1 + x)` in `s` and `x` for `0 <= p <= 1/6`. -/
lemma beta_formula_mono_nonneg {s₁ s₂ x₁ x₂ p : ℝ}
    (hs : s₁ ≤ s₂) (hx : x₁ ≤ x₂) (hx1 : 0 ≤ x₁) (hs1 : 14 / 10 ≤ s₁)
    (hp0 : 0 ≤ p) (hp1 : p ≤ 1 / 6) :
    (2 + (1 + s₁) * (x₁ + p)) / (1 + x₁) ≤ (2 + (1 + s₂) * (x₂ + p)) / (1 + x₂) := by
  have hd1 : 0 < 1 + x₁ := by linarith
  have hd2 : 0 < 1 + x₂ := by linarith
  rw [div_le_div_iff₀ hd1 hd2]
  have hsp : 0 ≤ s₁ - 1 - (1 + s₁) * p := by nlinarith
  have h1 : 0 ≤ (s₁ - 1 - (1 + s₁) * p) * (x₂ - x₁) := mul_nonneg hsp (sub_nonneg.mpr hx)
  have h2 : 0 ≤ (s₂ - s₁) * (x₂ + p) * (1 + x₁) :=
    mul_nonneg (mul_nonneg (sub_nonneg.mpr hs) (by linarith)) (le_of_lt hd1)
  nlinarith

/-- Unconditional lower bound `2.315 < betaSlope 28 p0`. -/
theorem betaSlope_28_p0_gt : (2315 : ℝ) / 1000 < betaSlope 28 p0 := by
  unfold betaSlope p0
  have hmono := beta_formula_mono_nonneg
    (s₁ := (14142135623 : ℝ) / 10 ^ 10) (s₂ := Real.sqrt 2)
    (x₁ := (245264245 : ℝ) / 10 ^ 8) (x₂ := xParam 28)
    (p := (29887021 : ℝ) / 10 ^ 9)
    (le_of_lt sqrt2_gt) (le_of_lt xParam_28_gt) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
  have hnum : (2315 : ℝ) / 1000 <
      (2 + (1 + (14142135623 : ℝ) / 10 ^ 10) * ((245264245 : ℝ) / 10 ^ 8 + (29887021 : ℝ) / 10 ^ 9)) /
        (1 + (245264245 : ℝ) / 10 ^ 8) := by norm_num
  linarith

/-- Unconditional upper bound `betaSlope 28 p0 < 2315141645 / 10^9` (W19-07 / W20-07 record slope). -/
theorem betaSlope_28_p0_lt : betaSlope 28 p0 < (2315141645 : ℝ) / 10 ^ 9 := by
  unfold betaSlope p0
  have hmono := beta_formula_mono_nonneg
    (s₁ := Real.sqrt 2) (s₂ := (14142135624 : ℝ) / 10 ^ 10)
    (x₁ := xParam 28) (x₂ := (245264247 : ℝ) / 10 ^ 8)
    (p := (29887021 : ℝ) / 10 ^ 9)
    (le_of_lt sqrt2_lt) (le_of_lt xParam_28_lt) (by linarith [xParam_28_gt])
    (by linarith [sqrt2_gt]) (by norm_num) (by norm_num)
  have hnum : (2 + (1 + (14142135624 : ℝ) / 10 ^ 10) * ((245264247 : ℝ) / 10 ^ 8 + (29887021 : ℝ) / 10 ^ 9)) /
        (1 + (245264247 : ℝ) / 10 ^ 8) < (2315141645 : ℝ) / 10 ^ 9 := by norm_num
  linarith

/-- Strictly breaks Amano's barrier `bStar = (3 + sqrt 3) / 2` by more than `0.05088`. -/
theorem betaSlope_28_p0_breaks_amano : betaSlope 28 p0 < bStar - (5088 : ℝ) / 100000 := by
  linarith [betaSlope_28_p0_lt, bStar_gt]

/-- Direct corollary: `betaSlope 28 p0 < bStar`. -/
theorem betaSlope_28_p0_lt_bStar : betaSlope 28 p0 < bStar := by
  linarith [betaSlope_28_p0_breaks_amano]

/-- Cross-check of the W18-06 Law 1 slope bound `betaSlope 28 pW18 < 2315141651 / 10^9`. -/
theorem betaSlope_28_pW18_lt : betaSlope 28 pW18 < (2315141651 : ℝ) / 10 ^ 9 := by
  unfold betaSlope pW18
  have hmono := beta_formula_mono_nonneg
    (s₁ := Real.sqrt 2) (s₂ := (14142135624 : ℝ) / 10 ^ 10)
    (x₁ := xParam 28) (x₂ := (245264247 : ℝ) / 10 ^ 8)
    (p := (2988703 : ℝ) / 10 ^ 8)
    (le_of_lt sqrt2_lt) (le_of_lt xParam_28_lt) (by linarith [xParam_28_gt])
    (by linarith [sqrt2_gt]) (by norm_num) (by norm_num)
  have hnum : (2 + (1 + (14142135624 : ℝ) / 10 ^ 10) * ((245264247 : ℝ) / 10 ^ 8 + (2988703 : ℝ) / 10 ^ 8)) /
        (1 + (245264247 : ℝ) / 10 ^ 8) < (2315141651 : ℝ) / 10 ^ 9 := by norm_num
  linarith

lemma logb_two_17_lt : Real.logb 2 (17 : ℝ) < (4090169 : ℝ) / 10 ^ 6 := by
  unfold Real.logb
  have h17 : (17 : ℝ) = (2 : ℝ) ^ 4 * (17 / 16 : ℝ) := by norm_num
  rw [h17, Real.log_mul (by norm_num) (by norm_num), Real.log_pow]
  have hle : Real.log (17 / 16 : ℝ) ≤ 1 / 16 := by
    have h := Real.log_le_sub_one_of_pos (x := (17 / 16 : ℝ)) (by norm_num)
    linarith
  have hl2_pos : 0 < Real.log 2 := by linarith [log_two_gt]
  rw [div_lt_iff₀ hl2_pos]
  have hgt := log_two_gt
  push_cast
  nlinarith

lemma logb_two_one_add_x28_gt : (17876 : ℝ) / 10 ^ 4 < Real.logb 2 (1 + xParam 28) := by
  unfold Real.logb
  have hl2_pos : 0 < Real.log 2 := by linarith [log_two_gt]
  have h1px : (345264 : ℝ) / 10 ^ 5 < 1 + xParam 28 := by linarith [xParam_28_gt]
  have hlog_ge : Real.log ((345264 : ℝ) / 10 ^ 5) ≤ Real.log (1 + xParam 28) :=
    Real.log_le_log (by norm_num) (le_of_lt h1px)
  have hrewrite : (345264 : ℝ) / 10 ^ 5 = (2 : ℝ) ^ 2 / ((25000 : ℝ) / 21579) := by norm_num
  have hlog_split : Real.log ((345264 : ℝ) / 10 ^ 5) = 2 * Real.log 2 - Real.log ((25000 : ℝ) / 21579) := by
    rw [hrewrite, Real.log_div (by norm_num) (by norm_num), Real.log_pow]
    norm_num
  have hupper := hypLog_upper_of_gt_one (r := (25000 : ℝ) / 21579) (by norm_num) 2
  unfold hypLogSum at hupper
  norm_num [Finset.sum_range_succ] at hupper
  rw [lt_div_iff₀ hl2_pos]
  have hgt := log_two_gt
  nlinarith

/-!
## 4. Quaternion Matrix `K28`, Integer Recurrence, Binet Formula, and Unconditional `eCap` Bound
-/

/-- The `4 x 4` integer quaternion orthogonal recurrence matrix `K_{28}` from W19-07. -/
def K28 : Matrix (Fin 4) (Fin 4) ℤ :=
  ![![5, 1, 1, 1],
    ![-1, 5, -1, 1],
    ![-1, 1, 5, -1],
    ![-1, -1, 1, 5]]

/-- `K_{28} K_{28}^T = 28 I_4`. -/
theorem K28_mul_transpose : K28 * K28ᵀ = (28 : ℤ) • (1 : Matrix (Fin 4) (Fin 4) ℤ) := by
  ext i j
  fin_cases i <;> fin_cases j <;> decide

/-- `K_{28} + K_{28}^T = 10 I_4`. -/
theorem K28_add_transpose : K28 + K28ᵀ = (10 : ℤ) • (1 : Matrix (Fin 4) (Fin 4) ℤ) := by
  ext i j
  fin_cases i <;> fin_cases j <;> decide

/-- Every row of `K_{28}` has `L_1` norm `8`. -/
theorem K28_row_l1_norm : ∀ r : Fin 4, ∑ c : Fin 4, |K28 r c| = 8 := by
  intro r
  fin_cases r <;> decide

/-- Intra-block four-spin quartic parity identity (W19-07 Lemma 4 Part 3):
    for every sign vector `s in {-1, +1}^4`, `sum_r (K28 s)_r^4 = 4384 + 480 s_0 s_1 s_2 s_3`. -/
theorem K28_four_spin_quartic_identity (s : Fin 4 → ℤ) (hs : ∀ i, s i = 1 ∨ s i = -1) :
    ∑ r : Fin 4, (∑ c : Fin 4, K28 r c * s c) ^ 4 = 4384 + 480 * (s 0 * s 1 * s 2 * s 3) := by
  rcases hs 0 with h0 | h0 <;>
  rcases hs 1 with h1 | h1 <;>
  rcases hs 2 with h2 | h2 <;>
  rcases hs 3 with h3 | h3 <;>
  simp [K28, Fin.sum_univ_four, h0, h1, h2, h3]

/-- Integer recurrence sequence `d_j` (`d_0 = 1, d_1 = 1, d_{n+2} = d_n + (28 if Even n else 1) d_{n+1}`). -/
def dSeq : ℕ → ℕ
  | 0 => 1
  | 1 => 1
  | n + 2 => dSeq n + (if Even n then 28 else 1) * dSeq (n + 1)

/-- Maximum per-coordinate exponent span `R_m = sum_{j=0}^{m-1} (1 if Even j else 8) d_j`. -/
def expSpan (m : ℕ) : ℕ :=
  ∑ j ∈ Finset.range m, (if Even j then 1 else 8) * dSeq j

/-- First six exponent spans match `[1, 9, 38, 278, 1147, 8339]` from W20-07 Lemma 3 Part 4. -/
theorem expSpan_first_six :
    expSpan 1 = 1 ∧ expSpan 2 = 9 ∧ expSpan 3 = 38 ∧
    expSpan 4 = 278 ∧ expSpan 5 = 1147 ∧ expSpan 6 = 8339 := by
  decide

lemma expSpan_pos {m : ℕ} (hm : 1 ≤ m) : 0 < expSpan m := by
  unfold expSpan
  have hmem : 0 ∈ Finset.range m := Finset.mem_range.mpr (by omega)
  have h0 : 0 < (if Even (0 : ℕ) then 1 else 8) * dSeq 0 := by decide
  exact lt_of_lt_of_le h0
    (Finset.single_le_sum (f := fun j => (if Even j then 1 else 8) * dSeq j)
      (fun _ _ => Nat.zero_le _) hmem)

/-- Real recurrence sequence `u_j = d_j * (1 if Even j else sqrt 28)`. -/
noncomputable def uSeq (j : ℕ) : ℝ :=
  (dSeq j : ℝ) * (if Even j then 1 else Real.sqrt 28)

lemma uSeq_recurrence (n : ℕ) : uSeq (n + 2) = Real.sqrt 28 * uSeq (n + 1) + uSeq n := by
  unfold uSeq
  have hd : dSeq (n + 2) = dSeq n + (if Even n then 28 else 1) * dSeq (n + 1) := rfl
  rw [hd]
  by_cases hn : Even n
  · have hn1 : ¬ Even (n + 1) := by rwa [Nat.even_add_one, not_not]
    have hn2 : Even (n + 2) := by
      rcases hn with ⟨k, rfl⟩
      exact ⟨k + 1, by omega⟩
    simp only [hn, hn1, hn2, ↓reduceIte, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat]
    have h28 := sq_sqrt_28
    nlinarith
  · have hn1 : Even (n + 1) := by rwa [Nat.even_add_one]
    have hn2 : ¬ Even (n + 2) := by
      intro h
      rw [Nat.even_add_one, Nat.even_add_one, not_not] at h
      exact hn h
    simp only [hn, hn1, hn2, ↓reduceIte, Nat.cast_add, Nat.cast_mul, Nat.cast_one]
    ring

/-- Exact Binet closed form `u_j = (Q_28^{j+1} - (-Q_28^{-1})^{j+1}) / (4 sqrt 2)`. -/
theorem uSeq_eq_binet :
    ∀ j : ℕ, uSeq j = ((QParam 28) ^ (j + 1) - (-(QParam 28)⁻¹) ^ (j + 1)) / (4 * Real.sqrt 2) := by
  have hden : (4 * Real.sqrt 2 : ℝ) ≠ 0 := by positivity
  have hQ2 := QParam_28_sq
  have hT2 := neg_QParam_28_inv_sq
  intro j
  induction j using Nat.strong_induction_on with
  | h j ih =>
    match j with
    | 0 =>
      have h0 : Even (0 : ℕ) := ⟨0, rfl⟩
      simp only [uSeq, dSeq, h0, ↓reduceIte, Nat.cast_one, mul_one, zero_add, pow_one, sub_neg_eq_add]
      rw [QParam_28_add_inv, div_self hden]
    | 1 =>
      have h1 : ¬ Even (1 : ℕ) := by decide
      simp only [uSeq, dSeq, h1, ↓reduceIte, Nat.cast_one, one_mul]
      have hfact : (QParam 28) ^ 2 - (-(QParam 28)⁻¹) ^ 2 =
          (QParam 28 - (QParam 28)⁻¹) * (QParam 28 + (QParam 28)⁻¹) := by ring
      rw [show (1 + 1 : ℕ) = 2 from rfl, hfact, QParam_28_sub_inv, QParam_28_add_inv,
        mul_div_cancel_right₀ _ hden]
    | n + 2 =>
      rw [uSeq_recurrence, ih (n + 1) (by omega), ih n (by omega)]
      have hQp : (QParam 28) ^ (n + 3) = (QParam 28) ^ 2 * (QParam 28) ^ (n + 1) := by ring
      have hTp : (-(QParam 28)⁻¹) ^ (n + 3) = (-(QParam 28)⁻¹) ^ 2 * (-(QParam 28)⁻¹) ^ (n + 1) := by ring
      rw [hQp, hTp, hQ2, hT2]
      field_simp [hden]
      ring

lemma dSeq_even_eq (t : ℕ) :
    (dSeq (2 * t) : ℝ) = ((QParam 28) ^ (2 * t + 1) + ((QParam 28)⁻¹) ^ (2 * t + 1)) / (4 * Real.sqrt 2) := by
  have hev : Even (2 * t) := ⟨t, by omega⟩
  have h := uSeq_eq_binet (2 * t)
  simp only [uSeq, hev, ↓reduceIte, mul_one] at h
  rw [h]
  have hneg : (-(QParam 28)⁻¹) ^ (2 * t + 1) = -(((QParam 28)⁻¹) ^ (2 * t + 1)) := by
    rw [neg_pow, Odd.neg_one_pow ⟨t, by omega⟩]
    ring
  rw [hneg]
  ring

lemma eight_mul_dSeq_odd_eq (t : ℕ) :
    (8 * dSeq (2 * t + 1) : ℝ) =
      (4 / Real.sqrt 7) * (((QParam 28) ^ (2 * t + 2) - ((QParam 28)⁻¹) ^ (2 * t + 2)) / (4 * Real.sqrt 2)) := by
  have hodd : ¬ Even (2 * t + 1) := by
    rw [Nat.even_add_one, not_not]
    exact ⟨t, by omega⟩
  have h := uSeq_eq_binet (2 * t + 1)
  simp only [uSeq, hodd, ↓reduceIte] at h
  have hneg : (-(QParam 28)⁻¹) ^ (2 * t + 2) = ((QParam 28)⁻¹) ^ (2 * t + 2) := by
    rw [neg_pow, Even.neg_one_pow ⟨t + 1, by omega⟩, one_mul]
  rw [hneg] at h
  have h28 : Real.sqrt 28 = 2 * Real.sqrt 7 := sqrt_28_eq
  have h7ne : Real.sqrt 7 ≠ 0 := ne_of_gt sqrt_seven_pos
  rw [h28] at h
  have hmul : (8 * (dSeq (2 * t + 1) : ℝ)) = (4 / Real.sqrt 7) * ((dSeq (2 * t + 1) : ℝ) * (2 * Real.sqrt 7)) := by
    field_simp [h7ne]
    ring
  rw [hmul, h]

lemma even_binet_sum_identity (k : ℕ) :
    ((QParam 28) ^ 2 - 1) *
        ∑ t ∈ Finset.range (k + 1), ((QParam 28) ^ (2 * t + 1) + ((QParam 28)⁻¹) ^ (2 * t + 1)) =
      (QParam 28) ^ (2 * k + 3) - ((QParam 28)⁻¹) ^ (2 * k + 1) := by
  have hQne : QParam 28 ≠ 0 := ne_of_gt QParam_28_pos
  have hQinv : QParam 28 * (QParam 28)⁻¹ = 1 := mul_inv_cancel₀ hQne
  induction k with
  | zero =>
    simp only [Finset.sum_range_one, mul_zero, zero_add, pow_one]
    have hq2inv : (QParam 28) ^ 2 * (QParam 28)⁻¹ = QParam 28 := by
      calc (QParam 28) ^ 2 * (QParam 28)⁻¹ = QParam 28 * (QParam 28 * (QParam 28)⁻¹) := by ring
        _ = QParam 28 := by rw [hQinv, mul_one]
    linear_combination hq2inv
  | succ k ih =>
    rw [Finset.sum_range_succ, mul_add, ih]
    have hstep : (QParam 28) ^ 2 * ((QParam 28)⁻¹) ^ (2 * (k + 1) + 1) = ((QParam 28)⁻¹) ^ (2 * k + 1) := by
      have hpow : ((QParam 28)⁻¹) ^ (2 * (k + 1) + 1) = ((QParam 28)⁻¹) ^ 2 * ((QParam 28)⁻¹) ^ (2 * k + 1) := by ring
      rw [hpow]
      have hq2 : (QParam 28) ^ 2 * ((QParam 28)⁻¹) ^ 2 = 1 := by
        rw [← mul_pow, hQinv, one_pow]
      calc (QParam 28) ^ 2 * (((QParam 28)⁻¹) ^ 2 * ((QParam 28)⁻¹) ^ (2 * k + 1))
          = ((QParam 28) ^ 2 * ((QParam 28)⁻¹) ^ 2) * ((QParam 28)⁻¹) ^ (2 * k + 1) := by ring
        _ = ((QParam 28)⁻¹) ^ (2 * k + 1) := by rw [hq2, one_mul]
    linear_combination hstep

lemma odd_binet_sum_le (r : ℕ) :
    ((QParam 28) ^ 2 - 1) *
        ∑ t ∈ Finset.range r, ((QParam 28) ^ (2 * t + 2) - ((QParam 28)⁻¹) ^ (2 * t + 2)) ≤
      (QParam 28) ^ (2 * r + 2) := by
  have hQgt : 1 < QParam 28 := by linarith [QParam_28_gt]
  have hQ2_pos : 0 < (QParam 28) ^ 2 - 1 := by nlinarith
  have hgeom : ((QParam 28) ^ 2 - 1) * ∑ t ∈ Finset.range r, (QParam 28) ^ (2 * t + 2) =
      (QParam 28) ^ (2 * r + 2) - (QParam 28) ^ 2 := by
    induction r with
    | zero => simp
    | succ k ih =>
      rw [Finset.sum_range_succ, mul_add, ih]
      ring
  have hterm : ∑ t ∈ Finset.range r, ((QParam 28) ^ (2 * t + 2) - ((QParam 28)⁻¹) ^ (2 * t + 2)) ≤
      ∑ t ∈ Finset.range r, (QParam 28) ^ (2 * t + 2) := by
    apply Finset.sum_le_sum
    intro t _
    have hpos : 0 ≤ ((QParam 28)⁻¹) ^ (2 * t + 2) := by positivity
    linarith
  have hQsq : 0 ≤ (QParam 28) ^ 2 := by positivity
  nlinarith

lemma expSpan_even_split (r : ℕ) :
    (expSpan (2 * r) : ℝ) =
      (∑ t ∈ Finset.range r, (dSeq (2 * t) : ℝ)) +
        ∑ t ∈ Finset.range r, (8 * dSeq (2 * t + 1) : ℝ) := by
  unfold expSpan
  induction r with
  | zero => simp
  | succ k ih =>
    have h2 : 2 * (k + 1) = (2 * k + 1) + 1 := by omega
    rw [h2, Finset.sum_range_succ, Finset.sum_range_succ]
    have hev : Even (2 * k) := ⟨k, by omega⟩
    have hodd : ¬ Even (2 * k + 1) := by
      rw [Nat.even_add_one, not_not]
      exact hev
    simp only [hev, hodd, ↓reduceIte, one_mul, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat]
    rw [ih, Finset.sum_range_succ, Finset.sum_range_succ]
    ring

lemma expSpan_odd_split (r : ℕ) :
    (expSpan (2 * r + 1) : ℝ) =
      (∑ t ∈ Finset.range (r + 1), (dSeq (2 * t) : ℝ)) +
        ∑ t ∈ Finset.range r, (8 * dSeq (2 * t + 1) : ℝ) := by
  unfold expSpan
  rw [Finset.sum_range_succ]
  have hev : Even (2 * r) := ⟨r, by omega⟩
  simp only [hev, ↓reduceIte, one_mul, Nat.cast_add]
  have h := expSpan_even_split r
  unfold expSpan at h
  rw [h, Finset.sum_range_succ]
  ring

lemma eCap_const_even :
    (QParam 28 + (4 / Real.sqrt 7) * (QParam 28) ^ 2) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) < eCap := by
  unfold eCap
  have hQlo := QParam_28_gt
  have hQhi := QParam_28_lt
  have h7lo := sqrt7_gt
  have h2lo := sqrt2_gt
  have h7pos := sqrt_seven_pos
  have h2pos := sqrt_two_pos
  have hden_pos : 0 < ((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2) :=
    mul_pos (by nlinarith) (by positivity)
  rw [div_lt_iff₀ hden_pos]
  have h47 : 4 / Real.sqrt 7 < (1511858 : ℝ) / 10 ^ 6 := by
    rw [div_lt_iff₀ h7pos]
    linarith
  have hQsq_lo : ((547417843 : ℝ) / 10 ^ 8) ^ 2 < (QParam 28) ^ 2 := by nlinarith
  have hQsq_hi : (QParam 28) ^ 2 < ((547417844 : ℝ) / 10 ^ 8) ^ 2 := by nlinarith
  nlinarith

lemma eCap_const_odd :
    ((QParam 28) ^ 2 + (4 / Real.sqrt 7) * QParam 28) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) < eCap := by
  have hQgt : 1 < QParam 28 := by linarith [QParam_28_gt]
  have h47gt : 1 < 4 / Real.sqrt 7 := by
    rw [one_lt_div sqrt_seven_pos]
    linarith [sqrt7_lt]
  have hden_pos : 0 < ((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2) :=
    mul_pos (by nlinarith) (by positivity)
  have hlt : ((QParam 28) ^ 2 + (4 / Real.sqrt 7) * QParam 28) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) <
      (QParam 28 + (4 / Real.sqrt 7) * (QParam 28) ^ 2) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) := by
    apply div_lt_div_of_pos_right _ hden_pos
    have hdiff : (4 / Real.sqrt 7 - 1) * (QParam 28 - 1) * QParam 28 > 0 := by
      have hQpos := QParam_28_pos
      positivity
    nlinarith
  exact lt_trans hlt eCap_const_even

lemma sum_dSeq_even_lt (k : ℕ) :
    ∑ t ∈ Finset.range (k + 1), (dSeq (2 * t) : ℝ) <
      (QParam 28) ^ (2 * k + 3) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) := by
  have hQpos : 0 < QParam 28 := QParam_28_pos
  have hQgt : 1 < QParam 28 := by linarith [QParam_28_gt]
  have h42_pos : 0 < 4 * Real.sqrt 2 := by positivity
  have hden_pos : 0 < ((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2) := mul_pos (by nlinarith) h42_pos
  have hrew : ∑ t ∈ Finset.range (k + 1), (dSeq (2 * t) : ℝ) =
      (∑ t ∈ Finset.range (k + 1), ((QParam 28) ^ (2 * t + 1) + ((QParam 28)⁻¹) ^ (2 * t + 1))) /
        (4 * Real.sqrt 2) := by
    rw [Finset.sum_div]
    exact Finset.sum_congr rfl fun t _ => dSeq_even_eq t
  rw [hrew, div_lt_div_iff₀ h42_pos hden_pos]
  have hid := even_binet_sum_identity k
  have hpos_inv : 0 < ((QParam 28)⁻¹) ^ (2 * k + 1) := by positivity
  nlinarith

lemma sum_eight_dSeq_odd_le (r : ℕ) :
    ∑ t ∈ Finset.range r, (8 * dSeq (2 * t + 1) : ℝ) ≤
      (4 / Real.sqrt 7) * (QParam 28) ^ (2 * r + 2) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) := by
  have hQgt : 1 < QParam 28 := by linarith [QParam_28_gt]
  have h42_pos : 0 < 4 * Real.sqrt 2 := by positivity
  have hden_pos : 0 < ((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2) := mul_pos (by nlinarith) h42_pos
  have h47_pos : 0 < 4 / Real.sqrt 7 := div_pos (by norm_num) sqrt_seven_pos
  have hrew : ∑ t ∈ Finset.range r, (8 * dSeq (2 * t + 1) : ℝ) =
      (4 / Real.sqrt 7) *
        ((∑ t ∈ Finset.range r, ((QParam 28) ^ (2 * t + 2) - ((QParam 28)⁻¹) ^ (2 * t + 2))) /
          (4 * Real.sqrt 2)) := by
    rw [Finset.sum_div, Finset.mul_sum]
    exact Finset.sum_congr rfl fun t _ => eight_mul_dSeq_odd_eq t
  rw [hrew]
  have hle := odd_binet_sum_le r
  have hsub : (∑ t ∈ Finset.range r, ((QParam 28) ^ (2 * t + 2) - ((QParam 28)⁻¹) ^ (2 * t + 2))) /
        (4 * Real.sqrt 2) ≤
      (QParam 28) ^ (2 * r + 2) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) := by
    rw [div_le_div_iff₀ h42_pos hden_pos]
    nlinarith
  simpa [mul_div_assoc] using mul_le_mul_of_nonneg_left hsub (le_of_lt h47_pos)

/-- Unconditional all-`m` coordinate exponent span bound (W20-07 Lemma 3 Part 4):
    `expSpan m < (31 / 100) * (QParam 28)^m` for every `m >= 1`. -/
theorem expSpan_lt_eCap_mul_Q_pow : ∀ m : ℕ, 1 ≤ m → (expSpan m : ℝ) < eCap * (QParam 28) ^ m := by
  intro m hm
  have hQpos : 0 < QParam 28 := QParam_28_pos
  rcases Nat.even_or_odd m with ⟨r, rfl⟩ | ⟨r, rfl⟩
  · obtain ⟨k, rfl⟩ : ∃ k, r = k + 1 := ⟨r - 1, by omega⟩
    have h2eq : (k + 1) + (k + 1) = 2 * (k + 1) := by omega
    rw [h2eq, expSpan_even_split]
    have hsum_e := sum_dSeq_even_lt k
    have hsum_o := sum_eight_dSeq_odd_le (k + 1)
    have hpow1 : (QParam 28) ^ (2 * k + 3) = QParam 28 * (QParam 28) ^ (2 * (k + 1)) := by ring
    have hpow2 : (QParam 28) ^ (2 * (k + 1) + 2) = (QParam 28) ^ 2 * (QParam 28) ^ (2 * (k + 1)) := by ring
    have hcomb : (∑ t ∈ Finset.range (k + 1), (dSeq (2 * t) : ℝ)) +
        ∑ t ∈ Finset.range (k + 1), (8 * dSeq (2 * t + 1) : ℝ) <
        ((QParam 28 + (4 / Real.sqrt 7) * (QParam 28) ^ 2) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2))) *
          (QParam 28) ^ (2 * (k + 1)) := by
      have hsum_eq : (QParam 28) ^ (2 * k + 3) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) +
          (4 / Real.sqrt 7) * (QParam 28) ^ (2 * (k + 1) + 2) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) =
          ((QParam 28 + (4 / Real.sqrt 7) * (QParam 28) ^ 2) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2))) *
            (QParam 28) ^ (2 * (k + 1)) := by
        rw [hpow1, hpow2]
        ring
      linarith
    exact lt_trans hcomb (mul_lt_mul_of_pos_right eCap_const_even (by positivity))
  · rw [expSpan_odd_split]
    have hsum_e := sum_dSeq_even_lt r
    have hsum_o := sum_eight_dSeq_odd_le r
    have hpow1 : (QParam 28) ^ (2 * r + 3) = (QParam 28) ^ 2 * (QParam 28) ^ (2 * r + 1) := by ring
    have hpow2 : (QParam 28) ^ (2 * r + 2) = QParam 28 * (QParam 28) ^ (2 * r + 1) := by ring
    have hcomb : (∑ t ∈ Finset.range (r + 1), (dSeq (2 * t) : ℝ)) +
        ∑ t ∈ Finset.range r, (8 * dSeq (2 * t + 1) : ℝ) <
        (((QParam 28) ^ 2 + (4 / Real.sqrt 7) * QParam 28) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2))) *
          (QParam 28) ^ (2 * r + 1) := by
      have hsum_eq : (QParam 28) ^ (2 * r + 3) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) +
          (4 / Real.sqrt 7) * (QParam 28) ^ (2 * r + 2) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2)) =
          (((QParam 28) ^ 2 + (4 / Real.sqrt 7) * QParam 28) / (((QParam 28) ^ 2 - 1) * (4 * Real.sqrt 2))) *
            (QParam 28) ^ (2 * r + 1) := by
        rw [hpow1, hpow2]
        ring
      linarith
    exact lt_trans hcomb (mul_lt_mul_of_pos_right eCap_const_odd (by positivity))

/-!
## 5. Balanced 4D Block Decomposition, Probe Count, Shift Lists, and All-Size `< 17` Bound
-/

/-- Base bit-length `k0(m) = 4 m + 4 ceil(m x_28)` of the `U = 28` four-coordinate construction. -/
noncomputable def k0 (m : ℕ) : ℕ := 4 * m + 4 * Nat.ceil ((m : ℝ) * xParam 28)

/-- Balanced 4D split of excess bits `Delta` across the four coordinates. -/
def deltaPart (Δ : ℕ) (t : Fin 4) : ℕ := Δ / 4 + if t.val < Δ % 4 then 1 else 0

/-- Exact 4D Lagrange interpolation probe count `M' = prod_{t=0}^3 (2 G_t - 1 + 2 R_m)`. -/
noncomputable def probeCount (m Δ : ℕ) : ℕ :=
  ∏ t : Fin 4, (2 * 2 ^ (Nat.ceil ((m : ℝ) * xParam 28) + deltaPart Δ t) - 1 + 2 * expSpan m)

/-- Exact common shift list length `L_0` for half-bit binning (`M_bin = 2`, `m_L = 3`):
    `12 m 2^{j/2}` for even `j`, `17 m 2^{(j-1)/2}` for odd `j`. -/
def shiftListLen (m j : ℕ) : ℕ :=
  if Even j then 12 * m * 2 ^ (j / 2) else 17 * m * 2 ^ (j / 2)

lemma ceil_one_mul_x28 : Nat.ceil ((1 : ℝ) * xParam 28) = 3 := by
  rw [one_mul]
  apply le_antisymm
  · exact Nat.ceil_le.mpr (by norm_num; linarith [xParam_28_lt_three])
  · by_contra h
    push Not at h
    have hle : xParam 28 ≤ (2 : ℝ) := by
      have hc : xParam 28 ≤ (Nat.ceil (xParam 28) : ℝ) := Nat.le_ceil _
      have h2 : Nat.ceil (xParam 28) ≤ 2 := by omega
      have h2r : (Nat.ceil (xParam 28) : ℝ) ≤ 2 := by exact_mod_cast h2
      linarith
    linarith [xParam_28_gt_two]

lemma k0_one : k0 1 = 16 := by
  unfold k0
  rw [Nat.cast_one, ceil_one_mul_x28]

lemma ceil_step_bounds (m : ℕ) :
    Nat.ceil ((m : ℝ) * xParam 28) + 2 ≤ Nat.ceil (((m + 1 : ℕ) : ℝ) * xParam 28) ∧
    Nat.ceil (((m + 1 : ℕ) : ℝ) * xParam 28) ≤ Nat.ceil ((m : ℝ) * xParam 28) + 3 := by
  have hgt := xParam_28_gt_two
  have hlt := xParam_28_lt_three
  have hmul : ((m + 1 : ℕ) : ℝ) * xParam 28 = (m : ℝ) * xParam 28 + xParam 28 := by
    push_cast
    ring
  constructor
  · by_contra h
    push Not at h
    have hle : Nat.ceil (((m + 1 : ℕ) : ℝ) * xParam 28) ≤ Nat.ceil ((m : ℝ) * xParam 28) + 1 := by omega
    have h1 : ((m + 1 : ℕ) : ℝ) * xParam 28 ≤ (Nat.ceil (((m + 1 : ℕ) : ℝ) * xParam 28) : ℝ) :=
      Nat.le_ceil _
    have h2 : (Nat.ceil (((m + 1 : ℕ) : ℝ) * xParam 28) : ℝ) ≤ (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) + 1 := by
      exact_mod_cast hle
    have h3 : (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) < (m : ℝ) * xParam 28 + 1 := by
      have hm0 : 0 ≤ (m : ℝ) * xParam 28 := by positivity
      exact Nat.ceil_lt_add_one hm0
    linarith
  · apply Nat.ceil_le.mpr
    have h1 : (m : ℝ) * xParam 28 ≤ (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) := Nat.le_ceil _
    push_cast
    linarith

lemma k0_step_bounds (m : ℕ) : k0 m + 12 ≤ k0 (m + 1) ∧ k0 (m + 1) ≤ k0 m + 16 := by
  unfold k0
  have ⟨hlo, hhi⟩ := ceil_step_bounds m
  omega

/-- Every integer `k >= 22` admits an exact decomposition `k = k0 m + Delta` with `m >= 1`
    and `6 <= Delta <= 21` (zero padding bits needed). -/
theorem exists_block_decomp (k : ℕ) (hk : 22 ≤ k) :
    ∃ m Δ : ℕ, 1 ≤ m ∧ 6 ≤ Δ ∧ Δ ≤ 21 ∧ k = k0 m + Δ := by
  have hge : ∀ n : ℕ, 4 * n ≤ k0 n := fun n => by unfold k0; omega
  have hbase : k0 1 + 6 ≤ k := by rw [k0_one]; omega
  -- Strong upward search: start from m = 1 and advance while k0 (m + 1) + 6 <= k.
  suffices ∀ m : ℕ, 1 ≤ m → k0 m + 6 ≤ k →
      ∃ m' Δ : ℕ, 1 ≤ m' ∧ 6 ≤ Δ ∧ Δ ≤ 21 ∧ k = k0 m' + Δ from
    this 1 le_rfl hbase
  intro m hm hle
  -- Bound the remaining steps by `k - k0 m` using strong induction on `d = k - k0 m`.
  generalize hd : k - k0 m = d
  induction d using Nat.strong_induction_on generalizing m with
  | h d ih =>
    by_cases hnext : k0 (m + 1) + 6 ≤ k
    · have ⟨hstep_lo, _⟩ := k0_step_bounds m
      have hlt_d : k - k0 (m + 1) < d := by omega
      exact ih (k - k0 (m + 1)) hlt_d (m + 1) (by omega) hnext rfl
    · have ⟨_, hstep_hi⟩ := k0_step_bounds m
      refine ⟨m, k - k0 m, hm, by omega, by omega, by omega⟩

lemma sum_deltaPart (Δ : ℕ) : ∑ t : Fin 4, deltaPart Δ t = Δ := by
  simp only [deltaPart, Fin.sum_univ_four, Fin.val_zero, Fin.val_one, Fin.val_two]
  have h3 : (3 : Fin 4).val = 3 := rfl
  rw [h3]
  have hdiv : 4 * (Δ / 4) + Δ % 4 = Δ := Nat.div_add_mod Δ 4
  have hmod : Δ % 4 = 0 ∨ Δ % 4 = 1 ∨ Δ % 4 = 2 ∨ Δ % 4 = 3 := by omega
  rcases hmod with h | h | h | h <;> simp [h] <;> omega

lemma shiftListLen_pos {m : ℕ} (hm : 1 ≤ m) (j : ℕ) : 0 < shiftListLen m j := by
  unfold shiftListLen
  split_ifs <;> positivity

lemma probeCount_pos {m : ℕ} (hm : 1 ≤ m) (Δ : ℕ) : 0 < probeCount m Δ := by
  unfold probeCount
  apply Finset.prod_pos
  intro t _
  have he : 0 < expSpan m := expSpan_pos hm
  omega

/-- Exact shift-list logarithmic bound (Lemma 6, half-bit binning `M_bin = 2`, `m_L = 3`):
    `log_2(L_0) <= (j - 1) / 2 + log_2 17 + log_2 m` for both even and odd `j`. -/
theorem logb_shiftListLen_le {m : ℕ} (hm : 1 ≤ m) (j : ℕ) :
    Real.logb 2 (shiftListLen m j : ℝ) ≤ ((j : ℝ) - 1) / 2 + Real.logb 2 17 + Real.logb 2 (m : ℝ) := by
  have hm_pos : (0 : ℝ) < (m : ℝ) := by exact_mod_cast hm
  have hl2_pos : 0 < Real.log 2 := by linarith [log_two_gt]
  have hl2_ne : Real.log 2 ≠ 0 := ne_of_gt hl2_pos
  unfold shiftListLen Real.logb
  split_ifs with hj
  · rcases hj with ⟨q, hq⟩
    have hjq : j / 2 = q := by omega
    have hjr : (j : ℝ) = 2 * (q : ℝ) := by exact_mod_cast (by omega : j = 2 * q)
    rw [hjq]
    push_cast
    rw [Real.log_mul (by positivity) (by positivity), Real.log_mul (by norm_num) (ne_of_gt hm_pos),
      Real.log_pow]
    -- Show `log 12 <= -1/2 * log 2 + log 17`, i.e., `log 288 < log 289` since `2 * 12^2 = 288 < 289 = 17^2`.
    have h288 : Real.log (288 : ℝ) ≤ Real.log (289 : ℝ) := Real.log_le_log (by norm_num) (by norm_num)
    have hl288 : Real.log (288 : ℝ) = Real.log 2 + 2 * Real.log 12 := by
      have h : (288 : ℝ) = 2 * (12 : ℝ) ^ 2 := by norm_num
      rw [h, Real.log_mul (by norm_num) (by norm_num), Real.log_pow]
      norm_num
    have hl289 : Real.log (289 : ℝ) = 2 * Real.log 17 := by
      have h : (289 : ℝ) = (17 : ℝ) ^ 2 := by norm_num
      rw [h, Real.log_pow]
      norm_num
    have h12 : Real.log 12 ≤ Real.log 17 - Real.log 2 / 2 := by linarith
    rw [hjr]
    field_simp [hl2_ne]
    nlinarith
  · have hodd : Odd j := Nat.not_even_iff_odd.mp hj
    rcases hodd with ⟨q, hq⟩
    have hjq : j / 2 = q := by omega
    have hjr : (j : ℝ) = 2 * (q : ℝ) + 1 := by exact_mod_cast (by omega : j = 2 * q + 1)
    rw [hjq]
    push_cast
    rw [Real.log_mul (by positivity) (by positivity), Real.log_mul (by norm_num) (ne_of_gt hm_pos),
      Real.log_pow, hjr]
    field_simp [hl2_ne]
    ring_nf
    exact le_rfl

/-- Unconditional 4D Lagrange probe count bound from `expSpan_lt_eCap_mul_Q_pow`:
    `log_2(M') <= h + 4 + (eCap / ln 2) * sum_t 2^{-Delta_t}` where `h = 4 ceil(m x_28) + Delta`. -/
theorem logb_probeCount_le {m : ℕ} (hm : 1 ≤ m) (Δ : ℕ) :
    Real.logb 2 (probeCount m Δ : ℝ) ≤
      (4 * Nat.ceil ((m : ℝ) * xParam 28) + Δ : ℝ) + 4 +
        (eCap / Real.log 2) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹ := by
  have hl2_pos : 0 < Real.log 2 := by linarith [log_two_gt]
  have hl2_ne : Real.log 2 ≠ 0 := ne_of_gt hl2_pos
  have hQpow : (QParam 28) ^ m ≤ (2 : ℝ) ^ (Nat.ceil ((m : ℝ) * xParam 28)) := by
    have hbase : (2 : ℝ) ^ (xParam 28) = QParam 28 :=
      Real.rpow_logb (by norm_num) (by norm_num) QParam_28_pos
    have hpow_r : (QParam 28) ^ m = (2 : ℝ) ^ ((m : ℝ) * xParam 28) := by
      rw [← hbase, ← Real.rpow_natCast, ← Real.rpow_mul (by norm_num), mul_comm]
    rw [hpow_r, ← Real.rpow_natCast]
    exact Real.rpow_le_rpow_of_exponent_le (by norm_num) (Nat.le_ceil _)
  have hexp : (expSpan m : ℝ) < eCap * (QParam 28) ^ m := expSpan_lt_eCap_mul_Q_pow m hm
  have hfactor : ∀ t : Fin 4,
      Real.log ((2 * 2 ^ (Nat.ceil ((m : ℝ) * xParam 28) + deltaPart Δ t) - 1 + 2 * expSpan m : ℕ) : ℝ) ≤
        ((Nat.ceil ((m : ℝ) * xParam 28) + deltaPart Δ t : ℕ) + 1 : ℝ) * Real.log 2 +
          eCap * ((2 : ℝ) ^ deltaPart Δ t)⁻¹ := by
    intro t
    set ht : ℕ := Nat.ceil ((m : ℝ) * xParam 28) + deltaPart Δ t
    have hpos_nat : 0 < 2 * 2 ^ ht - 1 + 2 * expSpan m := by
      have he := expSpan_pos hm
      omega
    have hpos_r : (0 : ℝ) < ((2 * 2 ^ ht - 1 + 2 * expSpan m : ℕ) : ℝ) := by exact_mod_cast hpos_nat
    have hnat_le : 2 * 2 ^ ht - 1 + 2 * expSpan m ≤ 2 * 2 ^ ht + 2 * expSpan m := by omega
    have hr_le : ((2 * 2 ^ ht - 1 + 2 * expSpan m : ℕ) : ℝ) ≤ 2 * (2 : ℝ) ^ ht + 2 * (expSpan m : ℝ) := by
      exact_mod_cast hnat_le
    have hQ_le : (QParam 28) ^ m ≤ (2 : ℝ) ^ ht * ((2 : ℝ) ^ deltaPart Δ t)⁻¹ := by
      have hsplit : (2 : ℝ) ^ ht = (2 : ℝ) ^ (Nat.ceil ((m : ℝ) * xParam 28)) * (2 : ℝ) ^ (deltaPart Δ t) := by
        dsimp [ht]
        rw [pow_add]
      rw [hsplit, mul_assoc, mul_inv_cancel₀ (by positivity), mul_one]
      exact hQpow
    have hprod_le : 2 * (2 : ℝ) ^ ht + 2 * (expSpan m : ℝ) ≤
        (2 : ℝ) ^ (ht + 1) * (1 + eCap * ((2 : ℝ) ^ deltaPart Δ t)⁻¹) := by
      have hecap_pos : (0 : ℝ) < eCap := by unfold eCap; norm_num
      have h1 : (expSpan m : ℝ) ≤ eCap * ((2 : ℝ) ^ ht * ((2 : ℝ) ^ deltaPart Δ t)⁻¹) :=
        le_trans (le_of_lt hexp) (mul_le_mul_of_nonneg_left hQ_le (le_of_lt hecap_pos))
      have hpow1 : (2 : ℝ) ^ (ht + 1) = 2 * (2 : ℝ) ^ ht := by ring
      rw [hpow1]
      nlinarith
    have hlog1 : Real.log ((2 * 2 ^ ht - 1 + 2 * expSpan m : ℕ) : ℝ) ≤
        Real.log ((2 : ℝ) ^ (ht + 1) * (1 + eCap * ((2 : ℝ) ^ deltaPart Δ t)⁻¹)) :=
      Real.log_le_log hpos_r (le_trans hr_le hprod_le)
    have harg_pos : 0 < 1 + eCap * ((2 : ℝ) ^ deltaPart Δ t)⁻¹ := by
      unfold eCap
      positivity
    rw [Real.log_mul (by positivity) (ne_of_gt harg_pos), Real.log_pow] at hlog1
    have hlog_lin : Real.log (1 + eCap * ((2 : ℝ) ^ deltaPart Δ t)⁻¹) ≤
        eCap * ((2 : ℝ) ^ deltaPart Δ t)⁻¹ := by
      have h := Real.log_le_sub_one_of_pos harg_pos
      linarith
    push_cast at hlog1 ⊢
    linarith
  unfold probeCount Real.logb
  rw [Nat.cast_prod, Real.log_prod]
  · have hsum_le : ∑ t : Fin 4,
        Real.log ((2 * 2 ^ (Nat.ceil ((m : ℝ) * xParam 28) + deltaPart Δ t) - 1 + 2 * expSpan m : ℕ) : ℝ) ≤
        ∑ t : Fin 4, (((Nat.ceil ((m : ℝ) * xParam 28) + deltaPart Δ t : ℕ) + 1 : ℝ) * Real.log 2 +
          eCap * ((2 : ℝ) ^ deltaPart Δ t)⁻¹) :=
      Finset.sum_le_sum fun t _ => hfactor t
    have hsum_eval : ∑ t : Fin 4, (((Nat.ceil ((m : ℝ) * xParam 28) + deltaPart Δ t : ℕ) + 1 : ℝ) * Real.log 2 +
          eCap * ((2 : ℝ) ^ deltaPart Δ t)⁻¹) =
        ((4 * Nat.ceil ((m : ℝ) * xParam 28) + Δ : ℝ) + 4) * Real.log 2 +
          eCap * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹ := by
      rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum]
      congr 1
      · congr 1
        have hsd : ∑ t : Fin 4, (deltaPart Δ t : ℝ) = (Δ : ℝ) := by
          exact_mod_cast sum_deltaPart Δ
        simp only [Nat.cast_add, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ,
          Fintype.card_fin, nsmul_eq_mul]
        rw [hsd]
        norm_num
    rw [div_le_iff₀ hl2_pos]
    have hrew : ((4 * (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) + (Δ : ℝ)) + 4 +
        (eCap / Real.log 2) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) * Real.log 2 =
        ((4 * (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) + (Δ : ℝ)) + 4) * Real.log 2 +
          eCap * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹ := by
      field_simp [hl2_ne]
    linarith
  · intro t _
    have hpos_nat : 0 < 2 * 2 ^ (Nat.ceil ((m : ℝ) * xParam 28) + deltaPart Δ t) - 1 + 2 * expSpan m := by
      have he := expSpan_pos hm
      omega
    exact ne_of_gt (by exact_mod_cast hpos_nat)

/-- Exact leading-slope linear cancellation identity:
    `2 b + (1 + sqrt 2) (h + b p0) - betaSlope 28 p0 * (b + h) = (1 + sqrt 2 - betaSlope 28 p0) * (4 fr + Delta)`. -/
theorem slope_linear_cancellation (m Δ : ℕ) :
    let b : ℝ := 4 * (m : ℝ)
    let fr : ℝ := (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) - (m : ℝ) * xParam 28
    let h : ℝ := 4 * (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) + (Δ : ℝ)
    2 * b + (1 + Real.sqrt 2) * (h + b * p0) - betaSlope 28 p0 * (b + h) =
      (1 + Real.sqrt 2 - betaSlope 28 p0) * (4 * fr + (Δ : ℝ)) := by
  intro b fr h
  have h1px_ne : 1 + xParam 28 ≠ 0 := by linarith [xParam_28_gt_two]
  have hbeta_eq : betaSlope 28 p0 * (1 + xParam 28) = 2 + (1 + Real.sqrt 2) * (xParam 28 + p0) := by
    unfold betaSlope
    field_simp [h1px_ne]
  have hh_eq : h = b * xParam 28 + (4 * fr + (Δ : ℝ)) := by
    dsimp [b, fr, h]
    ring
  rw [hh_eq]
  linear_combination -b * hbeta_eq

/-- Uniform logarithmic ratio bound for `k = k0 m + Delta` (`m >= 1`, `6 <= Delta`):
    `(1 + c/2) log_2 m + c log_2(4m + 1) <= (1 + 3c/2) log_2 k - 2 - c - (1 + 3c/2) log_2(1 + x_28)`. -/
theorem log_terms_le {m Δ : ℕ} (hm : 1 ≤ m) (hΔ : 6 ≤ Δ) :
    (1 + cConst / 2) * Real.logb 2 (m : ℝ) + cConst * Real.logb 2 (4 * (m : ℝ) + 1) ≤
      (1 + 3 * cConst / 2) * Real.logb 2 ((k0 m + Δ : ℕ) : ℝ) - 2 - cConst -
        (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28) := by
  have hl2_pos : 0 < Real.log 2 := by linarith [log_two_gt]
  have hl2_ne : Real.log 2 ≠ 0 := ne_of_gt hl2_pos
  have hm_pos : (0 : ℝ) < (m : ℝ) := by exact_mod_cast hm
  have h1px_pos : 0 < 1 + xParam 28 := by linarith [xParam_28_gt_two]
  have hceil : (m : ℝ) * xParam 28 ≤ (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) := Nat.le_ceil _
  have hk_ge : 4 * (m : ℝ) * (1 + xParam 28) + 6 ≤ ((k0 m + Δ : ℕ) : ℝ) := by
    unfold k0
    push_cast
    have hΔr : (6 : ℝ) ≤ (Δ : ℝ) := by exact_mod_cast hΔ
    linarith
  have hk_pos : (0 : ℝ) < ((k0 m + Δ : ℕ) : ℝ) := by nlinarith
  have h1 : 4 * (m : ℝ) * (1 + xParam 28) ≤ ((k0 m + Δ : ℕ) : ℝ) := by linarith
  have h2 : (4 * (m : ℝ) + 1) * (1 + xParam 28) ≤ ((k0 m + Δ : ℕ) : ℝ) := by
    have hxlt : 1 + xParam 28 < 6 := by linarith [xParam_28_lt_three]
    linarith
  have hlog_m : Real.logb 2 (m : ℝ) ≤ Real.logb 2 ((k0 m + Δ : ℕ) : ℝ) - 2 - Real.logb 2 (1 + xParam 28) := by
    unfold Real.logb
    have hle := Real.log_le_log (by positivity) h1
    rw [Real.log_mul (by positivity) (ne_of_gt h1px_pos),
      Real.log_mul (by norm_num) (ne_of_gt hm_pos)] at hle
    have hl4 : Real.log (4 : ℝ) = 2 * Real.log 2 := by
      have h4 : (4 : ℝ) = (2 : ℝ) ^ 2 := by norm_num
      rw [h4, Real.log_pow]
      norm_num
    rw [hl4] at hle
    have hdiv := div_le_div_of_nonneg_right hle (le_of_lt hl2_pos)
    have hrew : (2 * Real.log 2 + Real.log (m : ℝ) + Real.log (1 + xParam 28)) / Real.log 2 =
        2 + Real.log (m : ℝ) / Real.log 2 + Real.log (1 + xParam 28) / Real.log 2 := by
      field_simp [hl2_ne]
    linarith
  have hlog_4m1 : Real.logb 2 (4 * (m : ℝ) + 1) ≤
      Real.logb 2 ((k0 m + Δ : ℕ) : ℝ) - Real.logb 2 (1 + xParam 28) := by
    unfold Real.logb
    have hle := Real.log_le_log (by positivity) h2
    rw [Real.log_mul (by positivity) (ne_of_gt h1px_pos)] at hle
    have hdiv := div_le_div_of_nonneg_right hle (le_of_lt hl2_pos)
    have hrew : (Real.log (4 * (m : ℝ) + 1) + Real.log (1 + xParam 28)) / Real.log 2 =
        Real.log (4 * (m : ℝ) + 1) / Real.log 2 + Real.log (1 + xParam 28) / Real.log 2 := by
      field_simp [hl2_ne]
    linarith
  have hc_pos : 0 < cConst := cConst_pos
  have hc1_pos : 0 < 1 + cConst / 2 := by linarith
  have hm1 := mul_le_mul_of_nonneg_left hlog_m (le_of_lt hc1_pos)
  have hm2 := mul_le_mul_of_nonneg_left hlog_4m1 (le_of_lt hc_pos)
  linarith

/-- Certified additive remainder constant is strictly below `17` for every `6 <= Delta <= 21`. -/
theorem remainder_const_lt_17 (Δ : ℕ) (hlo : 6 ≤ Δ) (hhi : Δ ≤ 21) :
    (1 + Real.sqrt 2 - betaSlope 28 p0) * (4 + (Δ : ℝ)) +
      (1 + Real.sqrt 2) * (4 + (eCap / Real.log 2) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) +
      2 * Real.sqrt 2 +
      (1 + Real.sqrt 2) *
        (Real.logb 2 17 - 2 + (1 / 4 : ℝ) + 4 * cConst -
          (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28)) < 17 := by
  have hs2_lo := sqrt2_gt
  have hs2_hi := sqrt2_lt
  have hbeta_lo := betaSlope_28_p0_gt
  have hl2_lo := log_two_gt
  have hl2_pos : 0 < Real.log 2 := by linarith
  have h17_hi := logb_two_17_lt
  have h1px_lo := logb_two_one_add_x28_gt
  have hs12_pos : 0 < 1 + Real.sqrt 2 := by linarith
  have hs12_hi : 1 + Real.sqrt 2 < (24143 : ℝ) / 10 ^ 4 := by linarith
  have hslope_diff : 1 + Real.sqrt 2 - betaSlope 28 p0 < (9922 : ℝ) / 10 ^ 5 := by linarith
  have hc_lo : (1715728752 : ℝ) / 10 ^ 10 < cConst := by unfold cConst; linarith
  have hc_hi : cConst < (1715728754 : ℝ) / 10 ^ 10 := by unfold cConst; linarith
  have hecap_div : eCap / Real.log 2 < (4473 : ℝ) / 10 ^ 4 := by
    unfold eCap
    rw [div_lt_iff₀ hl2_pos]
    linarith
  have hcommon : 2 * Real.sqrt 2 + (1 + Real.sqrt 2) *
      (Real.logb 2 17 - 2 + (1 / 4 : ℝ) + 4 * cConst -
        (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28)) < (4709 : ℝ) / 10 ^ 3 := by
    have hinner : Real.logb 2 17 - 2 + (1 / 4 : ℝ) + 4 * cConst -
        (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28) < (77881 : ℝ) / 10 ^ 5 := by
      have hprod : (1 + 3 * ((1715728752 : ℝ) / 10 ^ 10) / 2) * ((17876 : ℝ) / 10 ^ 4) <
          (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28) := by nlinarith
      linarith
    nlinarith
  have hsum_nonneg : 0 ≤ ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹ :=
    Finset.sum_nonneg fun _ _ => by positivity
  have hΔ4_pos : 0 < 4 + (Δ : ℝ) := by positivity
  have hmain_bound :
      (1 + Real.sqrt 2 - betaSlope 28 p0) * (4 + (Δ : ℝ)) +
      (1 + Real.sqrt 2) * (4 + (eCap / Real.log 2) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) +
      2 * Real.sqrt 2 +
      (1 + Real.sqrt 2) *
        (Real.logb 2 17 - 2 + (1 / 4 : ℝ) + 4 * cConst -
          (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28)) <
      ((9922 : ℝ) / 10 ^ 5) * (4 + (Δ : ℝ)) +
      ((24143 : ℝ) / 10 ^ 4) * (4 + ((4473 : ℝ) / 10 ^ 4) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) +
      (4709 : ℝ) / 10 ^ 3 := by
    have h1 : (1 + Real.sqrt 2 - betaSlope 28 p0) * (4 + (Δ : ℝ)) <
        ((9922 : ℝ) / 10 ^ 5) * (4 + (Δ : ℝ)) :=
      mul_lt_mul_of_pos_right hslope_diff hΔ4_pos
    have h2 : (eCap / Real.log 2) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹ ≤
        ((4473 : ℝ) / 10 ^ 4) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹ :=
      mul_le_mul_of_nonneg_right (le_of_lt hecap_div) hsum_nonneg
    have h3 : (1 + Real.sqrt 2) * (4 + (eCap / Real.log 2) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) ≤
        ((24143 : ℝ) / 10 ^ 4) * (4 + ((4473 : ℝ) / 10 ^ 4) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) := by
      nlinarith
    linarith
  have hfin : ((9922 : ℝ) / 10 ^ 5) * (4 + (Δ : ℝ)) +
      ((24143 : ℝ) / 10 ^ 4) * (4 + ((4473 : ℝ) / 10 ^ 4) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) +
      (4709 : ℝ) / 10 ^ 3 < 17 := by
    interval_cases Δ <;>
    simp only [deltaPart, Fin.sum_univ_four, Fin.val_zero, Fin.val_one, Fin.val_two] <;>
    norm_num
  linarith

/-!
## 6. Small-`k` Base-Case Envelopes and All-Size `k >= 1` Main Theorems
-/

/-- Single-hub padding envelope at center `O` for `1 <= k <= 21` (W20-07 Proposition 8):
    `(1 + sqrt 2) k <= betaSlope 28 p0 * k + 3`, hence strictly under the `+ 17` envelope. -/
theorem small_k_single_hub_envelope (k : ℕ) (hk1 : 1 ≤ k) (hk21 : k ≤ 21) :
    (1 + Real.sqrt 2) * (k : ℝ) ≤
      betaSlope 28 p0 * (k : ℝ) + logCoeff * Real.logb 2 (k : ℝ) + 17 := by
  have hk_ge1 : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk1
  have hk_le21 : (k : ℝ) ≤ 21 := by exact_mod_cast hk21
  have hlog_nonneg : 0 ≤ Real.logb 2 (k : ℝ) := by
    unfold Real.logb
    exact div_nonneg (Real.log_nonneg hk_ge1) (le_of_lt (by linarith [log_two_gt]))
  have hlogterm : 0 ≤ logCoeff * Real.logb 2 (k : ℝ) :=
    mul_nonneg (le_of_lt logCoeff_pos) hlog_nonneg
  have hdiff : 1 + Real.sqrt 2 - betaSlope 28 p0 < (1 : ℝ) / 10 := by
    linarith [sqrt2_lt, betaSlope_28_p0_gt]
  nlinarith

/-- Two-hub padding envelope `((3 + sqrt 5) / 2) k` for `1 <= k <= 21` (W19-07 Proposition 8):
    excess over `betaSlope 28 p0 * k` is strictly below `7 < 17`. -/
theorem small_k_two_hub_envelope (k : ℕ) (hk1 : 1 ≤ k) (hk21 : k ≤ 21) :
    ((3 + Real.sqrt 5) / 2) * (k : ℝ) ≤
      betaSlope 28 p0 * (k : ℝ) + logCoeff * Real.logb 2 (k : ℝ) + 17 := by
  have hk_ge1 : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk1
  have hk_le21 : (k : ℝ) ≤ 21 := by exact_mod_cast hk21
  have hlog_nonneg : 0 ≤ Real.logb 2 (k : ℝ) := by
    unfold Real.logb
    exact div_nonneg (Real.log_nonneg hk_ge1) (le_of_lt (by linarith [log_two_gt]))
  have hlogterm : 0 ≤ logCoeff * Real.logb 2 (k : ℝ) :=
    mul_nonneg (le_of_lt logCoeff_pos) hlog_nonneg
  have hpad : (3 + Real.sqrt 5) / 2 - betaSlope 28 p0 < (31 : ℝ) / 100 := by
    linarith [sqrt5_lt, betaSlope_28_p0_gt]
  nlinarith

/-- Interface packaging the certified finite-`m` constructive witness at `U = 28`
    (small-`k` single-hub padding, Lemma 4 Law 2 pressure, Lemma 5 bin/subspace cover,
    and the Theorem 7 / Hypothesis H7 four-corner planar spectral price contraction). -/
structure U28ConstructiveWitness (sigma2 : ℕ → ℝ) where
  /-- Single-hub padding at `O = (1/2, 1/2)` for `1 <= k <= 21`. -/
  small_k_bound : ∀ k : ℕ, 1 ≤ k → k ≤ 21 → sigma2 k ≤ (1 + Real.sqrt 2) * (k : ℝ)
  /-- Selected half-bit bin index `j(m)` (Lemma 5). -/
  binIndex : ℕ → ℕ
  /-- Uniform density `f_j(m) > 0` of the selected bin `B_j` (Lemma 5). -/
  binDensity : ℕ → ℝ
  binDensity_pos : ∀ m : ℕ, 1 ≤ m → 0 < binDensity m
  /-- Subspace cover dimension `d_tag(m) <= log_2((4 m + 1) / f_j) + 1` (Lemma 5 Part 4). -/
  tagDim : ℕ → ℕ
  tagDim_le : ∀ m : ℕ, 1 ≤ m →
    (tagDim m : ℝ) ≤ Real.logb 2 ((4 * (m : ℝ) + 1) / binDensity m) + 1
  /-- Combined Law 2 pressure and bin-entropy bound (Lemmas 4 and 5):
      satisfied by both W20-07 (`bd_excess <= 0, H_const <= 4`) and W19-07 (`bd_excess <= 1/4, H_const <= 3.72`). -/
  bin_pressure_bound : ∀ m : ℕ, 1 ≤ m →
    ((binIndex m : ℝ) - 1) / 2 + cConst * Real.logb 2 (1 / binDensity m) ≤
      (4 * (m : ℝ)) * p0 + (1 / 4 : ℝ) + cConst * ((1 / 2 : ℝ) * Real.logb 2 (m : ℝ) + 4)
  /-- Four-corner planar spectral price bound from Theorem 7 / Hypothesis H7 and ETG/ATG:
      for `k = k0 m + Delta`, shared labels `2^{4m - d_tag}` on `AA', BB'`,
      `2^{d_tag} L_0 M'` on `AA'O, BB'O`, and `2` on each spoke give real planar price at most `B`. -/
  four_corner_price_bound : ∀ m Δ : ℕ, 1 ≤ m → 6 ≤ Δ → Δ ≤ 21 →
    sigma2 (k0 m + Δ) ≤
      2 * (4 * (m : ℝ) - (tagDim m : ℝ)) +
        (1 + Real.sqrt 2) *
          Real.logb 2 ((2 : ℝ) ^ (tagDim m) * (shiftListLen m (binIndex m) : ℝ) * (probeCount m Δ : ℝ)) +
        2 * Real.sqrt 2

/-- Large-`k` block theorem: for every `m >= 1` and `6 <= Delta <= 21`, the `U = 28`
    constructive witness achieves additive remainder strictly below `17`. -/
theorem large_k_block_bound {sigma2 : ℕ → ℝ} (W : U28ConstructiveWitness sigma2)
    (m Δ : ℕ) (hm : 1 ≤ m) (hΔlo : 6 ≤ Δ) (hΔhi : Δ ≤ 21) :
    sigma2 (k0 m + Δ) ≤
      betaSlope 28 p0 * ((k0 m + Δ : ℕ) : ℝ) +
        logCoeff * Real.logb 2 ((k0 m + Δ : ℕ) : ℝ) + 17 := by
  have hl2_pos : 0 < Real.log 2 := by linarith [log_two_gt]
  have hl2_ne : Real.log 2 ≠ 0 := ne_of_gt hl2_pos
  have hs12_pos : 0 < 1 + Real.sqrt 2 := by linarith [sqrt_two_pos]
  have hc_pos : 0 < cConst := cConst_pos
  have hL_pos : (0 : ℝ) < (shiftListLen m (W.binIndex m) : ℝ) := by
    exact_mod_cast shiftListLen_pos hm (W.binIndex m)
  have hM_pos : (0 : ℝ) < (probeCount m Δ : ℝ) := by
    exact_mod_cast probeCount_pos hm Δ
  have hprice := W.four_corner_price_bound m Δ hm hΔlo hΔhi
  -- Step 1: Expand `log_2(2^{d_tag} * L_0 * M')` and rewrite `(1 + sqrt 2 - 2) d_tag = (1 + sqrt 2) c d_tag`.
  have hlog_expand :
      Real.logb 2 ((2 : ℝ) ^ (W.tagDim m) * (shiftListLen m (W.binIndex m) : ℝ) * (probeCount m Δ : ℝ)) =
        (W.tagDim m : ℝ) + Real.logb 2 (shiftListLen m (W.binIndex m) : ℝ) +
          Real.logb 2 (probeCount m Δ : ℝ) := by
    unfold Real.logb
    rw [Real.log_mul (by positivity) (ne_of_gt hM_pos),
      Real.log_mul (by positivity) (ne_of_gt hL_pos), Real.log_pow]
    field_simp [hl2_ne]
  have htag_alg :
      2 * (4 * (m : ℝ) - (W.tagDim m : ℝ)) +
        (1 + Real.sqrt 2) *
          ((W.tagDim m : ℝ) + Real.logb 2 (shiftListLen m (W.binIndex m) : ℝ) +
            Real.logb 2 (probeCount m Δ : ℝ)) =
      2 * (4 * (m : ℝ)) +
        (1 + Real.sqrt 2) *
          (cConst * (W.tagDim m : ℝ) + Real.logb 2 (shiftListLen m (W.binIndex m) : ℝ) +
            Real.logb 2 (probeCount m Δ : ℝ)) := by
    have hmul := one_add_sqrt2_mul_cConst
    nlinarith
  -- Step 2: Substitute `tagDim_le`, `logb_shiftListLen_le`, `bin_pressure_bound`, and `logb_probeCount_le`.
  have hf_pos : 0 < W.binDensity m := W.binDensity_pos m hm
  have htag_split : Real.logb 2 ((4 * (m : ℝ) + 1) / W.binDensity m) =
      Real.logb 2 (4 * (m : ℝ) + 1) + Real.logb 2 (1 / W.binDensity m) := by
    unfold Real.logb
    rw [Real.log_div (by positivity) (ne_of_gt hf_pos),
      Real.log_div (by norm_num) (ne_of_gt hf_pos), Real.log_one]
    ring
  have htag_le : (W.tagDim m : ℝ) ≤
      Real.logb 2 (4 * (m : ℝ) + 1) + Real.logb 2 (1 / W.binDensity m) + 1 := by
    rw [← htag_split]
    exact W.tagDim_le m hm
  have hshift_le := logb_shiftListLen_le hm (W.binIndex m)
  have hpress_le := W.bin_pressure_bound m hm
  have hprobe_le := logb_probeCount_le hm Δ
  -- Combine `c * d_tag + log_2 L_0`:
  have hcomb_tag_shift :
      cConst * (W.tagDim m : ℝ) + Real.logb 2 (shiftListLen m (W.binIndex m) : ℝ) ≤
        (4 * (m : ℝ)) * p0 + (1 / 4 : ℝ) + Real.logb 2 17 + 5 * cConst +
          (1 + cConst / 2) * Real.logb 2 (m : ℝ) + cConst * Real.logb 2 (4 * (m : ℝ) + 1) := by
    have hct := mul_le_mul_of_nonneg_left htag_le (le_of_lt hc_pos)
    linarith
  -- Step 3: Apply the uniform logarithmic ratio bound `log_terms_le`.
  have hlog_ratio := log_terms_le hm hΔlo
  have hcomb_logs :
      cConst * (W.tagDim m : ℝ) + Real.logb 2 (shiftListLen m (W.binIndex m) : ℝ) ≤
        (4 * (m : ℝ)) * p0 +
          (1 + 3 * cConst / 2) * Real.logb 2 ((k0 m + Δ : ℕ) : ℝ) +
          (Real.logb 2 17 - 2 + (1 / 4 : ℝ) + 4 * cConst -
            (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28)) := by
    linarith
  -- Step 4: Apply exact slope cancellation and `fr < 1`.
  set b : ℝ := 4 * (m : ℝ)
  set fr : ℝ := (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) - (m : ℝ) * xParam 28
  set h : ℝ := 4 * (Nat.ceil ((m : ℝ) * xParam 28) : ℝ) + (Δ : ℝ)
  have hk_eq : ((k0 m + Δ : ℕ) : ℝ) = b + h := by
    unfold k0
    dsimp [b, h]
    push_cast
    ring
  have hcancel := slope_linear_cancellation m Δ
  dsimp only at hcancel
  have hfr_lt : fr < 1 := by
    dsimp [fr]
    have h0 : 0 ≤ (m : ℝ) * xParam 28 := by
      have hx := xParam_28_gt_two
      positivity
    linarith [Nat.ceil_lt_add_one h0]
  have hslope_diff_pos : 0 < 1 + Real.sqrt 2 - betaSlope 28 p0 := by
    linarith [sqrt2_gt, betaSlope_28_p0_lt]
  have hfr_bound : (1 + Real.sqrt 2 - betaSlope 28 p0) * (4 * fr + (Δ : ℝ)) ≤
      (1 + Real.sqrt 2 - betaSlope 28 p0) * (4 + (Δ : ℝ)) := by
    apply mul_le_mul_of_nonneg_left _ (le_of_lt hslope_diff_pos)
    linarith
  -- Step 5: Assemble all terms and invoke `remainder_const_lt_17`.
  have hrem := remainder_const_lt_17 Δ hΔlo hΔhi
  rw [hlog_expand, htag_alg] at hprice
  have hmid :
      sigma2 (k0 m + Δ) ≤
        2 * b + (1 + Real.sqrt 2) * (h + b * p0) +
        logCoeff * Real.logb 2 ((k0 m + Δ : ℕ) : ℝ) +
        (1 + Real.sqrt 2) * (4 + (eCap / Real.log 2) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) +
        2 * Real.sqrt 2 +
        (1 + Real.sqrt 2) *
          (Real.logb 2 17 - 2 + (1 / 4 : ℝ) + 4 * cConst -
            (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28)) := by
    unfold logCoeff
    have hsum_inner :
        cConst * (W.tagDim m : ℝ) + Real.logb 2 (shiftListLen m (W.binIndex m) : ℝ) +
          Real.logb 2 (probeCount m Δ : ℝ) ≤
        (h + b * p0) +
          (1 + 3 * cConst / 2) * Real.logb 2 ((k0 m + Δ : ℕ) : ℝ) +
          (4 + (eCap / Real.log 2) * ∑ t : Fin 4, ((2 : ℝ) ^ deltaPart Δ t)⁻¹) +
          (Real.logb 2 17 - 2 + (1 / 4 : ℝ) + 4 * cConst -
            (1 + 3 * cConst / 2) * Real.logb 2 (1 + xParam 28)) := by
      dsimp [b, h]
      linarith
    have hmul := mul_le_mul_of_nonneg_left hsum_inner (le_of_lt hs12_pos)
    dsimp [b] at hmul ⊢
    linarith
  rw [hk_eq] at hmid ⊢
  linarith

/-- Main All-Size Theorem (W19-07 Theorem 1 / W20-07 Proposition 8):
    For every integer `k >= 1`, any `U = 28` constructive witness satisfies
    `sigma_2(H_k) <= betaSlope 28 p0 * k + (1 + sqrt 2) * (1 + 3 * cConst / 2) * log_2 k + 17`. -/
theorem all_size_amano_break_upper_bound {sigma2 : ℕ → ℝ} (W : U28ConstructiveWitness sigma2)
    (k : ℕ) (hk : 1 ≤ k) :
    sigma2 k ≤
      betaSlope 28 p0 * (k : ℝ) +
        (1 + Real.sqrt 2) * (1 + 3 * cConst / 2) * Real.logb 2 (k : ℝ) + 17 := by
  change sigma2 k ≤ betaSlope 28 p0 * (k : ℝ) + logCoeff * Real.logb 2 (k : ℝ) + 17
  by_cases hsmall : k ≤ 21
  · exact le_trans (W.small_k_bound k hk hsmall) (small_k_single_hub_envelope k hk hsmall)
  · have hge22 : 22 ≤ k := by omega
    rcases exists_block_decomp k hge22 with ⟨m, Δ, hm, hΔlo, hΔhi, rfl⟩
    exact large_k_block_bound W m Δ hm hΔlo hΔhi

/-- Explicit rational slope corollary for every `k >= 1`:
    `sigma_2(H_k) <= (2315141645 / 10^9) * k + (1 + sqrt 2) * (1 + 3 * cConst / 2) * log_2 k + 17`. -/
theorem all_size_explicit_rational_upper_bound {sigma2 : ℕ → ℝ} (W : U28ConstructiveWitness sigma2)
    (k : ℕ) (hk : 1 ≤ k) :
    sigma2 k ≤
      ((2315141645 : ℝ) / 10 ^ 9) * (k : ℝ) +
        (1 + Real.sqrt 2) * (1 + 3 * cConst / 2) * Real.logb 2 (k : ℝ) + 17 := by
  have hmain := all_size_amano_break_upper_bound W k hk
  have hslope := betaSlope_28_p0_lt
  have hk_nonneg : (0 : ℝ) ≤ (k : ℝ) := by positivity
  nlinarith

/-- Explicit Amano-barrier-breaking corollary for every `k >= 1`:
    `sigma_2(H_k) <= (bStar - 5088 / 100000) * k + (1 + sqrt 2) * (1 + 3 * cConst / 2) * log_2 k + 17`. -/
theorem all_size_strictly_below_amano_barrier {sigma2 : ℕ → ℝ} (W : U28ConstructiveWitness sigma2)
    (k : ℕ) (hk : 1 ≤ k) :
    sigma2 k ≤
      (bStar - (5088 : ℝ) / 100000) * (k : ℝ) +
        (1 + Real.sqrt 2) * (1 + 3 * cConst / 2) * Real.logb 2 (k : ℝ) + 17 := by
  have hmain := all_size_amano_break_upper_bound W k hk
  have hbreak := betaSlope_28_p0_breaks_amano
  have hk_nonneg : (0 : ℝ) ≤ (k : ℝ) := by positivity
  nlinarith

end WhPlanarPriceAmanoBreak.AmanoBreakUpperBound
