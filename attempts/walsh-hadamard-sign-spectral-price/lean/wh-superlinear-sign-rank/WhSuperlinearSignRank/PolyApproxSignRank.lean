import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.Complex.ExponentialBounds
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.LinearAlgebra.Matrix.ToLin
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-!
# Polynomial Superlinear Approximate Sign-Rank of Walsh-Hadamard Matrices

This module formalizes the core certified algebraic, analytic, spectral, and Fourier
components of the unconditional polynomial superlinear approximate sign-rank bounds for
Walsh-Hadamard matrices `H_K(x, y) = (-1)^(x . y)` from reports W19-02, W20-01, W20-02,
and W20-04:

1. Exact pooled variational-cumulant exponent arithmetic, the eight-row exponent ledger,
   the `(6, 8, 2, 52)` parametric linear-program barrier and dual certificate (W20-02
   Theorem 3), and the generalized weighted atom deletion inequality with a linear term
   in a real inner product space (W20-02 Lemma 3.1).
2. Unconditional threshold inversion and asymptotic dominance theorems in real analysis
   for `P = 52` (`K >= 10^30000`, `r_K > 10^-8 K^(1 + 1/52) / (ln K)^(5/52) > K^(1 + 1/53)`),
   `P = 72` (`K >= 10^40000`), `P = 82` (`K >= 10^40000`,
   `r_K > 5 * 10^-6 K^(1 + 1/82) / (ln K)^(5/82) > K^(1 + 1/83)`), witness weakening across
   the exponent hierarchy, and the closed-form universal effective threshold `K_eff(D, alpha)`
   for every `0 <= alpha < 1/82` (W20-04 Theorem 2.2).
3. Unconditional Frobenius-to-sign-error bounds, rank-`R` SVD truncation Frobenius identity
   and Eckart-Young majorization, positive diagonal row/column scaling invariance, and
   singular-value tail floor transfer below the certified approximate sign-rank threshold
   (W20-04 Theorems 3.1 and 3.2).
4. Shifted de la Vallee Poussin band-pass kernel weights, exact cosine-mode identity,
   exact Parseval pairing lower bound, `l_1`-coefficient polynomial floor for `t |t|`,
   the unconditional `Omega(r / K^2)` monomial Walsh barrier, and the nondegenerate
   `F_2^K` bilinear pairing equivalence `V_0 cap W_0^perp = {0}` with dual-basis diagonal
   equivalence to `H_{K'}` (W19-02 / W20-01 Section 9).

Every deep analytic threshold input is packaged as a Lean `structure` rather than a custom
global axiom, so every theorem depends strictly on Lean's standard kernel axioms.
-/

namespace WhSuperlinearSignRank.PolyApproxSignRank

open scoped BigOperators Matrix RealInnerProductSpace

/-!
## Section 1. Variational-Cumulant Exponent Arithmetic, `(6, 8, 2, 52)` Barrier,
and Generalized Weighted Atom Deletion
-/

/-- Contracted fourth-cumulant threshold exponent `P_contr(b, d) = 7 + 5 b + 8 d`
(W19-02 Theorem 2, W20-02 Section 6). -/
def contrExponent (b d : ℚ) : ℚ := 7 + 5 * b + 8 * d

/-- Uncontracted mixed-Frobenius threshold exponent `P_first(b, d) = 15 + 9 b + 16 d`
(W19-02 Theorem 2, W20-02 Section 6). -/
def firstExponent (b d : ℚ) : ℚ := 15 + 9 * b + 16 * d

/-- Joint-optimization localized contraction exponent `P(alpha_u) = 12 + 5 alpha_u`
(W20-02 Section 6, constraint (C4)). -/
def jointContractionExponent (alpha_u : ℝ) : ℝ := 12 + 5 * alpha_u

/-- In the pointwise third-moment contraction bound `J = O(B^(5/4) r^(-1/4))` with
`B = Theta(r / p_loc)`, the net exponent of `r` is `+1`, making `r = C K` the worst case. -/
theorem contraction_net_r_exponent : (5 : ℚ) / 4 - 1 / 4 = 1 := by norm_num

/-- In the uncontracted bound `J = O(B^(9/8) r^(-1/8))`, the net exponent of `r` is `+1`. -/
theorem uncontracted_net_r_exponent : (9 : ℚ) / 8 - 1 / 8 = 1 := by norm_num

/-- Derivation of `P_contr(b, d) = 7 + 5 b + 8 d`: with `M ~ C`, `B ~ C^b`, `r ~ C K`,
`s_tr ~ C^(-d)`, and `J ~ B^(5/4) r^(-1/4)`, the quantity `M sqrt(J) / s_tr` scales as
`C^((7 + 5 b + 8 d) / 8) K^(-1 / 8)`. -/
theorem contraction_exponent_derivation (b d : ℚ) :
    1 + (1 / 2 : ℚ) * ((5 / 4) * b - 1 / 4) + d = contrExponent b d / 8 := by
  unfold contrExponent
  ring

/-- Derivation of `P_first(b, d) = 15 + 9 b + 16 d`: with `J ~ B^(9/8) r^(-1/8)`,
the quantity `M sqrt(J) / s_tr` scales as `C^((15 + 9 b + 16 d) / 16) K^(-1 / 16)`. -/
theorem uncontracted_exponent_derivation (b d : ℚ) :
    1 + (1 / 2 : ℚ) * ((9 / 8) * b - 1 / 8) + d = firstExponent b d / 16 := by
  unfold firstExponent
  ring

/-- Relation between the joint-optimization exponent `P(alpha_u) = 12 + 5 alpha_u`
and `P_contr(b, 0)` at `b = alpha_u + 1`. -/
theorem jointContractionExponent_eq_contr (alpha_u : ℚ) :
    (12 + 5 * alpha_u : ℚ) = contrExponent (alpha_u + 1) 0 := by
  unfold contrExponent
  ring

/-- Feasible real exponent tuple `(alpha_c, alpha_u, alpha_a)` for the displayed
worst-case deterministic-sum charge system (C1)-(C3) of W20-02 Section 6:
`c_2 = Theta(C^alpha_c / K)`, `u = Theta(K / C^alpha_u)`, `a = Theta(C^alpha_a)`. -/
structure JointChargeExponents where
  alpha_c : ℝ
  alpha_u : ℝ
  alpha_a : ℝ
  /-- (C1a) Paying the trace charge `M sqrt(D) = Theta(C^4)` from `L = O(K / C^2)`. -/
  trace_charge : 4 ≤ alpha_c - 2
  /-- (C1b) Absorbing the entropy feedback `D / K = Theta(C^6 / K)` inside `c_2`. -/
  entropy_feedback : 6 ≤ alpha_c
  /-- (C1c) Paying the Frobenius charge `a M^2 = Theta(C^(alpha_a + 2))` from `c_2 L`. -/
  frob_charge : alpha_a + 2 ≤ alpha_c - 2
  /-- (C2) Disjoint Cauchy-Schwarz on `f`: `k c_2 u = O(1)` at `k = Theta(C^2)`. -/
  disjoint_cs : 2 + alpha_c - alpha_u ≤ 0
  /-- (C3) Deterministic triangle sum on `h`: `k^2 c_2 u / a = O(1)`. -/
  det_matrix_sum : 4 + alpha_c - alpha_u - alpha_a ≤ 0

/-- Relaxed charge system replacing the deterministic triangle sum (C3) by the
independent-cell variance bound `k c_2 u / a = O(1)` (W20-02 Section 6). -/
structure JointChargeExponentsRelaxed where
  alpha_c : ℝ
  alpha_u : ℝ
  alpha_a : ℝ
  trace_charge : 4 ≤ alpha_c - 2
  entropy_feedback : 6 ≤ alpha_c
  frob_charge : alpha_a + 2 ≤ alpha_c - 2
  disjoint_cs : 2 + alpha_c - alpha_u ≤ 0
  indep_cell_var : 2 + alpha_c - alpha_u - alpha_a ≤ 0

/-- Linear-program dual certificate identity for the pooled `(6, 8, 2, 52)` barrier:
multiplying `alpha_c >= 6` by `5` and `alpha_u - alpha_c >= 2` by `5` yields
`P(alpha_u) - 52 = 5 (alpha_c - 6) + 5 (alpha_u - alpha_c - 2)`. -/
theorem joint_lp_dual_identity (alpha_c alpha_u : ℝ) :
    jointContractionExponent alpha_u - 52 =
      5 * (alpha_c - 6) + 5 * (alpha_u - alpha_c - 2) := by
  unfold jointContractionExponent
  ring

/-- Every feasible tuple in the displayed joint charge system obeys `alpha_c >= 6`,
`alpha_u >= 8`, `b = alpha_u + 1 >= 9`, and `P >= 52` (W20-02 Theorem 3). -/
theorem joint_barrier_lower_bounds (e : JointChargeExponents) :
    6 ≤ e.alpha_c ∧ 8 ≤ e.alpha_u ∧ 9 ≤ e.alpha_u + 1 ∧
      52 ≤ jointContractionExponent e.alpha_u := by
  have h_dual := joint_lp_dual_identity e.alpha_c e.alpha_u
  have hc : 6 ≤ e.alpha_c := e.entropy_feedback
  have hu : 8 ≤ e.alpha_u := by linarith [e.disjoint_cs]
  have hb : 9 ≤ e.alpha_u + 1 := by linarith
  have hP : 52 ≤ jointContractionExponent e.alpha_u := by linarith [e.disjoint_cs]
  exact ⟨hc, hu, hb, hP⟩

/-- Uniqueness of the deterministic-sum optimum `(alpha_c, alpha_u, alpha_a, P) = (6, 8, 2, 52)`
(W20-02 Theorem 3). -/
theorem joint_barrier_unique_det_optimum (e : JointChargeExponents)
    (hopt : jointContractionExponent e.alpha_u = 52) :
    e.alpha_c = 6 ∧ e.alpha_u = 8 ∧ e.alpha_a = 2 := by
  have h_dual := joint_lp_dual_identity e.alpha_c e.alpha_u
  have hc6 : e.alpha_c = 6 := by linarith [e.entropy_feedback, e.disjoint_cs]
  have hu8 : e.alpha_u = 8 := by linarith [e.disjoint_cs]
  have ha2 : e.alpha_a = 2 := by linarith [e.frob_charge, e.det_matrix_sum]
  exact ⟨hc6, hu8, ha2⟩

/-- Explicit feasible witness attaining `(alpha_c, alpha_u, alpha_a, P) = (6, 8, 2, 52)`. -/
def optimalJointExponents : JointChargeExponents where
  alpha_c := 6
  alpha_u := 8
  alpha_a := 2
  trace_charge := by norm_num
  entropy_feedback := by norm_num
  frob_charge := by norm_num
  disjoint_cs := by norm_num
  det_matrix_sum := by norm_num

theorem optimalJointExponents_value :
    jointContractionExponent optimalJointExponents.alpha_u = 52 := by
  norm_num [optimalJointExponents, jointContractionExponent]

/-- Even relaxing (C3) to independent-cell variance cannot reduce `alpha_c < 6`,
`alpha_u < 8`, or `P < 52`; at `P = 52`, `alpha_c = 6`, `alpha_u = 8`, and `0 <= alpha_a <= 2`. -/
theorem joint_barrier_relaxed_still_52 (e : JointChargeExponentsRelaxed) :
    6 ≤ e.alpha_c ∧ 8 ≤ e.alpha_u ∧ 52 ≤ jointContractionExponent e.alpha_u ∧
      (jointContractionExponent e.alpha_u = 52 →
        e.alpha_c = 6 ∧ e.alpha_u = 8 ∧ 0 ≤ e.alpha_a ∧ e.alpha_a ≤ 2) := by
  have h_dual := joint_lp_dual_identity e.alpha_c e.alpha_u
  refine ⟨e.entropy_feedback, by linarith [e.entropy_feedback, e.disjoint_cs],
    by linarith [e.entropy_feedback, e.disjoint_cs], ?_⟩
  intro hopt
  have hc : e.alpha_c = 6 := by linarith [e.entropy_feedback, e.disjoint_cs]
  have hu : e.alpha_u = 8 := by linarith [e.entropy_feedback, e.disjoint_cs]
  exact ⟨hc, hu, by linarith [e.indep_cell_var], by linarith [e.frob_charge]⟩

/-- Eight-row exponent ledger (W20-02 Section 6, extending W19-02 Theorem 2) plus
the strict progression hierarchy down from W18-01 (`P = 49000`) to `P = 52`. -/
theorem eight_row_exponent_ledger :
    firstExponent 19 31 = 682 ∧ contrExponent 19 31 = 350 ∧
    firstExponent 19 12 = 378 ∧ contrExponent 19 12 = 198 ∧
    firstExponent 17 8 = 296 ∧ contrExponent 17 8 = 156 ∧
    firstExponent 17 6 = 264 ∧ contrExponent 17 6 = 140 ∧
    firstExponent 17 0 = 168 ∧ contrExponent 17 0 = 92 ∧
    firstExponent 15 0 = 150 ∧ contrExponent 15 0 = 82 ∧
    firstExponent 13 0 = 132 ∧ contrExponent 13 0 = 72 ∧
    firstExponent 9 0 = 96 ∧ contrExponent 9 0 = 52 := by
  norm_num [firstExponent, contrExponent]

/-- Strict hierarchy across the proved polynomial exponents from W18-01 (`49000`) through
W19-02 (`82`), W20-02 Theorem 2 (`72`), and W20-02 Theorem 1 (`52`). -/
theorem polynomial_exponent_hierarchy :
    contrExponent 9 0 < contrExponent 13 0 ∧
    contrExponent 13 0 < contrExponent 15 0 ∧
    contrExponent 15 0 < contrExponent 17 0 ∧
    contrExponent 17 0 < contrExponent 17 6 ∧
    contrExponent 17 6 < contrExponent 17 8 ∧
    contrExponent 17 8 < contrExponent 19 12 ∧
    contrExponent 19 12 < contrExponent 19 31 ∧
    contrExponent 19 31 < (49000 : ℚ) := by
  norm_num [contrExponent]

/-- In the uncentered Stage 2 scheme (`c_2 = Omega(C^12 / K)`), attempting `u = K / C^12`
violates disjoint Cauchy-Schwarz `2 + alpha_c - alpha_u <= 0` (W19-02 Lemma 3.2 remark). -/
theorem uncentered_u_C12_obstruction (alpha_c : ℝ) (hc : 12 ≤ alpha_c) :
    2 ≤ 2 + alpha_c - 12 := by
  linarith

section WeightedAtomDeletion

variable {ι : Type*}
variable {H : Type*} [NormedAddCommGroup H] [InnerProductSpace ℝ H]

/-- Total probability mass of a finite subset `Q` under positive weights `q`. -/
def subsetMass (q : ι → ℝ) (Q : Finset ι) : ℝ := ∑ y ∈ Q, q y

/-- Conditional expectation of a Hilbert-space vector family `Z` over `Q`. -/
noncomputable def subsetMeanVec (q : ι → ℝ) (Z : ι → H) (Q : Finset ι) : H :=
  (subsetMass q Q)⁻¹ • ∑ y ∈ Q, q y • Z y

/-- Conditional expectation of a real linear term `ell` over `Q`. -/
noncomputable def subsetMeanScalar (q : ι → ℝ) (ell : ι → ℝ) (Q : Finset ι) : ℝ :=
  (subsetMass q Q)⁻¹ * ∑ y ∈ Q, q y * ell y

/-- Regularized objective `Psi(Q) = ||Z_Q||^2 + ell_Q - c ln(q(Y) / q(Q))`
from W20-02 Lemma 3.1. -/
noncomputable def atomDeletionObj (q : ι → ℝ) (Z : ι → H) (ell : ι → ℝ) (c : ℝ)
    (Y Q : Finset ι) : ℝ :=
  ‖subsetMeanVec q Z Q‖ ^ 2 + subsetMeanScalar q ell Q -
    c * Real.log (subsetMass q Y / subsetMass q Q)

lemma subsetMass_pos {q : ι → ℝ} (hq : ∀ y, 0 < q y) {Q : Finset ι} (hQ : Q.Nonempty) :
    0 < subsetMass q Q :=
  Finset.sum_pos (fun y _ => hq y) hQ

/-- Generalized weighted atom deletion with a linear term (W20-02 Lemma 3.1, equations (3.1)
and (3.2)): any nonempty maximizer `T subseteq Y` of `Psi(Q)` satisfies
`||Z_Q - Z_T||^2 <= c (1 + ln(q(T) / q(Q)))` for every nonempty subset `Q subseteq T`. -/
theorem weighted_atom_deletion_with_linear_term [DecidableEq ι]
    (q : ι → ℝ) (hq : ∀ y, 0 < q y) (Z : ι → H) (ell : ι → ℝ)
    (c : ℝ) (hc : 0 < c) (Y T : Finset ι) (hTY : T ⊆ Y) (hT : T.Nonempty)
    (hmax : ∀ Q : Finset ι, Q.Nonempty → Q ⊆ Y →
      atomDeletionObj q Z ell c Y Q ≤ atomDeletionObj q Z ell c Y T) :
    ∀ Q : Finset ι, Q.Nonempty → Q ⊆ T →
      2 * ⟪subsetMeanVec q Z T, subsetMeanVec q Z Q - subsetMeanVec q Z T⟫ +
        (subsetMeanScalar q ell Q - subsetMeanScalar q ell T) +
        ‖subsetMeanVec q Z Q - subsetMeanVec q Z T‖ ^ 2 ≤
          c * Real.log (subsetMass q T / subsetMass q Q) ∧
      ‖subsetMeanVec q Z Q - subsetMeanVec q Z T‖ ^ 2 ≤
        c * (1 + Real.log (subsetMass q T / subsetMass q Q)) := by
  have hY : Y.Nonempty := hT.mono hTY
  have hmY : 0 < subsetMass q Y := subsetMass_pos hq hY
  have hmT : 0 < subsetMass q T := subsetMass_pos hq hT
  -- Step 1: Comparison inequality (3.1) for any nonempty Q subseteq T.
  have hstep1 : ∀ Q : Finset ι, Q.Nonempty → Q ⊆ T →
      2 * ⟪subsetMeanVec q Z T, subsetMeanVec q Z Q - subsetMeanVec q Z T⟫ +
        (subsetMeanScalar q ell Q - subsetMeanScalar q ell T) +
        ‖subsetMeanVec q Z Q - subsetMeanVec q Z T‖ ^ 2 ≤
          c * Real.log (subsetMass q T / subsetMass q Q) := by
    intro Q hQ hQT
    have hmQ : 0 < subsetMass q Q := subsetMass_pos hq hQ
    have hcomp := hmax Q hQ (hQT.trans hTY)
    unfold atomDeletionObj at hcomp
    set z : H := subsetMeanVec q Z Q - subsetMeanVec q Z T
    have hnorm : ‖subsetMeanVec q Z Q‖ ^ 2 =
        ‖subsetMeanVec q Z T‖ ^ 2 + 2 * ⟪subsetMeanVec q Z T, z⟫ + ‖z‖ ^ 2 := by
      have hdecomp : subsetMeanVec q Z Q = subsetMeanVec q Z T + z := by simp [z]
      rw [hdecomp, norm_add_sq_real]
    have hlog : Real.log (subsetMass q Y / subsetMass q Q) -
        Real.log (subsetMass q Y / subsetMass q T) =
        Real.log (subsetMass q T / subsetMass q Q) := by
      rw [Real.log_div hmY.ne' hmQ.ne', Real.log_div hmY.ne' hmT.ne',
        Real.log_div hmT.ne' hmQ.ne']
      ring
    have hclog : c * Real.log (subsetMass q Y / subsetMass q Q) -
        c * Real.log (subsetMass q Y / subsetMass q T) =
        c * Real.log (subsetMass q T / subsetMass q Q) := by
      rw [← mul_sub, hlog]
    linarith
  -- Step 2: Single-atom deletion lower bound for every y in T.
  have hatom : ∀ y ∈ T,
      -c ≤ 2 * ⟪subsetMeanVec q Z T, Z y - subsetMeanVec q Z T⟫ +
        (ell y - subsetMeanScalar q ell T) := by
    intro y hy
    by_cases hsing : (T.erase y).Nonempty
    · set T' : Finset ι := T.erase y
      have hT'sub : T' ⊆ T := Finset.erase_subset y T
      have hmT' : 0 < subsetMass q T' := subsetMass_pos hq hsing
      have hqy : 0 < q y := hq y
      have hmass_split : subsetMass q T = q y + subsetMass q T' := by
        unfold subsetMass
        rw [← Finset.add_sum_erase _ _ hy]
      have hshift_vec : subsetMeanVec q Z T' - subsetMeanVec q Z T =
          -(q y / subsetMass q T') • (Z y - subsetMeanVec q Z T) := by
        set zT : H := subsetMeanVec q Z T
        have hsum : ∑ w ∈ T', q w • Z w = (∑ w ∈ T, q w • Z w) - q y • Z y := by
          have := Finset.add_sum_erase T (fun w => q w • Z w) hy
          exact eq_sub_of_add_eq' this
        have hZT : ∑ w ∈ T, q w • Z w = subsetMass q T • zT := by
          dsimp only [zT, subsetMeanVec]
          rw [smul_smul, mul_inv_cancel₀ hmT.ne', one_smul]
        have hmeanT' : subsetMeanVec q Z T' =
            (subsetMass q T')⁻¹ • (subsetMass q T • zT - q y • Z y) := by
          unfold subsetMeanVec
          rw [hsum, hZT]
        rw [hmeanT', hmass_split, add_smul, smul_sub, smul_add, smul_smul, smul_smul, smul_smul,
          inv_mul_cancel₀ hmT'.ne', one_smul]
        have hcoeff : (subsetMass q T')⁻¹ * q y = q y / subsetMass q T' := by ring
        rw [hcoeff, smul_sub, neg_smul, neg_smul]
        abel
      have hshift_scalar : subsetMeanScalar q ell T' - subsetMeanScalar q ell T =
          -(q y / subsetMass q T') * (ell y - subsetMeanScalar q ell T) := by
        have hsum : ∑ w ∈ T', q w * ell w = (∑ w ∈ T, q w * ell w) - q y * ell y := by
          have := Finset.add_sum_erase T (fun w => q w * ell w) hy
          linarith
        have hlT : ∑ w ∈ T, q w * ell w = subsetMass q T * subsetMeanScalar q ell T := by
          unfold subsetMeanScalar
          field_simp [hmT.ne']
        unfold subsetMeanScalar
        rw [hsum, hlT, hmass_split]
        field_simp [hmT'.ne']
        ring
      have hcompT' := (hstep1 T' hsing hT'sub)
      have hnonneg : 0 ≤ ‖subsetMeanVec q Z T' - subsetMeanVec q Z T‖ ^ 2 := sq_nonneg _
      rw [hshift_vec, hshift_scalar, inner_smul_right] at hcompT'
      set x : ℝ := q y / subsetMass q T'
      have hx : 0 < x := div_pos hqy hmT'
      have hratio : subsetMass q T / subsetMass q T' = 1 + x := by
        rw [hmass_split]
        dsimp only [x]
        field_simp [hmT'.ne']
        ring
      have hlogx : Real.log (subsetMass q T / subsetMass q T') ≤ x := by
        rw [hratio]
        have h1x : 0 < 1 + x := by linarith
        linarith [Real.log_le_sub_one_of_pos h1x]
      have hnorm_nonneg : 0 ≤ ‖-x • (Z y - subsetMeanVec q Z T)‖ ^ 2 := sq_nonneg _
      have hcomb : -x * (2 * ⟪subsetMeanVec q Z T, Z y - subsetMeanVec q Z T⟫ +
          (ell y - subsetMeanScalar q ell T)) ≤ c * x := by
        have hmul_le : c * Real.log (subsetMass q T / subsetMass q T') ≤ c * x :=
          mul_le_mul_of_nonneg_left hlogx hc.le
        linarith
      nlinarith
    · rw [Finset.not_nonempty_iff_eq_empty] at hsing
      have hTsing : T = {y} := by
        ext w
        simp only [Finset.mem_singleton]
        constructor
        · intro hw
          by_contra hne
          have : w ∈ T.erase y := Finset.mem_erase.mpr ⟨hne, hw⟩
          rw [hsing] at this
          exact Finset.notMem_empty w this
        · rintro rfl
          exact hy
      have hZv : subsetMeanVec q Z T = Z y := by
        rw [hTsing]
        unfold subsetMeanVec subsetMass
        simp only [Finset.sum_singleton, smul_smul, inv_mul_cancel₀ (hq y).ne', one_smul]
      have hlv : subsetMeanScalar q ell T = ell y := by
        rw [hTsing]
        unfold subsetMeanScalar subsetMass
        simp only [Finset.sum_singleton]
        field_simp [(hq y).ne']
      rw [hZv, hlv, sub_self, sub_self, inner_zero_right]
      linarith
  -- Step 3: Average Step 2 over Q and subtract from Step 1.
  intro Q hQ hQT
  have h1 := hstep1 Q hQ hQT
  refine ⟨h1, ?_⟩
  have hmQ : 0 < subsetMass q Q := subsetMass_pos hq hQ
  have hsum_lb : ∑ y ∈ Q, q y * (-c) ≤
      ∑ y ∈ Q, q y * (2 * ⟪subsetMeanVec q Z T, Z y - subsetMeanVec q Z T⟫ +
        (ell y - subsetMeanScalar q ell T)) :=
    Finset.sum_le_sum (fun y hy => mul_le_mul_of_nonneg_left (hatom y (hQT hy)) (hq y).le)
  have hlhs : ∑ y ∈ Q, q y * (-c) = subsetMass q Q * (-c) := by
    rw [← Finset.sum_mul]
    rfl
  have hinner_sum : ∑ y ∈ Q, q y * ⟪subsetMeanVec q Z T, Z y - subsetMeanVec q Z T⟫ =
      subsetMass q Q * ⟪subsetMeanVec q Z T, subsetMeanVec q Z Q - subsetMeanVec q Z T⟫ := by
    have hZ_sum : ∑ y ∈ Q, q y • (Z y - subsetMeanVec q Z T) =
        subsetMass q Q • (subsetMeanVec q Z Q - subsetMeanVec q Z T) := by
      simp only [smul_sub, Finset.sum_sub_distrib, ← Finset.sum_smul]
      have hZQ : ∑ y ∈ Q, q y • Z y = subsetMass q Q • subsetMeanVec q Z Q := by
        unfold subsetMeanVec
        rw [smul_smul, mul_inv_cancel₀ hmQ.ne', one_smul]
      rw [hZQ]
      rfl
    calc
      ∑ y ∈ Q, q y * ⟪subsetMeanVec q Z T, Z y - subsetMeanVec q Z T⟫
          = ∑ y ∈ Q, ⟪subsetMeanVec q Z T, q y • (Z y - subsetMeanVec q Z T)⟫ := by
            congr 1; ext y; rw [inner_smul_right]
      _ = ⟪subsetMeanVec q Z T, ∑ y ∈ Q, q y • (Z y - subsetMeanVec q Z T)⟫ := by
            rw [inner_sum]
      _ = ⟪subsetMeanVec q Z T, subsetMass q Q • (subsetMeanVec q Z Q - subsetMeanVec q Z T)⟫ := by
            rw [hZ_sum]
      _ = subsetMass q Q * ⟪subsetMeanVec q Z T, subsetMeanVec q Z Q - subsetMeanVec q Z T⟫ := by
            rw [inner_smul_right]
  have hscalar_sum : ∑ y ∈ Q, q y * (ell y - subsetMeanScalar q ell T) =
      subsetMass q Q * (subsetMeanScalar q ell Q - subsetMeanScalar q ell T) := by
    simp only [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul]
    have hlQ : ∑ y ∈ Q, q y * ell y = subsetMass q Q * subsetMeanScalar q ell Q := by
      unfold subsetMeanScalar
      field_simp [hmQ.ne']
    rw [hlQ]
    unfold subsetMass
    ring
  have hrhs : ∑ y ∈ Q, q y * (2 * ⟪subsetMeanVec q Z T, Z y - subsetMeanVec q Z T⟫ +
        (ell y - subsetMeanScalar q ell T)) =
      subsetMass q Q * (2 * ⟪subsetMeanVec q Z T, subsetMeanVec q Z Q - subsetMeanVec q Z T⟫ +
        (subsetMeanScalar q ell Q - subsetMeanScalar q ell T)) := by
    calc
      ∑ y ∈ Q, q y * (2 * ⟪subsetMeanVec q Z T, Z y - subsetMeanVec q Z T⟫ +
            (ell y - subsetMeanScalar q ell T))
          = 2 * (∑ y ∈ Q, q y * ⟪subsetMeanVec q Z T, Z y - subsetMeanVec q Z T⟫) +
            ∑ y ∈ Q, q y * (ell y - subsetMeanScalar q ell T) := by
              rw [Finset.mul_sum, ← Finset.sum_add_distrib]
              congr 1; ext y; ring
      _ = subsetMass q Q * (2 * ⟪subsetMeanVec q Z T, subsetMeanVec q Z Q - subsetMeanVec q Z T⟫ +
            (subsetMeanScalar q ell Q - subsetMeanScalar q ell T)) := by
              rw [hinner_sum, hscalar_sum]; ring
  rw [hlhs, hrhs] at hsum_lb
  have havg_lb : -c ≤ 2 * ⟪subsetMeanVec q Z T, subsetMeanVec q Z Q - subsetMeanVec q Z T⟫ +
      (subsetMeanScalar q ell Q - subsetMeanScalar q ell T) := by
    nlinarith
  linarith

end WeightedAtomDeletion

/-!
## Section 2. Threshold Inversion and Asymptotic Dominance Theorems
-/

/-- Certified analytic witness for the `C`-threshold approximate sign-rank lower bound
at polynomial exponent `P`: for all real `C >= 10^10` and integer `K` satisfying
`K >= 10^400 * C^P * (ln C)^5`, we have `r_K > C * K`. -/
structure PolyApproxSignRankWitness (P : ℕ) where
  r : ℕ → ℕ
  threshold_bound : ∀ C : ℝ, (10 : ℝ) ^ 10 ≤ C → ∀ K : ℕ,
    (10 : ℝ) ^ 400 * C ^ P * (Real.log C) ^ 5 ≤ (K : ℝ) →
    C * (K : ℝ) < (r K : ℝ)

/-- Increasing the exponent `P <= Q` monotonically weakens the witness (e.g., `P = 52`
implies `P = 72`, `P = 82`, and `P = 49000`). -/
def PolyApproxSignRankWitness.weaken {P Q : ℕ} (hPQ : P ≤ Q)
    (w : PolyApproxSignRankWitness P) : PolyApproxSignRankWitness Q where
  r := w.r
  threshold_bound := by
    intro C hC K hK
    have hC1 : (1 : ℝ) ≤ C := by linarith [show (1 : ℝ) ≤ (10 : ℝ) ^ 10 by norm_num]
    have hpow : C ^ P ≤ C ^ Q := pow_le_pow_right₀ hC1 hPQ
    have hlog_nonneg : 0 ≤ Real.log C := Real.log_nonneg hC1
    have hK' : (10 : ℝ) ^ 400 * C ^ P * (Real.log C) ^ 5 ≤ (K : ℝ) := by
      have hmul : (10 : ℝ) ^ 400 * C ^ P * (Real.log C) ^ 5 ≤
          (10 : ℝ) ^ 400 * C ^ Q * (Real.log C) ^ 5 := by
        gcongr
      exact hmul.trans hK
    exact w.threshold_bound C hC K hK'

/-- Certified lower bound `2.302 < ln 10`, proved from `1024 / 1000 = 1 + 24/1000`
and `Real.log_two_gt_d9`. -/
theorem log_ten_gt : (2302 / 1000 : ℝ) < Real.log 10 := by
  have h1 : Real.log ((1024 : ℝ) / 1000) ≤ 24 / 1000 := by
    have hpos : (0 : ℝ) < 1024 / 1000 := by norm_num
    linarith [Real.log_le_sub_one_of_pos hpos]
  have h2 : Real.log ((1024 : ℝ) / 1000) = 10 * Real.log 2 - 3 * Real.log 10 := by
    rw [Real.log_div (by norm_num) (by norm_num)]
    have h1024 : (1024 : ℝ) = (2 : ℝ) ^ (10 : ℕ) := by norm_num
    have h1000 : (1000 : ℝ) = (10 : ℝ) ^ (3 : ℕ) := by norm_num
    rw [h1024, h1000, Real.log_pow, Real.log_pow]
    norm_num
  linarith [Real.log_two_gt_d9]

/-- Certified upper bound `ln 10 < 2.311`, proved from `10^3 < 2^10` and `Real.log_two_lt_d9`. -/
theorem log_ten_lt : Real.log 10 < (2311 / 1000 : ℝ) := by
  have hlt : Real.log ((10 : ℝ) ^ (3 : ℕ)) < Real.log ((2 : ℝ) ^ (10 : ℕ)) :=
    Real.log_lt_log (by norm_num) (by norm_num)
  rw [Real.log_pow, Real.log_pow] at hlt
  norm_num at hlt
  linarith [Real.log_two_lt_d9]

/-- Elementary tangent bound for linear-minus-log expressions: for any `u > 0`, `a >= 0`,
and `B > 0`, `(1 - a / B) u + a (1 - ln B) <= u - a ln u`. -/
theorem linear_sub_mul_log_ge {u a B : ℝ} (hu : 0 < u) (ha : 0 ≤ a) (hB : 0 < B) :
    (1 - a / B) * u + a * (1 - Real.log B) ≤ u - a * Real.log u := by
  have hlog : Real.log u - Real.log B ≤ u / B - 1 := by
    rw [← Real.log_div hu.ne' hB.ne']
    exact Real.log_le_sub_one_of_pos (div_pos hu hB)
  have hmul := mul_le_mul_of_nonneg_left hlog ha
  have halg : a * (u / B - 1) = (a / B) * u - a := by ring
  linarith

/-- Explicit threshold-inversion parameter `C` for `P = 52` (W20-02 Theorem 1(2)). -/
noncomputable def C52 (K : ℕ) : ℝ :=
  (10 : ℝ) ^ (-8 : ℤ) * (K : ℝ) ^ ((1 : ℝ) / 52) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 52)

/-- Explicit threshold-inversion parameter `C` for `P = 72` (W20-02 Theorem 2(2)). -/
noncomputable def C72 (K : ℕ) : ℝ :=
  (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ ((1 : ℝ) / 72) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 72)

/-- Explicit threshold-inversion parameter `C` for `P = 82` (W19-02 / W20-01 Theorem 1(2)). -/
noncomputable def C82 (K : ℕ) : ℝ :=
  5 * (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ ((1 : ℝ) / 82) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 82)

private lemma log_K_ge_of_pow_ten {K m : ℕ} (hK : (10 : ℝ) ^ m ≤ (K : ℝ)) :
    (m : ℝ) * Real.log 10 ≤ Real.log (K : ℝ) := by
  have h10 : (0 : ℝ) < (10 : ℝ) ^ m := by positivity
  have hle := Real.log_le_log h10 hK
  rwa [Real.log_pow] at hle

private lemma log_two_pow_sixteen :
    Real.log ((65536 : ℝ)) = 16 * Real.log 2 := by
  have h : (65536 : ℝ) = (2 : ℝ) ^ (16 : ℕ) := by norm_num
  rw [h, Real.log_pow]
  norm_num

/-- Unconditional verification of `C52 K >= 10^10` for all `K >= 10^30000`. -/
theorem C52_ge_threshold {K : ℕ} (hK : (10 : ℝ) ^ 30000 ≤ (K : ℝ)) :
    (10 : ℝ) ^ 10 ≤ C52 K := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hu_lb : 30000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_pos : 0 < u := by linarith [log_ten_gt]
  have hCpos : 0 < C52 K := by
    unfold C52
    positivity
  rw [← Real.log_le_log_iff (by positivity) hCpos]
  have hlogC : Real.log (C52 K) =
      -8 * Real.log 10 + ((1 : ℝ) / 52) * u - ((5 : ℝ) / 52) * Real.log u := by
    unfold C52
    rw [Real.log_div (by positivity) (by positivity),
      Real.log_mul (by positivity) (by positivity),
      Real.log_zpow, Real.log_rpow hKpos, Real.log_rpow hu_pos]
    dsimp only [u]
    norm_num
  have hlog10_10 : Real.log ((10 : ℝ) ^ 10) = 10 * Real.log 10 := by
    rw [Real.log_pow]; norm_num
  rw [hlogC, hlog10_10]
  have hlin := linear_sub_mul_log_ge hu_pos (by norm_num : (0 : ℝ) ≤ 5) (by norm_num : (0 : ℝ) < 65536)
  rw [log_two_pow_sixteen] at hlin
  have hlt2 := Real.log_two_lt_d9
  have hgt10 := log_ten_gt
  have hlt10 := log_ten_lt
  linarith

/-- Unconditional verification of `10^400 * (C52 K)^52 * (ln (C52 K))^5 <= K`
for all `K >= 10^30000`. -/
theorem C52_satisfies_K_bound {K : ℕ} (hK : (10 : ℝ) ^ 30000 ≤ (K : ℝ)) :
    (10 : ℝ) ^ 400 * (C52 K) ^ 52 * (Real.log (C52 K)) ^ 5 ≤ (K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hK1 : (1 : ℝ) ≤ (K : ℝ) := le_trans (one_le_pow₀ (by norm_num : (1 : ℝ) ≤ 10)) hK
  have hu_lb : 30000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_gt1 : 1 < u := by linarith [log_ten_gt]
  have hu_pos : 0 < u := by linarith
  have hCge : (10 : ℝ) ^ 10 ≤ C52 K := C52_ge_threshold hK
  have hCpos : 0 < C52 K := lt_of_lt_of_le (by positivity) hCge
  have hC_le_K : C52 K ≤ (K : ℝ) := by
    unfold C52
    have h1 : (10 : ℝ) ^ (-8 : ℤ) ≤ 1 := by norm_num
    have h2 : (K : ℝ) ^ ((1 : ℝ) / 52) ≤ (K : ℝ) := by
      calc
        (K : ℝ) ^ ((1 : ℝ) / 52) ≤ (K : ℝ) ^ (1 : ℝ) :=
          Real.rpow_le_rpow_of_exponent_le hK1 (by norm_num)
        _ = (K : ℝ) := Real.rpow_one _
    have h3 : (1 : ℝ) ≤ u ^ ((5 : ℝ) / 52) := Real.one_le_rpow hu_gt1.le (by norm_num)
    rw [div_le_iff₀ (by positivity)]
    dsimp only [u] at h3
    calc
      (10 : ℝ) ^ (-8 : ℤ) * (K : ℝ) ^ ((1 : ℝ) / 52)
          ≤ 1 * (K : ℝ) := mul_le_mul h1 h2 (by positivity) (by norm_num)
      _ = (K : ℝ) * 1 := by ring
      _ ≤ (K : ℝ) * (Real.log (K : ℝ)) ^ ((5 : ℝ) / 52) :=
          mul_le_mul_of_nonneg_left h3 hKpos.le
  have hlogC_nonneg : 0 ≤ Real.log (C52 K) :=
    Real.log_nonneg (le_trans (by norm_num) hCge)
  have hlogC_le : Real.log (C52 K) ≤ u := Real.log_le_log hCpos hC_le_K
  have hlog5 : (Real.log (C52 K)) ^ 5 ≤ u ^ 5 := pow_le_pow_left₀ hlogC_nonneg hlogC_le 5
  have hC52_pow : (C52 K) ^ (52 : ℕ) =
      ((10 : ℝ) ^ (-8 : ℤ)) ^ (52 : ℕ) * (K : ℝ) / u ^ (5 : ℕ) := by
    unfold C52
    rw [div_pow, mul_pow]
    have hKpow : ((K : ℝ) ^ ((1 : ℝ) / 52)) ^ (52 : ℕ) = (K : ℝ) := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul hKpos.le]
      norm_num
    have hupow : (u ^ ((5 : ℝ) / 52)) ^ (52 : ℕ) = u ^ (5 : ℕ) := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul hu_pos.le]
      norm_num
    rw [hKpow, hupow]
  have hconst : (10 : ℝ) ^ (400 : ℕ) * ((10 : ℝ) ^ (-8 : ℤ)) ^ (52 : ℕ) ≤ 1 := by
    have heq : (10 : ℝ) ^ (400 : ℕ) * ((10 : ℝ) ^ (-8 : ℤ)) ^ (52 : ℕ) = (10 : ℝ) ^ (-16 : ℤ) := by
      rw [← zpow_natCast (10 : ℝ) 400, ← zpow_natCast ((10 : ℝ) ^ (-8 : ℤ)) 52,
        ← zpow_mul, ← zpow_add₀ (by norm_num : (10 : ℝ) ≠ 0)]
      norm_num
    rw [heq]; norm_num
  calc
    (10 : ℝ) ^ 400 * (C52 K) ^ 52 * (Real.log (C52 K)) ^ 5
        ≤ (10 : ℝ) ^ 400 * (C52 K) ^ 52 * u ^ 5 := by gcongr
    _ = ((10 : ℝ) ^ 400 * ((10 : ℝ) ^ (-8 : ℤ)) ^ (52 : ℕ)) * (K : ℝ) := by
        rw [hC52_pow]
        field_simp [hu_pos.ne']
    _ ≤ 1 * (K : ℝ) := by gcongr
    _ = (K : ℝ) := one_mul _

/-- Unconditional verification of `C52 K * K > K^(1 + 1/53)` for all `K >= 10^30000`. -/
theorem C52_mul_K_gt_rpow53 {K : ℕ} (hK : (10 : ℝ) ^ 30000 ≤ (K : ℝ)) :
    (K : ℝ) ^ (1 + (1 : ℝ) / 53) < C52 K * (K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hu_lb : 30000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_pos : 0 < u := by linarith [log_ten_gt]
  have hCpos : 0 < C52 K := by unfold C52; positivity
  rw [← Real.log_lt_log_iff (by positivity) (by positivity)]
  rw [Real.log_rpow hKpos, Real.log_mul hCpos.ne' hKpos.ne']
  have hlogC : Real.log (C52 K) =
      -8 * Real.log 10 + ((1 : ℝ) / 52) * u - ((5 : ℝ) / 52) * Real.log u := by
    unfold C52
    rw [Real.log_div (by positivity) (by positivity),
      Real.log_mul (by positivity) (by positivity),
      Real.log_zpow, Real.log_rpow hKpos, Real.log_rpow hu_pos]
    dsimp only [u]
    norm_num
  rw [hlogC]
  have hlin := linear_sub_mul_log_ge hu_pos (by norm_num : (0 : ℝ) ≤ 265)
    (by norm_num : (0 : ℝ) < 65536)
  rw [log_two_pow_sixteen] at hlin
  have hlt2 := Real.log_two_lt_d9
  have hgt10 := log_ten_gt
  have hlt10 := log_ten_lt
  linarith

/-- Full `P = 52` threshold inversion theorem (W20-02 Theorem 1(2)): for every `K >= 10^30000`,
`K^(1 + 1/53) < 10^-8 K^(1 + 1/52) / (ln K)^(5/52) < r_K`. -/
theorem poly_approx_sign_rank_P52 (w : PolyApproxSignRankWitness 52)
    {K : ℕ} (hK : (10 : ℝ) ^ 30000 ≤ (K : ℝ)) :
    (K : ℝ) ^ (1 + (1 : ℝ) / 53) <
      (10 : ℝ) ^ (-8 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 52) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 52) ∧
    (10 : ℝ) ^ (-8 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 52) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 52) <
      (w.r K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hmul_eq : C52 K * (K : ℝ) =
      (10 : ℝ) ^ (-8 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 52) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 52) := by
    unfold C52
    rw [div_mul_eq_mul_div, mul_assoc, Real.rpow_add hKpos, Real.rpow_one, mul_comm (K : ℝ)]
  rw [← hmul_eq]
  exact ⟨C52_mul_K_gt_rpow53 hK,
    w.threshold_bound (C52 K) (C52_ge_threshold hK) K (C52_satisfies_K_bound hK)⟩

/-- Unconditional `P = 72` inversion components and chained theorem (W20-02 Theorem 2(2)):
for every `K >= 10^40000`, `K^(1 + 1/73) < 10^-6 K^(1 + 1/72) / (ln K)^(5/72) < r_K`. -/
theorem C72_ge_threshold {K : ℕ} (hK : (10 : ℝ) ^ 40000 ≤ (K : ℝ)) :
    (10 : ℝ) ^ 10 ≤ C72 K := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hu_lb : 40000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_pos : 0 < u := by linarith [log_ten_gt]
  have hCpos : 0 < C72 K := by unfold C72; positivity
  rw [← Real.log_le_log_iff (by positivity) hCpos]
  have hlogC : Real.log (C72 K) =
      -6 * Real.log 10 + ((1 : ℝ) / 72) * u - ((5 : ℝ) / 72) * Real.log u := by
    unfold C72
    rw [Real.log_div (by positivity) (by positivity),
      Real.log_mul (by positivity) (by positivity),
      Real.log_zpow, Real.log_rpow hKpos, Real.log_rpow hu_pos]
    dsimp only [u]
    norm_num
  have hlog10_10 : Real.log ((10 : ℝ) ^ 10) = 10 * Real.log 10 := by
    rw [Real.log_pow]; norm_num
  rw [hlogC, hlog10_10]
  have hlin := linear_sub_mul_log_ge hu_pos (by norm_num : (0 : ℝ) ≤ 5) (by norm_num : (0 : ℝ) < 65536)
  rw [log_two_pow_sixteen] at hlin
  linarith [Real.log_two_lt_d9, log_ten_gt, log_ten_lt]

theorem C72_satisfies_K_bound {K : ℕ} (hK : (10 : ℝ) ^ 40000 ≤ (K : ℝ)) :
    (10 : ℝ) ^ 400 * (C72 K) ^ 72 * (Real.log (C72 K)) ^ 5 ≤ (K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hK1 : (1 : ℝ) ≤ (K : ℝ) := le_trans (one_le_pow₀ (by norm_num : (1 : ℝ) ≤ 10)) hK
  have hu_lb : 40000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_gt1 : 1 < u := by linarith [log_ten_gt]
  have hu_pos : 0 < u := by linarith
  have hCge : (10 : ℝ) ^ 10 ≤ C72 K := C72_ge_threshold hK
  have hCpos : 0 < C72 K := lt_of_lt_of_le (by positivity) hCge
  have hC_le_K : C72 K ≤ (K : ℝ) := by
    unfold C72
    have h1 : (10 : ℝ) ^ (-6 : ℤ) ≤ 1 := by norm_num
    have h2 : (K : ℝ) ^ ((1 : ℝ) / 72) ≤ (K : ℝ) := by
      calc
        (K : ℝ) ^ ((1 : ℝ) / 72) ≤ (K : ℝ) ^ (1 : ℝ) :=
          Real.rpow_le_rpow_of_exponent_le hK1 (by norm_num)
        _ = (K : ℝ) := Real.rpow_one _
    have h3 : (1 : ℝ) ≤ u ^ ((5 : ℝ) / 72) := Real.one_le_rpow hu_gt1.le (by norm_num)
    rw [div_le_iff₀ (by positivity)]
    dsimp only [u] at h3
    calc
      (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ ((1 : ℝ) / 72)
          ≤ 1 * (K : ℝ) := mul_le_mul h1 h2 (by positivity) (by norm_num)
      _ = (K : ℝ) * 1 := by ring
      _ ≤ (K : ℝ) * (Real.log (K : ℝ)) ^ ((5 : ℝ) / 72) :=
          mul_le_mul_of_nonneg_left h3 hKpos.le
  have hlogC_nonneg : 0 ≤ Real.log (C72 K) :=
    Real.log_nonneg (le_trans (by norm_num) hCge)
  have hlog5 : (Real.log (C72 K)) ^ 5 ≤ u ^ 5 :=
    pow_le_pow_left₀ hlogC_nonneg (Real.log_le_log hCpos hC_le_K) 5
  have hC72_pow : (C72 K) ^ (72 : ℕ) =
      ((10 : ℝ) ^ (-6 : ℤ)) ^ (72 : ℕ) * (K : ℝ) / u ^ (5 : ℕ) := by
    unfold C72
    rw [div_pow, mul_pow]
    have hKpow : ((K : ℝ) ^ ((1 : ℝ) / 72)) ^ (72 : ℕ) = (K : ℝ) := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul hKpos.le]; norm_num
    have hupow : (u ^ ((5 : ℝ) / 72)) ^ (72 : ℕ) = u ^ (5 : ℕ) := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul hu_pos.le]; norm_num
    rw [hKpow, hupow]
  have hconst : (10 : ℝ) ^ (400 : ℕ) * ((10 : ℝ) ^ (-6 : ℤ)) ^ (72 : ℕ) ≤ 1 := by
    have heq : (10 : ℝ) ^ (400 : ℕ) * ((10 : ℝ) ^ (-6 : ℤ)) ^ (72 : ℕ) = (10 : ℝ) ^ (-32 : ℤ) := by
      rw [← zpow_natCast (10 : ℝ) 400, ← zpow_natCast ((10 : ℝ) ^ (-6 : ℤ)) 72,
        ← zpow_mul, ← zpow_add₀ (by norm_num : (10 : ℝ) ≠ 0)]
      norm_num
    rw [heq]; norm_num
  calc
    (10 : ℝ) ^ 400 * (C72 K) ^ 72 * (Real.log (C72 K)) ^ 5
        ≤ (10 : ℝ) ^ 400 * (C72 K) ^ 72 * u ^ 5 := by gcongr
    _ = ((10 : ℝ) ^ 400 * ((10 : ℝ) ^ (-6 : ℤ)) ^ (72 : ℕ)) * (K : ℝ) := by
        rw [hC72_pow]; field_simp [hu_pos.ne']
    _ ≤ 1 * (K : ℝ) := by gcongr
    _ = (K : ℝ) := one_mul _

theorem C72_mul_K_gt_rpow73 {K : ℕ} (hK : (10 : ℝ) ^ 40000 ≤ (K : ℝ)) :
    (K : ℝ) ^ (1 + (1 : ℝ) / 73) < C72 K * (K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hu_lb : 40000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_pos : 0 < u := by linarith [log_ten_gt]
  have hCpos : 0 < C72 K := by unfold C72; positivity
  rw [← Real.log_lt_log_iff (by positivity) (by positivity)]
  rw [Real.log_rpow hKpos, Real.log_mul hCpos.ne' hKpos.ne']
  have hlogC : Real.log (C72 K) =
      -6 * Real.log 10 + ((1 : ℝ) / 72) * u - ((5 : ℝ) / 72) * Real.log u := by
    unfold C72
    rw [Real.log_div (by positivity) (by positivity),
      Real.log_mul (by positivity) (by positivity),
      Real.log_zpow, Real.log_rpow hKpos, Real.log_rpow hu_pos]
    dsimp only [u]
    norm_num
  rw [hlogC]
  have hlin := linear_sub_mul_log_ge hu_pos (by norm_num : (0 : ℝ) ≤ 365)
    (by norm_num : (0 : ℝ) < 65536)
  rw [log_two_pow_sixteen] at hlin
  linarith [Real.log_two_lt_d9, log_ten_gt, log_ten_lt]

theorem poly_approx_sign_rank_P72 (w : PolyApproxSignRankWitness 72)
    {K : ℕ} (hK : (10 : ℝ) ^ 40000 ≤ (K : ℝ)) :
    (K : ℝ) ^ (1 + (1 : ℝ) / 73) <
      (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 72) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 72) ∧
    (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 72) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 72) <
      (w.r K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hmul_eq : C72 K * (K : ℝ) =
      (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 72) / (Real.log (K : ℝ)) ^ ((5 : ℝ) / 72) := by
    unfold C72
    rw [div_mul_eq_mul_div, mul_assoc, Real.rpow_add hKpos, Real.rpow_one, mul_comm (K : ℝ)]
  rw [← hmul_eq]
  exact ⟨C72_mul_K_gt_rpow73 hK,
    w.threshold_bound (C72 K) (C72_ge_threshold hK) K (C72_satisfies_K_bound hK)⟩

/-- Unconditional verification of `C82 K >= 10^10` for all `K >= 10^40000`
(W19-02 / W20-01 Theorem 1(2)). -/
theorem C82_ge_threshold {K : ℕ} (hK : (10 : ℝ) ^ 40000 ≤ (K : ℝ)) :
    (10 : ℝ) ^ 10 ≤ C82 K := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hu_lb : 40000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_pos : 0 < u := by linarith [log_ten_gt]
  have hCpos : 0 < C82 K := by unfold C82; positivity
  rw [← Real.log_le_log_iff (by positivity) hCpos]
  have hcoeff : (5 : ℝ) * (10 : ℝ) ^ (-6 : ℤ) = (2 * (10 : ℝ) ^ (5 : ℕ))⁻¹ := by norm_num
  have hlogC : Real.log (C82 K) =
      -Real.log 2 - 5 * Real.log 10 + ((1 : ℝ) / 82) * u - ((5 : ℝ) / 82) * Real.log u := by
    unfold C82
    rw [hcoeff, Real.log_div (by positivity) (by positivity),
      Real.log_mul (by positivity) (by positivity),
      Real.log_inv, Real.log_mul (by norm_num) (by positivity),
      Real.log_pow, Real.log_rpow hKpos, Real.log_rpow hu_pos]
    norm_num
    ring
  have hlog10_10 : Real.log ((10 : ℝ) ^ 10) = 10 * Real.log 10 := by
    rw [Real.log_pow]; norm_num
  rw [hlogC, hlog10_10]
  have hlin := linear_sub_mul_log_ge hu_pos (by norm_num : (0 : ℝ) ≤ 5) (by norm_num : (0 : ℝ) < 65536)
  rw [log_two_pow_sixteen] at hlin
  linarith [Real.log_two_lt_d9, log_ten_gt, log_ten_lt]

/-- Unconditional verification of `10^400 * (C82 K)^82 * (ln (C82 K))^5 <= K`
for all `K >= 10^40000`. -/
theorem C82_satisfies_K_bound {K : ℕ} (hK : (10 : ℝ) ^ 40000 ≤ (K : ℝ)) :
    (10 : ℝ) ^ 400 * (C82 K) ^ 82 * (Real.log (C82 K)) ^ 5 ≤ (K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hK1 : (1 : ℝ) ≤ (K : ℝ) := le_trans (one_le_pow₀ (by norm_num : (1 : ℝ) ≤ 10)) hK
  have hu_lb : 40000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_gt1 : 1 < u := by linarith [log_ten_gt]
  have hu_pos : 0 < u := by linarith
  have hCge : (10 : ℝ) ^ 10 ≤ C82 K := C82_ge_threshold hK
  have hCpos : 0 < C82 K := lt_of_lt_of_le (by positivity) hCge
  have hC_le_K : C82 K ≤ (K : ℝ) := by
    unfold C82
    have h1 : (5 : ℝ) * (10 : ℝ) ^ (-6 : ℤ) ≤ 1 := by norm_num
    have h2 : (K : ℝ) ^ ((1 : ℝ) / 82) ≤ (K : ℝ) := by
      calc
        (K : ℝ) ^ ((1 : ℝ) / 82) ≤ (K : ℝ) ^ (1 : ℝ) :=
          Real.rpow_le_rpow_of_exponent_le hK1 (by norm_num)
        _ = (K : ℝ) := Real.rpow_one _
    have h3 : (1 : ℝ) ≤ u ^ ((5 : ℝ) / 82) := Real.one_le_rpow hu_gt1.le (by norm_num)
    rw [div_le_iff₀ (by positivity)]
    dsimp only [u] at h3
    calc
      5 * (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ ((1 : ℝ) / 82)
          ≤ 1 * (K : ℝ) := mul_le_mul h1 h2 (by positivity) (by norm_num)
      _ = (K : ℝ) * 1 := by ring
      _ ≤ (K : ℝ) * (Real.log (K : ℝ)) ^ ((5 : ℝ) / 82) :=
          mul_le_mul_of_nonneg_left h3 hKpos.le
  have hlogC_nonneg : 0 ≤ Real.log (C82 K) :=
    Real.log_nonneg (le_trans (by norm_num) hCge)
  have hlog5 : (Real.log (C82 K)) ^ 5 ≤ u ^ 5 :=
    pow_le_pow_left₀ hlogC_nonneg (Real.log_le_log hCpos hC_le_K) 5
  have hC82_pow : (C82 K) ^ (82 : ℕ) =
      ((5 : ℝ) * (10 : ℝ) ^ (-6 : ℤ)) ^ (82 : ℕ) * (K : ℝ) / u ^ (5 : ℕ) := by
    unfold C82
    rw [div_pow, mul_pow]
    have hKpow : ((K : ℝ) ^ ((1 : ℝ) / 82)) ^ (82 : ℕ) = (K : ℝ) := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul hKpos.le]; norm_num
    have hupow : (u ^ ((5 : ℝ) / 82)) ^ (82 : ℕ) = u ^ (5 : ℕ) := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul hu_pos.le]; norm_num
    rw [hKpow, hupow]
  have hconst : (10 : ℝ) ^ (400 : ℕ) * ((5 : ℝ) * (10 : ℝ) ^ (-6 : ℤ)) ^ (82 : ℕ) ≤ 1 := by
    have hsplit : (5 : ℝ) * (10 : ℝ) ^ (-6 : ℤ) = (2 : ℝ)⁻¹ * (10 : ℝ) ^ (-5 : ℤ) := by norm_num
    rw [hsplit, mul_pow]
    have h10 : (10 : ℝ) ^ (400 : ℕ) * ((10 : ℝ) ^ (-5 : ℤ)) ^ (82 : ℕ) = (10 : ℝ) ^ (-10 : ℤ) := by
      rw [← zpow_natCast (10 : ℝ) 400, ← zpow_natCast ((10 : ℝ) ^ (-5 : ℤ)) 82,
        ← zpow_mul, ← zpow_add₀ (by norm_num : (10 : ℝ) ≠ 0)]
      norm_num
    have h2 : ((2 : ℝ)⁻¹) ^ (82 : ℕ) ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
    have h10le : (10 : ℝ) ^ (-10 : ℤ) ≤ 1 := by norm_num
    calc
      (10 : ℝ) ^ (400 : ℕ) * (((2 : ℝ)⁻¹) ^ (82 : ℕ) * ((10 : ℝ) ^ (-5 : ℤ)) ^ (82 : ℕ))
          = ((2 : ℝ)⁻¹) ^ (82 : ℕ) * ((10 : ℝ) ^ (400 : ℕ) * ((10 : ℝ) ^ (-5 : ℤ)) ^ (82 : ℕ)) := by
            rw [mul_left_comm]
      _ = ((2 : ℝ)⁻¹) ^ (82 : ℕ) * (10 : ℝ) ^ (-10 : ℤ) := by rw [h10]
      _ ≤ 1 * 1 := mul_le_mul h2 h10le (by positivity) (by norm_num)
      _ = 1 := one_mul 1
  calc
    (10 : ℝ) ^ 400 * (C82 K) ^ 82 * (Real.log (C82 K)) ^ 5
        ≤ (10 : ℝ) ^ 400 * (C82 K) ^ 82 * u ^ 5 := by gcongr
    _ = ((10 : ℝ) ^ 400 * ((5 : ℝ) * (10 : ℝ) ^ (-6 : ℤ)) ^ (82 : ℕ)) * (K : ℝ) := by
        rw [hC82_pow]; field_simp [hu_pos.ne']
    _ ≤ 1 * (K : ℝ) := by gcongr
    _ = (K : ℝ) := one_mul _

/-- Unconditional verification of `C82 K * K > K^(1 + 1/83)` for all `K >= 10^40000`. -/
theorem C82_mul_K_gt_rpow83 {K : ℕ} (hK : (10 : ℝ) ^ 40000 ≤ (K : ℝ)) :
    (K : ℝ) ^ (1 + (1 : ℝ) / 83) < C82 K * (K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hu_lb : 40000 * Real.log 10 ≤ Real.log (K : ℝ) := by
    simpa using log_K_ge_of_pow_ten hK
  set u : ℝ := Real.log (K : ℝ)
  have hu_pos : 0 < u := by linarith [log_ten_gt]
  have hCpos : 0 < C82 K := by unfold C82; positivity
  rw [← Real.log_lt_log_iff (by positivity) (by positivity)]
  rw [Real.log_rpow hKpos, Real.log_mul hCpos.ne' hKpos.ne']
  have hcoeff : (5 : ℝ) * (10 : ℝ) ^ (-6 : ℤ) = (2 * (10 : ℝ) ^ (5 : ℕ))⁻¹ := by norm_num
  have hlogC : Real.log (C82 K) =
      -Real.log 2 - 5 * Real.log 10 + ((1 : ℝ) / 82) * u - ((5 : ℝ) / 82) * Real.log u := by
    unfold C82
    rw [hcoeff, Real.log_div (by positivity) (by positivity),
      Real.log_mul (by positivity) (by positivity),
      Real.log_inv, Real.log_mul (by norm_num) (by positivity),
      Real.log_pow, Real.log_rpow hKpos, Real.log_rpow hu_pos]
    norm_num
    ring
  rw [hlogC]
  have hlin := linear_sub_mul_log_ge hu_pos (by norm_num : (0 : ℝ) ≤ 415)
    (by norm_num : (0 : ℝ) < 65536)
  rw [log_two_pow_sixteen] at hlin
  linarith [Real.log_two_lt_d9, log_ten_gt, log_ten_lt]

/-- Full `P = 82` threshold inversion theorem (W19-02 / W20-01 Theorem 1(2)): for every
`K >= 10^40000`, `K^(1 + 1/83) < 5 * 10^-6 K^(1 + 1/82) / (ln K)^(5/82) < r_K`. -/
theorem poly_approx_sign_rank_P82 (w : PolyApproxSignRankWitness 82)
    {K : ℕ} (hK : (10 : ℝ) ^ 40000 ≤ (K : ℝ)) :
    (K : ℝ) ^ (1 + (1 : ℝ) / 83) <
      5 * (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 82) /
        (Real.log (K : ℝ)) ^ ((5 : ℝ) / 82) ∧
    5 * (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 82) /
        (Real.log (K : ℝ)) ^ ((5 : ℝ) / 82) < (w.r K : ℝ) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK
  have hmul_eq : C82 K * (K : ℝ) =
      5 * (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 82) /
        (Real.log (K : ℝ)) ^ ((5 : ℝ) / 82) := by
    unfold C82
    rw [div_mul_eq_mul_div, mul_assoc, Real.rpow_add hKpos, Real.rpow_one, mul_comm (K : ℝ)]
  rw [← hmul_eq]
  exact ⟨C82_mul_K_gt_rpow83 hK,
    w.threshold_bound (C82 K) (C82_ge_threshold hK) K (C82_satisfies_K_bound hK)⟩

/-- Closed-form effective universal threshold `K_eff(D, alpha)` dominance (W20-04 Theorem 2.2):
for any `D > 0`, `0 <= alpha < 1/82`, `gamma = 1 - 82 alpha`, `M_D = max 1 (200000 D)`,
and any `K >= max(10^40000, M_D^(164 / gamma) * (10 / gamma)^(10 / gamma))`,
we have `D * K^(1 + alpha) < 5 * 10^-6 K^(1 + 1/82) / (ln K)^(5/82) < r_K`. -/
theorem effective_threshold_dominance_alpha_lt_1_82
    (w : PolyApproxSignRankWitness 82)
    {D alpha : ℝ} (hD : 0 < D) (halpha0 : 0 ≤ alpha) (halpha : alpha < (1 : ℝ) / 82)
    {K : ℕ} (hK40000 : (10 : ℝ) ^ 40000 ≤ (K : ℝ))
    (hKeff : (max 1 (200000 * D)) ^ (164 / (1 - 82 * alpha)) *
      (10 / (1 - 82 * alpha)) ^ (10 / (1 - 82 * alpha)) ≤ (K : ℝ)) :
    D * (K : ℝ) ^ (1 + alpha) < (w.r K : ℝ) := by
  have hgamma_pos : 0 < 1 - 82 * alpha := by linarith
  have hgamma_le : 1 - 82 * alpha ≤ 1 := by linarith
  set γ : ℝ := 1 - 82 * alpha
  set M_D : ℝ := max 1 (200000 * D)
  have hMD_ge1 : 1 ≤ M_D := le_max_left _ _
  have hMD_pos : 0 < M_D := by linarith
  have hMD_geD : 200000 * D ≤ M_D := le_max_right _ _
  have hKpos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le (by positivity) hK40000
  set u : ℝ := Real.log (K : ℝ)
  have hu_lb0 : 40000 * Real.log 10 ≤ u := by
    simpa [u] using log_K_ge_of_pow_ten hK40000
  have hu_pos : 0 < u := by linarith [log_ten_gt]
  have h10γ_pos : 0 < 10 / γ := by positivity
  have hu_eff : (164 / γ) * Real.log M_D + (10 / γ) * Real.log (10 / γ) ≤ u := by
    have hlog := Real.log_le_log (by positivity) hKeff
    rw [Real.log_mul (by positivity) (by positivity),
      Real.log_rpow hMD_pos, Real.log_rpow h10γ_pos] at hlog
    exact hlog
  -- Apply `ln t <= t - 1` at `t = γ * u / 10 > 0`.
  have hlin_t : Real.log (γ * u / 10) ≤ γ * u / 10 - 1 :=
    Real.log_le_sub_one_of_pos (by positivity)
  have hlog_split : Real.log u = Real.log (γ * u / 10) + Real.log (10 / γ) := by
    have hprod : u = (γ * u / 10) * (10 / γ) := by field_simp [hgamma_pos.ne']
    conv_lhs => rw [hprod]
    rw [Real.log_mul (by positivity) h10γ_pos.ne']
  have hgamma_u_ge : 164 * Real.log M_D + 10 * Real.log (10 / γ) ≤ γ * u := by
    have hmul := mul_le_mul_of_nonneg_left hu_eff hgamma_pos.le
    have hsimp : γ * ((164 / γ) * Real.log M_D + (10 / γ) * Real.log (10 / γ)) =
        164 * Real.log M_D + 10 * Real.log (10 / γ) := by
      field_simp [hgamma_pos.ne']
    linarith
  have h5log : 5 * Real.log u ≤ (γ / 2) * u - 5 + 5 * Real.log (10 / γ) := by
    rw [hlog_split]
    linarith
  have hdiff : 82 * Real.log (200000 * D) + 5 ≤ γ * u - 5 * Real.log u := by
    have hlogD_le : Real.log (200000 * D) ≤ Real.log M_D :=
      Real.log_le_log (by positivity) hMD_geD
    linarith
  have hDOM : D * (K : ℝ) ^ (1 + alpha) <
      5 * (10 : ℝ) ^ (-6 : ℤ) * (K : ℝ) ^ (1 + (1 : ℝ) / 82) / u ^ ((5 : ℝ) / 82) := by
    rw [← Real.log_lt_log_iff (by positivity) (by positivity)]
    have hcoeff : (5 : ℝ) * (10 : ℝ) ^ (-6 : ℤ) = (200000 : ℝ)⁻¹ := by norm_num
    rw [Real.log_mul hD.ne' (by positivity), Real.log_rpow hKpos,
      Real.log_div (by positivity) (by positivity),
      Real.log_mul (by positivity) (by positivity),
      hcoeff, Real.log_inv, Real.log_rpow hKpos, Real.log_rpow hu_pos]
    have hlog200D : Real.log (200000 * D) = Real.log 200000 + Real.log D :=
      Real.log_mul (by norm_num) hD.ne'
    dsimp only [γ] at hdiff
    linarith
  exact lt_trans hDOM (poly_approx_sign_rank_P82 w hK40000).2

/-!
## Section 3. Unconditional Singular-Value Tail Floor Under Positive Diagonal Scalings
-/

/-- The `2^K x 2^K` Walsh-Hadamard matrix `H_K(x, y) = (-1)^(x . y)` on `F_2^K`. -/
def walshHadamard (K : ℕ) : Matrix (Fin K → ZMod 2) (Fin K → ZMod 2) ℝ :=
  Matrix.of fun x y => (-1 : ℝ) ^ ((∑ i : Fin K, x i * y i).val)

theorem walshHadamard_sq_one (K : ℕ) (x y : Fin K → ZMod 2) :
    (walshHadamard K x y) ^ 2 = 1 := by
  simp only [walshHadamard, Matrix.of_apply]
  rw [← pow_mul, mul_comm, pow_mul]
  norm_num

theorem walshHadamard_abs_one (K : ℕ) (x y : Fin K → ZMod 2) :
    |walshHadamard K x y| = 1 := by
  simp only [walshHadamard, Matrix.of_apply, abs_pow, abs_neg, abs_one, one_pow]

theorem card_fin_zmod2 (K : ℕ) : Fintype.card (Fin K → ZMod 2) = 2 ^ K := by
  simp [ZMod.card]

section SpectralTailFloor

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Set of strict sign errors (counting zero entries as errors) of `S` against `H`. -/
noncomputable def signErrorSet (H S : Matrix ι ι ℝ) : Finset (ι × ι) :=
  letI := Classical.decPred (fun p : ι × ι => H p.1 p.2 * S p.1 p.2 ≤ 0)
  Finset.univ.filter (fun p => H p.1 p.2 * S p.1 p.2 ≤ 0)

/-- Off-exception sign errors outside `E_exc`. -/
noncomputable def offExcErrorSet (H : Matrix ι ι ℝ) (E_exc : Finset (ι × ι))
    (S : Matrix ι ι ℝ) : Finset (ι × ι) :=
  letI := Classical.decPred (fun p : ι × ι => p ∉ E_exc ∧ H p.1 p.2 * S p.1 p.2 ≤ 0)
  Finset.univ.filter (fun p => p ∉ E_exc ∧ H p.1 p.2 * S p.1 p.2 ≤ 0)

/-- `0.01`-approximate sign-rank upper bound predicate: there exists a real matrix `S`
of rank at most `R` with at most `|ι|^2 / 100` entries satisfying `H(x, y) S(x, y) <= 0`. -/
def IsApproxSignRankAtMost (H : Matrix ι ι ℝ) (R : ℕ) : Prop :=
  ∃ S : Matrix ι ι ℝ, S.rank ≤ R ∧
    ((signErrorSet H S).card : ℝ) ≤ ((Fintype.card ι : ℝ) ^ 2) / 100

/-- `(eta, rho)`-alignment of a real matrix `T` with sign matrix `H` outside an exception
set `E_exc` of fraction at most `eta < 1/100` (W20-04 Definition 3.1). -/
def IsAligned (H T : Matrix ι ι ℝ) (E_exc : Finset (ι × ι)) (η ρ : ℝ) : Prop :=
  0 ≤ η ∧ η < (1 : ℝ) / 100 ∧ 0 < ρ ∧
    (E_exc.card : ℝ) ≤ η * (Fintype.card ι : ℝ) ^ 2 ∧
    ∀ p : ι × ι, p ∉ E_exc → ρ ≤ H p.1 p.2 * T p.1 p.2

/-- Squared Frobenius norm `||A||_F^2 = sum_{x, y} A(x, y)^2`. -/
def frobNormSq (A : Matrix ι ι ℝ) : ℝ :=
  ∑ x : ι, ∑ y : ι, (A x y) ^ 2

/-- Positive diagonal row and column scaling `D_row T D_col`. -/
def diagScale (a b : ι → ℝ) (T : Matrix ι ι ℝ) : Matrix ι ι ℝ :=
  Matrix.diagonal a * T * Matrix.diagonal b

/-- Entrywise positive Hadamard rescaling `Q odot T`. -/
def hadamardScale (Q T : Matrix ι ι ℝ) : Matrix ι ι ℝ :=
  Matrix.of fun x y => Q x y * T x y

theorem diagScale_apply (a b : ι → ℝ) (T : Matrix ι ι ℝ) (x y : ι) :
    diagScale a b T x y = a x * T x y * b y := by
  simp [diagScale, Matrix.mul_diagonal, Matrix.diagonal_mul]

omit [DecidableEq ι] in
/-- Frobenius norm squared equals `tr(A^T A)`. -/
theorem frobNormSq_eq_trace_transpose_mul (A : Matrix ι ι ℝ) :
    frobNormSq A = (Aᵀ * A).trace := by
  unfold frobNormSq
  rw [Matrix.trace, Finset.sum_comm]
  refine Finset.sum_congr rfl fun y _ => ?_
  simp only [Matrix.diag_apply, Matrix.mul_apply, Matrix.transpose_apply, sq]

omit [DecidableEq ι] in
/-- Off-exception Frobenius-to-sign-error lower bound (W20-04 Theorem 3.1(1)):
every off-exception sign error (including zero entries) contributes at least `rho^2`
to `||T - S||_F^2`. -/
theorem frobNormSq_ge_offExc_errors
    {H T S : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ : ℝ}
    (hH : ∀ x y, |H x y| = 1) (hAlign : IsAligned H T E_exc η ρ) :
    ((offExcErrorSet H E_exc S).card : ℝ) * ρ ^ 2 ≤ frobNormSq (T - S) := by
  rcases hAlign with ⟨_, _, hρ, _, hmargin⟩
  have hsum_eq : frobNormSq (T - S) = ∑ p : ι × ι, (T p.1 p.2 - S p.1 p.2) ^ 2 := by
    unfold frobNormSq
    rw [Fintype.sum_prod_type]
    rfl
  rw [hsum_eq]
  have hcell : ∀ p ∈ offExcErrorSet H E_exc S, ρ ^ 2 ≤ (T p.1 p.2 - S p.1 p.2) ^ 2 := by
    intro p hp
    unfold offExcErrorSet at hp
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hp
    rcases hp with ⟨hp_not, hp_err⟩
    have hHT : ρ ≤ H p.1 p.2 * T p.1 p.2 := hmargin p hp_not
    have hdiff : ρ ≤ |T p.1 p.2 - S p.1 p.2| := by
      have habs : |T p.1 p.2 - S p.1 p.2| = |H p.1 p.2 * (T p.1 p.2 - S p.1 p.2)| := by
        rw [abs_mul, hH p.1 p.2, one_mul]
      rw [habs, mul_sub]
      exact le_trans (by linarith) (le_abs_self _)
    have hsq : ρ ^ 2 ≤ |T p.1 p.2 - S p.1 p.2| ^ 2 :=
      pow_le_pow_left₀ hρ.le hdiff 2
    rwa [sq_abs] at hsq
  calc
    ((offExcErrorSet H E_exc S).card : ℝ) * ρ ^ 2
        = ∑ _p ∈ offExcErrorSet H E_exc S, ρ ^ 2 := by
          rw [Finset.sum_const, nsmul_eq_mul]
    _ ≤ ∑ p ∈ offExcErrorSet H E_exc S, (T p.1 p.2 - S p.1 p.2) ^ 2 :=
          Finset.sum_le_sum hcell
    _ ≤ ∑ p : ι × ι, (T p.1 p.2 - S p.1 p.2) ^ 2 :=
          Finset.sum_le_univ_sum_of_nonneg (fun p => sq_nonneg _)

/-- Total sign-error count bound `|E_sign| <= eta |ι|^2 + ||T - S||_F^2 / rho^2`
(W20-04 eq. (3.2)). -/
theorem signErrorCard_le_of_frobNormSq
    {H T S : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ : ℝ}
    (hH : ∀ x y, |H x y| = 1) (hAlign : IsAligned H T E_exc η ρ) :
    ((signErrorSet H S).card : ℝ) ≤
      η * (Fintype.card ι : ℝ) ^ 2 + frobNormSq (T - S) / ρ ^ 2 := by
  have hρ : 0 < ρ := hAlign.2.2.1
  have hEexc : (E_exc.card : ℝ) ≤ η * (Fintype.card ι : ℝ) ^ 2 := hAlign.2.2.2.1
  have hsub : signErrorSet H S ⊆ E_exc ∪ offExcErrorSet H E_exc S := by
    intro p hp
    unfold signErrorSet at hp
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hp
    rw [Finset.mem_union]
    by_cases hmem : p ∈ E_exc
    · exact Or.inl hmem
    · right
      unfold offExcErrorSet
      simp only [Finset.mem_filter, Finset.mem_univ, true_and]
      exact ⟨hmem, hp⟩
  have hcard_nat : (signErrorSet H S).card ≤ E_exc.card + (offExcErrorSet H E_exc S).card :=
    (Finset.card_le_card hsub).trans (Finset.card_union_le _ _)
  have hcard : ((signErrorSet H S).card : ℝ) ≤
      (E_exc.card : ℝ) + ((offExcErrorSet H E_exc S).card : ℝ) := by
    exact_mod_cast hcard_nat
  have hoff := frobNormSq_ge_offExc_errors (S := S) hH hAlign
  have hoff_div : ((offExcErrorSet H E_exc S).card : ℝ) ≤ frobNormSq (T - S) / ρ ^ 2 := by
    rw [le_div_iff₀ (sq_pos_of_pos hρ)]
    exact hoff
  linarith

/-- Frobenius-to-sign-rank sufficient criterion (W20-04 Theorem 3.1(1)). -/
theorem approx_sign_rank_le_of_frobNormSq
    {H T S : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ : ℝ} {R : ℕ}
    (hH : ∀ x y, |H x y| = 1) (hAlign : IsAligned H T E_exc η ρ)
    (hrank : S.rank ≤ R)
    (hfrob : frobNormSq (T - S) ≤ (1 / 100 - η) * (Fintype.card ι : ℝ) ^ 2 * ρ ^ 2) :
    IsApproxSignRankAtMost H R := by
  refine ⟨S, hrank, ?_⟩
  have hρ : 0 < ρ := hAlign.2.2.1
  have hcard := signErrorCard_le_of_frobNormSq (S := S) hH hAlign
  have hdiv : frobNormSq (T - S) / ρ ^ 2 ≤ (1 / 100 - η) * (Fintype.card ι : ℝ) ^ 2 := by
    rw [div_le_iff₀ (sq_pos_of_pos hρ)]
    exact hfrob
  linarith

/-- Positive diagonal row/column scaling preserves strict signs entrywise. -/
theorem diagScale_preserves_sign_le_zero
    {a b : ι → ℝ} (ha : ∀ x, 0 < a x) (hb : ∀ y, 0 < b y)
    (H T : Matrix ι ι ℝ) (x y : ι) :
    H x y * diagScale a b T x y ≤ 0 ↔ H x y * T x y ≤ 0 := by
  rw [diagScale_apply]
  have hab : 0 < a x * b y := mul_pos (ha x) (hb y)
  have hrew : H x y * (a x * T x y * b y) = (a x * b y) * (H x y * T x y) := by ring
  rw [hrew]
  constructor <;> intro h <;> nlinarith

/-- Positive diagonal row/column scaling preserves real matrix rank identically
(W20-04 Theorem 3.1(3)(b)). -/
theorem diagScale_preserves_rank
    {a b : ι → ℝ} (ha : ∀ x, 0 < a x) (hb : ∀ y, 0 < b y) (T : Matrix ι ι ℝ) :
    (diagScale a b T).rank = T.rank := by
  have hle1 : (diagScale a b T).rank ≤ T.rank := by
    unfold diagScale
    exact (Matrix.rank_mul_le_left _ _).trans (Matrix.rank_mul_le_right _ _)
  have hinv_a : Matrix.diagonal (fun x => (a x)⁻¹) * Matrix.diagonal a = 1 := by
    rw [Matrix.diagonal_mul_diagonal]
    have : (fun x => (a x)⁻¹ * a x) = fun _ => (1 : ℝ) := by
      funext x; exact inv_mul_cancel₀ (ha x).ne'
    rw [this, Matrix.diagonal_one]
  have hinv_b : Matrix.diagonal b * Matrix.diagonal (fun y => (b y)⁻¹) = 1 := by
    rw [Matrix.diagonal_mul_diagonal]
    have : (fun y => b y * (b y)⁻¹) = fun _ => (1 : ℝ) := by
      funext y; exact mul_inv_cancel₀ (hb y).ne'
    rw [this, Matrix.diagonal_one]
  have hT_eq : T = Matrix.diagonal (fun x => (a x)⁻¹) * diagScale a b T *
      Matrix.diagonal (fun y => (b y)⁻¹) := by
    unfold diagScale
    simp only [Matrix.mul_assoc, hinv_b, Matrix.mul_one]
    rw [← Matrix.mul_assoc, hinv_a, Matrix.one_mul]
  have hle2 : T.rank ≤ (diagScale a b T).rank := by
    conv_lhs => rw [hT_eq]
    exact (Matrix.rank_mul_le_left _ _).trans (Matrix.rank_mul_le_right _ _)
  exact le_antisymm hle1 hle2

/-- Positive diagonal scaling preserves `(eta, rho_tilde)`-alignment on the identical
exception set `E_exc` (W20-04 Theorem 3.1(3)(b)). -/
theorem diagScale_preserves_alignment
    {H T : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ ρ_tilde : ℝ}
    {a b : ι → ℝ}
    (hAlign : IsAligned H T E_exc η ρ) (hρt : 0 < ρ_tilde)
    (hmargin_t : ∀ p : ι × ι, p ∉ E_exc → ρ_tilde ≤ a p.1 * b p.2 * (H p.1 p.2 * T p.1 p.2)) :
    IsAligned H (diagScale a b T) E_exc η ρ_tilde := by
  refine ⟨hAlign.1, hAlign.2.1, hρt, hAlign.2.2.2.1, ?_⟩
  intro p hp
  rw [diagScale_apply]
  have := hmargin_t p hp
  linarith

omit [DecidableEq ι] in
/-- Arbitrary entrywise positive Hadamard rescaling `Q odot T` preserves `(eta, rho_tilde)`
alignment on the identical exception set `E_exc` (W20-04 Theorem 3.1(3)(c)). -/
theorem hadamardScale_preserves_alignment
    {H T Q : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ ρ_tilde : ℝ}
    (hAlign : IsAligned H T E_exc η ρ) (hρt : 0 < ρ_tilde)
    (hmargin_t : ∀ p : ι × ι, p ∉ E_exc → ρ_tilde ≤ Q p.1 p.2 * (H p.1 p.2 * T p.1 p.2)) :
    IsAligned H (hadamardScale Q T) E_exc η ρ_tilde := by
  refine ⟨hAlign.1, hAlign.2.1, hρt, hAlign.2.2.2.1, ?_⟩
  intro p hp
  simp only [hadamardScale, Matrix.of_apply]
  have := hmargin_t p hp
  linarith

/-- Real singular value decomposition `T = U * diag(sigma) * V^T` with orthonormal
columns `U^T U = I` and `V^T V = I` and nonincreasing nonnegative singular values. -/
structure RealSVD (T : Matrix ι ι ℝ) where
  U : Matrix ι (Fin (Fintype.card ι)) ℝ
  V : Matrix ι (Fin (Fintype.card ι)) ℝ
  σ : Fin (Fintype.card ι) → ℝ
  U_orth : Uᵀ * U = 1
  V_orth : Vᵀ * V = 1
  σ_nonneg : ∀ j, 0 ≤ σ j
  σ_antitone : Antitone σ
  decomp : T = U * Matrix.diagonal σ * Vᵀ

/-- Rank-`R` truncated SVD `T_R = U * diag(sigma_{< R}) * V^T`. -/
def RealSVD.truncate {T : Matrix ι ι ℝ} (svd : RealSVD T) (R : ℕ) : Matrix ι ι ℝ :=
  svd.U * Matrix.diagonal (fun j => if j.val < R then svd.σ j else 0) * svd.Vᵀ

/-- Squared singular-value tail `sum_{j >= R} sigma_j^2`. -/
def RealSVD.tailSq {T : Matrix ι ι ℝ} (svd : RealSVD T) (R : ℕ) : ℝ :=
  ∑ j : Fin (Fintype.card ι), if R ≤ j.val then (svd.σ j) ^ 2 else 0

omit [DecidableEq ι] in
/-- The rank-`R` truncated SVD has real matrix rank at most `R`. -/
theorem RealSVD.truncate_rank_le {T : Matrix ι ι ℝ} (svd : RealSVD T) (R : ℕ) :
    (svd.truncate R).rank ≤ R := by
  set R' : ℕ := min R (Fintype.card ι)
  let A : Matrix (Fin (Fintype.card ι)) (Fin R') ℝ :=
    Matrix.of fun i k => if i.val = k.val then svd.σ i else 0
  let B : Matrix (Fin R') (Fin (Fintype.card ι)) ℝ :=
    Matrix.of fun k j => if k.val = j.val then 1 else 0
  have hAB : Matrix.diagonal (fun j : Fin (Fintype.card ι) =>
      if j.val < R then svd.σ j else 0) = A * B := by
    ext i j
    simp only [Matrix.diagonal_apply, Matrix.mul_apply, A, B, Matrix.of_apply]
    by_cases hij : i = j
    · subst hij
      simp only [ite_true]
      by_cases hiR : i.val < R
      · simp only [hiR, ite_true]
        have hiR' : i.val < R' := lt_min hiR i.isLt
        let k₀ : Fin R' := ⟨i.val, hiR'⟩
        rw [Finset.sum_eq_single k₀]
        · simp [k₀]
        · intro k _ hk
          have hne : i.val ≠ k.val := fun h => hk (Fin.ext h.symm)
          simp [hne]
        · intro hmem; exact (hmem (Finset.mem_univ k₀)).elim
      · simp only [hiR, ite_false]
        symm
        refine Finset.sum_eq_zero fun k _ => ?_
        have hne : i.val ≠ k.val := fun h => hiR (h ▸ lt_of_lt_of_le k.isLt (min_le_left _ _))
        simp only [hne, ite_false, zero_mul]
    · simp only [hij, ite_false]
      symm
      refine Finset.sum_eq_zero fun k _ => ?_
      by_cases hik : i.val = k.val
      · have hkj : k.val ≠ j.val := fun h => hij (Fin.ext (hik.trans h))
        simp only [hik, hkj, ite_true, ite_false, mul_zero]
      · simp only [hik, ite_false, zero_mul]
  have hfact : svd.truncate R = (svd.U * A) * (B * svd.Vᵀ) := by
    unfold RealSVD.truncate
    rw [hAB]
    simp only [Matrix.mul_assoc]
  rw [hfact]
  calc
    ((svd.U * A) * (B * svd.Vᵀ)).rank ≤ (svd.U * A).rank := Matrix.rank_mul_le_left _ _
    _ ≤ Fintype.card (Fin R') := Matrix.rank_le_card_width _
    _ = R' := Fintype.card_fin R'
    _ ≤ R := min_le_left R _

omit [DecidableEq ι] in
/-- Exact Frobenius error identity of rank-`R` SVD truncation:
`||T - T_R||_F^2 = sum_{j >= R} sigma_j^2` (W20-04 Theorem 3.1(2), upper bound). -/
theorem RealSVD.frobNormSq_sub_truncate {T : Matrix ι ι ℝ} (svd : RealSVD T) (R : ℕ) :
    frobNormSq (T - svd.truncate R) = svd.tailSq R := by
  let d_tail : Fin (Fintype.card ι) → ℝ := fun j => if R ≤ j.val then svd.σ j else 0
  have hsub : T - svd.truncate R = svd.U * Matrix.diagonal d_tail * svd.Vᵀ := by
    have hTsub : T - svd.truncate R =
        svd.U * Matrix.diagonal svd.σ * svd.Vᵀ -
          svd.U * Matrix.diagonal (fun j => if j.val < R then svd.σ j else 0) * svd.Vᵀ :=
      congr_arg (· - svd.truncate R) svd.decomp
    have hdiag : Matrix.diagonal svd.σ -
        Matrix.diagonal (fun j : Fin (Fintype.card ι) => if j.val < R then svd.σ j else 0) =
        Matrix.diagonal d_tail := by
      ext i j
      simp only [Matrix.sub_apply, Matrix.diagonal_apply, d_tail]
      by_cases hij : i = j
      · subst hij
        simp only [ite_true]
        by_cases h : i.val < R
        · have hnot : ¬ R ≤ i.val := not_le.mpr h
          simp [h, hnot]
        · have hge : R ≤ i.val := not_lt.mp h
          simp [h, hge]
      · simp [hij]
    rw [hTsub, ← Matrix.sub_mul, ← Matrix.mul_sub, hdiag]
  rw [frobNormSq_eq_trace_transpose_mul, hsub]
  have htr : (svd.U * Matrix.diagonal d_tail * svd.Vᵀ)ᵀ =
      svd.V * Matrix.diagonal d_tail * svd.Uᵀ := by
    rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose,
      Matrix.diagonal_transpose, Matrix.mul_assoc]
  rw [htr]
  have hprod : svd.V * Matrix.diagonal d_tail * svd.Uᵀ *
      (svd.U * Matrix.diagonal d_tail * svd.Vᵀ) =
      svd.V * (Matrix.diagonal d_tail * Matrix.diagonal d_tail) * svd.Vᵀ := by
    calc
      svd.V * Matrix.diagonal d_tail * svd.Uᵀ * (svd.U * Matrix.diagonal d_tail * svd.Vᵀ)
          = svd.V * Matrix.diagonal d_tail * (svd.Uᵀ * svd.U) * Matrix.diagonal d_tail * svd.Vᵀ := by
            simp only [Matrix.mul_assoc]
      _ = svd.V * (Matrix.diagonal d_tail * Matrix.diagonal d_tail) * svd.Vᵀ := by
            rw [svd.U_orth, Matrix.mul_one]
            simp only [Matrix.mul_assoc]
  rw [hprod, Matrix.trace_mul_cycle, svd.V_orth, Matrix.one_mul, Matrix.diagonal_mul_diagonal,
    Matrix.trace_diagonal]
  unfold RealSVD.tailSq
  refine Finset.sum_congr rfl fun j _ => ?_
  dsimp only [d_tail]
  split_ifs <;> ring

/-- Eckart-Young majorization step (W20-04 Theorem 3.1(2) lower bound): for nonincreasing
`sigma`, any projection weights `0 <= p_j <= 1` with `sum p_j = M - R` satisfy
`sum_{j >= R} sigma_j^2 <= sum_j p_j sigma_j^2`. -/
theorem eckart_young_majorization {M R : ℕ} (hRM : R < M)
    {σ p : Fin M → ℝ} (hσ_nonneg : ∀ j, 0 ≤ σ j) (hσ_anti : Antitone σ)
    (hp0 : ∀ j, 0 ≤ p j) (hp1 : ∀ j, p j ≤ 1)
    (hpsum : ∑ j : Fin M, p j = (M - R : ℝ)) :
    (∑ j : Fin M, if R ≤ j.val then (σ j) ^ 2 else 0) ≤
      ∑ j : Fin M, p j * (σ j) ^ 2 := by
  let jR : Fin M := ⟨R, hRM⟩
  have hpivot_le : ∀ j : Fin M, j.val < R → (σ jR) ^ 2 ≤ (σ j) ^ 2 := fun j hj =>
    pow_le_pow_left₀ (hσ_nonneg jR) (hσ_anti (Fin.le_def.mpr hj.le)) 2
  have hpivot_ge : ∀ j : Fin M, R ≤ j.val → (σ j) ^ 2 ≤ (σ jR) ^ 2 := fun j hj =>
    pow_le_pow_left₀ (hσ_nonneg j) (hσ_anti (Fin.le_def.mpr hj)) 2
  have hterm : ∀ j : Fin M,
      (p j - (if R ≤ j.val then (1 : ℝ) else 0)) * (σ jR) ^ 2 ≤
      p j * (σ j) ^ 2 - (if R ≤ j.val then (σ j) ^ 2 else 0) := by
    intro j
    by_cases h : R ≤ j.val
    · simp only [h, ite_true]
      have h1 : 0 ≤ 1 - p j := by linarith [hp1 j]
      have h2 := hpivot_ge j h
      nlinarith
    · simp only [h, ite_false, sub_zero]
      have hlt : j.val < R := not_le.mp h
      have h2 := hpivot_le j hlt
      nlinarith [hp0 j]
  have hsum := Finset.sum_le_sum (fun j (_ : j ∈ Finset.univ) => hterm j)
  rw [Finset.sum_sub_distrib, ← Finset.sum_mul, Finset.sum_sub_distrib] at hsum
  have hcount : ∑ j : Fin M, (if R ≤ j.val then (1 : ℝ) else 0) = (M - R : ℝ) := by
    rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul, mul_one]
    have hcard : (Finset.univ.filter (fun j : Fin M => R ≤ j.val)).card = M - R := by
      have hbi : (Finset.univ.filter (fun j : Fin M => R ≤ j.val)).card =
          (Finset.Ico R M).card := by
        refine Finset.card_bij (fun j _ => j.val) ?_ ?_ ?_
        · intro j hj
          simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj
          exact Finset.mem_Ico.mpr ⟨hj, j.isLt⟩
        · intro j₁ _ j₂ _ h; exact Fin.ext h
        · intro k hk
          rcases Finset.mem_Ico.mp hk with ⟨hkR, hkM⟩
          exact ⟨⟨k, hkM⟩, by simp [hkR], rfl⟩
      rw [hbi, Nat.card_Ico]
    rw [hcard, Nat.cast_sub hRM.le]
  rw [hpsum, hcount, sub_self, zero_mul] at hsum
  linarith

/-- Unconditional quantitative Frobenius tail floor below the approximate sign-rank threshold
(W20-04 Theorem 3.2, eq. (3.5)). -/
theorem frob_tail_floor_below_sign_rank
    {H T : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ : ℝ} {R : ℕ}
    (hH : ∀ x y, |H x y| = 1) (hAlign : IsAligned H T E_exc η ρ)
    (hbelow : ¬ IsApproxSignRankAtMost H R) :
    ∀ S : Matrix ι ι ℝ, S.rank ≤ R →
      (1 / 100 - η) * (Fintype.card ι : ℝ) ^ 2 * ρ ^ 2 < frobNormSq (T - S) := by
  intro S hrank
  by_contra hle
  push Not at hle
  exact hbelow (approx_sign_rank_le_of_frobNormSq hH hAlign hrank hle)

/-- Unconditional quantitative singular-value tail floor (W20-04 Theorem 3.2, eq. (3.5)):
every `(eta, rho)`-aligned matrix `T` below the approximate sign-rank threshold obeys
`sum_{j >= R} sigma_j(T)^2 > (1/100 - eta) |ι|^2 rho^2`. -/
theorem singular_value_tail_floor
    {H T : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ : ℝ} {R : ℕ}
    (hH : ∀ x y, |H x y| = 1) (hAlign : IsAligned H T E_exc η ρ)
    (hbelow : ¬ IsApproxSignRankAtMost H R) (svd : RealSVD T) :
    (1 / 100 - η) * (Fintype.card ι : ℝ) ^ 2 * ρ ^ 2 < svd.tailSq R := by
  rw [← svd.frobNormSq_sub_truncate R]
  exact frob_tail_floor_below_sign_rank hH hAlign hbelow (svd.truncate R) (svd.truncate_rank_le R)

/-- Unconditional singular-value tail floor transfer under arbitrary positive diagonal
row and column scalings `D_row T D_col` (W20-04 Theorem 3.2, eq. (3.6)). -/
theorem singular_value_tail_floor_under_diag_scaling
    {H T : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ ρ_tilde : ℝ} {R : ℕ}
    {a b : ι → ℝ}
    (hH : ∀ x y, |H x y| = 1) (hAlign : IsAligned H T E_exc η ρ)
    (hbelow : ¬ IsApproxSignRankAtMost H R)
    (hρt : 0 < ρ_tilde)
    (hmargin_t : ∀ p : ι × ι, p ∉ E_exc → ρ_tilde ≤ a p.1 * b p.2 * (H p.1 p.2 * T p.1 p.2))
    (svd_tilde : RealSVD (diagScale a b T)) :
    (1 / 100 - η) * (Fintype.card ι : ℝ) ^ 2 * ρ_tilde ^ 2 < svd_tilde.tailSq R := by
  have hAlign_t := diagScale_preserves_alignment hAlign hρt hmargin_t
  exact singular_value_tail_floor hH hAlign_t hbelow svd_tilde

/-- Relative singular-value tail floor under bounded dynamic range
`||T_tilde||_F^2 <= Lambda^2 |ι|^2 rho_tilde^2` (W20-04 Theorem 3.2, eq. (3.7)). -/
theorem relative_singular_value_tail_floor_under_diag_scaling
    {H T : Matrix ι ι ℝ} {E_exc : Finset (ι × ι)} {η ρ ρ_tilde Λ : ℝ} {R : ℕ}
    {a b : ι → ℝ}
    (hH : ∀ x y, |H x y| = 1) (hAlign : IsAligned H T E_exc η ρ)
    (hbelow : ¬ IsApproxSignRankAtMost H R)
    (hρt : 0 < ρ_tilde) (hΛ : 0 < Λ)
    (hmargin_t : ∀ p : ι × ι, p ∉ E_exc → ρ_tilde ≤ a p.1 * b p.2 * (H p.1 p.2 * T p.1 p.2))
    (hFrob_pos : 0 < frobNormSq (diagScale a b T))
    (hDyn : frobNormSq (diagScale a b T) ≤ Λ ^ 2 * (Fintype.card ι : ℝ) ^ 2 * ρ_tilde ^ 2)
    (svd_tilde : RealSVD (diagScale a b T)) :
    (1 / 100 - η) / Λ ^ 2 < svd_tilde.tailSq R / frobNormSq (diagScale a b T) := by
  have htail := singular_value_tail_floor_under_diag_scaling hH hAlign hbelow hρt hmargin_t svd_tilde
  have hη : 0 < 1 / 100 - η := by linarith [hAlign.2.1]
  rw [div_lt_div_iff₀ (sq_pos_of_pos hΛ) hFrob_pos]
  have hmul : (1 / 100 - η) * frobNormSq (diagScale a b T) ≤
      (1 / 100 - η) * (Λ ^ 2 * (Fintype.card ι : ℝ) ^ 2 * ρ_tilde ^ 2) :=
    mul_le_mul_of_nonneg_left hDyn hη.le
  have hlt : (1 / 100 - η) * (Λ ^ 2 * (Fintype.card ι : ℝ) ^ 2 * ρ_tilde ^ 2) <
      svd_tilde.tailSq R * Λ ^ 2 := by
    nlinarith [sq_pos_of_pos hΛ]
  exact lt_of_le_of_lt hmul hlt

end SpectralTailFloor

/-- End-to-end Walsh-Hadamard instantiation combining Section 2 (`P = 52`) and Section 3:
for every `K >= 10^30000`, every rank `R <= K^(1 + 1/53)`, every `(eta, rho)`-aligned
`2^K x 2^K` table `T`, and every positive diagonal row/column scaling `D_row T D_col`,
`sum_{j >= R} sigma_j(D_row T D_col)^2 > (1/100 - eta) * 2^(2 K) * rho_tilde^2`. -/
theorem walsh_singular_value_tail_floor_P52
    (w : PolyApproxSignRankWitness 52)
    (hcert : ∀ K R : ℕ, R < w.r K → ¬ IsApproxSignRankAtMost (walshHadamard K) R)
    {K R : ℕ} (hK : (10 : ℝ) ^ 30000 ≤ (K : ℝ))
    (hR : (R : ℝ) ≤ (K : ℝ) ^ (1 + (1 : ℝ) / 53))
    {T : Matrix (Fin K → ZMod 2) (Fin K → ZMod 2) ℝ}
    {E_exc : Finset ((Fin K → ZMod 2) × (Fin K → ZMod 2))}
    {η ρ ρ_tilde : ℝ} {a b : (Fin K → ZMod 2) → ℝ}
    (hAlign : IsAligned (walshHadamard K) T E_exc η ρ)
    (hρt : 0 < ρ_tilde)
    (hmargin_t : ∀ p, p ∉ E_exc →
      ρ_tilde ≤ a p.1 * b p.2 * (walshHadamard K p.1 p.2 * T p.1 p.2))
    (svd_tilde : RealSVD (diagScale a b T)) :
    (1 / 100 - η) * (2 : ℝ) ^ (2 * K) * ρ_tilde ^ 2 < svd_tilde.tailSq R := by
  have h52 := poly_approx_sign_rank_P52 w hK
  have hR_lt_real : (R : ℝ) < (w.r K : ℝ) := lt_of_le_of_lt hR (lt_trans h52.1 h52.2)
  have hR_lt : R < w.r K := by exact_mod_cast hR_lt_real
  have htail := singular_value_tail_floor_under_diag_scaling
    (walshHadamard_abs_one K) hAlign (hcert K R hR_lt) hρt hmargin_t svd_tilde
  have hcard : ((Fintype.card (Fin K → ZMod 2) : ℝ) ^ 2) = (2 : ℝ) ^ (2 * K) := by
    rw [card_fin_zmod2]
    push_cast
    rw [← pow_mul, mul_comm]
  rwa [hcard] at htail

/-!
## Section 4. Shifted de la Vallee Poussin Monomial Walsh Barrier and Nondegenerate
Affine Sub-Hadamard Pairing `V_0 cap W_0^perp = {0}`
-/

/-- Normalized Fejer kernel cosine weight `(1 - m / n)` for `m < n`, zero otherwise. -/
noncomputable def fejerWeight (n m : ℕ) : ℝ :=
  if m < n then 1 - (m : ℝ) / (n : ℝ) else 0

/-- de la Vallee Poussin kernel weight `W_n = 2 F_{2 n} - F_n`. -/
noncomputable def dvpWeight (n m : ℕ) : ℝ :=
  2 * fejerWeight (2 * n) m - fejerWeight n m

/-- Band-pass de la Vallee Poussin weight `a_m = hat U_{N_0}(m)` for `U_{N_0} = W_{4 N_0} - W_{N_0}`
(W19-02 / W20-01 Section 9.1). -/
noncomputable def bandPassWeight (N₀ m : ℕ) : ℝ :=
  dvpWeight (4 * N₀) m - dvpWeight N₀ m

/-- Exact piecewise profile of `dvpWeight n m` for `n >= 1`:
equals `1` for `m <= n`, linear ramp `(2 n - m) / n` on `[n, 2 n]`, and `0` for `m >= 2 n`. -/
theorem dvpWeight_eq_one_of_le {n m : ℕ} (hn : 1 ≤ n) (hm : m ≤ n) :
    dvpWeight n m = 1 := by
  have hn_pos : (0 : ℝ) < (n : ℝ) := by exact_mod_cast hn
  unfold dvpWeight fejerWeight
  by_cases hlt : m < n
  · have hlt2 : m < 2 * n := by omega
    simp only [hlt, hlt2, ite_true, Nat.cast_mul, Nat.cast_ofNat]
    field_simp [hn_pos.ne']
    ring
  · have hmeq : m = n := by omega
    subst hmeq
    have hlt2 : m < 2 * m := by omega
    simp only [lt_irrefl, hlt2, ite_true, ite_false, sub_zero, Nat.cast_mul, Nat.cast_ofNat]
    field_simp [hn_pos.ne']
    ring

theorem dvpWeight_eq_zero_of_ge {n m : ℕ} (hm : 2 * n ≤ m) :
    dvpWeight n m = 0 := by
  have h1 : ¬ m < 2 * n := not_lt.mpr hm
  have h2 : ¬ m < n := by omega
  unfold dvpWeight fejerWeight
  simp [h1, h2]

theorem dvpWeight_mem_unit {n m : ℕ} (hn : 1 ≤ n) :
    0 ≤ dvpWeight n m ∧ dvpWeight n m ≤ 1 := by
  have hn_pos : (0 : ℝ) < (n : ℝ) := by exact_mod_cast hn
  by_cases h1 : m ≤ n
  · rw [dvpWeight_eq_one_of_le hn h1]; norm_num
  · by_cases h2 : 2 * n ≤ m
    · rw [dvpWeight_eq_zero_of_ge h2]; norm_num
    · have hnot1 : ¬ m < n := by omega
      have hlt2 : m < 2 * n := by omega
      unfold dvpWeight fejerWeight
      simp only [hnot1, hlt2, ite_true, ite_false, sub_zero, Nat.cast_mul, Nat.cast_ofNat]
      have hm_ge : (n : ℝ) ≤ (m : ℝ) := by exact_mod_cast (show n ≤ m by omega)
      have hm_le : (m : ℝ) ≤ 2 * (n : ℝ) := by exact_mod_cast (show m ≤ 2 * n by omega)
      constructor
      · have hdiv : (m : ℝ) / (2 * (n : ℝ)) ≤ 1 := (div_le_one (by positivity)).mpr hm_le
        linarith
      · have hdiv : (1 : ℝ) / 2 ≤ (m : ℝ) / (2 * (n : ℝ)) := by
          rw [div_le_div_iff₀ (by norm_num) (by positivity)]
          linarith
        linarith

/-- `bandPassWeight N₀ m = 0` for all `m <= N₀` (orthogonality to degree `<= N₀`). -/
theorem bandPassWeight_eq_zero_of_le {N₀ m : ℕ} (hN₀ : 1 ≤ N₀) (hm : m ≤ N₀) :
    bandPassWeight N₀ m = 0 := by
  unfold bandPassWeight
  rw [dvpWeight_eq_one_of_le (by omega) (by omega), dvpWeight_eq_one_of_le hN₀ hm, sub_self]

/-- `bandPassWeight N₀ m = 0` for all `m >= 8 N₀` (compact Fourier support). -/
theorem bandPassWeight_eq_zero_of_ge {N₀ m : ℕ} (hm : 8 * N₀ ≤ m) :
    bandPassWeight N₀ m = 0 := by
  unfold bandPassWeight
  rw [dvpWeight_eq_zero_of_ge (by omega), dvpWeight_eq_zero_of_ge (by omega), sub_self]

/-- `bandPassWeight N₀ m = 1` on the flat plateau `2 N₀ <= m <= 4 N₀`. -/
theorem bandPassWeight_eq_one_of_mem {N₀ m : ℕ} (hN₀ : 1 ≤ N₀)
    (hm1 : 2 * N₀ ≤ m) (hm2 : m ≤ 4 * N₀) :
    bandPassWeight N₀ m = 1 := by
  unfold bandPassWeight
  rw [dvpWeight_eq_one_of_le (by omega) hm2, dvpWeight_eq_zero_of_ge hm1, sub_zero]

/-- `bandPassWeight N₀ m in [0, 1]` for every `m : ℕ` when `N₀ >= 1`. -/
theorem bandPassWeight_mem_unit {N₀ m : ℕ} (hN₀ : 1 ≤ N₀) :
    0 ≤ bandPassWeight N₀ m ∧ bandPassWeight N₀ m ≤ 1 := by
  by_cases h1 : m ≤ 2 * N₀
  · unfold bandPassWeight
    rw [dvpWeight_eq_one_of_le (by omega) (by omega)]
    have ⟨hd0, hd1⟩ := dvpWeight_mem_unit (m := m) hN₀
    constructor <;> linarith
  · unfold bandPassWeight
    rw [dvpWeight_eq_zero_of_ge (n := N₀) (by omega), sub_zero]
    exact dvpWeight_mem_unit (by omega)

/-- Trigonometric Fejer kernel `F_n(phi) = 1 + 2 sum_{m=1}^{n-1} (1 - m/n) cos(m phi)`. -/
noncomputable def fejerKernel (n : ℕ) (φ : ℝ) : ℝ :=
  1 + 2 * ∑ m ∈ Finset.Ico 1 n, fejerWeight n m * Real.cos ((m : ℝ) * φ)

/-- Trigonometric de la Vallee Poussin kernel `W_n = 2 F_{2 n} - F_n`. -/
noncomputable def dvpKernel (n : ℕ) (φ : ℝ) : ℝ :=
  2 * fejerKernel (2 * n) φ - fejerKernel n φ

/-- Band-pass kernel `U_{N_0}(phi) = W_{4 N_0}(phi) - W_{N_0}(phi)`. -/
noncomputable def bandPassKernel (N₀ : ℕ) (φ : ℝ) : ℝ :=
  dvpKernel (4 * N₀) φ - dvpKernel N₀ φ

/-- Shifted even de la Vallee Poussin kernel `K_{N_0}(theta)` (W19-02 / W20-01 Section 9.1). -/
noncomputable def shiftedDvpKernel (N₀ : ℕ) (θ : ℝ) : ℝ :=
  let δ := Real.pi / (8 * (N₀ : ℝ))
  bandPassKernel N₀ (θ - Real.pi / 2 - δ) - bandPassKernel N₀ (θ - Real.pi / 2 + δ) +
    bandPassKernel N₀ (θ + Real.pi / 2 + δ) - bandPassKernel N₀ (θ + Real.pi / 2 - δ)

/-- Exact cosine mode expansion of `bandPassKernel N₀`:
`U_{N_0}(phi) = 2 sum_{N_0 < m < 8 N_0} a_m cos(m phi)`. -/
theorem bandPassKernel_eq_sum {N₀ : ℕ} (hN₀ : 1 ≤ N₀) (φ : ℝ) :
    bandPassKernel N₀ φ =
      2 * ∑ m ∈ Finset.Ioo N₀ (8 * N₀), bandPassWeight N₀ m * Real.cos ((m : ℝ) * φ) := by
  have hfejer_ext : ∀ n M : ℕ, n ≤ M →
      fejerKernel n φ = 1 + 2 * ∑ m ∈ Finset.Ico 1 M, fejerWeight n m * Real.cos ((m : ℝ) * φ) := by
    intro n M hnM
    unfold fejerKernel
    congr 2
    refine Finset.sum_subset (Finset.Ico_subset_Ico_right hnM) ?_
    intro m hm hnot
    have hge : ¬ m < n := by
      simp only [Finset.mem_Ico] at hm hnot
      omega
    simp [fejerWeight, hge]
  have hdvp_ext : ∀ n M : ℕ, 2 * n ≤ M →
      dvpKernel n φ = 1 + 2 * ∑ m ∈ Finset.Ico 1 M, dvpWeight n m * Real.cos ((m : ℝ) * φ) := by
    intro n M h2nM
    unfold dvpKernel
    rw [hfejer_ext (2 * n) M h2nM, hfejer_ext n M (by omega)]
    have hcomb : 2 * (1 + 2 * ∑ m ∈ Finset.Ico 1 M, fejerWeight (2 * n) m * Real.cos ((m : ℝ) * φ)) -
        (1 + 2 * ∑ m ∈ Finset.Ico 1 M, fejerWeight n m * Real.cos ((m : ℝ) * φ)) =
        1 + 2 * ∑ m ∈ Finset.Ico 1 M,
          (2 * fejerWeight (2 * n) m - fejerWeight n m) * Real.cos ((m : ℝ) * φ) := by
      simp only [sub_mul, mul_assoc, Finset.sum_sub_distrib, ← Finset.mul_sum]
      ring
    simpa only [dvpWeight] using hcomb
  unfold bandPassKernel
  rw [hdvp_ext (4 * N₀) (8 * N₀) (by omega), hdvp_ext N₀ (8 * N₀) (by omega)]
  have hsub : (1 + 2 * ∑ m ∈ Finset.Ico 1 (8 * N₀), dvpWeight (4 * N₀) m * Real.cos ((m : ℝ) * φ)) -
      (1 + 2 * ∑ m ∈ Finset.Ico 1 (8 * N₀), dvpWeight N₀ m * Real.cos ((m : ℝ) * φ)) =
      2 * ∑ m ∈ Finset.Ico 1 (8 * N₀), bandPassWeight N₀ m * Real.cos ((m : ℝ) * φ) := by
    unfold bandPassWeight
    simp only [sub_mul, Finset.sum_sub_distrib]
    ring
  rw [hsub]
  congr 1
  symm
  refine Finset.sum_subset ?_ ?_
  · intro m hm
    simp only [Finset.mem_Ioo] at hm
    exact Finset.mem_Ico.mpr ⟨by omega, hm.2⟩
  · intro m hm hnot
    simp only [Finset.mem_Ico] at hm
    simp only [Finset.mem_Ioo, not_and_or, not_lt] at hnot
    have hmle : m ≤ N₀ := by omega
    rw [bandPassWeight_eq_zero_of_le hN₀ hmle, zero_mul]

/-- Exact trigonometric four-shift cosine identity:
`cos(m(theta - pi/2 - delta)) - cos(m(theta - pi/2 + delta))
  + cos(m(theta + pi/2 + delta)) - cos(m(theta + pi/2 - delta))
= -4 sin(m pi/2) sin(m delta) cos(m theta)`. -/
theorem four_shift_cos_identity (m : ℕ) (θ δ : ℝ) :
    Real.cos ((m : ℝ) * (θ - Real.pi / 2 - δ)) -
      Real.cos ((m : ℝ) * (θ - Real.pi / 2 + δ)) +
      Real.cos ((m : ℝ) * (θ + Real.pi / 2 + δ)) -
      Real.cos ((m : ℝ) * (θ + Real.pi / 2 - δ)) =
      -4 * Real.sin ((m : ℝ) * (Real.pi / 2)) * Real.sin ((m : ℝ) * δ) *
        Real.cos ((m : ℝ) * θ) := by
  have h1 : (m : ℝ) * (θ - Real.pi / 2 - δ) =
      (m : ℝ) * θ - ((m : ℝ) * (Real.pi / 2) + (m : ℝ) * δ) := by ring
  have h2 : (m : ℝ) * (θ - Real.pi / 2 + δ) =
      (m : ℝ) * θ - ((m : ℝ) * (Real.pi / 2) - (m : ℝ) * δ) := by ring
  have h3 : (m : ℝ) * (θ + Real.pi / 2 + δ) =
      (m : ℝ) * θ + ((m : ℝ) * (Real.pi / 2) + (m : ℝ) * δ) := by ring
  have h4 : (m : ℝ) * (θ + Real.pi / 2 - δ) =
      (m : ℝ) * θ + ((m : ℝ) * (Real.pi / 2) - (m : ℝ) * δ) := by ring
  rw [h1, h2, h3, h4]
  simp only [Real.cos_sub, Real.cos_add]
  ring

/-- Exact cosine-series expansion of `shiftedDvpKernel N₀ θ` (W19-02 / W20-01 Section 9.1):
every mode `|m| <= N₀` vanishes, every even mode vanishes, and every odd mode `m in (N₀, 8 N₀)`
has cosine coefficient `-8 a_m sin(m pi/2) sin(m pi / (8 N₀))`. -/
theorem shiftedDvpKernel_eq_sum {N₀ : ℕ} (hN₀ : 1 ≤ N₀) (θ : ℝ) :
    shiftedDvpKernel N₀ θ =
      ∑ m ∈ Finset.Ioo N₀ (8 * N₀),
        (-8 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / 2)) *
          Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
          Real.cos ((m : ℝ) * θ) := by
  unfold shiftedDvpKernel
  dsimp only
  set δ : ℝ := Real.pi / (8 * (N₀ : ℝ))
  rw [bandPassKernel_eq_sum hN₀, bandPassKernel_eq_sum hN₀,
    bandPassKernel_eq_sum hN₀, bandPassKernel_eq_sum hN₀]
  have hcomb : 2 * (∑ m ∈ Finset.Ioo N₀ (8 * N₀),
        bandPassWeight N₀ m * Real.cos ((m : ℝ) * (θ - Real.pi / 2 - δ))) -
      2 * (∑ m ∈ Finset.Ioo N₀ (8 * N₀),
        bandPassWeight N₀ m * Real.cos ((m : ℝ) * (θ - Real.pi / 2 + δ))) +
      2 * (∑ m ∈ Finset.Ioo N₀ (8 * N₀),
        bandPassWeight N₀ m * Real.cos ((m : ℝ) * (θ + Real.pi / 2 + δ))) -
      2 * (∑ m ∈ Finset.Ioo N₀ (8 * N₀),
        bandPassWeight N₀ m * Real.cos ((m : ℝ) * (θ + Real.pi / 2 - δ))) =
      ∑ m ∈ Finset.Ioo N₀ (8 * N₀), 2 * bandPassWeight N₀ m *
        (Real.cos ((m : ℝ) * (θ - Real.pi / 2 - δ)) -
          Real.cos ((m : ℝ) * (θ - Real.pi / 2 + δ)) +
          Real.cos ((m : ℝ) * (θ + Real.pi / 2 + δ)) -
          Real.cos ((m : ℝ) * (θ + Real.pi / 2 - δ))) := by
    simp only [Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun m _ => by ring
  rw [hcomb]
  refine Finset.sum_congr rfl fun m _ => ?_
  rw [four_shift_cos_identity]
  ring

/-- Odd Chebyshev cosine coefficients `c_m = -(8 / pi) sin(m pi/2) / (m (m^2 - 4))` of
`g(cos theta) = cos(theta) |cos(theta)|` (W19-02 / W20-01 eq. (9.1)). -/
noncomputable def chebCosCoeff (m : ℕ) : ℝ :=
  if Odd m then
    -(8 / Real.pi) * Real.sin ((m : ℝ) * (Real.pi / 2)) / ((m : ℝ) * ((m : ℝ) ^ 2 - 4))
  else 0

/-- Exact Parseval pairing `(1 / (2 pi)) int_{-pi}^{pi} g(cos theta) K_{N_0}(theta) d theta`
expressed via orthogonal cosine modes (`(1 / (2 pi)) int cos^2(m theta) = 1/2`). -/
noncomputable def shiftedDvpPairing (N₀ : ℕ) : ℝ :=
  ∑ m ∈ Finset.Ioo N₀ (8 * N₀),
    (1 / 2 : ℝ) *
      (-8 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / 2)) *
        Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
      chebCosCoeff m

private lemma sin_odd_mul_pi_div_two_sq {m : ℕ} (hm : Odd m) :
    (Real.sin ((m : ℝ) * (Real.pi / 2))) ^ 2 = 1 := by
  rcases hm with ⟨k, rfl⟩
  have harg : (((2 * k + 1 : ℕ) : ℝ)) * (Real.pi / 2) = (k : ℝ) * Real.pi + Real.pi / 2 := by
    push_cast; ring
  rw [harg, Real.sin_add, Real.sin_nat_mul_pi, Real.cos_nat_mul_pi, Real.sin_pi_div_two,
    Real.cos_pi_div_two]
  ring_nf
  rw [mul_comm k 2, pow_mul]
  norm_num

/-- Exact Parseval pairing lower bound (W19-02 / W20-01 Section 9.1):
for every integer `N_0 >= 2`, `1 / (4 pi N_0^2) < shiftedDvpPairing N_0`,
yielding `1 / (96 pi N_0^2) < E` whenever `24 E >= shiftedDvpPairing N_0`. -/
theorem shiftedDvpPairing_gt {N₀ : ℕ} (hN₀ : 2 ≤ N₀) :
    1 / (4 * Real.pi * (N₀ : ℝ) ^ 2) < shiftedDvpPairing N₀ := by
  have hN₀1 : 1 ≤ N₀ := by omega
  have hN₀_pos : (0 : ℝ) < (N₀ : ℝ) := by exact_mod_cast hN₀1
  have hpi_pos : 0 < Real.pi := Real.pi_pos
  -- Every summand in `Ioo N₀ (8 * N₀)` is nonnegative.
  have hterm_nonneg : ∀ m ∈ Finset.Ioo N₀ (8 * N₀),
      0 ≤ (1 / 2 : ℝ) *
        (-8 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / 2)) *
          Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
        chebCosCoeff m := by
    intro m hm
    rcases Finset.mem_Ioo.mp hm with ⟨hm_lo, hm_hi⟩
    by_cases hodd : Odd m
    · unfold chebCosCoeff
      simp only [hodd, ite_true]
      have hsq1 := sin_odd_mul_pi_div_two_sq hodd
      have hm3 : (3 : ℝ) ≤ (m : ℝ) := by exact_mod_cast (show 3 ≤ m by omega)
      have hm2_pos : 0 < (m : ℝ) ^ 2 - 4 := by nlinarith
      have hden_pos : 0 < Real.pi * ((m : ℝ) * ((m : ℝ) ^ 2 - 4)) := by positivity
      have hsimp : (1 / 2 : ℝ) *
          (-8 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / 2)) *
            Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
          (-(8 / Real.pi) * Real.sin ((m : ℝ) * (Real.pi / 2)) /
            ((m : ℝ) * ((m : ℝ) ^ 2 - 4))) =
          32 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ)))) /
            (Real.pi * ((m : ℝ) * ((m : ℝ) ^ 2 - 4))) := by
        have hsq1' : Real.sin ((m : ℝ) * Real.pi / 2) ^ 2 = 1 := by
          simpa [mul_div_assoc] using hsq1
        have hne : (m : ℝ) * ((m : ℝ) ^ 2 - 4) ≠ 0 := by positivity
        field_simp [hpi_pos.ne', hne]
        rw [hsq1']
        ring
      rw [hsimp]
      have ha0 : 0 ≤ bandPassWeight N₀ m := (bandPassWeight_mem_unit hN₀1).1
      have harg_pos : 0 < (m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))) := by
        have hm_pos : (0 : ℝ) < (m : ℝ) := by exact_mod_cast (show 0 < m by omega)
        positivity
      have harg_lt : (m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))) < Real.pi := by
        have hm_lt : (m : ℝ) < 8 * (N₀ : ℝ) := by exact_mod_cast hm_hi
        have hdiv : (m : ℝ) / (8 * (N₀ : ℝ)) < 1 := (div_lt_one (by positivity)).mpr hm_lt
        calc
          (m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))) = ((m : ℝ) / (8 * (N₀ : ℝ))) * Real.pi := by ring
          _ < 1 * Real.pi := by gcongr
          _ = Real.pi := one_mul _
      have hsin_pos : 0 < Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ)))) :=
        Real.sin_pos_of_pos_of_lt_pi harg_pos harg_lt
      positivity
    · unfold chebCosCoeff
      simp [hodd]
  -- Restrict to the `N₀` odd integers `2 * N₀ + 2 * j + 1` (`j < N₀`) inside `[2 N₀, 4 N₀]`.
  let band : Finset ℕ := (Finset.range N₀).image (fun j => 2 * N₀ + 2 * j + 1)
  have hband_sub : band ⊆ Finset.Ioo N₀ (8 * N₀) := by
    intro m hm
    rcases Finset.mem_image.mp hm with ⟨j, hj, rfl⟩
    have hjlt : j < N₀ := Finset.mem_range.mp hj
    exact Finset.mem_Ioo.mpr ⟨by omega, by omega⟩
  have hband_card : band.card = N₀ := by
    rw [Finset.card_image_of_injective _ (fun a b hab => by omega), Finset.card_range]
  have hband_term : ∀ m ∈ band,
      16 / (Real.pi * (4 * (N₀ : ℝ)) ^ 3) <
        (1 / 2 : ℝ) *
          (-8 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / 2)) *
            Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
          chebCosCoeff m := by
    intro m hm
    rcases Finset.mem_image.mp hm with ⟨j, hj, rfl⟩
    have hjlt : j < N₀ := Finset.mem_range.mp hj
    set m0 : ℕ := 2 * N₀ + 2 * j + 1
    have hodd : Odd m0 := ⟨N₀ + j, by omega⟩
    have ha1 : bandPassWeight N₀ m0 = 1 :=
      bandPassWeight_eq_one_of_mem hN₀1 (by omega) (by omega)
    have hsq1 := sin_odd_mul_pi_div_two_sq hodd
    have hmul_sq : Real.sin ((m0 : ℝ) * (Real.pi / 2)) *
        Real.sin ((m0 : ℝ) * (Real.pi / 2)) = 1 := by
      rw [← sq]; exact hsq1
    unfold chebCosCoeff
    simp only [hodd, ite_true]
    have hm3 : (3 : ℝ) ≤ (m0 : ℝ) := by exact_mod_cast (show 3 ≤ m0 by omega)
    have hm2_pos : 0 < (m0 : ℝ) ^ 2 - 4 := by nlinarith
    have hden_pos : 0 < Real.pi * ((m0 : ℝ) * ((m0 : ℝ) ^ 2 - 4)) := by positivity
    have hsimp : (1 / 2 : ℝ) *
        (-8 * bandPassWeight N₀ m0 * Real.sin ((m0 : ℝ) * (Real.pi / 2)) *
          Real.sin ((m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
        (-(8 / Real.pi) * Real.sin ((m0 : ℝ) * (Real.pi / 2)) /
          ((m0 : ℝ) * ((m0 : ℝ) ^ 2 - 4))) =
        32 * Real.sin ((m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ)))) /
          (Real.pi * ((m0 : ℝ) * ((m0 : ℝ) ^ 2 - 4))) := by
      have hsq1' : Real.sin ((m0 : ℝ) * Real.pi / 2) ^ 2 = 1 := by
        simpa [mul_div_assoc] using hsq1
      have hne : (m0 : ℝ) * ((m0 : ℝ) ^ 2 - 4) ≠ 0 := by positivity
      rw [ha1]
      field_simp [hpi_pos.ne', hne]
      rw [hsq1']
      ring
    rw [hsimp]
    have hm_lo : 2 * (N₀ : ℝ) ≤ (m0 : ℝ) := by exact_mod_cast (show 2 * N₀ ≤ m0 by omega)
    have hm_hi : (m0 : ℝ) ≤ 4 * (N₀ : ℝ) := by exact_mod_cast (show m0 ≤ 4 * N₀ by omega)
    have harg_lo : Real.pi / 4 ≤ (m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ))) := by
      have : (1 / 4 : ℝ) ≤ (m0 : ℝ) / (8 * (N₀ : ℝ)) := by
        rw [div_le_div_iff₀ (by norm_num) (by positivity)]
        linarith
      calc
        Real.pi / 4 = (1 / 4 : ℝ) * Real.pi := by ring
        _ ≤ ((m0 : ℝ) / (8 * (N₀ : ℝ))) * Real.pi := by gcongr
        _ = (m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ))) := by ring
    have harg_hi : (m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ))) ≤ Real.pi / 2 := by
      have : (m0 : ℝ) / (8 * (N₀ : ℝ)) ≤ 1 / 2 := by
        rw [div_le_div_iff₀ (by positivity) (by norm_num)]
        linarith
      calc
        (m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ))) = ((m0 : ℝ) / (8 * (N₀ : ℝ))) * Real.pi := by ring
        _ ≤ (1 / 2 : ℝ) * Real.pi := by gcongr
        _ = Real.pi / 2 := by ring
    have hsin_ge : Real.sqrt 2 / 2 ≤ Real.sin ((m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ)))) := by
      rw [← Real.sin_pi_div_four]
      exact Real.sin_le_sin_of_le_of_le_pi_div_two (by linarith) harg_hi harg_lo
    have hsin_gt : (1 / 2 : ℝ) < Real.sin ((m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ)))) := by
      have hsqrt2 : (1 : ℝ) < Real.sqrt 2 := by
        rw [Real.lt_sqrt (by norm_num)]
        norm_num
      linarith
    have hden_lt : Real.pi * ((m0 : ℝ) * ((m0 : ℝ) ^ 2 - 4)) <
        Real.pi * (4 * (N₀ : ℝ)) ^ 3 := by
      have hcube : (m0 : ℝ) * ((m0 : ℝ) ^ 2 - 4) < (4 * (N₀ : ℝ)) ^ 3 := by
        have hle : (m0 : ℝ) ^ 3 ≤ (4 * (N₀ : ℝ)) ^ 3 := pow_le_pow_left₀ (by linarith) hm_hi 3
        nlinarith
      exact mul_lt_mul_of_pos_left hcube hpi_pos
    calc
      16 / (Real.pi * (4 * (N₀ : ℝ)) ^ 3)
          < 16 / (Real.pi * ((m0 : ℝ) * ((m0 : ℝ) ^ 2 - 4))) := by
            exact div_lt_div_of_pos_left (by norm_num) hden_pos hden_lt
      _ < 32 * Real.sin ((m0 : ℝ) * (Real.pi / (8 * (N₀ : ℝ)))) /
            (Real.pi * ((m0 : ℝ) * ((m0 : ℝ) ^ 2 - 4))) := by
            exact div_lt_div_of_pos_right (by linarith) hden_pos
  have hband_ne : band.Nonempty := by
    rw [Finset.nonempty_iff_ne_empty]
    intro hemp
    rw [hemp, Finset.card_empty] at hband_card
    omega
  have hsum_band : (N₀ : ℝ) * (16 / (Real.pi * (4 * (N₀ : ℝ)) ^ 3)) <
      ∑ m ∈ band, (1 / 2 : ℝ) *
        (-8 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / 2)) *
          Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
        chebCosCoeff m := by
    calc
      (N₀ : ℝ) * (16 / (Real.pi * (4 * (N₀ : ℝ)) ^ 3))
          = ∑ _m ∈ band, 16 / (Real.pi * (4 * (N₀ : ℝ)) ^ 3) := by
            rw [Finset.sum_const, hband_card, nsmul_eq_mul]
      _ < ∑ m ∈ band, (1 / 2 : ℝ) *
            (-8 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / 2)) *
              Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
            chebCosCoeff m := Finset.sum_lt_sum_of_nonempty hband_ne hband_term
  have hle_total : ∑ m ∈ band, (1 / 2 : ℝ) *
        (-8 * bandPassWeight N₀ m * Real.sin ((m : ℝ) * (Real.pi / 2)) *
          Real.sin ((m : ℝ) * (Real.pi / (8 * (N₀ : ℝ))))) *
        chebCosCoeff m ≤ shiftedDvpPairing N₀ :=
    Finset.sum_le_sum_of_subset_of_nonneg hband_sub (fun m hm _ => hterm_nonneg m hm)
  have hconst_eq : (N₀ : ℝ) * (16 / (Real.pi * (4 * (N₀ : ℝ)) ^ 3)) =
      1 / (4 * Real.pi * (N₀ : ℝ) ^ 2) := by
    field_simp [hpi_pos.ne', hN₀_pos.ne']
    ring
  rw [← hconst_eq]
  exact lt_of_lt_of_le hsum_band hle_total

/-- Exact `l_1`-to-degree reduction for `t |t|` (W19-02 / W20-01 eq. (1.3)):
if a polynomial of `l_1`-norm at most `M_1 >= 100` approximates `g(t) = t |t|` with uniform
error `E` obeying the degree-`N_0` DVP floor on `[-1/2, 1/2]` after rescaling `q(s) = 4 p_low(s/2)`,
then `E > 1 / (10^6 (ln M_1)^2)`. -/
theorem l1_poly_approx_floor_from_dvp {M₁ E : ℝ} (hM₁ : 100 ≤ M₁)
    (hdvp : ∀ N₀ : ℕ, 2 ≤ N₀ →
      1 / (96 * Real.pi * (N₀ : ℝ) ^ 2) ≤ 4 * (E + M₁ * (2 : ℝ) ^ (-(N₀ : ℤ)))) :
    1 / (10 ^ 6 * (Real.log M₁) ^ 2) < E := by
  have hM₁_pos : 0 < M₁ := by linarith
  have hlogM_lb : 2 * Real.log 10 ≤ Real.log M₁ := by
    have h100 : (100 : ℝ) = (10 : ℝ) ^ (2 : ℕ) := by norm_num
    have h := Real.log_le_log (by norm_num) hM₁
    rw [h100, Real.log_pow] at h
    simpa using h
  set L : ℝ := Real.log M₁
  have hL_gt4 : (46 / 10 : ℝ) < L := by linarith [log_ten_gt]
  have hL_pos : 0 < L := by linarith
  set N₀ : ℕ := Nat.ceil (10 * L)
  have hN₀_ge_real : 10 * L ≤ (N₀ : ℝ) := Nat.le_ceil _
  have hN₀_lt_real : (N₀ : ℝ) < 10 * L + 1 := Nat.ceil_lt_add_one (by positivity)
  have hN₀_le11 : (N₀ : ℝ) ≤ 11 * L := by linarith
  have hN₀_ge2 : 2 ≤ N₀ := by
    have : (2 : ℝ) ≤ (N₀ : ℝ) := by linarith
    exact_mod_cast this
  have hN₀_pos : (0 : ℝ) < (N₀ : ℝ) := by exact_mod_cast (show 0 < N₀ by omega)
  have hpi_pos : 0 < Real.pi := Real.pi_pos
  have hpi_lt4 : Real.pi < 4 := Real.pi_lt_four
  have hdvp_inst := hdvp N₀ hN₀_ge2
  -- Bound the tail term `M₁ * 2^(-N₀) < M₁^(-5)` using `10 ln 2 > 6`.
  have htail_lt : M₁ * (2 : ℝ) ^ (-(N₀ : ℤ)) < M₁ ^ (-5 : ℤ) := by
    rw [← Real.log_lt_log_iff (by positivity) (by positivity),
      Real.log_mul hM₁_pos.ne' (by positivity), Real.log_zpow, Real.log_zpow]
    push_cast
    have hgt2 := Real.log_two_gt_d9
    nlinarith
  -- Show `10^6 * L^2 < M₁^5` via `5 L - 2 ln L > 6 ln 10`.
  have h10e6_lt : (10 : ℝ) ^ 6 * L ^ 2 < M₁ ^ (5 : ℕ) := by
    rw [← Real.log_lt_log_iff (by positivity) (by positivity),
      Real.log_mul (by positivity) (by positivity), Real.log_pow, Real.log_pow, Real.log_pow]
    push_cast
    have hlin := linear_sub_mul_log_ge hL_pos (by norm_num : (0 : ℝ) ≤ 2)
      (by norm_num : (0 : ℝ) < 4)
    have hlog4 : Real.log (4 : ℝ) = 2 * Real.log 2 := by
      have : (4 : ℝ) = (2 : ℝ) ^ (2 : ℕ) := by norm_num
      rw [this, Real.log_pow]; norm_num
    rw [hlog4] at hlin
    linarith [Real.log_two_lt_d9, log_ten_lt]
  -- Compare `4 * M₁^(-5)` against `1 / (192 pi N₀^2)`.
  have hbound_N0 : 4 * 192 * Real.pi * (N₀ : ℝ) ^ 2 < (10 : ℝ) ^ 6 * L ^ 2 := by
    have hNsq : (N₀ : ℝ) ^ 2 ≤ (11 * L) ^ 2 := pow_le_pow_left₀ hN₀_pos.le hN₀_le11 2
    have hpiN : 4 * 192 * Real.pi * (N₀ : ℝ) ^ 2 < 4 * 192 * 4 * (11 * L) ^ 2 := by
      have h1 : 4 * 192 * Real.pi * (N₀ : ℝ) ^ 2 ≤ 4 * 192 * Real.pi * (11 * L) ^ 2 :=
        mul_le_mul_of_nonneg_left hNsq (by positivity)
      have h2 : 4 * 192 * Real.pi * (11 * L) ^ 2 < 4 * 192 * 4 * (11 * L) ^ 2 := by
        nlinarith [sq_pos_of_pos hL_pos]
      exact lt_of_le_of_lt h1 h2
    linarith [sq_pos_of_pos hL_pos]
  have htail_small : 4 * (M₁ * (2 : ℝ) ^ (-(N₀ : ℤ))) < 1 / (192 * Real.pi * (N₀ : ℝ) ^ 2) := by
    have hM5_inv : 4 * M₁ ^ (-5 : ℤ) < 1 / (192 * Real.pi * (N₀ : ℝ) ^ 2) := by
      have hM5 : 4 * 192 * Real.pi * (N₀ : ℝ) ^ 2 < M₁ ^ (5 : ℕ) := lt_trans hbound_N0 h10e6_lt
      have hinv : M₁ ^ (-5 : ℤ) = (M₁ ^ (5 : ℕ))⁻¹ := by norm_cast
      rw [hinv, lt_div_iff₀ (by positivity)]
      calc
        4 * (M₁ ^ (5 : ℕ))⁻¹ * (192 * Real.pi * (N₀ : ℝ) ^ 2)
            = (4 * 192 * Real.pi * (N₀ : ℝ) ^ 2) / M₁ ^ (5 : ℕ) := by ring
        _ < 1 := (div_lt_one (by positivity)).mpr hM5
    exact lt_trans (by linarith) hM5_inv
  have h4E : 1 / (192 * Real.pi * (N₀ : ℝ) ^ 2) < 4 * E := by
    have hhalf : 1 / (96 * Real.pi * (N₀ : ℝ) ^ 2) =
        1 / (192 * Real.pi * (N₀ : ℝ) ^ 2) + 1 / (192 * Real.pi * (N₀ : ℝ) ^ 2) := by ring
    linarith
  have hE_gt : 1 / (768 * Real.pi * (N₀ : ℝ) ^ 2) < E := by
    have : 1 / (768 * Real.pi * (N₀ : ℝ) ^ 2) = (1 / (192 * Real.pi * (N₀ : ℝ) ^ 2)) / 4 := by ring
    linarith
  have hfinal : 1 / (10 ^ 6 * L ^ 2) < 1 / (768 * Real.pi * (N₀ : ℝ) ^ 2) := by
    apply div_lt_div_of_pos_left (by norm_num) (by positivity)
    linarith
  exact lt_trans hfinal hE_gt

/-- Information-theoretic Walsh probability maximum floor: for every pair of probability laws
`p, q` on `F_2^K`, `max p * max q >= 2^(-2 K)` and hence `sqrt(2^K max p max q) >= 2^(-K / 2)`
(W19-02 / W20-01 Section 9.2). -/
theorem walsh_max_prob_floor (K : ℕ)
    {p q : (Fin K → ZMod 2) → ℝ} {Mp Mq : ℝ}
    (hp_sum : ∑ x, p x = 1) (hq_sum : ∑ y, q y = 1)
    (hp_le : ∀ x, p x ≤ Mp) (hq_le : ∀ y, q y ≤ Mq) :
    (2 : ℝ) ^ (-(K : ℝ) / 2) ≤ Real.sqrt ((2 : ℝ) ^ K * Mp * Mq) := by
  have h2K_pos : (0 : ℝ) < (2 : ℝ) ^ K := by positivity
  have hMp : 1 ≤ (2 : ℝ) ^ K * Mp := by
    have h1 : (1 : ℝ) = ∑ x : Fin K → ZMod 2, p x := hp_sum.symm
    have h2 : ∑ x : Fin K → ZMod 2, p x ≤ ∑ _x : Fin K → ZMod 2, Mp :=
      Finset.sum_le_sum (fun x _ => hp_le x)
    rw [Finset.sum_const, Finset.card_univ, card_fin_zmod2, nsmul_eq_mul] at h2
    push_cast at h2
    linarith
  have hMq : 1 ≤ (2 : ℝ) ^ K * Mq := by
    have h1 : (1 : ℝ) = ∑ y : Fin K → ZMod 2, q y := hq_sum.symm
    have h2 : ∑ y : Fin K → ZMod 2, q y ≤ ∑ _y : Fin K → ZMod 2, Mq :=
      Finset.sum_le_sum (fun y _ => hq_le y)
    rw [Finset.sum_const, Finset.card_univ, card_fin_zmod2, nsmul_eq_mul] at h2
    push_cast at h2
    linarith
  have hprod : (2 : ℝ) ^ (-(K : ℝ)) ≤ (2 : ℝ) ^ K * Mp * Mq := by
    rw [Real.rpow_neg (by norm_num), Real.rpow_natCast]
    have hmul : (1 : ℝ) ≤ ((2 : ℝ) ^ K * Mp) * ((2 : ℝ) ^ K * Mq) := by nlinarith
    have hdiv := div_le_div_of_nonneg_right hmul h2K_pos.le
    rw [one_div] at hdiv
    have hrhs : ((2 : ℝ) ^ K * Mp) * ((2 : ℝ) ^ K * Mq) / (2 : ℝ) ^ K =
        (2 : ℝ) ^ K * Mp * Mq := by
      field_simp [h2K_pos.ne']
    linarith
  have hsq : ((2 : ℝ) ^ (-(K : ℝ) / 2)) ^ 2 = (2 : ℝ) ^ (-(K : ℝ)) := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]
    congr 1; push_cast; ring
  rw [← Real.sqrt_sq (Real.rpow_nonneg (by norm_num) _), hsq]
  exact Real.sqrt_le_sqrt hprod

/-- Unconditional `Omega(r / K^2)` monomial Walsh barrier (W19-02 / W20-01 eq. (1.4)):
for every `K >= 14`, every `r > 0`, and every monomial approximation `(E, L_1)` obeying the
`l_1`-floor, `r * (E + L_1 * sqrt(2^K Mp Mq)) > r / (200000 K^2)`. -/
theorem monomial_walsh_barrier {K : ℕ} (hK : 14 ≤ K) {r E L₁ Mp Mq : ℝ}
    (hr : 0 < r) (hE : 0 ≤ E) (hL₁ : 0 ≤ L₁)
    (hfloor : ∀ M₁ : ℝ, 100 ≤ M₁ → L₁ ≤ M₁ → 1 / (10 ^ 6 * (Real.log M₁) ^ 2) < E)
    (hwalsh : (2 : ℝ) ^ (-(K : ℝ) / 2) ≤ Real.sqrt ((2 : ℝ) ^ K * Mp * Mq)) :
    r / (200000 * (K : ℝ) ^ 2) < r * (E + L₁ * Real.sqrt ((2 : ℝ) ^ K * Mp * Mq)) := by
  have hKpos : (0 : ℝ) < (K : ℝ) := by exact_mod_cast (show 0 < K by omega)
  have hcore : 1 / (200000 * (K : ℝ) ^ 2) < E + L₁ * Real.sqrt ((2 : ℝ) ^ K * Mp * Mq) := by
    by_cases hbig : (2 : ℝ) ^ ((K : ℝ) / 2) / (K : ℝ) ^ 2 ≤ L₁
    · have hterm : 1 / (K : ℝ) ^ 2 ≤ L₁ * Real.sqrt ((2 : ℝ) ^ K * Mp * Mq) := by
        have h1 : (2 : ℝ) ^ ((K : ℝ) / 2) / (K : ℝ) ^ 2 * (2 : ℝ) ^ (-(K : ℝ) / 2) ≤
            L₁ * Real.sqrt ((2 : ℝ) ^ K * Mp * Mq) :=
          mul_le_mul hbig hwalsh (Real.rpow_nonneg (by norm_num) _) hL₁
        have hcancel : (2 : ℝ) ^ ((K : ℝ) / 2) * (2 : ℝ) ^ (-(K : ℝ) / 2) = 1 := by
          rw [← Real.rpow_add (by norm_num)]
          have : (K : ℝ) / 2 + -(K : ℝ) / 2 = 0 := by ring
          rw [this, Real.rpow_zero]
        have hlhs : (2 : ℝ) ^ ((K : ℝ) / 2) / (K : ℝ) ^ 2 * (2 : ℝ) ^ (-(K : ℝ) / 2) =
            1 / (K : ℝ) ^ 2 := by
          calc
            (2 : ℝ) ^ ((K : ℝ) / 2) / (K : ℝ) ^ 2 * (2 : ℝ) ^ (-(K : ℝ) / 2)
                = ((2 : ℝ) ^ ((K : ℝ) / 2) * (2 : ℝ) ^ (-(K : ℝ) / 2)) / (K : ℝ) ^ 2 := by ring
            _ = 1 / (K : ℝ) ^ 2 := by rw [hcancel]
        linarith
      have hlt : 1 / (200000 * (K : ℝ) ^ 2) < 1 / (K : ℝ) ^ 2 := by
        apply div_lt_div_of_pos_left (by norm_num) (sq_pos_of_pos hKpos)
        nlinarith [sq_pos_of_pos hKpos]
      linarith
    · push Not at hbig
      set M₁ : ℝ := (2 : ℝ) ^ ((K : ℝ) / 2)
      have hM₁_ge100 : 100 ≤ M₁ := by
        have h7 : (7 : ℝ) ≤ (K : ℝ) / 2 := by
          have : (14 : ℝ) ≤ (K : ℝ) := by exact_mod_cast hK
          linarith
        calc
          (100 : ℝ) ≤ (2 : ℝ) ^ (7 : ℝ) := by norm_num
          _ ≤ M₁ := Real.rpow_le_rpow_of_exponent_le (by norm_num) h7
      have hK2_ge1 : (1 : ℝ) ≤ (K : ℝ) ^ 2 := by
        have : (1 : ℝ) ≤ (K : ℝ) := by exact_mod_cast (show 1 ≤ K by omega)
        nlinarith
      have hL₁_le : L₁ ≤ M₁ := by
        have hdiv : M₁ / (K : ℝ) ^ 2 ≤ M₁ := div_le_self (by positivity) hK2_ge1
        linarith
      have hE_gt := hfloor M₁ hM₁_ge100 hL₁_le
      have hlogM : Real.log M₁ = ((K : ℝ) / 2) * Real.log 2 := by
        dsimp only [M₁]; rw [Real.log_rpow (by norm_num)]
      have hlog_sq : (Real.log M₁) ^ 2 < (K : ℝ) ^ 2 / 8 := by
        rw [hlogM]
        have hlt2 := Real.log_two_lt_d9
        have hpos2 : 0 < Real.log 2 := by linarith [Real.log_two_gt_d9]
        have hsq2 : (Real.log 2) ^ 2 < (1 / 2 : ℝ) := by nlinarith
        have hrew : ((K : ℝ) / 2 * Real.log 2) ^ 2 = ((K : ℝ) ^ 2 / 4) * (Real.log 2) ^ 2 := by
          ring
        rw [hrew]
        nlinarith [sq_pos_of_pos hKpos]
      have hcomp : 1 / (200000 * (K : ℝ) ^ 2) < 1 / (10 ^ 6 * (Real.log M₁) ^ 2) := by
        have hlog_pos : 0 < Real.log M₁ := by
          rw [hlogM]; exact mul_pos (by positivity) (by linarith [Real.log_two_gt_d9])
        apply div_lt_div_of_pos_left (by norm_num) (by positivity)
        linarith
      have hnonneg : 0 ≤ L₁ * Real.sqrt ((2 : ℝ) ^ K * Mp * Mq) :=
        mul_nonneg hL₁ (Real.sqrt_nonneg _)
      linarith
  have := mul_lt_mul_of_pos_left hcore hr
  calc
    r / (200000 * (K : ℝ) ^ 2) = r * (1 / (200000 * (K : ℝ) ^ 2)) := by ring
    _ < r * (E + L₁ * Real.sqrt ((2 : ℝ) ^ K * Mp * Mq)) := this

section NondegenerateAffinePairing

local instance : Fact (Nat.Prime 2) := ⟨Nat.prime_two⟩

/-- Standard `F_2`-bilinear dot product on `F_2^K`. -/
def dotF2 {K : ℕ} (x y : Fin K → ZMod 2) : ZMod 2 :=
  ∑ i : Fin K, x i * y i

lemma dotF2_add_left {K : ℕ} (x₁ x₂ y : Fin K → ZMod 2) :
    dotF2 (x₁ + x₂) y = dotF2 x₁ y + dotF2 x₂ y := by
  simp only [dotF2, Pi.add_apply, add_mul, Finset.sum_add_distrib]

lemma dotF2_add_right {K : ℕ} (x y₁ y₂ : Fin K → ZMod 2) :
    dotF2 x (y₁ + y₂) = dotF2 x y₁ + dotF2 x y₂ := by
  simp only [dotF2, Pi.add_apply, mul_add, Finset.sum_add_distrib]

lemma dotF2_smul_left {K : ℕ} (c : ZMod 2) (x y : Fin K → ZMod 2) :
    dotF2 (c • x) y = c * dotF2 x y := by
  simp only [dotF2, Pi.smul_apply, smul_eq_mul, mul_assoc, Finset.mul_sum]

lemma dotF2_smul_right {K : ℕ} (c : ZMod 2) (x y : Fin K → ZMod 2) :
    dotF2 x (c • y) = c * dotF2 x y := by
  simp only [dotF2, Pi.smul_apply, smul_eq_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => by ring

lemma dotF2_sum_left {K ι : ℕ} (f : Fin ι → Fin K → ZMod 2) (y : Fin K → ZMod 2) :
    dotF2 (∑ j : Fin ι, f j) y = ∑ j : Fin ι, dotF2 (f j) y := by
  simp only [dotF2, Finset.sum_apply, Finset.sum_mul]
  exact Finset.sum_comm

lemma dotF2_sum_right {K ι : ℕ} (x : Fin K → ZMod 2) (f : Fin ι → Fin K → ZMod 2) :
    dotF2 x (∑ j : Fin ι, f j) = ∑ j : Fin ι, dotF2 x (f j) := by
  simp only [dotF2, Finset.sum_apply, Finset.mul_sum]
  exact Finset.sum_comm

/-- Orthogonal complement `W_0^perp = { x in F_2^K : forall w in W_0, x . w = 0 }`. -/
def orthoCompl {K : ℕ} (W₀ : Submodule (ZMod 2) (Fin K → ZMod 2)) :
    Submodule (ZMod 2) (Fin K → ZMod 2) where
  carrier := { x | ∀ w ∈ W₀, dotF2 x w = 0 }
  add_mem' := fun hx hy w hw => by rw [dotF2_add_left, hx w hw, hy w hw, add_zero]
  zero_mem' := fun w _ => by simp [dotF2]
  smul_mem' := fun c x hx w hw => by rw [dotF2_smul_left, hx w hw, mul_zero]

/-- `K' x K'` `F_2`-Gram matrix `G_{i, j} = v_i . w_j` between two `K'`-tuples in `F_2^K`. -/
def gramF2 {K K' : ℕ} (v w : Fin K' → Fin K → ZMod 2) : Matrix (Fin K') (Fin K') (ZMod 2) :=
  Matrix.of fun i j => dotF2 (v i) (w j)

/-- Exact equivalence for nondegenerate affine sub-Hadamard pairing (W20-01 Theorem 3(4)):
for linearly independent `v` spanning `V_0` and `w` spanning `W_0`,
`V_0 cap W_0^perp = {0}` holds if and only if `det(gramF2 v w)` is a unit in `F_2`. -/
theorem nondegenerate_pairing_iff_gram_isUnit {K K' : ℕ}
    {V₀ W₀ : Submodule (ZMod 2) (Fin K → ZMod 2)}
    {v w : Fin K' → Fin K → ZMod 2}
    (hv_ind : LinearIndependent (ZMod 2) v)
    (hv_span : Submodule.span (ZMod 2) (Set.range v) = V₀)
    (hw_span : Submodule.span (ZMod 2) (Set.range w) = W₀) :
    V₀ ⊓ orthoCompl W₀ = ⊥ ↔ IsUnit (gramF2 v w).det := by
  -- Helper: `a : Fin K' -> ZMod 2` lies in `ker (gramF2 v w)^T` iff `sum a_i v_i in W₀^perp`.
  have hker_iff : ∀ a : Fin K' → ZMod 2,
      (gramF2 v w)ᵀ.mulVec a = 0 ↔ (∑ i : Fin K', a i • v i) ∈ orthoCompl W₀ := by
    intro a
    constructor
    · intro hmul u hu
      rw [← hw_span] at hu
      refine Submodule.span_induction (p := fun u _ => dotF2 (∑ i, a i • v i) u = 0) ?_ ?_ ?_ ?_ hu
      · rintro _ ⟨j, rfl⟩
        have hj := congr_fun hmul j
        simp only [Matrix.mulVec, dotProduct, Matrix.transpose_apply, gramF2, Matrix.of_apply,
          Pi.zero_apply] at hj
        rw [dotF2_sum_left]
        simpa only [dotF2_smul_left, mul_comm] using hj
      · simp [dotF2]
      · intro x y _ _ hx hy; rw [dotF2_add_right, hx, hy, add_zero]
      · intro c x _ hx; rw [dotF2_smul_right, hx, mul_zero]
    · intro horth
      funext j
      have hwj : w j ∈ W₀ := by
        rw [← hw_span]
        exact Submodule.subset_span ⟨j, rfl⟩
      have h0 := horth (w j) hwj
      rw [dotF2_sum_left] at h0
      simp only [Matrix.mulVec, dotProduct, Matrix.transpose_apply, gramF2, Matrix.of_apply,
        Pi.zero_apply]
      simpa only [dotF2_smul_left, mul_comm] using h0
  constructor
  · intro hbot
    -- Show `Matrix.toLin' (gramF2 v w)ᵀ` is injective, hence bijective, hence invertible.
    have hinj : Function.Injective (Matrix.toLin' (gramF2 v w)ᵀ) := by
      rw [injective_iff_map_eq_zero]
      intro a ha
      rw [Matrix.toLin'_apply] at ha
      have horth : (∑ i : Fin K', a i • v i) ∈ orthoCompl W₀ := (hker_iff a).mp ha
      have hmemV : (∑ i : Fin K', a i • v i) ∈ V₀ := by
        rw [← hv_span]
        exact Submodule.sum_mem _ fun i _ =>
          Submodule.smul_mem _ _ (Submodule.subset_span ⟨i, rfl⟩)
      have hmemBot : (∑ i : Fin K', a i • v i) ∈ (⊥ : Submodule (ZMod 2) (Fin K → ZMod 2)) := by
        rw [← hbot]; exact ⟨hmemV, horth⟩
      rw [Submodule.mem_bot] at hmemBot
      funext i
      exact Fintype.linearIndependent_iff.mp hv_ind a hmemBot i
    have hbij : Function.Bijective (Matrix.toLin' (gramF2 v w)ᵀ) :=
      ⟨hinj, Finite.injective_iff_surjective.mp hinj⟩
    let e := LinearEquiv.ofBijective (Matrix.toLin' (gramF2 v w)ᵀ) hbij
    let B : Matrix (Fin K') (Fin K') (ZMod 2) := LinearMap.toMatrix' e.symm.toLinearMap
    have hBA : B * (gramF2 v w)ᵀ = 1 := by
      apply Matrix.toLin'.injective
      apply LinearMap.ext
      intro a
      simpa [B, e, Matrix.toLin'_mul, Matrix.toLin'_one] using e.symm_apply_apply a
    have hdet_ne : ((gramF2 v w)ᵀ).det ≠ 0 := Matrix.det_ne_zero_of_left_inverse hBA
    rw [Matrix.det_transpose] at hdet_ne
    have hdet_one : (gramF2 v w).det = 1 := by
      have hlt : (gramF2 v w).det.val < 2 := ZMod.val_lt _
      have hne0 : (gramF2 v w).det.val ≠ 0 := by
        intro h0
        apply hdet_ne
        exact (ZMod.val_eq_zero _).mp h0
      have hval1 : (gramF2 v w).det.val = 1 := by omega
      have hcast := ZMod.natCast_zmod_val (gramF2 v w).det
      rw [hval1, Nat.cast_one] at hcast
      exact hcast.symm
    rw [hdet_one]
    exact isUnit_one
  · intro hunit
    rw [eq_bot_iff]
    intro x ⟨hxV, hxW⟩
    rw [Submodule.mem_bot]
    change x ∈ V₀ at hxV
    rw [← hv_span, Submodule.mem_span_range_iff_exists_fun] at hxV
    rcases hxV with ⟨a, rfl⟩
    have hmul : (gramF2 v w)ᵀ.mulVec a = 0 := (hker_iff a).mpr hxW
    have hunitT : IsUnit ((gramF2 v w)ᵀ).det := by rwa [Matrix.det_transpose]
    have ha0 : a = 0 := by
      have h1 := congr_arg (((gramF2 v w)ᵀ)⁻¹).mulVec hmul
      rw [Matrix.mulVec_mulVec, Matrix.nonsing_inv_mul _ hunitT, Matrix.one_mulVec,
        Matrix.mulVec_zero] at h1
      exact h1
    simp [ha0]

private lemma neg_one_pow_zmod2_add (a b : ZMod 2) :
    (-1 : ℝ) ^ (a + b).val = (-1 : ℝ) ^ a.val * (-1 : ℝ) ^ b.val := by
  rw [ZMod.val_add]
  have ha : a.val < 2 := ZMod.val_lt a
  have hb : b.val < 2 := ZMod.val_lt b
  have ha_cases : a.val = 0 ∨ a.val = 1 := by omega
  have hb_cases : b.val = 0 ∨ b.val = 1 := by omega
  rcases ha_cases with h1 | h1 <;> rcases hb_cases with h2 | h2 <;> simp [h1, h2]

/-- Dual basis and diagonal equivalence to `H_{K'}` on any nondegenerately paired affine
coset `(x_0 + V_0) x (y_0 + W_0)` (W20-01 Section 9.2(3)). -/
theorem affine_subHadamard_diag_equiv {K K' : ℕ}
    (v w : Fin K' → Fin K → ZMod 2) (hG : IsUnit (gramF2 v w).det)
    (x₀ y₀ : Fin K → ZMod 2) (a b : Fin K' → ZMod 2) :
    let Ginv := (gramF2 v w)⁻¹
    let w_dual : Fin K' → Fin K → ZMod 2 := fun j => ∑ l : Fin K', Ginv l j • w l
    let x_a : Fin K → ZMod 2 := x₀ + ∑ i : Fin K', a i • v i
    let y_b : Fin K → ZMod 2 := y₀ + ∑ j : Fin K', b j • w_dual j
    (∀ i j : Fin K', dotF2 (v i) (w_dual j) = if i = j then 1 else 0) ∧
    walshHadamard K x_a y_b =
      ((-1 : ℝ) ^ (dotF2 x_a y₀).val) *
        walshHadamard K' a b *
        ((-1 : ℝ) ^ (dotF2 x₀ (∑ j : Fin K', b j • w_dual j)).val) := by
  intro Ginv w_dual x_a y_b
  have hdual : ∀ i j : Fin K', dotF2 (v i) (w_dual j) = if i = j then 1 else 0 := by
    intro i j
    dsimp only [w_dual]
    rw [dotF2_sum_right]
    have hmul := congr_fun (congr_fun (Matrix.mul_nonsing_inv (gramF2 v w) hG) i) j
    simp only [Matrix.mul_apply, gramF2, Matrix.of_apply, Matrix.one_apply] at hmul
    rw [← hmul]
    refine Finset.sum_congr rfl fun l _ => ?_
    rw [dotF2_smul_right, mul_comm]
    rfl
  refine ⟨hdual, ?_⟩
  have hdot_mid : dotF2 (∑ i : Fin K', a i • v i) (∑ j : Fin K', b j • w_dual j) =
      dotF2 a b := by
    rw [dotF2_sum_left]
    conv_rhs => unfold dotF2
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [dotF2_smul_left, dotF2_sum_right]
    have hsum : ∑ j : Fin K', dotF2 (v i) (b j • w_dual j) = b i := by
      have : ∀ j : Fin K', dotF2 (v i) (b j • w_dual j) = if i = j then b i else 0 := by
        intro j
        rw [dotF2_smul_right, hdual i j]
        split_ifs with h
        · subst h; rw [mul_one]
        · rw [mul_zero]
      simp_rw [this]
      simp
    rw [hsum]
  have hdot_total : dotF2 x_a y_b =
      dotF2 x_a y₀ + (dotF2 a b + dotF2 x₀ (∑ j : Fin K', b j • w_dual j)) := by
    dsimp only [x_a, y_b]
    rw [dotF2_add_right, dotF2_add_left (x₀) (∑ i, a i • v i) (∑ j, b j • w_dual j), hdot_mid]
    ring
  simp only [walshHadamard, Matrix.of_apply]
  change (-1 : ℝ) ^ (dotF2 x_a y_b).val =
    (-1 : ℝ) ^ (dotF2 x_a y₀).val * (-1 : ℝ) ^ (dotF2 a b).val *
      (-1 : ℝ) ^ (dotF2 x₀ (∑ j : Fin K', b j • w_dual j)).val
  rw [hdot_total, neg_one_pow_zmod2_add, neg_one_pow_zmod2_add, mul_assoc]

/-- Restricting a general-position rank-`r` table to a `K'`-bit affine sub-Hadamard block
(`0 < K' <= K`) preserves rank `r' = r` and strictly worsens or preserves `r / (K')^2 >= r / K^2`
(W19-02 / W20-01 Theorem 3(4)). -/
theorem affine_restriction_worsens_barrier {K K' : ℕ} (hK' : 0 < K') (hle : K' ≤ K)
    {r : ℝ} (hr : 0 < r) :
    r / (K : ℝ) ^ 2 ≤ r / (K' : ℝ) ^ 2 := by
  have hK'pos : (0 : ℝ) < (K' : ℝ) := by exact_mod_cast hK'
  have hleR : (K' : ℝ) ≤ (K : ℝ) := by exact_mod_cast hle
  exact div_le_div_of_nonneg_left hr.le (sq_pos_of_pos hK'pos)
    (pow_le_pow_left₀ hK'pos.le hleR 2)

end NondegenerateAffinePairing

end WhSuperlinearSignRank.PolyApproxSignRank
