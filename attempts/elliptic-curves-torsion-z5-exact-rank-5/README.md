# Elliptic curves over Q with torsion Z/5Z and exact rank 5

| | |
|---|---|
| Claim | Do there exist infinitely many elliptic curves $E/\mathbb{Q}$, with pairwise distinct $j$-invariants, such that $E(\mathbb{Q})_{\mathrm{tors}} \cong \mathbb{Z}/5\mathbb{Z}$ and $\operatorname{rank} E(\mathbb{Q}) = 5$? |
| Outcome | Open unconditionally. Five theorems, a sieve corollary, six unconditional fiber bounds, and five structural barriers proved via uniform cyclic $5$-isogeny descent on $X_1(5)$, including an unconditional proof of $\operatorname{rank} E_{t(k)}(\mathbb{Q}(C')) = 5$ resolving Section 4 of Dujella and Peral (`arXiv:2611.28977v2`). |
| Formal verification | None. All polynomial identities, resultants, finite-field witnesses, quintic discrete-logarithm matrices, CRT congruence classes, and rational points are checked in exact arithmetic with Python 3.11 and SymPy (`488` exact assertions in `work/reviews/indep_audit_paper1.py`, `0` failures). |
| Zenodo record | [10.5281/zenodo.25079598](https://doi.org/10.5281/zenodo.25079598) (concept DOI `10.5281/zenodo.25079597`), published 2026-12-11. |
| Related problem | None in this repository. |
| Made by | `exactory.ai` AI research system, 2026-12-10 to 2026-12-11. No human mathematician has peer-reviewed the paper. |

## Files

- [`paper/executive-summary.pdf`](paper/executive-summary.pdf) ([`.tex`](paper/executive-summary.tex)): two-page executive summary of the results, method, verification, and limits.
- [`paper/main.pdf`](paper/main.pdf) ([`.tex`](paper/main.tex), [`references.bib`](paper/references.bib), [`abstract.txt`](paper/abstract.txt)): full 22-page preprint matching the Zenodo deposit (`paper.pdf`, MD5 `810a92072e05aa44533af9c8b162fda5`).
- [`work/`](work/): five primary Python 3.11 + SymPy verification scripts (`verify_all_theorems.py`, `verify_eroshkin_exact_rank4.py`, `build_schinzel_classes.py`, `reprove_thm12.py`, `verify_fixes.py`) and 21 exploratory C search programs (`search_*.c`) summarized in Section 8.
- [`work/reviews/`](work/reviews/): independently authored blind computational audit scripts (`indep_audit_paper1.py` auditing `paper/main.tex` directly; `indep_audit.py` from the earlier draft audit).

## Main results

1. **Theorem 1.1 (Unconditional exact generic rank 5 on $C'$):** On the genus-one curve $C' : w^2 = -5(3k^4 + 116k^3 - 218k^2 - 116k + 3)$ of Dujella and Peral (`arXiv:2611.28977v2`, Theorem 3), $\operatorname{rank} E_{t(k)}(\mathbb{Q}(C')) = 5$ unconditionally ($r_D = 1$, $r_{Dh} = 0$), avoiding finite-field point counting over $\mathbb{F}_{13^8}$ and $\mathbb{F}_{13^{10}}$. Remark 3.1 gives point-count-free re-proofs of generic rank $\le 4$ for Theorems 1 and 2 of Dujella and Peral.
2. **Theorem 1.2 (Unconditional generic rank upper bound for Eroshkin's family):** For Eroshkin's degree-12 family $E_{-s(T)}/\mathbb{Q}(T)$, $E(\mathbb{Q}(T))_{\mathrm{tors}} \cong \mathbb{Z}/5\mathbb{Z}$ and $\operatorname{rank} E(\mathbb{Q}(T)) \le 4$ unconditionally, with invariant-subfield rank $r_1 = 1$ witnessed by the explicit section $P_1(z) = ((4 - z)/(4(z - 5)), (z - 3)/(12(z - 5)))$.
3. **Theorems 1.3 and 1.4, Corollary 1.5 (Fixed-prime saturation over $\mathbb{Q}$):** Prescribing eight fixed primes $q_1, \dots, q_8 \equiv 1 \pmod 5$ dividing the degree-16 discriminant factor $f_{10}(k)$ on Dujella and Peral's second degree-8 family saturates the $5$-isogeny Selmer matrix ($\det M_8 = -2 \equiv 3 \pmod 5$), avoiding quintic residue symbols at the moving prime. Under Schinzel's Hypothesis H plus either parity or finiteness of $\Sha(E/\mathbb{Q})[5^\infty]$, infinitely many distinct $j$-invariants have torsion $\mathbb{Z}/5\mathbb{Z}$ and exact rank $5$ (Theorem 1.3). Under Schinzel's Hypothesis H alone, infinitely many have exact rank $4$ and $\Sha(E/\mathbb{Q})[5] = 0$ (Theorem 1.4). Unconditionally, Halberstam and Richert's weighted sieve gives infinitely many specializations with rank in a finite interval $[4, 3 + s]$ (Corollary 1.5).
4. **Theorem 1.6 and Remark 6.1 (Unconditional GRH-free fibers):** At $k = -2$ ($t_0 = -2641/20160$), $E_{t_0}(\mathbb{Q}) \cong \mathbb{Z}/5\mathbb{Z} \oplus \mathbb{Z}^5$ and $\Sha(E_{t_0}/\mathbb{Q})[5] = 0$ unconditionally without GRH, BSD, or floating-point heights. Remark 6.1 adds unconditional bounds at $k = 3/2, 4, 5, 9$ on Theorem 2 and $k = -23, -19/8$ on $C'$.
5. **Proposition 1.7 (Five structural barriers on $X_1(5)$):** Unconditional obstructions explaining why $2$-isogeny descent, quadratic twists, linear-form prime-value theorems, and abelian reciprocity do not transfer directly to $X_1(5)$.
6. **Section 8 (Exploratory searches):** 21 C programs scanning over $1.53 \times 10^6$ $3+$-split quadratic twists on DP1/DP2 plus Klein-four, Galois-cover, degree-3 moduli, and 48-prime exact $5$-Selmer scans; no new rank-$\ge 5$ genus-zero or rank-$\ge 6$ genus-one family emerged.

## Reproducing all theorem checks

Requires Python 3.11+ with `sympy` installed. From this directory:

```bash
python3 work/verify_all_theorems.py
python3 work/verify_eroshkin_exact_rank4.py
python3 work/build_schinzel_classes.py
python3 work/reprove_thm12.py
python3 work/verify_fixes.py
python3 work/reviews/indep_audit_paper1.py
```

To compile any exploratory C search program in `work/`:

```bash
clang -O3 -pthread work/<script>.c -lm -o /tmp/<bin>
```

## Limits and known errata

- The unconditional infinitude question for exact rank $5$ with torsion $\mathbb{Z}/5\mathbb{Z}$ remains open.
- No Lean formalization exists, and no human mathematician has peer-reviewed the paper.
- Corollary 1.5 cites Halberstam and Richert, Theorem 10.4, secondhand via Melistas (`arXiv:2408.02419v1`, Theorem 2.7) and leaves $s$ uncomputed.
- The exploratory C searches in Section 8 are heuristic and were not independently re-executed during the final audit.
- Two minor errata in Zenodo v1 (`10.5281/zenodo.25079598`) do not affect any theorem: the exploratory script `work/search_wedges_exact.c` listed in Table 2 omits a scalar multiplier $d_0$, and Section 9 names the Zenodo archive `sources.zip` instead of its uploaded filename `supplementary-sources.zip`.
