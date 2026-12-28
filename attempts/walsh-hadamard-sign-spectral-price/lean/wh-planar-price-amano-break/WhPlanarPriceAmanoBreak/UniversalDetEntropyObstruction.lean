import Mathlib.Algebra.Order.Chebyshev
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Complex.ExponentialBounds
import Mathlib.Analysis.InnerProductSpace.GramSchmidtOrtho
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Data.Matrix.Mul
import Mathlib.LinearAlgebra.Matrix.Block
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Topology.Order.OrderClosed

/-!
# Universal Determinant and Conditional-Entropy Pressure Obstruction

This module formalizes the broad universal determinant and conditional-entropy
pressure obstruction from W20-07 together with the finite multi-trial barriers
from W19-07:

1. **Universal pressure functional and global lower bound (`> 231507 / 100000`)**:
   Definitions of `betaDetEntropy`, `h2`, `klBin2`, and `scalarPressure`,
   first-principles analytical lower bounds on `-2 ln cos u` and binary KL
   divergence, the certified 2D scalar bound on `(0, 1] x [-1, 1]`, full QR
   factorization via Gram-Schmidt, exact finite-`b` reverse-order sign
   revelation over arbitrary correlated joint laws `Q` on `{-1, +1}^b`, and
   the resulting asymptotic rate obstruction `betaDetEntropy x p > 231507 / 100000`.
2. **Orthogonal-frame sequences `u_i in O(d)` and `U = 25` `(6, 5)` unit shear**:
   Orthogonal-matrix norm preservation and `|det Q| = 1`, exact `(b - d) x (b - d)`
   minor determinant `Q_U^(-(m - 1) d)` and column-norm cap `< 1` for every
   fixed `d >= 1`, real `U >= 1`, and orthogonal-frame sequence `u_i in O(d)`,
   plus the concrete `U = 25` `(6, 5)` non-alternating unit shear witness and
   its exclusion `> 231507 / 100000`.
3. **`c = 6` right shear difference-operator floor (`> 24603 / 10000`) and
   `T^*(4) = T^*(5) = 3`**:
   Exact escape from the column-norm cap `<= 1` on the `U = 25` `c = 6` right
   shear paired with the deterministic difference-operator lower bound
   `betaDetEntropy (x_U 25) p > 24603 / 10000`, and the exact discrete
   fractional multi-trial barrier `T^*(4) = 3` and `T^*(5) = 3`.
-/

open scoped BigOperators Matrix
open Matrix Finset InnerProductSpace

namespace WhPlanarPriceAmanoBreak.UniversalDetEntropyObstruction

/-! ## Section 1: Core Constants, Pressure Rate, and Binary Entropy / KL -/

/-- Exact KL-weight constant `c = 3 - 2 sqrt(2) = (sqrt(2) - 1)^2`. -/
noncomputable def cConst : ℝ := 3 - 2 * Real.sqrt 2

/-- Planar spectral slope factor `1 + sqrt(2)`. -/
noncomputable def s12Const : ℝ := 1 + Real.sqrt 2

/-- Universal obstruction threshold `231507 / 100000`. -/
noncomputable def qTarget : ℝ := 231507 / 100000

/-- Positive slack margin `1 / 100000` in the universal pressure floor. -/
noncomputable def slackConst : ℝ := 1 / 100000

/-- Quartic tangent point `v = 3 / 100`. -/
noncomputable def vTan : ℝ := 3 / 100

/-- Quadratic cosine-cost coefficient `a = pi^2 / (16 ln 2)`. -/
noncomputable def aConst : ℝ := Real.pi ^ 2 / (16 * Real.log 2)

/-- Tangent-lifted quadratic coefficient `a' = a (1 + (ln 2) v / 3)`. -/
noncomputable def aPrime : ℝ := aConst * (1 + Real.log 2 * vTan / 3)

/-- Tangent offset `h_0 = (ln 2) v^2 / 6`. -/
noncomputable def h0Const : ℝ := Real.log 2 * vTan ^ 2 / 6

/-- Intercept `t_0 = (q - 2) / (1 + sqrt(2))` of the universal pressure floor. -/
noncomputable def t0Const : ℝ := (qTarget - 2) / s12Const

/-- Slope `t_1 = (1 + sqrt(2) - q) / (1 + sqrt(2))` of the universal pressure floor. -/
noncomputable def t1Const : ℝ := (s12Const - qTarget) / s12Const

/-- Pressure-and-height asymptotic rate `beta(x, p) = (2 + (1 + sqrt(2)) (x + p)) / (1 + x)`. -/
noncomputable def betaDetEntropy (x p : ℝ) : ℝ :=
  (2 + (1 + Real.sqrt 2) * (x + p)) / (1 + x)

/-- Binary Shannon entropy `h_2(p)` in bits (with `0 * log 0 = 0`). -/
noncomputable def h2 (p : ℝ) : ℝ :=
  -(p * Real.log p + (1 - p) * Real.log (1 - p)) / Real.log 2

/-- Binary KL divergence `D_2(Ber((1 + z) / 2) || unif) = 1 - h_2((1 + z) / 2)` in bits. -/
noncomputable def klBin2 (z : ℝ) : ℝ :=
  1 - h2 ((1 + z) / 2)

/-- Scalar 2D pressure functional `F(d, z)` from Theorem 9 Step D of W20-07. -/
noncomputable def scalarPressure (d z : ℝ) : ℝ :=
  aPrime * d ^ 2 * (1 - z ^ 2) + (cConst / Real.log 2) * (z ^ 2 / 2 + z ^ 4 / 12)

/-- Characteristic root `Q_U = (sqrt(U) + sqrt(U + 4)) / 2` for scale `U >= 1`. -/
noncomputable def Q_U (U : ℝ) : ℝ :=
  (Real.sqrt U + Real.sqrt (U + 4)) / 2

/-- Inverse squared characteristic root `z_U = Q_U^{-2}`. -/
noncomputable def z_U (U : ℝ) : ℝ :=
  (Q_U U)⁻¹ ^ 2

/-- Growth exponent `x_U = log_2 Q_U`. -/
noncomputable def x_U (U : ℝ) : ℝ :=
  Real.log (Q_U U) / Real.log 2

lemma sqrt2_gt : (14142135 : ℝ) / 10000000 < Real.sqrt 2 := by
  rw [Real.lt_sqrt (by norm_num)]
  norm_num

lemma sqrt2_lt : Real.sqrt 2 < (14142136 : ℝ) / 10000000 := by
  rw [Real.sqrt_lt' (by norm_num)]
  norm_num

lemma pi_gt_d7 : (31415926 : ℝ) / 10000000 < Real.pi := by
  have h := Real.pi_gt_d20
  linarith

lemma pi_lt_d7 : Real.pi < (31415927 : ℝ) / 10000000 := by
  have h := Real.pi_lt_d20
  linarith

lemma log2_gt_d8 : (69314718 : ℝ) / 100000000 < Real.log 2 := by
  have h := Real.log_two_gt_d9
  linarith

lemma log2_lt_d8 : Real.log 2 < (69314719 : ℝ) / 100000000 := by
  have h := Real.log_two_lt_d9
  linarith

lemma log2_pos : 0 < Real.log 2 := by
  have h := log2_gt_d8
  linarith

theorem cConst_eq_sq : cConst = (Real.sqrt 2 - 1) ^ 2 := by
  unfold cConst
  have h2 : (Real.sqrt 2) ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  nlinarith

theorem s12Const_mul_cConst : s12Const * cConst = Real.sqrt 2 - 1 := by
  unfold s12Const cConst
  have h2 : (Real.sqrt 2) ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  nlinarith

theorem cConst_pos : 0 < cConst := by
  unfold cConst
  have h := sqrt2_lt
  linarith

theorem s12Const_pos : 0 < s12Const := by
  unfold s12Const
  have h := sqrt2_gt
  linarith

theorem t1Const_pos : 0 < t1Const := by
  unfold t1Const s12Const qTarget
  have h := sqrt2_gt
  have hs : 0 < 1 + Real.sqrt 2 := by linarith
  exact div_pos (by linarith) hs

theorem aConst_pos : 0 < aConst := by
  unfold aConst
  have hpi : 0 < Real.pi := by linarith [pi_gt_d7]
  positivity [log2_pos]

theorem aPrime_pos : 0 < aPrime := by
  unfold aPrime vTan
  have ha := aConst_pos
  have hl := log2_pos
  positivity

theorem klBin2_eq_explicit (z : ℝ) :
    klBin2 z = ((1 + z) * Real.log (1 + z) + (1 - z) * Real.log (1 - z)) / (2 * Real.log 2) := by
  unfold klBin2 h2
  have hl : Real.log 2 ≠ 0 := ne_of_gt log2_pos
  have hsub : 1 - (1 + z) / 2 = (1 - z) / 2 := by ring
  rw [hsub]
  have h1 : (1 + z) / 2 * Real.log ((1 + z) / 2) =
      (1 + z) / 2 * Real.log (1 + z) - (1 + z) / 2 * Real.log 2 := by
    by_cases h : 1 + z = 0
    · simp [h]
    · rw [Real.log_div h (by norm_num)]
      ring
  have h2' : (1 - z) / 2 * Real.log ((1 - z) / 2) =
      (1 - z) / 2 * Real.log (1 - z) - (1 - z) / 2 * Real.log 2 := by
    by_cases h : 1 - z = 0
    · simp [h]
    · rw [Real.log_div h (by norm_num)]
      ring
  rw [h1, h2']
  field_simp [hl]
  ring

theorem klBin2_one : klBin2 1 = 1 := by
  rw [klBin2_eq_explicit]
  norm_num

theorem klBin2_neg_one : klBin2 (-1) = 1 := by
  rw [klBin2_eq_explicit]
  norm_num

theorem klBin2_zero : klBin2 0 = 0 := by
  rw [klBin2_eq_explicit]
  simp

theorem klBin2_neg (z : ℝ) : klBin2 (-z) = klBin2 z := by
  unfold klBin2 h2
  have h1 : 1 - (1 + -z) / 2 = (1 + z) / 2 := by ring
  have h2' : 1 - (1 + z) / 2 = (1 + -z) / 2 := by ring
  rw [h1, h2', add_comm]

/-! ## Section 2: Elementary Analytical Lower Bounds and Tangent Inequality -/

/-- Five-term Taylor upper bound `log(1 + t) <= t - t^2/2 + t^3/3 - t^4/4 + t^5/5` for `t >= 0`. -/
theorem log_one_add_le_poly5 (t : ℝ) (ht : 0 ≤ t) :
    Real.log (1 + t) ≤ t - t ^ 2 / 2 + t ^ 3 / 3 - t ^ 4 / 4 + t ^ 5 / 5 := by
  let f : ℝ → ℝ := fun u =>
    (u - u ^ 2 / 2 + u ^ 3 / 3 - u ^ 4 / 4 + u ^ 5 / 5) - Real.log (1 + u)
  have hf_deriv : ∀ u ∈ Set.Ici (0 : ℝ), HasDerivAt f (u ^ 5 / (1 + u)) u := by
    intro u hu
    have hu1 : (1 : ℝ) + u ≠ 0 := by linarith [Set.mem_Ici.mp hu]
    have hlog : HasDerivAt (fun x => Real.log (1 + x)) (1 / (1 + u)) u := by
      have h1 : HasDerivAt (fun x : ℝ => 1 + x) 1 u := (hasDerivAt_id u).const_add 1
      simpa [one_div] using h1.log hu1
    have hpoly : HasDerivAt (fun x : ℝ => x - x ^ 2 / 2 + x ^ 3 / 3 - x ^ 4 / 4 + x ^ 5 / 5)
        (1 - u + u ^ 2 - u ^ 3 + u ^ 4) u := by
      have d1 := hasDerivAt_id' u
      have d2 := (hasDerivAt_pow 2 u).div_const (2 : ℝ)
      have d3 := (hasDerivAt_pow 3 u).div_const (3 : ℝ)
      have d4 := (hasDerivAt_pow 4 u).div_const (4 : ℝ)
      have d5 := (hasDerivAt_pow 5 u).div_const (5 : ℝ)
      convert ((((d1.sub d2).add d3).sub d4).add d5) using 1
      norm_num
    convert hpoly.sub hlog using 1
    field_simp [hu1]
    ring
  have hmono : MonotoneOn f (Set.Ici (0 : ℝ)) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici (0 : ℝ))
    · intro u hu
      exact (hf_deriv u hu).continuousAt.continuousWithinAt
    · intro u hu
      exact (hf_deriv u (interior_subset hu)).differentiableAt.differentiableWithinAt
    · intro u hu
      have hu0 : 0 ≤ u := Set.mem_Ici.mp (interior_subset hu)
      rw [(hf_deriv u (interior_subset hu)).deriv]
      positivity
  have h0t : f 0 ≤ f t := hmono (by simp) ht ht
  have hf0 : f 0 = 0 := by simp [f]
  rw [hf0] at h0t
  dsimp only [f] at h0t
  linarith

/-- Elementary quartic lower bound `-2 log(cos u) >= u^2 + u^4 / 6` for `|u| < pi / 2`. -/
theorem neg_two_log_cos_ge (u : ℝ) (hu : |u| < Real.pi / 2) :
    u ^ 2 + u ^ 4 / 6 ≤ -2 * Real.log (Real.cos u) := by
  suffices hnonneg : ∀ x : ℝ, 0 ≤ x → x < Real.pi / 2 →
      x ^ 2 + x ^ 4 / 6 ≤ -2 * Real.log (Real.cos x) by
    rcases le_total 0 u with hu0 | hu0
    · exact hnonneg u hu0 (by rwa [abs_of_nonneg hu0] at hu)
    · have h := hnonneg (-u) (by linarith) (by rwa [abs_of_nonpos hu0] at hu)
      have h4 : (-u) ^ 4 = u ^ 4 := by ring
      simpa [Real.cos_neg, h4] using h
  intro x hx0 hxpi
  let k : ℝ → ℝ := fun t => (1 + t ^ 2 / 3) * Real.sin t - t * Real.cos t
  have hk_deriv : ∀ t, HasDerivAt k ((5 * t / 3) * Real.sin t + (t ^ 2 / 3) * Real.cos t) t := by
    intro t
    have h1 : HasDerivAt (fun y : ℝ => 1 + y ^ 2 / 3) (2 * t / 3) t := by
      have dp := (hasDerivAt_pow 2 t).div_const (3 : ℝ)
      convert dp.const_add (1 : ℝ) using 1
      norm_num
    have h2 := h1.mul (Real.hasDerivAt_sin t)
    have h3 := (hasDerivAt_id' t).mul (Real.hasDerivAt_cos t)
    convert h2.sub h3 using 1
    ring
  have hk_nonneg : ∀ t ∈ Set.Icc (0 : ℝ) (Real.pi / 2), 0 ≤ k t := by
    have hmono : MonotoneOn k (Set.Icc (0 : ℝ) (Real.pi / 2)) := by
      apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
      · exact fun t _ => (hk_deriv t).continuousAt.continuousWithinAt
      · exact fun t _ => (hk_deriv t).differentiableAt.differentiableWithinAt
      · intro t ht
        have ht' := interior_subset ht
        rw [(hk_deriv t).deriv]
        have hsin : 0 ≤ Real.sin t :=
          Real.sin_nonneg_of_nonneg_of_le_pi ht'.1 (by linarith [ht'.2, pi_gt_d7])
        have hcos : 0 ≤ Real.cos t :=
          Real.cos_nonneg_of_mem_Icc ⟨by linarith [ht'.1, pi_gt_d7], ht'.2⟩
        have ht0 : 0 ≤ t := ht'.1
        positivity
    intro t ht
    have h0 := hmono ⟨le_rfl, by linarith [pi_gt_d7]⟩ ht ht.1
    have hk0 : k 0 = 0 := by simp [k]
    linarith
  let g : ℝ → ℝ := fun t => Real.sin t - (t + t ^ 3 / 3) * Real.cos t
  have hg_deriv : ∀ t, HasDerivAt g (t * k t) t := by
    intro t
    have h1 : HasDerivAt (fun y : ℝ => y + y ^ 3 / 3) (1 + t ^ 2) t := by
      have dp := (hasDerivAt_pow 3 t).div_const (3 : ℝ)
      convert (hasDerivAt_id' t).add dp using 1
      norm_num
    have h2 := h1.mul (Real.hasDerivAt_cos t)
    convert (Real.hasDerivAt_sin t).sub h2 using 1
    simp only [k]
    ring
  have hg_nonneg : ∀ t ∈ Set.Icc (0 : ℝ) (Real.pi / 2), 0 ≤ g t := by
    have hmono : MonotoneOn g (Set.Icc (0 : ℝ) (Real.pi / 2)) := by
      apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
      · exact fun t _ => (hg_deriv t).continuousAt.continuousWithinAt
      · exact fun t _ => (hg_deriv t).differentiableAt.differentiableWithinAt
      · intro t ht
        have ht' := interior_subset ht
        rw [(hg_deriv t).deriv]
        exact mul_nonneg ht'.1 (hk_nonneg t ht')
    intro t ht
    have h0 := hmono ⟨le_rfl, by linarith [pi_gt_d7]⟩ ht ht.1
    have hg0 : g 0 = 0 := by simp [g]
    linarith
  let h : ℝ → ℝ := fun t => -2 * Real.log (Real.cos t) - (t ^ 2 + t ^ 4 / 6)
  have hh_deriv : ∀ t ∈ Set.Ico (0 : ℝ) (Real.pi / 2),
      HasDerivAt h (2 * g t / Real.cos t) t := by
    intro t ht
    have hcos_pos : 0 < Real.cos t :=
      Real.cos_pos_of_mem_Ioo ⟨by linarith [ht.1, pi_gt_d7], ht.2⟩
    have hcos_ne : Real.cos t ≠ 0 := ne_of_gt hcos_pos
    have dlog : HasDerivAt (fun y => Real.log (Real.cos y)) (-Real.sin t / Real.cos t) t := by
      simpa using (Real.hasDerivAt_cos t).log hcos_ne
    have dpoly : HasDerivAt (fun y : ℝ => y ^ 2 + y ^ 4 / 6) (2 * t + 2 * t ^ 3 / 3) t := by
      have d2 := hasDerivAt_pow 2 t
      have d4 := (hasDerivAt_pow 4 t).div_const (6 : ℝ)
      convert d2.add d4 using 1
      norm_num
      ring
    convert (dlog.const_mul (-2 : ℝ)).sub dpoly using 1
    simp only [g]
    field_simp [hcos_ne]
  have hmono : MonotoneOn h (Set.Ico (0 : ℝ) (Real.pi / 2)) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ico _ _)
    · exact fun t ht => (hh_deriv t ht).continuousAt.continuousWithinAt
    · exact fun t ht => (hh_deriv t (interior_subset ht)).differentiableAt.differentiableWithinAt
    · intro t ht
      have ht' := interior_subset ht
      rw [(hh_deriv t ht').deriv]
      have hcos_pos : 0 < Real.cos t :=
        Real.cos_pos_of_mem_Ioo ⟨by linarith [ht'.1, pi_gt_d7], ht'.2⟩
      exact div_nonneg (mul_nonneg (by norm_num) (hg_nonneg t ⟨ht'.1, le_of_lt ht'.2⟩))
        (le_of_lt hcos_pos)
  have h0x := hmono ⟨le_rfl, by linarith [pi_gt_d7]⟩ ⟨hx0, hxpi⟩ hx0
  have hh0 : h 0 = 0 := by simp [h]
  rw [hh0] at h0x
  dsimp only [h] at h0x
  linarith

theorem neg_two_log2_cos_ge (u : ℝ) (hu : |u| < Real.pi / 2) :
    (u ^ 2 + u ^ 4 / 6) / Real.log 2 ≤ -2 * Real.log (Real.cos u) / Real.log 2 :=
  div_le_div_of_nonneg_right (neg_two_log_cos_ge u hu) (le_of_lt log2_pos)

/-- Quartic lower bound on binary KL divergence `klBin2 z >= (z^2 / 2 + z^4 / 12) / log 2`
for every `z in [-1, 1]`, including the deterministic endpoints `z = +-1`. -/
theorem klBin2_ge_quartic (z : ℝ) (hz : |z| ≤ 1) :
    (z ^ 2 / 2 + z ^ 4 / 12) / Real.log 2 ≤ klBin2 z := by
  suffices hnonneg : ∀ x : ℝ, 0 ≤ x → x ≤ 1 →
      (x ^ 2 / 2 + x ^ 4 / 12) / Real.log 2 ≤ klBin2 x by
    rcases le_total 0 z with hz0 | hz0
    · exact hnonneg z hz0 (by rwa [abs_of_nonneg hz0] at hz)
    · have h := hnonneg (-z) (by linarith) (by rwa [abs_of_nonpos hz0] at hz)
      have h4 : (-z) ^ 4 = z ^ 4 := by ring
      simpa [klBin2_neg, h4] using h
  intro x hx0 hx1
  rcases eq_or_lt_of_le hx1 with rfl | hxlt
  · rw [klBin2_one]
    have hl := log2_gt_d8
    rw [div_le_one log2_pos]
    linarith
  · rw [klBin2_eq_explicit]
    have hl_pos := log2_pos
    rw [show ((1 + x) * Real.log (1 + x) + (1 - x) * Real.log (1 - x)) / (2 * Real.log 2) =
        (((1 + x) * Real.log (1 + x) + (1 - x) * Real.log (1 - x)) / 2) / Real.log 2 by ring]
    apply div_le_div_of_nonneg_right _ (le_of_lt hl_pos)
    let f1 : ℝ → ℝ := fun t => (Real.log (1 + t) - Real.log (1 - t)) / 2 - (t + t ^ 3 / 3)
    have hf1_deriv : ∀ t ∈ Set.Ico (0 : ℝ) 1, HasDerivAt f1 (t ^ 4 / (1 - t ^ 2)) t := by
      intro t ht
      have h1 : (1 : ℝ) + t ≠ 0 := by linarith [ht.1]
      have h2 : (1 : ℝ) - t ≠ 0 := by linarith [ht.2]
      have dlog1 : HasDerivAt (fun y => Real.log (1 + y)) (1 / (1 + t)) t := by
        simpa [one_div] using ((hasDerivAt_id' t).const_add (1 : ℝ)).log h1
      have dlog2 : HasDerivAt (fun y => Real.log (1 - y)) (-1 / (1 - t)) t := by
        simpa using ((hasDerivAt_id' t).const_sub (1 : ℝ)).log h2
      have dpoly : HasDerivAt (fun y : ℝ => y + y ^ 3 / 3) (1 + t ^ 2) t := by
        convert (hasDerivAt_id' t).add ((hasDerivAt_pow 3 t).div_const (3 : ℝ)) using 1
        norm_num
      convert ((dlog1.sub dlog2).div_const (2 : ℝ)).sub dpoly using 1
      have h12 : (1 : ℝ) - t ^ 2 ≠ 0 := by nlinarith [ht.1, ht.2]
      field_simp [h1, h2, h12]
      ring
    have hf1_nonneg : ∀ t ∈ Set.Ico (0 : ℝ) 1, 0 ≤ f1 t := by
      have hmono : MonotoneOn f1 (Set.Ico (0 : ℝ) 1) := by
        apply monotoneOn_of_deriv_nonneg (convex_Ico _ _)
        · exact fun t ht => (hf1_deriv t ht).continuousAt.continuousWithinAt
        · exact fun t ht => (hf1_deriv t (interior_subset ht)).differentiableAt.differentiableWithinAt
        · intro t ht
          have ht' := interior_subset ht
          rw [(hf1_deriv t ht').deriv]
          have hden : 0 < 1 - t ^ 2 := by nlinarith [ht'.1, ht'.2]
          positivity
      intro t ht
      have h0 := hmono ⟨le_rfl, by norm_num⟩ ht ht.1
      have hf10 : f1 0 = 0 := by simp [f1]
      linarith
    let f0 : ℝ → ℝ := fun t =>
      ((1 + t) * Real.log (1 + t) + (1 - t) * Real.log (1 - t)) / 2 - (t ^ 2 / 2 + t ^ 4 / 12)
    have hf0_deriv : ∀ t ∈ Set.Ico (0 : ℝ) 1, HasDerivAt f0 (f1 t) t := by
      intro t ht
      have h1 : (1 : ℝ) + t ≠ 0 := by linarith [ht.1]
      have h2 : (1 : ℝ) - t ≠ 0 := by linarith [ht.2]
      have d1 : HasDerivAt (fun y => (1 + y) * Real.log (1 + y)) (Real.log (1 + t) + 1) t := by
        have da : HasDerivAt (fun y : ℝ => 1 + y) 1 t := (hasDerivAt_id' t).const_add (1 : ℝ)
        have db : HasDerivAt (fun y => Real.log (1 + y)) (1 / (1 + t)) t := by
          simpa [one_div] using da.log h1
        convert da.mul db using 1
        field_simp [h1]
      have d2 : HasDerivAt (fun y => (1 - y) * Real.log (1 - y)) (-Real.log (1 - t) - 1) t := by
        have da : HasDerivAt (fun y : ℝ => 1 - y) (-1) t := (hasDerivAt_id' t).const_sub (1 : ℝ)
        have db : HasDerivAt (fun y => Real.log (1 - y)) (-1 / (1 - t)) t := by
          simpa using da.log h2
        convert da.mul db using 1
        field_simp [h2]
        ring
      have dpoly : HasDerivAt (fun y : ℝ => y ^ 2 / 2 + y ^ 4 / 12) (t + t ^ 3 / 3) t := by
        have p2 := (hasDerivAt_pow 2 t).div_const (2 : ℝ)
        have p4 := (hasDerivAt_pow 4 t).div_const (12 : ℝ)
        convert p2.add p4 using 1
        norm_num
        ring
      convert ((d1.add d2).div_const (2 : ℝ)).sub dpoly using 1
      simp only [f1]
      ring
    have hmono0 : MonotoneOn f0 (Set.Ico (0 : ℝ) 1) := by
      apply monotoneOn_of_deriv_nonneg (convex_Ico _ _)
      · exact fun t ht => (hf0_deriv t ht).continuousAt.continuousWithinAt
      · exact fun t ht => (hf0_deriv t (interior_subset ht)).differentiableAt.differentiableWithinAt
      · intro t ht
        rw [(hf0_deriv t (interior_subset ht)).deriv]
        exact hf1_nonneg t (interior_subset ht)
    have h0x := hmono0 ⟨le_rfl, by norm_num⟩ ⟨hx0, hxlt⟩ hx0
    have hf00 : f0 0 = 0 := by simp [f0]
    rw [hf00] at h0x
    dsimp only [f0] at h0x
    linarith

/-- Exact tangent inequality at `v = 3 / 100`. -/
theorem quartic_tangent_ineq (t : ℝ) :
    (1 + Real.log 2 * vTan / 3) * t - h0Const ≤ t + Real.log 2 * t ^ 2 / 6 := by
  unfold h0Const
  have hl : 0 ≤ Real.log 2 := le_of_lt log2_pos
  have hsq : 0 ≤ (Real.log 2 / 6) * (t - vTan) ^ 2 := by positivity
  linarith

/-- Step A of Theorem 9 (W20-07): quartic tangent lower bound on open-angle cosine cost
applied over all `b` rows before discarding any rows. -/
theorem open_angle_cost_tangent_lb {b : ℕ} (hb : 0 < b) (y : Fin b → ℝ)
    (hy : ∀ l, |(Real.pi / 4) * y l| < Real.pi / 2) :
    aPrime * (∑ l : Fin b, (y l) ^ 2) - (b : ℝ) * h0Const ≤
      ∑ l : Fin b, -2 * Real.log (Real.cos ((Real.pi / 4) * y l)) / Real.log 2 := by
  have hterm : ∀ l : Fin b,
      aConst * (y l) ^ 2 + (Real.log 2 / 6) * aConst ^ 2 * (y l) ^ 4 ≤
        -2 * Real.log (Real.cos ((Real.pi / 4) * y l)) / Real.log 2 := by
    intro l
    have h1 := neg_two_log2_cos_ge ((Real.pi / 4) * y l) (hy l)
    have h2 : aConst * (y l) ^ 2 + (Real.log 2 / 6) * aConst ^ 2 * (y l) ^ 4 =
        (((Real.pi / 4) * y l) ^ 2 + ((Real.pi / 4) * y l) ^ 4 / 6) / Real.log 2 := by
      unfold aConst
      have hl : Real.log 2 ≠ 0 := ne_of_gt log2_pos
      field_simp [hl]
      ring
    linarith
  have hsum :
      aConst * (∑ l : Fin b, (y l) ^ 2) +
          (Real.log 2 / 6) * aConst ^ 2 * (∑ l : Fin b, (y l) ^ 4) ≤
        ∑ l : Fin b, -2 * Real.log (Real.cos ((Real.pi / 4) * y l)) / Real.log 2 := by
    calc
      aConst * (∑ l : Fin b, (y l) ^ 2) +
          (Real.log 2 / 6) * aConst ^ 2 * (∑ l : Fin b, (y l) ^ 4)
          = ∑ l : Fin b, (aConst * (y l) ^ 2 +
              (Real.log 2 / 6) * aConst ^ 2 * (y l) ^ 4) := by
            rw [Finset.sum_add_distrib, Finset.mul_sum, Finset.mul_sum]
      _ ≤ ∑ l : Fin b, -2 * Real.log (Real.cos ((Real.pi / 4) * y l)) / Real.log 2 :=
            Finset.sum_le_sum (fun l _ => hterm l)
  have hcs : (∑ l : Fin b, (y l) ^ 2) ^ 2 ≤ (b : ℝ) * ∑ l : Fin b, (y l) ^ 4 := by
    have h := sq_sum_le_card_mul_sum_sq (s := (Finset.univ : Finset (Fin b)))
      (f := fun l => (y l) ^ 2)
    have h4 : ∀ l : Fin b, ((y l) ^ 2) ^ 2 = (y l) ^ 4 := fun l => by ring
    simp_rw [h4] at h
    simpa using h
  have hb_pos : (0 : ℝ) < (b : ℝ) := Nat.cast_pos.mpr hb
  have hb_ne : (b : ℝ) ≠ 0 := ne_of_gt hb_pos
  set t : ℝ := aConst * (∑ l : Fin b, (y l) ^ 2) / (b : ℝ)
  have htan := quartic_tangent_ineq t
  have htan_mul :
      (b : ℝ) * ((1 + Real.log 2 * vTan / 3) * t - h0Const) ≤
        (b : ℝ) * (t + Real.log 2 * t ^ 2 / 6) :=
    mul_le_mul_of_nonneg_left htan (le_of_lt hb_pos)
  have hlhs_eq : (b : ℝ) * ((1 + Real.log 2 * vTan / 3) * t - h0Const) =
      aPrime * (∑ l : Fin b, (y l) ^ 2) - (b : ℝ) * h0Const := by
    unfold aPrime
    dsimp [t]
    field_simp [hb_ne]
  have hrhs_le : (b : ℝ) * (t + Real.log 2 * t ^ 2 / 6) ≤
      aConst * (∑ l : Fin b, (y l) ^ 2) +
        (Real.log 2 / 6) * aConst ^ 2 * (∑ l : Fin b, (y l) ^ 4) := by
    have hsq_div : (b : ℝ) * (Real.log 2 * t ^ 2 / 6) =
        (Real.log 2 / 6) * aConst ^ 2 * ((∑ l : Fin b, (y l) ^ 2) ^ 2 / (b : ℝ)) := by
      dsimp [t]
      field_simp [hb_ne]
    have hcs_div : (∑ l : Fin b, (y l) ^ 2) ^ 2 / (b : ℝ) ≤ ∑ l : Fin b, (y l) ^ 4 := by
      rw [div_le_iff₀ hb_pos]
      linarith
    have hbt : (b : ℝ) * t = aConst * (∑ l : Fin b, (y l) ^ 2) := by
      dsimp [t]
      field_simp [hb_ne]
    have hcoeff_nn : 0 ≤ (Real.log 2 / 6) * aConst ^ 2 := by
      have hl := log2_pos
      positivity
    calc
      (b : ℝ) * (t + Real.log 2 * t ^ 2 / 6)
          = (b : ℝ) * t + (b : ℝ) * (Real.log 2 * t ^ 2 / 6) := by ring
      _ = aConst * (∑ l : Fin b, (y l) ^ 2) +
            (Real.log 2 / 6) * aConst ^ 2 * ((∑ l : Fin b, (y l) ^ 2) ^ 2 / (b : ℝ)) := by
          rw [hbt, hsq_div]
      _ ≤ aConst * (∑ l : Fin b, (y l) ^ 2) +
            (Real.log 2 / 6) * aConst ^ 2 * (∑ l : Fin b, (y l) ^ 4) := by
          gcongr
  linarith

/-! ## Section 3: Universal 2D Scalar Pressure Bound and Rate Obstruction (`> 231507 / 100000`) -/

private lemma aPrime_bounds :
    (896095 : ℝ) / 1000000 < aPrime ∧ aPrime < (896096 : ℝ) / 1000000 := by
  unfold aPrime aConst vTan
  have hpi1 := pi_gt_d7
  have hpi2 := pi_lt_d7
  have hl1 := log2_gt_d8
  have hl2 := log2_lt_d8
  constructor
  · have h1 : ((31415926 : ℝ) / 10000000) ^ 2 < Real.pi ^ 2 := by nlinarith
    have h2 : (31415926 / 10000000 : ℝ) ^ 2 / (16 * (69314719 / 100000000)) <
        Real.pi ^ 2 / (16 * Real.log 2) := by
      have ha : (31415926 / 10000000 : ℝ) ^ 2 / (16 * (69314719 / 100000000)) <
          Real.pi ^ 2 / (16 * (69314719 / 100000000)) :=
        div_lt_div_of_pos_right h1 (by norm_num)
      have hb : Real.pi ^ 2 / (16 * (69314719 / 100000000)) <
          Real.pi ^ 2 / (16 * Real.log 2) :=
        div_lt_div_of_pos_left (by nlinarith) (by linarith) (by linarith)
      linarith
    have h3 : 1 + (69314718 / 100000000 : ℝ) * (3 / 100) / 3 <
        1 + Real.log 2 * (3 / 100) / 3 := by linarith
    have h4 : (896095 : ℝ) / 1000000 <
        ((31415926 / 10000000 : ℝ) ^ 2 / (16 * (69314719 / 100000000))) *
          (1 + (69314718 / 100000000) * (3 / 100) / 3) := by norm_num
    nlinarith
  · have h1 : Real.pi ^ 2 < ((31415927 : ℝ) / 10000000) ^ 2 := by nlinarith
    have h2 : Real.pi ^ 2 / (16 * Real.log 2) <
        (31415927 / 10000000 : ℝ) ^ 2 / (16 * (69314718 / 100000000)) := by
      have ha : Real.pi ^ 2 / (16 * Real.log 2) <
          (31415927 / 10000000 : ℝ) ^ 2 / (16 * Real.log 2) :=
        div_lt_div_of_pos_right h1 (by linarith)
      have hb : (31415927 / 10000000 : ℝ) ^ 2 / (16 * Real.log 2) <
          (31415927 / 10000000 : ℝ) ^ 2 / (16 * (69314718 / 100000000)) :=
        div_lt_div_of_pos_left (by norm_num) (by norm_num) (by linarith)
      linarith
    have h3 : 1 + Real.log 2 * (3 / 100) / 3 <
        1 + (69314719 / 100000000 : ℝ) * (3 / 100) / 3 := by linarith
    have h4 : ((31415927 / 10000000 : ℝ) ^ 2 / (16 * (69314718 / 100000000))) *
          (1 + (69314719 / 100000000) * (3 / 100) / 3) < (896096 : ℝ) / 1000000 := by
      norm_num
    nlinarith [aConst_pos]

private lemma cConst_bounds :
    (1715728 : ℝ) / 10000000 < cConst ∧ cConst < (1715730 : ℝ) / 10000000 := by
  unfold cConst
  have h1 := sqrt2_gt
  have h2 := sqrt2_lt
  constructor <;> linarith

private lemma t0Const_lt : t0Const < (13050628 : ℝ) / 100000000 := by
  unfold t0Const s12Const qTarget
  have h1 := sqrt2_gt
  rw [div_lt_iff₀ (by linarith)]
  linarith

private lemma t1Const_bounds :
    (4106658 : ℝ) / 100000000 < t1Const ∧ t1Const < (4106663 : ℝ) / 100000000 := by
  unfold t1Const s12Const qTarget
  have h1 := sqrt2_gt
  have h2 := sqrt2_lt
  constructor
  · rw [lt_div_iff₀ (by linarith)]
    linarith
  · rw [div_lt_iff₀ (by linarith)]
    linarith

private lemma h0Const_lt : h0Const < (103973 : ℝ) / 1000000000 := by
  unfold h0Const vTan
  have hl2 := log2_lt_d8
  linarith

/-- Regime `1 / 2 <= d <= 1` of the universal 2D scalar inequality (Theorem 9 Step D). -/
theorem scalarPressure_ge_of_ge_half (d z : ℝ)
    (hd1 : (1 : ℝ) / 2 ≤ d) (hd2 : d ≤ 1) (hz : |z| ≤ 1) :
    t0Const + t1Const * (Real.log d / Real.log 2) + h0Const + slackConst ≤
      scalarPressure d z := by
  have hz2_le : z ^ 2 ≤ 1 := by nlinarith [abs_le.mp hz]
  have hz2_nn : 0 ≤ z ^ 2 := sq_nonneg z
  have hdiff : scalarPressure d z - (cConst / Real.log 2) * (7 / 12) =
      (1 - z ^ 2) * (aPrime * d ^ 2 - (cConst / Real.log 2) * (1 / 2 + (1 + z ^ 2) / 12)) := by
    unfold scalarPressure
    ring
  have hap := aPrime_bounds.1
  have hc := cConst_bounds.2
  have hl1 := log2_gt_d8
  have hcl_lt : cConst / Real.log 2 < (247528 : ℝ) / 1000000 := by
    rw [div_lt_iff₀ log2_pos]
    linarith
  have hslope_pos : 0 ≤ aPrime * d ^ 2 - (cConst / Real.log 2) * (1 / 2 + (1 + z ^ 2) / 12) := by
    have hd2_ge : (1 : ℝ) / 4 ≤ d ^ 2 := by nlinarith
    have hcoeff : 1 / 2 + (1 + z ^ 2) / 12 ≤ (2 : ℝ) / 3 := by linarith
    have hcl_pos : 0 < cConst / Real.log 2 := div_pos cConst_pos log2_pos
    nlinarith
  have hF_ge : (cConst / Real.log 2) * (7 / 12) ≤ scalarPressure d z := by
    have hmul : 0 ≤ (1 - z ^ 2) *
        (aPrime * d ^ 2 - (cConst / Real.log 2) * (1 / 2 + (1 + z ^ 2) / 12)) :=
      mul_nonneg (by linarith) hslope_pos
    linarith
  have hlog_le : Real.log d / Real.log 2 ≤ 0 :=
    div_nonpos_of_nonpos_of_nonneg (Real.log_nonpos (by linarith) hd2) (le_of_lt log2_pos)
  have ht1_log : t1Const * (Real.log d / Real.log 2) ≤ 0 :=
    mul_nonpos_of_nonneg_of_nonpos (le_of_lt t1Const_pos) hlog_le
  have hcl_gt : (247527 : ℝ) / 1000000 < cConst / Real.log 2 := by
    rw [lt_div_iff₀ log2_pos]
    linarith [cConst_bounds.1, log2_lt_d8]
  have hend : t0Const + h0Const + slackConst ≤ (cConst / Real.log 2) * (7 / 12) := by
    unfold slackConst
    linarith [t0Const_lt, h0Const_lt, hcl_gt]
  linarith

/-- Regime `0 < d <= 1 / 2` of the universal 2D scalar inequality (Theorem 9 Step D). -/
theorem scalarPressure_ge_of_le_half (d z : ℝ)
    (hd0 : 0 < d) (hd1 : d ≤ (1 : ℝ) / 2) (hz : |z| ≤ 1) :
    t0Const + t1Const * (Real.log d / Real.log 2) + h0Const + slackConst ≤
      scalarPressure d z := by
  have hz2_le : z ^ 2 ≤ 1 := by nlinarith [abs_le.mp hz]
  have hz2_nn : 0 ≤ z ^ 2 := sq_nonneg z
  have hconvex : (1 - z ^ 2) * (aPrime * d ^ 2) + z ^ 2 * (cConst / (2 * Real.log 2)) ≤
      scalarPressure d z := by
    unfold scalarPressure
    have h4 : 0 ≤ (cConst / Real.log 2) * (z ^ 4 / 12) := by
      have hc := cConst_pos
      have hl := log2_pos
      positivity
    have hrew : (1 - z ^ 2) * (aPrime * d ^ 2) + z ^ 2 * (cConst / (2 * Real.log 2)) +
        (cConst / Real.log 2) * (z ^ 4 / 12) =
        aPrime * d ^ 2 * (1 - z ^ 2) + (cConst / Real.log 2) * (z ^ 2 / 2 + z ^ 4 / 12) := by
      ring
    linarith
  have hconst_branch :
      t0Const + t1Const * (Real.log d / Real.log 2) + h0Const + slackConst ≤
        cConst / (2 * Real.log 2) := by
    have hlog_le : Real.log d / Real.log 2 ≤ -1 := by
      have hld : Real.log d ≤ Real.log ((1 : ℝ) / 2) := Real.log_le_log hd0 hd1
      have hhalf : Real.log ((1 : ℝ) / 2) = -Real.log 2 := by
        rw [one_div, Real.log_inv]
      rw [div_le_iff₀ log2_pos]
      linarith
    have ht1_mul : t1Const * (Real.log d / Real.log 2) ≤ -t1Const := by
      nlinarith [t1Const_pos]
    have hcl_gt : (123763 : ℝ) / 1000000 < cConst / (2 * Real.log 2) := by
      rw [lt_div_iff₀ (by linarith [log2_pos])]
      linarith [cConst_bounds.1, log2_lt_d8]
    unfold slackConst
    linarith [t0Const_lt, t1Const_bounds.1, h0Const_lt, hcl_gt]
  have hquad_branch :
      t0Const + t1Const * (Real.log d / Real.log 2) + h0Const + slackConst ≤
        aPrime * d ^ 2 := by
    set dStarSq : ℝ := t1Const / (2 * Real.log 2 * aPrime)
    have hdStarSq_pos : 0 < dStarSq := by
      dsimp [dStarSq]
      have ht1 := t1Const_pos
      have hl := log2_pos
      have hap := aPrime_pos
      positivity
    have hlog_u : Real.log (d ^ 2 / dStarSq) ≤ d ^ 2 / dStarSq - 1 :=
      Real.log_le_sub_one_of_pos (div_pos (sq_pos_of_pos hd0) hdStarSq_pos)
    have hlog_split : Real.log (d ^ 2 / dStarSq) = 2 * Real.log d - Real.log dStarSq := by
      rw [Real.log_div (ne_of_gt (sq_pos_of_pos hd0)) (ne_of_gt hdStarSq_pos), Real.log_pow]
      ring
    have hcoeff_pos : 0 < t1Const / (2 * Real.log 2) := by
      have ht1 := t1Const_pos
      have hl := log2_pos
      positivity
    have hlower_exact : (t1Const / (2 * Real.log 2)) * (1 - Real.log dStarSq) ≤
        aPrime * d ^ 2 - t1Const * (Real.log d / Real.log 2) := by
      have hmul : (t1Const / (2 * Real.log 2)) * (2 * Real.log d - Real.log dStarSq) ≤
          (t1Const / (2 * Real.log 2)) * (d ^ 2 / dStarSq - 1) :=
        mul_le_mul_of_nonneg_left (by linarith) (le_of_lt hcoeff_pos)
      have hcancel : (t1Const / (2 * Real.log 2)) * (d ^ 2 / dStarSq) = aPrime * d ^ 2 := by
        dsimp [dStarSq]
        have hl : Real.log 2 ≠ 0 := ne_of_gt log2_pos
        have ht1 : t1Const ≠ 0 := ne_of_gt t1Const_pos
        have hap : aPrime ≠ 0 := ne_of_gt aPrime_pos
        field_simp [hl, ht1, hap]
      have hlin : (t1Const / (2 * Real.log 2)) * (2 * Real.log d) =
          t1Const * (Real.log d / Real.log 2) := by
        have hl : Real.log 2 ≠ 0 := ne_of_gt log2_pos
        field_simp [hl]
      linarith
    -- Upper bound `32 * dStarSq <= 1057864 / 1000000`
    have h32_le : 32 * dStarSq ≤ (1057864 : ℝ) / 1000000 := by
      dsimp [dStarSq]
      have hden_pos : 0 < 2 * Real.log 2 * aPrime := by
        have hl := log2_pos
        have hap := aPrime_pos
        positivity
      rw [mul_div_assoc', div_le_iff₀ hden_pos]
      have ht1 := t1Const_bounds.2
      have hl1 := log2_gt_d8
      have hap1 := aPrime_bounds.1
      have hden_gt : 2 * ((69314718 : ℝ) / 100000000) * ((896095 : ℝ) / 1000000) <
          2 * Real.log 2 * aPrime := by nlinarith
      nlinarith
    have hlog32_eq : Real.log (32 * dStarSq) = 5 * Real.log 2 + Real.log dStarSq := by
      rw [Real.log_mul (by norm_num) (ne_of_gt hdStarSq_pos)]
      have h32 : (32 : ℝ) = 2 ^ (5 : ℕ) := by norm_num
      rw [h32, Real.log_pow]
      ring
    have hlog32_le : Real.log (32 * dStarSq) ≤ (562519 : ℝ) / 10000000 := by
      have h1 : Real.log (32 * dStarSq) ≤ Real.log ((1057864 : ℝ) / 1000000) :=
        Real.log_le_log (by positivity) h32_le
      have h2 := log_one_add_le_poly5 ((57864 : ℝ) / 1000000) (by norm_num)
      have harg : (1 : ℝ) + (57864 : ℝ) / 1000000 = (1057864 : ℝ) / 1000000 := by norm_num
      rw [harg] at h2
      have hnum : (57864 : ℝ) / 1000000 - ((57864 : ℝ) / 1000000) ^ 2 / 2 +
          ((57864 : ℝ) / 1000000) ^ 3 / 3 - ((57864 : ℝ) / 1000000) ^ 4 / 4 +
          ((57864 : ℝ) / 1000000) ^ 5 / 5 ≤ (562519 : ℝ) / 10000000 := by norm_num
      linarith
    have hone_sub_log_ge : (4409484 : ℝ) / 1000000 ≤ 1 - Real.log dStarSq := by
      have hl1 := log2_gt_d8
      linarith
    have hcoeff_ge : (2962327 : ℝ) / 100000000 < t1Const / (2 * Real.log 2) := by
      rw [lt_div_iff₀ (by linarith [log2_pos])]
      linarith [t1Const_bounds.1, log2_lt_d8]
    have hprod_ge : (1306233 : ℝ) / 10000000 <
        (t1Const / (2 * Real.log 2)) * (1 - Real.log dStarSq) := by
      nlinarith
    unfold slackConst
    linarith [t0Const_lt, h0Const_lt, hlower_exact, hprod_ge]
  -- Combine both branches via convex combination with weights `1 - z^2` and `z^2`.
  have hcomb :
      t0Const + t1Const * (Real.log d / Real.log 2) + h0Const + slackConst ≤
        (1 - z ^ 2) * (aPrime * d ^ 2) + z ^ 2 * (cConst / (2 * Real.log 2)) := by
    have h1 := mul_le_mul_of_nonneg_left hquad_branch (show 0 ≤ 1 - z ^ 2 by linarith)
    have h2 := mul_le_mul_of_nonneg_left hconst_branch hz2_nn
    linarith
  linarith

/-- Universal 2D scalar pressure lower bound across all `d in (0, 1]` and `z in [-1, 1]`. -/
theorem scalarPressure_universal_lb (d z : ℝ)
    (hd0 : 0 < d) (hd1 : d ≤ 1) (hz : |z| ≤ 1) :
    t0Const + t1Const * (Real.log d / Real.log 2) + h0Const + slackConst ≤
      scalarPressure d z := by
  rcases le_total d ((1 : ℝ) / 2) with hd | hd
  · exact scalarPressure_ge_of_le_half d z hd0 hd hz
  · exact scalarPressure_ge_of_ge_half d z hd hd1 hz

/-- Algebraic conversion from the universal pressure floor `p >= t_0 - t_1 x + 1 / 100000`
to the explicit rate excess above `qTarget = 231507 / 100000`. -/
theorem betaDetEntropy_ge_qTarget_add (x p : ℝ) (hx : 0 ≤ x)
    (hp : t0Const - t1Const * x + slackConst ≤ p) :
    qTarget + s12Const * slackConst / (1 + x) ≤ betaDetEntropy x p := by
  unfold betaDetEntropy
  have hx1 : 0 < 1 + x := by linarith
  have hs_pos : 0 < s12Const := s12Const_pos
  have hs_ne : s12Const ≠ 0 := ne_of_gt hs_pos
  have ht0 : s12Const * t0Const = qTarget - 2 := by
    unfold t0Const
    field_simp [hs_ne]
  have ht1 : s12Const * t1Const = s12Const - qTarget := by
    unfold t1Const
    field_simp [hs_ne]
  have hmul : s12Const * (t0Const - t1Const * x + slackConst) ≤ s12Const * p :=
    mul_le_mul_of_nonneg_left hp (le_of_lt hs_pos)
  have hnum : qTarget * (1 + x) + s12Const * slackConst ≤ 2 + s12Const * (x + p) := by
    have hring : s12Const * (t0Const - t1Const * x + slackConst) =
        s12Const * t0Const - (s12Const * t1Const) * x + s12Const * slackConst := by ring
    rw [hring, ht0, ht1] at hmul
    linarith
  have hdiv := div_le_div_of_nonneg_right hnum (le_of_lt hx1)
  have hlhs : (qTarget * (1 + x) + s12Const * slackConst) / (1 + x) =
      qTarget + s12Const * slackConst / (1 + x) := by
    field_simp [ne_of_gt hx1]
  rw [hlhs] at hdiv
  simpa [s12Const] using hdiv

/-- Strict global obstruction `betaDetEntropy x p > 231507 / 100000` for every `x >= 0`
satisfying the universal pressure floor. -/
theorem betaDetEntropy_gt_231507 (x p : ℝ) (hx : 0 ≤ x)
    (hp : t0Const - t1Const * x + slackConst ≤ p) :
    (231507 : ℝ) / 100000 < betaDetEntropy x p := by
  have h := betaDetEntropy_ge_qTarget_add x p hx hp
  have hpos : 0 < s12Const * slackConst / (1 + x) := by
    unfold slackConst
    have hs := s12Const_pos
    have hx1 : 0 < 1 + x := by linarith
    positivity
  unfold qTarget at h
  linarith

/-! ## Section 4: Orthogonal Matrices `O(d)` and Full QR Factorization via Gram-Schmidt -/

/-- Orthogonal matrix predicate `Q^T Q = I`. -/
def IsOrthogonal {d : ℕ} (Q : Matrix (Fin d) (Fin d) ℝ) : Prop :=
  Qᵀ * Q = 1

theorem IsOrthogonal.mul_transpose {d : ℕ} {Q : Matrix (Fin d) (Fin d) ℝ}
    (hQ : IsOrthogonal Q) : Q * Qᵀ = 1 :=
  mul_eq_one_comm.mp hQ

theorem IsOrthogonal.transpose {d : ℕ} {Q : Matrix (Fin d) (Fin d) ℝ}
    (hQ : IsOrthogonal Q) : IsOrthogonal Qᵀ := by
  unfold IsOrthogonal
  simpa using hQ.mul_transpose

theorem IsOrthogonal.one {d : ℕ} : IsOrthogonal (1 : Matrix (Fin d) (Fin d) ℝ) := by
  unfold IsOrthogonal
  simp

theorem IsOrthogonal.mul {d : ℕ} {P Q : Matrix (Fin d) (Fin d) ℝ}
    (hP : IsOrthogonal P) (hQ : IsOrthogonal Q) : IsOrthogonal (P * Q) := by
  unfold IsOrthogonal at *
  rw [Matrix.transpose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Pᵀ P Q, hP, Matrix.one_mul, hQ]

/-- Any orthogonal matrix `Q in O(d)` preserves Euclidean norm squared. -/
theorem IsOrthogonal.norm_sq_mulVec {d : ℕ} {Q : Matrix (Fin d) (Fin d) ℝ}
    (hQ : IsOrthogonal Q) (v : Fin d → ℝ) :
    ∑ i : Fin d, (Q.mulVec v i) ^ 2 = ∑ i : Fin d, (v i) ^ 2 := by
  have h1 : ∑ i : Fin d, (Q.mulVec v i) ^ 2 = dotProduct (Q.mulVec v) (Q.mulVec v) := by
    simp [dotProduct, sq]
  have h2 : ∑ i : Fin d, (v i) ^ 2 = dotProduct v v := by
    simp [dotProduct, sq]
  rw [h1, h2, Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, Matrix.mulVec_mulVec, hQ,
    Matrix.one_mulVec]

/-- Every column of an orthogonal matrix has unit Euclidean norm squared. -/
theorem IsOrthogonal.col_norm_sq {d : ℕ} {Q : Matrix (Fin d) (Fin d) ℝ}
    (hQ : IsOrthogonal Q) (j : Fin d) :
    ∑ i : Fin d, (Q i j) ^ 2 = 1 := by
  have h := congr_fun (congr_fun hQ j) j
  simpa [Matrix.mul_apply, sq] using h

/-- Every orthogonal matrix satisfies `|det Q| = 1`. -/
theorem IsOrthogonal.abs_det_eq_one {d : ℕ} {Q : Matrix (Fin d) (Fin d) ℝ}
    (hQ : IsOrthogonal Q) : |Q.det| = 1 := by
  have hdet : (Qᵀ * Q).det = 1 := by rw [hQ, Matrix.det_one]
  rw [Matrix.det_mul, Matrix.det_transpose] at hdet
  have hsq : |Q.det| ^ 2 = 1 := by rw [sq_abs]; nlinarith
  nlinarith [abs_nonneg Q.det]

/-- Every invertible real matrix `A` admits a QR factorization `A = U * R` with `U in O(n)`,
`R` upper triangular, and strictly positive diagonal `R i i > 0`. -/
theorem exists_qr_of_det_ne_zero {n : ℕ} (A : Matrix (Fin n) (Fin n) ℝ) (hA : A.det ≠ 0) :
    ∃ U R : Matrix (Fin n) (Fin n) ℝ,
      IsOrthogonal U ∧ R.IsUpperTriangular ∧ (∀ i : Fin n, 0 < R i i) ∧ A = U * R := by
  let f : Fin n → EuclideanSpace ℝ (Fin n) := fun j => WithLp.toLp 2 (fun i => A i j)
  have hfinrank : Module.finrank ℝ (EuclideanSpace ℝ (Fin n)) = Fintype.card (Fin n) := by
    simp
  have hlin_cols : LinearIndependent ℝ (fun j : Fin n => fun i : Fin n => A i j) :=
    Matrix.linearIndependent_cols_of_det_ne_zero hA
  have hlin_f : LinearIndependent ℝ f := by
    let e := (WithLp.linearEquiv 2 ℝ (Fin n → ℝ)).symm
    simpa [f, Function.comp_def, e] using hlin_cols.map' e.toLinearMap e.ker
  let b : OrthonormalBasis (Fin n) ℝ (EuclideanSpace ℝ (Fin n)) :=
    gramSchmidtOrthonormalBasis hfinrank f
  let U : Matrix (Fin n) (Fin n) ℝ := fun r c => (b c).ofLp r
  let R : Matrix (Fin n) (Fin n) ℝ := Uᵀ * A
  have hinner_U : ∀ i j : Fin n, (Uᵀ * U) i j = inner ℝ (b i) (b j) := by
    intro i j
    rw [Matrix.mul_apply]
    simp_rw [Matrix.transpose_apply]
    simp [U, EuclideanSpace.inner_eq_star_dotProduct, dotProduct, mul_comm]
  have hU_orth : IsOrthogonal U := by
    ext i j
    rw [hinner_U i j]
    by_cases hij : i = j
    · subst hij
      simp [b.orthonormal.1 i]
    · simp [hij, b.orthonormal.2 hij]
  have hinner_R : ∀ i j : Fin n, R i j = inner ℝ (b i) (f j) := by
    intro i j
    dsimp only [R]
    rw [Matrix.mul_apply]
    simp_rw [Matrix.transpose_apply]
    simp [U, f, EuclideanSpace.inner_eq_star_dotProduct, dotProduct, mul_comm]
  have hR_tri : R.IsUpperTriangular := by
    intro i j hij
    rw [hinner_R i j]
    exact gramSchmidtOrthonormalBasis_inv_triangular hfinrank f hij
  have hR_pos : ∀ i : Fin n, 0 < R i i := by
    intro i
    rw [hinner_R i i]
    have hg_ne : gramSchmidt ℝ f i ≠ 0 := gramSchmidt_ne_zero i hlin_f
    have hgn_ne : gramSchmidtNormed ℝ f i ≠ 0 := by
      unfold gramSchmidtNormed
      exact smul_ne_zero (inv_ne_zero (norm_ne_zero_iff.mpr hg_ne)) hg_ne
    have hbi : b i = gramSchmidtNormed ℝ f i :=
      gramSchmidtOrthonormalBasis_apply hfinrank hgn_ne
    rw [hbi, gramSchmidtNormed, real_inner_smul_left]
    have hinner_eq : inner ℝ (gramSchmidt ℝ f i) (f i) = ‖gramSchmidt ℝ f i‖ ^ 2 := by
      have hdecomp := gramSchmidt_def' ℝ f i
      conv_lhs => rw [hdecomp]
      rw [inner_add_right, inner_sum]
      have hsum0 : ∑ k ∈ Finset.Iio i,
          inner ℝ (gramSchmidt ℝ f i)
            ((ℝ ∙ gramSchmidt ℝ f k).starProjection (f i)) = 0 := by
        apply Finset.sum_eq_zero
        intro k hk
        have hmem : (ℝ ∙ gramSchmidt ℝ f k).starProjection (f i) ∈ ℝ ∙ gramSchmidt ℝ f k :=
          Submodule.coe_mem _
        rcases Submodule.mem_span_singleton.mp hmem with ⟨c, hc⟩
        rw [← hc, real_inner_smul_right,
          gramSchmidt_orthogonal ℝ f (ne_of_gt (Finset.mem_Iio.mp hk)), mul_zero]
      rw [hsum0, add_zero, real_inner_self_eq_norm_sq]
    rw [hinner_eq]
    have hnorm_pos : 0 < ‖gramSchmidt ℝ f i‖ := norm_pos_iff.mpr hg_ne
    have hsimp : ‖gramSchmidt ℝ f i‖⁻¹ * ‖gramSchmidt ℝ f i‖ ^ 2 = ‖gramSchmidt ℝ f i‖ := by
      field_simp [ne_of_gt hnorm_pos]
    simpa [hsimp] using hnorm_pos
  have hQR : A = U * R := by
    dsimp [R]
    rw [← Matrix.mul_assoc, hU_orth.mul_transpose, Matrix.one_mul]
  exact ⟨U, R, hU_orth, hR_tri, hR_pos, hQR⟩

/-- Hadamard / QR diagonal norm cap: every diagonal entry of `R` is bounded by the column norm. -/
theorem qr_diag_le_col_norm {b n : ℕ} {B : Matrix (Fin b) (Fin b) ℝ}
    {I J : Fin n ↪ Fin b} {U R : Matrix (Fin n) (Fin n) ℝ}
    (hU : IsOrthogonal U) (hQR : B.submatrix I J = U * R)
    (hcol : ∀ j : Fin b, ∑ r : Fin b, (B r j) ^ 2 ≤ 1) (i : Fin n) :
    R i i ≤ 1 := by
  have hsq_le : (R i i) ^ 2 ≤ 1 := by
    have h1 : (R i i) ^ 2 ≤ ∑ k : Fin n, (R k i) ^ 2 :=
      Finset.single_le_sum (fun k _ => sq_nonneg (R k i)) (Finset.mem_univ i)
    have hcol_R : ∑ k : Fin n, (R k i) ^ 2 = ∑ k : Fin n, ((U * R) k i) ^ 2 := by
      have h := hU.norm_sq_mulVec (fun k => R k i)
      simpa [Matrix.mulVec, dotProduct, Matrix.mul_apply] using h.symm
    have hsub : ∑ k : Fin n, (B (I k) (J i)) ^ 2 ≤ ∑ r : Fin b, (B r (J i)) ^ 2 := by
      calc
        ∑ k : Fin n, (B (I k) (J i)) ^ 2
            = ∑ r ∈ Finset.univ.map I, (B r (J i)) ^ 2 := by
              rw [Finset.sum_map]
        _ ≤ ∑ r : Fin b, (B r (J i)) ^ 2 :=
              Finset.sum_le_univ_sum_of_nonneg (fun r => sq_nonneg _)
    have hUR : ∀ k : Fin n, (U * R) k i = B (I k) (J i) := by
      intro k
      exact (congr_fun (congr_fun hQR k) i).symm
    calc
      (R i i) ^ 2 ≤ ∑ k : Fin n, (R k i) ^ 2 := h1
      _ = ∑ k : Fin n, ((U * R) k i) ^ 2 := hcol_R
      _ = ∑ k : Fin n, (B (I k) (J i)) ^ 2 := by simp_rw [hUR]
      _ ≤ ∑ r : Fin b, (B r (J i)) ^ 2 := hsub
      _ ≤ 1 := hcol (J i)
  nlinarith

/-- Product of positive QR diagonals equals `|det(B_{I, J})|`. -/
theorem qr_prod_diag_eq_abs_det {n : ℕ} {M U R : Matrix (Fin n) (Fin n) ℝ}
    (hU : IsOrthogonal U) (hR_tri : R.IsUpperTriangular)
    (hR_pos : ∀ i : Fin n, 0 < R i i) (hQR : M = U * R) :
    ∏ i : Fin n, R i i = |M.det| := by
  rw [hQR, Matrix.det_mul, abs_mul, hU.abs_det_eq_one, one_mul,
    Matrix.det_of_isUpperTriangular hR_tri, abs_of_pos]
  exact Finset.prod_pos (fun i _ => hR_pos i)

/-! ## Section 5: Correlated Joint Laws, Reverse-Order Revelation, and Theorem 9 -/

/-- Sign map `{false, true} -> {-1, +1}`. -/
def boolSign (b : Bool) : ℝ := if b then 1 else -1

/-- Sign vector `s(omega) in {-1, +1}^b`. -/
def signVec {b : ℕ} (ω : Fin b → Bool) : Fin b → ℝ := fun i => boolSign (ω i)

/-- Open-angle cosine cost `Y(s) = sum_l (-2 log_2 cos((pi / 4) (B s)_l))`. -/
noncomputable def openAngleCost {b : ℕ} (B : Matrix (Fin b) (Fin b) ℝ) (s : Fin b → ℝ) : ℝ :=
  ∑ l : Fin b, -2 * Real.log (Real.cos ((Real.pi / 4) * B.mulVec s l)) / Real.log 2

/-- Relative entropy `D_2(Q || unif)` in bits for a probability law `Q` on `{-1, +1}^b`. -/
noncomputable def klFromUniform {b : ℕ} (Q : (Fin b → Bool) → ℝ) : ℝ :=
  (∑ ω : Fin b → Bool, Q ω * Real.log ((2 : ℝ) ^ b * Q ω)) / Real.log 2

/-- One-step conditional variance lower bound `w_+ (d + t)^2 + w_- (-d + t)^2 >= p d^2 (1 - z^2)`. -/
theorem cond_sq_ge_var {wp wn d t : ℝ} (hwp : 0 ≤ wp) (hwn : 0 ≤ wn) :
    (wp + wn) * d ^ 2 * (1 - ((wp - wn) / (wp + wn)) ^ 2) ≤
      wp * (d + t) ^ 2 + wn * (-d + t) ^ 2 := by
  by_cases hp : wp + wn = 0
  · have hwp0 : wp = 0 := by linarith
    have hwn0 : wn = 0 := by linarith
    simp [hwp0, hwn0]
  · have hp_pos : 0 < wp + wn := lt_of_le_of_ne (by linarith) (Ne.symm hp)
    have hid : wp * (d + t) ^ 2 + wn * (-d + t) ^ 2 -
        (wp + wn) * d ^ 2 * (1 - ((wp - wn) / (wp + wn)) ^ 2) =
        (wp + wn) * (t + d * ((wp - wn) / (wp + wn))) ^ 2 := by
      field_simp [hp]
      ring
    have hnn : 0 ≤ (wp + wn) * (t + d * ((wp - wn) / (wp + wn))) ^ 2 := by positivity
    linarith

/-- One-step binary KL chain-rule identity at a single prefix cell. -/
theorem kl_chain_cell {k : ℕ} {wp wn : ℝ} (hwp : 0 ≤ wp) (hwn : 0 ≤ wn) :
    wp * Real.log ((2 : ℝ) ^ (k + 1) * wp) + wn * Real.log ((2 : ℝ) ^ (k + 1) * wn) =
      (wp + wn) * Real.log ((2 : ℝ) ^ k * (wp + wn)) +
        (wp + wn) * klBin2 ((wp - wn) / (wp + wn)) * Real.log 2 := by
  by_cases hp : wp + wn = 0
  · have hwp0 : wp = 0 := by linarith
    have hwn0 : wn = 0 := by linarith
    simp [hwp0, hwn0]
  · have hp_pos : 0 < wp + wn := lt_of_le_of_ne (by linarith) (Ne.symm hp)
    set p : ℝ := wp + wn
    set z : ℝ := (wp - wn) / p
    rw [klBin2_eq_explicit]
    have hl : Real.log 2 ≠ 0 := ne_of_gt log2_pos
    have hp_ne : p ≠ 0 := hp
    have h1z : 1 + z = 2 * wp / p := by
      dsimp only [z]; field_simp [hp_ne]; dsimp only [p]; ring
    have h2z : 1 - z = 2 * wn / p := by
      dsimp only [z]; field_simp [hp_ne]; dsimp only [p]; ring
    have hterm1 : wp * Real.log ((2 : ℝ) ^ (k + 1) * wp) =
        wp * Real.log ((2 : ℝ) ^ k * p) + wp * Real.log (1 + z) := by
      by_cases h0 : wp = 0
      · simp [h0]
      · have hwp_pos : 0 < wp := lt_of_le_of_ne hwp (Ne.symm h0)
        have harg : (2 : ℝ) ^ (k + 1) * wp = ((2 : ℝ) ^ k * p) * (1 + z) := by
          rw [h1z, pow_succ]
          field_simp [hp_ne]
        rw [harg, Real.log_mul (by positivity) (by rw [h1z]; positivity)]
        ring
    have hterm2 : wn * Real.log ((2 : ℝ) ^ (k + 1) * wn) =
        wn * Real.log ((2 : ℝ) ^ k * p) + wn * Real.log (1 - z) := by
      by_cases h0 : wn = 0
      · simp [h0]
      · have hwn_pos : 0 < wn := lt_of_le_of_ne hwn (Ne.symm h0)
        have harg : (2 : ℝ) ^ (k + 1) * wn = ((2 : ℝ) ^ k * p) * (1 - z) := by
          rw [h2z, pow_succ]
          field_simp [hp_ne]
        rw [harg, Real.log_mul (by positivity) (by rw [h2z]; positivity)]
        ring
    rw [hterm1, hterm2]
    have hfactor : p * (((1 + z) * Real.log (1 + z) + (1 - z) * Real.log (1 - z)) /
        (2 * Real.log 2)) * Real.log 2 =
        wp * Real.log (1 + z) + wn * Real.log (1 - z) := by
      rw [h1z, h2z]
      field_simp [hl, hp_ne]
    rw [hfactor]
    dsimp [p]
    ring

/-- Nonnegativity of KL divergence from the uniform distribution on any finite type of size `2^r`. -/
theorem kl_nonneg_of_card {α : Type*} [Fintype α] {r : ℕ}
    (hcard : Fintype.card α = 2 ^ r) {M : α → ℝ}
    (hM_nn : ∀ a, 0 ≤ M a) (hM_sum : ∑ a : α, M a = 1) :
    0 ≤ ∑ a : α, M a * Real.log ((2 : ℝ) ^ r * M a) := by
  have hterm : ∀ a : α, M a - ((2 : ℝ) ^ r)⁻¹ ≤ M a * Real.log ((2 : ℝ) ^ r * M a) := by
    intro a
    by_cases h0 : M a = 0
    · simp only [h0, mul_zero, zero_sub, Real.log_zero, neg_nonpos]
      positivity
    · have hpos : 0 < M a := lt_of_le_of_ne (hM_nn a) (Ne.symm h0)
      have hlog := Real.log_le_sub_one_of_pos
        (show 0 < ((2 : ℝ) ^ r * M a)⁻¹ by positivity)
      rw [Real.log_inv] at hlog
      have hmul := mul_le_mul_of_nonneg_left hlog (le_of_lt hpos)
      have hinv : M a * ((2 : ℝ) ^ r * M a)⁻¹ = ((2 : ℝ) ^ r)⁻¹ := by
        field_simp [ne_of_gt hpos]
      linarith
  have hsum : ∑ a : α, (M a - ((2 : ℝ) ^ r)⁻¹) ≤
      ∑ a : α, M a * Real.log ((2 : ℝ) ^ r * M a) :=
    Finset.sum_le_sum (fun a _ => hterm a)
  rw [Finset.sum_sub_distrib, hM_sum, Finset.sum_const, Finset.card_univ, hcard, nsmul_eq_mul] at hsum
  have hcancel : (2 ^ r : ℕ) * ((2 : ℝ) ^ r)⁻¹ = 1 := by
    push_cast
    field_simp
  linarith

/-- Reverse-order triangular sign revelation and conditional-entropy pressure induction
over arbitrary correlated probability laws `Q` on `(Fin n -> Bool) x (O -> Bool)`. -/
theorem triangular_revelation_lb {O : Type*} [Fintype O] [DecidableEq O] :
    ∀ (n : ℕ) (d : Fin n → ℝ) (_hd0 : ∀ i, 0 < d i) (_hd1 : ∀ i, d i ≤ 1)
      (tail : ∀ i : Fin n, ({ j : Fin n // i < j } → Bool) → (O → Bool) → ℝ)
      (Q : (Fin n → Bool) × (O → Bool) → ℝ)
      (_hQ_nn : ∀ p, 0 ≤ Q p) (_hQ_sum : ∑ p, Q p = 1),
      ∑ i : Fin n, (t0Const + t1Const * (Real.log (d i) / Real.log 2) + h0Const + slackConst) ≤
        aPrime * (∑ p : (Fin n → Bool) × (O → Bool), Q p *
            ∑ i : Fin n, (d i * boolSign (p.1 i) + tail i (fun j => p.1 j.1) p.2) ^ 2) +
          cConst * ((∑ p, Q p * Real.log ((2 : ℝ) ^ n * Q p) -
            ∑ η : O → Bool, (∑ τ : Fin n → Bool, Q (τ, η)) *
              Real.log (∑ τ : Fin n → Bool, Q (τ, η))) / Real.log 2)
  | 0, d, _, _, tail, Q, _, _ => by
      have hsum_eq : ∑ p : (Fin 0 → Bool) × (O → Bool),
          Q p * Real.log ((2 : ℝ) ^ 0 * Q p) =
          ∑ η : O → Bool, (∑ τ : Fin 0 → Bool, Q (τ, η)) *
            Real.log (∑ τ : Fin 0 → Bool, Q (τ, η)) := by
        rw [Fintype.sum_prod_type_right]
        refine Finset.sum_congr rfl fun η _ => ?_
        simp
      rw [hsum_eq, sub_self, zero_div, mul_zero, add_zero]
      simp
  | k + 1, d, hd0, hd1, tail, Q, hQ_nn, hQ_sum => by
      let eCons : Bool × (Fin k → Bool) ≃ (Fin (k + 1) → Bool) :=
        { toFun := fun p => Fin.cons p.1 p.2
          invFun := fun τ => (τ 0, Fin.tail τ)
          left_inv := fun ⟨b, τ'⟩ => by simp [Fin.tail_cons]
          right_inv := fun τ => Fin.cons_self_tail τ }
      let M : (Fin k → Bool) × (O → Bool) → ℝ :=
        fun q => Q (Fin.cons true q.1, q.2) + Q (Fin.cons false q.1, q.2)
      have hM_nn : ∀ q, 0 ≤ M q := fun q => add_nonneg (hQ_nn _) (hQ_nn _)
      have hsum_split : ∀ (f : (Fin (k + 1) → Bool) × (O → Bool) → ℝ),
          ∑ p, f p = ∑ q : (Fin k → Bool) × (O → Bool),
            (f (Fin.cons true q.1, q.2) + f (Fin.cons false q.1, q.2)) := by
        intro f
        have h1 : ∑ p : (Fin (k + 1) → Bool) × (O → Bool), f p =
            ∑ x : (Bool × (Fin k → Bool)) × (O → Bool), f (eCons x.1, x.2) :=
          (Fintype.sum_equiv (Equiv.prodCongr eCons (Equiv.refl _))
            (fun x => f (eCons x.1, x.2)) f (fun _ => rfl)).symm
        rw [h1, Fintype.sum_prod_type, Fintype.sum_prod_type]
        simp_rw [Fintype.sum_prod_type]
        rw [Fintype.sum_bool]
        simp_rw [Finset.sum_add_distrib]
        rfl
      have hM_sum : ∑ q, M q = 1 := by
        rw [← hQ_sum, hsum_split]
      have hMO_eq : ∀ η : O → Bool,
          ∑ τ : Fin (k + 1) → Bool, Q (τ, η) = ∑ τ' : Fin k → Bool, M (τ', η) := by
        intro η
        have h1 : ∑ τ : Fin (k + 1) → Bool, Q (τ, η) =
            ∑ x : Bool × (Fin k → Bool), Q (eCons x, η) :=
          (Fintype.sum_equiv eCons (fun x => Q (eCons x, η)) (fun τ => Q (τ, η)) (fun _ => rfl)).symm
        rw [h1, Fintype.sum_prod_type, Fintype.sum_bool, ← Finset.sum_add_distrib]
        rfl
      -- Build the reduced tail on `Fin k`
      let tail' : ∀ i : Fin k, ({ j : Fin k // i < j } → Bool) → (O → Bool) → ℝ :=
        fun i rest η => tail i.succ (fun j =>
          rest ⟨j.1.pred (ne_of_gt (lt_of_le_of_lt (Fin.zero_le _) j.2)),
            by
              have hj := j.2
              have hpred : (j.1.pred (ne_of_gt (lt_of_le_of_lt (Fin.zero_le _) j.2))).succ = j.1 :=
                Fin.succ_pred _ _
              exact Fin.succ_lt_succ_iff.mp (hpred.symm ▸ hj)⟩) η
      -- Note that for `i.succ` and `τ = Fin.cons b τ'`, `tail i.succ` depends only on `τ'`
      have htail_succ : ∀ (b : Bool) (τ' : Fin k → Bool) (η : O → Bool) (i : Fin k),
          tail i.succ (fun j => (Fin.cons b τ' : Fin (k + 1) → Bool) j.1) η =
            tail' i (fun j => τ' j.1) η := by
        intro b τ' η i
        dsimp [tail']
        congr 1
        funext j
        have hne : j.1 ≠ 0 := ne_of_gt (lt_of_le_of_lt (Fin.zero_le _) j.2)
        have hsucc : (j.1.pred hne).succ = j.1 := Fin.succ_pred _ _
        conv_lhs => rw [← hsucc, Fin.cons_succ]
      -- And for `i = 0`, `tail 0` depends only on `τ'`
      let t0Fn : (Fin k → Bool) × (O → Bool) → ℝ :=
        fun q => tail 0 (fun j => q.1 (j.1.pred (ne_of_gt j.2))) q.2
      have htail_zero : ∀ (b : Bool) (τ' : Fin k → Bool) (η : O → Bool),
          tail 0 (fun j => (Fin.cons b τ' : Fin (k + 1) → Bool) j.1) η = t0Fn (τ', η) := by
        intro b τ' η
        dsimp [t0Fn]
        congr 1
        funext j
        have hne : j.1 ≠ 0 := ne_of_gt j.2
        have hsucc : (j.1.pred hne).succ = j.1 := Fin.succ_pred _ _
        conv_lhs => rw [← hsucc, Fin.cons_succ]
      -- Apply the induction hypothesis to `k` with marginal `M`
      have hIH := triangular_revelation_lb k (fun i => d i.succ)
        (fun i => hd0 i.succ) (fun i => hd1 i.succ) tail' M hM_nn hM_sum
      -- Split the energy sum into `i = 0` and `i = i'.succ`
      have henergy_split :
          ∑ p : (Fin (k + 1) → Bool) × (O → Bool), Q p *
              ∑ i : Fin (k + 1), (d i * boolSign (p.1 i) + tail i (fun j => p.1 j.1) p.2) ^ 2 =
          (∑ q : (Fin k → Bool) × (O → Bool),
              (Q (Fin.cons true q.1, q.2) * (d 0 + t0Fn q) ^ 2 +
               Q (Fin.cons false q.1, q.2) * (-(d 0) + t0Fn q) ^ 2)) +
          ∑ q : (Fin k → Bool) × (O → Bool), M q *
              ∑ i : Fin k, (d i.succ * boolSign (q.1 i) + tail' i (fun j => q.1 j.1) q.2) ^ 2 := by
        rw [hsum_split]
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun q _ => ?_
        rw [Fin.sum_univ_succ, Fin.sum_univ_succ]
        simp_rw [Fin.cons_zero, Fin.cons_succ, htail_zero, htail_succ]
        dsimp [M, boolSign]
        ring
      -- Split the KL sum using `kl_chain_cell`
      let zFn : (Fin k → Bool) × (O → Bool) → ℝ :=
        fun q => (Q (Fin.cons true q.1, q.2) - Q (Fin.cons false q.1, q.2)) / M q
      have hkl_split :
          ∑ p : (Fin (k + 1) → Bool) × (O → Bool), Q p * Real.log ((2 : ℝ) ^ (k + 1) * Q p) =
            (∑ q : (Fin k → Bool) × (O → Bool), M q * Real.log ((2 : ℝ) ^ k * M q)) +
            (∑ q : (Fin k → Bool) × (O → Bool), M q * klBin2 (zFn q)) * Real.log 2 := by
        rw [hsum_split]
        have hstep : ∀ q : (Fin k → Bool) × (O → Bool),
            Q (Fin.cons true q.1, q.2) *
                Real.log ((2 : ℝ) ^ (k + 1) * Q (Fin.cons true q.1, q.2)) +
              Q (Fin.cons false q.1, q.2) *
                Real.log ((2 : ℝ) ^ (k + 1) * Q (Fin.cons false q.1, q.2)) =
            M q * Real.log ((2 : ℝ) ^ k * M q) + M q * klBin2 (zFn q) * Real.log 2 :=
          fun q => kl_chain_cell (hQ_nn _) (hQ_nn _)
        simp_rw [hstep, Finset.sum_add_distrib, ← Finset.sum_mul]
      -- Bound the `i = 0` energy + KL contribution cell by cell
      have hstep0 :
          t0Const + t1Const * (Real.log (d 0) / Real.log 2) + h0Const + slackConst ≤
            aPrime * (∑ q : (Fin k → Bool) × (O → Bool),
              (Q (Fin.cons true q.1, q.2) * (d 0 + t0Fn q) ^ 2 +
               Q (Fin.cons false q.1, q.2) * (-(d 0) + t0Fn q) ^ 2)) +
            cConst * (∑ q : (Fin k → Bool) × (O → Bool), M q * klBin2 (zFn q)) := by
        have hcell : ∀ q : (Fin k → Bool) × (O → Bool),
            M q * (t0Const + t1Const * (Real.log (d 0) / Real.log 2) + h0Const + slackConst) ≤
              aPrime * (Q (Fin.cons true q.1, q.2) * (d 0 + t0Fn q) ^ 2 +
                Q (Fin.cons false q.1, q.2) * (-(d 0) + t0Fn q) ^ 2) +
              cConst * (M q * klBin2 (zFn q)) := by
          intro q
          have hvar := cond_sq_ge_var (d := d 0) (t := t0Fn q)
            (hQ_nn (Fin.cons true q.1, q.2)) (hQ_nn (Fin.cons false q.1, q.2))
          have hz_abs : |zFn q| ≤ 1 := by
            by_cases hm : M q = 0
            · simp [zFn, hm]
            · have hm_pos : 0 < M q := lt_of_le_of_ne (hM_nn q) (Ne.symm hm)
              rw [abs_le]
              constructor
              · dsimp [zFn, M]; rw [le_div_iff₀ hm_pos]; linarith [hQ_nn (Fin.cons true q.1, q.2)]
              · dsimp [zFn, M]; rw [div_le_iff₀ hm_pos]; linarith [hQ_nn (Fin.cons false q.1, q.2)]
          have hklq := klBin2_ge_quartic (zFn q) hz_abs
          have hsc := scalarPressure_universal_lb (d 0) (zFn q) (hd0 0) (hd1 0) hz_abs
          have hap_nn : 0 ≤ aPrime := le_of_lt aPrime_pos
          have hc_nn : 0 ≤ cConst := le_of_lt cConst_pos
          have hMq_nn : 0 ≤ M q := hM_nn q
          calc
            M q * (t0Const + t1Const * (Real.log (d 0) / Real.log 2) + h0Const + slackConst)
                ≤ M q * scalarPressure (d 0) (zFn q) :=
                  mul_le_mul_of_nonneg_left hsc hMq_nn
            _ = aPrime * (M q * (d 0) ^ 2 * (1 - (zFn q) ^ 2)) +
                  cConst * (M q * (((zFn q) ^ 2 / 2 + (zFn q) ^ 4 / 12) / Real.log 2)) := by
                  unfold scalarPressure; ring
            _ ≤ aPrime * (Q (Fin.cons true q.1, q.2) * (d 0 + t0Fn q) ^ 2 +
                  Q (Fin.cons false q.1, q.2) * (-(d 0) + t0Fn q) ^ 2) +
                cConst * (M q * klBin2 (zFn q)) := by
                  have h1 : aPrime * (M q * (d 0) ^ 2 * (1 - (zFn q) ^ 2)) ≤
                      aPrime * (Q (Fin.cons true q.1, q.2) * (d 0 + t0Fn q) ^ 2 +
                        Q (Fin.cons false q.1, q.2) * (-(d 0) + t0Fn q) ^ 2) :=
                    mul_le_mul_of_nonneg_left hvar hap_nn
                  have h2 : cConst * (M q * (((zFn q) ^ 2 / 2 + (zFn q) ^ 4 / 12) / Real.log 2)) ≤
                      cConst * (M q * klBin2 (zFn q)) :=
                    mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hklq hMq_nn) hc_nn
                  linarith
        have hsum_cells := Finset.sum_le_sum (s := Finset.univ) (fun q _ => hcell q)
        rw [← Finset.sum_mul, hM_sum, one_mul, Finset.sum_add_distrib, ← Finset.mul_sum,
          ← Finset.mul_sum] at hsum_cells
        exact hsum_cells
      -- Combine `i = 0` and the induction hypothesis `hIH`
      rw [Fin.sum_univ_succ, henergy_split, hkl_split]
      simp_rw [hMO_eq]
      have hl : Real.log 2 ≠ 0 := ne_of_gt log2_pos
      have hdiv_split :
          ((∑ q, M q * Real.log ((2 : ℝ) ^ k * M q)) +
              (∑ q, M q * klBin2 (zFn q)) * Real.log 2 -
            ∑ η : O → Bool, (∑ τ' : Fin k → Bool, M (τ', η)) *
              Real.log (∑ τ' : Fin k → Bool, M (τ', η))) / Real.log 2 =
          ((∑ q, M q * Real.log ((2 : ℝ) ^ k * M q)) -
            ∑ η : O → Bool, (∑ τ' : Fin k → Bool, M (τ', η)) *
              Real.log (∑ τ' : Fin k → Bool, M (τ', η))) / Real.log 2 +
          ∑ q, M q * klBin2 (zFn q) := by
        rw [show (∑ q, M q * Real.log ((2 : ℝ) ^ k * M q)) +
              (∑ q, M q * klBin2 (zFn q)) * Real.log 2 -
            ∑ η : O → Bool, (∑ τ' : Fin k → Bool, M (τ', η)) *
              Real.log (∑ τ' : Fin k → Bool, M (τ', η)) =
            ((∑ q, M q * Real.log ((2 : ℝ) ^ k * M q)) -
            ∑ η : O → Bool, (∑ τ' : Fin k → Bool, M (τ', η)) *
              Real.log (∑ τ' : Fin k → Bool, M (τ', η))) +
            (∑ q, M q * klBin2 (zFn q)) * Real.log 2 by ring,
          add_div, mul_div_cancel_right₀ _ hl]
      rw [hdiv_split]
      linarith

/-- Theorem 9 (W20-07), finite-`b` universal determinant and conditional-entropy pressure
obstruction for ANY real `b x b` matrix `B` with column Euclidean norms `<= 1`, ANY
invertible `n x n` minor `B_{I, J}`, and ANY correlated probability law `Q` on `{-1, +1}^b`. -/
theorem universal_det_entropy_finite_lb {b n : ℕ} (hb : 0 < b)
    (B : Matrix (Fin b) (Fin b) ℝ)
    (I J : Fin n ↪ Fin b)
    (hdet : (B.submatrix I J).det ≠ 0)
    (hcol : ∀ j : Fin b, ∑ r : Fin b, (B r j) ^ 2 ≤ 1)
    (Q : (Fin b → Bool) → ℝ)
    (hQ_nn : ∀ ω, 0 ≤ Q ω) (hQ_sum : ∑ ω, Q ω = 1)
    (hopen : ∀ ω, Q ω ≠ 0 → ∀ l : Fin b, |(Real.pi / 4) * B.mulVec (signVec ω) l| < Real.pi / 2) :
    (n : ℝ) * (t0Const + slackConst) - ((b - n : ℕ) : ℝ) * h0Const +
        t1Const * (Real.log |(B.submatrix I J).det| / Real.log 2) ≤
      (∑ ω : Fin b → Bool, Q ω * openAngleCost B (signVec ω)) + cConst * klFromUniform Q := by
  -- Step 1: QR factorization of the invertible minor `B_{I, J}`
  obtain ⟨U, R, hU, hR_tri, hR_pos, hQR⟩ := exists_qr_of_det_ne_zero (B.submatrix I J) hdet
  have hR_le : ∀ i : Fin n, R i i ≤ 1 := fun i => qr_diag_le_col_norm hU hQR hcol i
  have hprod_det : ∏ i : Fin n, R i i = |(B.submatrix I J).det| :=
    qr_prod_diag_eq_abs_det hU hR_tri hR_pos hQR
  -- Step 2: Quartic tangent lower bound over all `b` rows (Step A)
  have hstepA : aPrime * (∑ ω : Fin b → Bool, Q ω * ∑ l : Fin b, (B.mulVec (signVec ω) l) ^ 2) -
      (b : ℝ) * h0Const ≤ ∑ ω : Fin b → Bool, Q ω * openAngleCost B (signVec ω) := by
    have hpt : ∀ ω : Fin b → Bool,
        Q ω * (aPrime * (∑ l : Fin b, (B.mulVec (signVec ω) l) ^ 2) - (b : ℝ) * h0Const) ≤
          Q ω * openAngleCost B (signVec ω) := by
      intro ω
      by_cases h0 : Q ω = 0
      · simp [h0]
      · exact mul_le_mul_of_nonneg_left
          (open_angle_cost_tangent_lb hb (B.mulVec (signVec ω)) (hopen ω h0)) (hQ_nn ω)
    have hsum := Finset.sum_le_sum (s := Finset.univ) (fun ω _ => hpt ω)
    have hlhs :
        ∑ ω : Fin b → Bool,
            Q ω * (aPrime * (∑ l : Fin b, (B.mulVec (signVec ω) l) ^ 2) - (b : ℝ) * h0Const) =
        aPrime * (∑ ω : Fin b → Bool, Q ω * ∑ l : Fin b, (B.mulVec (signVec ω) l) ^ 2) -
          (b : ℝ) * h0Const := by
      simp_rw [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, hQ_sum, one_mul]
      congr 1
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun ω _ => by ring
    linarith
  -- Step 3: Split `Fin b` into `Fin n` (via `J`) and `O = { k : Fin b // k ∉ range J }`
  let O := { k : Fin b // k ∉ Set.range J }
  have hcard_range : (Finset.univ.map J).card = n := by simp
  have hn_le_b : n ≤ b := by
    simpa [hcard_range] using (Finset.card_le_univ (Finset.univ.map J))
  have hcard_O : Fintype.card O = b - n := by
    have h1 : Fintype.card O = (Finset.univ.filter (fun k : Fin b => k ∉ Set.range J)).card :=
      Fintype.card_subtype _
    have hfilt : Finset.univ.filter (fun k : Fin b => k ∉ Set.range J) =
        Finset.univ \ Finset.univ.map J := by
      ext k
      simp [Set.mem_range]
    rw [h1, hfilt, Finset.card_sdiff_of_subset (Finset.subset_univ _), Finset.card_univ,
      Fintype.card_fin, hcard_range]
  have hcard_O_bool : Fintype.card (O → Bool) = 2 ^ (b - n) := by
    simp [hcard_O]
  let eCol : Fin n ⊕ O ≃ Fin b :=
    (Equiv.sumCongr (Equiv.ofInjective J J.injective) (Equiv.refl O)).trans
      (Equiv.Set.sumCompl (Set.range J))
  let eOmega : (Fin n → Bool) × (O → Bool) ≃ (Fin b → Bool) :=
    (Equiv.sumArrowEquivProdArrow (Fin n) O Bool).symm.trans
      (Equiv.arrowCongr eCol (Equiv.refl Bool))
  have heOmega_J : ∀ (τ : Fin n → Bool) (η : O → Bool) (j : Fin n),
      eOmega (τ, η) (J j) = τ j := by
    intro τ η j
    have he : eCol (Sum.inl j) = J j := rfl
    have he' : eCol.symm (J j) = Sum.inl j := by
      rw [← he, Equiv.symm_apply_apply]
    simp [eOmega, he']
  have heOmega_O : ∀ (τ : Fin n → Bool) (η : O → Bool) (o : O),
      eOmega (τ, η) o.1 = η o := by
    intro τ η o
    have he : eCol (Sum.inr o) = o.1 := rfl
    have he' : eCol.symm o.1 = Sum.inr o := by
      rw [← he, Equiv.symm_apply_apply]
    simp [eOmega, he']
  -- Step 4: Projection onto rows `I` and orthogonal rotation by `U^T` (Step B)
  let tail : ∀ i : Fin n, ({ j : Fin n // i < j } → Bool) → (O → Bool) → ℝ :=
    fun i rest η =>
      (∑ j : { j : Fin n // i < j }, R i j.1 * boolSign (rest j)) +
      ∑ o : O, (Uᵀ * B.submatrix I Subtype.val) i o * boolSign (η o)
  have hproj_energy : ∀ (τ : Fin n → Bool) (η : O → Bool),
      ∑ i : Fin n, (R i i * boolSign (τ i) + tail i (fun j => τ j.1) η) ^ 2 ≤
        ∑ l : Fin b, (B.mulVec (signVec (eOmega (τ, η))) l) ^ 2 := by
    intro τ η
    let v : Fin n → ℝ := fun r => B.mulVec (signVec (eOmega (τ, η))) (I r)
    have hv_eq : ∀ i : Fin n,
        Uᵀ.mulVec v i = R i i * boolSign (τ i) + tail i (fun j => τ j.1) η := by
      intro i
      -- Expand `Uᵀ.mulVec v i` over `Fin b` via `eCol`
      have hv_split : ∀ r : Fin n,
          v r = (∑ j : Fin n, B (I r) (J j) * boolSign (τ j)) +
            ∑ o : O, B (I r) o.1 * boolSign (η o) := by
        intro r
        dsimp [v, Matrix.mulVec, dotProduct, signVec]
        rw [← Fintype.sum_equiv eCol _ _ (fun _ => rfl), Fintype.sum_sum_type]
        congr 1
        · refine Finset.sum_congr rfl fun j _ => ?_
          have h1 : eCol (Sum.inl j) = J j := rfl
          rw [h1, heOmega_J]
        · refine Finset.sum_congr rfl fun o _ => ?_
          have h1 : eCol (Sum.inr o) = o.1 := rfl
          rw [h1, heOmega_O]
      calc
        Uᵀ.mulVec v i
            = ∑ r : Fin n, U r i * v r := by simp [Matrix.mulVec, dotProduct]
        _ = (∑ r : Fin n, ∑ j : Fin n, U r i * (B (I r) (J j) * boolSign (τ j))) +
              ∑ r : Fin n, ∑ o : O, U r i * (B (I r) o.1 * boolSign (η o)) := by
            simp_rw [hv_split, mul_add, Finset.sum_add_distrib, Finset.mul_sum]
        _ = (∑ j : Fin n, R i j * boolSign (τ j)) +
              ∑ o : O, (Uᵀ * B.submatrix I Subtype.val) i o * boolSign (η o) := by
            congr 1
            · rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun j _ => ?_
              have hRij : R i j = ∑ r : Fin n, U r i * B (I r) (J j) := by
                have hUR : Uᵀ * B.submatrix I J = R := by
                  rw [hQR, ← Matrix.mul_assoc, hU, Matrix.one_mul]
                simpa [Matrix.mul_apply] using (congr_fun (congr_fun hUR i) j).symm
              rw [hRij, Finset.sum_mul]
              refine Finset.sum_congr rfl fun r _ => by ring
            · rw [Finset.sum_comm]
              refine Finset.sum_congr rfl fun o _ => ?_
              simp only [Matrix.mul_apply, Matrix.transpose_apply, Matrix.submatrix_apply,
                Finset.sum_mul]
              refine Finset.sum_congr rfl fun r _ => by ring
        _ = R i i * boolSign (τ i) + tail i (fun j => τ j.1) η := by
            dsimp [tail]
            rw [← add_assoc]
            congr 1
            have hsplit : ∑ j : Fin n, R i j * boolSign (τ j) =
                R i i * boolSign (τ i) +
                  ∑ j : { j : Fin n // i < j }, R i j.1 * boolSign (τ j.1) := by
              rw [← Finset.add_sum_erase _ _ (Finset.mem_univ i)]
              congr 1
              rw [← Finset.sum_filter_add_sum_filter_not (Finset.univ.erase i) (fun j => i < j)]
              have hzero : ∑ j ∈ (Finset.univ.erase i).filter (fun j => ¬ i < j),
                  R i j * boolSign (τ j) = 0 := by
                apply Finset.sum_eq_zero
                intro j hj
                simp only [Finset.mem_filter, Finset.mem_erase] at hj
                have hlt : j < i := lt_of_le_of_ne (not_lt.mp hj.2) hj.1.1
                rw [hR_tri hlt, zero_mul]
              rw [hzero, add_zero]
              refine Finset.sum_bij (fun j hj => ⟨j, (Finset.mem_filter.mp hj).2⟩) ?_ ?_ ?_ ?_
              · intro _ _; exact Finset.mem_univ _
              · intro _ _ _ _ h; exact congrArg Subtype.val h
              · intro ⟨j, hj⟩ _
                exact ⟨j, Finset.mem_filter.mpr ⟨Finset.mem_erase.mpr ⟨ne_of_gt hj,
                  Finset.mem_univ _⟩, hj⟩, rfl⟩
              · intro _ _; rfl
            exact hsplit
    calc
      ∑ i : Fin n, (R i i * boolSign (τ i) + tail i (fun j => τ j.1) η) ^ 2
          = ∑ i : Fin n, (Uᵀ.mulVec v i) ^ 2 := by simp_rw [hv_eq]
      _ = ∑ r : Fin n, (v r) ^ 2 := hU.transpose.norm_sq_mulVec v
      _ = ∑ l ∈ Finset.univ.map I, (B.mulVec (signVec (eOmega (τ, η))) l) ^ 2 := by
          rw [Finset.sum_map]
      _ ≤ ∑ l : Fin b, (B.mulVec (signVec (eOmega (τ, η))) l) ^ 2 :=
          Finset.sum_le_univ_sum_of_nonneg (fun l => sq_nonneg _)
  -- Step 5: Apply reverse-order triangular revelation to `Q' = Q ∘ eOmega`
  let Q' : (Fin n → Bool) × (O → Bool) → ℝ := fun p => Q (eOmega p)
  have hQ'_nn : ∀ p, 0 ≤ Q' p := fun p => hQ_nn (eOmega p)
  have hQ'_sum : ∑ p, Q' p = 1 := by
    rw [← hQ_sum]
    exact Fintype.sum_equiv eOmega _ _ (fun _ => rfl)
  have hrev := triangular_revelation_lb n (fun i => R i i) hR_pos hR_le tail Q' hQ'_nn hQ'_sum
  -- Step 6: Compare KL on `Fin b` with the conditional KL plus `D_2(M_O || unif_O) >= 0`
  let MO : (O → Bool) → ℝ := fun η => ∑ τ : Fin n → Bool, Q' (τ, η)
  have hMO_nn : ∀ η, 0 ≤ MO η := fun η => Finset.sum_nonneg (fun τ _ => hQ'_nn (τ, η))
  have hMO_sum : ∑ η, MO η = 1 := by
    simpa [MO, Fintype.sum_prod_type_right] using hQ'_sum
  have hMO_kl_nn : 0 ≤ ∑ η : O → Bool, MO η * Real.log ((2 : ℝ) ^ (b - n) * MO η) :=
    kl_nonneg_of_card hcard_O_bool hMO_nn hMO_sum
  have hkl_ge :
      (∑ p, Q' p * Real.log ((2 : ℝ) ^ n * Q' p) - ∑ η, MO η * Real.log (MO η)) / Real.log 2 ≤
        klFromUniform Q := by
    unfold klFromUniform
    apply div_le_div_of_nonneg_right _ (le_of_lt log2_pos)
    have hreidx : ∑ ω : Fin b → Bool, Q ω * Real.log ((2 : ℝ) ^ b * Q ω) =
        ∑ p, Q' p * Real.log ((2 : ℝ) ^ b * Q' p) :=
      (Fintype.sum_equiv eOmega _ _ (fun _ => rfl)).symm
    rw [hreidx]
    have hpow_split : (2 : ℝ) ^ b = (2 : ℝ) ^ (b - n) * (2 : ℝ) ^ n := by
      rw [← pow_add, Nat.sub_add_cancel hn_le_b]
    have hterm_Q : ∀ p, Q' p * Real.log ((2 : ℝ) ^ b * Q' p) =
        Q' p * Real.log ((2 : ℝ) ^ n * Q' p) + Q' p * ((b - n : ℕ) * Real.log 2) := by
      intro p
      by_cases h0 : Q' p = 0
      · simp [h0]
      · have hp : 0 < Q' p := lt_of_le_of_ne (hQ'_nn p) (Ne.symm h0)
        rw [hpow_split, mul_assoc, Real.log_mul (by positivity) (by positivity), Real.log_pow]
        ring
    have hterm_M : ∀ η, MO η * Real.log ((2 : ℝ) ^ (b - n) * MO η) =
        MO η * Real.log (MO η) + MO η * ((b - n : ℕ) * Real.log 2) := by
      intro η
      by_cases h0 : MO η = 0
      · simp [h0]
      · have hp : 0 < MO η := lt_of_le_of_ne (hMO_nn η) (Ne.symm h0)
        rw [Real.log_mul (by positivity) (ne_of_gt hp), Real.log_pow]
        ring
    simp_rw [hterm_Q, Finset.sum_add_distrib, ← Finset.sum_mul, hQ'_sum, one_mul]
    simp_rw [hterm_M, Finset.sum_add_distrib, ← Finset.sum_mul, hMO_sum, one_mul] at hMO_kl_nn
    linarith
  -- Step 7: Combine energy projection, revelation bound, KL bound, and `log |det|` identity
  have henergy_ge :
      ∑ p, Q' p * ∑ i : Fin n, (R i i * boolSign (p.1 i) + tail i (fun j => p.1 j.1) p.2) ^ 2 ≤
        ∑ ω : Fin b → Bool, Q ω * ∑ l : Fin b, (B.mulVec (signVec ω) l) ^ 2 := by
    rw [← Fintype.sum_equiv eOmega _ _ (fun _ => rfl)]
    exact Finset.sum_le_sum fun p _ =>
      mul_le_mul_of_nonneg_left (hproj_energy p.1 p.2) (hQ'_nn p)
  have hlog_det :
      ∑ i : Fin n, (t0Const + t1Const * (Real.log (R i i) / Real.log 2) + h0Const + slackConst) =
        (n : ℝ) * (t0Const + h0Const + slackConst) +
          t1Const * (Real.log |(B.submatrix I J).det| / Real.log 2) := by
    have hlog_prod : ∑ i : Fin n, Real.log (R i i) = Real.log |(B.submatrix I J).det| := by
      rw [← hprod_det, Real.log_prod (fun i _ => ne_of_gt (hR_pos i))]
    calc
      ∑ i : Fin n, (t0Const + t1Const * (Real.log (R i i) / Real.log 2) + h0Const + slackConst)
          = ∑ i : Fin n, ((t0Const + h0Const + slackConst) +
              (t1Const / Real.log 2) * Real.log (R i i)) := by
            refine Finset.sum_congr rfl fun i _ => by ring
      _ = (n : ℝ) * (t0Const + h0Const + slackConst) +
            (t1Const / Real.log 2) * ∑ i : Fin n, Real.log (R i i) := by
            rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
              nsmul_eq_mul, Finset.mul_sum]
      _ = (n : ℝ) * (t0Const + h0Const + slackConst) +
            t1Const * (Real.log |(B.submatrix I J).det| / Real.log 2) := by
            rw [hlog_prod]; ring
  have hbn_cast : ((b - n : ℕ) : ℝ) = (b : ℝ) - (n : ℝ) := Nat.cast_sub hn_le_b
  have hap_nn : 0 ≤ aPrime := le_of_lt aPrime_pos
  have hc_nn : 0 ≤ cConst := le_of_lt cConst_pos
  have hmul_E := mul_le_mul_of_nonneg_left henergy_ge hap_nn
  have hmul_KL := mul_le_mul_of_nonneg_left hkl_ge hc_nn
  rw [hbn_cast]
  linarith

/-- Asymptotic Theorem 9 rate obstruction: if a sequence of finite-`b` pressures `p_k`
satisfies the normalized finite-`b` lower bound with `n_k / b_k -> 1` and
`(1 / b_k) log_2 |det(B_{I_k, J_k})| >= -x - eps_k` (`eps_k -> 0`), then any limit `p`
obeys `p >= t_0 - t_1 x + 1 / 100000` and `betaDetEntropy x p > 231507 / 100000`. -/
theorem universal_det_entropy_asymptotic_obstruction
    {x p : ℝ} (hx : 0 ≤ x)
    (b n : ℕ → ℕ) (pSeq logDetPerBit eps : ℕ → ℝ)
    (hb_pos : ∀ k, 0 < b k)
    (hn_le : ∀ k, n k ≤ b k)
    (hfin : ∀ k,
      ((n k : ℝ) / (b k : ℝ)) * (t0Const + slackConst) -
        (((b k - n k : ℕ) : ℝ) / (b k : ℝ)) * h0Const +
        t1Const * logDetPerBit k ≤ pSeq k)
    (hminor : ∀ k, -x - eps k ≤ logDetPerBit k)
    (hratio : Filter.Tendsto (fun k => (n k : ℝ) / (b k : ℝ)) Filter.atTop (nhds 1))
    (heps : Filter.Tendsto eps Filter.atTop (nhds 0))
    (hp_lim : Filter.Tendsto pSeq Filter.atTop (nhds p)) :
    t0Const - t1Const * x + slackConst ≤ p ∧ (231507 : ℝ) / 100000 < betaDetEntropy x p := by
  have hlb_seq : ∀ k,
      ((n k : ℝ) / (b k : ℝ)) * (t0Const + slackConst) -
        (1 - (n k : ℝ) / (b k : ℝ)) * h0Const +
        t1Const * (-x - eps k) ≤ pSeq k := by
    intro k
    have h1 := hfin k
    have h2 : t1Const * (-x - eps k) ≤ t1Const * logDetPerBit k :=
      mul_le_mul_of_nonneg_left (hminor k) (le_of_lt t1Const_pos)
    have hbn : (((b k - n k : ℕ) : ℝ) / (b k : ℝ)) = 1 - (n k : ℝ) / (b k : ℝ) := by
      rw [Nat.cast_sub (hn_le k), sub_div, div_self (ne_of_gt (Nat.cast_pos.mpr (hb_pos k)))]
    rw [hbn] at h1
    linarith
  have htend_lb : Filter.Tendsto
      (fun k => ((n k : ℝ) / (b k : ℝ)) * (t0Const + slackConst) -
        (1 - (n k : ℝ) / (b k : ℝ)) * h0Const + t1Const * (-x - eps k))
      Filter.atTop (nhds (t0Const - t1Const * x + slackConst)) := by
    have h1 := hratio.mul_const (t0Const + slackConst)
    have h2 := (tendsto_const_nhds (x := (1 : ℝ)).sub hratio).mul_const h0Const
    have h3 := (tendsto_const_nhds (x := -x).sub heps).const_mul t1Const
    have h4 := (h1.sub h2).add h3
    rw [show t0Const - t1Const * x + slackConst =
      1 * (t0Const + slackConst) - (1 - 1) * h0Const + t1Const * (-x - 0) by ring]
    exact h4
  have hp_ge : t0Const - t1Const * x + slackConst ≤ p :=
    le_of_tendsto_of_tendsto htend_lb hp_lim (Filter.Eventually.of_forall hlb_seq)
  exact ⟨hp_ge, betaDetEntropy_gt_231507 x p hx hp_ge⟩

/-! ## Section 6: Orthogonal-Frame Sequences `u_i in O(d)` (Corollary 10) -/

/-- Scalar Fibonacci-type recurrence `g_0 = 1`, `g_1 = sqrt(U)`,
`g_{n + 2} = sqrt(U) g_{n + 1} + g_n`. -/
noncomputable def gRec (U : ℝ) : ℕ → ℝ
  | 0 => 1
  | 1 => Real.sqrt U
  | n + 2 => Real.sqrt U * gRec U (n + 1) + gRec U n

theorem Q_U_pos {U : ℝ} (hU : 1 ≤ U) : 0 < Q_U U := by
  unfold Q_U
  have h1 : 0 < Real.sqrt U := Real.sqrt_pos.mpr (by linarith)
  have h2 : 0 < Real.sqrt (U + 4) := Real.sqrt_pos.mpr (by linarith)
  linarith

theorem Q_U_gt_one {U : ℝ} (hU : 1 ≤ U) : 1 < Q_U U := by
  unfold Q_U
  have h1 : (1 : ℝ) ≤ Real.sqrt U := by
    rw [Real.le_sqrt (by norm_num) (by linarith)]; linarith
  have h2 : (2 : ℝ) < Real.sqrt (U + 4) := by
    rw [Real.lt_sqrt (by norm_num)]; linarith
  linarith

theorem x_U_nonneg {U : ℝ} (hU : 1 ≤ U) : 0 ≤ x_U U := by
  unfold x_U
  exact div_nonneg (Real.log_nonneg (le_of_lt (Q_U_gt_one hU))) (le_of_lt log2_pos)

theorem Q_U_sub_inv {U : ℝ} (hU : 1 ≤ U) : Q_U U - (Q_U U)⁻¹ = Real.sqrt U := by
  have hQ : Q_U U ≠ 0 := ne_of_gt (Q_U_pos hU)
  have hprod : Q_U U * ((Real.sqrt (U + 4) - Real.sqrt U) / 2) = 1 := by
    unfold Q_U
    have h1 : (Real.sqrt (U + 4)) ^ 2 = U + 4 := Real.sq_sqrt (by linarith)
    have h2 : (Real.sqrt U) ^ 2 = U := Real.sq_sqrt (by linarith)
    nlinarith
  have hinv : (Q_U U)⁻¹ = (Real.sqrt (U + 4) - Real.sqrt U) / 2 :=
    inv_eq_of_mul_eq_one_right hprod
  rw [hinv]
  unfold Q_U
  ring

theorem Q_U_add_inv {U : ℝ} (hU : 1 ≤ U) : Q_U U + (Q_U U)⁻¹ = Real.sqrt (U + 4) := by
  have hsub := Q_U_sub_inv hU
  unfold Q_U at hsub ⊢
  linarith

theorem Q_U_sq {U : ℝ} (hU : 1 ≤ U) : (Q_U U) ^ 2 = Real.sqrt U * Q_U U + 1 := by
  have hsub := Q_U_sub_inv hU
  have hQ : Q_U U ≠ 0 := ne_of_gt (Q_U_pos hU)
  have hmul : (Q_U U - (Q_U U)⁻¹) * Q_U U = Real.sqrt U * Q_U U := by rw [hsub]
  have hexp : (Q_U U - (Q_U U)⁻¹) * Q_U U = (Q_U U) ^ 2 - 1 := by
    rw [sub_mul, ← sq, inv_mul_cancel₀ hQ]
  linarith

theorem Q_U_inv_sq_eq {U : ℝ} (hU : 1 ≤ U) :
    (Q_U U)⁻¹ ^ 2 = 1 - Real.sqrt U * (Q_U U)⁻¹ := by
  have hsub := Q_U_sub_inv hU
  have hQ : Q_U U ≠ 0 := ne_of_gt (Q_U_pos hU)
  have hmul : (Q_U U - (Q_U U)⁻¹) * (Q_U U)⁻¹ = Real.sqrt U * (Q_U U)⁻¹ := by rw [hsub]
  have hexp : (Q_U U - (Q_U U)⁻¹) * (Q_U U)⁻¹ = 1 - (Q_U U)⁻¹ ^ 2 := by
    rw [sub_mul, ← sq, mul_inv_cancel₀ hQ]
  linarith

/-- Binet closed form for `gRec U n`. -/
theorem gRec_binet {U : ℝ} (hU : 1 ≤ U) :
    ∀ n : ℕ, gRec U n = ((Q_U U) ^ (n + 1) - (-(Q_U U)⁻¹) ^ (n + 1)) / (Q_U U + (Q_U U)⁻¹)
  | 0 => by
      have hden : Q_U U + (Q_U U)⁻¹ ≠ 0 := by
        have h := Q_U_pos hU
        positivity
      simp only [gRec, zero_add, pow_one, sub_neg_eq_add, div_self hden]
  | 1 => by
      have hden : Q_U U + (Q_U U)⁻¹ ≠ 0 := by
        have h := Q_U_pos hU
        positivity
      have hsub := Q_U_sub_inv hU
      simp only [gRec]
      rw [← hsub, eq_div_iff hden]
      ring
  | n + 2 => by
      rw [gRec, gRec_binet hU (n + 1), gRec_binet hU n]
      have hden : Q_U U + (Q_U U)⁻¹ ≠ 0 := by
        have h := Q_U_pos hU
        positivity
      have hQ2 := Q_U_sq hU
      have hinv2 := Q_U_inv_sq_eq hU
      have hneg_sq : (-(Q_U U)⁻¹) ^ 2 = Real.sqrt U * (-(Q_U U)⁻¹) + 1 := by
        linarith
      have hnum :
          Real.sqrt U * ((Q_U U) ^ (n + 2) - (-(Q_U U)⁻¹) ^ (n + 2)) +
            ((Q_U U) ^ (n + 1) - (-(Q_U U)⁻¹) ^ (n + 1)) =
          (Q_U U) ^ (n + 3) - (-(Q_U U)⁻¹) ^ (n + 3) := by
        have hp1 : Q_U U ^ (n + 3) = Q_U U ^ (n + 1) * Q_U U ^ 2 := by ring
        have hp2 : (-(Q_U U)⁻¹) ^ (n + 3) = (-(Q_U U)⁻¹) ^ (n + 1) * (-(Q_U U)⁻¹) ^ 2 := by ring
        have hp1' : Q_U U ^ (n + 2) = Q_U U ^ (n + 1) * Q_U U := by ring
        have hp2' : (-(Q_U U)⁻¹) ^ (n + 2) = (-(Q_U U)⁻¹) ^ (n + 1) * (-(Q_U U)⁻¹) := by ring
        rw [hp1, hp2, hp1', hp2', hQ2, hneg_sq]
        ring
      rw [mul_div_assoc', ← add_div, hnum]

theorem gRec_bounds {U : ℝ} (hU : 1 ≤ U) (n : ℕ) :
    0 ≤ gRec U n ∧ gRec U n ≤ (Q_U U) ^ n := by
  constructor
  · induction n using Nat.strong_induction_on with
    | h k ih =>
      match k with
      | 0 => simp [gRec]
      | 1 => rw [gRec]; positivity
      | m + 2 =>
        rw [gRec]
        have h1 := ih (m + 1) (by omega)
        have h2 := ih m (by omega)
        positivity
  · rw [gRec_binet hU n]
    have hQ : 1 < Q_U U := Q_U_gt_one hU
    have hQ_pos : 0 < Q_U U := by linarith
    have hden_pos : 0 < Q_U U + (Q_U U)⁻¹ := by positivity
    rw [div_le_iff₀ hden_pos]
    have habs : -(-(Q_U U)⁻¹) ^ (n + 1) ≤ ((Q_U U)⁻¹) ^ (n + 1) := by
      have h := neg_le_abs ((-(Q_U U)⁻¹) ^ (n + 1))
      rw [abs_pow, abs_neg, abs_of_pos (inv_pos.mpr hQ_pos)] at h
      exact h
    have hpow_le : ((Q_U U)⁻¹) ^ (n + 1) ≤ (Q_U U) ^ n * (Q_U U)⁻¹ := by
      have h1 : (Q_U U)⁻¹ ≤ Q_U U := by
        have hinv_lt : (Q_U U)⁻¹ < 1 := inv_lt_one_of_one_lt₀ hQ
        linarith
      have h2 : ((Q_U U)⁻¹) ^ n ≤ (Q_U U) ^ n :=
        pow_le_pow_left₀ (by positivity) h1 n
      rw [pow_succ]
      exact mul_le_mul_of_nonneg_right h2 (by positivity)
    have hQ_pow : (Q_U U) ^ (n + 1) = (Q_U U) ^ n * Q_U U := pow_succ _ _
    linarith

/-- Scalar residual kernel `beta_{i, j} = Q_U^{-i} g_j - 1_{i <= j} g_{j - i}`. -/
noncomputable def betaScalar (U : ℝ) (i j : ℕ) : ℝ :=
  (Q_U U)⁻¹ ^ i * gRec U j - if i ≤ j then gRec U (j - i) else 0

theorem betaScalar_zero_left (U : ℝ) (j : ℕ) : betaScalar U 0 j = 0 := by
  simp [betaScalar]

/-- Exact upper bound on `|betaScalar U i j|` for `j < i`. -/
theorem abs_betaScalar_of_gt {U : ℝ} (hU : 1 ≤ U) {i j : ℕ} (hji : j < i) :
    |betaScalar U i j| ≤ (Q_U U)⁻¹ ^ (i - j) := by
  have hnot : ¬ i ≤ j := not_le.mpr hji
  simp only [betaScalar, hnot, ite_false, sub_zero]
  have hQ_pos : 0 < Q_U U := Q_U_pos hU
  have hg := gRec_bounds hU j
  rw [abs_of_nonneg (mul_nonneg (by positivity) hg.1)]
  calc
    (Q_U U)⁻¹ ^ i * gRec U j
        ≤ (Q_U U)⁻¹ ^ i * (Q_U U) ^ j := mul_le_mul_of_nonneg_left hg.2 (by positivity)
    _ = (Q_U U)⁻¹ ^ (i - j) := by
        have hi : i = (i - j) + j := (Nat.sub_add_cancel (le_of_lt hji)).symm
        conv_lhs => rw [hi, pow_add]
        rw [mul_assoc, ← mul_pow, inv_mul_cancel₀ (ne_of_gt hQ_pos), one_pow, mul_one]

/-- Exact upper bound on `|betaScalar U i j|` for `i <= j`. -/
theorem abs_betaScalar_of_le {U : ℝ} (hU : 1 ≤ U) {i j : ℕ} (hij : i ≤ j) :
    |betaScalar U i j| ≤ z_U U * (Q_U U)⁻¹ ^ (j - i) := by
  rcases eq_or_lt_of_le (Nat.zero_le i) with rfl | hi_pos
  · rw [betaScalar_zero_left, abs_zero]
    unfold z_U
    have hQ_pos : 0 < Q_U U := Q_U_pos hU
    positivity
  · simp only [betaScalar, hij, ite_true]
    rw [gRec_binet hU j, gRec_binet hU (j - i)]
    have hQ : 1 < Q_U U := Q_U_gt_one hU
    have hQ_pos : 0 < Q_U U := by linarith
    have hden_pos : 0 < Q_U U + (Q_U U)⁻¹ := by positivity
    -- Cancel the leading `Q_U^{j - i + 1}` term identically
    have hlead : (Q_U U)⁻¹ ^ i * (Q_U U) ^ (j + 1) = (Q_U U) ^ (j - i + 1) := by
      have hj : j + 1 = i + (j - i + 1) := by omega
      rw [hj, pow_add, ← mul_assoc, ← mul_pow, inv_mul_cancel₀ (ne_of_gt hQ_pos), one_pow, one_mul]
    have hsimp :
        (Q_U U)⁻¹ ^ i * (((Q_U U) ^ (j + 1) - (-(Q_U U)⁻¹) ^ (j + 1)) / (Q_U U + (Q_U U)⁻¹)) -
          ((Q_U U) ^ (j - i + 1) - (-(Q_U U)⁻¹) ^ (j - i + 1)) / (Q_U U + (Q_U U)⁻¹) =
        ((-(Q_U U)⁻¹) ^ (j - i + 1) - (Q_U U)⁻¹ ^ i * (-(Q_U U)⁻¹) ^ (j + 1)) /
          (Q_U U + (Q_U U)⁻¹) := by
      rw [mul_div_assoc', mul_sub, hlead, div_sub_div_same]
      ring
    rw [hsimp, abs_div, abs_of_pos hden_pos]
    have htri : |(-(Q_U U)⁻¹) ^ (j - i + 1) - (Q_U U)⁻¹ ^ i * (-(Q_U U)⁻¹) ^ (j + 1)| ≤
        ((Q_U U)⁻¹) ^ (j - i + 1) + ((Q_U U)⁻¹) ^ (i + j + 1) := by
      calc
        |(-(Q_U U)⁻¹) ^ (j - i + 1) - (Q_U U)⁻¹ ^ i * (-(Q_U U)⁻¹) ^ (j + 1)|
            ≤ |(-(Q_U U)⁻¹) ^ (j - i + 1)| + |(Q_U U)⁻¹ ^ i * (-(Q_U U)⁻¹) ^ (j + 1)| :=
              abs_sub _ _
        _ = ((Q_U U)⁻¹) ^ (j - i + 1) + ((Q_U U)⁻¹) ^ (i + j + 1) := by
            rw [abs_mul, abs_pow, abs_pow, abs_pow, abs_neg,
              abs_of_pos (inv_pos.mpr hQ_pos), ← pow_add]
            have hexp : i + (j + 1) = i + j + 1 := by omega
            rw [hexp]
    have hinv_le1 : (Q_U U)⁻¹ ^ (2 * i) ≤ (Q_U U)⁻¹ ^ 2 := by
      have hinv1 : (Q_U U)⁻¹ ≤ 1 := le_of_lt (inv_lt_one_of_one_lt₀ hQ)
      exact pow_le_pow_of_le_one (by positivity) hinv1 (by omega)
    have hnum_le : ((Q_U U)⁻¹) ^ (j - i + 1) + ((Q_U U)⁻¹) ^ (i + j + 1) ≤
        ((Q_U U)⁻¹) ^ (j - i + 1) * (1 + (Q_U U)⁻¹ ^ 2) := by
      have hpow : ((Q_U U)⁻¹) ^ (i + j + 1) =
          ((Q_U U)⁻¹) ^ (j - i + 1) * ((Q_U U)⁻¹) ^ (2 * i) := by
        rw [← pow_add]
        congr 1
        omega
      rw [hpow, mul_add, mul_one]
      gcongr
    have hfac : ((Q_U U)⁻¹) ^ (j - i + 1) * (1 + (Q_U U)⁻¹ ^ 2) / (Q_U U + (Q_U U)⁻¹) =
        z_U U * (Q_U U)⁻¹ ^ (j - i) := by
      unfold z_U
      have hQne : Q_U U ≠ 0 := ne_of_gt hQ_pos
      have hden_ne : Q_U U + (Q_U U)⁻¹ ≠ 0 := ne_of_gt hden_pos
      rw [pow_succ]
      field_simp [hQne, hden_ne]
    calc
      |(-(Q_U U)⁻¹) ^ (j - i + 1) - (Q_U U)⁻¹ ^ i * (-(Q_U U)⁻¹) ^ (j + 1)| /
          (Q_U U + (Q_U U)⁻¹)
          ≤ (((Q_U U)⁻¹) ^ (j - i + 1) + ((Q_U U)⁻¹) ^ (i + j + 1)) / (Q_U U + (Q_U U)⁻¹) :=
            div_le_div_of_nonneg_right htri (le_of_lt hden_pos)
      _ ≤ (((Q_U U)⁻¹) ^ (j - i + 1) * (1 + (Q_U U)⁻¹ ^ 2)) / (Q_U U + (Q_U U)⁻¹) :=
            div_le_div_of_nonneg_right hnum_le (le_of_lt hden_pos)
      _ = z_U U * (Q_U U)⁻¹ ^ (j - i) := hfac

/-- Geometric-series bound on the scalar column Euclidean norm squared of `betaScalar`. -/
theorem sum_betaScalar_sq_le {U : ℝ} (hU : 1 ≤ U) (m : ℕ) (j : Fin m) :
    ∑ i : Fin m, (betaScalar U i.1 j.1) ^ 2 ≤ (z_U U + (z_U U) ^ 2) / (1 - z_U U) := by
  have hQ : 1 < Q_U U := Q_U_gt_one hU
  have hz_pos : 0 < z_U U := by unfold z_U; positivity
  have hz_lt1 : z_U U < 1 := by
    unfold z_U
    have h1 : (Q_U U)⁻¹ < 1 := inv_lt_one_of_one_lt₀ hQ
    have hnn : 0 ≤ (Q_U U)⁻¹ := inv_nonneg.mpr (le_of_lt (Q_U_pos hU))
    nlinarith
  have hgeom : ∀ N : ℕ, ∑ k ∈ Finset.range N, (z_U U) ^ k ≤ 1 / (1 - z_U U) := by
    intro N
    rw [geom_sum_eq (ne_of_lt hz_lt1)]
    have hsub : 1 - (z_U U) ^ N ≤ 1 := by linarith [pow_nonneg (le_of_lt hz_pos) N]
    have hneg : ((z_U U) ^ N - 1) / (z_U U - 1) = (1 - (z_U U) ^ N) / (1 - z_U U) := by
      have hne : z_U U - 1 ≠ 0 := by linarith
      have hne' : 1 - z_U U ≠ 0 := by linarith
      field_simp [hne, hne']; ring
    rw [hneg]
    exact div_le_div_of_nonneg_right hsub (by linarith)
  -- Split `Fin m` into `i <= j` and `j < i`
  rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun i : Fin m => i.1 ≤ j.1)]
  have hle_sum :
      ∑ i ∈ Finset.univ.filter (fun i : Fin m => i.1 ≤ j.1), (betaScalar U i.1 j.1) ^ 2 ≤
        (z_U U) ^ 2 / (1 - z_U U) := by
    have hpt :
        ∑ i ∈ Finset.univ.filter (fun i : Fin m => i.1 ≤ j.1), (betaScalar U i.1 j.1) ^ 2 ≤
          ∑ i ∈ Finset.univ.filter (fun i : Fin m => i.1 ≤ j.1),
            (z_U U) ^ 2 * (z_U U) ^ (j.1 - i.1) := by
      refine Finset.sum_le_sum fun i hi => ?_
      have hij : i.1 ≤ j.1 := (Finset.mem_filter.mp hi).2
      have h1 := abs_betaScalar_of_le hU hij
      have h2 : (betaScalar U i.1 j.1) ^ 2 ≤ (z_U U * (Q_U U)⁻¹ ^ (j.1 - i.1)) ^ 2 := by
        rw [← sq_abs]
        exact pow_le_pow_left₀ (abs_nonneg _) h1 2
      simpa [z_U, mul_pow, ← pow_mul, mul_comm] using h2
    have hreidx :
        ∑ i ∈ Finset.univ.filter (fun i : Fin m => i.1 ≤ j.1),
            (z_U U) ^ 2 * (z_U U) ^ (j.1 - i.1) ≤
          ∑ k ∈ Finset.range (j.1 + 1), (z_U U) ^ 2 * (z_U U) ^ k := by
      have himg :
          ∑ i ∈ Finset.univ.filter (fun i : Fin m => i.1 ≤ j.1),
              (z_U U) ^ 2 * (z_U U) ^ (j.1 - i.1) =
            ∑ k ∈ (Finset.univ.filter (fun i : Fin m => i.1 ≤ j.1)).image (fun i => j.1 - i.1),
              (z_U U) ^ 2 * (z_U U) ^ k := by
        symm
        refine Finset.sum_image fun a ha b hb hab => ?_
        have ha' : a.1 ≤ j.1 := (Finset.mem_filter.mp ha).2
        have hb' : b.1 ≤ j.1 := (Finset.mem_filter.mp hb).2
        exact Fin.ext (by omega)
      rw [himg]
      refine Finset.sum_le_sum_of_subset_of_nonneg ?_ (fun k _ _ => by positivity)
      intro k hk
      rcases Finset.mem_image.mp hk with ⟨i, hi, rfl⟩
      have hij : i.1 ≤ j.1 := (Finset.mem_filter.mp hi).2
      exact Finset.mem_range.mpr (by omega)
    calc
      ∑ i ∈ Finset.univ.filter (fun i : Fin m => i.1 ≤ j.1), (betaScalar U i.1 j.1) ^ 2
          ≤ ∑ k ∈ Finset.range (j.1 + 1), (z_U U) ^ 2 * (z_U U) ^ k := le_trans hpt hreidx
      _ = (z_U U) ^ 2 * ∑ k ∈ Finset.range (j.1 + 1), (z_U U) ^ k := by rw [← Finset.mul_sum]
      _ ≤ (z_U U) ^ 2 * (1 / (1 - z_U U)) :=
            mul_le_mul_of_nonneg_left (hgeom (j.1 + 1)) (sq_nonneg _)
      _ = (z_U U) ^ 2 / (1 - z_U U) := by ring
  have hgt_sum :
      ∑ i ∈ Finset.univ.filter (fun i : Fin m => ¬ i.1 ≤ j.1), (betaScalar U i.1 j.1) ^ 2 ≤
        z_U U / (1 - z_U U) := by
    have hpt :
        ∑ i ∈ Finset.univ.filter (fun i : Fin m => ¬ i.1 ≤ j.1), (betaScalar U i.1 j.1) ^ 2 ≤
          ∑ i ∈ Finset.univ.filter (fun i : Fin m => ¬ i.1 ≤ j.1),
            z_U U * (z_U U) ^ (i.1 - j.1 - 1) := by
      refine Finset.sum_le_sum fun i hi => ?_
      have hji : j.1 < i.1 := not_le.mp (Finset.mem_filter.mp hi).2
      have h1 := abs_betaScalar_of_gt hU hji
      have h2 : (betaScalar U i.1 j.1) ^ 2 ≤ ((Q_U U)⁻¹ ^ (i.1 - j.1)) ^ 2 := by
        rw [← sq_abs]
        exact pow_le_pow_left₀ (abs_nonneg _) h1 2
      have hpow : ((Q_U U)⁻¹ ^ (i.1 - j.1)) ^ 2 = z_U U * (z_U U) ^ (i.1 - j.1 - 1) := by
        unfold z_U
        rw [← pow_mul, mul_comm, pow_mul, ← pow_succ']
        congr 1
        omega
      linarith
    have hreidx :
        ∑ i ∈ Finset.univ.filter (fun i : Fin m => ¬ i.1 ≤ j.1),
            z_U U * (z_U U) ^ (i.1 - j.1 - 1) ≤
          ∑ k ∈ Finset.range m, z_U U * (z_U U) ^ k := by
      have himg :
          ∑ i ∈ Finset.univ.filter (fun i : Fin m => ¬ i.1 ≤ j.1),
              z_U U * (z_U U) ^ (i.1 - j.1 - 1) =
            ∑ k ∈ (Finset.univ.filter (fun i : Fin m => ¬ i.1 ≤ j.1)).image
                (fun i => i.1 - j.1 - 1),
              z_U U * (z_U U) ^ k := by
        symm
        refine Finset.sum_image fun a ha b hb hab => ?_
        have ha' : j.1 < a.1 := not_le.mp (Finset.mem_filter.mp ha).2
        have hb' : j.1 < b.1 := not_le.mp (Finset.mem_filter.mp hb).2
        exact Fin.ext (by omega)
      rw [himg]
      refine Finset.sum_le_sum_of_subset_of_nonneg ?_ (fun k _ _ => by positivity)
      intro k hk
      rcases Finset.mem_image.mp hk with ⟨i, _, rfl⟩
      exact Finset.mem_range.mpr (by omega)
    calc
      ∑ i ∈ Finset.univ.filter (fun i : Fin m => ¬ i.1 ≤ j.1), (betaScalar U i.1 j.1) ^ 2
          ≤ ∑ k ∈ Finset.range m, z_U U * (z_U U) ^ k := le_trans hpt hreidx
      _ = z_U U * ∑ k ∈ Finset.range m, (z_U U) ^ k := by rw [← Finset.mul_sum]
      _ ≤ z_U U * (1 / (1 - z_U U)) :=
            mul_le_mul_of_nonneg_left (hgeom m) (le_of_lt hz_pos)
      _ = z_U U / (1 - z_U U) := by ring
  have hadd : (z_U U) ^ 2 / (1 - z_U U) + z_U U / (1 - z_U U) =
      (z_U U + (z_U U) ^ 2) / (1 - z_U U) := by ring
  linarith

/-- For every real `U >= 1`, the geometric column-norm bound `(z_U + z_U^2) / (1 - z_U)` is
strictly below `1` (reducing at `U = 1` to `121 < 125`). -/
theorem col_norm_bound_lt_one {U : ℝ} (hU : 1 ≤ U) :
    (z_U U + (z_U U) ^ 2) / (1 - z_U U) < 1 := by
  have hQ_ge : Q_U 1 ≤ Q_U U := by
    unfold Q_U
    exact div_le_div_of_nonneg_right
      (add_le_add (Real.sqrt_le_sqrt hU) (Real.sqrt_le_sqrt (by linarith))) (by norm_num)
  have hQ1_pos : 0 < Q_U 1 := Q_U_pos le_rfl
  have hz_le : z_U U ≤ z_U 1 := by
    unfold z_U
    have hinv : (Q_U U)⁻¹ ≤ (Q_U 1)⁻¹ := inv_anti₀ hQ1_pos hQ_ge
    have hnn : 0 ≤ (Q_U U)⁻¹ := inv_nonneg.mpr (le_of_lt (Q_U_pos hU))
    exact pow_le_pow_left₀ hnn hinv 2
  have hz1_eq : z_U 1 = (3 - Real.sqrt 5) / 2 := by
    have hinv := Q_U_sub_inv (U := 1) le_rfl
    unfold z_U
    have hq1 : Q_U 1 = (1 + Real.sqrt 5) / 2 := by unfold Q_U; norm_num
    have hinv1 : (Q_U 1)⁻¹ = (Real.sqrt 5 - 1) / 2 := by
      have : Real.sqrt 1 = 1 := Real.sqrt_one
      linarith
    rw [hinv1]
    have hs5 : (Real.sqrt 5) ^ 2 = 5 := Real.sq_sqrt (by norm_num)
    nlinarith
  have hz1_lt : z_U 1 < 1 := by
    rw [hz1_eq]
    have hs5 : (2 : ℝ) < Real.sqrt 5 := by rw [Real.lt_sqrt (by norm_num)]; norm_num
    linarith
  have hz_lt1 : z_U U < 1 := lt_of_le_of_lt hz_le hz1_lt
  have hz_pos : 0 < z_U U := by unfold z_U; have := Q_U_pos hU; positivity
  rw [div_lt_one (by linarith)]
  have hquad_mono : z_U U ^ 2 + 2 * z_U U - 1 ≤ z_U 1 ^ 2 + 2 * z_U 1 - 1 := by
    nlinarith
  have hz1_quad : z_U 1 ^ 2 + 2 * z_U 1 - 1 < 0 := by
    rw [hz1_eq]
    have hs5_sq : (Real.sqrt 5) ^ 2 = 5 := Real.sq_sqrt (by norm_num)
    have hs5_gt : (11 : ℝ) / 5 < Real.sqrt 5 := by rw [Real.lt_sqrt (by norm_num)]; norm_num
    nlinarith
  linarith

/-- Scalar `(n x n)` submatrix `B_scalar[1..n, 0..n-1]` of `betaScalar U`. -/
noncomputable def betaSub (U : ℝ) (n : ℕ) : Matrix (Fin n) (Fin n) ℝ :=
  fun i j => betaScalar U (i.1 + 1) j.1

/-- Exact determinant `det(B_scalar[1..n, 0..n-1]) = Q_U^{-n}` via unit-lower-triangular
row elimination `row(k) <- row(k) - Q_U^{-1} row(k - 1)`. -/
theorem betaSub_det {U : ℝ} (_hU : 1 ≤ U) (n : ℕ) :
    (betaSub U n).det = (Q_U U)⁻¹ ^ n := by
  let L : Matrix (Fin n) (Fin n) ℝ :=
    fun i k => if i = k then 1 else if i.1 = k.1 + 1 then -(Q_U U)⁻¹ else 0
  have hL_low : Lᵀ.IsUpperTriangular := by
    intro i j hij
    dsimp only [id] at hij
    rw [Matrix.transpose_apply]
    dsimp only [L]
    have hne : j ≠ i := ne_of_lt hij
    have hne1 : j.1 ≠ i.1 + 1 := by omega
    simp [hne, hne1]
  have hL_det : L.det = 1 := by
    rw [← Matrix.det_transpose, Matrix.det_of_isUpperTriangular hL_low]
    refine Finset.prod_eq_one fun i _ => ?_
    rw [Matrix.transpose_apply]
    simp [L]
  have hT_entry : ∀ i j : Fin n,
      (L * betaSub U n) i j =
        if h0 : i.1 = 0 then betaScalar U 1 j.1
        else betaScalar U (i.1 + 1) j.1 - (Q_U U)⁻¹ * betaScalar U i.1 j.1 := by
    intro i j
    rw [Matrix.mul_apply]
    dsimp only [L, betaSub]
    by_cases h0 : i.1 = 0
    · simp only [h0, dite_true]
      rw [Finset.sum_eq_single i]
      · simp [h0]
      · intro k _ hki
        have h1 : i ≠ k := hki.symm
        simp [h1]
      · intro hi; exact absurd (Finset.mem_univ i) hi
    · simp only [h0, dite_false]
      let p : Fin n := ⟨i.1 - 1, by omega⟩
      have hp_ne : p ≠ i := by intro h; exact h0 (by have := congrArg Fin.val h; dsimp [p] at this; omega)
      have hip : i.1 = p.1 + 1 := by dsimp [p]; omega
      rw [← Finset.add_sum_erase _ _ (Finset.mem_univ i),
        ← Finset.add_sum_erase _ _ (Finset.mem_erase.mpr ⟨hp_ne, Finset.mem_univ p⟩)]
      have hrest : ∑ k ∈ (Finset.univ.erase i).erase p,
          (if i = k then (1 : ℝ) else if i.1 = k.1 + 1 then -(Q_U U)⁻¹ else 0) *
            betaScalar U (k.1 + 1) j.1 = 0 := by
        apply Finset.sum_eq_zero
        intro k hk
        simp only [Finset.mem_erase] at hk
        have h1 : i ≠ k := hk.2.1.symm
        have h2 : i.1 ≠ k.1 + 1 := by
          intro heq
          apply hk.1
          exact Fin.ext (by dsimp [p]; omega)
        simp [h1, h2]
      rw [hrest, add_zero]
      simp only [ite_true, one_mul, hp_ne.symm, ite_false, hip]
      ring
  have hT_tri : (L * betaSub U n).IsUpperTriangular := by
    intro i j hij
    dsimp only [id] at hij
    rw [hT_entry i j]
    have h0 : i.1 ≠ 0 := by omega
    simp only [h0, dite_false, betaScalar]
    have hnot1 : ¬ i.1 + 1 ≤ j.1 := by omega
    have hnot2 : ¬ i.1 ≤ j.1 := by omega
    simp only [hnot1, hnot2, ite_false, sub_zero, pow_succ']
    ring
  have hT_diag : ∀ i : Fin n, (L * betaSub U n) i i = (Q_U U)⁻¹ := by
    intro i
    rw [hT_entry i i]
    by_cases h0 : i.1 = 0
    · simp [h0, betaScalar, gRec]
    · simp only [h0, dite_false, betaScalar]
      have hnot1 : ¬ i.1 + 1 ≤ i.1 := by omega
      simp only [hnot1, le_refl, ite_false, ite_true, sub_zero, Nat.sub_self, gRec, pow_succ']
      ring
  have hdet_mul : (L * betaSub U n).det = (betaSub U n).det := by
    rw [Matrix.det_mul, hL_det, one_mul]
  rw [← hdet_mul, Matrix.det_of_isUpperTriangular hT_tri]
  simp [hT_diag]

/-- Orthogonal-frame block residual matrix `B_frame U u m` of size `(m * d) x (m * d)`
indexed linearly via `finProdFinEquiv : Fin m x Fin d ≃ Fin (m * d)`. -/
noncomputable def B_frame (U : ℝ) {d : ℕ} (u : ℕ → Matrix (Fin d) (Fin d) ℝ) (m : ℕ) :
    Matrix (Fin (m * d)) (Fin (m * d)) ℝ :=
  fun p q =>
    let ir := finProdFinEquiv.symm p
    let jc := finProdFinEquiv.symm q
    betaScalar U ir.1.1 jc.1.1 * (u ir.1.1 * (u jc.1.1)ᵀ) ir.2 jc.2

/-- Orthogonal-frame block recurrence matrix `M_frame U u m` of size `(m * d) x (m * d)`. -/
noncomputable def M_frame (U : ℝ) {d : ℕ} (u : ℕ → Matrix (Fin d) (Fin d) ℝ) (m : ℕ) :
    Matrix (Fin (m * d)) (Fin (m * d)) ℝ :=
  fun p q =>
    let ir := finProdFinEquiv.symm p
    let jc := finProdFinEquiv.symm q
    if ir.1.1 ≤ jc.1.1 then gRec U (jc.1.1 - ir.1.1) * (u ir.1.1 * (u jc.1.1)ᵀ) ir.2 jc.2 else 0

/-- Orthogonal-frame rank-`d` matrix `A_frame U u m = Theta W^T`. -/
noncomputable def A_frame (U : ℝ) {d : ℕ} (u : ℕ → Matrix (Fin d) (Fin d) ℝ) (m : ℕ) :
    Matrix (Fin (m * d)) (Fin (m * d)) ℝ :=
  fun p q =>
    let ir := finProdFinEquiv.symm p
    let jc := finProdFinEquiv.symm q
    (Q_U U)⁻¹ ^ ir.1.1 * gRec U jc.1.1 * (u ir.1.1 * (u jc.1.1)ᵀ) ir.2 jc.2

theorem B_frame_eq_sub (U : ℝ) {d : ℕ} (u : ℕ → Matrix (Fin d) (Fin d) ℝ) (m : ℕ) :
    B_frame U u m = A_frame U u m - M_frame U u m := by
  ext p q
  simp only [B_frame, A_frame, M_frame, Matrix.sub_apply, betaScalar]
  split_ifs <;> ring

/-- Block recurrence identity `M_{i, j} = K_i M_{i+1, j} + E_i M_{i+2, j}` for orthogonal frames
`K_i = sqrt(U) u_i u_{i+1}^T` and `E_i = u_i u_{i+2}^T`. -/
theorem orthogonal_frame_block_recurrence {U : ℝ} {d : ℕ}
    (u : ℕ → Matrix (Fin d) (Fin d) ℝ) (hu : ∀ i, IsOrthogonal (u i))
    {i j : ℕ} (hij : i < j) :
    let K_i := Real.sqrt U • (u i * (u (i + 1))ᵀ)
    let E_i := u i * (u (i + 2))ᵀ
    let M_blk : ℕ → ℕ → Matrix (Fin d) (Fin d) ℝ :=
      fun a b => if a ≤ b then gRec U (b - a) • (u a * (u b)ᵀ) else 0
    M_blk i j = K_i * M_blk (i + 1) j + E_i * M_blk (i + 2) j := by
  dsimp only
  have h1 : i ≤ j := le_of_lt hij
  have h2 : i + 1 ≤ j := hij
  simp only [h1, h2, ite_true]
  by_cases h3 : i + 2 ≤ j
  · simp only [h3, ite_true]
    have hmul1 : (u i * (u (i + 1))ᵀ) * (u (i + 1) * (u j)ᵀ) = u i * (u j)ᵀ := by
      rw [Matrix.mul_assoc, ← Matrix.mul_assoc (u (i + 1))ᵀ, hu (i + 1), Matrix.one_mul]
    have hmul2 : (u i * (u (i + 2))ᵀ) * (u (i + 2) * (u j)ᵀ) = u i * (u j)ᵀ := by
      rw [Matrix.mul_assoc, ← Matrix.mul_assoc (u (i + 2))ᵀ, hu (i + 2), Matrix.one_mul]
    rw [Matrix.smul_mul, Matrix.mul_smul, Matrix.mul_smul, hmul1, hmul2, smul_smul, ← add_smul]
    congr 1
    have hsub : j - i = (j - (i + 2)) + 2 := by omega
    have hsub1 : j - (i + 1) = (j - (i + 2)) + 1 := by omega
    rw [hsub, hsub1, gRec]
  · simp only [h3, ite_false, Matrix.mul_zero, add_zero]
    have hmul1 : (u i * (u (i + 1))ᵀ) * (u (i + 1) * (u j)ᵀ) = u i * (u j)ᵀ := by
      rw [Matrix.mul_assoc, ← Matrix.mul_assoc (u (i + 1))ᵀ, hu (i + 1), Matrix.one_mul]
    rw [Matrix.smul_mul, Matrix.mul_smul, hmul1, smul_smul]
    congr 1
    have hsub : j - i = 1 := by omega
    have hsub1 : j - (i + 1) = 0 := by omega
    rw [hsub, hsub1, gRec, gRec, mul_one]

/-- Every column of `B_frame U u m` has Euclidean norm squared `< 1` for every `d >= 1`,
real `U >= 1`, and orthogonal-frame sequence `u_i in O(d)`. -/
theorem B_frame_col_norm_sq_lt_one {U : ℝ} (hU : 1 ≤ U) {d : ℕ}
    (u : ℕ → Matrix (Fin d) (Fin d) ℝ) (hu : ∀ i, IsOrthogonal (u i))
    (m : ℕ) (q : Fin (m * d)) :
    ∑ p : Fin (m * d), (B_frame U u m p q) ^ 2 < 1 := by
  have heq : ∑ p : Fin (m * d), (B_frame U u m p q) ^ 2 =
      ∑ i : Fin m, (betaScalar U i.1 (finProdFinEquiv.symm q).1.1) ^ 2 := by
    rw [← Fintype.sum_equiv finProdFinEquiv _ _ (fun _ => rfl), Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun i _ => ?_
    simp only [B_frame, Equiv.symm_apply_apply, mul_pow, ← Finset.mul_sum]
    have horth : IsOrthogonal (u i.1 * (u (finProdFinEquiv.symm q).1.1)ᵀ) :=
      (hu i.1).mul (hu _).transpose
    rw [horth.col_norm_sq (finProdFinEquiv.symm q).2, mul_one]
  rw [heq]
  exact lt_of_le_of_lt (sum_betaScalar_sq_le hU m (finProdFinEquiv.symm q).1)
    (col_norm_bound_lt_one hU)

/-- Row and column embeddings deleting block row `0` and block column `n` of `B_frame U u (n + 1)`. -/
def frameRowEmb (n d : ℕ) : Fin (n * d) ↪ Fin ((n + 1) * d) where
  toFun p := finProdFinEquiv ((finProdFinEquiv.symm p).1.succ, (finProdFinEquiv.symm p).2)
  inj' p q h := by
    have h1 := finProdFinEquiv.injective h
    rcases Prod.mk.inj h1 with ⟨h1a, h3⟩
    exact finProdFinEquiv.symm.injective (Prod.ext (Fin.succ_injective _ h1a) h3)

def frameColEmb (n d : ℕ) : Fin (n * d) ↪ Fin ((n + 1) * d) where
  toFun q := finProdFinEquiv ((finProdFinEquiv.symm q).1.castSucc, (finProdFinEquiv.symm q).2)
  inj' p q h := by
    have h1 := finProdFinEquiv.injective h
    rcases Prod.mk.inj h1 with ⟨h1a, h3⟩
    exact finProdFinEquiv.symm.injective (Prod.ext (Fin.castSucc_injective _ h1a) h3)

/-- Exact minor determinant `|det((B_frame U u (n + 1))_{I, J})| = Q_U^{-(n * d)}` for every
`d >= 1`, real `U >= 1`, `n >= 0`, and orthogonal-frame sequence `u_i in O(d)`. -/
theorem B_frame_submatrix_abs_det {U : ℝ} (hU : 1 ≤ U) {d : ℕ}
    (u : ℕ → Matrix (Fin d) (Fin d) ℝ) (hu : ∀ i, IsOrthogonal (u i)) (n : ℕ) :
    |((B_frame U u (n + 1)).submatrix (frameRowEmb n d) (frameColEmb n d)).det| =
      (Q_U U)⁻¹ ^ (n * d) := by
  let D_L : Matrix (Fin (n * d)) (Fin (n * d)) ℝ := fun p q =>
    let ir := finProdFinEquiv.symm p
    let js := finProdFinEquiv.symm q
    if ir.1 = js.1 then u (ir.1.1 + 1) ir.2 js.2 else 0
  let D_R : Matrix (Fin (n * d)) (Fin (n * d)) ℝ := fun p q =>
    let ir := finProdFinEquiv.symm p
    let js := finProdFinEquiv.symm q
    if ir.1 = js.1 then (u ir.1.1)ᵀ ir.2 js.2 else 0
  let K : Matrix (Fin (n * d)) (Fin (n * d)) ℝ := fun p q =>
    let ir := finProdFinEquiv.symm p
    let js := finProdFinEquiv.symm q
    if ir.2 = js.2 then betaScalar U (ir.1.1 + 1) js.1.1 else 0
  have hDL_orth : IsOrthogonal D_L := by
    ext p q
    rw [Matrix.mul_apply]
    simp_rw [Matrix.transpose_apply]
    dsimp only [D_L]
    rw [← Fintype.sum_equiv finProdFinEquiv _ _ (fun _ => rfl), Fintype.sum_prod_type]
    simp only [Equiv.symm_apply_apply]
    set a := finProdFinEquiv.symm p
    set b := finProdFinEquiv.symm q
    rw [Finset.sum_eq_single a.1]
    · by_cases hab : a.1 = b.1
      · simp only [ite_true, hab]
        have h := congr_fun (congr_fun (hu (b.1.1 + 1)) a.2) b.2
        rw [Matrix.mul_apply] at h
        simp only [Matrix.transpose_apply] at h
        rw [h, Matrix.one_apply, Matrix.one_apply]
        by_cases h2 : a.2 = b.2
        · have hpq : p = q := finProdFinEquiv.symm.injective (Prod.ext hab h2)
          simp [h2, hpq]
        · have hpq : p ≠ q := fun heq => h2 (congrArg Prod.snd (congrArg finProdFinEquiv.symm heq))
          simp [h2, hpq]
      · have hpq : p ≠ q := fun heq => hab (congrArg Prod.fst (congrArg finProdFinEquiv.symm heq))
        simp [hab, hpq]
    · intro k _ hka
      simp [hka]
    · intro ha; exact absurd (Finset.mem_univ a.1) ha
  have hDR_orth : IsOrthogonal D_R := by
    ext p q
    rw [Matrix.mul_apply]
    simp_rw [Matrix.transpose_apply]
    dsimp only [D_R]
    rw [← Fintype.sum_equiv finProdFinEquiv _ _ (fun _ => rfl), Fintype.sum_prod_type]
    simp only [Equiv.symm_apply_apply]
    set a := finProdFinEquiv.symm p
    set b := finProdFinEquiv.symm q
    rw [Finset.sum_eq_single a.1]
    · by_cases hab : a.1 = b.1
      · simp only [ite_true, hab, Matrix.transpose_apply]
        have h := congr_fun (congr_fun (hu b.1.1).transpose a.2) b.2
        rw [Matrix.mul_apply] at h
        simp only [Matrix.transpose_apply] at h
        rw [h, Matrix.one_apply, Matrix.one_apply]
        by_cases h2 : a.2 = b.2
        · have hpq : p = q := finProdFinEquiv.symm.injective (Prod.ext hab h2)
          simp [h2, hpq]
        · have hpq : p ≠ q := fun heq => h2 (congrArg Prod.snd (congrArg finProdFinEquiv.symm heq))
          simp [h2, hpq]
      · have hpq : p ≠ q := fun heq => hab (congrArg Prod.fst (congrArg finProdFinEquiv.symm heq))
        simp [hab, hpq]
    · intro k _ hka
      simp [hka]
    · intro ha; exact absurd (Finset.mem_univ a.1) ha
  have hfactor : (B_frame U u (n + 1)).submatrix (frameRowEmb n d) (frameColEmb n d) =
      D_L * K * D_R := by
    ext p q
    rw [Matrix.submatrix_apply, Matrix.mul_apply]
    have hrow : frameRowEmb n d p =
        finProdFinEquiv ((finProdFinEquiv.symm p).1.succ, (finProdFinEquiv.symm p).2) := rfl
    have hcol : frameColEmb n d q =
        finProdFinEquiv ((finProdFinEquiv.symm q).1.castSucc, (finProdFinEquiv.symm q).2) := rfl
    rw [hrow, hcol]
    dsimp only [B_frame]
    simp only [Equiv.symm_apply_apply, Fin.val_succ, Fin.val_castSucc]
    set a := finProdFinEquiv.symm p
    set b := finProdFinEquiv.symm q
    have hDLK : ∀ t : Fin (n * d),
        (D_L * K) p t =
          u (a.1.1 + 1) a.2 (finProdFinEquiv.symm t).2 *
            betaScalar U (a.1.1 + 1) (finProdFinEquiv.symm t).1.1 := by
      intro t
      rw [Matrix.mul_apply]
      dsimp only [D_L, K]
      rw [← Fintype.sum_equiv finProdFinEquiv _ _ (fun _ => rfl), Fintype.sum_prod_type]
      simp only [Equiv.symm_apply_apply]
      rw [Finset.sum_eq_single a.1]
      · rw [Finset.sum_eq_single (finProdFinEquiv.symm t).2]
        · simp [a]
        · intro r _ hr
          simp only [hr, ite_false, mul_zero]
        · intro h; exact absurd (Finset.mem_univ _) h
      · intro i _ hi
        refine Finset.sum_eq_zero fun r _ => ?_
        have hne : (finProdFinEquiv.symm p).1 ≠ i := hi.symm
        simp only [hne, ite_false, zero_mul]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp_rw [hDLK]
    rw [← Fintype.sum_equiv finProdFinEquiv _ _ (fun _ => rfl), Fintype.sum_prod_type]
    dsimp only [D_R]
    simp only [Equiv.symm_apply_apply]
    rw [Finset.sum_eq_single b.1]
    · simp only [ite_true, b]
      rw [Matrix.mul_apply, Finset.mul_sum]
      refine Finset.sum_congr rfl fun r _ => by ring
    · intro j _ hj
      refine Finset.sum_eq_zero fun r _ => ?_
      have hne : j ≠ (finProdFinEquiv.symm q).1 := hj
      simp only [hne, ite_false, mul_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  -- Compute `K.det = (Q_U U)⁻¹ ^ (n * d)` via block unit-lower-triangular row elimination
  let L_blk : Matrix (Fin (n * d)) (Fin (n * d)) ℝ := fun p q =>
    let a := finProdFinEquiv.symm p
    let b := finProdFinEquiv.symm q
    if a.2 = b.2 then
      (if a.1 = b.1 then 1 else if a.1.1 = b.1.1 + 1 then -(Q_U U)⁻¹ else 0)
    else 0
  have hL_low : L_blkᵀ.IsUpperTriangular := by
    intro p q hpq
    dsimp only [id] at hpq
    rw [Matrix.transpose_apply]
    dsimp only [L_blk]
    set a := finProdFinEquiv.symm q
    set b := finProdFinEquiv.symm p
    have hlt : a.2.1 + d * a.1.1 < b.2.1 + d * b.1.1 := by
      have h1 : finProdFinEquiv a = q := Equiv.apply_symm_apply _ _
      have h2 : finProdFinEquiv b = p := Equiv.apply_symm_apply _ _
      have hval : q.1 < p.1 := hpq
      rw [← h1, ← h2] at hval
      simpa [finProdFinEquiv] using hval
    by_cases h2 : a.2 = b.2
    · have h1lt : a.1.1 < b.1.1 := by
        have h2v : a.2.1 = b.2.1 := congrArg Fin.val h2
        nlinarith
      have hne1 : a.1 ≠ b.1 := fun h => by have := congrArg Fin.val h; omega
      have hne2 : a.1.1 ≠ b.1.1 + 1 := by omega
      simp [h2, hne1, hne2]
    · simp [h2]
  have hL_det : L_blk.det = 1 := by
    rw [← Matrix.det_transpose, Matrix.det_of_isUpperTriangular hL_low]
    refine Finset.prod_eq_one fun p _ => ?_
    rw [Matrix.transpose_apply]
    simp [L_blk]
  have hLK_entry : ∀ p q : Fin (n * d),
      (L_blk * K) p q =
        let a := finProdFinEquiv.symm p
        let b := finProdFinEquiv.symm q
        if a.2 = b.2 then
          (if a.1.1 = 0 then betaScalar U 1 b.1.1
           else betaScalar U (a.1.1 + 1) b.1.1 - (Q_U U)⁻¹ * betaScalar U a.1.1 b.1.1)
        else 0 := by
    intro p q
    rw [Matrix.mul_apply]
    dsimp only [L_blk, K]
    rw [← Fintype.sum_equiv finProdFinEquiv _ _ (fun _ => rfl), Fintype.sum_prod_type]
    simp only [Equiv.symm_apply_apply]
    set a := finProdFinEquiv.symm p
    set b := finProdFinEquiv.symm q
    by_cases h2 : a.2 = b.2
    · simp only [h2, ite_true]
      have hinner : ∀ i : Fin n,
          ∑ r : Fin d,
            (if b.2 = r then (if a.1 = i then (1 : ℝ) else if a.1.1 = i.1 + 1 then -(Q_U U)⁻¹ else 0)
             else 0) * (if r = b.2 then betaScalar U (i.1 + 1) b.1.1 else 0) =
          (if a.1 = i then (1 : ℝ) else if a.1.1 = i.1 + 1 then -(Q_U U)⁻¹ else 0) *
            betaScalar U (i.1 + 1) b.1.1 := by
        intro i
        rw [Finset.sum_eq_single b.2]
        · simp
        · intro r _ hr; simp [hr]
        · intro h; exact absurd (Finset.mem_univ _) h
      simp_rw [hinner]
      by_cases h0 : a.1.1 = 0
      · simp only [h0, ite_true]
        rw [Finset.sum_eq_single a.1]
        · simp [h0]
        · intro i _ hi
          have h1 : a.1 ≠ i := hi.symm
          simp [h1]
        · intro h; exact absurd (Finset.mem_univ _) h
      · simp only [h0, ite_false]
        let prev : Fin n := ⟨a.1.1 - 1, by omega⟩
        have hprev_ne : prev ≠ a.1 := by
          intro h; exact h0 (by have := congrArg Fin.val h; dsimp [prev] at this; omega)
        have hap : a.1.1 = prev.1 + 1 := by dsimp [prev]; omega
        rw [← Finset.add_sum_erase _ _ (Finset.mem_univ a.1),
          ← Finset.add_sum_erase _ _ (Finset.mem_erase.mpr ⟨hprev_ne, Finset.mem_univ prev⟩)]
        have hrest : ∑ i ∈ (Finset.univ.erase a.1).erase prev,
            (if a.1 = i then (1 : ℝ) else if a.1.1 = i.1 + 1 then -(Q_U U)⁻¹ else 0) *
              betaScalar U (i.1 + 1) b.1.1 = 0 := by
          apply Finset.sum_eq_zero
          intro i hi
          simp only [Finset.mem_erase] at hi
          have h1 : a.1 ≠ i := hi.2.1.symm
          have h2' : a.1.1 ≠ i.1 + 1 := by
            intro heq; apply hi.1; exact Fin.ext (by dsimp [prev]; omega)
          simp [h1, h2']
        rw [hrest, add_zero]
        simp only [ite_true, one_mul, hprev_ne.symm, ite_false, hap]
        ring
    · simp only [h2, ite_false]
      apply Finset.sum_eq_zero
      intro i _
      apply Finset.sum_eq_zero
      intro r _
      by_cases hr : r = b.2
      · subst hr; simp [h2]
      · simp [hr]
  have hLK_tri : (L_blk * K).IsUpperTriangular := by
    intro p q hpq
    dsimp only [id] at hpq
    rw [hLK_entry p q]
    set a := finProdFinEquiv.symm p
    set b := finProdFinEquiv.symm q
    have hlt : b.2.1 + d * b.1.1 < a.2.1 + d * a.1.1 := by
      have h1 : finProdFinEquiv a = p := Equiv.apply_symm_apply _ _
      have h2 : finProdFinEquiv b = q := Equiv.apply_symm_apply _ _
      have hval : q.1 < p.1 := hpq
      rw [← h1, ← h2] at hval
      simpa [finProdFinEquiv] using hval
    by_cases h2 : a.2 = b.2
    · simp only [h2, ite_true]
      have h1lt : b.1.1 < a.1.1 := by
        have h2v : a.2.1 = b.2.1 := congrArg Fin.val h2
        nlinarith
      have h0 : a.1.1 ≠ 0 := by omega
      simp only [h0, ite_false, betaScalar]
      have hnot1 : ¬ a.1.1 + 1 ≤ b.1.1 := by omega
      have hnot2 : ¬ a.1.1 ≤ b.1.1 := by omega
      simp only [hnot1, hnot2, ite_false, sub_zero, pow_succ']
      ring
    · simp [h2]
  have hLK_diag : ∀ p : Fin (n * d), (L_blk * K) p p = (Q_U U)⁻¹ := by
    intro p
    rw [hLK_entry p p]
    simp only [ite_true]
    set a := finProdFinEquiv.symm p
    by_cases h0 : a.1.1 = 0
    · simp [h0, betaScalar, gRec]
    · simp only [h0, ite_false, betaScalar]
      have hnot1 : ¬ a.1.1 + 1 ≤ a.1.1 := by omega
      simp only [hnot1, le_refl, ite_false, ite_true, sub_zero, Nat.sub_self, gRec, pow_succ']
      ring
  have hK_det : K.det = (Q_U U)⁻¹ ^ (n * d) := by
    have h1 : (L_blk * K).det = K.det := by rw [Matrix.det_mul, hL_det, one_mul]
    rw [← h1, Matrix.det_of_isUpperTriangular hLK_tri]
    simp [hLK_diag]
  rw [hfactor, Matrix.det_mul, Matrix.det_mul, abs_mul, abs_mul, hDL_orth.abs_det_eq_one,
    hDR_orth.abs_det_eq_one, one_mul, mul_one, hK_det, abs_of_pos]
  have hQ_pos : 0 < Q_U U := Q_U_pos hU
  positivity

/-- Corollary 10 (W20-07), finite-`m` bound: for EVERY `d >= 1`, real `U >= 1`, `m >= 2`,
orthogonal-frame sequence `u_0, u_1, ... in O(d)`, and correlated probability law `Q` on
`{-1, +1}^{d m}`, the normalized pressure satisfies the exact finite-`m` lower bound. -/
theorem orthogonal_frame_finite_lb {U : ℝ} (hU : 1 ≤ U) {d : ℕ} (hd : 0 < d)
    (u : ℕ → Matrix (Fin d) (Fin d) ℝ) (hu : ∀ i, IsOrthogonal (u i))
    {m : ℕ} (hm : 2 ≤ m)
    (Q : (Fin (m * d) → Bool) → ℝ)
    (hQ_nn : ∀ ω, 0 ≤ Q ω) (hQ_sum : ∑ ω, Q ω = 1)
    (hopen : ∀ ω, Q ω ≠ 0 → ∀ l : Fin (m * d),
      |(Real.pi / 4) * (B_frame U u m).mulVec (signVec ω) l| < Real.pi / 2) :
    (((m - 1 : ℕ) : ℝ) / (m : ℝ)) * (t0Const + slackConst - t1Const * x_U U) -
        (1 / (m : ℝ)) * h0Const ≤
      ((∑ ω, Q ω * openAngleCost (B_frame U u m) (signVec ω)) + cConst * klFromUniform Q) /
        ((m * d : ℕ) : ℝ) := by
  obtain ⟨n, rfl⟩ : ∃ n, m = n + 1 := ⟨m - 1, by omega⟩
  have hb_pos : 0 < (n + 1) * d := Nat.mul_pos (by omega) hd
  have hdet_val := B_frame_submatrix_abs_det hU u hu n
  have hdet_ne : ((B_frame U u (n + 1)).submatrix (frameRowEmb n d) (frameColEmb n d)).det ≠ 0 := by
    intro h0
    rw [h0, abs_zero] at hdet_val
    have hQ_pos : 0 < Q_U U := Q_U_pos hU
    have hpos : (0 : ℝ) < (Q_U U)⁻¹ ^ (n * d) := by positivity
    linarith
  have hcol : ∀ q : Fin ((n + 1) * d), ∑ p : Fin ((n + 1) * d), (B_frame U u (n + 1) p q) ^ 2 ≤ 1 :=
    fun q => le_of_lt (B_frame_col_norm_sq_lt_one hU u hu (n + 1) q)
  have hfin := universal_det_entropy_finite_lb hb_pos (B_frame U u (n + 1))
    (frameRowEmb n d) (frameColEmb n d) hdet_ne hcol Q hQ_nn hQ_sum hopen
  have hlog_det :
      Real.log |((B_frame U u (n + 1)).submatrix (frameRowEmb n d) (frameColEmb n d)).det| /
          Real.log 2 =
        -((n * d : ℕ) : ℝ) * x_U U := by
    rw [hdet_val, Real.log_pow, Real.log_inv]
    unfold x_U
    ring
  rw [hlog_det] at hfin
  have hsub_nat : (n + 1) * d - n * d = d := by
    rw [Nat.add_mul, one_mul, Nat.add_sub_cancel_left]
  rw [hsub_nat] at hfin
  have hmd_pos : (0 : ℝ) < (((n + 1) * d : ℕ) : ℝ) := Nat.cast_pos.mpr hb_pos
  have hdiv := div_le_div_of_nonneg_right hfin (le_of_lt hmd_pos)
  have hd_ne : (d : ℝ) ≠ 0 := ne_of_gt (Nat.cast_pos.mpr hd)
  have hlhs :
      (((n * d : ℕ) : ℝ) * (t0Const + slackConst) - (d : ℝ) * h0Const +
          t1Const * (-((n * d : ℕ) : ℝ) * x_U U)) / (((n + 1) * d : ℕ) : ℝ) =
        (((n + 1 - 1 : ℕ) : ℝ) / ((n + 1 : ℕ) : ℝ)) * (t0Const + slackConst - t1Const * x_U U) -
          (1 / ((n + 1 : ℕ) : ℝ)) * h0Const := by
    simp only [Nat.add_sub_cancel, Nat.cast_mul]
    rw [show (n : ℝ) * (d : ℝ) * (t0Const + slackConst) - (d : ℝ) * h0Const +
          t1Const * (-((n : ℝ) * (d : ℝ)) * x_U U) =
        (d : ℝ) * ((n : ℝ) * (t0Const + slackConst - t1Const * x_U U) - h0Const) by ring,
      show ((n + 1 : ℕ) : ℝ) * (d : ℝ) = (d : ℝ) * ((n + 1 : ℕ) : ℝ) by ring,
      mul_div_mul_left _ _ hd_ne]
    ring
  linarith

/-- Corollary 10 (W20-07), asymptotic rate exclusion: every orthogonal-frame sequence
`u_i in O(d)` (`d >= 1`, `U >= 1`) satisfies `betaDetEntropy (x_U U) p > 231507 / 100000`
and hence `> 2315 / 1000` (covering W19-07 Theorem 9). -/
theorem orthogonal_frame_beta_gt_231507 {U p : ℝ} (hU : 1 ≤ U)
    (pSeq : ℕ → ℝ)
    (hfin : ∀ m : ℕ, 2 ≤ m →
      (((m - 1 : ℕ) : ℝ) / (m : ℝ)) * (t0Const + slackConst - t1Const * x_U U) -
        (1 / (m : ℝ)) * h0Const ≤ pSeq m)
    (hp_lim : Filter.Tendsto pSeq Filter.atTop (nhds p)) :
    (231507 : ℝ) / 100000 < betaDetEntropy (x_U U) p ∧
      (2315 : ℝ) / 1000 < betaDetEntropy (x_U U) p := by
  have h1m : Filter.Tendsto (fun m : ℕ => (1 : ℝ) / (m : ℝ)) Filter.atTop (nhds 0) :=
    tendsto_one_div_atTop_nhds_zero_nat
  have hratio : Filter.Tendsto (fun m : ℕ => ((m - 1 : ℕ) : ℝ) / (m : ℝ))
      Filter.atTop (nhds 1) := by
    have hsub : Filter.Tendsto (fun m : ℕ => (1 : ℝ) - (1 : ℝ) / (m : ℝ))
        Filter.atTop (nhds (1 - 0)) := tendsto_const_nhds.sub h1m
    rw [sub_zero] at hsub
    refine hsub.congr' ?_
    filter_upwards [Filter.eventually_ge_atTop 1] with m hm
    rw [Nat.cast_sub hm, Nat.cast_one, sub_div, div_self (ne_of_gt (Nat.cast_pos.mpr hm))]
  have htend_lb : Filter.Tendsto
      (fun m : ℕ => (((m - 1 : ℕ) : ℝ) / (m : ℝ)) * (t0Const + slackConst - t1Const * x_U U) -
        (1 / (m : ℝ)) * h0Const)
      Filter.atTop (nhds (t0Const - t1Const * x_U U + slackConst)) := by
    have h := (hratio.mul_const (t0Const + slackConst - t1Const * x_U U)).sub (h1m.mul_const h0Const)
    rw [show t0Const - t1Const * x_U U + slackConst =
      1 * (t0Const + slackConst - t1Const * x_U U) - 0 * h0Const by ring]
    exact h
  have hp_ge : t0Const - t1Const * x_U U + slackConst ≤ p :=
    le_of_tendsto_of_tendsto htend_lb hp_lim
      (Filter.eventually_atTop.mpr ⟨2, hfin⟩)
  have hgt := betaDetEntropy_gt_231507 (x_U U) p (x_U_nonneg hU) hp_ge
  exact ⟨hgt, by linarith⟩

/-- Specialization of Corollary 10 to alternating orthogonal matrices `K K^T = U I_d`:
the alternating sequence `u_{2 r} = I_d`, `u_{2 r + 1} = U^{-1/2} K^T` lies in `O(d)`. -/
noncomputable def alternatingFrames {d : ℕ} (U : ℝ) (K : Matrix (Fin d) (Fin d) ℝ) (i : ℕ) :
    Matrix (Fin d) (Fin d) ℝ :=
  if Even i then 1 else (Real.sqrt U)⁻¹ • Kᵀ

theorem alternatingFrames_isOrthogonal {d : ℕ} {U : ℝ} (hU : 1 ≤ U)
    {K : Matrix (Fin d) (Fin d) ℝ} (hK : K * Kᵀ = U • (1 : Matrix (Fin d) (Fin d) ℝ)) :
    ∀ i : ℕ, IsOrthogonal (alternatingFrames U K i) := by
  intro i
  unfold alternatingFrames
  split_ifs
  · exact IsOrthogonal.one
  · unfold IsOrthogonal
    rw [Matrix.transpose_smul, Matrix.transpose_transpose, Matrix.smul_mul, Matrix.mul_smul,
      hK, smul_smul, smul_smul]
    have hsq : (Real.sqrt U)⁻¹ * (Real.sqrt U)⁻¹ * U = 1 := by
      have hpos : 0 < Real.sqrt U := Real.sqrt_pos.mpr (by linarith)
      have hsq' : Real.sqrt U * Real.sqrt U = U := Real.mul_self_sqrt (by linarith)
      calc
        (Real.sqrt U)⁻¹ * (Real.sqrt U)⁻¹ * U
            = (Real.sqrt U)⁻¹ * (Real.sqrt U)⁻¹ * (Real.sqrt U * Real.sqrt U) := by rw [hsq']
        _ = ((Real.sqrt U)⁻¹ * Real.sqrt U) * ((Real.sqrt U)⁻¹ * Real.sqrt U) := by ring
        _ = 1 * 1 := by rw [inv_mul_cancel₀ (ne_of_gt hpos)]
        _ = 1 := one_mul 1
    rw [hsq, one_smul]

/-! ## Section 7: Concrete `U = 25` `(6, 5)` Non-Alternating Unit Shear (Proposition 11) -/

/-- Block-diagonal `2 x 2` unit upper shear `S = diag([[1, c], [0, 1]], ..., [1])`. -/
def shearMat (m : ℕ) (c : ℝ) : Matrix (Fin m) (Fin m) ℝ :=
  fun i j => if i = j then 1 else if Even i.1 ∧ j.1 = i.1 + 1 then c else 0

theorem shearMat_isUpperTriangular (m : ℕ) (c : ℝ) : (shearMat m c).IsUpperTriangular := by
  intro i j hij
  dsimp only [id] at hij
  simp only [shearMat]
  have h1 : i ≠ j := ne_of_gt hij
  have h2 : ¬ (Even i.1 ∧ j.1 = i.1 + 1) := by intro h; omega
  simp [h1, h2]

theorem shearMat_det (m : ℕ) (c : ℝ) : (shearMat m c).det = 1 := by
  rw [Matrix.det_of_isUpperTriangular (shearMat_isUpperTriangular m c)]
  refine Finset.prod_eq_one fun i _ => ?_
  simp [shearMat]

/-- Scalar `U = 25, K = 5` upper-triangular recurrence matrix `M_{25}`. -/
noncomputable def M25 (m : ℕ) : Matrix (Fin m) (Fin m) ℝ :=
  fun i j => if i.1 ≤ j.1 then gRec 25 (j.1 - i.1) else 0

/-- Scalar `U = 25` residual matrix `B_{25} = Theta W^T - M_{25}`. -/
noncomputable def B25 (m : ℕ) : Matrix (Fin m) (Fin m) ℝ :=
  fun i j => betaScalar 25 i.1 j.1

/-- Sheared `U = 25` residual matrix `B' = B_{25} * S_c`. -/
noncomputable def B25_shear (m : ℕ) (c : ℝ) : Matrix (Fin m) (Fin m) ℝ :=
  B25 m * shearMat m c

lemma sqrt25_eq_five : Real.sqrt 25 = 5 := by
  rw [show (25 : ℝ) = 5 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]

lemma Q25_gt_five : (5 : ℝ) < Q_U 25 := by
  unfold Q_U
  rw [sqrt25_eq_five, show (25 : ℝ) + 4 = 29 by norm_num]
  have h29 : (5 : ℝ) < Real.sqrt 29 := by rw [Real.lt_sqrt (by norm_num)]; norm_num
  linarith

lemma Q25_lt_52 : Q_U 25 < (52 : ℝ) / 10 := by
  unfold Q_U
  rw [sqrt25_eq_five, show (25 : ℝ) + 4 = 29 by norm_num]
  have h29 : Real.sqrt 29 < (54 : ℝ) / 10 := by rw [Real.sqrt_lt' (by norm_num)]; norm_num
  linarith

/-- Explicit column formula for right-multiplying any matrix `X` by `shearMat m c`. -/
theorem mul_shearMat_apply {m : ℕ} (X : Matrix (Fin m) (Fin m) ℝ) (c : ℝ) (i j : Fin m) :
    (X * shearMat m c) i j =
      if _h : Odd j.1 then X i j + c * X i ⟨j.1 - 1, by omega⟩ else X i j := by
  rw [Matrix.mul_apply]
  dsimp only [shearMat]
  by_cases hj : Odd j.1
  · simp only [hj, dite_true]
    have hj_pos : 0 < j.1 := by rcases hj with ⟨k, hk⟩; omega
    let prev : Fin m := ⟨j.1 - 1, by omega⟩
    have hp_ne : prev ≠ j := by
      intro h; have := congrArg Fin.val h; dsimp [prev] at this; omega
    have hcond : Even prev.1 ∧ j.1 = prev.1 + 1 := by
      rcases hj with ⟨k, hk⟩
      exact ⟨⟨k, by dsimp [prev]; omega⟩, by dsimp [prev]; omega⟩
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ j),
      ← Finset.add_sum_erase _ _ (Finset.mem_erase.mpr ⟨hp_ne, Finset.mem_univ prev⟩)]
    have hrest : ∑ k ∈ (Finset.univ.erase j).erase prev,
        X i k * (if k = j then (1 : ℝ) else if Even k.1 ∧ j.1 = k.1 + 1 then c else 0) = 0 := by
      apply Finset.sum_eq_zero
      intro k hk
      simp only [Finset.mem_erase] at hk
      have h1 : k ≠ j := hk.2.1
      have h2 : ¬ (Even k.1 ∧ j.1 = k.1 + 1) := by
        intro h; apply hk.1; exact Fin.ext (by dsimp [prev]; omega)
      simp [h1, h2]
    rw [hrest, add_zero]
    have hite1 : (if j = j then (1 : ℝ) else if Even j.1 ∧ j.1 = j.1 + 1 then c else 0) = 1 := by
      simp
    have hite2 :
        (if prev = j then (1 : ℝ) else if Even prev.1 ∧ j.1 = prev.1 + 1 then c else 0) = c := by
      rw [ite_eq_right_of_eq_false _ _ (eq_false hp_ne), ite_eq_left_of_eq_true _ _ (eq_true hcond)]
    rw [hite1, hite2]
    dsimp only [prev]
    ring
  · simp only [hj, dite_false]
    rw [Finset.sum_eq_single j]
    · simp
    · intro k _ hkj
      have h2 : ¬ (Even k.1 ∧ j.1 = k.1 + 1) := by
        rintro ⟨⟨t, ht⟩, hjk⟩
        exact hj ⟨t, by omega⟩
      simp [hkj, h2]
    · intro h; exact absurd (Finset.mem_univ j) h

/-- `det(M_{25} * S_1) = 1`, preserving unimodularity and parity invertibility. -/
theorem M25_unit_shear_det (m : ℕ) : (M25 m * shearMat m 1).det = 1 := by
  have hM_tri : (M25 m).IsUpperTriangular := by
    intro i j hij
    dsimp only [id] at hij
    simp only [M25]
    have hnot : ¬ i.1 ≤ j.1 := by omega
    simp [hnot]
  have hM_det : (M25 m).det = 1 := by
    rw [Matrix.det_of_isUpperTriangular hM_tri]
    refine Finset.prod_eq_one fun i _ => ?_
    simp [M25, gRec]
  rw [Matrix.det_mul, hM_det, shearMat_det, mul_one]

/-- Superdiagonal of `M_{25} * S_1` alternates `(6, 5, 6, 5, ...)`. -/
theorem M25_unit_shear_superdiag (m i : ℕ) (hi : i + 1 < m) :
    (M25 m * shearMat m 1) ⟨i, by omega⟩ ⟨i + 1, hi⟩ = if Even i then 6 else 5 := by
  rw [mul_shearMat_apply]
  by_cases he : Even i
  · have ho : Odd (i + 1) := by rcases he with ⟨k, hk⟩; exact ⟨k, by omega⟩
    simp only [ho, he, dite_true, ite_true, one_mul, M25, Nat.add_sub_cancel, le_refl]
    have hle : i ≤ i + 1 := by omega
    have hsub : i + 1 - i = 1 := by omega
    simp only [hle, ite_true, hsub, Nat.sub_self, gRec, sqrt25_eq_five]
    norm_num
  · have hno : ¬ Odd (i + 1) := by
      intro ho
      apply he
      rcases ho with ⟨k, hk⟩
      exact ⟨k, by omega⟩
    simp only [hno, he, dite_false, ite_false, M25]
    have hle : i ≤ i + 1 := by omega
    have hsub : i + 1 - i = 1 := by omega
    simp only [hle, ite_true, hsub, gRec, sqrt25_eq_five]

/-- Every column of the `U = 25` `(6, 5)` unit shear `B' = B_{25} * S_1` has Euclidean norm
squared `< 1` for all `m >= 1` (indeed `< 13 / 75 < 1`). -/
theorem B25_unit_shear_col_norm_sq_lt_one (m : ℕ) (j : Fin m) :
    ∑ i : Fin m, (B25_shear m 1 i j) ^ 2 < 1 := by
  have hQ5 : (5 : ℝ) < Q_U 25 := Q25_gt_five
  have hz_lt : z_U 25 < (1 : ℝ) / 25 := by
    unfold z_U
    have hinv : (Q_U 25)⁻¹ < (1 : ℝ) / 5 := by
      rw [inv_lt_comm₀ (by linarith) (by norm_num)]
      linarith
    have hnn : 0 ≤ (Q_U 25)⁻¹ := by positivity
    nlinarith
  have hz_pos : 0 < z_U 25 := by unfold z_U; positivity
  have hbase : (z_U 25 + (z_U 25) ^ 2) / (1 - z_U 25) < (1 : ℝ) / 4 := by
    rw [div_lt_iff₀ (by linarith)]
    nlinarith
  have hcol_B25 : ∀ k : Fin m, ∑ i : Fin m, (B25 m i k) ^ 2 < (1 : ℝ) / 4 := fun k =>
    lt_of_le_of_lt (sum_betaScalar_sq_le (by norm_num) m k) hbase
  by_cases hj : Odd j.1
  · have hj_pos : 0 < j.1 := by rcases hj with ⟨k, hk⟩; omega
    let prev : Fin m := ⟨j.1 - 1, by omega⟩
    have hpt : ∀ i : Fin m, (B25_shear m 1 i j) ^ 2 ≤
        2 * (B25 m i j) ^ 2 + 2 * (B25 m i prev) ^ 2 := by
      intro i
      unfold B25_shear
      rw [mul_shearMat_apply]
      simp only [hj, dite_true, one_mul]
      have hsq : 0 ≤ (B25 m i j - B25 m i prev) ^ 2 := sq_nonneg _
      linarith
    calc
      ∑ i : Fin m, (B25_shear m 1 i j) ^ 2
          ≤ ∑ i : Fin m, (2 * (B25 m i j) ^ 2 + 2 * (B25 m i prev) ^ 2) :=
            Finset.sum_le_sum fun i _ => hpt i
      _ = 2 * (∑ i : Fin m, (B25 m i j) ^ 2) + 2 * (∑ i : Fin m, (B25 m i prev) ^ 2) := by
            rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum]
      _ < 2 * (1 / 4) + 2 * (1 / 4) := by linarith [hcol_B25 j, hcol_B25 prev]
      _ = 1 := by norm_num
  · have heq : ∑ i : Fin m, (B25_shear m 1 i j) ^ 2 = ∑ i : Fin m, (B25 m i j) ^ 2 := by
      refine Finset.sum_congr rfl fun i _ => ?_
      unfold B25_shear
      rw [mul_shearMat_apply]
      simp [hj]
    rw [heq]
    linarith [hcol_B25 j]

/-- Every row of the `U = 25` `(6, 5)` unit shear `B' = B_{25} * S_1` has `L_1` norm `< 2`,
guaranteeing strict open-angle compliance `|(B' s)_i| < 2` for every sign vector `s`. -/
theorem B25_unit_shear_row_l1_lt_two (m : ℕ) (i : Fin m) :
    ∑ j : Fin m, |B25_shear m 1 i j| < 2 := by
  have hQ5 : (5 : ℝ) < Q_U 25 := Q25_gt_five
  have htau_lt : (Q_U 25)⁻¹ < (1 : ℝ) / 5 := by
    rw [inv_lt_comm₀ (by linarith) (by norm_num)]; linarith
  have htau_pos : 0 < (Q_U 25)⁻¹ := by positivity
  have hgeom_tau : ∀ N : ℕ, ∑ k ∈ Finset.range N, (Q_U 25)⁻¹ ^ k ≤ 1 / (1 - (Q_U 25)⁻¹) := by
    intro N
    rw [geom_sum_eq (by linarith)]
    have hsub : 1 - (Q_U 25)⁻¹ ^ N ≤ 1 := by linarith [pow_nonneg (le_of_lt htau_pos) N]
    have hneg : ((Q_U 25)⁻¹ ^ N - 1) / ((Q_U 25)⁻¹ - 1) =
        (1 - (Q_U 25)⁻¹ ^ N) / (1 - (Q_U 25)⁻¹) := by
      rw [← neg_sub (1 : ℝ) ((Q_U 25)⁻¹ ^ N), ← neg_sub (1 : ℝ) (Q_U 25)⁻¹, neg_div_neg_eq]
    rw [hneg]
    exact div_le_div_of_nonneg_right hsub (by linarith)
  have hrow_B25 : ∑ j : Fin m, |B25 m i j| < 1 := by
    unfold B25
    rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun j : Fin m => i.1 ≤ j.1)]
    have hle : ∑ j ∈ Finset.univ.filter (fun j : Fin m => i.1 ≤ j.1), |betaScalar 25 i.1 j.1| ≤
        z_U 25 / (1 - (Q_U 25)⁻¹) := by
      have h1 : ∑ j ∈ Finset.univ.filter (fun j : Fin m => i.1 ≤ j.1), |betaScalar 25 i.1 j.1| ≤
          ∑ j ∈ Finset.univ.filter (fun j : Fin m => i.1 ≤ j.1),
            z_U 25 * (Q_U 25)⁻¹ ^ (j.1 - i.1) :=
        Finset.sum_le_sum fun j hj => abs_betaScalar_of_le (by norm_num) (Finset.mem_filter.mp hj).2
      have h2 : ∑ j ∈ Finset.univ.filter (fun j : Fin m => i.1 ≤ j.1),
            z_U 25 * (Q_U 25)⁻¹ ^ (j.1 - i.1) ≤
          ∑ k ∈ Finset.range m, z_U 25 * (Q_U 25)⁻¹ ^ k := by
        have himg :
            ∑ j ∈ Finset.univ.filter (fun j : Fin m => i.1 ≤ j.1),
                z_U 25 * (Q_U 25)⁻¹ ^ (j.1 - i.1) =
              ∑ k ∈ (Finset.univ.filter (fun j : Fin m => i.1 ≤ j.1)).image (fun j => j.1 - i.1),
                z_U 25 * (Q_U 25)⁻¹ ^ k := by
          symm
          refine Finset.sum_image fun a ha b hb hab => ?_
          have ha' := (Finset.mem_filter.mp ha).2
          have hb' := (Finset.mem_filter.mp hb).2
          exact Fin.ext (by omega)
        rw [himg]
        refine Finset.sum_le_sum_of_subset_of_nonneg ?_ (fun k _ _ => by unfold z_U; positivity)
        intro k hk
        rcases Finset.mem_image.mp hk with ⟨j, _, rfl⟩
        exact Finset.mem_range.mpr (by omega)
      calc
        ∑ j ∈ Finset.univ.filter (fun j : Fin m => i.1 ≤ j.1), |betaScalar 25 i.1 j.1|
            ≤ z_U 25 * ∑ k ∈ Finset.range m, (Q_U 25)⁻¹ ^ k := by
              rw [Finset.mul_sum]; exact le_trans h1 h2
        _ ≤ z_U 25 * (1 / (1 - (Q_U 25)⁻¹)) :=
              mul_le_mul_of_nonneg_left (hgeom_tau m) (by unfold z_U; positivity)
        _ = z_U 25 / (1 - (Q_U 25)⁻¹) := by ring
    have hgt : ∑ j ∈ Finset.univ.filter (fun j : Fin m => ¬ i.1 ≤ j.1), |betaScalar 25 i.1 j.1| ≤
        (Q_U 25)⁻¹ / (1 - (Q_U 25)⁻¹) := by
      have h1 : ∑ j ∈ Finset.univ.filter (fun j : Fin m => ¬ i.1 ≤ j.1), |betaScalar 25 i.1 j.1| ≤
          ∑ j ∈ Finset.univ.filter (fun j : Fin m => ¬ i.1 ≤ j.1),
            (Q_U 25)⁻¹ * (Q_U 25)⁻¹ ^ (i.1 - j.1 - 1) := by
        refine Finset.sum_le_sum fun j hj => ?_
        have hji : j.1 < i.1 := not_le.mp (Finset.mem_filter.mp hj).2
        have hb := abs_betaScalar_of_gt (U := 25) (by norm_num) hji
        have hpow : (Q_U 25)⁻¹ ^ (i.1 - j.1) = (Q_U 25)⁻¹ * (Q_U 25)⁻¹ ^ (i.1 - j.1 - 1) := by
          rw [← pow_succ']; congr 1; omega
        linarith
      have h2 : ∑ j ∈ Finset.univ.filter (fun j : Fin m => ¬ i.1 ≤ j.1),
            (Q_U 25)⁻¹ * (Q_U 25)⁻¹ ^ (i.1 - j.1 - 1) ≤
          ∑ k ∈ Finset.range m, (Q_U 25)⁻¹ * (Q_U 25)⁻¹ ^ k := by
        have himg :
            ∑ j ∈ Finset.univ.filter (fun j : Fin m => ¬ i.1 ≤ j.1),
                (Q_U 25)⁻¹ * (Q_U 25)⁻¹ ^ (i.1 - j.1 - 1) =
              ∑ k ∈ (Finset.univ.filter (fun j : Fin m => ¬ i.1 ≤ j.1)).image
                  (fun j => i.1 - j.1 - 1),
                (Q_U 25)⁻¹ * (Q_U 25)⁻¹ ^ k := by
          symm
          refine Finset.sum_image fun a ha b hb hab => ?_
          have ha' : a.1 < i.1 := not_le.mp (Finset.mem_filter.mp ha).2
          have hb' : b.1 < i.1 := not_le.mp (Finset.mem_filter.mp hb).2
          exact Fin.ext (by omega)
        rw [himg]
        refine Finset.sum_le_sum_of_subset_of_nonneg ?_ (fun k _ _ => by positivity)
        intro k hk
        rcases Finset.mem_image.mp hk with ⟨j, _, rfl⟩
        exact Finset.mem_range.mpr (by omega)
      calc
        ∑ j ∈ Finset.univ.filter (fun j : Fin m => ¬ i.1 ≤ j.1), |betaScalar 25 i.1 j.1|
            ≤ (Q_U 25)⁻¹ * ∑ k ∈ Finset.range m, (Q_U 25)⁻¹ ^ k := by
              rw [Finset.mul_sum]; exact le_trans h1 h2
        _ ≤ (Q_U 25)⁻¹ * (1 / (1 - (Q_U 25)⁻¹)) :=
              mul_le_mul_of_nonneg_left (hgeom_tau m) (le_of_lt htau_pos)
        _ = (Q_U 25)⁻¹ / (1 - (Q_U 25)⁻¹) := by ring
    have hsum_lt : z_U 25 / (1 - (Q_U 25)⁻¹) + (Q_U 25)⁻¹ / (1 - (Q_U 25)⁻¹) < 1 := by
      unfold z_U
      rw [← add_div, div_lt_one (by linarith)]
      nlinarith
    linarith
  have hshear_le : ∑ j : Fin m, |B25_shear m 1 i j| ≤ 2 * ∑ j : Fin m, |B25 m i j| := by
    have hpt : ∀ j : Fin m, |B25_shear m 1 i j| ≤
        |B25 m i j| + if Odd j.1 then |B25 m i ⟨j.1 - 1, by omega⟩| else 0 := by
      intro j
      unfold B25_shear
      rw [mul_shearMat_apply]
      by_cases hj : Odd j.1
      · simp only [hj, dite_true, ite_true, one_mul]
        exact abs_add_le _ _
      · simp [hj]
    have hodd_sum : ∑ j : Fin m, (if Odd j.1 then |B25 m i ⟨j.1 - 1, by omega⟩| else 0) ≤
        ∑ j : Fin m, |B25 m i j| := by
      rw [← Finset.sum_filter (p := fun j : Fin m => Odd j.1)]
      have himg :
          ∑ j ∈ Finset.univ.filter (fun j : Fin m => Odd j.1),
              |B25 m i ⟨j.1 - 1, by omega⟩| =
            ∑ k ∈ (Finset.univ.filter (fun j : Fin m => Odd j.1)).image
                (fun j : Fin m => (⟨j.1 - 1, by omega⟩ : Fin m)),
              |B25 m i k| := by
        symm
        refine Finset.sum_image fun a ha b hb hab => ?_
        have ha' : 0 < a.1 := by rcases (Finset.mem_filter.mp ha).2 with ⟨t, ht⟩; omega
        have hb' : 0 < b.1 := by rcases (Finset.mem_filter.mp hb).2 with ⟨t, ht⟩; omega
        have hval := congrArg Fin.val hab
        dsimp at hval
        exact Fin.ext (by omega)
      rw [himg]
      exact Finset.sum_le_univ_sum_of_nonneg (fun k => abs_nonneg _)
    calc
      ∑ j : Fin m, |B25_shear m 1 i j|
          ≤ ∑ j : Fin m, (|B25 m i j| +
              if Odd j.1 then |B25 m i ⟨j.1 - 1, by omega⟩| else 0) :=
            Finset.sum_le_sum fun j _ => hpt j
      _ = (∑ j : Fin m, |B25 m i j|) +
            ∑ j : Fin m, (if Odd j.1 then |B25 m i ⟨j.1 - 1, by omega⟩| else 0) :=
            Finset.sum_add_distrib
      _ ≤ 2 * ∑ j : Fin m, |B25 m i j| := by linarith
  linarith

/-- Exact `(n x n)` minor determinant `det((B_{25} * S_c)[1..n, 0..n-1]) = Q_{25}^{-n}` for every
`n >= 0` and every shear parameter `c : ℝ`. -/
theorem B25_shear_minor_det (n : ℕ) (c : ℝ) :
    ((B25_shear (n + 1) c).submatrix (Fin.succEmb n) Fin.castSuccEmb).det = (Q_U 25)⁻¹ ^ n := by
  have hsub_eq : (B25_shear (n + 1) c).submatrix (Fin.succEmb n) Fin.castSuccEmb =
      betaSub 25 n * shearMat n c := by
    ext i j
    rw [Matrix.submatrix_apply]
    change B25_shear (n + 1) c i.succ j.castSucc = (betaSub 25 n * shearMat n c) i j
    unfold B25_shear
    rw [mul_shearMat_apply, mul_shearMat_apply]
    simp only [B25, betaSub, Fin.val_succ, Fin.val_castSucc]
  rw [hsub_eq, Matrix.det_mul, betaSub_det (by norm_num) n, shearMat_det, mul_one]

/-- Proposition 11 (W20-07), finite-`m` bound for the concrete non-alternating `U = 25` `(6, 5)`
unit shear over ANY correlated probability law `Q` on `{-1, +1}^m`. -/
theorem u25_unit_shear_finite_lb {m : ℕ} (hm : 2 ≤ m)
    (Q : (Fin m → Bool) → ℝ)
    (hQ_nn : ∀ ω, 0 ≤ Q ω) (hQ_sum : ∑ ω, Q ω = 1) :
    (((m - 1 : ℕ) : ℝ) / (m : ℝ)) * (t0Const + slackConst - t1Const * x_U 25) -
        (1 / (m : ℝ)) * h0Const ≤
      ((∑ ω, Q ω * openAngleCost (B25_shear m 1) (signVec ω)) + cConst * klFromUniform Q) /
        (m : ℝ) := by
  obtain ⟨n, rfl⟩ : ∃ n, m = n + 1 := ⟨m - 1, by omega⟩
  have hopen : ∀ ω : Fin (n + 1) → Bool, Q ω ≠ 0 → ∀ l : Fin (n + 1),
      |(Real.pi / 4) * (B25_shear (n + 1) 1).mulVec (signVec ω) l| < Real.pi / 2 := by
    intro ω _ l
    have hpi_pos : 0 < Real.pi := by linarith [pi_gt_d7]
    rw [abs_mul, abs_of_pos (by positivity : 0 < Real.pi / 4)]
    have hmul_lt : |(B25_shear (n + 1) 1).mulVec (signVec ω) l| < 2 := by
      calc
        |(B25_shear (n + 1) 1).mulVec (signVec ω) l|
            = |∑ j : Fin (n + 1), B25_shear (n + 1) 1 l j * boolSign (ω j)| := rfl
        _ ≤ ∑ j : Fin (n + 1), |B25_shear (n + 1) 1 l j * boolSign (ω j)| :=
              Finset.abs_sum_le_sum_abs _ _
        _ = ∑ j : Fin (n + 1), |B25_shear (n + 1) 1 l j| := by
              refine Finset.sum_congr rfl fun j _ => ?_
              rw [abs_mul]
              have hbs : |boolSign (ω j)| = 1 := by cases ω j <;> simp [boolSign]
              rw [hbs, mul_one]
        _ < 2 := B25_unit_shear_row_l1_lt_two (n + 1) l
    nlinarith
  have hdet_val := B25_shear_minor_det n 1
  have hQ_pos : 0 < Q_U 25 := Q_U_pos (by norm_num)
  have hdet_ne : ((B25_shear (n + 1) 1).submatrix (Fin.succEmb n) Fin.castSuccEmb).det ≠ 0 := by
    rw [hdet_val]
    positivity
  have hcol : ∀ j : Fin (n + 1), ∑ i : Fin (n + 1), (B25_shear (n + 1) 1 i j) ^ 2 ≤ 1 :=
    fun j => le_of_lt (B25_unit_shear_col_norm_sq_lt_one (n + 1) j)
  have hfin := universal_det_entropy_finite_lb (Nat.succ_pos n) (B25_shear (n + 1) 1)
    (Fin.succEmb n) Fin.castSuccEmb hdet_ne hcol Q hQ_nn hQ_sum hopen
  have hlog_det :
      Real.log |((B25_shear (n + 1) 1).submatrix (Fin.succEmb n) Fin.castSuccEmb).det| / Real.log 2 =
        -(n : ℝ) * x_U 25 := by
    rw [hdet_val, abs_of_pos (by positivity), Real.log_pow, Real.log_inv]
    unfold x_U
    ring
  rw [hlog_det, show n.succ - n = 1 by omega] at hfin
  have hm_pos : (0 : ℝ) < ((n + 1 : ℕ) : ℝ) := Nat.cast_pos.mpr (Nat.succ_pos n)
  have hdiv := div_le_div_of_nonneg_right hfin (le_of_lt hm_pos)
  have hlhs :
      ((n : ℝ) * (t0Const + slackConst) - ((1 : ℕ) : ℝ) * h0Const +
          t1Const * (-(n : ℝ) * x_U 25)) / ((n + 1 : ℕ) : ℝ) =
        (((n + 1 - 1 : ℕ) : ℝ) / ((n + 1 : ℕ) : ℝ)) * (t0Const + slackConst - t1Const * x_U 25) -
          (1 / ((n + 1 : ℕ) : ℝ)) * h0Const := by
    simp only [Nat.add_sub_cancel, Nat.cast_one]
    field_simp [ne_of_gt hm_pos]
    ring
  linarith

/-- Proposition 11 (W20-07), asymptotic rate exclusion for the non-alternating `U = 25` `(6, 5)`
unit shear: `betaDetEntropy (x_U 25) p' > 231507 / 100000`. -/
theorem u25_unit_shear_beta_gt_231507 {p' : ℝ}
    (pSeq : ℕ → ℝ)
    (hfin : ∀ m : ℕ, 2 ≤ m →
      (((m - 1 : ℕ) : ℝ) / (m : ℝ)) * (t0Const + slackConst - t1Const * x_U 25) -
        (1 / (m : ℝ)) * h0Const ≤ pSeq m)
    (hp_lim : Filter.Tendsto pSeq Filter.atTop (nhds p')) :
    (231507 : ℝ) / 100000 < betaDetEntropy (x_U 25) p' :=
  (orthogonal_frame_beta_gt_231507 (U := 25) (by norm_num) pSeq hfin hp_lim).1

/-! ## Section 8: `c = 6` Right Shear Escaping H1 and Difference-Operator Floor `> 24603 / 10000` -/

/-- The `c = 6` right shear on `U = 25` genuinely escapes Hypothesis H1 (`||col 1||_2 > 1`)
for every `m >= 2`. -/
theorem B25_shear6_escapes_H1 {m : ℕ} (hm : 2 ≤ m) :
    1 < ∑ i : Fin m, (B25_shear m 6 i ⟨1, by omega⟩) ^ 2 := by
  let i1 : Fin m := ⟨1, by omega⟩
  have h11 : B25_shear m 6 i1 i1 = 11 * (Q_U 25)⁻¹ - 1 := by
    unfold B25_shear
    rw [mul_shearMat_apply]
    have hodd : Odd (1 : ℕ) := ⟨0, rfl⟩
    simp only [i1, hodd, dite_true, Nat.sub_self, B25, betaScalar, le_refl, ite_true,
      Nat.not_le_of_gt (by norm_num : 0 < 1), ite_false, sub_zero, pow_one, gRec, sqrt25_eq_five]
    ring
  have hgt1 : 1 < B25_shear m 6 i1 i1 := by
    rw [h11]
    have hQ52 := Q25_lt_52
    have hQ_pos : 0 < Q_U 25 := Q_U_pos (by norm_num)
    have hinv : (10 : ℝ) / 52 < (Q_U 25)⁻¹ := by
      rw [lt_inv_comm₀ (by norm_num) hQ_pos]
      linarith
    linarith
  have hsingle : (B25_shear m 6 i1 i1) ^ 2 ≤ ∑ i : Fin m, (B25_shear m 6 i i1) ^ 2 :=
    Finset.single_le_sum (f := fun i : Fin m => (B25_shear m 6 i i1) ^ 2)
      (fun i _ => sq_nonneg _) (Finset.mem_univ i1)
  nlinarith

/-- Exact finite-`m` difference-operator identity `(B_{25} v)_i - 5 (B_{25} v)_{i+1} - (B_{25} v)_{i+2} = -v_i`
for every `m >= 3`, every `v : Fin m -> ℝ`, and every `i + 2 < m`. -/
theorem B25_diff_operator_identity {m : ℕ} (v : Fin m → ℝ) (i : ℕ) (hi : i + 2 < m) :
    (B25 m).mulVec v ⟨i, by omega⟩ -
      5 * (B25 m).mulVec v ⟨i + 1, by omega⟩ -
      (B25 m).mulVec v ⟨i + 2, hi⟩ = -v ⟨i, by omega⟩ := by
  have hcoeff : ∀ j : Fin m,
      betaScalar 25 i j.1 - 5 * betaScalar 25 (i + 1) j.1 - betaScalar 25 (i + 2) j.1 =
        if j.1 = i then -1 else 0 := by
    intro j
    unfold betaScalar
    have hinv2 := Q_U_inv_sq_eq (U := 25) (by norm_num)
    rw [sqrt25_eq_five] at hinv2
    have htheta : (Q_U 25)⁻¹ ^ i * gRec 25 j.1 -
        5 * ((Q_U 25)⁻¹ ^ (i + 1) * gRec 25 j.1) -
        (Q_U 25)⁻¹ ^ (i + 2) * gRec 25 j.1 = 0 := by
      have hp1 : (Q_U 25)⁻¹ ^ (i + 1) = (Q_U 25)⁻¹ ^ i * (Q_U 25)⁻¹ := pow_succ _ _
      have hp2 : (Q_U 25)⁻¹ ^ (i + 2) = (Q_U 25)⁻¹ ^ i * (Q_U 25)⁻¹ ^ 2 := by ring
      rw [hp1, hp2, hinv2]
      ring
    by_cases hji : j.1 = i
    · rw [hji]
      have h1 : ¬ i + 1 ≤ i := by omega
      have h2 : ¬ i + 2 ≤ i := by omega
      simp only [le_refl, h1, h2, ite_true, ite_false, sub_zero, Nat.sub_self, gRec]
      rw [hji] at htheta
      linarith
    · simp only [hji, ite_false]
      by_cases hlt : j.1 < i
      · have h0 : ¬ i ≤ j.1 := by omega
        have h1 : ¬ i + 1 ≤ j.1 := by omega
        have h2 : ¬ i + 2 ≤ j.1 := by omega
        simp only [h0, h1, h2, ite_false, sub_zero]
        exact htheta
      · by_cases hjeq1 : j.1 = i + 1
        · rw [hjeq1]
          have h0 : i ≤ i + 1 := by omega
          have h2 : ¬ i + 2 ≤ i + 1 := by omega
          have hs0 : i + 1 - i = 1 := by omega
          simp only [h0, le_refl, h2, ite_true, ite_false, sub_zero, hs0, Nat.sub_self, gRec,
            sqrt25_eq_five]
          rw [hjeq1] at htheta
          linarith
        · have h0 : i ≤ j.1 := by omega
          have h1 : i + 1 ≤ j.1 := by omega
          have h2 : i + 2 ≤ j.1 := by omega
          have hs0 : j.1 - i = (j.1 - (i + 2)) + 2 := by omega
          have hs1 : j.1 - (i + 1) = (j.1 - (i + 2)) + 1 := by omega
          simp only [h0, h1, h2, ite_true, hs0, hs1, gRec, sqrt25_eq_five]
          linarith
  simp only [Matrix.mulVec, dotProduct, B25]
  calc
    ∑ j : Fin m, betaScalar 25 i j.1 * v j -
        5 * ∑ j : Fin m, betaScalar 25 (i + 1) j.1 * v j -
        ∑ j : Fin m, betaScalar 25 (i + 2) j.1 * v j
        = ∑ j : Fin m, (betaScalar 25 i j.1 - 5 * betaScalar 25 (i + 1) j.1 -
            betaScalar 25 (i + 2) j.1) * v j := by
          rw [Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib]
          refine Finset.sum_congr rfl fun j _ => by ring
    _ = ∑ j : Fin m, (if j.1 = i then (-1 : ℝ) else 0) * v j := by
          refine Finset.sum_congr rfl fun j _ => by rw [hcoeff j]
    _ = -v ⟨i, by omega⟩ := by
          rw [Finset.sum_eq_single ⟨i, by omega⟩]
          · simp
          · intro j _ hji
            have hne : j.1 ≠ i := fun h => hji (Fin.ext h)
            simp [hne]
          · intro h; exact absurd (Finset.mem_univ _) h

/-- Weighted Cauchy-Schwarz identity `(x - 5 y - z)^2 <= 7 (x^2 + 5 y^2 + z^2)`. -/
theorem weighted_cs_1_5_1 (x y z : ℝ) :
    (x - 5 * y - z) ^ 2 ≤ 7 * (x ^ 2 + 5 * y ^ 2 + z ^ 2) := by
  have h : 7 * (x ^ 2 + 5 * y ^ 2 + z ^ 2) - (x - 5 * y - z) ^ 2 =
      5 * (x + y) ^ 2 + (x + z) ^ 2 + 5 * (y - z) ^ 2 := by ring
  nlinarith [sq_nonneg (x + y), sq_nonneg (x + z), sq_nonneg (y - z)]

/-- Global difference-operator energy bound `sum_{i=0}^{m-3} v_i^2 <= 49 ||B_{25} v||_2^2`. -/
theorem B25_diff_operator_energy_lb {m : ℕ} (v : Fin m → ℝ) :
    ∑ i : Fin (m - 2), (v ⟨i.1, by omega⟩) ^ 2 ≤ 49 * ∑ k : Fin m, ((B25 m).mulVec v k) ^ 2 := by
  let u : Fin m → ℝ := (B25 m).mulVec v
  have hpt : ∀ i : Fin (m - 2),
      (v ⟨i.1, by omega⟩) ^ 2 ≤
        7 * ((u ⟨i.1, by omega⟩) ^ 2 + 5 * (u ⟨i.1 + 1, by omega⟩) ^ 2 +
          (u ⟨i.1 + 2, by omega⟩) ^ 2) := by
    intro i
    have hid := B25_diff_operator_identity v i.1 (by omega)
    have hsq : (v ⟨i.1, by omega⟩) ^ 2 =
        (u ⟨i.1, by omega⟩ - 5 * u ⟨i.1 + 1, by omega⟩ - u ⟨i.1 + 2, by omega⟩) ^ 2 := by
      dsimp [u]
      rw [hid, neg_sq]
    rw [hsq]
    exact weighted_cs_1_5_1 _ _ _
  have hsum_emb : ∀ (f : Fin (m - 2) ↪ Fin m),
      ∑ i : Fin (m - 2), (u (f i)) ^ 2 ≤ ∑ k : Fin m, (u k) ^ 2 := by
    intro f
    calc
      ∑ i : Fin (m - 2), (u (f i)) ^ 2 = ∑ k ∈ Finset.univ.map f, (u k) ^ 2 := by
        rw [Finset.sum_map]
      _ ≤ ∑ k : Fin m, (u k) ^ 2 := Finset.sum_le_univ_sum_of_nonneg (fun k => sq_nonneg _)
  let f0 : Fin (m - 2) ↪ Fin m :=
    ⟨fun i => ⟨i.1, by omega⟩, fun a b h => Fin.ext (by have := congrArg Fin.val h; dsimp at this; exact this)⟩
  let f1 : Fin (m - 2) ↪ Fin m :=
    ⟨fun i => ⟨i.1 + 1, by omega⟩, fun a b h => Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega)⟩
  let f2 : Fin (m - 2) ↪ Fin m :=
    ⟨fun i => ⟨i.1 + 2, by omega⟩, fun a b h => Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega)⟩
  calc
    ∑ i : Fin (m - 2), (v ⟨i.1, by omega⟩) ^ 2
        ≤ ∑ i : Fin (m - 2),
            7 * ((u (f0 i)) ^ 2 + 5 * (u (f1 i)) ^ 2 + (u (f2 i)) ^ 2) :=
          Finset.sum_le_sum fun i _ => hpt i
    _ = 7 * ((∑ i, (u (f0 i)) ^ 2) + 5 * (∑ i, (u (f1 i)) ^ 2) + ∑ i, (u (f2 i)) ^ 2) := by
          rw [← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum]
    _ ≤ 7 * ((∑ k, (u k) ^ 2) + 5 * (∑ k, (u k) ^ 2) + ∑ k, (u k) ^ 2) := by
          linarith [hsum_emb f0, hsum_emb f1, hsum_emb f2]
    _ = 49 * ∑ k : Fin m, (u k) ^ 2 := by ring

/-- Pairwise deterministic energy floor `(s_0 + 6 s_1)^2 + s_1^2 >= 26` for signs `s_0, s_1 in {-1, +1}`. -/
theorem shear6_pair_sq_ge_26 {s0 s1 : ℝ} (h0 : s0 ^ 2 = 1) (h1 : s1 ^ 2 = 1) :
    26 ≤ (s0 + 6 * s1) ^ 2 + s1 ^ 2 := by
  have hprod : -1 ≤ s0 * s1 := by
    nlinarith [sq_nonneg (s0 + s1)]
  nlinarith

/-- Deterministic energy floor `||B'_6 s||_2^2 >= (13 / 49) (m - 3)` for EVERY `m >= 3`
and EVERY sign vector `s in {-1, +1}^m`. -/
theorem B25_shear6_energy_lb {m : ℕ} (hm : 3 ≤ m) (s : Fin m → ℝ)
    (hs : ∀ k : Fin m, s k = 1 ∨ s k = -1) :
    (13 : ℝ) / 49 * ((m : ℝ) - 3) ≤ ∑ k : Fin m, ((B25_shear m 6).mulVec s k) ^ 2 := by
  have hs_sq : ∀ k : Fin m, (s k) ^ 2 = 1 := by
    intro k; rcases hs k with h | h <;> rw [h] <;> norm_num
  let v : Fin m → ℝ := (shearMat m 6).mulVec s
  have hBv : (B25_shear m 6).mulVec s = (B25 m).mulVec v := by
    unfold B25_shear
    rw [Matrix.mulVec_mulVec]
  rw [hBv]
  have hv_eval : ∀ r : ℕ, (hr : 2 * r + 1 < m) →
      v ⟨2 * r, by omega⟩ = s ⟨2 * r, by omega⟩ + 6 * s ⟨2 * r + 1, hr⟩ ∧
      v ⟨2 * r + 1, hr⟩ = s ⟨2 * r + 1, hr⟩ := by
    intro r hr
    let p0 : Fin m := ⟨2 * r, by omega⟩
    let p1 : Fin m := ⟨2 * r + 1, hr⟩
    change v p0 = s p0 + 6 * s p1 ∧ v p1 = s p1
    constructor
    · simp only [v, Matrix.mulVec, dotProduct, shearMat]
      have hne : p1 ≠ p0 := by intro h; have := congrArg Fin.val h; dsimp [p0, p1] at this; omega
      rw [← Finset.add_sum_erase _ _ (Finset.mem_univ p0),
        ← Finset.add_sum_erase _ _ (Finset.mem_erase.mpr ⟨hne, Finset.mem_univ p1⟩)]
      have hrest : ∑ j ∈ (Finset.univ.erase p0).erase p1,
          (if p0 = j then (1 : ℝ) else if Even p0.1 ∧ j.1 = p0.1 + 1 then 6 else 0) * s j = 0 := by
        apply Finset.sum_eq_zero
        intro j hj
        simp only [Finset.mem_erase] at hj
        have h1 : p0 ≠ j := hj.2.1.symm
        have h2 : ¬ (Even p0.1 ∧ j.1 = p0.1 + 1) := by
          intro h; apply hj.1; exact Fin.ext (by dsimp [p0, p1] at h ⊢; omega)
        simp [h1, h2]
      rw [hrest, add_zero]
      have hcond : Even p0.1 ∧ p1.1 = p0.1 + 1 := ⟨⟨r, by dsimp [p0]; omega⟩, rfl⟩
      simp [hne.symm, hcond]
    · simp only [v, Matrix.mulVec, dotProduct, shearMat]
      rw [Finset.sum_eq_single p1]
      · simp
      · intro j _ hj
        have hnot : ¬ Even p1.1 := by
          rintro ⟨t, ht⟩; dsimp [p1] at ht; omega
        simp [hj.symm, hnot]
      · intro h; exact absurd (Finset.mem_univ p1) h
  let P : ℕ := (m - 2) / 2
  have hpairs : (26 : ℝ) * (P : ℝ) ≤ ∑ i : Fin (m - 2), (v ⟨i.1, by omega⟩) ^ 2 := by
    have hsum_pair :
        ∑ r : Fin P,
            ((v ⟨2 * r.1, by omega⟩) ^ 2 + (v ⟨2 * r.1 + 1, by omega⟩) ^ 2) ≤
          ∑ i : Fin (m - 2), (v ⟨i.1, by omega⟩) ^ 2 := by
      let eEven : Fin P ↪ Fin (m - 2) :=
        ⟨fun r => ⟨2 * r.1, by omega⟩, fun a b h => Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega)⟩
      let eOdd : Fin P ↪ Fin (m - 2) :=
        ⟨fun r => ⟨2 * r.1 + 1, by omega⟩, fun a b h => Fin.ext (by have := congrArg Fin.val h; dsimp at this; omega)⟩
      have hdisj : Disjoint (Finset.univ.map eEven) (Finset.univ.map eOdd) := by
        rw [Finset.disjoint_left]
        intro x hx1 hx2
        rcases Finset.mem_map.mp hx1 with ⟨a, _, rfl⟩
        rcases Finset.mem_map.mp hx2 with ⟨b, _, hb⟩
        have hv : (eOdd b).1 = (eEven a).1 := congrArg Fin.val hb
        change 2 * b.1 + 1 = 2 * a.1 at hv
        omega
      calc
        ∑ r : Fin P, ((v ⟨2 * r.1, by omega⟩) ^ 2 + (v ⟨2 * r.1 + 1, by omega⟩) ^ 2)
            = (∑ i ∈ Finset.univ.map eEven, (v ⟨i.1, by omega⟩) ^ 2) +
              ∑ i ∈ Finset.univ.map eOdd, (v ⟨i.1, by omega⟩) ^ 2 := by
              rw [Finset.sum_add_distrib, Finset.sum_map, Finset.sum_map]
              rfl
        _ = ∑ i ∈ (Finset.univ.map eEven) ∪ (Finset.univ.map eOdd), (v ⟨i.1, by omega⟩) ^ 2 :=
              (Finset.sum_union hdisj).symm
        _ ≤ ∑ i : Fin (m - 2), (v ⟨i.1, by omega⟩) ^ 2 :=
              Finset.sum_le_univ_sum_of_nonneg (fun i => sq_nonneg _)
    have h26_sum : (26 : ℝ) * (P : ℝ) ≤
        ∑ r : Fin P, ((v ⟨2 * r.1, by omega⟩) ^ 2 + (v ⟨2 * r.1 + 1, by omega⟩) ^ 2) := by
      have hpt : ∀ r : Fin P,
          (26 : ℝ) ≤ (v ⟨2 * r.1, by omega⟩) ^ 2 + (v ⟨2 * r.1 + 1, by omega⟩) ^ 2 := by
        intro r
        have ⟨h0, h1⟩ := hv_eval r.1 (by omega)
        rw [h0, h1]
        exact shear6_pair_sq_ge_26 (hs_sq _) (hs_sq _)
      have h := Finset.sum_le_sum (fun r (_ : r ∈ Finset.univ) => hpt r)
      simpa [Finset.sum_const, nsmul_eq_mul, mul_comm] using h
    linarith
  have hP_ge : ((m : ℝ) - 3) / 2 ≤ (P : ℝ) := by
    have hnat : m - 3 ≤ 2 * P := by dsimp [P]; omega
    have hcast : ((m - 3 : ℕ) : ℝ) ≤ 2 * (P : ℝ) := by exact_mod_cast hnat
    rw [Nat.cast_sub hm, Nat.cast_ofNat] at hcast
    linarith
  have hop := B25_diff_operator_energy_lb v
  linarith

/-- Deterministic open-angle cost floor for the `U = 25, c = 6` right shear. -/
theorem B25_shear6_openAngleCost_lb {m : ℕ} (hm : 3 ≤ m)
    (ω : Fin m → Bool)
    (hopen : ∀ l : Fin m, |(Real.pi / 4) * (B25_shear m 6).mulVec (signVec ω) l| < Real.pi / 2) :
    aConst * ((13 : ℝ) / 49) * ((m : ℝ) - 3) ≤ openAngleCost (B25_shear m 6) (signVec ω) := by
  have hterm : ∀ l : Fin m,
      aConst * ((B25_shear m 6).mulVec (signVec ω) l) ^ 2 ≤
        -2 * Real.log (Real.cos ((Real.pi / 4) * (B25_shear m 6).mulVec (signVec ω) l)) /
          Real.log 2 := by
    intro l
    have h1 := neg_two_log2_cos_ge ((Real.pi / 4) * (B25_shear m 6).mulVec (signVec ω) l) (hopen l)
    rw [add_div, div_div] at h1
    have h2 : aConst * ((B25_shear m 6).mulVec (signVec ω) l) ^ 2 =
        ((Real.pi / 4) * (B25_shear m 6).mulVec (signVec ω) l) ^ 2 / Real.log 2 := by
      unfold aConst
      have hl : Real.log 2 ≠ 0 := ne_of_gt log2_pos
      field_simp [hl]
      ring
    have h4 : 0 ≤ ((Real.pi / 4) * (B25_shear m 6).mulVec (signVec ω) l) ^ 4 / (6 * Real.log 2) := by
      have hl := log2_pos; positivity
    linarith
  have hsum : aConst * ∑ l : Fin m, ((B25_shear m 6).mulVec (signVec ω) l) ^ 2 ≤
      openAngleCost (B25_shear m 6) (signVec ω) := by
    unfold openAngleCost
    rw [Finset.mul_sum]
    exact Finset.sum_le_sum fun l _ => hterm l
  have hs : ∀ k : Fin m, signVec ω k = 1 ∨ signVec ω k = -1 := fun k => by
    dsimp only [signVec, boolSign]
    cases ω k <;> simp
  have he := B25_shear6_energy_lb hm (signVec ω) hs
  have ha := le_of_lt aConst_pos
  have hmul := mul_le_mul_of_nonneg_left he ha
  linarith

/-- Certified difference-operator slope floor `betaDetEntropy (x_U 25) p > 24603 / 10000`
for the `U = 25, c = 6` right shear (Proposition 12 Part 4 of W20-07). -/
theorem betaDetEntropy_c6_shear_gt_24603 {p : ℝ} (hp : (13 : ℝ) / 49 * aConst ≤ p) :
    (24603 : ℝ) / 10000 < betaDetEntropy (x_U 25) p := by
  -- Step 1: Lower bound `aConst` and `p`
  have ha_gt : (889778 : ℝ) / 1000000 < aConst := by
    unfold aConst
    have hpi := pi_gt_d7
    have hl := log2_lt_d8
    rw [lt_div_iff₀ (by linarith [log2_pos])]
    nlinarith
  have hp_gt : (2360635 : ℝ) / 10000000 < p := by linarith
  -- Step 2: Upper bound `Q_U 25 < 51926 / 10000` and `x_U 25 < 23766 / 10000`
  have hQ25_lt : Q_U 25 < (51926 : ℝ) / 10000 := by
    unfold Q_U
    rw [sqrt25_eq_five, show (25 : ℝ) + 4 = 29 by norm_num]
    have h29 : Real.sqrt 29 < (53852 : ℝ) / 10000 := by
      rw [Real.sqrt_lt' (by norm_num)]; norm_num
    linarith
  have hlogQ25_lt : Real.log (Q_U 25) ≤ (1647328 : ℝ) / 1000000 := by
    have hQ_pos : 0 < Q_U 25 := Q_U_pos (by norm_num)
    have h1 : Real.log (Q_U 25) ≤ Real.log ((51926 : ℝ) / 10000) :=
      Real.log_le_log hQ_pos (le_of_lt hQ25_lt)
    have hsplit : (51926 : ℝ) / 10000 = 2 ^ (2 : ℕ) * (1 + (5963 : ℝ) / 20000) := by norm_num
    rw [hsplit, Real.log_mul (by norm_num) (by norm_num), Real.log_pow] at h1
    have hpoly := log_one_add_le_poly5 ((5963 : ℝ) / 20000) (by norm_num)
    have hnum : (5963 : ℝ) / 20000 - ((5963 : ℝ) / 20000) ^ 2 / 2 +
        ((5963 : ℝ) / 20000) ^ 3 / 3 - ((5963 : ℝ) / 20000) ^ 4 / 4 +
        ((5963 : ℝ) / 20000) ^ 5 / 5 ≤ (261034 : ℝ) / 1000000 := by norm_num
    have hl2 := log2_lt_d8
    linarith
  have hx25_lt : x_U 25 < (23766 : ℝ) / 10000 := by
    unfold x_U
    rw [div_lt_iff₀ log2_pos]
    have hl1 := log2_gt_d8
    linarith
  have hx25_nn : 0 ≤ x_U 25 := x_U_nonneg (by norm_num)
  -- Step 3: `betaDetEntropy x p = s12Const + (2 - s12Const + s12Const * p) / (1 + x)`
  -- Since `2 - s12Const + s12Const * p > 0`, it decreases in `x`!
  have hs1 := sqrt2_gt
  have hs2 := sqrt2_lt
  have hnum_pos : (15569 : ℝ) / 100000 < 2 - (1 + Real.sqrt 2) + (1 + Real.sqrt 2) * p := by
    nlinarith
  have hbeta_eq : betaDetEntropy (x_U 25) p =
      (1 + Real.sqrt 2) + (2 - (1 + Real.sqrt 2) + (1 + Real.sqrt 2) * p) / (1 + x_U 25) := by
    unfold betaDetEntropy
    have hx1 : 1 + x_U 25 ≠ 0 := by linarith
    field_simp [hx1]
    ring
  rw [hbeta_eq]
  have hdiv_gt : (15569 : ℝ) / 100000 / (1 + (23766 : ℝ) / 10000) <
      (2 - (1 + Real.sqrt 2) + (1 + Real.sqrt 2) * p) / (1 + x_U 25) := by
    have ha : (15569 : ℝ) / 100000 / (1 + (23766 : ℝ) / 10000) <
        (15569 : ℝ) / 100000 / (1 + x_U 25) :=
      div_lt_div_of_pos_left (by norm_num) (by linarith) (by linarith)
    have hb : (15569 : ℝ) / 100000 / (1 + x_U 25) <
        (2 - (1 + Real.sqrt 2) + (1 + Real.sqrt 2) * p) / (1 + x_U 25) :=
      div_lt_div_of_pos_right hnum_pos (by linarith)
    linarith
  have hfinal : (24603 : ℝ) / 10000 <
      (1 + (14142135 : ℝ) / 10000000) +
        (15569 : ℝ) / 100000 / (1 + (23766 : ℝ) / 10000) := by norm_num
  linarith

/-! ## Section 9: Exact Multi-Trial Barrier `T^*(4) = T^*(5) = 3` (W19-07 Theorem 12) -/

/-- An `m`-shift profile `(S, kappa)` admits a finite fractional trial collection `(N, v)`
respecting capacities `sum_i |v_{i, l}| <= kappa_l` and hitting every shift `j` with
`|sum_l S_{j, l} v_{i, l}| = 1`. -/
def ProfileAdmitsTrials {m k : ℕ} (S : Fin m → Fin k → ℝ) (κ : Fin k → ℝ) : Prop :=
  ∃ (N : ℕ) (v : Fin N → Fin k → ℝ),
    (∀ l : Fin k, ∑ i : Fin N, |v i l| ≤ κ l) ∧
    (∀ j : Fin m, ∃ i : Fin N, |∑ l : Fin k, S j l * v i l| = 1)

/-- Every `m`-shift profile of nonnegative total capacity `t` admits a finite fractional trial
collection. -/
def AdmitsTrialCollection (m : ℕ) (t : ℝ) : Prop :=
  0 ≤ t ∧
  ∀ (k : ℕ) (S : Fin m → Fin k → ℝ) (κ : Fin k → ℝ),
    (∀ j l, S j l = 1 ∨ S j l = -1) →
    (∀ l, 0 ≤ κ l) →
    (∑ l : Fin k, κ l = t) →
    ProfileAdmitsTrials S κ

/-- Infimum total mass `T^*(m)` guaranteeing a finite fractional trial collection on `m` shifts. -/
noncomputable def Tstar (m : ℕ) : ℝ :=
  sInf { t : ℝ | AdmitsTrialCollection m t }

/-- Single-shift helper: any profile with total capacity `>= 1` admits a single trial hitting
a given shift `s`, using total capacity `1`. -/
private lemma single_shift_trial {k : ℕ} (s : Fin k → ℝ) (hs : ∀ l, s l = 1 ∨ s l = -1)
    (κ : Fin k → ℝ) (hκ_nn : ∀ l, 0 ≤ κ l) (hκ_ge : 1 ≤ ∑ l : Fin k, κ l) :
    ∃ v : Fin k → ℝ, (∀ l, |v l| ≤ κ l) ∧ |∑ l : Fin k, s l * v l| = 1 := by
  set T : ℝ := ∑ l : Fin k, κ l
  have hT_pos : 0 < T := by linarith
  refine ⟨fun l => s l * (κ l / T), ?_, ?_⟩
  · intro l
    have habs : |s l| = 1 := by rcases hs l with h | h <;> rw [h] <;> norm_num
    rw [abs_mul, habs, one_mul, abs_of_nonneg (div_nonneg (hκ_nn l) (le_of_lt hT_pos))]
    exact div_le_self (hκ_nn l) hκ_ge
  · have hsq : ∀ l, s l * (s l * (κ l / T)) = κ l / T := by
      intro l
      have hss : s l * s l = 1 := by rcases hs l with h | h <;> rw [h] <;> norm_num
      rw [← mul_assoc, hss, one_mul]
    simp_rw [hsq]
    rw [← Finset.sum_div, div_self (ne_of_gt hT_pos), abs_one]

/-- Two-shift reduction step: given two sign vectors `s0, s1` and capacity `κ` with
`sum κ >= 2`, one single trial `v` hits BOTH `s0` and `s1` while using total capacity `1`,
leaving residual capacity `κ' l = κ l - |v l| >= 0` of mass `sum κ - 1`. -/
private lemma two_shift_single_trial {k : ℕ} (s0 s1 : Fin k → ℝ)
    (hs0 : ∀ l, s0 l = 1 ∨ s0 l = -1) (hs1 : ∀ l, s1 l = 1 ∨ s1 l = -1)
    (κ : Fin k → ℝ) (hκ_nn : ∀ l, 0 ≤ κ l) (hκ_ge : 2 ≤ ∑ l : Fin k, κ l) :
    ∃ v : Fin k → ℝ,
      (∀ l, |v l| ≤ κ l) ∧
      (∑ l : Fin k, |v l| = 1) ∧
      |∑ l : Fin k, s0 l * v l| = 1 ∧
      |∑ l : Fin k, s1 l * v l| = 1 := by
  let A : Finset (Fin k) := Finset.univ.filter (fun l => s0 l = s1 l)
  let B : Finset (Fin k) := Finset.univ.filter (fun l => s0 l ≠ s1 l)
  have hpart : ∑ l ∈ A, κ l + ∑ l ∈ B, κ l = ∑ l : Fin k, κ l :=
    Finset.sum_filter_add_sum_filter_not Finset.univ (fun l => s0 l = s1 l) κ
  rcases le_or_gt (1 : ℝ) (∑ l ∈ A, κ l) with hA | hA
  · set SA : ℝ := ∑ l ∈ A, κ l
    have hSA_pos : 0 < SA := by linarith
    let v : Fin k → ℝ := fun l => if l ∈ A then s0 l * (κ l / SA) else 0
    refine ⟨v, ?_, ?_, ?_, ?_⟩
    · intro l
      dsimp [v]
      split_ifs
      · have habs : |s0 l| = 1 := by rcases hs0 l with h | h <;> rw [h] <;> norm_num
        rw [abs_mul, habs, one_mul, abs_of_nonneg (div_nonneg (hκ_nn l) (le_of_lt hSA_pos))]
        exact div_le_self (hκ_nn l) hA
      · rw [abs_zero]; exact hκ_nn l
    · have habs_v : ∀ l : Fin k, |v l| = if l ∈ A then κ l / SA else 0 := by
        intro l; dsimp [v]
        split_ifs
        · have habs : |s0 l| = 1 := by rcases hs0 l with h | h <;> rw [h] <;> norm_num
          rw [abs_mul, habs, one_mul, abs_of_nonneg (div_nonneg (hκ_nn l) (le_of_lt hSA_pos))]
        · exact abs_zero
      simp_rw [habs_v]
      rw [Finset.sum_ite_mem, Finset.univ_inter, ← Finset.sum_div, div_self (ne_of_gt hSA_pos)]
    · have h0 : ∀ l : Fin k, s0 l * v l = if l ∈ A then κ l / SA else 0 := by
        intro l; dsimp [v]
        split_ifs
        · have hss : s0 l * s0 l = 1 := by rcases hs0 l with h | h <;> rw [h] <;> norm_num
          rw [← mul_assoc, hss, one_mul]
        · rw [mul_zero]
      simp_rw [h0]
      rw [Finset.sum_ite_mem, Finset.univ_inter, ← Finset.sum_div, div_self (ne_of_gt hSA_pos),
        abs_one]
    · have h1 : ∀ l : Fin k, s1 l * v l = if l ∈ A then κ l / SA else 0 := by
        intro l; dsimp [v]
        split_ifs with hl
        · have heq : s1 l = s0 l := ((Finset.mem_filter.mp hl).2).symm
          have hss : s0 l * s0 l = 1 := by rcases hs0 l with h | h <;> rw [h] <;> norm_num
          rw [heq, ← mul_assoc, hss, one_mul]
        · rw [mul_zero]
      simp_rw [h1]
      rw [Finset.sum_ite_mem, Finset.univ_inter, ← Finset.sum_div, div_self (ne_of_gt hSA_pos),
        abs_one]
  · have hB : 1 ≤ ∑ l ∈ B, κ l := by linarith
    set SB : ℝ := ∑ l ∈ B, κ l
    have hSB_pos : 0 < SB := by linarith
    let v : Fin k → ℝ := fun l => if l ∈ B then s0 l * (κ l / SB) else 0
    refine ⟨v, ?_, ?_, ?_, ?_⟩
    · intro l
      dsimp [v]
      split_ifs
      · have habs : |s0 l| = 1 := by rcases hs0 l with h | h <;> rw [h] <;> norm_num
        rw [abs_mul, habs, one_mul, abs_of_nonneg (div_nonneg (hκ_nn l) (le_of_lt hSB_pos))]
        exact div_le_self (hκ_nn l) hB
      · rw [abs_zero]; exact hκ_nn l
    · have habs_v : ∀ l : Fin k, |v l| = if l ∈ B then κ l / SB else 0 := by
        intro l; dsimp [v]
        split_ifs
        · have habs : |s0 l| = 1 := by rcases hs0 l with h | h <;> rw [h] <;> norm_num
          rw [abs_mul, habs, one_mul, abs_of_nonneg (div_nonneg (hκ_nn l) (le_of_lt hSB_pos))]
        · exact abs_zero
      simp_rw [habs_v]
      rw [Finset.sum_ite_mem, Finset.univ_inter, ← Finset.sum_div, div_self (ne_of_gt hSB_pos)]
    · have h0 : ∀ l : Fin k, s0 l * v l = if l ∈ B then κ l / SB else 0 := by
        intro l; dsimp [v]
        split_ifs
        · have hss : s0 l * s0 l = 1 := by rcases hs0 l with h | h <;> rw [h] <;> norm_num
          rw [← mul_assoc, hss, one_mul]
        · rw [mul_zero]
      simp_rw [h0]
      rw [Finset.sum_ite_mem, Finset.univ_inter, ← Finset.sum_div, div_self (ne_of_gt hSB_pos),
        abs_one]
    · have h1 : ∀ l : Fin k, s1 l * v l = if l ∈ B then -(κ l / SB) else 0 := by
        intro l; dsimp [v]
        split_ifs with hl
        · have hne : s0 l ≠ s1 l := (Finset.mem_filter.mp hl).2
          have hneg : s1 l * s0 l = -1 := by
            rcases hs0 l with h0 | h0 <;> rcases hs1 l with h1 | h1 <;> simp_all
          rw [← mul_assoc, hneg, neg_one_mul]
        · rw [mul_zero]
      simp_rw [h1]
      rw [Finset.sum_ite_mem, Finset.univ_inter, Finset.sum_neg_distrib, ← Finset.sum_div,
        div_self (ne_of_gt hSB_pos), abs_neg, abs_one]

/-- Upper bound `T^*(4) <= 3`: every 4-shift profile of total mass `t >= 3` admits a 2-trial
fractional collection. -/
theorem admitsTrialCollection_four {t : ℝ} (ht : 3 ≤ t) : AdmitsTrialCollection 4 t := by
  refine ⟨by linarith, ?_⟩
  intro k S κ hS hκ_nn hκ_sum
  obtain ⟨v0, hv0_le, hv0_sum, hv0_0, hv0_1⟩ :=
    two_shift_single_trial (S 0) (S 1) (hS 0) (hS 1) κ hκ_nn (by linarith)
  let κ' : Fin k → ℝ := fun l => κ l - |v0 l|
  have hκ'_nn : ∀ l, 0 ≤ κ' l := fun l => sub_nonneg.mpr (hv0_le l)
  have hκ'_ge : 2 ≤ ∑ l : Fin k, κ' l := by
    simp only [κ', Finset.sum_sub_distrib, hκ_sum, hv0_sum]; linarith
  obtain ⟨v1, hv1_le, _, hv1_2, hv1_3⟩ :=
    two_shift_single_trial (S 2) (S 3) (hS 2) (hS 3) κ' hκ'_nn hκ'_ge
  refine ⟨2, ![v0, v1], ?_, ?_⟩
  · intro l
    rw [Fin.sum_univ_two]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one]
    have h := hv1_le l
    dsimp [κ'] at h
    linarith
  · intro j
    fin_cases j
    · exact ⟨0, by simpa using hv0_0⟩
    · exact ⟨0, by simpa using hv0_1⟩
    · exact ⟨1, by simpa using hv1_2⟩
    · exact ⟨1, by simpa using hv1_3⟩

/-- Upper bound `T^*(5) <= 3`: every 5-shift profile of total mass `t >= 3` admits a 3-trial
fractional collection. -/
theorem admitsTrialCollection_five {t : ℝ} (ht : 3 ≤ t) : AdmitsTrialCollection 5 t := by
  refine ⟨by linarith, ?_⟩
  intro k S κ hS hκ_nn hκ_sum
  obtain ⟨v0, hv0_le, hv0_sum, hv0_0, hv0_1⟩ :=
    two_shift_single_trial (S 0) (S 1) (hS 0) (hS 1) κ hκ_nn (by linarith)
  let κ1 : Fin k → ℝ := fun l => κ l - |v0 l|
  have hκ1_nn : ∀ l, 0 ≤ κ1 l := fun l => sub_nonneg.mpr (hv0_le l)
  have hκ1_ge : 2 ≤ ∑ l : Fin k, κ1 l := by
    simp only [κ1, Finset.sum_sub_distrib, hκ_sum, hv0_sum]; linarith
  obtain ⟨v1, hv1_le, hv1_sum, hv1_2, hv1_3⟩ :=
    two_shift_single_trial (S 2) (S 3) (hS 2) (hS 3) κ1 hκ1_nn hκ1_ge
  let κ2 : Fin k → ℝ := fun l => κ1 l - |v1 l|
  have hκ2_nn : ∀ l, 0 ≤ κ2 l := fun l => sub_nonneg.mpr (hv1_le l)
  have hκ2_ge : 1 ≤ ∑ l : Fin k, κ2 l := by
    simp only [κ2, Finset.sum_sub_distrib, hv1_sum]; linarith
  obtain ⟨v2, hv2_le, hv2_4⟩ := single_shift_trial (S 4) (hS 4) κ2 hκ2_nn hκ2_ge
  refine ⟨3, ![v0, v1, v2], ?_, ?_⟩
  · intro l
    rw [Fin.sum_univ_three]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two, Matrix.head_cons,
      Matrix.tail_cons]
    have h := hv2_le l
    dsimp [κ2, κ1] at h
    linarith
  · intro j
    fin_cases j
    · exact ⟨0, by simpa using hv0_0⟩
    · exact ⟨0, by simpa using hv0_1⟩
    · exact ⟨1, by simpa using hv1_2⟩
    · exact ⟨1, by simpa using hv1_3⟩
    · exact ⟨2, by simpa using hv2_4⟩

/-- Exact sparse 3-class witness matrix `S_4` from Theorem 12 of W19-07:
rows `(1, -1, 1)`, `(1, -1, -1)`, `(1, 1, -1)`, `(1, 1, 1)`. -/
def m4WitnessShifts : Fin 4 → Fin 3 → ℝ :=
  ![![1, -1, 1], ![1, -1, -1], ![1, 1, -1], ![1, 1, 1]]

/-- Exact 5-shift witness matrix `S_5` on 4 classes (with zero capacity on coordinate `3`),
pairwise distinct even modulo simultaneous negation. -/
def m5WitnessShifts : Fin 5 → Fin 4 → ℝ :=
  ![![1, -1, 1, 1], ![1, -1, -1, 1], ![1, 1, -1, 1], ![1, 1, 1, 1], ![1, 1, 1, -1]]

/-- All five shift rows of `m5WitnessShifts` are pairwise distinct modulo simultaneous negation. -/
theorem m5WitnessShifts_distinct_mod_neg {a b : Fin 5} (hab : a ≠ b) :
    m5WitnessShifts a ≠ m5WitnessShifts b ∧
      m5WitnessShifts a ≠ (fun l => -m5WitnessShifts b l) := by
  have h5 : ∀ x : Fin 5, x = 0 ∨ x = 1 ∨ x = 2 ∨ x = 3 ∨ x = 4 := by decide
  rcases h5 a with rfl | rfl | rfl | rfl | rfl <;>
    rcases h5 b with rfl | rfl | rfl | rfl | rfl <;>
    first
    | exact absurd rfl hab
    | (constructor <;> intro h <;>
       (first
        | (have h0 := congr_fun h 0; norm_num [m5WitnessShifts] at h0; done)
        | (have h1 := congr_fun h 1; norm_num [m5WitnessShifts] at h1; done)
        | (have h2 := congr_fun h 2; norm_num [m5WitnessShifts] at h2; done)
        | (have h3 := congr_fun h 3; norm_num [m5WitnessShifts] at h3)))

/-- Pairwise rigidity on `m4WitnessShifts`: any trial `v` with `|v a| < 1` hitting two shifts
forces exact vanishing of one coordinate and unit `L_1` norm on the other two. -/
private lemma m4_pair_rigidity {v : Fin 3 → ℝ} (hv : ∀ a : Fin 3, |v a| < 1) :
    ((|v 0 - v 1 + v 2| = 1 ∧ |v 0 - v 1 - v 2| = 1) → v 2 = 0 ∧ |v 0 - v 1| = 1) ∧
    ((|v 0 + v 1 - v 2| = 1 ∧ |v 0 + v 1 + v 2| = 1) → v 2 = 0 ∧ |v 0 + v 1| = 1) ∧
    ((|v 0 - v 1 + v 2| = 1 ∧ |v 0 + v 1 + v 2| = 1) → v 1 = 0 ∧ |v 0 + v 2| = 1) ∧
    ((|v 0 - v 1 - v 2| = 1 ∧ |v 0 + v 1 - v 2| = 1) → v 1 = 0 ∧ |v 0 - v 2| = 1) ∧
    ((|v 0 - v 1 + v 2| = 1 ∧ |v 0 + v 1 - v 2| = 1) → v 0 = 0 ∧ |v 1 - v 2| = 1) ∧
    ((|v 0 - v 1 - v 2| = 1 ∧ |v 0 + v 1 + v 2| = 1) → v 0 = 0 ∧ |v 1 + v 2| = 1) := by
  have h0 := abs_lt.mp (hv 0)
  have h1 := abs_lt.mp (hv 1)
  have h2 := abs_lt.mp (hv 2)
  have haux : ∀ x y : ℝ, |y| < 1 → |x + y| = 1 → |x - y| = 1 → y = 0 ∧ |x| = 1 := by
    intro x y hy ha hb
    have hyl := abs_lt.mp hy
    rcases (abs_eq (by norm_num : (0 : ℝ) ≤ 1)).mp ha with ha | ha <;>
    rcases (abs_eq (by norm_num : (0 : ℝ) ≤ 1)).mp hb with hb | hb
    · exact ⟨by linarith, by rw [show x = 1 by linarith]; norm_num⟩
    · exfalso; linarith
    · exfalso; linarith
    · exact ⟨by linarith, by rw [show x = -1 by linarith]; norm_num⟩
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · rintro ⟨ha, hb⟩; exact haux (v 0 - v 1) (v 2) (hv 2) ha hb
  · rintro ⟨ha, hb⟩
    exact haux (v 0 + v 1) (v 2) (hv 2) hb ha
  · rintro ⟨ha, hb⟩
    have := haux (v 0 + v 2) (v 1) (hv 1) (by convert hb using 2; ring) (by convert ha using 2; ring)
    exact this
  · rintro ⟨ha, hb⟩
    have := haux (v 0 - v 2) (v 1) (hv 1) (by convert hb using 2; ring) (by convert ha using 2; ring)
    exact this
  · rintro ⟨ha, hb⟩
    have := haux (v 1 - v 2) (v 0) (hv 0) (by convert hb using 2; ring)
      (by rw [← abs_neg]; convert ha using 2; ring)
    exact this
  · rintro ⟨ha, hb⟩
    have := haux (v 1 + v 2) (v 0) (hv 0) (by convert hb using 2; ring)
      (by rw [← abs_neg]; convert ha using 2; ring)
    exact this

/-- No trial `v` with `max(|v 0|, |v 1|, |v 2|) < 1` can hit three of the four shifts
in `m4WitnessShifts`. -/
theorem no_three_shift_trial_m4 {v : Fin 3 → ℝ} (hv : ∀ a : Fin 3, |v a| < 1)
    {j1 j2 j3 : Fin 4} (h12 : j1 ≠ j2) (h13 : j1 ≠ j3) (h23 : j2 ≠ j3)
    (hhit1 : |∑ l : Fin 3, m4WitnessShifts j1 l * v l| = 1)
    (hhit2 : |∑ l : Fin 3, m4WitnessShifts j2 l * v l| = 1)
    (hhit3 : |∑ l : Fin 3, m4WitnessShifts j3 l * v l| = 1) : False := by
  have hr := m4_pair_rigidity hv
  have hs0 : ∑ l : Fin 3, m4WitnessShifts 0 l * v l = v 0 - v 1 + v 2 := by
    rw [Fin.sum_univ_three]; norm_num [m4WitnessShifts]; ring
  have hs1 : ∑ l : Fin 3, m4WitnessShifts 1 l * v l = v 0 - v 1 - v 2 := by
    rw [Fin.sum_univ_three]; norm_num [m4WitnessShifts]; ring
  have hs2 : ∑ l : Fin 3, m4WitnessShifts 2 l * v l = v 0 + v 1 - v 2 := by
    rw [Fin.sum_univ_three]; norm_num [m4WitnessShifts]; ring
  have hs3 : ∑ l : Fin 3, m4WitnessShifts 3 l * v l = v 0 + v 1 + v 2 := by
    rw [Fin.sum_univ_three]; norm_num [m4WitnessShifts]
  have h0_lt := hv 0
  let P : Fin 4 → Prop := fun j => |∑ l : Fin 3, m4WitnessShifts j l * v l| = 1
  let S : Finset (Fin 4) := {j1, j2, j3}
  have hcard : S.card = 3 := by
    simp only [S]
    rw [Finset.card_insert_of_notMem (by simp [h12, h13]),
      Finset.card_insert_of_notMem (by simp [h23]), Finset.card_singleton]
  have hcard_sum : S.card = ∑ k : Fin 4, if k ∈ S then (1 : ℕ) else 0 := by
    symm
    rw [← Finset.sum_filter, Finset.filter_mem_eq_inter, Finset.univ_inter,
      Finset.sum_const, smul_eq_mul, mul_one]
  rw [Fin.sum_univ_four, hcard] at hcard_sum
  have hmemP : ∀ k : Fin 4, k ∈ S → P k := by
    intro k hk
    simp only [S, Finset.mem_insert, Finset.mem_singleton] at hk
    rcases hk with rfl | rfl | rfl
    · exact hhit1
    · exact hhit2
    · exact hhit3
  have h4 : (P 0 ∧ P 1 ∧ P 2) ∨ (P 0 ∧ P 1 ∧ P 3) ∨ (P 0 ∧ P 2 ∧ P 3) ∨ (P 1 ∧ P 2 ∧ P 3) := by
    by_cases h0 : (0 : Fin 4) ∈ S
    · by_cases h1 : (1 : Fin 4) ∈ S
      · by_cases h2 : (2 : Fin 4) ∈ S
        · exact Or.inl ⟨hmemP 0 h0, hmemP 1 h1, hmemP 2 h2⟩
        · have h3 : (3 : Fin 4) ∈ S := by
            by_contra h3; simp [h0, h1, h2, h3] at hcard_sum
          exact Or.inr (Or.inl ⟨hmemP 0 h0, hmemP 1 h1, hmemP 3 h3⟩)
      · have h23 : (2 : Fin 4) ∈ S ∧ (3 : Fin 4) ∈ S := by
          constructor <;>
            (by_contra h; simp [h0, h1, h] at hcard_sum; split_ifs at hcard_sum <;> omega)
        exact Or.inr (Or.inr (Or.inl ⟨hmemP 0 h0, hmemP 2 h23.1, hmemP 3 h23.2⟩))
    · have h123 : (1 : Fin 4) ∈ S ∧ (2 : Fin 4) ∈ S ∧ (3 : Fin 4) ∈ S := by
        refine ⟨?_, ?_, ?_⟩ <;>
          (by_contra h; simp [h0, h] at hcard_sum; split_ifs at hcard_sum <;> omega)
      exact Or.inr (Or.inr (Or.inr ⟨hmemP 1 h123.1, hmemP 2 h123.2.1, hmemP 3 h123.2.2⟩))
  rcases h4 with ⟨p0, p1, p2⟩ | ⟨p0, p1, p3⟩ | ⟨p0, p2, p3⟩ | ⟨p1, p2, p3⟩
  · dsimp [P] at p0 p1 p2; rw [hs0] at p0; rw [hs1] at p1; rw [hs2] at p2
    have ⟨_, h01⟩ := hr.1 ⟨p0, p1⟩
    have ⟨hz1, _⟩ := hr.2.2.2.1 ⟨p1, p2⟩
    rw [hz1, sub_zero] at h01; linarith
  · dsimp [P] at p0 p1 p3; rw [hs0] at p0; rw [hs1] at p1; rw [hs3] at p3
    have ⟨_, h01⟩ := hr.1 ⟨p0, p1⟩
    have ⟨hz1, _⟩ := hr.2.2.1 ⟨p0, p3⟩
    rw [hz1, sub_zero] at h01; linarith
  · dsimp [P] at p0 p2 p3; rw [hs0] at p0; rw [hs2] at p2; rw [hs3] at p3
    have ⟨_, h01⟩ := hr.2.1 ⟨p2, p3⟩
    have ⟨hz1, _⟩ := hr.2.2.1 ⟨p0, p3⟩
    rw [hz1, add_zero] at h01; linarith
  · dsimp [P] at p1 p2 p3; rw [hs1] at p1; rw [hs2] at p2; rw [hs3] at p3
    have ⟨_, h01⟩ := hr.2.1 ⟨p2, p3⟩
    have ⟨hz1, _⟩ := hr.2.2.2.1 ⟨p1, p2⟩
    rw [hz1, add_zero] at h01; linarith

/-- Core 3-class obstruction: no finite fractional trial collection with capacity `< 1` per
coordinate can hit all four shifts of `m4WitnessShifts`. -/
theorem not_profileAdmitsTrials_m4Witness {c : ℝ} (hc_lt : c < 1) :
    ¬ ProfileAdmitsTrials m4WitnessShifts (fun _ : Fin 3 => c) := by
  rintro ⟨N, v, hcap, hhit⟩
  have hv_lt : ∀ (i : Fin N) (a : Fin 3), |v i a| < 1 := by
    intro i a
    have h1 : |v i a| ≤ ∑ k : Fin N, |v k a| :=
      Finset.single_le_sum (f := fun k : Fin N => |v k a|) (fun k _ => abs_nonneg _) (Finset.mem_univ i)
    linarith [hcap a]
  have hs0 : ∀ i : Fin N, ∑ l : Fin 3, m4WitnessShifts 0 l * v i l = v i 0 - v i 1 + v i 2 := by
    intro i; rw [Fin.sum_univ_three]; norm_num [m4WitnessShifts]; ring
  have hs1 : ∀ i : Fin N, ∑ l : Fin 3, m4WitnessShifts 1 l * v i l = v i 0 - v i 1 - v i 2 := by
    intro i; rw [Fin.sum_univ_three]; norm_num [m4WitnessShifts]; ring
  have hs2 : ∀ i : Fin N, ∑ l : Fin 3, m4WitnessShifts 2 l * v i l = v i 0 + v i 1 - v i 2 := by
    intro i; rw [Fin.sum_univ_three]; norm_num [m4WitnessShifts]; ring
  have hs3 : ∀ i : Fin N, ∑ l : Fin 3, m4WitnessShifts 3 l * v i l = v i 0 + v i 1 + v i 2 := by
    intro i; rw [Fin.sum_univ_three]; norm_num [m4WitnessShifts]
  obtain ⟨i0, hi0⟩ := hhit 0
  obtain ⟨i1, hi1⟩ := hhit 1
  obtain ⟨i2, hi2⟩ := hhit 2
  obtain ⟨i3, hi3⟩ := hhit 3
  -- Every trial hitting any shift has L1 norm >= 1
  have hl1_ge : ∀ (i : Fin N) (j : Fin 4),
      |∑ l : Fin 3, m4WitnessShifts j l * v i l| = 1 →
      1 ≤ |v i 0| + |v i 1| + |v i 2| := by
    intro i j hj
    have htri : |∑ l : Fin 3, m4WitnessShifts j l * v i l| ≤
        ∑ l : Fin 3, |m4WitnessShifts j l * v i l| := Finset.abs_sum_le_sum_abs _ _
    have hnorm : ∑ l : Fin 3, |m4WitnessShifts j l * v i l| = |v i 0| + |v i 1| + |v i 2| := by
      rw [Fin.sum_univ_three]
      fin_cases j <;> simp [m4WitnessShifts]
    linarith
  -- Helper: 3 distinct hitting indices contradict `sum (|v · 0| + |v · 1| + |v · 2|) <= 3 c < 3`
  have hno_three_distinct : ∀ (a b d : Fin N) (ja jb jd : Fin 4),
      a ≠ b → a ≠ d → b ≠ d →
      |∑ l : Fin 3, m4WitnessShifts ja l * v a l| = 1 →
      |∑ l : Fin 3, m4WitnessShifts jb l * v b l| = 1 →
      |∑ l : Fin 3, m4WitnessShifts jd l * v d l| = 1 → False := by
    intro a b d ja jb jd hab had hbd ha hb hd
    have hsum_ge : 3 ≤ ∑ i : Fin N, (|v i 0| + |v i 1| + |v i 2|) := by
      have hsub : ({a, b, d} : Finset (Fin N)) ⊆ Finset.univ := Finset.subset_univ _
      have h1 := Finset.sum_le_sum_of_subset_of_nonneg hsub
        (fun i _ _ => by positivity : ∀ i ∈ Finset.univ, i ∉ ({a, b, d} : Finset (Fin N)) →
          0 ≤ |v i 0| + |v i 1| + |v i 2|)
      have h2 : ∑ i ∈ ({a, b, d} : Finset (Fin N)), (|v i 0| + |v i 1| + |v i 2|) =
          (|v a 0| + |v a 1| + |v a 2|) + (|v b 0| + |v b 1| + |v b 2|) +
            (|v d 0| + |v d 1| + |v d 2|) := by
        rw [Finset.sum_insert (by simp [hab, had]), Finset.sum_insert (by simp [hbd]),
          Finset.sum_singleton]
        ring
      linarith [hl1_ge a ja ha, hl1_ge b jb hb, hl1_ge d jd hd]
    have hsum_le : ∑ i : Fin N, (|v i 0| + |v i 1| + |v i 2|) ≤ 3 * c := by
      rw [Finset.sum_add_distrib, Finset.sum_add_distrib]
      linarith [hcap 0, hcap 1, hcap 2]
    linarith
  -- Helper: two distinct indices covering a pair of coordinates each with sum >= 1 contradict `2 c < 2`
  have hno_pair_cap : ∀ (a b : Fin N) (p q : Fin 3),
      a ≠ b → 1 ≤ |v a p| + |v a q| → 1 ≤ |v b p| + |v b q| → False := by
    intro a b p q hab ha hb
    have hsub : ({a, b} : Finset (Fin N)) ⊆ Finset.univ := Finset.subset_univ _
    have h1 := Finset.sum_le_sum_of_subset_of_nonneg hsub
      (fun i _ _ => by positivity : ∀ i ∈ Finset.univ, i ∉ ({a, b} : Finset (Fin N)) →
        0 ≤ |v i p| + |v i q|)
    rw [Finset.sum_pair hab] at h1
    have hsum_le : ∑ i : Fin N, (|v i p| + |v i q|) ≤ 2 * c := by
      rw [Finset.sum_add_distrib]; linarith [hcap p, hcap q]
    linarith
  -- Case split on equalities among `i0, i1, i2, i3`
  by_cases h01 : i0 = i1
  · subst h01
    by_cases h02 : i0 = i2
    · subst h02
      exact no_three_shift_trial_m4 (hv_lt i0) (by decide) (by decide) (by decide) hi0 hi1 hi2
    · by_cases h03 : i0 = i3
      · subst h03
        exact no_three_shift_trial_m4 (hv_lt i0) (by decide) (by decide) (by decide) hi0 hi1 hi3
      · by_cases h23 : i2 = i3
        · subst h23
          have ⟨_, hp1⟩ := (m4_pair_rigidity (hv_lt i0)).1 ⟨by rwa [← hs0], by rwa [← hs1]⟩
          have ⟨_, hp2⟩ := (m4_pair_rigidity (hv_lt i2)).2.1 ⟨by rwa [← hs2], by rwa [← hs3]⟩
          exact hno_pair_cap i0 i2 0 1 h02 (by linarith [abs_sub (v i0 0) (v i0 1)])
            (by linarith [abs_add_le (v i2 0) (v i2 1)])
        · exact hno_three_distinct i0 i2 i3 0 2 3 h02 h03 h23 hi0 hi2 hi3
  · by_cases h02 : i0 = i2
    · subst h02
      by_cases h03 : i0 = i3
      · subst h03
        exact no_three_shift_trial_m4 (hv_lt i0) (by decide) (by decide) (by decide) hi0 hi2 hi3
      · by_cases h13 : i1 = i3
        · subst h13
          have ⟨_, hp1⟩ := (m4_pair_rigidity (hv_lt i0)).2.2.2.2.1 ⟨by rwa [← hs0], by rwa [← hs2]⟩
          have ⟨_, hp2⟩ := (m4_pair_rigidity (hv_lt i1)).2.2.2.2.2 ⟨by rwa [← hs1], by rwa [← hs3]⟩
          exact hno_pair_cap i0 i1 1 2 h01 (by linarith [abs_sub (v i0 1) (v i0 2)])
            (by linarith [abs_add_le (v i1 1) (v i1 2)])
        · exact hno_three_distinct i0 i1 i3 0 1 3 h01 h03 h13 hi0 hi1 hi3
    · by_cases h12 : i1 = i2
      · subst h12
        by_cases h03 : i0 = i3
        · subst h03
          have ⟨_, hp1⟩ := (m4_pair_rigidity (hv_lt i0)).2.2.1 ⟨by rwa [← hs0], by rwa [← hs3]⟩
          have ⟨_, hp2⟩ := (m4_pair_rigidity (hv_lt i1)).2.2.2.1 ⟨by rwa [← hs1], by rwa [← hs2]⟩
          exact hno_pair_cap i0 i1 0 2 h01 (by linarith [abs_add_le (v i0 0) (v i0 2)])
            (by linarith [abs_sub (v i1 0) (v i1 2)])
        · by_cases h13 : i1 = i3
          · subst h13
            exact no_three_shift_trial_m4 (hv_lt i1) (by decide) (by decide) (by decide) hi1 hi2 hi3
          · exact hno_three_distinct i0 i1 i3 0 1 3 h01 h03 h13 hi0 hi1 hi3
      · exact hno_three_distinct i0 i1 i2 0 1 2 h01 h02 h12 hi0 hi1 hi2

/-- Lower bound `T^*(4) >= 3`: for every `t < 3`, `AdmitsTrialCollection 4 t` is false. -/
theorem not_admitsTrialCollection_four_of_lt_three {t : ℝ} (ht : t < 3) :
    ¬ AdmitsTrialCollection 4 t := by
  rintro ⟨ht0, hadm⟩
  have hS : ∀ j l, m4WitnessShifts j l = 1 ∨ m4WitnessShifts j l = -1 := by
    intro j l; fin_cases j <;> fin_cases l <;> norm_num [m4WitnessShifts]
  have hsum : ∑ _l : Fin 3, (t / 3) = t := by
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]; ring
  exact not_profileAdmitsTrials_m4Witness (c := t / 3) (by linarith)
    (hadm 3 m4WitnessShifts (fun _ => t / 3) hS (fun _ => by linarith) hsum)

/-- Lower bound `T^*(5) >= 3`: for every `t < 3`, `AdmitsTrialCollection 5 t` is false
(via the 5 pairwise distinct mod-negation shift rows `m5WitnessShifts` on 4 classes with
zero capacity on class `3`). -/
theorem not_admitsTrialCollection_five_of_lt_three {t : ℝ} (ht : t < 3) :
    ¬ AdmitsTrialCollection 5 t := by
  rintro ⟨ht0, hadm⟩
  let κ : Fin 4 → ℝ := ![t / 3, t / 3, t / 3, 0]
  have hS : ∀ j l, m5WitnessShifts j l = 1 ∨ m5WitnessShifts j l = -1 := by
    intro j l; fin_cases j <;> fin_cases l <;> norm_num [m5WitnessShifts]
  have hκ_nn : ∀ l : Fin 4, 0 ≤ κ l := by
    intro l; fin_cases l <;> simp [κ] <;> linarith
  have hκ_sum : ∑ l : Fin 4, κ l = t := by
    rw [Fin.sum_univ_four]; simp [κ]; ring
  obtain ⟨N, v, hcap, hhit⟩ := hadm 4 m5WitnessShifts κ hS hκ_nn hκ_sum
  have hv3_zero : ∀ i : Fin N, v i 3 = 0 := by
    intro i
    have h1 : |v i 3| ≤ ∑ k : Fin N, |v k 3| :=
      Finset.single_le_sum (f := fun k : Fin N => |v k 3|) (fun k _ => abs_nonneg _) (Finset.mem_univ i)
    have h2 : ∑ k : Fin N, |v k 3| ≤ 0 := by simpa [κ] using hcap 3
    exact abs_eq_zero.mp (le_antisymm (le_trans h1 h2) (abs_nonneg _))
  apply not_profileAdmitsTrials_m4Witness (c := t / 3) (by linarith)
  refine ⟨N, fun i l => v i l.castSucc, ?_, ?_⟩
  · intro l
    fin_cases l
    · simpa [κ] using hcap 0
    · simpa [κ] using hcap 1
    · simpa [κ] using hcap 2
  · intro j
    obtain ⟨i, hi⟩ := hhit j.castSucc
    refine ⟨i, ?_⟩
    have hsum_eq : ∑ l : Fin 4, m5WitnessShifts j.castSucc l * v i l =
        ∑ l : Fin 3, m4WitnessShifts j l * v i l.castSucc := by
      rw [Fin.sum_univ_four, Fin.sum_univ_three, hv3_zero i, mul_zero, add_zero]
      fin_cases j <;> norm_num [m5WitnessShifts, m4WitnessShifts]
    rwa [← hsum_eq]

/-- Theorem 12 (W19-07): exact small-`m` multi-trial barrier `T^*(4) = 3`. -/
theorem Tstar_four_eq_three : Tstar 4 = 3 := by
  unfold Tstar
  refine le_antisymm ?_ ?_
  · exact csInf_le ⟨3, fun t ht => by
      by_contra hlt
      exact not_admitsTrialCollection_four_of_lt_three (not_le.mp hlt) ht⟩
      (admitsTrialCollection_four le_rfl)
  · exact le_csInf ⟨3, admitsTrialCollection_four le_rfl⟩ fun t ht => by
      by_contra hlt
      exact not_admitsTrialCollection_four_of_lt_three (not_le.mp hlt) ht

/-- Theorem 12 (W19-07): exact small-`m` multi-trial barrier `T^*(5) = 3`. -/
theorem Tstar_five_eq_three : Tstar 5 = 3 := by
  unfold Tstar
  refine le_antisymm ?_ ?_
  · exact csInf_le ⟨3, fun t ht => by
      by_contra hlt
      exact not_admitsTrialCollection_five_of_lt_three (not_le.mp hlt) ht⟩
      (admitsTrialCollection_five le_rfl)
  · exact le_csInf ⟨3, admitsTrialCollection_five le_rfl⟩ fun t ht => by
      by_contra hlt
      exact not_admitsTrialCollection_five_of_lt_three (not_le.mp hlt) ht

end WhPlanarPriceAmanoBreak.UniversalDetEntropyObstruction
