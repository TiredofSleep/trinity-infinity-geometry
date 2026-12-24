"""Direction 1, extend 5, POST-HOC (written 2026-12-24 after d1_closeness_test.py C was run; exploratory, decides
nothing). Read after the run: C1 and C2 both move only the discriminant once their controls are taken out, and both
gave very large z. Questions, stated before this ran:
  (1) Do the smallest-height curve and the discriminant curve of the joint fit share one shape? If they did, some
      floor of the form c(sigma) log|disc| could make a single closeness variable; if not, no such floor can.
  (2) Is the discriminant effect the Tamagawa product, the BSD factors, or the reduction type, seen another way?
Same continuous statistic as d1_closeness_test.py, 500 permutations, seed 20261234.
Usage: python d1_posthoc_closeness.py C.npz RAW_DIR LO HI
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d1_closeness_test as K  # noqa: E402
import d1_registered_test as T  # noqa: E402

K.NPERM = 500


def cont_extra(M, t, controls, extra, rng, name):
    """K.cont_test with extra columns (indicators, raw variables) added to the controls"""
    X = np.hstack([K.design(controls)] + [e.reshape(len(t), -1) for e in extra])
    Q = K.orth(X)
    tt, Mt = t - Q @ (Q.T @ t), M - Q @ (Q.T @ M)
    ss, sd = tt @ tt, tt.std()
    curve = (tt @ Mt) / ss * sd
    obs = float(np.sqrt((curve ** 2).mean()))
    null = np.empty(K.NPERM)
    for s in range(0, K.NPERM, 50):
        P = rng.permuted(np.tile(tt, (50, 1)), axis=1)
        null[s:s + 50] = np.sqrt((((P @ Mt) / ss * sd) ** 2).mean(1))
    z = (obs - null.mean()) / null.std()
    print(f"  {name:78s} observed {obs:.4f}  null {null.mean():.4f} +- {null.std():.4f}  z {z:6.1f}"
          f"  [residual sd {sd:.3f} of {t.std():.3f}]", flush=True)
    return z, curve


Dd = T.load(sys.argv[1])
Z = np.load(sys.argv[1])
lD = K.logdisc_cremona(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), [str(x) for x in Z["label"]])
N, M, reg, y, lval, om, tam = Dd["N"], Dd["M"], Dd["reg"], Dd["y"], Dd["lval"], Dd["omega"], Dd["tam"]
A = np.sqrt(reg) / y
lN, lR, lA, lLD = np.log(N), np.log(reg), np.log(A), np.log(lD)
Nmax = int(N.max()) + 1
spf = np.zeros(Nmax, np.int64)                                     # smallest prime factor sieve
for p in range(2, Nmax):
    if spf[p] == 0:
        spf[p::p] = np.where(spf[p::p] == 0, p, spf[p::p])
omega_n, sqfree = np.zeros(len(N), int), np.ones(len(N), bool)
for i, n in enumerate(N.astype(np.int64)):
    m, ps = int(n), []
    while m > 1:
        p = int(spf[m]); e = 0
        while m % p == 0:
            m //= p; e += 1
        ps.append(p)
        if e > 1:
            sqfree[i] = False
    omega_n[i] = len(ps)
rng = np.random.default_rng(20261234)
d_s1 = K.s1_curve(Dd)
print(f"POST-HOC, exploratory ({len(N)} curves of set C). Semistable share {sqfree.mean():.3f}; "
      f"omega(N) values {sorted(set(omega_n.tolist()))}")

print("\n(1) The joint fit's two curves (log A and log log|disc| tested together; controls s(log N), s(log Reg))")
Q = K.orth(K.design([lN, lR]))
R = np.column_stack([lA, lLD])
Rt, Mt = R - Q @ (Q.T @ R), M - Q @ (Q.T @ M)
B = np.linalg.lstsq(Rt, Mt, rcond=None)[0] * Rt.std(0)[:, None]
print("  log A curve (per sd):          " + K.fmt(B[0]))
print("  log log|disc| curve (per sd):  " + K.fmt(B[1]))
print(f"  correlation of the two curves {np.corrcoef(B[0], B[1])[0, 1]:+.3f}; with the S1 curve: log A "
      f"{np.corrcoef(B[0], d_s1)[0, 1]:+.3f}, log log|disc| {np.corrcoef(B[1], d_s1)[0, 1]:+.3f}")
print("  (one closeness variable needs the two curves proportional: correlation near +1 or -1)")

print("\n(2) The discriminant effect: log log|disc| tested at fixed conductor, regulator and smallest height")
base = [lN, lR, lA]
K0, _ = cont_extra(M, lLD, base, [], rng, "log log|disc| | s(log N), s(log Reg), s(log A)")
cont_extra(M, lLD, base, [np.log(tam)], rng, "  + log Tamagawa (linear)")
cont_extra(M, lLD, base + [np.log(tam)], [], rng, "  + s(log Tamagawa)")
cont_extra(M, lLD, base + [np.log(lval), np.log(om)], [], rng, "  + s(log L*), s(log Omega)")
cont_extra(M, lLD, base + [np.log(lval), np.log(om)], [np.log(tam)], rng, "  + s(log L*), s(log Omega), log Tamagawa")
ind = np.column_stack([sqfree.astype(float)] + [(omega_n == k).astype(float) for k in range(2, 7)])
cont_extra(M, lLD, base, [ind], rng, "  + semistable, omega(N) indicators")
cont_extra(M, lLD, base + [np.log(lval), np.log(om)], [np.log(tam), ind], rng,
           "  + all of the above")
sel = sqfree
cont_extra(M[sel], lLD[sel], [lN[sel], lR[sel], lA[sel]], [], rng, "  semistable curves only (no other change)")
