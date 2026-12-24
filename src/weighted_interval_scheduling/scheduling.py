"""Weighted interval scheduling - built from scratch - choosing a
subset of non-overlapping intervals with the maximum possible
total weight, via dynamic programming and binary search, in
O(n log n).

## The DP recurrence

Sort intervals by end time. For interval `i` (1-indexed after
sorting), define `p(i)` as the largest index `j < i` whose
interval doesn't overlap interval `i` (0 if none exists) - found
via binary search on end times, since they're sorted. Then:

    best(i) = max(best(i - 1), weight(i) + best(p(i)))

"either skip interval `i` entirely (`best(i - 1)`), or take it and
add the best solution among intervals that finish before it
starts (`best(p(i))`)". The final answer is `best(n)`.

## Why binary search finds p(i) correctly

Intervals are sorted by end time, so `p(i)` - the largest index
whose end time is at most interval `i`'s start time - can be found
by binary-searching the sorted end times for the rightmost one not
exceeding the start time. That's what keeps the whole algorithm at
O(n log n) instead of the O(n^2) a linear scan for `p(i)` per
interval would cost.

## Reconstructing the chosen intervals

Walking backward from `best(n)`: at each `i`, if `weight(i) +
best(p(i))` was at least as good as `best(i - 1)`, interval `i` was
taken (and the walk continues from `p(i)`); otherwise it was
skipped (continue from `i - 1`).
"""

from __future__ import annotations

from bisect import bisect_right

__all__ = ["schedule_intervals"]


def schedule_intervals(intervals: list[tuple[int, int, float]]) -> tuple[float, list[int]]:
    """`intervals` is a list of `(start, end, weight)` triples.
    Returns `(total_weight, chosen_original_indices)` for the
    maximum-weight subset of non-overlapping intervals."""
    if not intervals:
        return 0.0, []

    order = sorted(range(len(intervals)), key=lambda i: intervals[i][1])
    sorted_intervals = [intervals[i] for i in order]
    n = len(sorted_intervals)
    end_times = [sorted_intervals[i][1] for i in range(n)]

    predecessor = [0] * (n + 1)
    for i in range(1, n + 1):
        start = sorted_intervals[i - 1][0]
        predecessor[i] = bisect_right(end_times, start, 0, i - 1)

    best = [0.0] * (n + 1)
    for i in range(1, n + 1):
        _, _, weight = sorted_intervals[i - 1]
        take = weight + best[predecessor[i]]
        skip = best[i - 1]
        best[i] = max(take, skip)

    chosen_sorted_indices = []
    i = n
    while i > 0:
        _, _, weight = sorted_intervals[i - 1]
        take = weight + best[predecessor[i]]
        if take >= best[i - 1]:
            chosen_sorted_indices.append(i - 1)
            i = predecessor[i]
        else:
            i -= 1

    chosen_sorted_indices.reverse()
    chosen_original_indices = [order[i] for i in chosen_sorted_indices]
    return best[n], chosen_original_indices
