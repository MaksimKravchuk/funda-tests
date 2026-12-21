"""Deterministic 2-way pairwise test combination generator."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from itertools import combinations, product
from typing import Any


def generate_pairwise(parameters: Mapping[str, Sequence[Any]]) -> list[dict[str, Any]]:
    """Generate a deterministic 2-way (pairwise) covering array over named parameter domains."""
    names = list(parameters.keys())
    if len(names) < 2:
        raise ValueError("Pairwise generation requires at least two parameters.")

    domains = [list(parameters[name]) for name in names]
    if any(not values for values in domains):
        raise ValueError("Every parameter must have at least one value.")

    # shortcut: builds full Cartesian product in memory; use IPOG/allpairspy above ~7 fields.
    all_candidates = [dict(zip(names, values, strict=True)) for values in product(*domains)]
    pair_names = list(combinations(names, 2))
    uncovered_pairs = {
        (left, candidate[left], right, candidate[right])
        for candidate in all_candidates
        for left, right in pair_names
    }

    selected: list[dict[str, Any]] = []
    while uncovered_pairs:
        best = max(
            all_candidates,
            key=lambda cand: sum(
                (left, cand[left], right, cand[right]) in uncovered_pairs
                for left, right in pair_names
            ),
        )
        selected.append(best)
        for left, right in pair_names:
            uncovered_pairs.discard((left, best[left], right, best[right]))

    return selected
