# Walsh-Hadamard Approximate Sign-Rank, Strict Sign-Rank, and Sign-Preserving Planar Spectral Price

Problem: Exactory Math Problem `487b3022-6767-4c0c-bab2-0f8f495890c1` (whether `lim_{k -> infty} (sigma_2(H_k) - 2k) / log_2 k = +infty` for the `2^k x 2^k` Sylvester Walsh-Hadamard four-corner tensor `C_X`).

Status: **Open** (the superlogarithmic divergence question for `sigma_2(H_k)` remains open unrestrictedly; polynomial-in-side-length `N^{Omega(1)}` approximate sign-rank bounds, such as Problem 1.11 of Bindua, Hatami, Karimi, and Robere, also remain open). This attempt archives two standalone preprints published on Zenodo, 14,227 lines of Lean 4 formalizations (`v4.35.0`, Mathlib `v4.35.0`, zero `sorry`, zero `admit`, zero `native_decide`, zero custom global axioms), and deterministic pure-Python exact-arithmetic verification suites.

## Published Preprints (Zenodo)

1. **Paper 1:** *Unconditional Polynomial Superlinear Approximate Sign-Rank and Improved Odd-Dimension Strict Sign-Rank of Walsh-Hadamard Matrices* (Ryosuke Shiroshita, 28 December 2026)
   - Record DOI (v2): `10.5281/zenodo.25726966` (`https://zenodo.org/record/25726966`)
   - Concept DOI: `10.5281/zenodo.25726427`
   - Local archive: `paper/paper1/` (`main.pdf`, TeX sources, `abstract.txt`, `references.bib`, `claims.json`)
2. **Paper 2:** *Breaking Amano's Barrier, Universal Determinant-Entropy Obstructions, and Improved Spectral-Price Lower Bounds for Walsh-Hadamard Four-Corner Tensors* (Ryosuke Shiroshita, 28 December 2026)
   - Record DOI: `10.5281/zenodo.25727413` (`https://zenodo.org/record/25727413`)
   - Concept DOI: `10.5281/zenodo.25727412`
   - Local archive: `paper/paper2/` (`main.pdf`, TeX sources, `abstract.txt`, `references.bib`, `claims.json`)

## Summary of Certified Results

### Paper 1 (`10.5281/zenodo.25726966`)

1. **Unconditional polynomial superlinear approximate sign-rank in bit-length `K`:** For every real `C >= 10^{10}` and integer `K >= 10^{400} C^{52} (ln C)^5`, the uniform-cell `0.01`-approximate sign-rank satisfies `r_K = rk_{+-, 0.01}(H_K) > C K`; hence for every integer `K >= 10^{30000}`, `r_K > 10^{-8} K^{1 + 1/52} / (ln K)^{5/52} > K^{1 + 1/53} = (log_2 N)^{1 + 1/53}`. Also proves the exact `(6, 8, 2, 52)` parametric barrier, a shifted de la Vallee Poussin `Omega(r / K^2)` monomial Walsh barrier (including affine sub-Hadamard restrictions under nondegenerate pairing, general position, and `2^{K'} >= r`), an all-`C` balanced 64-bucket refutation of Premise P, and a positive-scaling-invariant singular-value tail floor below `r_K`.
2. **Improved explicit odd-`k` strict sign-rank:** For every odd integer `k >= 1` (`N = 2^k`), every real strict signing `X` of `H_k` satisfies `rank(X) > (40000 / 36071) sqrt(N) > 1.108924066 sqrt(N)` via a three-angle five-shell nested affine flag linear program over 1,248 pairwise-disjoint simplex cells (`38,937,600` audited endpoints, strict dual slack margin `3,749`).
3. **Even-`k` conditional Schur-complement barriers and `W_4` separating witness:** For even `k >= 4` (`T = 2^{k/2} = sqrt(N)`), matched-block Schur complements enforce `r >= (3/2) T + 1` (when `b_0 = T`, the block-mean pivot is invertible, and the Schur complement strictly signs all entries outside the matched blocks; sharp `r = 3` at `k = 2`), coupled 4-cycle and 6-cycle configurations enforce `S.rank >= 2`, and the explicit integer PSD rank-`(T + 1)` family `W_4 = W_coupled` satisfies all matched blocks, all four-quadrant strict averages, invertible block-mean pivot `M`, rank-1 zero-mean Schur complement `S`, and all 4/6-cycle identities while failing strict Walsh signs on `T^2 / 2` entries of every unmatched block.
4. **Verified finite Crofton exclusions above `2^{2759 k / 2500}`:** At `k = 20` for arbitrary finite length (scaled-radical floor `4,419,298 > 4,408,939`), at `k = 21` for `s <= 9` summands (`9,506,245 > 9,474,380`, `0.31%` gap at `s = 10`), at `k = 43` for `s <= 3` summands (`194,195,877,357,349`), and at `k = 44` for `s = 1, 2` plus a depth-4 subdivision tree leaving `2,596 / 116,403 = 2.23%` of knot boxes.

### Paper 2 (`10.5281/zenodo.25727413`)

1. **Deterministic all-size upper bound improving Amano's `b_* = (3 + sqrt(3)) / 2 > 2.366025` slope:** For every integer `k >= 1`, `sigma_2(H_k) <= beta_{28}(29887021 / 10^9) k + (1 + sqrt(2))(1 + 3 c / 2) log_2 k + 17` (`c = 3 - 2 sqrt(2)`), with leading slope `< 2.315141645` and worst-case additive remainder `< 16.841152 < 17`.
2. **Universal determinant and conditional-entropy pressure obstruction:** For every real residual `B = A - M` with column Euclidean norms `<= 1` and a size-`(b - o(b))` minor of `|det| >= 2^{-x b - o(b)}` over arbitrary correlated joint laws `Q` on `{-1, +1}^b`, `beta(x, p) > 231507 / 100000` (excluding all fixed-`d` orthogonal-frame recurrences `u_i in O(d)` and the `U = 25` `(6, 5)` unit shear). On the `s_{sh} = 6` right shear escaping `||B_{:,j}||_2 <= 1`, a difference-operator identity enforces `beta(x_{25}, p_{lim}) >= beta(x_{25}, 13 pi^2 / (49 * 16 ln 2)) > 2.4603`. Also proves width- and product-payment-bounded correlated-support exclusions (`m = 61..68`, deletion ratio inequalities `M = 2..61`) and exact multi-trial barriers `T^*(4) = T^*(5) = 3`.
3. **Unrestricted lower bound beating `c_gold = (sqrt(5) - 1) / 2`:** Uniformly for large `m`, every homogeneous compatible complex plane system `h`, and every strict signing `X`, `g_h(X), sigma_2(H_m) - 2 m >= cos(2 pi / 7) log_2 m - (5 + 2 cos(2 pi / 7)) log_2 log_2 m - 51` (`cos(2 pi / 7) > 0.62348980`).
4. **Structural frontier:** Degree-1 complete-block reduction and sign-sensitive trace-form inertia `H_p = E^T diag(d_p) E` (with complex cube-root generic ranks `2 B_0`, `n_1 B_0`), sealed simultaneous class `E^#_{m, j}` paired with a conditional slow-window transfer closing `alpha < 1/q` above `K_{eff}(D, alpha)` (dimension bound `k >= 73984`, instantiated at `q = 82` and `q = 52` via `10.5281/zenodo.25726966`), an adaptive matched-pole exact-rank valuation obstruction, and simultaneous low-rank escape `|2^{g_h(X')/2} - 2^{g_h(X_0)/2}| <= sqrt(s) <= s` (unconditional drift `< 2^{-26}` for all `m >= 2^{8192}`, sharp `(s + 1)/(s + 2)` cutoffs, `d_{Z_0}^2 > x / 133` on near-minimizers, and localized real-radical cusp second-variation analysis).

## Directory Layout

- `paper/paper1/`: Published Paper 1 PDF, TeX sources, `abstract.txt`, `references.bib`, and `claims.json`.
- `paper/paper2/`: Published Paper 2 PDF, TeX sources, `abstract.txt`, `references.bib`, and `claims.json`.
- `lean/wh-superlinear-sign-rank/`: Lean 4 library `WhSuperlinearSignRank` (6,978 lines, Lean `v4.35.0`, Mathlib `v4.35.0`).
- `lean/wh-planar-price-amano-break/`: Lean 4 library `WhPlanarPriceAmanoBreak` (7,249 lines, Lean `v4.35.0`, Mathlib `v4.35.0`).
- `record/paper1/`: 7 standalone pure-Python exact-arithmetic verification scripts and captured deterministic stdout logs.
- `record/paper2/`: 8 standalone pure-Python exact-arithmetic verification scripts and captured deterministic stdout logs.

## How to Reproduce

### Lean 4 Formalizations

```bash
cd lean/wh-superlinear-sign-rank && lake exe cache get && lake build
cd ../wh-planar-price-amano-break && lake exe cache get && lake build
```

Both libraries compile with zero `sorry`, zero `admit`, zero `native_decide`, and zero custom global `axiom` declarations (`#print axioms` lists strictly `propext`, `Classical.choice`, `Quot.sound`). See each library's `README.md` and Section 5 of each paper for the theorem-by-theorem formalization coverage and explicit structure hypotheses.

### Deterministic Python Verification Scripts

```bash
for f in record/paper1/scripts/verify_*.py record/paper2/scripts/verify_*.py; do python3 -B "$f"; done
```

## Provenance

Research, proofs, Lean 4 formalizations, deterministic verification scripts, and independent blind reviews were developed using OpenAI GPT-6.3 Astra and Google Gemini Neon under the `exactory` research harness.
