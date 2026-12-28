import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.InnerProductSpace.Projection.Basic
import Mathlib.Analysis.InnerProductSpace.Projection.Submodule
import Mathlib.Analysis.InnerProductSpace.Projection.FiniteDimensional
import Mathlib.FieldTheory.Finite.GaloisField
import Mathlib.Data.Nat.Log
import Mathlib.Data.Nat.Choose.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.IntervalCases

/-!
# Crofton Exclusions, Cross-Family Inversion, and Premise P Barriers

This module formalizes three certified results from the Walsh-Hadamard superlinear
approximate sign-rank and odd sign-rank study (reports W19-01, W19-06, and W20-06):

1. Balanced 64-bucket unconditional disproof of W17-10 Premise P (W19-01, Sections 2 and 3):
   - Formalization of balanced 64-bucket partition systems on Euclidean space, exact balance,
     isotropic second-moment normalization, erasure-event second-moment bounds, deterministic
     available-set cardinality `63 * (T / 64) + 1`, and strict refutation of Premise P.
   - Explicit concrete 64-bucket witness over `GaloisField 2 6 × GaloisField 2 6` (`T = 4096`,
     `L = 9`, bucket size `64`, collision count at most `1`, `p_ij <= 1/9 < 1/8`).
   - Exact parameter, divisibility, Markov exponential-moment (`2 * 71^8 < 8 * 64^8`), and
     dimension-budget inequalities for every integer `C >= 1`.

2. `P = 49000` cross-family inversion theorem (W19-01, Sections 1 and 10):
   - Packaging of the W18-01 / W19-01 `C`-threshold hypothesis `r K > R^10 * K` for
     `R >= 10^250` and `K >= R^490000`.
   - Unconditional floor-inversion deduction `r K > (1/2) * K^(1 + 1/49000)` and strict
     comparison `(1/2) * K^(1 + 1/49000) > K^(1 + 1/50000)` for all `K >= 10^122500000`,
     together with sharpness of the `1/2` factor and the Section 10 `n = k` power-counting
     invariance ledger `(6, 4, -8, 14, -18)`.

3. Crofton masked inequality framework and finite Crofton exclusion certificates
   (W19-06 Sections 6 to 8, W20-06 Sections 6 to 8):
   - Linear compression envelopes, `s`-summand Crofton profiles, exact `s = 1` and ordered `s = 2`
     tail lower bounds, joint concavity of `sqrt (u * v)`, bivariate degree-`(2, 2)` Bernstein
     lower-bound certificate, Theorem 3A unsplit masked ordinary rule, saturated B-before-G
     adjacent exchange, and Generalized Theorem 3B Case 2 deduction plus exact pure-rational
     verification of all seven `(t_0, alpha, rate)` configurations.
   - Exact integer and rational threshold certificates for `k = 20`, `k = 21` (`s <= 9`
     exclusion `9506245 > 9474380`, exact tight threshold `9474380`, and `s = 10` remaining
     relative gap `< 32 / 10000`), `k = 43` three-summand dominance (`194195877357349`), and
     `k = 44` (`s = 1, 2` exclusions, exact tight threshold `414509932367233`, and depth-4
     subdivision box pruning ratio `2596 / 116403 < 224 / 10000`).
-/

namespace WhSuperlinearSignRank.CroftonAndBarriers

open scoped BigOperators RealInnerProductSpace

/-!
## Section 1. Balanced 64-Bucket Unconditional Disproof of W17-10 Premise P
-/

/-- A balanced 64-bucket partition family of `L` hash functions on a finite index set `ι`
into a 64-element bucket set `β`, with every pair of distinct indices colliding on at most
`L / 8` partitions. -/
structure Balanced64BucketSystem (ι β : Type*) [Fintype ι] [DecidableEq ι]
    [Fintype β] [DecidableEq β] (L : ℕ) where
  hL : 0 < L
  hβ : Fintype.card β = 64
  h_card_dvd : 64 ∣ Fintype.card ι
  h_card_pos : 0 < Fintype.card ι
  hash : Fin L → ι → β
  balanced : ∀ (a : Fin L) (c : β),
    (Finset.univ.filter (fun i : ι => hash a i = c)).card = Fintype.card ι / 64
  low_collision : ∀ i j : ι, i ≠ j →
    ((Finset.univ.filter (fun a : Fin L => hash a i = hash a j)).card : ℝ) ≤ (L : ℝ) / 8

namespace Balanced64BucketSystem

variable {ι β : Type*} [Fintype ι] [DecidableEq ι] [Fintype β] [DecidableEq β] {L : ℕ}

/-- The indicator vector in `EuclideanSpace ℝ ι` of bucket `c` under partition `a`. -/
def bucketVec (S : Balanced64BucketSystem ι β L) (a : Fin L) (c : β) : EuclideanSpace ℝ ι :=
  WithLp.toLp 2 (fun i : ι => if S.hash a i = c then (1 : ℝ) else 0)

/-- The bucket-indicator subspace `U_*` spanned by all `64 * L` bucket indicator vectors. -/
def bucketSubspace (S : Balanced64BucketSystem ι β L) : Submodule ℝ (EuclideanSpace ℝ ι) :=
  Submodule.span ℝ {v | ∃ (a : Fin L) (c : β), v = S.bucketVec a c}

/-- Exact erasure event `E_i` at outcome `(J, a)`: index `i` is distinct from `J` and falls in
the same bucket as `J` under partition `a`. -/
def erased (S : Balanced64BucketSystem ι β L) (i J : ι) (a : Fin L) : Prop :=
  i ≠ J ∧ S.hash a i = S.hash a J

instance (S : Balanced64BucketSystem ι β L) (i J : ι) (a : Fin L) :
    Decidable (S.erased i J a) :=
  inferInstanceAs (Decidable (i ≠ J ∧ S.hash a i = S.hash a J))

/-- The deterministic available index set `G(J, a)` at outcome `(J, a)`. -/
def available (S : Balanced64BucketSystem ι β L) (J : ι) (a : Fin L) : Finset ι :=
  Finset.univ.filter (fun i : ι => ¬ S.erased i J a)

/-- The Premise P random vector `X_0(J, a) = sqrt(T) * P_{U^⊥} e_J` in `V_0 = U^⊥`. -/
noncomputable def randVec (U : Submodule ℝ (EuclideanSpace ℝ ι)) (J : ι) (_a : Fin L) :
    EuclideanSpace ℝ ι :=
  Real.sqrt (Fintype.card ι : ℝ) • Uᗮ.starProjection (EuclideanSpace.single J (1 : ℝ))

lemma bucketVec_mem_subspace (S : Balanced64BucketSystem ι β L) (a : Fin L) (c : β) :
    S.bucketVec a c ∈ S.bucketSubspace :=
  Submodule.subset_span ⟨a, c, rfl⟩

/-- Exact squared Euclidean norm of every bucket indicator vector: `‖w_{a,c}‖^2 = T / 64`. -/
theorem norm_sq_bucketVec (S : Balanced64BucketSystem ι β L) (a : Fin L) (c : β) :
    ‖S.bucketVec a c‖ ^ 2 = (Fintype.card ι : ℝ) / 64 := by
  rw [EuclideanSpace.norm_sq_eq]
  have hsum :
      (∑ i : ι, ‖(S.bucketVec a c).ofLp i‖ ^ 2) =
      ((Finset.univ.filter (fun i : ι => S.hash a i = c)).card : ℝ) := by
    rw [Finset.card_filter, Nat.cast_sum]
    refine Finset.sum_congr rfl ?_
    intro i _
    change ‖(if S.hash a i = c then (1 : ℝ) else 0)‖ ^ 2 =
      ((if S.hash a i = c then (1 : ℕ) else 0 : ℕ) : ℝ)
    split_ifs <;> norm_num
  rw [hsum, S.balanced a c]
  obtain ⟨q, hq⟩ := S.h_card_dvd
  have hdiv : Fintype.card ι / 64 = q := by
    rw [hq, Nat.mul_div_cancel_left q (by norm_num : 0 < 64)]
  rw [hdiv, hq]
  push_cast
  ring

/-- Deterministic count of erased indices at every outcome `(J, a)` equals `T / 64 - 1`. -/
theorem card_erased (S : Balanced64BucketSystem ι β L) (J : ι) (a : Fin L) :
    (Finset.univ.filter (fun i : ι => S.erased i J a)).card = Fintype.card ι / 64 - 1 := by
  have hsub :
      Finset.univ.filter (fun i : ι => S.erased i J a) =
      (Finset.univ.filter (fun i : ι => S.hash a i = S.hash a J)).erase J := by
    ext i
    rw [Finset.mem_filter, Finset.mem_erase, Finset.mem_filter]
    simp [erased]
  rw [hsub, Finset.card_erase_of_mem, S.balanced a (S.hash a J)]
  simp

/-- Exact deterministic available count `|G(J, a)| = 63 * (T / 64) + 1 > 63 * (T / 64)`. -/
theorem card_available (S : Balanced64BucketSystem ι β L) (J : ι) (a : Fin L) :
    (S.available J a).card = 63 * (Fintype.card ι / 64) + 1 := by
  have hcomp :
      (S.available J a).card + (Finset.univ.filter (fun i : ι => S.erased i J a)).card =
      Fintype.card ι := by
    simpa [available] using
      Finset.card_filter_add_card_filter_not (s := (Finset.univ : Finset ι))
        (p := fun i : ι => ¬ S.erased i J a)
  rw [S.card_erased J a] at hcomp
  obtain ⟨q, hq⟩ := S.h_card_dvd
  have hq_pos : 0 < q := by
    have := S.h_card_pos
    omega
  have hdiv : Fintype.card ι / 64 = q := by
    rw [hq, Nat.mul_div_cancel_left q (by norm_num : 0 < 64)]
  rw [hdiv] at hcomp ⊢
  rw [hq] at hcomp
  omega

/-- Exact inner product identity for `X_0(J, a)` against any vector `u ∈ V_0 = U^⊥`. -/
lemma inner_randVec_eq (U : Submodule ℝ (EuclideanSpace ℝ ι)) (J : ι) (a : Fin L)
    {u : EuclideanSpace ℝ ι} (hu : u ∈ Uᗮ) :
    ⟪randVec (L := L) U J a, u⟫ = Real.sqrt (Fintype.card ι : ℝ) * u.ofLp J := by
  unfold randVec
  rw [inner_smul_left, Submodule.inner_starProjection_left_eq_right,
    Submodule.starProjection_eq_self_iff.mpr hu, EuclideanSpace.inner_single_left]
  simp

/-- Exact isotropic second-moment identity: `E[⟨X_0, u⟩^2] = ‖u‖^2` for all `u ∈ V_0 = U^⊥`.
This verifies both `(49/50) I_{V_0} <= E[P(X_0)] <= 2 I_{V_0}` unconditionally. -/
theorem second_moment_exact (S : Balanced64BucketSystem ι β L)
    (U : Submodule ℝ (EuclideanSpace ℝ ι)) {u : EuclideanSpace ℝ ι} (hu : u ∈ Uᗮ) :
    ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
      ∑ J : ι, ∑ a : Fin L, (⟪randVec (L := L) U J a, u⟫) ^ 2 = ‖u‖ ^ 2 := by
  have hT_pos : (0 : ℝ) < (Fintype.card ι : ℝ) := Nat.cast_pos.mpr S.h_card_pos
  have hL_pos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr S.hL
  have hterm : ∀ (J : ι) (a : Fin L),
      (⟪randVec (L := L) U J a, u⟫) ^ 2 = (Fintype.card ι : ℝ) * (u.ofLp J) ^ 2 := by
    intro J a
    rw [inner_randVec_eq U J a hu, mul_pow, Real.sq_sqrt hT_pos.le]
  simp_rw [hterm, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  rw [← Finset.mul_sum, ← Finset.mul_sum]
  rw [EuclideanSpace.norm_sq_eq]
  have hnorm : (∑ J : ι, ‖u.ofLp J‖ ^ 2) = ∑ J : ι, (u.ofLp J) ^ 2 := by
    refine Finset.sum_congr rfl ?_
    intro J _
    rw [Real.norm_eq_abs, sq_abs]
  rw [hnorm]
  field_simp [hT_pos.ne', hL_pos.ne']

/-- Exact Premise P second-moment sandwich `(49/50) ‖u‖^2 <= E[⟨X_0, u⟩^2] <= 2 ‖u‖^2`. -/
theorem second_moment_sandwich (S : Balanced64BucketSystem ι β L)
    (U : Submodule ℝ (EuclideanSpace ℝ ι)) {u : EuclideanSpace ℝ ι} (hu : u ∈ Uᗮ) :
    (49 / 50 : ℝ) * ‖u‖ ^ 2 ≤
      ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
        ∑ J : ι, ∑ a : Fin L, (⟪randVec (L := L) U J a, u⟫) ^ 2 ∧
    ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
        ∑ J : ι, ∑ a : Fin L, (⟪randVec (L := L) U J a, u⟫) ^ 2 ≤
      2 * ‖u‖ ^ 2 := by
  rw [S.second_moment_exact U hu]
  have hnn : 0 ≤ ‖u‖ ^ 2 := sq_nonneg ‖u‖
  constructor <;> linarith

/-- Exact Premise P erasure second-moment bound: for every index `i` and every `u ∈ V_0 = U^⊥`,
`E[1_{E_i} ⟨X_0, u⟩^2] <= (1 / 8) ‖u‖^2`. -/
theorem erasure_moment_le (S : Balanced64BucketSystem ι β L)
    (U : Submodule ℝ (EuclideanSpace ℝ ι)) (i : ι) {u : EuclideanSpace ℝ ι} (hu : u ∈ Uᗮ) :
    ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
      ∑ J : ι, ∑ a : Fin L, (if S.erased i J a then (⟪randVec (L := L) U J a, u⟫) ^ 2 else 0) ≤
      (1 / 8 : ℝ) * ‖u‖ ^ 2 := by
  have hT_pos : (0 : ℝ) < (Fintype.card ι : ℝ) := Nat.cast_pos.mpr S.h_card_pos
  have hL_pos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr S.hL
  have hinner : ∀ J : ι,
      (∑ a : Fin L, if S.erased i J a then (⟪randVec (L := L) U J a, u⟫) ^ 2 else 0) ≤
      (L : ℝ) / 8 * ((Fintype.card ι : ℝ) * (u.ofLp J) ^ 2) := by
    intro J
    by_cases hiJ : i = J
    · subst hiJ
      have hzero : ∀ a : Fin L, ¬ S.erased i i a := fun a h => h.1 rfl
      simp only [hzero, ↓reduceIte, Finset.sum_const_zero]
      positivity
    · have hsum_eq :
          (∑ a : Fin L, if S.erased i J a then (⟪randVec (L := L) U J a, u⟫) ^ 2 else 0) =
          ((Finset.univ.filter (fun a : Fin L => S.hash a i = S.hash a J)).card : ℝ) *
            ((Fintype.card ι : ℝ) * (u.ofLp J) ^ 2) := by
        rw [Finset.card_filter, Nat.cast_sum, Finset.sum_mul]
        refine Finset.sum_congr rfl ?_
        intro a _
        have heq : S.erased i J a ↔ S.hash a i = S.hash a J := by
          simp [erased, hiJ]
        simp_rw [heq]
        split_ifs
        · rw [inner_randVec_eq U J a hu, mul_pow, Real.sq_sqrt hT_pos.le]
          ring
        · simp
      rw [hsum_eq]
      exact mul_le_mul_of_nonneg_right (S.low_collision i J hiJ) (by positivity)
  have hsum_le :
      (∑ J : ι, ∑ a : Fin L,
        if S.erased i J a then (⟪randVec (L := L) U J a, u⟫) ^ 2 else 0) ≤
      ∑ J : ι, ((L : ℝ) / 8 * ((Fintype.card ι : ℝ) * (u.ofLp J) ^ 2)) :=
    Finset.sum_le_sum (fun J _ => hinner J)
  have hrhs :
      (∑ J : ι, ((L : ℝ) / 8 * ((Fintype.card ι : ℝ) * (u.ofLp J) ^ 2))) =
      ((Fintype.card ι : ℝ) * (L : ℝ)) * ((1 / 8 : ℝ) * ‖u‖ ^ 2) := by
    rw [← Finset.mul_sum, ← Finset.mul_sum, EuclideanSpace.norm_sq_eq]
    have hnorm : (∑ J : ι, ‖u.ofLp J‖ ^ 2) = ∑ J : ι, (u.ofLp J) ^ 2 := by
      refine Finset.sum_congr rfl ?_
      intro J _
      rw [Real.norm_eq_abs, sq_abs]
    rw [hnorm]
    ring
  rw [hrhs] at hsum_le
  have hinv_nn : 0 ≤ ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ := by positivity
  calc
    ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
        ∑ J : ι, ∑ a : Fin L,
          (if S.erased i J a then (⟪randVec (L := L) U J a, u⟫) ^ 2 else 0)
      ≤ ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
          (((Fintype.card ι : ℝ) * (L : ℝ)) * ((1 / 8 : ℝ) * ‖u‖ ^ 2)) :=
        mul_le_mul_of_nonneg_left hsum_le hinv_nn
    _ = (1 / 8 : ℝ) * ‖u‖ ^ 2 := by
        field_simp [hT_pos.ne', hL_pos.ne']

/-- Pointwise inner-product collapse on `W(G(J, a)) = span{e_i : i ∈ G(J, a)} ∩ U^⊥`.
Whenever `v ∈ U^⊥`, `‖v‖ <= 1`, and `v` vanishes on all erased coordinates at `(J, a)`,
we have `|⟨X_0(J, a), v⟩|^2 <= T^2 * ‖P_{U_*} - P_U‖^2 / 64`. -/
theorem pointwise_collapse (S : Balanced64BucketSystem ι β L)
    (U : Submodule ℝ (EuclideanSpace ℝ ι)) (J : ι) (a : Fin L)
    {v : EuclideanSpace ℝ ι} (hvU : v ∈ Uᗮ) (hv_norm : ‖v‖ ≤ 1)
    (hv_supp : ∀ i : ι, S.erased i J a → v.ofLp i = 0) :
    (⟪randVec (L := L) U J a, v⟫) ^ 2 ≤
      (Fintype.card ι : ℝ) ^ 2 *
        ‖S.bucketSubspace.starProjection - U.starProjection‖ ^ 2 / 64 := by
  have hT_nn : (0 : ℝ) ≤ (Fintype.card ι : ℝ) := Nat.cast_nonneg _
  set w := S.bucketVec a (S.hash a J)
  have hw_inner : ⟪w, v⟫ = v.ofLp J := by
    rw [PiLp.inner_apply]
    change (∑ i : ι, v.ofLp i * (if S.hash a i = S.hash a J then (1 : ℝ) else 0)) = v.ofLp J
    rw [Finset.sum_eq_single J]
    · simp
    · intro i _ hiJ
      by_cases hh : S.hash a i = S.hash a J
      · rw [hv_supp i ⟨hiJ, hh⟩, zero_mul]
      · simp [hh]
    · intro hJ
      exact absurd (Finset.mem_univ J) hJ
  have hPU_v : U.starProjection v = 0 := by
    have h1 := congrArg (fun f => f v) (Submodule.starProjection_orthogonal U)
    simp only [FunLike.coe_sub, Pi.sub_apply, ContinuousLinearMap.id_apply] at h1
    rw [Submodule.starProjection_eq_self_iff.mpr hvU] at h1
    exact sub_eq_self.mp h1.symm
  have hw_proj :
      ⟪w, v⟫ = ⟪(S.bucketSubspace.starProjection - U.starProjection) w, v⟫ := by
    rw [FunLike.coe_sub, Pi.sub_apply, inner_sub_left,
      Submodule.starProjection_eq_self_iff.mpr (S.bucketVec_mem_subspace a (S.hash a J)),
      Submodule.inner_starProjection_left_eq_right, hPU_v, inner_zero_right, sub_zero]
  have hcs : |⟪w, v⟫| ≤ ‖S.bucketSubspace.starProjection - U.starProjection‖ * ‖w‖ := by
    rw [hw_proj]
    calc
      |⟪(S.bucketSubspace.starProjection - U.starProjection) w, v⟫|
        ≤ ‖(S.bucketSubspace.starProjection - U.starProjection) w‖ * ‖v‖ :=
          abs_real_inner_le_norm _ _
      _ ≤ ‖(S.bucketSubspace.starProjection - U.starProjection) w‖ * 1 :=
          mul_le_mul_of_nonneg_left hv_norm (norm_nonneg _)
      _ = ‖(S.bucketSubspace.starProjection - U.starProjection) w‖ := mul_one _
      _ ≤ ‖S.bucketSubspace.starProjection - U.starProjection‖ * ‖w‖ :=
          ContinuousLinearMap.le_opNorm _ _
  have hsq : (v.ofLp J) ^ 2 ≤
      ‖S.bucketSubspace.starProjection - U.starProjection‖ ^ 2 * ((Fintype.card ι : ℝ) / 64) := by
    rw [← hw_inner, ← sq_abs]
    calc
      |⟪w, v⟫| ^ 2 ≤ (‖S.bucketSubspace.starProjection - U.starProjection‖ * ‖w‖) ^ 2 := by
        nlinarith [abs_nonneg ⟪w, v⟫, hcs]
      _ = ‖S.bucketSubspace.starProjection - U.starProjection‖ ^ 2 * ‖w‖ ^ 2 := mul_pow _ _ 2
      _ = ‖S.bucketSubspace.starProjection - U.starProjection‖ ^ 2 * ((Fintype.card ι : ℝ) / 64) := by
        rw [S.norm_sq_bucketVec a (S.hash a J)]
  rw [inner_randVec_eq U J a hvU, mul_pow, Real.sq_sqrt hT_nn]
  calc
    (Fintype.card ι : ℝ) * (v.ofLp J) ^ 2
      ≤ (Fintype.card ι : ℝ) *
          (‖S.bucketSubspace.starProjection - U.starProjection‖ ^ 2 *
            ((Fintype.card ι : ℝ) / 64)) :=
        mul_le_mul_of_nonneg_left hsq hT_nn
    _ = (Fintype.card ι : ℝ) ^ 2 *
          ‖S.bucketSubspace.starProjection - U.starProjection‖ ^ 2 / 64 := by ring

/-- Strict refutation of Premise P (equation (9.1) of W17-10) for every `ξ > 0`:
for any subspace `U` sufficiently close to `U_*` (including `U = U_*` and any minor-nonvanishing
perturbation with `‖P_{U_*} - P_U‖ < 8 * sqrt(ξ) / T`), the expected squared projection
`E[|⟨X_0, v_{J,a}⟩|^2]` is strictly below `ξ` (in particular strictly below `1 / T`). -/
theorem refutes_premise_P (S : Balanced64BucketSystem ι β L)
    (U : Submodule ℝ (EuclideanSpace ℝ ι)) {ξ : ℝ} (hξ : 0 < ξ)
    (hδ : ‖S.bucketSubspace.starProjection - U.starProjection‖ <
      8 * Real.sqrt ξ / (Fintype.card ι : ℝ))
    (v : ι → Fin L → EuclideanSpace ℝ ι)
    (hvU : ∀ J a, v J a ∈ Uᗮ)
    (hv_norm : ∀ J a, ‖v J a‖ ≤ 1)
    (hv_supp : ∀ J a i, S.erased i J a → (v J a).ofLp i = 0) :
    ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
      ∑ J : ι, ∑ a : Fin L, (⟪randVec (L := L) U J a, v J a⟫) ^ 2 < ξ := by
  have hT_pos : (0 : ℝ) < (Fintype.card ι : ℝ) := Nat.cast_pos.mpr S.h_card_pos
  have hL_pos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr S.hL
  set δ := ‖S.bucketSubspace.starProjection - U.starProjection‖
  have hδ_nn : 0 ≤ δ := norm_nonneg _
  have hTδ : (Fintype.card ι : ℝ) * δ < 8 * Real.sqrt ξ := by
    have hmul := mul_lt_mul_of_pos_left hδ hT_pos
    rwa [mul_div_cancel₀ _ hT_pos.ne'] at hmul
  have hbound_lt : (Fintype.card ι : ℝ) ^ 2 * δ ^ 2 / 64 < ξ := by
    have hsq : ((Fintype.card ι : ℝ) * δ) ^ 2 < (8 * Real.sqrt ξ) ^ 2 := by
      nlinarith [mul_nonneg hT_pos.le hδ_nn, Real.sqrt_nonneg ξ]
    have h8sq : (8 * Real.sqrt ξ) ^ 2 = 64 * ξ := by
      rw [mul_pow, Real.sq_sqrt hξ.le]
      norm_num
    nlinarith [hsq, h8sq, mul_pow (Fintype.card ι : ℝ) δ 2]
  have hsum_le :
      (∑ J : ι, ∑ a : Fin L, (⟪randVec (L := L) U J a, v J a⟫) ^ 2) ≤
      ∑ _J : ι, ∑ _a : Fin L, ((Fintype.card ι : ℝ) ^ 2 * δ ^ 2 / 64) :=
    Finset.sum_le_sum fun J _ =>
      Finset.sum_le_sum fun a _ =>
        S.pointwise_collapse U J a (hvU J a) (hv_norm J a) (hv_supp J a)
  have hconst :
      (∑ _J : ι, ∑ _a : Fin L, ((Fintype.card ι : ℝ) ^ 2 * δ ^ 2 / 64)) =
      ((Fintype.card ι : ℝ) * (L : ℝ)) * ((Fintype.card ι : ℝ) ^ 2 * δ ^ 2 / 64) := by
    simp [Finset.sum_const, nsmul_eq_mul, mul_assoc, mul_left_comm, mul_comm]
  rw [hconst] at hsum_le
  have hinv_nn : 0 ≤ ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ := by positivity
  calc
    ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
        ∑ J : ι, ∑ a : Fin L, (⟪randVec (L := L) U J a, v J a⟫) ^ 2
      ≤ ((Fintype.card ι : ℝ) * (L : ℝ))⁻¹ *
          (((Fintype.card ι : ℝ) * (L : ℝ)) * ((Fintype.card ι : ℝ) ^ 2 * δ ^ 2 / 64)) :=
        mul_le_mul_of_nonneg_left hsum_le hinv_nn
    _ = (Fintype.card ι : ℝ) ^ 2 * δ ^ 2 / 64 := by
        field_simp [hT_pos.ne', hL_pos.ne']
    _ < ξ := hbound_lt

end Balanced64BucketSystem

/-!
### Concrete Balanced 64-Bucket Witness over `GF(64) × GF(64)`
-/

/-- The finite field of order 64 used to construct an explicit balanced 64-bucket family. -/
abbrev GF64 : Type := GaloisField 2 6

private lemma fact_prime_two : Fact (Nat.Prime 2) := ⟨Nat.prime_two⟩
attribute [local instance] fact_prime_two

noncomputable instance : Fintype GF64 := Fintype.ofFinite GF64

noncomputable instance : DecidableEq GF64 := Classical.decEq GF64

lemma card_GF64 : Fintype.card GF64 = 64 := by
  rw [Fintype.card_eq_nat_card, GaloisField.card 2 6 (by norm_num)]
  norm_num

/-- An explicit injection `Fin 9 ↪ GF64` selecting 9 distinct slopes in `GF(64)`. -/
noncomputable def gf64Slopes : Fin 9 ↪ GF64 :=
  Classical.choice (Function.Embedding.nonempty_of_card_le (by
    rw [Fintype.card_fin, card_GF64]; norm_num))

/-- Explicit concrete balanced 64-bucket witness on `GF(64) × GF(64)` (`T = 4096`, `L = 9`):
each partition `h_a(x, y) = x + α_a * y` splits the 4096 indices into 64 buckets of exact size 64,
and any two distinct indices collide on at most `1` of the `9` partitions (`p_ij <= 1/9 < 1/8`). -/
noncomputable def concrete64BucketSystem : Balanced64BucketSystem (GF64 × GF64) GF64 9 where
  hL := by norm_num
  hβ := card_GF64
  h_card_dvd := by
    rw [Fintype.card_prod, card_GF64]
    exact ⟨64, by norm_num⟩
  h_card_pos := by
    rw [Fintype.card_prod, card_GF64]
    norm_num
  hash := fun a p => p.1 + gf64Slopes a * p.2
  balanced := by
    intro a c
    have hcard :
        (Finset.univ.filter (fun p : GF64 × GF64 => p.1 + gf64Slopes a * p.2 = c)).card =
        Fintype.card GF64 := by
      refine Finset.card_bij (fun p _ => p.2) ?_ ?_ ?_
      · intro _ _; exact Finset.mem_univ _
      · intro p₁ hp₁ p₂ hp₂ h2
        simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hp₁ hp₂
        have h1 : p₁.1 = p₂.1 := by
          have : p₁.1 + gf64Slopes a * p₁.2 = p₂.1 + gf64Slopes a * p₂.2 := hp₁.trans hp₂.symm
          rw [h2] at this
          exact add_right_cancel this
        exact Prod.ext h1 h2
      · intro y _
        refine ⟨(c - gf64Slopes a * y, y), ?_, rfl⟩
        simp [sub_add_cancel]
    rw [hcard, Fintype.card_prod, card_GF64]
  low_collision := by
    intro p₁ p₂ hp
    have hle1 :
        (Finset.univ.filter (fun a : Fin 9 =>
          p₁.1 + gf64Slopes a * p₁.2 = p₂.1 + gf64Slopes a * p₂.2)).card ≤ 1 := by
      refine Finset.card_le_one.mpr ?_
      intro a₁ ha₁ a₂ ha₂
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha₁ ha₂
      have hdiff : (gf64Slopes a₁ - gf64Slopes a₂) * (p₁.2 - p₂.2) = 0 := by
        linear_combination ha₁ - ha₂
      rcases mul_eq_zero.mp hdiff with hslope | hy
      · exact gf64Slopes.injective (sub_eq_zero.mp hslope)
      · exfalso
        have hy_eq : p₁.2 = p₂.2 := sub_eq_zero.mp hy
        rw [hy_eq] at ha₁
        exact hp (Prod.ext (add_right_cancel ha₁) hy_eq)
    have hreal :
        ((Finset.univ.filter (fun a : Fin 9 =>
          p₁.1 + gf64Slopes a * p₁.2 = p₂.1 + gf64Slopes a * p₂.2)).card : ℝ) ≤ 1 := by
      exact_mod_cast hle1
    linarith

/-- Unconditional concrete disproof of Premise P instantiated on `GF(64) × GF(64)` (`T = 4096`):
verifies exact balance (64 indices per bucket), exact available count `4033 = 63 * 64 + 1`,
exact isotropic second moment `E[⟨X_0, u⟩^2] = ‖u‖^2`, erasure bound `E[1_{E_i} ⟨X_0, u⟩^2] <= (1/8) ‖u‖^2`,
and strict refutation `E[|⟨X_0, v⟩|^2] < 1 / 4096` for `U = U_*` (and every perturbation with
`‖P_{U_*} - P_U‖ < 8 * sqrt(1 / 4096) / 4096`). -/
theorem concrete64_unconditional_disproof_premise_P
    (U : Submodule ℝ (EuclideanSpace ℝ (GF64 × GF64)))
    (hδ : ‖concrete64BucketSystem.bucketSubspace.starProjection - U.starProjection‖ <
      8 * Real.sqrt (1 / (Fintype.card (GF64 × GF64) : ℝ)) /
        (Fintype.card (GF64 × GF64) : ℝ))
    (v : (GF64 × GF64) → Fin 9 → EuclideanSpace ℝ (GF64 × GF64))
    (hvU : ∀ J a, v J a ∈ Uᗮ)
    (hv_norm : ∀ J a, ‖v J a‖ ≤ 1)
    (hv_supp : ∀ J a i, concrete64BucketSystem.erased i J a → (v J a).ofLp i = 0) :
    (∀ J a, (concrete64BucketSystem.available J a).card = 4033) ∧
    (∀ u ∈ Uᗮ,
      ((Fintype.card (GF64 × GF64) : ℝ) * 9)⁻¹ *
        ∑ J : GF64 × GF64, ∑ a : Fin 9,
          (⟪Balanced64BucketSystem.randVec (L := 9) U J a, u⟫) ^ 2 = ‖u‖ ^ 2) ∧
    (∀ i, ∀ u ∈ Uᗮ,
      ((Fintype.card (GF64 × GF64) : ℝ) * 9)⁻¹ *
        ∑ J : GF64 × GF64, ∑ a : Fin 9,
          (if concrete64BucketSystem.erased i J a
           then (⟪Balanced64BucketSystem.randVec (L := 9) U J a, u⟫) ^ 2 else 0) ≤
        (1 / 8 : ℝ) * ‖u‖ ^ 2) ∧
    (((Fintype.card (GF64 × GF64) : ℝ) * 9)⁻¹ *
      ∑ J : GF64 × GF64, ∑ a : Fin 9,
        (⟪Balanced64BucketSystem.randVec (L := 9) U J a, v J a⟫) ^ 2 <
      1 / (Fintype.card (GF64 × GF64) : ℝ)) := by
  have hcard4096 : Fintype.card (GF64 × GF64) = 4096 := by
    rw [Fintype.card_prod, card_GF64]
  have hξ : (0 : ℝ) < 1 / (Fintype.card (GF64 × GF64) : ℝ) := by
    rw [hcard4096]; norm_num
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro J a
    rw [concrete64BucketSystem.card_available J a, hcard4096]
  · intro u hu
    simpa using concrete64BucketSystem.second_moment_exact U hu
  · intro i u hu
    simpa using concrete64BucketSystem.erasure_moment_le U i hu
  · simpa using concrete64BucketSystem.refutes_premise_P U hξ hδ v hvU hv_norm hv_supp

/-- Concrete hypothesis-free instantiation at `U = U_*` (`δ = 0`): the explicit 64-bucket
subspace on `GF(64) × GF(64)` has exact available count `4033`, exact isotropic second moment
`= ‖u‖^2`, erasure bound `<= (1/8) ‖u‖^2`, and strictly refutes Premise P (`< 1 / 4096`). -/
theorem concrete64_disproof_at_bucketSubspace
    (v : (GF64 × GF64) → Fin 9 → EuclideanSpace ℝ (GF64 × GF64))
    (hvU : ∀ J a, v J a ∈ concrete64BucketSystem.bucketSubspaceᗮ)
    (hv_norm : ∀ J a, ‖v J a‖ ≤ 1)
    (hv_supp : ∀ J a i, concrete64BucketSystem.erased i J a → (v J a).ofLp i = 0) :
    (∀ J a, (concrete64BucketSystem.available J a).card = 4033) ∧
    (∀ u ∈ concrete64BucketSystem.bucketSubspaceᗮ,
      ((Fintype.card (GF64 × GF64) : ℝ) * 9)⁻¹ *
        ∑ J : GF64 × GF64, ∑ a : Fin 9,
          (⟪Balanced64BucketSystem.randVec (L := 9)
            concrete64BucketSystem.bucketSubspace J a, u⟫) ^ 2 = ‖u‖ ^ 2) ∧
    (∀ i, ∀ u ∈ concrete64BucketSystem.bucketSubspaceᗮ,
      ((Fintype.card (GF64 × GF64) : ℝ) * 9)⁻¹ *
        ∑ J : GF64 × GF64, ∑ a : Fin 9,
          (if concrete64BucketSystem.erased i J a
           then (⟪Balanced64BucketSystem.randVec (L := 9)
             concrete64BucketSystem.bucketSubspace J a, u⟫) ^ 2 else 0) ≤
        (1 / 8 : ℝ) * ‖u‖ ^ 2) ∧
    (((Fintype.card (GF64 × GF64) : ℝ) * 9)⁻¹ *
      ∑ J : GF64 × GF64, ∑ a : Fin 9,
        (⟪Balanced64BucketSystem.randVec (L := 9)
          concrete64BucketSystem.bucketSubspace J a, v J a⟫) ^ 2 <
      1 / (Fintype.card (GF64 × GF64) : ℝ)) := by
  refine concrete64_unconditional_disproof_premise_P
    concrete64BucketSystem.bucketSubspace ?_ v hvU hv_norm hv_supp
  rw [sub_self, norm_zero, Fintype.card_prod, card_GF64]
  positivity

/-!
### Universal `C >= 1` Parameter and Balanced-Hash Markov Ledger (W19-01 Section 3)
-/

/-- Premise P ambient dimension `T(C) = 10^12 * (C + 1)^4`. -/
def premiseP_T (C : ℕ) : ℕ := 10 ^ 12 * (C + 1) ^ 4

/-- Premise P dimension budget `m(C) = 160000 * C^2`. -/
def premiseP_m (C : ℕ) : ℕ := 160000 * C ^ 2

/-- Bit-length parameter `b(C) = floor(log_2 T(C)) + 1`. -/
def premiseP_b (C : ℕ) : ℕ := Nat.log 2 (premiseP_T C) + 1

/-- Number of balanced 64-bucket partitions `L(C) = 8 * (2 * b(C) + 1)`. -/
def premiseP_L (C : ℕ) : ℕ := 8 * (2 * premiseP_b C + 1)

/-- Elementary induction bound `C + 1 <= 2^C` for all `C >= 1`. -/
lemma succ_le_two_pow (C : ℕ) (hC : 1 ≤ C) : C + 1 ≤ 2 ^ C := by
  induction C with
  | zero => omega
  | succ n ih =>
    cases n with
    | zero => norm_num
    | succ k =>
      have hih := ih (by omega)
      calc
        k + 1 + 1 + 1 ≤ (k + 1 + 1) + (k + 1 + 1) := by omega
        _ = 2 * (k + 1 + 1) := by ring
        _ ≤ 2 * 2 ^ (k + 1) := Nat.mul_le_mul_left 2 hih
        _ = 2 ^ (k + 1 + 1) := by ring

/-- Exact Markov exponential-moment inequality `2 * 71^8 < 8 * 64^8` certifying
`Pr(D_{ij} >= L / 8) < 2^(-L / 8)` in W19-01 Theorem 2. -/
theorem balanced64_markov_exponent_strict : 2 * 71 ^ 8 < 8 * 64 ^ 8 := by norm_num

/-- For every `T >= 64` divisible by `64`, the balanced single-partition collision probability
`(T / 64 - 1) / (T - 1)` is strictly less than `1 / 64`, and its 8th-power exponential Markov
factor `(1 + 7 * p_coll)^8 / 8` is strictly less than `1 / 2`. -/
theorem balanced64_pcoll_and_markov (T : ℕ) (h64 : 64 ∣ T) (hT : 64 ≤ T) :
    let p_coll : ℝ := ((T / 64 : ℕ) - 1 : ℝ) / ((T : ℝ) - 1)
    p_coll < 1 / 64 ∧ (1 + 7 * p_coll) ^ 8 / 8 < 1 / 2 := by
  intro p_coll
  obtain ⟨q, hq⟩ := h64
  have hq_pos : 1 ≤ q := by omega
  have hdiv : T / 64 = q := by
    rw [hq, Nat.mul_div_cancel_left q (by norm_num : 0 < 64)]
  have hT_gt1 : (0 : ℝ) < (T : ℝ) - 1 := by
    have : (64 : ℝ) ≤ (T : ℝ) := by exact_mod_cast hT
    linarith
  have hp_lt : p_coll < 1 / 64 := by
    dsimp [p_coll]
    rw [div_lt_div_iff₀ hT_gt1 (by norm_num : (0 : ℝ) < 64)]
    rw [hdiv, hq]
    push_cast
    linarith
  have hp_nn : 0 ≤ p_coll := by
    dsimp [p_coll]
    rw [hdiv]
    have : (1 : ℝ) ≤ (q : ℝ) := by exact_mod_cast hq_pos
    exact div_nonneg (by linarith) hT_gt1.le
  have hbase_lt : 1 + 7 * p_coll < 71 / 64 := by linarith
  have hbase_nn : 0 ≤ 1 + 7 * p_coll := by linarith
  have hpow_lt : (1 + 7 * p_coll) ^ 8 < (71 / 64 : ℝ) ^ 8 :=
    pow_lt_pow_left₀ hbase_lt hbase_nn (by norm_num)
  have h71 : (71 / 64 : ℝ) ^ 8 / 8 < 1 / 2 := by norm_num
  exact ⟨hp_lt, by linarith⟩

/-- Universal W19-01 Theorem 2 parameter suite for every positive integer `C >= 1`:
divisibility `64 ∣ T(C)`, union-bound margin `2 * T(C)^2 < 2^(L(C) / 8)`,
dimension budget `1 <= 64 * L(C) < m(C)`, and nonempty available `k`-subset margin
`m(C) + 1 < 63 * (T(C) / 64) + 1`. -/
theorem premise_P_param_suite_all_C (C : ℕ) (hC : 1 ≤ C) :
    64 ∣ premiseP_T C ∧
    2 * (premiseP_T C) ^ 2 < 2 ^ (premiseP_L C / 8) ∧
    1 ≤ 64 * premiseP_L C ∧
    64 * premiseP_L C < premiseP_m C ∧
    premiseP_m C + 1 < 63 * (premiseP_T C / 64) + 1 := by
  have hT_dvd : 64 ∣ premiseP_T C := by
    refine ⟨15625000000 * (C + 1) ^ 4, ?_⟩
    unfold premiseP_T
    ring
  have hT_pos : 0 < premiseP_T C := by
    unfold premiseP_T
    positivity
  have hT_lt_pow : premiseP_T C < 2 ^ (40 + 4 * C) := by
    have h10 : 10 ^ 12 < 2 ^ 40 := by norm_num
    have hC4 : (C + 1) ^ 4 ≤ (2 ^ C) ^ 4 := Nat.pow_le_pow_left (succ_le_two_pow C hC) 4
    have hC4_pos : 0 < (C + 1) ^ 4 := by positivity
    calc
      premiseP_T C = 10 ^ 12 * (C + 1) ^ 4 := rfl
      _ < 2 ^ 40 * (C + 1) ^ 4 := Nat.mul_lt_mul_of_pos_right h10 hC4_pos
      _ ≤ 2 ^ 40 * (2 ^ C) ^ 4 := Nat.mul_le_mul_left _ hC4
      _ = 2 ^ (40 + 4 * C) := by rw [← pow_mul, ← pow_add]; ring_nf
  have hb_le : premiseP_b C ≤ 40 + 4 * C := by
    unfold premiseP_b
    exact Nat.log_lt_of_lt_pow hT_pos.ne' hT_lt_pow
  have hT_lt_2b : premiseP_T C < 2 ^ premiseP_b C :=
    Nat.lt_pow_succ_log_self (by norm_num : 1 < 2) (premiseP_T C)
  have hunion : 2 * (premiseP_T C) ^ 2 < 2 ^ (premiseP_L C / 8) := by
    have hLdiv : premiseP_L C / 8 = 2 * premiseP_b C + 1 := by
      unfold premiseP_L
      exact Nat.mul_div_cancel_left _ (by norm_num : 0 < 8)
    rw [hLdiv]
    have hsq : (premiseP_T C) ^ 2 < (2 ^ premiseP_b C) ^ 2 :=
      Nat.pow_lt_pow_left hT_lt_2b (by norm_num)
    calc
      2 * (premiseP_T C) ^ 2 < 2 * (2 ^ premiseP_b C) ^ 2 :=
        Nat.mul_lt_mul_of_pos_left hsq (by norm_num)
      _ = 2 ^ (2 * premiseP_b C + 1) := by rw [← pow_mul, pow_succ']; ring_nf
  have h64L_pos : 1 ≤ 64 * premiseP_L C := by
    unfold premiseP_L
    omega
  have h64L_lt : 64 * premiseP_L C < premiseP_m C := by
    have h64L_le : 64 * premiseP_L C ≤ 41472 + 4096 * C := by
      unfold premiseP_L
      omega
    have hC_sq : C ≤ C ^ 2 := by nlinarith
    have h1_sq : 1 ≤ C ^ 2 := by nlinarith
    unfold premiseP_m
    nlinarith
  have havail : premiseP_m C + 1 < 63 * (premiseP_T C / 64) + 1 := by
    have hTdiv : premiseP_T C / 64 = 15625000000 * (C + 1) ^ 4 := by
      have : premiseP_T C = 64 * (15625000000 * (C + 1) ^ 4) := by
        unfold premiseP_T; ring
      rw [this, Nat.mul_div_cancel_left _ (by norm_num : 0 < 64)]
    rw [hTdiv]
    unfold premiseP_m
    nlinarith [sq_nonneg C]
  exact ⟨hT_dvd, hunion, h64L_pos, h64L_lt, havail⟩

/-!
## Section 2. `P = 49000` Cross-Family Inversion Theorem (W19-01 Sections 1 and 10)
-/

/-- The W18-01 / W19-01 `C`-threshold rank lower bound hypothesis (equation (1) of W19-01):
for all integers `R >= 10^250` and `K >= R^490000`, the approximate sign-rank satisfies
`r K > R^10 * K`. -/
structure CrossFamilyRankThreshold (r : ℕ → ℝ) : Prop where
  bound : ∀ R K : ℕ, 10 ^ 250 ≤ R → R ^ 490000 ≤ K → (R : ℝ) ^ 10 * (K : ℝ) < r K

/-- Bernoulli's inequality `(1 - z)^m >= 1 - m * z` for `0 <= z <= 1` and `m : ℕ`. -/
lemma bernoulli_one_sub {z : ℝ} (hz0 : 0 ≤ z) (hz1 : z ≤ 1) (m : ℕ) :
    1 - (m : ℝ) * z ≤ (1 - z) ^ m := by
  induction m with
  | zero => simp
  | succ k ih =>
    have h1z : 0 ≤ 1 - z := by linarith
    have hmul : (1 - (k : ℝ) * z) * (1 - z) ≤ (1 - z) ^ k * (1 - z) :=
      mul_le_mul_of_nonneg_right ih h1z
    rw [← pow_succ] at hmul
    push_cast
    nlinarith [mul_nonneg (Nat.cast_nonneg k) (mul_nonneg hz0 hz0)]

/-- Exact exponent comparison for `K >= 10^122500000`:
`(1/2) * K^(1 + 1/49000) > K^(1 + 1/50000)`. -/
theorem half_49000_gt_50000 (K : ℕ) (hK : (10 : ℝ) ^ (122500000 : ℕ) ≤ (K : ℝ)) :
    (1 / 2 : ℝ) * (K : ℝ) ^ (1 + 1 / 49000 : ℝ) > (K : ℝ) ^ (1 + 1 / 50000 : ℝ) := by
  have h10_pos : (0 : ℝ) < (10 : ℝ) ^ (122500000 : ℕ) := by positivity
  have hK_pos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le h10_pos hK
  have hexp : (1 + 1 / 49000 : ℝ) = (1 + 1 / 50000 : ℝ) + (1 / 2450000 : ℝ) := by norm_num
  rw [hexp, Real.rpow_add hK_pos]
  have hgap : (10 : ℝ) ^ (50 : ℕ) ≤ (K : ℝ) ^ (1 / 2450000 : ℝ) := by
    have hfac : (10 : ℝ) ^ (122500000 : ℕ) = ((10 : ℝ) ^ (50 : ℕ)) ^ (2450000 : ℕ) := by
      rw [← pow_mul, show 50 * 2450000 = 122500000 by norm_num]
    rw [hfac] at hK
    have hr := Real.rpow_le_rpow (by positivity) hK (by norm_num : (0 : ℝ) ≤ 1 / 2450000)
    have hlhs :
        (((10 : ℝ) ^ (50 : ℕ)) ^ (2450000 : ℕ)) ^ (1 / 2450000 : ℝ) = (10 : ℝ) ^ (50 : ℕ) := by
      rw [← Real.rpow_natCast ((10 : ℝ) ^ (50 : ℕ)) 2450000, ← Real.rpow_mul (by positivity),
        show ((2450000 : ℕ) : ℝ) * (1 / 2450000 : ℝ) = 1 by norm_num, Real.rpow_one]
    rwa [hlhs] at hr
  have h2_lt : (2 : ℝ) < (10 : ℝ) ^ (50 : ℕ) := by
    calc
      (2 : ℝ) < (10 : ℝ) ^ (1 : ℕ) := by norm_num
      _ ≤ (10 : ℝ) ^ (50 : ℕ) := pow_le_pow_right₀ (by norm_num) (by norm_num)
  have hK50_pos : (0 : ℝ) < (K : ℝ) ^ (1 + 1 / 50000 : ℝ) := Real.rpow_pos_of_pos hK_pos _
  have hfactor : (1 : ℝ) < (1 / 2 : ℝ) * (K : ℝ) ^ (1 / 2450000 : ℝ) := by
    have h2_lt_K : (2 : ℝ) < (K : ℝ) ^ (1 / 2450000 : ℝ) := lt_of_lt_of_le h2_lt hgap
    linarith only [h2_lt_K]
  calc
    (1 / 2 : ℝ) * ((K : ℝ) ^ (1 + 1 / 50000 : ℝ) * (K : ℝ) ^ (1 / 2450000 : ℝ))
      = (K : ℝ) ^ (1 + 1 / 50000 : ℝ) * ((1 / 2 : ℝ) * (K : ℝ) ^ (1 / 2450000 : ℝ)) := by ring
    _ > (K : ℝ) ^ (1 + 1 / 50000 : ℝ) * 1 := mul_lt_mul_of_pos_left hfactor hK50_pos
    _ = (K : ℝ) ^ (1 + 1 / 50000 : ℝ) := mul_one _

/-- Floor-inversion theorem (W19-01 Theorem 1, (1) implies (2)):
from `CrossFamilyRankThreshold r`, every `K >= 10^122500000` satisfies both
`r K > (1/2) * K^(1 + 1/49000)` and `r K > K^(1 + 1/50000)`. -/
theorem cross_family_inversion_49000 {r : ℕ → ℝ} (h : CrossFamilyRankThreshold r)
    (K : ℕ) (hK : (10 : ℝ) ^ (122500000 : ℕ) ≤ (K : ℝ)) :
    (1 / 2 : ℝ) * (K : ℝ) ^ (1 + 1 / 49000 : ℝ) < r K ∧
    (K : ℝ) ^ (1 + 1 / 50000 : ℝ) < r K := by
  have h10_pos : (0 : ℝ) < (10 : ℝ) ^ (122500000 : ℕ) := by positivity
  have hK_pos : (0 : ℝ) < (K : ℝ) := lt_of_lt_of_le h10_pos hK
  set y : ℝ := (K : ℝ) ^ (1 / 490000 : ℝ)
  have hy_pos : 0 < y := Real.rpow_pos_of_pos hK_pos _
  have hy_ge_10_250 : (10 : ℝ) ^ (250 : ℕ) ≤ y := by
    have hfac : (10 : ℝ) ^ (122500000 : ℕ) = ((10 : ℝ) ^ (250 : ℕ)) ^ (490000 : ℕ) := by
      rw [← pow_mul, show 250 * 490000 = 122500000 by norm_num]
    rw [hfac] at hK
    have hr := Real.rpow_le_rpow (by positivity) hK (by norm_num : (0 : ℝ) ≤ 1 / 490000)
    have hlhs :
        (((10 : ℝ) ^ (250 : ℕ)) ^ (490000 : ℕ)) ^ (1 / 490000 : ℝ) = (10 : ℝ) ^ (250 : ℕ) := by
      rw [← Real.rpow_natCast ((10 : ℝ) ^ (250 : ℕ)) 490000, ← Real.rpow_mul (by positivity),
        show ((490000 : ℕ) : ℝ) * (1 / 490000 : ℝ) = 1 by norm_num, Real.rpow_one]
    rwa [hlhs] at hr
  set R : ℕ := Nat.floor y
  have hR_ge : 10 ^ 250 ≤ R := by
    refine Nat.le_floor ?_
    exact_mod_cast hy_ge_10_250
  have hR_pow_le : R ^ 490000 ≤ K := by
    have hR_le_y : (R : ℝ) ≤ y := Nat.floor_le hy_pos.le
    have hpow_le : (R : ℝ) ^ (490000 : ℕ) ≤ y ^ (490000 : ℕ) :=
      pow_le_pow_left₀ (Nat.cast_nonneg R) hR_le_y 490000
    have hy_pow : y ^ (490000 : ℕ) = (K : ℝ) := by
      dsimp [y]
      rw [← Real.rpow_natCast ((K : ℝ) ^ (1 / 490000 : ℝ)) 490000,
        ← Real.rpow_mul hK_pos.le,
        show (1 / 490000 : ℝ) * ((490000 : ℕ) : ℝ) = 1 by norm_num, Real.rpow_one]
    rw [hy_pow] at hpow_le
    exact_mod_cast hpow_le
  have hr_gt : (R : ℝ) ^ 10 * (K : ℝ) < r K := h.bound R K hR_ge hR_pow_le
  have hy_ge_100 : (100 : ℝ) ≤ y := by
    have h100 : (10 : ℝ) ^ (2 : ℕ) ≤ (10 : ℝ) ^ (250 : ℕ) :=
      pow_le_pow_right₀ (by norm_num) (by norm_num)
    exact le_trans (le_trans (by norm_num) h100) hy_ge_10_250
  have hR_gt : y * (1 - 1 / y) < (R : ℝ) := by
    have hsub : y - 1 < (R : ℝ) := Nat.sub_one_lt_floor y
    have heq : y * (1 - 1 / y) = y - 1 := by field_simp [hy_pos.ne']
    rwa [heq]
  have h1y_pos : 0 < 1 - 1 / y := by
    have hinv : 1 / y ≤ 1 / 100 := one_div_le_one_div_of_le (by norm_num) hy_ge_100
    linarith only [hinv]
  have hbern : (1 / 2 : ℝ) ≤ (1 - 1 / y) ^ 10 := by
    have hinv : 1 / y ≤ 1 / 100 := one_div_le_one_div_of_le (by norm_num) hy_ge_100
    have h1 : 1 - (10 : ℝ) * (1 / y) ≤ (1 - 1 / y) ^ 10 :=
      bernoulli_one_sub (by positivity) (by linarith only [hinv]) 10
    have h2 : 10 * (1 / y) ≤ 10 * (1 / 100 : ℝ) :=
      mul_le_mul_of_nonneg_left hinv (by norm_num)
    linarith only [h1, h2]
  have hR10_gt : (1 / 2 : ℝ) * y ^ 10 < (R : ℝ) ^ 10 := by
    have hpow : (y * (1 - 1 / y)) ^ 10 < (R : ℝ) ^ 10 :=
      pow_lt_pow_left₀ hR_gt (mul_nonneg hy_pos.le h1y_pos.le) (by norm_num)
    rw [mul_pow] at hpow
    have hy10_nn : 0 ≤ y ^ 10 := by positivity
    have hhalf : (1 / 2 : ℝ) * y ^ 10 ≤ y ^ 10 * (1 - 1 / y) ^ 10 := by
      nlinarith only [hy10_nn, hbern]
    linarith only [hpow, hhalf]
  have hy10K : y ^ 10 * (K : ℝ) = (K : ℝ) ^ (1 + 1 / 49000 : ℝ) := by
    dsimp [y]
    rw [← Real.rpow_natCast ((K : ℝ) ^ (1 / 490000 : ℝ)) 10, ← Real.rpow_mul hK_pos.le]
    have hK1 : (K : ℝ) = (K : ℝ) ^ (1 : ℝ) := (Real.rpow_one (K : ℝ)).symm
    conv_lhs => rhs; rw [hK1]
    rw [← Real.rpow_add hK_pos]
    congr 1
    norm_num
  have h49 : (1 / 2 : ℝ) * (K : ℝ) ^ (1 + 1 / 49000 : ℝ) < r K := by
    calc
      (1 / 2 : ℝ) * (K : ℝ) ^ (1 + 1 / 49000 : ℝ)
        = ((1 / 2 : ℝ) * y ^ 10) * (K : ℝ) := by rw [← hy10K]; ring
      _ < (R : ℝ) ^ 10 * (K : ℝ) := mul_lt_mul_of_pos_right hR10_gt hK_pos
      _ < r K := hr_gt
  exact ⟨h49, lt_trans (half_49000_gt_50000 K hK) h49⟩

/-- Necessity of the `1/2` factor at exponent `1 + 1/49000` (W19-01 Section 1 and NC4):
for every integer `R >= 1`, at `K = (R + 1)^490000 - 1`, `R = floor(K^(1/490000))` yet
`R^10 < K^(1/49000)` strictly. -/
theorem floor_inversion_half_factor_necessary (R : ℕ) (hR : 1 ≤ R) :
    let K : ℕ := (R + 1) ^ 490000 - 1
    R ^ 490000 < K ∧ (R : ℝ) ^ 10 < (K : ℝ) ^ (1 / 49000 : ℝ) := by
  intro K
  have hgen : ∀ n : ℕ, 2 ≤ n → R ^ n + 1 < (R + 1) ^ n := by
    intro n hn
    induction n with
    | zero => omega
    | succ m ih =>
      cases m with
      | zero => omega
      | succ j =>
        cases j with
        | zero =>
          change R ^ 2 + 1 < (R + 1) ^ 2
          nlinarith
        | succ t =>
          have hih : R ^ (t + 2) + 1 < (R + 1) ^ (t + 2) := ih (by omega)
          have hmul : (R ^ (t + 2) + 1) * (R + 1) ≤ (R + 1) ^ (t + 2) * (R + 1) :=
            Nat.mul_le_mul_right (R + 1) hih.le
          have hstrict : R ^ (t + 3) + 1 < (R ^ (t + 2) + 1) * (R + 1) := by
            have hpos : 0 < R ^ (t + 2) := Nat.pow_pos (by omega)
            rw [pow_succ]
            nlinarith
          calc
            R ^ (t + 3) + 1 < (R ^ (t + 2) + 1) * (R + 1) := hstrict
            _ ≤ (R + 1) ^ (t + 2) * (R + 1) := hmul
            _ = (R + 1) ^ (t + 3) := by rw [← pow_succ]
  have hstep : R ^ 490000 + 1 < (R + 1) ^ 490000 := hgen 490000 (by norm_num)
  have hRK : R ^ 490000 < K := Nat.lt_sub_of_add_lt hstep
  have hRK_real : ((R : ℝ) ^ 10) ^ (49000 : ℕ) < (K : ℝ) := by
    rw [← pow_mul, show 10 * 49000 = 490000 by norm_num]
    exact_mod_cast hRK
  have hlt : (R : ℝ) ^ 10 < (K : ℝ) ^ (1 / 49000 : ℝ) := by
    have hr := Real.rpow_lt_rpow (by positivity) hRK_real (by norm_num : (0 : ℝ) < 1 / 49000)
    have hlhs : (((R : ℝ) ^ 10) ^ (49000 : ℕ)) ^ (1 / 49000 : ℝ) = (R : ℝ) ^ 10 := by
      rw [← Real.rpow_natCast ((R : ℝ) ^ 10) 49000, ← Real.rpow_mul (by positivity),
        show ((49000 : ℕ) : ℝ) * (1 / 49000 : ℝ) = 1 by norm_num, Real.rpow_one]
    rwa [hlhs] at hr
  exact ⟨hRK, hlt⟩

/-- Section 10 `n = k` power-counting invariance ledger (W19-01 Section 10):
changing `n` alone without modifying Lemmas 7 and 8 leaves the two logarithmic mass budgets
fixed at `K / C^8` and `K / C^18`, with exponent tuple `(6, 4, -8, 14, -18)`. -/
theorem nk_power_counting_invariance :
    let e_M : ℤ := 1
    let e_k : ℤ := 2
    let e_tau : ℤ := -e_k
    let e_dimF : ℤ := 2 * e_M - 2 * e_tau
    let e_c1 : ℤ := 2 * e_M - e_tau
    let e_budget1 : ℤ := 2 * e_tau - e_c1
    let e_c2 : ℤ := e_dimF - e_budget1
    let e_budget2 : ℤ := (-2 * e_k) - e_c2
    (e_dimF, e_c1, e_budget1, e_c2, e_budget2) = (6, 4, -8, 14, -18) := by
  decide

/-!
## Section 3. Crofton Masked Inequality Framework (Theorems 3A, 3B, Generalized 3B)
-/

/-- An `s`-summand rank-pair profile `(R_i, S_i)` of a real decomposition `C_X = ∑ V_i`
with matrix size `N` and certified sign-rank lower bound `J`. -/
structure CroftonProfile (s : ℕ) where
  N : ℕ
  J : ℕ
  R : Fin s → ℕ
  S : Fin s → ℝ
  hR_pos : ∀ i, 0 < R i
  hS_nn : ∀ i, 0 ≤ S i
  total_R : J ≤ ∑ i : Fin s, R i
  total_S : (N : ℝ) ^ 2 ≤ ∑ i : Fin s, S i

/-- The Crofton cost `A_sum = ∑_{i=1}^s sqrt(R_i * S_i)`. -/
noncomputable def CroftonProfile.A_sum {s : ℕ} (P : CroftonProfile s) : ℝ :=
  ∑ i : Fin s, Real.sqrt ((P.R i : ℝ) * P.S i)

/-- A linear compression line `L(d) <= ∑_i min(S_i, d * R_i)` produced by the Crofton mask
framework (Theorems 3A and 3B). -/
structure CompressionLine where
  d : ℝ
  bill : ℝ
  hd_nn : 0 ≤ d

/-- A Crofton profile satisfies a compression line `(d, bill)` when `bill <= ∑ min(S_i, d * R_i)`. -/
def CroftonProfile.satisfiesLine {s : ℕ} (P : CroftonProfile s) (L : CompressionLine) : Prop :=
  L.bill ≤ ∑ i : Fin s, min (P.S i) (L.d * (P.R i : ℝ))

/-- Exact `s = 1` Crofton lower bound: every single-summand profile satisfies
`A_sum >= sqrt(J * N^2)`. -/
theorem crofton_one_summand_lower_bound (P : CroftonProfile 1) :
    Real.sqrt ((P.J : ℝ) * (P.N : ℝ) ^ 2) ≤ P.A_sum := by
  unfold CroftonProfile.A_sum
  rw [Fin.sum_univ_one]
  have hR : (P.J : ℝ) ≤ (P.R 0 : ℝ) := by
    have := P.total_R
    rw [Fin.sum_univ_one] at this
    exact_mod_cast this
  have hS : (P.N : ℝ) ^ 2 ≤ P.S 0 := by
    have := P.total_S
    rwa [Fin.sum_univ_one] at this
  exact Real.sqrt_le_sqrt (mul_le_mul hR hS (sq_nonneg _) (Nat.cast_nonneg _))

/-- Fundamental linear-mask tail inequality: any compression line `(d, bill)` bounds every suffix
sum `∑_{i ∉ I} S_i >= bill - d * (∑_{i ∈ I} R_i)`. -/
theorem compression_line_tail_lower_bound {s : ℕ} (P : CroftonProfile s) (L : CompressionLine)
    (hL : P.satisfiesLine L) (I : Finset (Fin s)) :
    L.bill - L.d * (∑ i ∈ I, (P.R i : ℝ)) ≤ ∑ i ∈ Iᶜ, P.S i := by
  have hsplit :
      (∑ i : Fin s, min (P.S i) (L.d * (P.R i : ℝ))) =
      (∑ i ∈ I, min (P.S i) (L.d * (P.R i : ℝ))) +
      (∑ i ∈ Iᶜ, min (P.S i) (L.d * (P.R i : ℝ))) :=
    (Finset.sum_add_sum_compl I _).symm
  have h1 : ∑ i ∈ I, min (P.S i) (L.d * (P.R i : ℝ)) ≤ L.d * ∑ i ∈ I, (P.R i : ℝ) := by
    rw [Finset.mul_sum]
    exact Finset.sum_le_sum fun i _ => min_le_right _ _
  have h2 : ∑ i ∈ Iᶜ, min (P.S i) (L.d * (P.R i : ℝ)) ≤ ∑ i ∈ Iᶜ, P.S i :=
    Finset.sum_le_sum fun i _ => min_le_left _ _
  have hbill := hL
  unfold CroftonProfile.satisfiesLine at hbill
  linarith

/-- Exact joint concavity of `(u, v) ↦ sqrt(u * v)` on `u, v >= 0`, proved by Cauchy-Schwarz
(the analytic core of `CONCAVE_VERTEX_EXACT` in W19-06 and W20-06 Section 8). -/
theorem sqrt_mul_concave {u₁ v₁ u₂ v₂ t : ℝ}
    (hu₁ : 0 ≤ u₁) (hv₁ : 0 ≤ v₁) (hu₂ : 0 ≤ u₂) (hv₂ : 0 ≤ v₂)
    (ht0 : 0 ≤ t) (ht1 : t ≤ 1) :
    (1 - t) * Real.sqrt (u₁ * v₁) + t * Real.sqrt (u₂ * v₂) ≤
      Real.sqrt (((1 - t) * u₁ + t * u₂) * ((1 - t) * v₁ + t * v₂)) := by
  have h1t : 0 ≤ 1 - t := by linarith
  have hlhs_nn : 0 ≤ (1 - t) * Real.sqrt (u₁ * v₁) + t * Real.sqrt (u₂ * v₂) := by positivity
  have hrhs_nn : 0 ≤ ((1 - t) * u₁ + t * u₂) * ((1 - t) * v₁ + t * v₂) := by positivity
  have hsq :
      ((1 - t) * Real.sqrt (u₁ * v₁) + t * Real.sqrt (u₂ * v₂)) ^ 2 ≤
      ((1 - t) * u₁ + t * u₂) * ((1 - t) * v₁ + t * v₂) := by
    have hcross :
        2 * Real.sqrt (u₁ * v₁) * Real.sqrt (u₂ * v₂) ≤ u₁ * v₂ + u₂ * v₁ := by
      have ha : 0 ≤ u₁ * v₂ := mul_nonneg hu₁ hv₂
      have hb : 0 ≤ u₂ * v₁ := mul_nonneg hu₂ hv₁
      have hprod :
          Real.sqrt (u₁ * v₁) * Real.sqrt (u₂ * v₂) =
          Real.sqrt (u₁ * v₂) * Real.sqrt (u₂ * v₁) := by
        rw [← Real.sqrt_mul (mul_nonneg hu₁ hv₁), ← Real.sqrt_mul ha]
        congr 1
        ring
      rw [mul_assoc, hprod]
      nlinarith [sq_nonneg (Real.sqrt (u₁ * v₂) - Real.sqrt (u₂ * v₁)),
        Real.sq_sqrt ha, Real.sq_sqrt hb]
    have hdiff :
        ((1 - t) * u₁ + t * u₂) * ((1 - t) * v₁ + t * v₂) -
        ((1 - t) * Real.sqrt (u₁ * v₁) + t * Real.sqrt (u₂ * v₂)) ^ 2 =
        (1 - t) * t * (u₁ * v₂ + u₂ * v₁ - 2 * Real.sqrt (u₁ * v₁) * Real.sqrt (u₂ * v₂)) := by
      have hs1 : Real.sqrt (u₁ * v₁) ^ 2 = u₁ * v₁ := Real.sq_sqrt (mul_nonneg hu₁ hv₁)
      have hs2 : Real.sqrt (u₂ * v₂) ^ 2 = u₂ * v₂ := Real.sq_sqrt (mul_nonneg hu₂ hv₂)
      calc
        ((1 - t) * u₁ + t * u₂) * ((1 - t) * v₁ + t * v₂) -
          ((1 - t) * Real.sqrt (u₁ * v₁) + t * Real.sqrt (u₂ * v₂)) ^ 2
          = (1 - t) ^ 2 * (u₁ * v₁ - Real.sqrt (u₁ * v₁) ^ 2) +
            t ^ 2 * (u₂ * v₂ - Real.sqrt (u₂ * v₂) ^ 2) +
            (1 - t) * t * (u₁ * v₂ + u₂ * v₁ - 2 * Real.sqrt (u₁ * v₁) * Real.sqrt (u₂ * v₂)) := by
            ring
        _ = (1 - t) * t * (u₁ * v₂ + u₂ * v₁ - 2 * Real.sqrt (u₁ * v₁) * Real.sqrt (u₂ * v₂)) := by
            rw [hs1, hs2]; ring
    nlinarith [mul_nonneg h1t ht0]
  calc
    (1 - t) * Real.sqrt (u₁ * v₁) + t * Real.sqrt (u₂ * v₂)
      = Real.sqrt (((1 - t) * Real.sqrt (u₁ * v₁) + t * Real.sqrt (u₂ * v₂)) ^ 2) :=
        (Real.sqrt_sq hlhs_nn).symm
    _ ≤ Real.sqrt (((1 - t) * u₁ + t * u₂) * ((1 - t) * v₁ + t * v₂)) :=
        Real.sqrt_le_sqrt hsq

/-- Exact bivariate degree-`(2, 2)` Bernstein polynomial lower bound on `[0, 1]^2`
(the exact algebraic certificate behind `BERNSTEIN_POLY_CERT` in W20-06 Section 8). -/
theorem bernstein22_bilinear_lower_bound
    (L00 L01 L10 L11 M00 M01 M10 M11 m u v : ℝ)
    (hu0 : 0 ≤ u) (hu1 : u ≤ 1) (hv0 : 0 ≤ v) (hv1 : v ≤ 1)
    (hc00 : m ≤ L00 * M00)
    (hc01 : m ≤ (L00 * M01 + L01 * M00) / 2)
    (hc02 : m ≤ L01 * M01)
    (hc10 : m ≤ (L00 * M10 + L10 * M00) / 2)
    (hc11 : m ≤ (L00 * M11 + L01 * M10 + L10 * M01 + L11 * M00) / 4)
    (hc12 : m ≤ (L01 * M11 + L11 * M01) / 2)
    (hc20 : m ≤ L10 * M10)
    (hc21 : m ≤ (L10 * M11 + L11 * M10) / 2)
    (hc22 : m ≤ L11 * M11) :
    m ≤ ((1 - u) * (1 - v) * L00 + (1 - u) * v * L01 + u * (1 - v) * L10 + u * v * L11) *
        ((1 - u) * (1 - v) * M00 + (1 - u) * v * M01 + u * (1 - v) * M10 + u * v * M11) := by
  set b0u := (1 - u) ^ 2
  set b1u := 2 * u * (1 - u)
  set b2u := u ^ 2
  set b0v := (1 - v) ^ 2
  set b1v := 2 * v * (1 - v)
  set b2v := v ^ 2
  have hb0u : 0 ≤ b0u := sq_nonneg _
  have hb1u : 0 ≤ b1u := by nlinarith
  have hb2u : 0 ≤ b2u := sq_nonneg _
  have hb0v : 0 ≤ b0v := sq_nonneg _
  have hb1v : 0 ≤ b1v := by nlinarith
  have hb2v : 0 ≤ b2v := sq_nonneg _
  have hpu : (b0u + b1u + b2u) * (b0v + b1v + b2v) = 1 := by
    dsimp [b0u, b1u, b2u, b0v, b1v, b2v]; ring
  have hexpand :
      ((1 - u) * (1 - v) * L00 + (1 - u) * v * L01 + u * (1 - v) * L10 + u * v * L11) *
      ((1 - u) * (1 - v) * M00 + (1 - u) * v * M01 + u * (1 - v) * M10 + u * v * M11) =
      b0u * b0v * (L00 * M00) +
      b0u * b1v * ((L00 * M01 + L01 * M00) / 2) +
      b0u * b2v * (L01 * M01) +
      b1u * b0v * ((L00 * M10 + L10 * M00) / 2) +
      b1u * b1v * ((L00 * M11 + L01 * M10 + L10 * M01 + L11 * M00) / 4) +
      b1u * b2v * ((L01 * M11 + L11 * M01) / 2) +
      b2u * b0v * (L10 * M10) +
      b2u * b1v * ((L10 * M11 + L11 * M10) / 2) +
      b2u * b2v * (L11 * M11) := by
    dsimp [b0u, b1u, b2u, b0v, b1v, b2v]; ring
  rw [hexpand]
  have hm_eq :
      m =
      b0u * b0v * m + b0u * b1v * m + b0u * b2v * m +
      b1u * b0v * m + b1u * b1v * m + b1u * b2v * m +
      b2u * b0v * m + b2u * b1v * m + b2u * b2v * m := by
    calc
      m = (b0u + b1u + b2u) * (b0v + b1v + b2v) * m := by rw [hpu, one_mul]
      _ = _ := by ring
  rw [hm_eq]
  have h00 := mul_le_mul_of_nonneg_left hc00 (mul_nonneg hb0u hb0v)
  have h01 := mul_le_mul_of_nonneg_left hc01 (mul_nonneg hb0u hb1v)
  have h02 := mul_le_mul_of_nonneg_left hc02 (mul_nonneg hb0u hb2v)
  have h10 := mul_le_mul_of_nonneg_left hc10 (mul_nonneg hb1u hb0v)
  have h11 := mul_le_mul_of_nonneg_left hc11 (mul_nonneg hb1u hb1v)
  have h12 := mul_le_mul_of_nonneg_left hc12 (mul_nonneg hb1u hb2v)
  have h20 := mul_le_mul_of_nonneg_left hc20 (mul_nonneg hb2u hb0v)
  have h21 := mul_le_mul_of_nonneg_left hc21 (mul_nonneg hb2u hb1v)
  have h22 := mul_le_mul_of_nonneg_left hc22 (mul_nonneg hb2u hb2v)
  linarith only [h00, h01, h02, h10, h11, h12, h20, h21, h22]

/-- Exact ordered two-summand Crofton tail lower bound:
for any `R₁ > 0`, `R₂ >= b >= 0`, `S₁ + S₂ >= M`, `S₂ >= B` (with `0 <= B <= M`),
and ratio ordering `S₁ / R₁ >= S₂ / R₂` (i.e. `R₂ * S₁ >= R₁ * S₂`),
we have `sqrt(R₁ * S₁) + sqrt(R₂ * S₂) >= sqrt(R₁ * (M - B)) + sqrt(b * B)`. -/
theorem crofton_two_summand_tail_bound {R₁ R₂ b M B S₁ S₂ : ℝ}
    (hR₁ : 0 < R₁) (hb : 0 ≤ b) (hR₂b : b ≤ R₂) (hR₂ : 0 < R₂)
    (hB0 : 0 ≤ B) (hBM : B ≤ M) (hS₂B : B ≤ S₂)
    (htot : M ≤ S₁ + S₂) (hord : R₁ * S₂ ≤ R₂ * S₁) :
    Real.sqrt (R₁ * (M - B)) + Real.sqrt (b * B) ≤
      Real.sqrt (R₁ * S₁) + Real.sqrt (R₂ * S₂) := by
  have hM0 : 0 ≤ M := le_trans hB0 hBM
  have hstep1 :
      Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₂ * B) ≤
      Real.sqrt (R₁ * S₁) + Real.sqrt (R₂ * S₂) := by
    by_cases hcase : S₂ ≤ R₂ * M / (R₁ + R₂)
    · have hS₂M : S₂ ≤ M := by
        have hpos : 0 < R₁ + R₂ := by linarith
        have hle : R₂ * M ≤ M * (R₁ + R₂) := by nlinarith
        exact le_trans hcase ((div_le_iff₀ hpos).mpr hle)
      have hord_tight : R₁ * S₂ ≤ R₂ * (M - S₂) := by
        have hpos : 0 < R₁ + R₂ := by linarith
        have := (le_div_iff₀ hpos).mp hcase
        linarith
      have hmono :
          Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₂ * B) ≤
          Real.sqrt (R₁ * (M - S₂)) + Real.sqrt (R₂ * S₂) := by
        have hdiff_s : 0 ≤ S₂ - B := by linarith
        by_cases h0 : S₂ = B
        · subst h0; exact le_rfl
        · have hpos_d : 0 < S₂ - B := lt_of_le_of_ne hdiff_s (Ne.symm (sub_ne_zero.mpr h0))
          have hA_pos : 0 < Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂)) := by
            have : 0 < R₁ * (M - B) := by nlinarith
            linarith [Real.sqrt_pos.mpr this, Real.sqrt_nonneg (R₁ * (M - S₂))]
          have hB_pos : 0 < Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B) := by
            have : 0 < R₂ * S₂ := by nlinarith
            linarith [Real.sqrt_pos.mpr this, Real.sqrt_nonneg (R₂ * B)]
          have hid1 :
              (Real.sqrt (R₂ * S₂) - Real.sqrt (R₂ * B)) *
                (Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B)) = R₂ * (S₂ - B) := by
            nlinarith [Real.sq_sqrt (mul_nonneg hR₂.le (le_trans hB0 hS₂B)),
              Real.sq_sqrt (mul_nonneg hR₂.le hB0)]
          have hid2 :
              (Real.sqrt (R₁ * (M - B)) - Real.sqrt (R₁ * (M - S₂))) *
                (Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂))) = R₁ * (S₂ - B) := by
            nlinarith [Real.sq_sqrt (mul_nonneg hR₁.le (sub_nonneg.mpr hBM)),
              Real.sq_sqrt (mul_nonneg hR₁.le (sub_nonneg.mpr hS₂M))]
          have hcmp1 : R₁ * Real.sqrt (R₂ * S₂) ≤ R₂ * Real.sqrt (R₁ * (M - S₂)) := by
            have hsq : (R₁ * Real.sqrt (R₂ * S₂)) ^ 2 ≤ (R₂ * Real.sqrt (R₁ * (M - S₂))) ^ 2 := by
              rw [mul_pow, mul_pow,
                Real.sq_sqrt (mul_nonneg hR₂.le (le_trans hB0 hS₂B)),
                Real.sq_sqrt (mul_nonneg hR₁.le (sub_nonneg.mpr hS₂M))]
              have hmul := mul_le_mul_of_nonneg_left hord_tight (mul_nonneg hR₁.le hR₂.le)
              linarith
            have ha_nn : 0 ≤ R₁ * Real.sqrt (R₂ * S₂) := mul_nonneg hR₁.le (Real.sqrt_nonneg _)
            have hb_nn : 0 ≤ R₂ * Real.sqrt (R₁ * (M - S₂)) := mul_nonneg hR₂.le (Real.sqrt_nonneg _)
            nlinarith
          have hcmp2 : R₁ * Real.sqrt (R₂ * B) ≤ R₂ * Real.sqrt (R₁ * (M - B)) := by
            have hord_B : R₁ * B ≤ R₂ * (M - B) := by
              have h1 : R₁ * B ≤ R₁ * S₂ := mul_le_mul_of_nonneg_left hS₂B hR₁.le
              have h2 : R₂ * (M - S₂) ≤ R₂ * (M - B) := mul_le_mul_of_nonneg_left (by linarith) hR₂.le
              linarith
            have hsq : (R₁ * Real.sqrt (R₂ * B)) ^ 2 ≤ (R₂ * Real.sqrt (R₁ * (M - B))) ^ 2 := by
              rw [mul_pow, mul_pow,
                Real.sq_sqrt (mul_nonneg hR₂.le hB0),
                Real.sq_sqrt (mul_nonneg hR₁.le (sub_nonneg.mpr hBM))]
              have hmul := mul_le_mul_of_nonneg_left hord_B (mul_nonneg hR₁.le hR₂.le)
              linarith
            have ha_nn : 0 ≤ R₁ * Real.sqrt (R₂ * B) := mul_nonneg hR₁.le (Real.sqrt_nonneg _)
            have hb_nn : 0 ≤ R₂ * Real.sqrt (R₁ * (M - B)) := mul_nonneg hR₂.le (Real.sqrt_nonneg _)
            nlinarith
          have hcross :
              R₁ * (S₂ - B) * (Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B)) ≤
              R₂ * (S₂ - B) * (Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂))) := by
            nlinarith
          have hprod :
              (Real.sqrt (R₁ * (M - B)) - Real.sqrt (R₁ * (M - S₂))) *
                ((Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂))) *
                 (Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B))) ≤
              (Real.sqrt (R₂ * S₂) - Real.sqrt (R₂ * B)) *
                ((Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂))) *
                 (Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B))) := by
            calc
              (Real.sqrt (R₁ * (M - B)) - Real.sqrt (R₁ * (M - S₂))) *
                ((Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂))) *
                 (Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B)))
                = R₁ * (S₂ - B) * (Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B)) := by
                  rw [← mul_assoc, hid2]
              _ ≤ R₂ * (S₂ - B) * (Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂))) := hcross
              _ = (Real.sqrt (R₂ * S₂) - Real.sqrt (R₂ * B)) *
                    ((Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂))) *
                     (Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B))) := by
                  nlinarith [hid1]
          have hden_pos :
              0 < (Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₁ * (M - S₂))) *
                  (Real.sqrt (R₂ * S₂) + Real.sqrt (R₂ * B)) := mul_pos hA_pos hB_pos
          linarith [le_of_mul_le_mul_right hprod hden_pos]
      have hS₁_ge : M - S₂ ≤ S₁ := by linarith
      exact le_trans hmono
        (add_le_add (Real.sqrt_le_sqrt (mul_le_mul_of_nonneg_left hS₁_ge hR₁.le)) le_rfl)
    · push Not at hcase
      have hpos : 0 < R₁ + R₂ := by linarith
      have hS₂_gt : R₂ * M / (R₁ + R₂) ≤ S₂ := hcase.le
      have hS₁_gt : R₁ * M / (R₁ + R₂) ≤ S₁ := by
        have h1 : R₁ * (R₂ * M / (R₁ + R₂)) ≤ R₂ * S₁ :=
          le_trans (mul_le_mul_of_nonneg_left hS₂_gt hR₁.le) hord
        have h2 : R₂ * (R₁ * M / (R₁ + R₂)) ≤ R₂ * S₁ := by
          have : R₁ * (R₂ * M / (R₁ + R₂)) = R₂ * (R₁ * M / (R₁ + R₂)) := by ring
          rwa [this] at h1
        exact le_of_mul_le_mul_left h2 hR₂
      have hcs :
          Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₂ * B) ≤ Real.sqrt ((R₁ + R₂) * M) := by
        have hsq : (Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₂ * B)) ^ 2 ≤ (R₁ + R₂) * M := by
          have hprod :
              Real.sqrt (R₁ * (M - B)) * Real.sqrt (R₂ * B) =
              Real.sqrt (R₁ * B) * Real.sqrt (R₂ * (M - B)) := by
            rw [← Real.sqrt_mul (mul_nonneg hR₁.le (sub_nonneg.mpr hBM)),
              ← Real.sqrt_mul (mul_nonneg hR₁.le hB0)]
            congr 1; ring
          nlinarith [sq_nonneg (Real.sqrt (R₁ * B) - Real.sqrt (R₂ * (M - B))),
            Real.sq_sqrt (mul_nonneg hR₁.le (sub_nonneg.mpr hBM)),
            Real.sq_sqrt (mul_nonneg hR₂.le hB0),
            Real.sq_sqrt (mul_nonneg hR₁.le hB0),
            Real.sq_sqrt (mul_nonneg hR₂.le (sub_nonneg.mpr hBM)), hprod]
        calc
          Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₂ * B)
            = Real.sqrt ((Real.sqrt (R₁ * (M - B)) + Real.sqrt (R₂ * B)) ^ 2) :=
              (Real.sqrt_sq (by positivity)).symm
          _ ≤ Real.sqrt ((R₁ + R₂) * M) := Real.sqrt_le_sqrt hsq
      have hsum_ge :
          Real.sqrt ((R₁ + R₂) * M) ≤ Real.sqrt (R₁ * S₁) + Real.sqrt (R₂ * S₂) := by
        have h1 : R₁ * Real.sqrt (M / (R₁ + R₂)) ≤ Real.sqrt (R₁ * S₁) := by
          have hl : R₁ * Real.sqrt (M / (R₁ + R₂)) = Real.sqrt (R₁ ^ 2 * (M / (R₁ + R₂))) := by
            rw [Real.sqrt_mul (sq_nonneg R₁), Real.sqrt_sq hR₁.le]
          rw [hl]
          refine Real.sqrt_le_sqrt ?_
          calc
            R₁ ^ 2 * (M / (R₁ + R₂)) = R₁ * (R₁ * M / (R₁ + R₂)) := by ring
            _ ≤ R₁ * S₁ := mul_le_mul_of_nonneg_left hS₁_gt hR₁.le
        have h2 : R₂ * Real.sqrt (M / (R₁ + R₂)) ≤ Real.sqrt (R₂ * S₂) := by
          have hl : R₂ * Real.sqrt (M / (R₁ + R₂)) = Real.sqrt (R₂ ^ 2 * (M / (R₁ + R₂))) := by
            rw [Real.sqrt_mul (sq_nonneg R₂), Real.sqrt_sq hR₂.le]
          rw [hl]
          refine Real.sqrt_le_sqrt ?_
          calc
            R₂ ^ 2 * (M / (R₁ + R₂)) = R₂ * (R₂ * M / (R₁ + R₂)) := by ring
            _ ≤ R₂ * S₂ := mul_le_mul_of_nonneg_left hS₂_gt hR₂.le
        have heq : (R₁ + R₂) * Real.sqrt (M / (R₁ + R₂)) = Real.sqrt ((R₁ + R₂) * M) := by
          have hl : (R₁ + R₂) * Real.sqrt (M / (R₁ + R₂)) =
              Real.sqrt ((R₁ + R₂) ^ 2 * (M / (R₁ + R₂))) := by
            rw [Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq hpos.le]
          rw [hl]
          congr 1
          field_simp [hpos.ne']
        linarith
      exact le_trans hcs hsum_ge
  exact le_trans (add_le_add le_rfl (Real.sqrt_le_sqrt (mul_le_mul_of_nonneg_right hR₂b hB0)))
    hstep1

/-!
### Theorem 3A (Unsplit Masked Ordinary Rule) and Saturated B-before-G Exchange
-/

/-- State data for Theorem 3A (Unsplit Masked Ordinary Rule, W19-06 Theorem 6.1). -/
structure CroftonMaskedStep where
  N : ℝ
  p : ℝ
  h_act : ℝ
  f_act : ℝ
  q_pool : ℝ
  K : ℝ
  L : ℝ
  c_eff : ℝ
  hN_pos : 0 < N
  hh_pos : 0 < h_act
  hq_pos : 0 < q_pool
  hK_pos : 0 < K
  hL_nn : 0 ≤ L
  h_ceff : Real.sqrt (N * min N (h_act * (p + (N - f_act) / h_act)) / q_pool) ≤ c_eff

/-- Exact algebraic deduction of Theorem 3A Item 1 (W19-06 Theorem 6.1):
from the iterated Gaussian mask inequality `ell * C' <= K * t' * (ell * g) + L * t' * sqrt(N * ell * C')`
on an eligible predictor rectangle of `ell >= q_pool` rows and `C'` columns with `P_act * t' <= C'`
and `C' <= min(N, h_act * P_act)`, deduce `g >= (P_act - L * c_eff) / K`. -/
theorem crofton_thm3A_unsplit_mask_gain (S : CroftonMaskedStep)
    {ell C' t' g : ℝ} (hell : S.q_pool ≤ ell) (ht' : 0 < t')
    (hC'_lb : (S.p + (S.N - S.f_act) / S.h_act) * t' ≤ C')
    (hC'_ub : C' ≤ min S.N (S.h_act * (S.p + (S.N - S.f_act) / S.h_act)))
    (hC'_nn : 0 ≤ C')
    (hmask : ell * C' ≤ S.K * t' * (ell * g) + S.L * t' * Real.sqrt (S.N * ell * C')) :
    (S.p + (S.N - S.f_act) / S.h_act - S.L * S.c_eff) / S.K ≤ g := by
  have hell_pos : 0 < ell := lt_of_lt_of_le S.hq_pos hell
  have hsqrt_le : Real.sqrt (S.N * ell * C') ≤ ell * S.c_eff := by
    have hdiv : S.N * C' / ell ≤ S.N * min S.N (S.h_act * (S.p + (S.N - S.f_act) / S.h_act)) / S.q_pool := by
      calc
        S.N * C' / ell ≤ S.N * min S.N (S.h_act * (S.p + (S.N - S.f_act) / S.h_act)) / ell :=
          div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left hC'_ub S.hN_pos.le) hell_pos.le
        _ ≤ S.N * min S.N (S.h_act * (S.p + (S.N - S.f_act) / S.h_act)) / S.q_pool := by
          have hmn_nn : 0 ≤ S.N * min S.N (S.h_act * (S.p + (S.N - S.f_act) / S.h_act)) :=
            le_trans (mul_nonneg S.hN_pos.le hC'_nn) (mul_le_mul_of_nonneg_left hC'_ub S.hN_pos.le)
          exact div_le_div_of_nonneg_left hmn_nn S.hq_pos hell
    have hrad : Real.sqrt (S.N * C' / ell) ≤ S.c_eff :=
      le_trans (Real.sqrt_le_sqrt hdiv) S.h_ceff
    have hrew : Real.sqrt (S.N * ell * C') = ell * Real.sqrt (S.N * C' / ell) := by
      have hr : ell * Real.sqrt (S.N * C' / ell) = Real.sqrt (ell ^ 2 * (S.N * C' / ell)) := by
        rw [Real.sqrt_mul (sq_nonneg ell), Real.sqrt_sq hell_pos.le]
      rw [hr]
      congr 1
      field_simp [hell_pos.ne']
    rw [hrew]
    exact mul_le_mul_of_nonneg_left hrad hell_pos.le
  have h1 : ell * ((S.p + (S.N - S.f_act) / S.h_act) * t') ≤
      S.K * t' * (ell * g) + S.L * t' * (ell * S.c_eff) := by
    calc
      ell * ((S.p + (S.N - S.f_act) / S.h_act) * t') ≤ ell * C' :=
        mul_le_mul_of_nonneg_left hC'_lb hell_pos.le
      _ ≤ S.K * t' * (ell * g) + S.L * t' * Real.sqrt (S.N * ell * C') := hmask
      _ ≤ S.K * t' * (ell * g) + S.L * t' * (ell * S.c_eff) := by
        have hlt_nn : 0 ≤ S.L * t' := mul_nonneg S.hL_nn ht'.le
        linarith [mul_le_mul_of_nonneg_left hsqrt_le hlt_nn]
  have hpos : 0 < ell * t' := mul_pos hell_pos ht'
  have h2 : (ell * t') * (S.p + (S.N - S.f_act) / S.h_act - S.L * S.c_eff) ≤
      (ell * t') * (S.K * g) := by
    linarith
  have h3 := le_of_mul_le_mul_left h2 hpos
  exact (div_le_iff₀ S.hK_pos).mpr (by linarith)

/-- Exact saturated B-before-G adjacent exchange identity (W19-06 Theorem 6.2 and W20-06 Theorem 6.1):
when `B(y) = b * (1 + y)` saturates (`h * y <= B(y)`), `G(y) >= y`, `h >= 2`, and `b <= h - 1`,
setting `y' = y - (G(y) - y) / (h - 1)` satisfies `G(y) + B(y') >= B(y) >= h * y`. -/
theorem crofton_saturated_exchange {b h y Gy : ℝ}
    (hh : 2 ≤ h) (hb : b ≤ h - 1) (hy : 0 ≤ y) (hGy : y ≤ Gy)
    (hB_sat : h * y ≤ b * (1 + y)) :
    let y' := y - (Gy - y) / (h - 1)
    h * y ≤ Gy + b * (1 + y') := by
  intro y'
  have hh1 : 0 < h - 1 := by linarith
  have hid : Gy + b * (1 + y') = b * (1 + y) + y + (1 - b / (h - 1)) * (Gy - y) := by
    dsimp [y']
    field_simp [hh1.ne']
    ring
  have hcoeff : 0 ≤ 1 - b / (h - 1) := by
    have : b / (h - 1) ≤ 1 := (div_le_one hh1).mpr hb
    linarith
  have hterm : 0 ≤ (1 - b / (h - 1)) * (Gy - y) := mul_nonneg hcoeff (by linarith)
  linarith

/-!
### Generalized Theorem 3B (W20-06 Theorem 6.1): All Seven Exact Rational Configurations
-/

/-- Parameter bundle for one Generalized Theorem 3B configuration `(t_0, alpha, rate)` with
certified two-step iterated Gaussian mask bounds `(K_2, L_2)` and positive-drop constant `r_g`. -/
structure Gen3BConfig where
  t0 : ℕ
  a_num : ℕ
  r_num : ℕ
  k2_num : ℕ
  l2_num : ℕ
  r_g_num : ℕ

/-- The five exact rational inequalities certifying a Generalized Theorem 3B configuration
(W20-06 Section 6 and `verify_w20_lane06.py`). -/
def Gen3BConfig.isCertified (c : Gen3BConfig) : Prop :=
  let K2 : ℚ := (c.k2_num : ℚ) / 10000
  let L2 : ℚ := (c.l2_num : ℚ) / 10000
  let frac_nf : ℚ := 1 - (4 : ℚ) / 9 * (100 / (c.a_num : ℚ))
  let A_exp : ℕ := 2 * (c.t0 - 1)
  let q_c : ℚ := (2 * c.t0 : ℚ) / (3 * c.t0 - 3 : ℚ)
  let alpha_lb : ℚ := (1000 * c.a_num - 1 : ℚ) / 100000
  let M_c : ℚ := (2 - q_c) / alpha_lb
  let defic : ℚ :=
    ((A_exp - 1 : ℚ) ^ (A_exp - 1) / (A_exp : ℚ) ^ A_exp) *
      q_c ^ c.t0 * M_c ^ (A_exp - 1)
  2 * (L2 * frac_nf) ^ 2 < 4 * K2 ^ 2 ∧
  (∀ a ∈ Finset.Ico 1 c.t0,
    (((c.t0 - a : ℕ) : ℚ) / (c.t0 - 1 : ℚ)) ^ 2 * (a : ℚ) < ((c.r_g_num : ℚ) / 100) ^ 2) ∧
  2 * (((1 + (c.r_g_num : ℚ) / 100) / 2) * frac_nf) ^ 2 < 4 ∧
  3 * K2 < 4 ∧
  defic < 1 - (c.r_num : ℚ) / 10000 ∧
  (8834 : ℚ) / 10000 - (c.a_num : ℚ) / 6400 + 3 / 8 > (c.r_num : ℚ) / 10000

/-- Generalized Theorem 3B Case 2 (`c > p / 4`) algebraic deduction:
from the Case 2 rational inequality `8834/10000 - a_num/6400 + 3/8 > r_num/10000`,
any group of `m >= 64` rows satisfying the `m' = floor(N / p)` sub-group bound
`f_p(G) >= (8834/10000) * p * m' - (1/2) * m' * c` satisfies
`f_p(G) >= (r_num / 10000) * N - 2 * m * c`. -/
theorem gen3b_case2_deduction {N p m m' c fG a_num r_num : ℝ}
    (hN : 0 < N) (hm64 : 64 ≤ m) (hm'_le : m' ≤ m)
    (hpm_ub : p * m ≤ (a_num / 100) * N)
    (hpm_lb : N ≤ p * m)
    (hfloor_def : N - p * m' ≤ p)
    (hc : p / 4 < c)
    (hsub : (8834 / 10000 : ℝ) * (p * m') - (1 / 2 : ℝ) * m' * c ≤ fG)
    (hcfg : (r_num / 10000 : ℝ) < (8834 / 10000 : ℝ) - a_num / 6400 + 3 / 8) :
    (r_num / 10000 : ℝ) * N - 2 * m * c ≤ fG := by
  have hm_pos : 0 < m := by linarith
  have hp_ub : p ≤ (a_num / 6400) * N := by
    have h1 : p * 64 ≤ p * m := mul_le_mul_of_nonneg_left hm64 (by nlinarith)
    linarith
  have hmc_lb : N / 4 < m * c := by
    have : p * m / 4 < m * c := by nlinarith
    linarith
  have hc_pos : 0 < c := by
    have : 0 < p := by nlinarith
    linarith
  have hm'c_le : (1 / 2 : ℝ) * m' * c ≤ (1 / 2 : ℝ) * m * c := by nlinarith
  have h8834 :
      (8834 / 10000 : ℝ) * (p * m') ≥ (8834 / 10000 : ℝ) * N - (a_num / 6400) * N := by
    have h1 : N - p ≤ p * m' := by linarith
    have h2 : (8834 / 10000 : ℝ) * (N - p) ≤ (8834 / 10000 : ℝ) * (p * m') := by linarith
    have hp_nn : 0 ≤ p := by nlinarith
    linarith
  have hgain : (3 / 8 : ℝ) * N < (3 / 2 : ℝ) * m * c := by linarith
  have hrN : (r_num / 10000 : ℝ) * N < ((8834 / 10000 : ℝ) - a_num / 6400 + 3 / 8) * N :=
    mul_lt_mul_of_pos_right hcfg hN
  linarith

/-- The seven Generalized Theorem 3B configurations of W20-06 Theorem 6.1. -/
def gen3bCfg10_104 : Gen3BConfig := ⟨10, 104, 9720, 10766, 25867, 135⟩
def gen3bCfg11_104 : Gen3BConfig := ⟨11, 104, 9736, 10666, 25599, 141⟩
def gen3bCfg11_105 : Gen3BConfig := ⟨11, 105, 9778, 10666, 25599, 141⟩
def gen3bCfg12_104 : Gen3BConfig := ⟨12, 104, 9739, 10584, 25377, 146⟩
def gen3bCfg12_106 : Gen3BConfig := ⟨12, 106, 9825, 10584, 25377, 146⟩
def gen3bCfg14_106 : Gen3BConfig := ⟨14, 106, 9837, 10458, 25035, 155⟩
def gen3bCfg14_108 : Gen3BConfig := ⟨14, 108, 9898, 10458, 25035, 155⟩

theorem gen3b_all_seven_certified :
    gen3bCfg10_104.isCertified ∧
    gen3bCfg11_104.isCertified ∧
    gen3bCfg11_105.isCertified ∧
    gen3bCfg12_104.isCertified ∧
    gen3bCfg12_106.isCertified ∧
    gen3bCfg14_106.isCertified ∧
    gen3bCfg14_108.isCertified := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
  · dsimp only [Gen3BConfig.isCertified,
      gen3bCfg10_104, gen3bCfg11_104, gen3bCfg11_105,
      gen3bCfg12_104, gen3bCfg12_106, gen3bCfg14_106, gen3bCfg14_108]
    refine ⟨by norm_num, ?_, by norm_num, by norm_num, by norm_num, by norm_num⟩
    intro a ha
    rw [Finset.mem_Ico] at ha
    rcases ha with ⟨ha1, ha2⟩
    interval_cases a <;> norm_num

/-!
## Section 4. Exact Finite Crofton Exclusion Certificates (`k = 20, 21, 43, 44`)
-/

/-- Exact integer formulation of the Crofton threshold `v > 2^(2759 * k / 2500)`. -/
def isOverCrofton (k v : ℕ) : Prop :=
  2 ^ (2759 * k) < v ^ 2500

/-- Equivalence between the integer power predicate `isOverCrofton k v` and the real power
inequality `2^(2759 * k / 2500) < v`. -/
theorem isOverCrofton_iff_rpow (k v : ℕ) (hv : 0 < v) :
    isOverCrofton k v ↔ (2 : ℝ) ^ ((2759 * k : ℝ) / 2500) < (v : ℝ) := by
  unfold isOverCrofton
  have hv_pos : (0 : ℝ) < (v : ℝ) := Nat.cast_pos.mpr hv
  have hpow_eq :
      ((2 : ℝ) ^ ((2759 * k : ℝ) / 2500)) ^ (2500 : ℕ) = (2 : ℝ) ^ (2759 * k : ℕ) := by
    rw [← Real.rpow_natCast ((2 : ℝ) ^ ((2759 * k : ℝ) / 2500)) 2500,
      ← Real.rpow_mul (by norm_num : (0 : ℝ) ≤ 2)]
    have hmul : ((2759 * k : ℝ) / 2500) * ((2500 : ℕ) : ℝ) = ((2759 * k : ℕ) : ℝ) := by
      push_cast; ring
    rw [hmul, Real.rpow_natCast]
  constructor
  · intro h
    have hreal : ((2 : ℝ) ^ ((2759 * k : ℝ) / 2500)) ^ (2500 : ℕ) < (v : ℝ) ^ (2500 : ℕ) := by
      rw [hpow_eq]
      exact_mod_cast h
    by_contra hle
    push Not at hle
    have hge := pow_le_pow_left₀ hv_pos.le hle 2500
    exact not_le_of_gt hreal hge
  · intro h
    have hreal : (2 : ℝ) ^ (2759 * k : ℕ) < (v : ℝ) ^ (2500 : ℕ) := by
      rw [← hpow_eq]
      exact pow_lt_pow_left₀ h (Real.rpow_nonneg (by norm_num) _) (by decide)
    exact_mod_cast hreal

/-- Rational-exponent shortcut lemma: if `2759 * k * q <= 2500 * p` and `2^p < v^q`, then
`isOverCrofton k v` holds without computing 2500th powers. -/
lemma isOverCrofton_of_bracket {k v p q : ℕ}
    (hexp : 2759 * k * q ≤ 2500 * p) (hpow : 2 ^ p < v ^ q) :
    isOverCrofton k v := by
  unfold isOverCrofton
  have h1 : (2 ^ (2759 * k)) ^ q < (v ^ 2500) ^ q := by
    calc
      (2 ^ (2759 * k)) ^ q = 2 ^ (2759 * k * q) := by rw [← pow_mul]
      _ ≤ 2 ^ (2500 * p) := Nat.pow_le_pow_right (by norm_num) hexp
      _ = (2 ^ p) ^ 2500 := by rw [mul_comm, pow_mul]
      _ < (v ^ q) ^ 2500 := pow_lt_pow_left₀ hpow (Nat.zero_le _) (by decide)
      _ = (v ^ 2500) ^ q := by rw [← pow_mul, ← pow_mul, mul_comm]
  by_contra hle
  push Not at hle
  have h2 := Nat.pow_le_pow_left hle q
  exact not_le_of_gt h1 h2

/-- Normalized binary-exponentiation step for certifying tight integer 2500th-power thresholds
in compact rational arithmetic. -/
inductive PowStep where
  | sq (m : ℚ) (s : ℕ)
  | mul (m : ℚ) (s : ℕ)

/-- Checks a lower-bound power chain `cur * 2^e <= x^n` and returns `(valid, n, cur, e)`. -/
def runLowerChain (x : ℚ) : List PowStep → ℕ → ℚ → ℕ → Prop
  | [], _, _, _ => True
  | .sq m s :: rest, n, cur, e =>
      0 ≤ m ∧ m * (2 : ℚ) ^ s ≤ cur ^ 2 ∧ runLowerChain x rest (2 * n) m (2 * e + s)
  | .mul m s :: rest, n, cur, e =>
      0 ≤ m ∧ m * (2 : ℚ) ^ s ≤ cur * x ∧ runLowerChain x rest (n + 1) m (e + s)

/-- Final state `(n, cur, e)` of a power chain. -/
def chainEnd : List PowStep → ℕ → ℚ → ℕ → ℕ × ℚ × ℕ
  | [], n, cur, e => (n, cur, e)
  | .sq m s :: rest, n, _, e => chainEnd rest (2 * n) m (2 * e + s)
  | .mul m s :: rest, n, _, e => chainEnd rest (n + 1) m (e + s)

lemma runLowerChain_sound {x : ℚ} (hx : 0 ≤ x) :
    ∀ (steps : List PowStep) (n : ℕ) (cur : ℚ) (e : ℕ),
      0 ≤ cur → cur * (2 : ℚ) ^ e ≤ x ^ n → runLowerChain x steps n cur e →
      let res := chainEnd steps n cur e
      res.2.1 * (2 : ℚ) ^ res.2.2 ≤ x ^ res.1 := by
  intro steps
  induction steps with
  | nil =>
    intro n cur e _ hinv _
    exact hinv
  | cons st rest ih =>
    intro n cur e hcur hinv hrun
    cases st with
    | sq m s =>
      rcases hrun with ⟨hm, hstep, hrest⟩
      have hnext : m * (2 : ℚ) ^ (2 * e + s) ≤ x ^ (2 * n) := by
        calc
          m * (2 : ℚ) ^ (2 * e + s) = (m * (2 : ℚ) ^ s) * ((2 : ℚ) ^ e) ^ 2 := by
            rw [pow_add, mul_comm 2 e, pow_mul]; ring
          _ ≤ cur ^ 2 * ((2 : ℚ) ^ e) ^ 2 :=
            mul_le_mul_of_nonneg_right hstep (sq_nonneg _)
          _ = (cur * (2 : ℚ) ^ e) ^ 2 := by ring
          _ ≤ (x ^ n) ^ 2 := pow_le_pow_left₀ (by positivity) hinv 2
          _ = x ^ (2 * n) := by rw [← pow_mul, mul_comm]
      exact ih (2 * n) m (2 * e + s) hm hnext hrest
    | mul m s =>
      rcases hrun with ⟨hm, hstep, hrest⟩
      have hnext : m * (2 : ℚ) ^ (e + s) ≤ x ^ (n + 1) := by
        calc
          m * (2 : ℚ) ^ (e + s) = (m * (2 : ℚ) ^ s) * (2 : ℚ) ^ e := by
            rw [pow_add]; ring
          _ ≤ (cur * x) * (2 : ℚ) ^ e := mul_le_mul_of_nonneg_right hstep (by positivity)
          _ = (cur * (2 : ℚ) ^ e) * x := by ring
          _ ≤ x ^ n * x := mul_le_mul_of_nonneg_right hinv hx
          _ = x ^ (n + 1) := by rw [pow_succ]
      exact ih (n + 1) m (e + s) hm hnext hrest

/-- Checks an upper-bound power chain `x^n <= cur * 2^e`. -/
def runUpperChain (x : ℚ) : List PowStep → ℕ → ℚ → ℕ → Prop
  | [], _, _, _ => True
  | .sq m s :: rest, n, cur, e =>
      cur ^ 2 ≤ m * (2 : ℚ) ^ s ∧ runUpperChain x rest (2 * n) m (2 * e + s)
  | .mul m s :: rest, n, cur, e =>
      cur * x ≤ m * (2 : ℚ) ^ s ∧ runUpperChain x rest (n + 1) m (e + s)

lemma runUpperChain_sound {x : ℚ} (hx : 0 ≤ x) :
    ∀ (steps : List PowStep) (n : ℕ) (cur : ℚ) (e : ℕ),
      x ^ n ≤ cur * (2 : ℚ) ^ e → runUpperChain x steps n cur e →
      let res := chainEnd steps n cur e
      x ^ res.1 ≤ res.2.1 * (2 : ℚ) ^ res.2.2 := by
  intro steps
  induction steps with
  | nil =>
    intro n cur e hinv _
    exact hinv
  | cons st rest ih =>
    intro n cur e hinv hrun
    cases st with
    | sq m s =>
      rcases hrun with ⟨hstep, hrest⟩
      have hnext : x ^ (2 * n) ≤ m * (2 : ℚ) ^ (2 * e + s) := by
        calc
          x ^ (2 * n) = (x ^ n) ^ 2 := by rw [← pow_mul, mul_comm]
          _ ≤ (cur * (2 : ℚ) ^ e) ^ 2 := pow_le_pow_left₀ (by positivity) hinv 2
          _ = cur ^ 2 * ((2 : ℚ) ^ e) ^ 2 := by ring
          _ ≤ (m * (2 : ℚ) ^ s) * ((2 : ℚ) ^ e) ^ 2 :=
            mul_le_mul_of_nonneg_right hstep (sq_nonneg _)
          _ = m * (2 : ℚ) ^ (2 * e + s) := by rw [pow_add, mul_comm 2 e, pow_mul]; ring
      exact ih (2 * n) m (2 * e + s) hnext hrest
    | mul m s =>
      rcases hrun with ⟨hstep, hrest⟩
      have hnext : x ^ (n + 1) ≤ m * (2 : ℚ) ^ (e + s) := by
        calc
          x ^ (n + 1) = x ^ n * x := by rw [pow_succ]
          _ ≤ (cur * (2 : ℚ) ^ e) * x := mul_le_mul_of_nonneg_right hinv hx
          _ = (cur * x) * (2 : ℚ) ^ e := by ring
          _ ≤ (m * (2 : ℚ) ^ s) * (2 : ℚ) ^ e :=
            mul_le_mul_of_nonneg_right hstep (by positivity)
          _ = m * (2 : ℚ) ^ (e + s) := by rw [pow_add]; ring
      exact ih (n + 1) m (e + s) hnext hrest

/-!
### `k = 20`, `k = 21`, `k = 43`, and `k = 44` Exact Threshold and Gap Certificates
-/

/-- `k = 20` arbitrary-length Crofton exclusion: `4419298 > 2^(2759 * 20 / 2500)`. -/
theorem crofton_k20_arbitrary_length_excluded :
    isOverCrofton 20 4419298 ∧
    (2 : ℝ) ^ ((2759 * 20 : ℝ) / 2500) < (4419298 : ℝ) := by
  have hpow : 2 ^ 596 < 4419298 ^ 27 := by
    rw [show (2 : ℕ) ^ 596 = (2 ^ 149) ^ 4 by rw [← pow_mul]]
    norm_num
  have h := isOverCrofton_of_bracket (k := 20) (v := 4419298) (p := 596) (q := 27)
    (by norm_num) hpow
  exact ⟨h, (isOverCrofton_iff_rpow 20 4419298 (by norm_num)).mp h⟩

/-- Exact tight threshold at `k = 21`: `9474379^2500 < 2^(2759 * 21) < 9474380^2500`,
certifying `first21 = 9474380 = ceil(2^(2759 * 21 / 2500))`. -/
theorem crofton_k21_exact_threshold :
    isOverCrofton 21 9474380 ∧ ¬ isOverCrofton 21 9474379 := by
  have hhi : isOverCrofton 21 9474380 := by
    set x : ℚ := (9474380 : ℚ) / (2 : ℚ) ^ (23 : ℕ)
    let steps : List PowStep := [
      .sq (12756214059 / 10000000000) 0,
      .sq (16272099711 / 10000000000) 0,
      .sq (264781229 / 200000000) 1,
      .mul (14952647569 / 10000000000) 0,
      .sq (5589541733 / 5000000000) 1,
      .mul (1262603817 / 1000000000) 0,
      .sq (15941683987 / 10000000000) 0,
      .mul (3601016329 / 2000000000) 0,
      .sq (4052287063 / 2500000000) 1,
      .sq (410525761 / 312500000) 1,
      .sq (3451523081 / 2000000000) 0,
      .sq (14891264473 / 10000000000) 1,
      .mul (16818702017 / 10000000000) 0,
      .sq (3535859219 / 2500000000) 1,
      .sq (10001840333 / 10000000000) 1
    ]
    have hrun : runLowerChain x steps 1 x 0 := by
      dsimp [runLowerChain, steps, x]
      norm_num
    have hsound := runLowerChain_sound (x := x) (by dsimp [x]; norm_num) steps 1 x 0
      (by dsimp [x]; norm_num) (by simp) hrun
    dsimp [chainEnd, steps] at hsound
    have hgt : (2 : ℚ) ^ (439 : ℕ) < x ^ (2500 : ℕ) := by
      have h1 : (1 : ℚ) < 10001840333 / 10000000000 := by norm_num
      have h2 : (1 : ℚ) * (2 : ℚ) ^ (439 : ℕ) <
          (10001840333 / 10000000000 : ℚ) * (2 : ℚ) ^ (439 : ℕ) :=
        mul_lt_mul_of_pos_right h1 (by positivity)
      exact lt_of_lt_of_le (by simpa only [one_mul] using h2) hsound
    have hq : (2 : ℚ) ^ (2759 * 21 : ℕ) < (9474380 : ℚ) ^ (2500 : ℕ) := by
      have hpow2 : (2 : ℚ) ^ (2759 * 21 : ℕ) = (2 : ℚ) ^ (439 : ℕ) * ((2 : ℚ) ^ (23 : ℕ)) ^ (2500 : ℕ) := by
        rw [← pow_mul, ← pow_add, show 439 + 23 * 2500 = 2759 * 21 by norm_num]
      rw [hpow2]
      have hmul := mul_lt_mul_of_pos_right hgt (by positivity : (0 : ℚ) < ((2 : ℚ) ^ (23 : ℕ)) ^ (2500 : ℕ))
      dsimp [x] at hmul
      rwa [div_pow, div_mul_cancel₀ _ (by positivity)] at hmul
    exact_mod_cast hq
  have hlo : ¬ isOverCrofton 21 9474379 := by
    set x : ℚ := (9474379 : ℚ) / (2 : ℚ) ^ (23 : ℕ)
    let steps : List PowStep := [
      .sq (12756211367 / 10000000000) 0,
      .sq (4068023211 / 2500000000) 0,
      .sq (13239050277 / 10000000000) 1,
      .mul (3738158343 / 2500000000) 0,
      .sq (5589531119 / 5000000000) 1,
      .mul (12626012863 / 10000000000) 0,
      .sq (7970810041 / 5000000000) 0,
      .mul (18005007569 / 10000000000) 0,
      .sq (8104507439 / 5000000000) 1,
      .sq (6568304083 / 5000000000) 1,
      .sq (17257047411 / 10000000000) 0,
      .sq (3722571067 / 2500000000) 1,
      .mul (8408796583 / 5000000000) 0,
      .sq (2828314399 / 2000000000) 1,
      .sq (19998405849 / 10000000000) 0
    ]
    have hrun : runUpperChain x steps 1 x 0 := by
      dsimp [runUpperChain, steps, x]
      norm_num
    have hsound := runUpperChain_sound (x := x) (by dsimp [x]; norm_num) steps 1 x 0
      (by simp) hrun
    dsimp [chainEnd, steps] at hsound
    have hlt : x ^ (2500 : ℕ) < (2 : ℚ) ^ (439 : ℕ) := by
      have h1 : (19998405849 / 10000000000 : ℚ) < 2 := by norm_num
      have h2 : (19998405849 / 10000000000 : ℚ) * (2 : ℚ) ^ (438 : ℕ) <
          2 * (2 : ℚ) ^ (438 : ℕ) :=
        mul_lt_mul_of_pos_right h1 (by positivity)
      have h2eq : (2 : ℚ) * (2 : ℚ) ^ (438 : ℕ) = (2 : ℚ) ^ (439 : ℕ) := by
        rw [← pow_succ']
      rw [← h2eq]
      exact lt_of_le_of_lt hsound h2
    have hq : (9474379 : ℚ) ^ (2500 : ℕ) < (2 : ℚ) ^ (2759 * 21 : ℕ) := by
      have hpow2 : (2 : ℚ) ^ (2759 * 21 : ℕ) = (2 : ℚ) ^ (439 : ℕ) * ((2 : ℚ) ^ (23 : ℕ)) ^ (2500 : ℕ) := by
        rw [← pow_mul, ← pow_add, show 439 + 23 * 2500 = 2759 * 21 by norm_num]
      rw [hpow2]
      have hmul := mul_lt_mul_of_pos_right hlt (by positivity : (0 : ℚ) < ((2 : ℚ) ^ (23 : ℕ)) ^ (2500 : ℕ))
      dsimp [x] at hmul
      rwa [div_pow, div_mul_cancel₀ _ (by positivity)] at hmul
    have hnat : 9474379 ^ 2500 < 2 ^ (2759 * 21) := by exact_mod_cast hq
    unfold isOverCrofton
    exact Nat.not_lt.mpr hnat.le
  exact ⟨hhi, hlo⟩

/-- `k = 21` certified exclusions and gap metrics (W20-06 Section 7):
- odd copy count upgrade `J21 = 1606` from `W_NEW = 901775000`,
- `s <= 9` unconditional exclusion `9506245 > 9474380 > 2^(2759 * 21 / 2500)` with margin `31865`,
- `s = 10` remaining relative gap `(9474380 - 9444981) / 9474380 < 32 / 10000` (`0.31%`),
- W19-06 gap reduction `23025 / 52424 > 439 / 1000` (`43.92%`),
- sharp rank-1 / rank-2 tails `B1* = 2197504755303`, `B2* = 1076078935128`. -/
theorem crofton_k21_exclusion_and_s10_gap :
    (1605 ^ 2 * 901775000 ^ 2 ≤ 2 ^ 21 * (10 ^ 9) ^ 2 ∧
     2 ^ 21 * (10 ^ 9) ^ 2 < 1606 ^ 2 * 901775000 ^ 2) ∧
    (9506245 > 9474380 ∧ isOverCrofton 21 9506245 ∧
     (2 : ℝ) ^ ((2759 * 21 : ℝ) / 2500) < (9506245 : ℝ)) ∧
    (((9474380 - 9444981 : ℚ) / 9474380) < 32 / 10000 ∧
     (31 / 10000 : ℚ) < (9474380 - 9444981 : ℚ) / 9474380 ∧
     (439 / 1000 : ℚ) < (9444981 - 9421956 : ℚ) / (9474380 - 9421956 : ℚ)) ∧
    (2 * 1076078935128 ≤ 2197504755303 ∧ 3 * 1076078935128 ≤ (2 ^ 21) ^ 2) := by
  have hpow : 2 ^ 394 < 9506245 ^ 17 := by
    rw [show (2 : ℕ) ^ 394 = (2 ^ 197) ^ 2 by rw [← pow_mul]]
    norm_num
  have hover : isOverCrofton 21 9506245 :=
    isOverCrofton_of_bracket (k := 21) (v := 9506245) (p := 394) (q := 17)
      (by norm_num) hpow
  exact ⟨⟨by norm_num, by norm_num⟩,
    ⟨by norm_num, hover, (isOverCrofton_iff_rpow 21 9506245 (by norm_num)).mp hover⟩,
    ⟨by norm_num, by norm_num, by norm_num⟩,
    ⟨by norm_num, by norm_num⟩⟩

/-- `k = 43` three-summand Crofton threshold dominance (W20-06 Section 7):
- odd copy count upgrade `J43 = 3288871` from `W_NEW = 901775000`,
- three-summand floor `194195877357349 > 2^(2759 * 43 / 2500)` (gain `+125631529546` over W19-06). -/
theorem crofton_k43_three_summand_dominance :
    (3288870 ^ 2 * 901775000 ^ 2 ≤ 2 ^ 43 * (10 ^ 9) ^ 2 ∧
     2 ^ 43 * (10 ^ 9) ^ 2 < 3288871 ^ 2 * 901775000 ^ 2) ∧
    194195877357349 - 194070245827803 = 125631529546 ∧
    isOverCrofton 43 194195877357349 ∧
    (2 : ℝ) ^ ((2759 * 43 : ℝ) / 2500) < (194195877357349 : ℝ) := by
  have hpow : 2 ^ 617 < 194195877357349 ^ 13 := by
    rw [show (2 : ℕ) ^ 617 = 2 * (2 ^ 154) ^ 4 by rw [← pow_mul, ← pow_succ']]
    norm_num
  have hover : isOverCrofton 43 194195877357349 :=
    isOverCrofton_of_bracket (k := 43) (v := 194195877357349) (p := 617) (q := 13)
      (by norm_num) hpow
  exact ⟨⟨by norm_num, by norm_num⟩, by norm_num, hover,
    (isOverCrofton_iff_rpow 43 194195877357349 (by norm_num)).mp hover⟩

/-- Exact tight threshold at `k = 44`:
`414509932367232^2500 < 2^(2759 * 44) < 414509932367233^2500`,
certifying `first44 = 414509932367233 = ceil(2^(2759 * 44 / 2500))`. -/
theorem crofton_k44_exact_threshold :
    isOverCrofton 44 414509932367233 ∧ ¬ isOverCrofton 44 414509932367232 := by
  have hhi : isOverCrofton 44 414509932367233 := by
    set x : ℚ := (414509932367233 : ℚ) / (2 : ℚ) ^ (48 : ℕ)
    let steps : List PowStep := [
      .sq (135540884846466101 / 125000000000000000) 1,
      .sq (1175765213757630971 / 1000000000000000000) 0,
      .sq (1382423837882527649 / 1000000000000000000) 0,
      .mul (508951469008011881 / 500000000000000000) 1,
      .sq (129515798902706639 / 125000000000000000) 0,
      .mul (1525836098711837363 / 1000000000000000000) 0,
      .sq (582043950033039973 / 500000000000000000) 1,
      .mul (1714276708944968723 / 1000000000000000000) 0,
      .sq (183671539676949563 / 125000000000000000) 1,
      .sq (539763751796820121 / 500000000000000000) 1,
      .sq (233075926203023389 / 200000000000000000) 0,
      .sq (33952742109623253 / 25000000000000000) 0,
      .mul (500000000000328217 / 500000000000000000) 1
    ]
    have hrun : runLowerChain x steps 1 x 0 := by
      dsimp [runLowerChain, steps, x]
      norm_num
    have hsound := runLowerChain_sound (x := x) (by dsimp [x]; norm_num) steps 1 x 0
      (by dsimp [x]; norm_num) (by simp) hrun
    dsimp [chainEnd, steps] at hsound
    have hgt : (2 : ℚ) ^ (349 : ℕ) < x ^ (625 : ℕ) := by
      have h1 : (1 : ℚ) < 500000000000328217 / 500000000000000000 := by norm_num
      have h2 : (1 : ℚ) * (2 : ℚ) ^ (349 : ℕ) <
          (500000000000328217 / 500000000000000000 : ℚ) * (2 : ℚ) ^ (349 : ℕ) :=
        mul_lt_mul_of_pos_right h1 (by positivity)
      exact lt_of_lt_of_le (by simpa only [one_mul] using h2) hsound
    have hq625 : (2 : ℚ) ^ (2759 * 11 : ℕ) < (414509932367233 : ℚ) ^ (625 : ℕ) := by
      have hpow2 : (2 : ℚ) ^ (2759 * 11 : ℕ) =
          (2 : ℚ) ^ (349 : ℕ) * ((2 : ℚ) ^ (48 : ℕ)) ^ (625 : ℕ) := by
        rw [← pow_mul, ← pow_add, show 349 + 48 * 625 = 2759 * 11 by norm_num]
      rw [hpow2]
      have hmul := mul_lt_mul_of_pos_right hgt (by positivity : (0 : ℚ) < ((2 : ℚ) ^ (48 : ℕ)) ^ (625 : ℕ))
      dsimp [x] at hmul
      rwa [div_pow, div_mul_cancel₀ _ (by positivity)] at hmul
    have hnat625 : 2 ^ (2759 * 11) < 414509932367233 ^ 625 := by exact_mod_cast hq625
    unfold isOverCrofton
    have h4 := Nat.pow_lt_pow_left hnat625 (by decide : 4 ≠ 0)
    rw [← pow_mul, ← pow_mul, show 2759 * 11 * 4 = 2759 * 44 by norm_num,
      show 625 * 4 = 2500 by norm_num] at h4
    exact h4
  have hlo : ¬ isOverCrofton 44 414509932367232 := by
    set x : ℚ := (414509932367232 : ℚ) / (2 : ℚ) ^ (48 : ℕ)
    let steps : List PowStep := [
      .sq (1084327078771723577 / 1000000000000000000) 1,
      .sq (293941303439404907 / 250000000000000000) 0,
      .sq (1382423837882500977 / 1000000000000000000) 0,
      .mul (254475734504000417 / 250000000000000000) 1,
      .sq (518063195610804067 / 500000000000000000) 0,
      .mul (1525836098711767447 / 1000000000000000000) 0,
      .sq (1164087900065973267 / 1000000000000000000) 1,
      .mul (1714276708944807489 / 1000000000000000000) 0,
      .sq (293874463483064021 / 200000000000000000) 1,
      .sq (107952750359323411 / 100000000000000000) 1,
      .sq (233075926202848017 / 200000000000000000) 0,
      .sq (339527421095721593 / 250000000000000000) 0,
      .mul (1999999999998298349 / 1000000000000000000) 0
    ]
    have hrun : runUpperChain x steps 1 x 0 := by
      dsimp [runUpperChain, steps, x]
      norm_num
    have hsound := runUpperChain_sound (x := x) (by dsimp [x]; norm_num) steps 1 x 0
      (by simp) hrun
    dsimp [chainEnd, steps] at hsound
    have hlt : x ^ (625 : ℕ) < (2 : ℚ) ^ (349 : ℕ) := by
      have h1 : (1999999999998298349 / 1000000000000000000 : ℚ) < 2 := by norm_num
      have h2 : (1999999999998298349 / 1000000000000000000 : ℚ) * (2 : ℚ) ^ (348 : ℕ) <
          2 * (2 : ℚ) ^ (348 : ℕ) :=
        mul_lt_mul_of_pos_right h1 (by positivity)
      have h2eq : (2 : ℚ) * (2 : ℚ) ^ (348 : ℕ) = (2 : ℚ) ^ (349 : ℕ) := by
        rw [← pow_succ']
      rw [← h2eq]
      exact lt_of_le_of_lt hsound h2
    have hq625 : (414509932367232 : ℚ) ^ (625 : ℕ) < (2 : ℚ) ^ (2759 * 11 : ℕ) := by
      have hpow2 : (2 : ℚ) ^ (2759 * 11 : ℕ) =
          (2 : ℚ) ^ (349 : ℕ) * ((2 : ℚ) ^ (48 : ℕ)) ^ (625 : ℕ) := by
        rw [← pow_mul, ← pow_add, show 349 + 48 * 625 = 2759 * 11 by norm_num]
      rw [hpow2]
      have hmul := mul_lt_mul_of_pos_right hlt (by positivity : (0 : ℚ) < ((2 : ℚ) ^ (48 : ℕ)) ^ (625 : ℕ))
      dsimp [x] at hmul
      rwa [div_pow, div_mul_cancel₀ _ (by positivity)] at hmul
    have hnat625 : 414509932367232 ^ 625 < 2 ^ (2759 * 11) := by exact_mod_cast hq625
    have h4 := Nat.pow_lt_pow_left hnat625 (by decide : 4 ≠ 0)
    rw [← pow_mul, ← pow_mul, show 2759 * 11 * 4 = 2759 * 44 by norm_num,
      show 625 * 4 = 2500 by norm_num] at h4
    unfold isOverCrofton
    exact Nat.not_lt.mpr h4.le
  exact ⟨hhi, hlo⟩

/-- Unconditional `k = 44`, `s = 1` Crofton exclusion directly on any `CroftonProfile 1`
with `N = 2^44` and `J = 2^22 + 1 = 4194305`. -/
theorem crofton_k44_one_summand_excluded (P : CroftonProfile 1)
    (hN : P.N = 2 ^ 44) (hJ : P.J = 4194305) :
    (2 : ℝ) ^ ((2759 * 44 : ℝ) / 2500) < P.A_sum := by
  have h1 := crofton_one_summand_lower_bound P
  have hs1 : (36028801313931008 : ℝ) ≤ Real.sqrt ((P.J : ℝ) * (P.N : ℝ) ^ 2) := by
    rw [hN, hJ]
    rw [← Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 36028801313931008)]
    refine Real.sqrt_le_sqrt ?_
    norm_num
  have hover : isOverCrofton 44 36028801313931008 :=
    isOverCrofton_of_bracket (k := 44) (v := 36028801313931008) (p := 49) (q := 1)
      (by norm_num) (by norm_num)
  have hrpow := (isOverCrofton_iff_rpow 44 36028801313931008 (by norm_num)).mp hover
  exact lt_of_lt_of_le hrpow (le_trans hs1 h1)

/-- `k = 44` `s = 1, 2` exclusions and exact depth-4 subdivision box pruning certificate
(W20-06 Section 8):
- `s = 1` floor `36028801313931008 > first44` and `s = 2` floor `1095622918683440 > first44`,
- upgraded 3-summand floor `405063800329215` (gain `+222476546453` over W19-06),
- total boxes `482 * 483 / 2 = 116403`, W19-06 surviving `2639`, W20-06 depth-4 completely
  deleted `43`, leaving `2596 = 223 + 2373` surviving boxes (`113807` completely excluded),
- certified leaf counts `84 + 2253 = 2337` deleted leaves,
- exact depth-4 pruning ratio `2596 / 116403 < 224 / 10000` (specifically in `(223/10000, 2231/100000)`). -/
theorem crofton_k44_s1_s2_and_depth4_pruning :
    (36028801313931008 ^ 2 ≤ 4194305 * (2 ^ 44) ^ 2 ∧
     isOverCrofton 44 36028801313931008 ∧
     (2 : ℝ) ^ ((2759 * 44 : ℝ) / 2500) < (36028801313931008 : ℝ)) ∧
    (1095622918683440 > 414509932367233 ∧
     isOverCrofton 44 1095622918683440 ∧
     (2 : ℝ) ^ ((2759 * 44 : ℝ) / 2500) < (1095622918683440 : ℝ)) ∧
    (405063800329215 - 404841323782762 = 222476546453 ∧
     482 * 483 / 2 = 116403 ∧
     116403 - 113764 = 2639 ∧
     2639 - 43 = 2596 ∧
     223 + 2373 = 2596 ∧
     116403 - 2596 = 113807 ∧
     84 + 2253 = 2337) ∧
    ((223 / 10000 : ℚ) < (2596 : ℚ) / 116403 ∧
     (2596 : ℚ) / 116403 < 2231 / 100000 ∧
     (2596 : ℚ) / 116403 < 224 / 10000) := by
  have hs1 : isOverCrofton 44 36028801313931008 :=
    isOverCrofton_of_bracket (k := 44) (v := 36028801313931008) (p := 49) (q := 1)
      (by norm_num) (by norm_num)
  have hs2 : isOverCrofton 44 1095622918683440 :=
    isOverCrofton_of_bracket (k := 44) (v := 1095622918683440) (p := 49) (q := 1)
      (by norm_num) (by norm_num)
  exact ⟨⟨by norm_num, hs1, (isOverCrofton_iff_rpow 44 36028801313931008 (by norm_num)).mp hs1⟩,
    ⟨by norm_num, hs2, (isOverCrofton_iff_rpow 44 1095622918683440 (by norm_num)).mp hs2⟩,
    ⟨by norm_num, by norm_num, by norm_num, by norm_num, by norm_num, by norm_num, by norm_num⟩,
    ⟨by norm_num, by norm_num, by norm_num⟩⟩

end WhSuperlinearSignRank.CroftonAndBarriers
