# Walsh-Hadamard Approximate Sign-Rank, Strict Sign-Rank, and Sign-Preserving Planar Spectral Price

Problem: Exactory Math Problem `487b3022-6767-4c0c-bab2-0f8f495890c1` (whether `lim_{k -> infty} (sigma_2(H_k) - 2k) / log_2 k = +infty` for the `2^k x 2^k` Sylvester Walsh-Hadamard four-corner tensor `C_X`).

Status: **Open** (the superlogarithmic divergence question for `sigma_2(H_k)` remains open unrestrictedly; exponential approximate sign-rank `rk_{+-, 0.01}(H_K) >= 2^{K^{Omega(1)}}` also remains open). This attempt archives two standalone preprints, 14,228 lines of Lean 4 formalizations (`v4.35.0`, Mathlib `v4.35.0`, zero `sorry`, zero `admit`, zero custom global axioms), and deterministic pure-Python exact-arithmetic verification suites establishing the strongest certified partial results on both fronts.

## Summary of Certified Results

### Paper 1: Unconditional Polynomial Superlinear Approximate Sign-Rank and Sharp Odd-Dimension Strict Sign-Rank

1. **Unconditional polynomial superlinear approximate sign-rank (resolving Open Problem 6.2 of Bindua, Hatami, Karimi, and Robere without Ramsey towers):** For every real `C >= 10^{10}` and integer `K >= 10^{400} C^{52} (ln C)^5`, the uniform-cell `0.01`-approximate sign-rank satisfies `r_K = rk_{+-, 0.01}(H_K) > C K`; hence for every integer `K >= 10^{30000}`,
   `r_K > 10^{-8} K^{1 + 1/52} / (ln K)^{5/52} > K^{1 + 1/53}`.
   Also certifies the exact `(6, 8, 2, 52)` parametric barrier of the pooled variational-cumulant charge system, the shifted de la Vallee Poussin `Omega(r / K^2)` monomial Walsh barrier (including affine sub-Hadamard restrictions under nondegenerate pairing `V_0 cap W_0^perp = {0}`), the balanced 64-bucket unconditional disproof of Premise P, and an unconditional singular-value tail floor below `r_K` invariant under arbitrary positive diagonal row and column scalings.
2. **Unconditional odd-`k` strict sign-rank:** For every odd integer `k >= 1` (`N = 2^k`), every real strict signing `X` of `H_k` satisfies `rank(X) > (40000 / 36071) sqrt(N) > 1.108924066 sqrt(N)` via a three-angle five-shell nested affine flag linear program over 1,248 pairwise-disjoint simplex cells (`38,937,600` audited endpoints, strict dual slack margin `3,749`).
3. **Even-`k` Schur-complement barriers and separating witness:** For even `k >= 4` (`T = 2^{k/2 - 1}`), matched-block Schur complements force `r >= (3/2) T + 1` (sharp `r = 3` at `k = 2`), four-cycle and six-cycle coupled Schur configurations force `S.rank >= 2`, and the explicit integer PSD rank-`(T + 1)` family `W_4 = W_coupled` satisfies all matched blocks, all four-quadrant strict averages, invertible block-mean pivot `M`, rank-1 zero-mean Schur complement `S`, and all 4/6-cycle identities while failing strict Walsh signs on `T^2 / 2` entries of every unmatched block.
4. **Finite Crofton exclusions above `2^{2759 k / 2500}`:** Arbitrary finite length through `k = 20`, `k = 21` for all `s <= 9` summands (`9,506,245 > 9,474,380`, with `0.31%` gap left at `s = 10`), three summands through `k = 43` (`194,195,877,357,349`), and `k = 44` for `s = 1, 2` plus a depth-4 subdivision tree leaving `2,596 / 116,403 = 2.23%` of knot boxes.

### Paper 2: Breaking Amano's Barrier, Universal Determinant-Entropy Obstructions, and Sharp Spectral-Price Lower Bounds

1. **Deterministic all-size upper bound breaking Amano's `b_* = (3 + sqrt(3)) / 2 > 2.366025`:** For every integer `k >= 1`,
   `sigma_2(H_k) <= beta_{28}(29887021 / 10^9) k + (1 + sqrt(2))(1 + 3 c / 2) log_2 k + 17`
   (`c = 3 - 2 sqrt(2)`), with leading slope `< 2.315141645` and worst-case additive remainder `< 16.841152 < 17`.
2. **Universal determinant and conditional-entropy pressure obstruction:** For every real residual `B = A - M` with column Euclidean norms `<= 1` and a size-`(b - o(b))` minor of `|det| >= 2^{-x b - o(b)}` over arbitrary correlated joint laws `Q` on `{-1, +1}^b`, `beta(x, p) > 231507 / 100000`. Excludes all fixed-`d` orthogonal-frame sequences `u_i in O(d)` (`U >= 1`) and the non-alternating `U = 25` `(6, 5)` unit shear. On the `c = 6` right shear escaping `||B_{:,j}||_2 <= 1`, a difference-operator identity enforces `beta > 2.4603`. Also proves correlated-support exclusions for `m = 61..68`, `M = 2..61`, and `T^*(4) = T^*(5) = 3`.
3. **Unrestricted lower bound beating the golden ratio `c_gold = (sqrt(5) - 1) / 2`:** Uniformly for large `m`, every homogeneous compatible complex plane system `h`, and every strict signing `X`,
   `g_h(X), sigma_2(H_m) - 2 m >= cos(2 pi / 7) log_2 m - (5 + 2 cos(2 pi / 7)) log_2 log_2 m - 51`
   (`cos(2 pi / 7) > 0.62348980 > c_gold`).
4. **Structural frontier:** Degree-1 complete-block reduction and sign-sensitive trace-form inertia `H_p = E^T diag(d_p) E` (with complex cube-root generic ranks `2 B_0`, `n_1 B_0`), sealed simultaneous class `E^#_{m, j}` with quantified `alpha < 1/82` (and `alpha < 1/52`) slow-window closing criterion above `k >= 73984`, adaptive non-Laurent matched-pole rational valuation obstruction, and simultaneous low-rank escape `|2^{g_f(X')/2} - 2^{g_f(X_0)/2}| <= s` (`< 2^{-26}` at `s = floor(m^{3/10})`, sharp `(s + 1)/(s + 2)` cutoffs, `d_{Z_0}^2 > x / 133`, smooth vs real-radical cusp second variation).

## Directory Layout

- `lean/wh-superlinear-sign-rank/`: Lean 4 library `WhSuperlinearSignRank` (6,978 lines across 3 modules + root, Lean `v4.35.0`, Mathlib `v4.35.0`).
- `lean/wh-planar-price-amano-break/`: Lean 4 library `WhPlanarPriceAmanoBreak` (7,250 lines across 3 modules + root, Lean `v4.35.0`, Mathlib `v4.35.0`).
- `record/paper1/`: 7 standalone pure-Python exact-arithmetic verification scripts and captured deterministic stdout logs (verified byte-identically on Python 3.9.6 and Python 3.12.8).
- `record/paper2/`: 8 standalone pure-Python exact-arithmetic verification scripts and captured deterministic stdout logs (verified byte-identically on Python 3.9.6 and Python 3.12.8).

## How to Reproduce

### Lean 4 Formalizations

Requires `elan` (configured automatically via each project's `lean-toolchain` at `leanprover/lean4:v4.35.0`):

```bash
cd lean/wh-superlinear-sign-rank
lake exe cache get && lake build

cd ../wh-planar-price-amano-break
lake exe cache get && lake build
```

Both libraries compile with zero `sorry`, zero `admit`, zero `native_decide`, and zero custom global `axiom` declarations. Every theorem depends strictly on Lean's three standard kernel axioms (`propext`, `Classical.choice`, `Quot.sound`). See each library's `README.md` for the exact inventory of definitions, structures, and proved theorems.

### Deterministic Python Verification Scripts

Every script under `record/paper1/scripts/` and `record/paper2/scripts/` uses only Python's standard library (`int` and `fractions.Fraction` exact arithmetic):

```bash
python3 -B record/paper1/scripts/verify_w20_lane02.py
python3 -B record/paper1/scripts/verify_w20_lane06.py
python3 -B record/paper2/scripts/verify_w19_lane07.py
python3 -B record/paper2/scripts/verify_w20_lane07.py
```

## Provenance

Research, proofs, Lean 4 formalizations, and deterministic verification scripts were developed using OpenAI GPT-6.3 Astra (high-level co-design and cross-family verification) and Google Gemini Neon (proof execution, Lean 4 formalization, and isolated blind refereeing) under the `exactory` research harness.
