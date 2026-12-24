# weighted-interval-scheduling

Weighted interval scheduling - built entirely from scratch -
choosing a subset of non-overlapping intervals with the maximum
possible total weight, via dynamic programming and binary search,
in O(n log n).

## Decisions worth knowing

- **The DP recurrence**, after sorting intervals by end time:
  `best(i) = max(best(i - 1), weight(i) + best(p(i)))` - either
  skip interval `i`, or take it and add the best solution among
  intervals that finish before it starts.
- **`p(i)` is found by binary search**, not a linear scan: since
  intervals are sorted by end time, the largest index whose end
  time is at most interval `i`'s start time is exactly the
  rightmost end time not exceeding that start time - that's what
  keeps the whole algorithm at O(n log n) instead of O(n^2).
- **Reconstruction walks backward from `best(n)`**: at each `i`,
  if taking interval `i` (`weight(i) + best(p(i))`) was at least as
  good as skipping it (`best(i - 1)`), it was taken and the walk
  continues from `p(i)`; otherwise it continues from `i - 1`.

## Usage

```python
from weighted_interval_scheduling import schedule_intervals

requests = [(9, 10, 2), (9, 12, 15), (11, 13, 6), (12, 14, 8)]
total_weight, chosen_indices = schedule_intervals(requests)
```

## Tests

`pytest` (8 tests) plus an end-to-end demo: a conference-room-
booking scenario, a dedicated test where two lighter intervals
beat one heavier overlapping one, a touching-endpoints edge case,
and 200 random interval sets matched against brute-force search
over every valid subset.

- `test_many_random_interval_sets_match_brute_force` is the
  strongest available correctness check - confirming both the
  total weight and the validity of the reconstructed chosen
  intervals against brute-force search, across many random
  interval sets, which is exactly what would catch a bug in the
  binary-search predecessor lookup or the backward reconstruction
  walk.

## Known limitations

- Brute-force verification in tests is exponential in interval
  count, so it is only used on small sets (up to 12 intervals) - it
  is not itself part of the production algorithm.
- Intervals that only touch at an endpoint (one ends exactly when
  another starts) are treated as non-overlapping, a convention
  documented and tested explicitly.
