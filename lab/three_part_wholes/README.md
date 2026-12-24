# Three-part wholes: a three-qutrit erasure code under loss and heat, and three-body chaos

A lab strand from Brayden's working session of 2026-12-23. In that session Brayden said a sentence, the chat
matched it to named physics and ran a small script, and Claude Code then did the follow-up tasks that
the session's handoff listed (the handoff itself is not included). The chat's five scripts and their
printed results are in [`chat_2026-12-23/`](chat_2026-12-23/).
**Everything here restates published physics, except the isolation theorem in T5 (an argument plus an
exact computation, which may also be known).** Nothing here is a registered round. Expectations for
T3 to T5 were written down before those scripts ran ([`EXPECTATIONS_BEFORE_RUNNING.md`](EXPECTATIONS_BEFORE_RUNNING.md)),
but not committed. This document is for physicists. The essay for church readers is separate:
[`ESSAY_OUTLINE.md`](ESSAY_OUTLINE.md).

Brayden's frame and wording: *terminal versus eternal information*. What a part holds alone is
terminal; what only the relations hold is eternal.

## What stands

| | question | answer | script |
|---|---|---|---|
| T1 | Can two parts do what three do? | **No.** For any encoding of a quantum message, share(S) + share(rest) = 1 (≤ 1 if anything is thrown away), so surviving the loss of either of two parts would need two full copies (no-cloning). Three is the minimum, and the parts need three levels: no such code exists with two-level parts | [`two_parts.py`](two_parts.py) |
| T2 | Is B4's five-part formula right? | **Yes**, to 2e-15, simulated for the five-qubit and five-qutrit codes under flagged loss | [`five_part_code.py`](five_part_code.py) |
| T3 | Does the three-part code still help when heat does not say which part it hit? | **No, for reading the message back:** it is worse than one part alone in all 36 settings (two noise models, three temperatures, six strengths). It stays ahead on the information measures in 29 of 36 and works as an alarm | [`unlocated_noise.py`](unlocated_noise.py) |
| T4 | Three bodies, as an ensemble without softening | **Known physics, reproduced.** 91% of 1,000 free-fall triples break into a pair plus one within 200 crossing times (half within 27). Small differences grow e-fold about once per crossing time (quartiles 0.68 and 1.30 per crossing time), in every run. Two bodies grow only like a power of time | [`three_body_ensemble.py`](three_body_ensemble.py) |
| T5 | Can a path built from two-part interactions reach the code with no fragile middle? | **No, and no path of any kind can.** The code is isolated among the states that are safe against losing B and against losing C (exact computation). But the fragility can be made small: the best two-part path found loses at most 1.4% of the message at its worst moment, against 9.6% on B3's path | [`two_part_paths.py`](two_part_paths.py), [`perfect_codes.py`](perfect_codes.py) |
| T6 | Essay outline | Separate document. It opens with T3's failure | [`ESSAY_OUTLINE.md`](ESSAY_OUTLINE.md) |

## The objects

**The code.** One qutrit of message, three qutrit parts (Cleve, Gottesman and Lo 1999):
|j⟩ ↦ Σ_k |k⟩|k + j⟩|k + 2j⟩ / √3, arithmetic mod 3. Read it as a line: the message j is the slope, part x
holds the height k + jx at x = 0, 1, 2, and the intercept k is in superposition. One height says nothing
about the slope, and any two fix it. This is a Reed–Solomon structure, and it is why the parts need three
levels: three parts need three distinct places x.

**Shares.** A reference R holds the message's partner. The share of a set S of parts is
I(R:S)/(2 log 3): 1 means S holds the message, 0 means S alone is pure noise. For a pure state of R and
all the parts, S(RS) = S(rest) and S(R rest) = S(S), so **share(S) + share(rest) = 1**. This is the
identity behind B3's "sum = 1.000" column and behind every result below.

## T1. Two parts versus three

- **Random encodings into two parts**, 2,000 each, parts 3×3, 9×9 and 3×27: share(A) + share(B) = 1 to
  1e-15. The best worst case found is 0.5000 for 3 × 3 and 9 × 9 parts and 0.1058 for 3 × 27, never above
  one half. With a discarded environment the sum stays below 1 (largest 0.49). Surviving the loss of A
  needs share(B) = 1, which forces share(A) = 0, so no two-part encoding survives the loss of either
  part. This is no-cloning (Wootters and Zurek 1982; Dieks 1982).
- **The repetition encoding** |m⟩ ↦ |m⟩|m⟩ gives each part exactly one half (0.5000), the most both can
  have at once. Each part keeps the basis label, the copyable half. For a classical symbol (R dephased), the same encoding gives each
  part the whole message (1.0000 and 1.0000). Classical information survives the loss of either of two
  parts; quantum information cannot.
- **Three parts.** The code gives single parts 0.0000 and pairs 1.0000. For random three-part encodings,
  share(X) + share(other two) = 1 to 1e-15. So for three parts, "survives any one loss" and "each part
  alone is noise" are the same property. This is the quantum Singleton bound n − k ≥ 2(d − 1) at k = 1,
  d = 2, which gives n ≥ 3 (Knill and Laflamme 1997; Rains 1999).
- **Two-level parts.** A search over all encodings of a qubit into three qubits (12 starts) stalls with a
  leak of 0.25 and a single-part share of 0.18. For qutrits the same search reaches zero. The reason is a
  theorem: such a qubit code, together with R, would be a four-qubit state with every pair maximally mixed,
  and Higuchi and Sudbery (2000) proved there is none. The qutrit code with R is exactly such a four-qutrit
  state.

## T2. Five parts under flagged loss

The five-qudit code (stabilizers X Z Z⁻¹ X⁻¹ I and their cyclic shifts; for qubits, Laflamme et al. 1996
and Bennett et al. 1996) was built from its stabilizers and checked: every two parts give a share within
6e-16 of zero, and every three give 1.000000. B4's flagged-loss model was then simulated with the full density matrix
(486 dimensions for qubits, 3072 for qutrits):

| p | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.8 |
|---|---|---|---|---|---|---|---|
| five parts, simulated = formula | 0.99144 | 0.94208 | 0.83692 | 0.68256 | 0.50000 | 0.31744 | 0.05792 |
| three parts | 0.97200 | 0.89600 | 0.78400 | 0.64800 | 0.50000 | 0.35200 | 0.10400 |
| one part | 0.900 | 0.800 | 0.700 | 0.600 | 0.500 | 0.400 | 0.200 |

The largest difference between simulation and formula is 2.3e-15. All curves cross at p = 1/2, as the
erasure channel's quantum capacity max(0, 1 − 2p) requires (Bennett, DiVincenzo and Smolin 1997).

## T3. Unlocated noise: the code loses

B4 told the receiver which part was lost. Here nobody is told. Each qutrit either is **replaced** with
probability λ by a thermal state τ_T, or is **damped** toward τ_T (a Lindblad ladder with detailed balance,
for time γt). τ_T is the thermal state of levels 0, 1, 2 with gap 1; T = 0 is the ground state and T = ∞
is I/3.

The decisive measure is F*, the **best one-shot recovery fidelity**: how faithfully the message can be
read back from one copy, maximised over every possible recovery. It is a semidefinite programme, solved
by L-BFGS and certified by a dual point to within 3e-6 in every cell. At T = ∞ it agrees to 8 digits with
an exact enumeration of all 729 Pauli errors.

| noise | λ or γt | F* one part | F* code | coherent information one / code | clean-run fidelity (code as alarm) |
|---|---|---|---|---|---|
| replace, T = ∞ | 0.03 | 0.9733 | **0.9475** | +0.838 / +0.912 | 0.99972 |
| replace, T = ∞ | 0.10 | 0.9111 | **0.8311** | +0.559 / +0.672 | 0.99636 |
| replace, T = ∞ | 0.30 | 0.7333 | **0.5467** | −0.033 / −0.061 | 0.94872 |
| replace, T = 0 | 0.03 | 0.9733 | **0.9694** | +0.861 / +0.953 | 0.99971 |
| replace, T = 1 | 0.10 | 0.9111 | **0.8613** | +0.576 / +0.702 | 0.99633 |
| damp, T = 0 | 0.10 | 0.9063 | **0.8955** | +0.700 / +0.848 | 0.99901 |
| damp, T = 1 | 0.30 | 0.7580 | **0.6972** | +0.280 / +0.379 | 0.94436 |
| *flagged loss (B4), for contrast* | 0.03 | 0.9733 | 0.9976 | | |

- **Reading the message back, the code loses in all 36 cells** (two channels × T ∈ {0, 1, ∞} ×
  six strengths), and on every row of B4's own temperature scale (λ = e^(−1/T), T/gap from 0.2 to 3.0). To
  first order at T = ∞ it gives 1 − 16λ/9 against 1 − 8λ/9. The reason is that the code has distance 2. It
  detects one hit but cannot say which part was hit; the three candidates differ by a logical operation,
  and guessing is right one time in three.
- **Information measures go the other way at light and moderate noise.** The coherent information and B4's
  mutual-information share favour the code in 29 of 36 cells. The code trails in the other 7, all at
  the heaviest noise (λ or γt of 0.3 or 0.5). The syndrome narrows an invisible error down to one of
  three, which is worth something only across many copies with further coding, never on one copy. B4 measured mutual information, which is why its
  flagged result did not warn of this.
- **As an alarm the code works.** At λ = 0.01 it accepts 97.4% of runs (2.6% flagged, against 3λ·8/9 =
  2.7% expected), and the accepted runs have fidelity 0.99997.
- **The honest one-line version:** with a flag the code protects, and without one it only detects. The
  flag, not the three parts, carried B4's result.

## T4. Three bodies without softening

**Standard names and prior work first.** This is the free-fall three-body problem: three equal masses
released at rest (Agekyan and Anosova 1967, 1969; Anosova 1986). Such triples break into a pair and an
escaper, and until then small differences between nearby runs grow exponentially (a finite-time Lyapunov
exponent). Careful modern versions exist. Boekholt, Portegies Zwart and Valtonen (2020) followed free-fall
triples in arbitrary precision and measured how far they amplify small differences. Manwadkar, Trani and
Leigh (2020) took apart their lifetime distribution. Valtonen and Karttunen (2006) is the textbook. This
section restates that physics at double precision and adds nothing to it.

**Setup.** 1,000 triples: A = (−1/2, 0), B = (1/2, 0), C uniform in the Agekyan–Anosova region (every
triangle shape once), scaled to energy −1 (G = m = 1), so the crossing time is T_cr = 5.51. No softening.
The integrator is the logarithmic-Hamiltonian leapfrog (Mikkola and Tanikawa 1999; Preto and Tremaine
1999), composed to fourth order (Yoshida 1990), with the exact tangent map carrying the small difference.
Runs stop at breakup or at 200 T_cr. Everything was run at two step sizes.

| | step 5e-4 | step 1e-3 |
|---|---|---|
| broke into a pair plus one by 10 / 30 / 100 / 200 T_cr | 23.9 / 49.7 / 82.0 / 91.4% | 23.8 / 48.7 / 80.2 / 91.0% |
| breakup time, quartiles (T_cr) | 9.6, 26.3, 58.2 | 9.6, 26.7, 57.4 |
| pair left behind: median semi-major axis, eccentricity | 0.378, 0.776 | 0.379, 0.800 |
| growth rate of small differences, quartiles (per T_cr) | 0.68, 1.00, 1.30 | 0.66, 1.01, 1.33 |
| runs whose differences grew | 100% | 100% |

- **Breakup.** Half the triples break up within about 27 crossing times, and 91% within 200. The other 8.6%
  are still together at 200 T_cr: the lifetimes have a long tail.
- **Growth.** Small differences grow by a factor e about once per crossing time (median rate 1.00 per
  T_cr). The quartiles, 0.68 and 1.30, are a factor of 1.9 apart, and every run grows. Runs that live longer
  grow more slowly: the median rate is about 2 per T_cr for lifetimes under 10 T_cr and about 0.4 beyond
  100 T_cr. Manwadkar, Trani and Leigh link the long-lived tail to long excursions of one body ("Lévy
  flights"). That link was not tested here.
- **Two bodies.** Under the same integrator, an eccentric pair grows its differences only like a power of
  time: ln(growth) is 2.7, 4.7 and 5.9 at 10, 50 and 200 T_cr, so the rate falls to 0.03 per T_cr. That
  is what an integrable system does.
- **B5's own start, without softening,** breaks into a pair plus one at t = 8.7 (B5's time units),
  leaving a nearly radial pair (eccentricity 0.999). Differences grow by a factor of 100 by t = 5 and
  1.75e5 by t = 10. After the breakup they grow slowly: 7.3e5 at t = 20 and 2.2e6 at t = 60, against
  1.15e7 at t = 60 in B5's softened run. So B5's amplification is real, but most of it happens before
  t ≈ 9. B5 did not check for breakup.
- **Accuracy.** At the end of each run, the relative energy error has median 3e-11; the largest is 5.5e-6
  (15 runs above 1e-6).
  - During near-collisions, the energy cannot be evaluated accurately in absolute coordinates. 346 runs come
    within 1e-5 of a collision (the starting triangle has size about 1), 77 within 1e-7 and 2 within 1e-9.
  - The worst value seen at a routine check reached 2.7 in one run, and exceeded 1e-6 in 287. It comes
    back after the passage, so it reflects the passage, not a drift.
  - At equal lifetime, runs with and without near-collisions grow at similar rates: median 1.13 against
    1.24 per T_cr for lifetimes of 10–30 T_cr, and 0.90 against 0.89 for 30–100 T_cr. Near-collisions are
    commoner in long-lived runs (22% of runs under 10 T_cr, 53% beyond 100 T_cr). Leaving them out
    shifts the totals by selection alone.
  - The standard cures are chain regularization (Mikkola and Aarseth 1990, 1993) and extended precision
    (as in Boekholt et al.). Neither was used here.

## T5. The fragile middle cannot be removed

Setting as in B3: the message starts in A, with B and C in |0⟩, and the path ends at the code. The
**fragility** of a moment is max(I(R:B), I(R:C))/(2 log 3): the share lost if B alone or C alone is lost.
Loss of A is not counted, since A starts with everything.

- **B3's straight path** (one generic 27 × 27 unitary, so three-part terms are included) peaks at 0.091
  for B (B3's 0.909) and 0.096 for C, so its fragility is **0.096**.
- **A circuit of two-part gates reaches the code exactly:** put B in a Fourier state, C += B, B += A,
  C += 2A, reflect A, then A += B. Run continuously, every step has fragility 0.0000 except the last, A += B,
  which peaks at **0.234** at its midpoint. That last step is where A gives up the copy of the message
  that the earlier steps left in it. Ending instead with A += C keeps loss of B at exactly 0 and moves the
  whole 0.234 onto C. So fragility to losing *one named* part can be removed. B3 measured only loss of B.
- **The theorem: fragility to losing B or C cannot be removed, by any path at all.** Let S be the set of
  states, with R untouched, for which I(R:B) = I(R:C) = 0. It is a real algebraic set, invariant under
  local unitaries on R, A, B and C.
  - At the code, the linearised equations of S have a solution space of dimension exactly 33. This was
    computed in rational arithmetic: the rank is 129 out of 162 real directions. The orbit of the code under
    local unitaries also has dimension 33, and its directions satisfy the equations exactly. So the code
    is infinitesimally rigid in S.
  - By the slice theorem and the curve selection lemma, the code's orbit is then open in S. Being compact,
    it is a connected component of S.
  - "Message in A" is not in that orbit (its share in A is 1, against 0 on the orbit). So every path from
    it to the code leaves S.
  - Compactness gives more: there is a fixed ε > 0, such that every path reaches fragility ε somewhere.
    The argument gives no value for ε. For comparison, at "message in A" the safe directions number 89,
    and after the first three gates 47: there S is roomy.
  - The theorem holds for paths built from any interactions, two-part or not. It concerns this code and
    everything obtained from it by local changes on R, A, B and C. Are there other perfect three-qutrit
    codes? [`perfect_codes.py`](perfect_codes.py) found 20 from random starts. All 20 are this code up to
    local unitaries (best overlap 1.0000000000), and all 20 are rigid in the same way (33 against 33).
    That is numerical evidence, not a proof, that the theorem covers every such code.
  - If only loss of B is counted, the code is *not* isolated: the A += C route above reaches it with
    I(R:B) = 0 all the way. (The linearised count there is 89 against 33. A count alone could not have
    shown this, since a tangent space can be larger than the set it touches.)
- **A one-sided proof for controlled last steps,** which predates the theorem and is subsumed by it.
  Suppose the last step acts on A, controlled by B, with unitaries W_b(θ). Safety then requires every
  M = W_b′† W_b (b′ ≠ b) to vanish on one cyclic off-diagonal. A 3 × 3 unitary with that zero pattern is
  either diagonal or a shift times a diagonal: two disjoint closed sets. The path starts in the first
  and must end in the second, so it must leave the safe set.
- **How low can it go?** A search over paths in which all three pairs are coupled at once (4 to 8
  segments of constant couplings, optimised for a smooth maximum of the fragility with a penalty for
  missing the code) found much less fragile paths.
  - Starting from the circuit, the best path's largest fragility is **0.014**. From six random starts it
    is 0.025 to 0.044.
  - Every one of these paths ends within 6e-7 of a perfect code (summed single-part shares).
  - So two-part paths can be far gentler than B3's generic path (0.096) or the circuit (0.234). The
    starts did not agree on one value, so the floor may be lower still; the theorem says only that it is
    above zero.

## Expectations, scored

| | expected before running | outcome |
|---|---|---|
| E1 | one part alone: F* = 1 − 8λ/9 at every temperature (replace channel) | **held** (0.9733 at λ = 0.03 for T = 0, 1, ∞) |
| E2 | the code worse than one part at small λ, at every temperature; 1 − 16λ/9 at T = ∞ | **held** (0 of 36 cells; 0.9823 found against 0.9822 predicted at λ = 0.01) |
| E3 | information measures can still favour the code | **held** (29 of 36, for both) |
| E4 | as a detector, accepted runs 1 − O(λ²), about 3λ·8/9 discarded | **held** (0.99997; 2.6% against 2.7%) |
| E5 | most free-fall triples break up within 100 T_cr; a small fraction survives | **held** (82.0% by 100 T_cr; 8.6% intact at 200 T_cr) |
| E6 | growth rate positive in nearly every run, quartiles about a factor of two apart; two bodies show no exponential growth | **held** (positive in all 913 runs lasting 2 T_cr or more; quartiles 0.68 and 1.30; the pair's rate falls to 0.03 per T_cr) |
| E7 | B5's run changes in detail without softening, not in kind | **held in kind, with a correction:** without softening, B5's three bodies separate at t = 8.7, and most of the amplification comes before then |
| E8 | the four-gate circuit: zero fragility, then positive in the last step | **held** (0.0000 in five steps, 0.234 in the last) |
| E9 | controlled last steps cannot remove fragility (a proof) | **stands**, and is subsumed by the theorem |
| E10 | general two-part paths: leaned "cannot", at 60% | **cannot**, and it is proved for every path, not only two-part ones. But it can be made small: 0.014 on the best path found |

## What failed or was corrected

- **The code's protection does not survive unlocated noise** (T3). The handoff had flagged this worry ("it may
  give no protection there at all"), and it is now measured. One-shot reading is worse in every
  cell.
- **B4's mutual-information measure flattered the code.** On information measures the code looks ahead
  even where it cannot return the message.
- **B3's 0.909 was one-sided.** Loss of C peaks a little higher (0.904 surviving), and the one-sided
  version can be driven to zero by choosing which part the last step touches.
- **T4's energy check first looked alarming.** The worst energy error seen at any check exceeded 1e-6 in
  29% of runs, up to 2.7. Finer steps made those worst values larger, not smaller, because steps then land
  closer to the collision, and that pointed to the cause: evaluating the energy in absolute coordinates
  during near-collisions. At the end of each run the error is at most 5.5e-6.
- **B5's growth figure was for a softened system.** Without softening, its three bodies separate at
  t = 8.7, and most of the growth happens before then.
- **Re-runs.** All five chat scripts reproduce `chat_2026-12-23/RESULTS.txt`, except two printed "−0.000"
  values and B5's three-body energy drift: 2.8e-10 here against the quoted 2.5e-10. B5 is chaotic, and its
  growth factor agrees to six digits.

## How AI was used

Brayden set the questions and the frame. The chat session (Claude, by Anthropic) wrote the five scripts in
`chat_2026-12-23/` and the handoff. Claude Code (Claude Opus 5.5) wrote and ran every other script here,
wrote the isolation argument in T5, and drafted this page and the essay outline. No human has checked T5's
argument yet.

## Reproduce

Python with numpy, scipy, torch (T3, T5) and numba (T4). Each script prints what its log shows:

```
python two_parts.py               # T1, about 1 minute          -> two_parts.log
python five_part_code.py          # T2, about 1 minute          -> five_part_code.log
python unlocated_noise.py         # T3, about 10 minutes        -> unlocated_noise.log
python three_body_ensemble.py OUT 1000 4 0.0005   # T4, about 12 minutes on 4 workers -> three_body_ensemble_ds5e-4.log
python three_body_ensemble.py OUT 1000 4 0.001    # T4, about 6 minutes on 4 workers  -> three_body_ensemble_ds1e-3.log
python two_part_paths.py          # T5, about 40 minutes on 2 threads  -> two_part_paths.log
python perfect_codes.py           # T5 check, about 2 minutes          -> perfect_codes.log
```

## Sources

Checked against Crossref on 2026-12-23 unless marked otherwise. The theology sources are listed in the
essay outline.

- R. Cleve, D. Gottesman, H.-K. Lo, *Phys. Rev. Lett.* 83, 648 (1999), doi:10.1103/physrevlett.83.648
  (the paper that introduced the code).
- W. K. Wootters, W. H. Zurek, "A single quantum cannot be cloned", *Nature* 299, 802 (1982),
  doi:10.1038/299802a0. D. Dieks, *Phys. Lett. A* 92, 271 (1982), doi:10.1016/0375-9601(82)90084-6.
- E. Knill, R. Laflamme, "Theory of quantum error-correcting codes", *Phys. Rev. A* 55, 900 (1997),
  doi:10.1103/physreva.55.900. E. M. Rains, "Nonbinary quantum codes", *IEEE Trans. Inf. Theory* 45, 1827
  (1999), doi:10.1109/18.782103.
- A. Higuchi, A. Sudbery, "How entangled can two couples get?", *Phys. Lett. A* 273, 213 (2000),
  doi:10.1016/s0375-9601(00)00480-1.
- R. Laflamme, C. Miquel, J. P. Paz, W. H. Zurek, "Perfect quantum error correcting code", *Phys. Rev.
  Lett.* 77, 198 (1996), doi:10.1103/physrevlett.77.198. C. H. Bennett, D. P. DiVincenzo, J. A. Smolin,
  W. K. Wootters, "Mixed-state entanglement and quantum error correction", *Phys. Rev. A* 54, 3824 (1996),
  doi:10.1103/physreva.54.3824.
- C. H. Bennett, D. P. DiVincenzo, J. A. Smolin, "Capacities of quantum erasure channels", *Phys. Rev.
  Lett.* 78, 3217 (1997), doi:10.1103/physrevlett.78.3217.
- S. Mikkola, K. Tanikawa, "Algorithmic regularization of the few-body problem", *MNRAS* 310, 745 (1999),
  doi:10.1046/j.1365-8711.1999.02982.x. M. Preto, S. Tremaine, *Astron. J.* 118, 2532 (1999),
  doi:10.1086/301102. H. Yoshida, "Construction of higher order symplectic integrators", *Phys. Lett. A*
  150, 262 (1990), doi:10.1016/0375-9601(90)90092-3.
- T. A. Agekyan, J. P. Anosova, *Soviet Astronomy* 11, 1006 (1967) [memory] (the free-fall region), and
  "Investigation of the dynamics of triple systems by the method of statistical tests. II", *Astrophysics*
  4, 11 (1969), doi:10.1007/bf01013153. J. P. Anosova, "Dynamical evolution of triple systems", *Astrophys.
  Space Sci.* 124, 217 (1986), doi:10.1007/bf00656037.
- M. Valtonen, H. Karttunen, *The Three-Body Problem* (Cambridge University Press, 2006),
  doi:10.1017/cbo9780511616006.
- T. Boekholt, S. Portegies Zwart, M. Valtonen, "Gargantuan chaotic gravitational three-body systems and
  their irreversibility to the Planck length", *MNRAS* 493, 3932 (2020), doi:10.1093/mnras/staa452.
  V. Manwadkar, A. A. Trani, N. W. C. Leigh, "Chaos and Lévy flights in the three-body problem", *MNRAS* 497,
  3694 (2020), doi:10.1093/mnras/staa1722. N. C. Stone, N. W. C. Leigh, "A statistical solution to the
  chaotic, non-hierarchical three-body problem", *Nature* 576, 406 (2019), doi:10.1038/s41586-019-1833-8.
- S. Mikkola, S. J. Aarseth, "A chain regularization method for the few-body problem", *Celest. Mech. Dyn.
  Astron.* 47, 375 (1990), doi:10.1007/bf00051012, and "An implementation of N-body chain regularization",
  *ibid.* 57, 439 (1993), doi:10.1007/bf00695714.
- J. Goodman, D. C. Heggie, P. Hut, "On the exponential instability of N-body systems", *Astrophys. J.* 415,
  715 (1993), doi:10.1086/173196.
- The slice theorem for compact group actions, and Milnor's curve selection lemma (*Singular Points of
  Complex Hypersurfaces*, 1968) [memory].
