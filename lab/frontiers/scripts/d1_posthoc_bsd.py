"""Direction 1, POST-HOC part 6 (2026-12-24): which BSD factor carries 'regulator at fixed leading value' (R3)?
At rank 2 with Sha = 1 (every held-out curve), BSD gives Reg = L tors^2 / (Omega Tam), so at fixed L the regulator is
tors^2/(Omega Tam) and cannot be told apart from that combination. Parts 2 and 3 held Omega and tors and R3 stayed.
Stated before running: if the Tamagawa product carries it, then (a) the regulator at fixed L and Tam should fall a lot,
(b) Tam at fixed L and Reg should be large; (c) with L, Omega, Tam and tors all held, BSD leaves the regulator only
bin-width room, so R3 should be near the null (a sanity check of the identity, not a finding).
Same statistic and null, 500 shuffles, seed 20261229. Usage: python d1_posthoc_bsd.py DATA.npz"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_registered_test as T
T.NULLS = 500
D = T.load(sys.argv[1]); Z = np.load(sys.argv[1])
N, reg, lval, om, tam = D["N"], D["reg"], D["lval"], D["omega"], D["tam"]
tors = Z["tors"].astype(float)
rng = np.random.default_rng(20261229); C = (N, 10)
ltam = np.log(tam) + 1e-9 * np.random.default_rng(1).random(len(tam))      # break ties so quantile bins are even
print(f"POST-HOC part 6, exploratory ({len(N)} curves). Tamagawa product: median {np.median(tam):.0f},"
      f" share equal to 1: {(tam == 1).mean():.3f}, distinct values {len(np.unique(tam))}\n")
T.test(D, rng, "* regulator | conductor, leading value (5)  [R3]", reg, [C, (lval, 5)])
T.test(D, rng, "  regulator | conductor, leading value (10), Tamagawa (5)", reg, [C, (lval, 10), (ltam, 5)])
T.test(D, rng, "  Tamagawa | conductor, leading value (10), regulator (5)", ltam, [C, (lval, 10), (reg, 5)])
T.test(D, rng, "  period | conductor, leading value (10), regulator (5)", om, [C, (lval, 10), (reg, 5)])
T.test(D, rng, "  regulator | conductor, leading value (5), period (5), Tamagawa (5), torsion (2: 1 or more)", reg,
       [C, (lval, 5), (om, 5), (ltam, 5), ((tors > 1).astype(float) + 1e-9 * np.random.default_rng(2).random(len(N)), 2)])
print("\nS1 against the one BSD factor not yet held with it (stated before running: if S1 is a Tamagawa effect it falls):")
y = D["y"]
T.test(D, rng, "* y | conductor, regulator (5)  [S1]", y, [C, (reg, 5)])
T.test(D, rng, "  y | conductor, regulator (10), Tamagawa (5)", y, [C, (reg, 10), (ltam, 5)])
T.test(D, rng, "  y | conductor, regulator (5), leading value (5), period (5)", y, [C, (reg, 5), (lval, 5), (om, 5)])
