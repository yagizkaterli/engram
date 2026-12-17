"""Run from repository root: python -m benchmarks.evidence_diversity."""
from time import perf_counter

from engram.swarm.selectors import (
    Candidate, MajoritySelector, WeightedEosSelector, QuantumWalkSelector,
    BlochTapSelector, EvidenceDiversitySelector,
)


def candidates(labels):
    return [Candidate(i, c, True, q, invariants=frozenset(e))
            for i, (c, e, q) in enumerate(labels)]


def cases():
    repeated = [("a", ["x"], 0)] * 13 + [
        ("b", [str(i)], 0) for i in range(4)]
    yield "correlated_wrong", candidates(repeated), "b"
    yield "shared_valid_negative_control", candidates(repeated), "a"
    yield "independent", candidates([
        ("a", ["x"], 0), ("a", ["y"], 0), ("a", ["z"], 0),
        ("b", ["q"], 0), ("b", ["q"], 0)]), "a"
    yield "missing", candidates([("a", [], 0), ("b", [], 0), ("b", [], 0)]), "b"
    yield "quality", candidates([("a", ["x"], -1), ("b", ["y"], 1)]), "b"


def main():
    selectors = [MajoritySelector(), WeightedEosSelector(), QuantumWalkSelector(),
                 BlochTapSelector(), EvidenceDiversitySelector()]
    print("case,selector,correct,margin,elapsed_ms")
    for name, rows, truth in cases():
        for selector in selectors:
            start = perf_counter()
            result = selector.select(rows)
            elapsed = (perf_counter() - start) * 1000
            print(f"{name},{type(selector).__name__},"
                  f"{int(result.ranking[0][0] == truth)},"
                  f"{result.margin:.8f},{elapsed:.4f}")


if __name__ == "__main__":
    main()
