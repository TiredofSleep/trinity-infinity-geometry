"""Erdos #1186 (k = 3): an independent check of the Theorem B certificates of Chandler Snively (Quana Labs),
"Machine-checked results on the minimum number of monochromatic 3-term arithmetic progressions in two-colourings"
(aiXiv:2610.02762; github.com/dreadpiratechan/erdos-1186, release v1.0.0 of 26 October 2026).

The model is rebuilt here from the manuscript's text only: its Lemma "geometry of the cells", Theorem "cover
inequality", Corollary "cube bound", Lemma "weak duality" and the paragraph "Integer certificates". None of the
project's code is used, imported or copied; only its certificate files (JSON data) are read.

For a certificate file of theirs (sdp_model2cuts_L*.json: L, Q, dn, cuts = [i, j, k, code, mn], S, bound):
  (0) the cell fractions K4 (closed form from the text) agree with brute-force counts of the region R_n (w = 2, 4, 6);
  (1) every cut has distinct indices i < j < k in 1..L, a code 0..3, a multiplier mn >= 1; no cut is repeated; every
      dn_i >= 0; each of the four sign patterns with product +1 satisfies its inequality at all 8 cube vertices
      (and each pattern with product -1 fails at some vertex, as a control);
  (2) N = 2Q(8C) + 16 diag(dn) - 8 sum_t mn_t Sigma_t is positive definite, proved exactly in two ways written here:
      (a) a rounded floating Cholesky factor G with E = 2^(2s) N - G G^T strictly diagonally dominant (exact integers),
      (b) with --bareiss, fraction-free Bareiss elimination: every leading principal minor is > 0;
  (3) sigma = (sum dn + sum mn)/Q and the floor b = 1/16 - (L + sigma)/(4 L^2), exactly, against the file and the
      manuscript's table; and a floating local search for min x^T C x on the cube (a sanity check: x^T C x + sigma >= 0).
The file stores each cut's sign pattern as a code 0..3, and the manuscript does not say which code is which pattern.
All 24 ways of reading the codes as the four valid patterns are tried. The reading cannot affect validity: every
reading uses only valid inequalities, so any reading for which N is positive definite proves the bound.

Other modes (exact integers throughout):
  --cover          tests the identity, the per-cell bounds, the cover inequality and its consequence on colourings:
                   every colouring for n <= 16, random and structured colourings for larger n;
  --cutcell W      checks the discrete cut-cell inequality (both kinds of cut cell) over all sign vectors, even w <= W.
Usage: python d4_1186_quana_check.py [--bareiss] <sdp_model2cuts_L*.json> ...  |  --cover  |  --cutcell 14
"""
import itertools, json, os, sys, time
from fractions import Fraction as Fr
import numpy as np

VALID = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]          # sign patterns (e1, e2, e3) with product +1
PAPER = {64: (845, Fr(183671, 2048), Fr(1782409, 33554432)),         # the manuscript's table for Theorem B:
         128: (3586, Fr(242779, 512), Fr(1788837, 33554432)),        # L: (cuts, sigma, b(L, sigma))
         256: (11931, Fr(2190937, 1024), Fr(14324135, 268435456))}


def k4_closed(L):
    """K4_pq = 4 x (fraction of the cell I_p x I_q inside R_n), from m = 2q - p - 1 (Lemma 'geometry of the cells')."""
    p = np.arange(1, L + 1)[:, None]; q = np.arange(1, L + 1)[None, :]; m = 2 * q - p - 1
    K = np.zeros((L, L), dtype=np.int64)
    K[(m >= 1) & (m <= L - 2)] = 4
    K[(m == 0) | (m == L - 1)] = 3
    K[(m == -1) | (m == L)] = 1
    return K


def region(n):
    a = np.arange(1, n + 1)[:, None]; b = np.arange(1, n + 1)[None, :]
    return ((2 * b - a >= 1) & (2 * b - a <= n)).astype(np.int64)    # R_n = {(a, b): 1 <= 2b - a <= n}


def k4_matches_brute(L, w):
    cnt = region(L * w).reshape(L, w, L, w).sum(axis=(1, 3))
    return bool(np.array_equal(4 * cnt, k4_closed(L) * w * w))


def c8(L):
    K = k4_closed(L)
    return K + K.T + 8 * np.eye(L, dtype=np.int64) + 2 * np.ones((L, L), dtype=np.int64)    # 8C


def build_N(L, Q, dn, cu, reading):
    N = 2 * Q * c8(L) + 16 * np.diag(np.asarray(dn, dtype=np.int64))
    i, j, k, code, mn = (cu[:, t] for t in range(5))
    sg = np.array([VALID[reading[c]] for c in range(4)], dtype=np.int64)[code]
    for u, v, col in ((i - 1, j - 1, 0), (i - 1, k - 1, 1), (j - 1, k - 1, 2)):
        val = 8 * mn * sg[:, col]
        np.add.at(N, (u, v), -val); np.add.at(N, (v, u), -val)
    return N


def gram_exact(G):
    """G G^T exactly for an int64 matrix G: split each entry into a high part and a low 16-bit part."""
    L = G.shape[0]; H = G >> 16; Lo = G - (H << 16)
    hm, lm = int(np.abs(H).max()), int(Lo.max())
    if not (L * hm * hm < 2**62 and L * hm * lm < 2**61 and L * lm * lm < 2**62):
        raise OverflowError("int64 headroom")             # refuse rather than risk a wrapped product
    HH = (H @ H.T).astype(object); HL = (H @ Lo.T).astype(object); LL = (Lo @ Lo.T).astype(object)
    return HH * (1 << 32) + (HL + HL.T) * (1 << 16) + LL


def pd_cholesky(N, target=None):
    """Exact proof that N > 0: E = 2^(2s) N - G G^T strictly diagonally dominant, so 2^(2s) N = G G^T + E > 0.
    With target given, G is still built from N but the exact test is run on target (a negative control)."""
    L = len(N); Nf = N.astype(np.float64); lam = float(np.linalg.eigvalsh(Nf)[0])
    if lam <= 0:
        return False, lam, None, None
    R = np.linalg.cholesky(Nf - 0.5 * lam * np.eye(L)); No = (N if target is None else target).astype(object)
    for s in (20, 24, 28, 32):
        if float(np.abs(R).max()) * 2.0**s >= 2.0**62:
            break
        G = np.rint(R * 2.0**s).astype(np.int64)
        try:
            E = No * (1 << (2 * s)) - gram_exact(G)
        except OverflowError:
            break                                          # no larger scale fits: not proved
        dg = np.array([E[t, t] for t in range(L)], dtype=object)
        slack = dg - (np.abs(E).sum(axis=1) - np.abs(dg))
        if all(x > 0 for x in slack):
            return True, lam, s, min(slack) / 2**(2 * s)
    return False, lam, None, None


def pd_bareiss(N):
    """Every leading principal minor > 0, by fraction-free Bareiss elimination on Python integers (Sylvester)."""
    a = N.astype(object).copy(); n = len(a); prev = 1
    for k in range(n):
        piv = a[k, k]
        if piv <= 0:
            return False, k
        if k + 1 < n:
            a[k + 1:, k + 1:] = (a[k + 1:, k + 1:] * piv - np.outer(a[k + 1:, k], a[k, k + 1:])) // prev
        prev = piv
    return True, n


def floor_b(L, sigma):
    return Fr(1, 16) - (L + sigma) / (4 * L * L)


def cube_min_search(C8, starts=24, sweeps=80, seed=1):
    """Floating coordinate descent for min x^T C x on [-1, 1]^L (a sanity check only, not part of any proof)."""
    L = len(C8); C = C8 / 8.0; rng = np.random.default_rng(seed); best = np.inf
    for _ in range(starts):
        x = rng.uniform(-1, 1, L); g = C @ x
        for _ in range(sweeps):
            moved = 0.0
            for i in range(L):
                xi = min(1.0, max(-1.0, -(g[i] - C[i, i] * x[i]) / C[i, i]))
                if xi != x[i]:
                    g += C[:, i] * (xi - x[i]); moved = max(moved, abs(xi - x[i])); x[i] = xi
            if moved < 1e-13:
                break
        best = min(best, float(x @ C @ x))
    return best


def check_file(path, bareiss):
    t0 = time.time(); cert = json.load(open(path, encoding="utf-8"))
    L, Q = int(cert["L"]), int(cert["Q"]); dn = [int(v) for v in cert["dn"]]; cu = np.asarray(cert["cuts"], dtype=np.int64)
    print(f"== {os.path.basename(path)}: L = {L}, Q = {Q}, {len(cu)} cuts")
    assert L % 2 == 0 and L >= 4 and len(dn) == L and cu.ndim == 2 and cu.shape[1] == 5
    ws = [2, 4, 6] if L <= 256 else [2, 4]
    print(f"   (0) K4 closed form == brute-force cell counts of R_n for w = {ws}: {all(k4_matches_brute(L, w) for w in ws)}")
    i, j, k, code, mn = cu.T
    vert = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    valid_ok = all(min(e1 * x * y + e2 * x * z + e3 * y * z for x, y, z in vert) >= -1 for e1, e2, e3 in VALID)
    control = all(min(e1 * x * y + e2 * x * z + e3 * y * z for x, y, z in vert) < -1
                  for e1, e2, e3 in itertools.product((-1, 1), repeat=3) if e1 * e2 * e3 == -1)
    ok1 = {"indices 1 <= i < j < k <= L": bool(np.all((1 <= i) & (i < j) & (j < k) & (k <= L))),
           "codes in 0..3": bool(np.all((0 <= code) & (code <= 3))), "every mn >= 1": bool(np.all(mn >= 1)),
           "no cut repeated": len({tuple(r) for r in cu[:, :4].tolist()}) == len(cu), "every dn >= 0": min(dn) >= 0,
           "patterns with product +1 valid at all 8 vertices": valid_ok, "control: product -1 patterns fail": control}
    print("   (1) " + "; ".join(f"{a}: {b}" for a, b in ok1.items()))
    print(f"       codes used: {dict(zip(*np.unique(code, return_counts=True)))}; mn from {int(mn.min())} to {int(mn.max())};"
          f" dn from {min(dn)} to {max(dn)}")
    lams = []
    for reading in itertools.permutations(range(4)):
        N = build_N(L, Q, dn, cu, reading)
        lams.append((float(np.linalg.eigvalsh(N.astype(np.float64) / (16 * Q))[0]), reading))
    lams.sort(reverse=True); good = [r for lam, r in lams if lam > 0]
    print(f"   (2) readings of the codes with N positive definite in floating point: {len(good)} of 24; best "
          f"min eigenvalue of M = N/(16Q): {lams[0][0]:.3e} for codes 0..3 = {[VALID[c] for c in lams[0][1]]}; "
          f"next best: {lams[1][0]:.3e}")
    reading = lams[0][1]; N = build_N(L, Q, dn, cu, reading)
    assert np.array_equal(N, N.T)
    ok, lam, s, margin = pd_cholesky(N)
    print(f"   (2a) rounded Cholesky, exact remainder: N positive definite, proved: {ok} (scale 2^{s}; min row margin "
          f"{margin if margin is None else round(margin / (16 * Q), 7)} in units of M)")
    if bareiss:
        tb = time.time(); okb, kk = pd_bareiss(N)
        print(f"   (2b) Bareiss: all {L} leading principal minors > 0: {okb} ({time.time() - tb:.1f}s)")
    else:
        okb = None
    c = int(np.floor(lam)) + 1; Nbad = N - c * np.eye(L, dtype=np.int64)        # not positive definite
    rej_a = not pd_cholesky(N, target=Nbad)[0]
    rej_b = (not pd_bareiss(Nbad)[0]) if (bareiss and L <= 256) else None
    rej_r = (not pd_bareiss(build_N(L, Q, dn, cu, lams[1][1]))[0]) if (bareiss and L <= 256) else None
    print(f"   controls: exact remainder test rejects N - {c}I with N's own factor: {rej_a}; Bareiss rejects N - {c}I: "
          f"{rej_b}; Bareiss rejects the second-best reading: {rej_r}")
    sigma = Fr(sum(dn) + int(mn.sum()), Q); b = floor_b(L, sigma)
    fileS, fileb = Fr(cert["S"]), Fr(cert["bound"])
    print(f"   (3) sigma = {sigma} = {float(sigma):.6f} (file: {fileS}; equal: {sigma == fileS}); "
          f"b = {b} = {float(b):.9f} (file: {fileb}; equal: {b == fileb})")
    if L in PAPER:
        pc, ps, pb = PAPER[L]
        print(f"       manuscript table: {pc} cuts, sigma {ps}, b {pb}; all equal: {(len(cu), sigma, b) == (pc, ps, pb)}")
    cmin = cube_min_search(c8(L))
    print(f"       sanity (floating local search): min x^T C x found = {cmin:.4f}; + sigma = {cmin + float(sigma):.4f} "
          f"(must be >= 0); the floor from that point would be {float(floor_b(L, Fr(-cmin))):.7f}")
    allok = (all(ok1.values()) and ok and okb is not False and sigma == fileS and b == fileb and rej_a
             and rej_b is not False and rej_r is not False)
    print(f"   RESULT for L = {L}: {'PASS' if allok else 'FAIL'}: delta_3 >= {b} = {float(b):.9f} "
          f"({time.time() - t0:.1f}s)")
    return allok


def cover_batch(L, w, S):
    """Exact checks on a batch of colourings (rows of +-1). Returns the minimal slack of each inequality (all >= 0)."""
    n = L * w; S = S.astype(np.int64); K4 = k4_closed(L); C8 = c8(L); R4 = region(n).reshape(L, w, L, w)
    S3 = S.reshape(-1, L, w); X = S3.sum(axis=2)
    cell = np.einsum("rpi,piqj,rqj->rpq", S3, R4, S3, optimize=True)            # the part of sum s_a s_b in R_n
    W = cell.sum(axis=(1, 2)); XX = X[:, :, None] * X[:, None, :]
    full_ok = bool(np.all(cell[:, K4 == 4] == XX[:, K4 == 4])) and bool(np.all(cell[:, K4 == 0] == 0))
    cut = (K4 == 1) | (K4 == 3)
    G8 = (w * w - X * X)[:, :, None] + 3 * (w * w - X * X)[:, None, :]          # 8 G_pq (1 on block p, 3 on q)
    cell_slack = (8 * cell - 2 * K4 * XX + G8 + 4 * w)[:, cut]                    # Corollary 'cut cells, discrete'
    mono = np.zeros(len(S), dtype=np.int64)
    for d in range(1, (n - 1) // 2 + 1):
        A_, B_, C_ = S[:, :n - 2 * d], S[:, d:n - d], S[:, 2 * d:]
        mono += np.sum((A_ == B_) & (B_ == C_), axis=1)
    E, O = S[:, 1::2].sum(axis=1), S[:, 0::2].sum(axis=1); NAP = (n - 1) ** 2 // 4
    ident_ok = bool(np.all(4 * mono == NAP + (W - n) + (E * E + O * O - n) // 2))
    k4xx = (K4 * XX).sum(axis=(1, 2)); xcx = np.einsum("rp,pq,rq->r", X, C8, X)
    cover_slack = 8 * W - (2 * k4xx - 8 * (w * w - X * X).sum(axis=1) - 8 * L * w)                 # error w/2 per cell
    final_slack = 32 * mono - (2 * n * n - 16 * n - 8 * L * w * w - L * (8 * w + 32) + xcx)      # the Lean constants
    return full_ok, ident_ok, int(cell_slack.min()), int(cover_slack.min()), int(final_slack.min())


def cover_mode():
    rng = np.random.default_rng(1186)
    print("Cover inequality on colourings (exact integers). Slacks must be >= 0.")
    print("    L  w   n  colourings              full/empty cells  identity  min cell slack  min cover slack  min final slack")
    blocks = [28, 6, 28, 37, 59, 116, 116, 59, 37, 28, 6, 28]; edges = np.cumsum(blocks)
    allok = True
    for L, w in [(4, 2), (6, 2), (8, 2), (4, 4), (4, 6), (8, 4), (12, 4), (16, 4), (8, 8), (16, 6), (24, 4), (12, 10)]:
        n = L * w
        if n <= 16:
            S = 1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)[None, :]) & 1); what = f"all {2 ** n}"
        else:
            twelve = np.array([1 - 2 * (int(np.searchsorted(edges, 548 * (x - 0.5) / n)) % 2) for x in range(1, n + 1)])
            blockwise = np.repeat(1 - 2 * rng.integers(0, 2, (200, L)), w, axis=1)
            S = np.vstack([1 - 2 * rng.integers(0, 2, (600, n)), blockwise, twelve[None, :], np.ones((1, n), int),
                           np.tile([1, -1], n // 2)[None, :]]); what = f"{len(S)} random+structured"
        res = []
        for c0 in range(0, len(S), 4096):
            res.append(cover_batch(L, w, S[c0:c0 + 4096]))
        f_ok = all(r[0] for r in res); i_ok = all(r[1] for r in res)
        cs, vs, fs = min(r[2] for r in res), min(r[3] for r in res), min(r[4] for r in res)
        allok &= f_ok and i_ok and min(cs, vs, fs) >= 0
        print(f"  {L:3d} {w:2d} {n:3d}  {what:22s}  {str(f_ok):16s}  {str(i_ok):8s}  {cs:14d}  {vs:15d}  {fs:15d}")
    print(f"RESULT: {'PASS' if allok else 'FAIL'} (cell slack >= 4w - 4 would mean the cut-cell error 4w is loose by all but 4)")


def cutcell_mode(Wmax):
    print("Discrete cut-cell inequality over all sign vectors s, t in {-1,+1}^w (exact integers).")
    print("Excess = 8D - 2XY - [(w^2 - X^2) + 3(w^2 - Y^2)], which the lemma bounds by 4w; same for the m = -1 cell.")
    allok = True
    for w in range(2, Wmax + 1, 2):
        t0 = time.time(); V = 1 - 2 * ((np.arange(2 ** w)[:, None] >> np.arange(w)[None, :]) & 1)
        idx = np.arange(1, w + 1)
        P0 = (idx[None, :] <= idx[:, None] // 2).astype(np.int64)            # D = sum_i s_i T(floor(i/2))
        P1 = (2 * idx[None, :] >= idx[:, None] + w + 1).astype(np.int64)     # the m = -1 cell: 2j >= i + w + 1
        Xs = V.sum(axis=1); best0 = best1 = -10**9
        for c0 in range(0, len(V), 512):
            s = V[c0:c0 + 512]; X = Xs[c0:c0 + 512][:, None]; Y = Xs[None, :]
            base = -(w * w - X * X) - 3 * (w * w - Y * Y)
            D = (s @ P0) @ V.T
            best0 = max(best0, int((8 * D - 2 * X * Y + base).max()))
            S1 = (s @ P1) @ V.T                                              # sum over the m = -1 cell
            best1 = max(best1, int((-(8 * S1 - 2 * X * Y) + base).max()))
        allok &= best0 <= 4 * w and best1 <= 4 * w
        print(f"  w = {w:2d}: largest excess (m = 0 kind) = {best0}, (m = -1 kind) = {best1}; bound 4w = {4 * w}"
              f" ({time.time() - t0:.1f}s)")
    print(f"RESULT: {'PASS' if allok else 'FAIL'}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--cover":
        cover_mode()
    elif args and args[0] == "--cutcell":
        cutcell_mode(int(args[1]))
    else:
        bareiss = "--bareiss" in args; files = [a for a in args if a != "--bareiss"]
        results = [check_file(f, bareiss) for f in files]
        print(f"ALL FILES: {'PASS' if all(results) else 'FAIL'} ({sum(results)} of {len(results)})")
        sys.exit(0 if all(results) else 1)
