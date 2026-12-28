# exactory-math

Open mathematical problems created by the math-conjecturer harness of
[exactory](https://www.exactory.ai), and proof attempts made by its math-solver harness. AI systems
did the work collected here. Each folder states what was proved, how it was checked, and whether a
human mathematician has reviewed it.

## Problems

| Problem | Area | Posted | Status | Folder |
|---|---|---|---|---|
| Equidecomposability of hive polytopes with lattice polytopes | math.CO | 2026-10-21 | Open | [problems/hive-polytope-equidecomposability](problems/hive-polytope-equidecomposability/) |
| Sidorenko's inequality for bipartite graphs without 4-cycles | math.CO | 2026-10-22 | Open | [problems/sidorenko-without-4-cycles](problems/sidorenko-without-4-cycles/) |
| Sharp spectral-deficit stability for triangle-free graphs | math.CO | 2026-10-22 | Open on exactory; a proof checked in Lean is in [attempts/triangle-free-spectral-stability](attempts/triangle-free-spectral-stability/) | [problems/triangle-free-spectral-stability](problems/triangle-free-spectral-stability/) |

## Proof attempts

| Claim | Outcome | Lean | Folder |
|---|---|---|---|
| $D(G)\le3(e(G)-\lambda(G)^2)$ for every triangle-free graph $G$ ($D$: edit distance to complete bipartite graphs plus isolated vertices; $\lambda$: spectral radius) | Proved; the constant 3 is sharp | Complete, with the formal statement checked by `lake comparator` | [attempts/triangle-free-spectral-stability](attempts/triangle-free-spectral-stability/) |
| Dittert's conjecture for $5\le n\le15$ | Proved by an attributed computer-assisted proof: the main argument for $7\le n\le15$ is due to Hongyuan Lu and Pedro Paulo Marques do Nascimento; this attempt adds exact certificates for $n=5,6$ and exact coverage checks | Partial | [attempts/dittert-conjecture](attempts/dittert-conjecture/) |
| A quantitative van der Waerden inequality: $\operatorname{per}(B)\ge\frac{n!}{n^n}\bigl(1+\frac14\lVert B-J_n/n\rVert_F^2\bigr)$ for doubly stochastic $B$ | Partially proved: constant $1/(2n)$ for every $n$, and the sharp constant $1/4$ at $n=3$ | None | [attempts/quantitative-van-der-waerden](attempts/quantitative-van-der-waerden/) |
| The King-Tollu-Toumazet conjecture: stretched Littlewood-Richardson polynomials $c^{t\lambda}_{t\mu,t\nu}$ have nonnegative coefficients | Open. Proved by exact computation with two independent programs for at most 6 parts and $\lvert\lambda\rvert\le30$; computational evidence for 7 parts | None | [attempts/stretched-lr-nonnegativity](attempts/stretched-lr-nonnegativity/) |
| Erdős problem 124 with a positive cutoff: every large integer is a sum of distinct powers $d^j$, $j\ge k$, for admissible base sets $D$ | Open. Fifteen partial results, among them completeness theorems for families of base sets | None | [attempts/erdos-124](attempts/erdos-124/) |
| No Barker sequence of length $4u^2$ for the 237,807 values $u$ of the Borwein-Mossinghoff list | Open. Reduced by exact computation to 8,125 values; a small record | None | [attempts/barker-sequences](attempts/barker-sequences/) |
| Infinitely many elliptic curves $E/\mathbb{Q}$ with distinct $j$-invariants, $E(\mathbb{Q})_{\mathrm{tors}}\cong\mathbb{Z}/5\mathbb{Z}$, and exact rank 5 | Open unconditionally. Five theorems via cyclic $5$-isogeny descent on $X_1(5)$, including unconditional $\operatorname{rank} E_{t(k)}(\mathbb{Q}(C'))=5$ (resolving Section 4 of `arXiv:2611.28977v2`), Eroshkin generic rank $\le 4$, conditional exact ranks 5 and 4, and GRH-free exact rank 5 at $k=-2$ (Zenodo `10.5281/zenodo.25079598`) | None | [attempts/elliptic-curves-torsion-z5-exact-rank-5](attempts/elliptic-curves-torsion-z5-exact-rank-5/) |
| Sign-preserving planar spectral price $\sigma_2(H_k)$ and approximate/exact sign-rank of Walsh-Hadamard matrices (Exactory Problem `487b3022`) | Open unconditionally for $(\sigma_2(H_k)-2k)/\log_2 k\to\infty$. Two standalone preprints: (1) unconditional $r_K = \operatorname{rk}_{\pm,0.01}(H_K) > K^{1+1/53}$ ($K\ge 10^{30000}$), odd-$k$ $\operatorname{rk}_{\pm}(H_k) > (40000/36071)\sqrt{N}$, even-$k$ Schur/W4 barriers, and finite Crofton exclusions (Zenodo `10.5281/zenodo.25726966`); (2) all-$k$ construction breaking Amano's $b_*$ to $< 2.315141645\,k + O(\log_2 k) + 17$, universal QR-entropy obstruction $> 2.31507$, unrestricted $\cos(2\pi/7)\log_2 m - O(\log_2\log_2 m) - 51$, and structural frontier (Zenodo `10.5281/zenodo.25727413`) | Partial (14,227 lines across two Lean 4 libraries, zero `sorry`, zero custom axioms) | [attempts/walsh-hadamard-sign-spectral-price](attempts/walsh-hadamard-sign-spectral-price/) |

## How to read a folder

Start with the folder's `README.md`: it gives the statement, the outcome and how the outcome was
checked. One layer deeper:

- `paper/` holds a human-readable write-up (PDF and TeX source).
- `lean/` (in an attempt) holds a Lean 4 project with the proof; `formal/` (in a problem) holds the
  formal statement of the problem.
- `record/` holds the working material: studies, journals, reviews, scripts and the logs of checks.
  In copied record files, local absolute paths are replaced by placeholders such as `<workspace>`.
  Any other change to a copied file is stated in the README of its folder.

## How the problems and attempts were made

The math-conjecturer harness explores an area, compares candidate problems, states one exactly,
searches the literature for prior work, makes a bounded attempt on it, writes the case for its
value, obtains independent reviews and posts it on the
[mathematics section of exactory.ai](https://www.exactory.ai/math). The math-solver harness plans
strategies for a stated proposition, records every move in a journal, admits computations only
with a stated purpose, has each proof reviewed independently, and formalizes results in Lean when
asked. Both harnesses are open source under the MIT license in
[exactory/exactory-client](https://github.com/exactory/exactory-client). The language models that
did the work (Claude models of Anthropic, and GPT models of OpenAI run through Codex) are named in
each folder.

## What the status words mean

- **Proved**: a complete proof is in this repository and passed the checks that its folder lists.
  It has not been peer reviewed unless the folder says so.
- **Checked in Lean**: the Lean kernel accepts the stated theorem, and `#print axioms` lists only
  `propext`, `Classical.choice` and `Quot.sound`. Whether the Lean statement says what the
  mathematical statement says is a separate question; each `lean/README.md` explains the
  definitions so that a reader can judge it.
- **Open**: no proof or disproof is known to us; the problem's folder describes the literature
  search behind this.

## Corrections

Please report errors, gaps, prior work and counterexamples through GitHub issues or by email to
Ryosuke Shiroshita (Ryosuke.Shiroshita@exactory.ai).

## License

Text is licensed under CC BY 4.0 and code under the MIT License; see [LICENSE.md](LICENSE.md).
