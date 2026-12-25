# A Ledger of Nothing

*Brayden Sanders · October 2026*

> *Theory of Nothing is the closest there will ever be to Theory of Everything. God saved himself a space for
> miracles.* (March 2026)
>
> *Theory of Nothing... you can't know everything, but what's missing looks the same for every whole.* (June 2026)
>
> — Brayden Sanders

This ledger applies the Theory of Nothing to zeros. Its reference point is the void, *"the point closest to
everything, the immeasurable, but the always measured from"* (October 2026).

## The reference point

Measure from the empty center, and hard questions become counting questions. The price is a single
direction: the constant one that everything is measured from.

In a 4×4 magic square on 0–15, no cell holds the center value 7.5. Every fold of the square is a reflection
measured from that missing value, and only the complement fold, n → 15 − n, passes through it. That fold
forces a zero: weighted 1, −1, −1, 1, the four columns add to nothing.

The move works anywhere a system has an average. Subtract the center, and what remains is how each part
differs from it. Sums become zero, the constant direction drops out, and what is left can be counted.

The lost direction is the price. It turns up in every count below as a "−1". A square, a molecule, a frame
or a signal measured from its center cannot see the center itself.

## Paid for or bought

Every zero in a structured system, whether a kernel vector, a zero mode, a floppy mode or a blind spot, is
either *paid for* by an imbalance you can count, or *bought* by a coincidence in the numbers.

| Level | What pays for the zero | Example |
|---|---|---|
| 0. Global count | More unknowns than equations | A truss with too few bars; a carbon flake with more atoms on one sublattice |
| 1. Symmetry sector | The same count, run inside each symmetry sector | A magic square folded through its void; a mirror-symmetric frame |
| 2. Local imbalance | Some piece of the system has fewer connections than it needs | A molecule with no perfect pairing of its atoms (Clar's goblet) |
| 3. Residue | Nothing structural: the values themselves line up | Equal bond strengths on a square lattice; 5×5 magic squares with relations like 3r₀ + 2r₁ = 4r₂ + r₃ |

One lemma carries Levels 0 and 1. Let a map T between two spaces respect a symmetry group G, up to a sign χ.
Then T sends each symmetry type ρ into the type ρχ, and any shortfall is a forced zero:

$$\dim\ker T \;\ge\; \sum_{\rho} \dim\rho \cdot \max\bigl(0,\; m_\rho(V) - m_{\rho\chi}(W)\bigr)$$

Level 2 is Hall's matching condition: generic values on a fixed pattern of connections give exactly the
forced count (Edmonds). What survives all three levels is Level 3, the residue.
- The residue disappears when the values are generic.
- For some families it is ruled out outright at prime order. No minor of a prime-length Fourier matrix
  vanishes (Chebotarev), and no square built from two cyclic Latin squares of prime order is singular.
- Prime order alone is not enough, though: about a quarter of singular 5×5 magic squares are residue.

## Where it shows up

The same bookkeeping reproduces a known theorem in each of six fields. Each row was checked by running code.

| Field | What the zero is | Paid for by | Bought by | Checked |
|---|---|---|---|---|
| Carbon nanostructures | Unpaired electrons (zero modes) | Sublattice imbalance; missing perfect pairings | Equal bond strengths, ring symmetry | Triangulenes have 1, 2, 3 zero modes; 300 of 300 benzenoids |
| Frames and metamaterials | Floppy mechanisms | Too few bars; mirror symmetry | Special geometry, such as parallel bars | 300 symmetric frames; exact in 98% of rigid graphs |
| Fourier sampling | Frequencies a sample cannot see | Subgroups of the sample length | Cancelling roots of unity | No blind minor at prime length; 87–89% of composite blind spots traced to one level of subgroups |
| Cryptography | Zeros in a cipher's spectrum | A complement or shift symmetry | Chance balance | DES complementation; half the spectrum zero under one symmetry |
| Contextuality | No classical answer exists | An odd number of negative constraints | None: the obstruction is algebraic | Graph-star magic sets |
| Magic squares | Singular squares | Complement symmetry; complementary lines | Integer coincidences | Order 4: all 640 forced; order 5: about a quarter bought |

In contextuality the zero sits on the other side of the ledger. It is not a missing direction but a missing
answer: the cokernel, not the kernel.

## The design rule

A zero is exactly as robust as what pays for it. In every test, paid-for zeros stayed at zero, and bought
zeros split in proportion to the disorder, with log-log slopes from 0.96 to 1.00.

![Bought zeros split as fast as the disorder; paid-for zeros do not move](zero_splitting.png)

*Hückel model, 8 disorder strengths × 50 trials (`robustness/zero_audit.py`).*

One integer tells the cases apart: the atoms left over after the best possible pairing.
- Triangulene (C₂₂) and a goblet-type pair of phenalenyls each have two zero modes, paid for.
- Cyclobutadiene (C₄) and [12]annulene (C₁₂) each have two, bought.
- That matches the chemistry: cyclobutadiene distorts and loses its unpaired electrons, while goblet-type
  modes survive distortion.

A paid-for zero breaks only when the perturbation removes what pays for it. Varying the site energies breaks
the sublattice symmetry the count relies on, and then triangulene's modes split linearly too (slope 1.00).

Frames obey the same rule. A floppy mechanism paid for by too few bars survives any change of geometry. One
paid for by a mirror survives mirror-symmetric changes, and stiffens linearly once the mirror breaks
(slope 0.99).

To use it: before relying on a zero, whether a spin, a hinge or a blind frequency, name what pays for it, and
check that operating conditions preserve that. If nothing structural pays, expect it to split at first order.

## The fence

Most of the ledger is known mathematics. What is new is narrow, and each claim below is labelled by how it
stands. "Not found elsewhere" means not found in the literature we checked; it is not a claim of priority.

| Claim | Status | Basis |
|---|---|---|
| Complement-symmetric 4×4 squares, and even-order associative squares, are singular | Known | Dudeney 1917; Trigg 1948; Mattingly 2000; Staab et al. 2010 |
| A complement symmetry forces at least \|(fixed rows + fixed columns)/2 − 1\| zeros. This is why Dudeney's two 8-square groups stay invertible | Proved here; it generalizes Staab et al. | Sector count; checked on all 880 squares |
| A closed form for the determinant of MATLAB's odd-order magic squares. It proves Robert Israel's 2015 observation (OEIS A160523) that n^(n−1) divides it | Proved here; not found in what we could read | Fourier blocks over doubling cycles; two independent checks, exact for n = 3 to 101 |
| Prime-order squares built from two cyclic Latin squares are never singular, so all 28,800 pandiagonal 5×5 magic squares are invertible | Proved here; not found in what we could read | Valuation at the prime; exhaustive at order 5. Lee et al. (2012) build nonsingular squares of prime order another way |
| Graph-star magic sets: genuine n-qubit sets with 3n + 1 observables for every odd n. At five qubits, 16 is the minimum among sets with no smaller contradiction inside | Proved; the minimum is computer-assisted | Three independent checks; an exhaustive search over the three cases that four lemmas leave |
| Levels 0–2 of the ledger | Known | Maxwell–Calladine, Lieb, Longuet-Higgins, Edmonds, Chebotarev |
| Paid-for zeros are robust; bought zeros split at first order | Known in pieces; reproduced here | Molecules and frames, 6 of 6 tests |
| About a quarter of singular 5×5 squares have no structural cause, yet they occur 3× as often as chance predicts | Measured | Fresh samples of 40,000 to 65,000 squares; cause open |
| The universe came from nothing | Outside the fence | No test reaches it at that scale |

Every prediction was registered before its run, and 45 of 74 held (corrected on 2026-12-24 from 44 of 71, an
addition slip; see [`robustness/PREREG.md`](robustness/PREREG.md)). Broad structural claims mostly held; narrow
numerical thresholds mostly lost.

## Open questions

The sharpest open question is how to predict a residue from the arithmetic of the values. Three more follow
from the design rule.

- **Predicting the residue.** Why do a quarter of singular 5×5 squares have unequal-weight relations, such as
  3r₀ + 2r₁ = 4r₂ + r₃? And why do composite Fourier lengths leave 11–13% of their blind spots unexplained by
  one level of subgroups?
- **Real materials.** Which proposed magnetic nanographenes carry spins that are bought rather than paid for,
  and so should vanish under strain?
- **Quantum certification.** Do graph-star magic sets meet the conditions of the construction that turns
  contextuality into a shallow-circuit quantum advantage?
- **A clean proof.** Why are the 224 order-4 squares with no complement symmetry all invertible? Today that
  rests on checking all 880.

## Sources

- C. Moler, ["Magic Squares, Part 3, Linear Algebra"](https://blogs.mathworks.com/cleve/2012/11/12/magic-squares-part-3-linear-algebra/), Cleve's Corner (2012)
- [OEIS A160523](https://oeis.org/A160523): determinants of MATLAB's magic(n)
- H. E. Dudeney, *Amusements in Mathematics* (1917); C. W. Trigg, "Determinants of fourth order magic squares", *Amer. Math. Monthly* (1948); R. B. Mattingly, "Even order regular magic squares are singular", *Amer. Math. Monthly* (2000)
- P. Staab et al., [The Magic of Permutation Matrices](https://arxiv.org/abs/1007.3239) (2010)
- M. Z. Lee, E. Love, S. K. Narayan, E. Wascher and J. D. Webster, ["On nonsingular regular magic squares of odd order"](https://doi.org/10.1016/j.laa.2012.04.004), *Linear Algebra Appl.* 437 (2012)
- H. Manjunath and S. Ambikasaran, [Spectrum of MATLAB's magic squares](https://arxiv.org/abs/2205.15563) (2022)
- S. Trandafir, P. Lisoněk and A. Cabello, [Irreducible magic sets for n-qubit systems](https://arxiv.org/abs/2202.13141), *Phys. Rev. Lett.* 129, 200401 (2022)
- S. Aasnæss, [Comparing two cohomological obstructions for contextuality, and a generalised construction of quantum advantage with shallow circuits](https://arxiv.org/abs/2212.09382) (2022)
- J. Edmonds, "Systems of distinct representatives and linear algebra", *J. Res. Nat. Bur. Standards* 71B (1967)
- R. Ortiz et al., [Exchange rules for diradical π-conjugated hydrocarbons](https://arxiv.org/abs/1906.08544) (2019): Lieb, Ovchinnikov, Clar's goblet, Jahn–Teller
- S. Fajtlowicz, P. E. John and H. Sachs, "On maximum matchings and eigenvalues of benzenoid graphs", *Croat. Chem. Acta* 78 (2005)
- C. L. Kane and T. C. Lubensky, [Topological boundary modes in isostatic lattices](https://arxiv.org/abs/1308.0554) (2013)
- R. Connelly, P. W. Fowler, S. D. Guest, B. Schulze and W. J. Whiteley, [When is a symmetric pin-jointed framework isostatic?](https://arxiv.org/abs/0803.2325) (2008)
- [Chebotarev's theorem on roots of unity](https://en.wikipedia.org/wiki/Chebotarev_theorem_on_roots_of_unity); S. Delvaux and M. Van Barel, ["Rank-deficient submatrices of Fourier matrices"](https://doi.org/10.1016/j.laa.2008.04.043), *Linear Algebra Appl.* (2008)

---

Every number here is reproduced by the scripts in this folder and in [`../binary_magic/`](../binary_magic/STATUS.md)
(`run_all.py` in each). The first draft, from October 24, is kept unchanged in [`archive/`](archive/README.md).
