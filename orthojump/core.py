"""orthojump: choose the fewest measurements that tell states apart.

A *measurement* labels every state (a partition of the state set). A family of
measurements is *separating* when no two states share all labels. Pairs that
still share all labels are the *residual blind region*. The orthogonal-jump rule:
a new measurement is worth adding only if it splits pairs inside that region.

Two modes:
  - full separation: every pair of states must be told apart;
  - target mode: only pairs whose target labels differ must be told apart
    (e.g. distinguish faults that need different fixes, not every fault).

Counting is done on groups, never by listing pairs, so it scales to large state sets.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import combinations
from typing import Any, Callable, Hashable, Iterable, Sequence


@dataclass(frozen=True)
class Measurement:
    """A named labeling of states. `label` maps a state to any hashable label."""
    name: str
    label: Callable[[Any], Hashable]
    cost: float = 1.0
    note: str = ""


@dataclass
class Step:
    name: str
    pairs_split: int
    pairs_left: int
    cost: float


@dataclass
class Selection:
    chosen: list[str]
    steps: list[Step]
    separated: bool
    pairs_left: int
    total_cost: float
    confused: list[tuple[Any, Any]] = field(default_factory=list)

    def report(self) -> str:
        lines = [f"chosen ({len(self.chosen)}, cost {self.total_cost:g}): {', '.join(self.chosen) or '-'}"]
        for s in self.steps:
            lines.append(f"  + {s.name:<28} splits {s.pairs_split:>7}  left {s.pairs_left:>7}  cost {s.cost:g}")
        lines.append("fully separated" if self.separated else f"NOT separated: {self.pairs_left} pair(s) still confused")
        for a, b in self.confused[:10]:
            lines.append(f"    confused: {a!r} ~ {b!r}")
        return "\n".join(lines)


class Problem:
    """States + candidate measurements (+ optional targets)."""

    def __init__(self, states: Sequence[Any], measurements: Iterable[Measurement],
                 target: Callable[[Any], Hashable] | None = None):
        self.states = list(states)
        self.measurements = {m.name: m for m in measurements}
        if len(self.measurements) == 0:
            raise ValueError("need at least one candidate measurement")
        self.target = target
        # precompute label columns
        self._col = {name: [m.label(s) for s in self.states] for name, m in self.measurements.items()}
        self._tgt = [target(s) for s in self.states] if target else None

    # ---------- counting ----------
    def _groups(self, names: Sequence[str]) -> dict[tuple, list[int]]:
        g: dict[tuple, list[int]] = defaultdict(list)
        cols = [self._col[n] for n in names]
        for i in range(len(self.states)):
            g[tuple(c[i] for c in cols)].append(i)
        return g

    def _bad_pairs_in(self, idx: list[int]) -> int:
        """Pairs inside one group that still need separating."""
        k = len(idx)
        if self._tgt is None:
            return k * (k - 1) // 2
        tc = Counter(self._tgt[i] for i in idx)
        return k * (k - 1) // 2 - sum(c * (c - 1) // 2 for c in tc.values())

    def pairs_left(self, names: Sequence[str]) -> int:
        """Size of the residual blind region (pairs that must but don't yet differ)."""
        return sum(self._bad_pairs_in(idx) for idx in self._groups(names).values())

    def score(self, candidate: str, family: Sequence[str]) -> int:
        """Orthogonal-jump score: how many residual pairs `candidate` would split."""
        return self.pairs_left(family) - self.pairs_left(list(family) + [candidate])

    def is_separating(self, names: Sequence[str]) -> bool:
        return self.pairs_left(names) == 0

    def confused_pairs(self, names: Sequence[str], limit: int = 50) -> list[tuple[Any, Any]]:
        out = []
        for idx in self._groups(names).values():
            for i, j in combinations(idx, 2):
                if self._tgt is None or self._tgt[i] != self._tgt[j]:
                    out.append((self.states[i], self.states[j]))
                    if len(out) >= limit:
                        return out
        return out

    def redundant(self, names: Sequence[str]) -> list[str]:
        """Members whose removal keeps the residual region the same."""
        base = self.pairs_left(names)
        return [n for n in names if self.pairs_left([m for m in names if m != n]) == base]

    # ---------- selection ----------
    def greedy(self, start: Sequence[str] = (), use_cost: bool = True, prune: bool = True) -> Selection:
        """Repeatedly add the measurement with the best split (per unit cost).
        Never adds a zero-score measurement (the orthogonal-jump rule).
        With prune, afterwards drops picks that later picks made redundant
        (most expensive first), keeping anything listed in `start`."""
        sel = self._greedy(start, use_cost)
        if not prune:
            return sel
        fam = list(sel.chosen)
        target_left = self.pairs_left(fam)
        for n in sorted(fam, key=lambda n: -self.measurements[n].cost):
            if n in start:
                continue
            trial = [m for m in fam if m != n]
            if self.pairs_left(trial) == target_left:
                fam = trial
        return self._finish(fam, self._replay(fam))

    def _greedy(self, start: Sequence[str], use_cost: bool) -> Selection:
        family = list(start)
        left = self.pairs_left(family)
        steps: list[Step] = []
        while left > 0:
            best, best_val, best_gain = None, 0.0, 0
            for name, m in self.measurements.items():
                if name in family:
                    continue
                gain = left - self.pairs_left(family + [name])
                if gain <= 0:
                    continue
                val = gain / m.cost if use_cost else gain
                if val > best_val or (val == best_val and best is not None and m.cost < self.measurements[best].cost):
                    best, best_val, best_gain = name, val, gain
            if best is None:
                break  # nothing left can split the remaining pairs
            family.append(best)
            left -= best_gain
            steps.append(Step(best, best_gain, left, self.measurements[best].cost))
        return self._finish(family, steps)

    def exact(self, max_size: int | None = None, use_cost: bool = False) -> Selection:
        """Smallest separating family (or cheapest, with use_cost) by exhaustive
        search with pruning. Exponential: use for up to ~25 candidates."""
        names = list(self.measurements)
        if not self.is_separating(names):
            return self.greedy()  # impossible; greedy reports what is left
        greedy = self.greedy(use_cost=use_cost)
        best = list(greedy.chosen)
        best_cost = sum(self.measurements[n].cost for n in best)
        limit = len(best) if max_size is None else min(max_size, len(best))
        distinct = {n: len(set(self._col[n])) for n in names}
        need = len(self.states) if self._tgt is None else len(set(self._tgt))
        for k in range(1, limit + 1):
            found = False
            for combo in combinations(names, k):
                # pigeonhole prune: labels must be able to tell `need` classes apart
                prod = 1
                for n in combo:
                    prod *= distinct[n]
                if prod < need:
                    continue
                c = sum(self.measurements[n].cost for n in combo)
                if use_cost and c >= best_cost:
                    continue
                if self.is_separating(combo):
                    if not use_cost:
                        return self._finish(list(combo), self._replay(list(combo)))
                    best, best_cost, found = list(combo), c, True
            if use_cost and found and k >= len(best):
                break
        return self._finish(best, self._replay(best))

    def _replay(self, names: list[str]) -> list[Step]:
        fam, left, steps = [], self.pairs_left([]), []
        for n in names:
            new = self.pairs_left(fam + [n])
            steps.append(Step(n, left - new, new, self.measurements[n].cost))
            fam.append(n)
            left = new
        return steps

    def _finish(self, family: list[str], steps: list[Step]) -> Selection:
        left = self.pairs_left(family)
        return Selection(chosen=family, steps=steps, separated=left == 0, pairs_left=left,
                         total_cost=sum(self.measurements[n].cost for n in family),
                         confused=self.confused_pairs(family, 10) if left else [])
