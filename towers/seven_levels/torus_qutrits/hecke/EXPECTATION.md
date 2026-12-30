# The Hecke states: what I expect (written 2026-12-28, before any run)

Exploration, not a sealed round. This was written before round 11's log was scored against random states and before any Hecke state was built on qutrits.

**The coin.** Every element of SL(2, F_q) other than ±1 has one of three kinds. The kind is set by the sign of t² − 4, where t is the element's trace (its Legendre symbol):
- **+1, a stretch:** a split torus. Its eigenstates are the states ψ_χ that `../TORUS_RESULT.md` proves things about.
- **−1, a turn:** a non-split torus, of order q + 1, whose orbits are circles. Its eigenstates are the Hecke states, the ones the result page lists as not covered.
- **0, a shear:** the edge. Its joint eigenstates are |0⟩ and the cats (|a⟩ ± |−a⟩)/√2, with Σ|W| = 1 + (1/p)·Σ_{j mod p} |cos(2πj/p)| exactly. That is 5/3 on qutrits of every size, the strange state's value, and it tends to 1 + 2/π for large p. Their share of the ceiling falls to zero.

**What is already known about the turn.** Round 11 (2026-11-13) measured every Hecke state at the primes from 5 to 401. Their mean S/√p is 0.8483 at the primes from 211 to 401, which is Sato–Tate's value, and they reach it faster than the stretch states do. Mittermeier and Katz treat the one fixed state of the turn. Nobody has compared the worst Hecke state with the Haar mean, and none was built on qutrits.

**Expected:**
1. **The same limit.** Every Hecke state's share tends to 8/(3π) = 0.849, uniformly. The reason: the same argument with a Kloosterman-type sheaf. For the circle sums, the local monodromy at ∞ gives h¹ = 2j − 2⌊j/p⌋ for Sym^(2j), as on the stretch face.
2. **A threshold near the stretch face's.** Some Hecke states lose to the Haar mean at small sizes. The last loss comes between 37 and 150 levels, within a factor of two of the stretch face's 73. Both faces have nearly the same bar (they differ at order 1/q), and the worst state sits a few spreads (about 0.14/√q each) below the mean.
3. **Qutrits.** At 2 and 3 qutrits, some Hecke states lose. From 4 qutrits on, none does.

If 2 fails low (the turn wins from much smaller sizes), the missing axes matter more than I think. If it fails high, the turn's worst states are worse than the stretch's, and I would look for the reason.
