import random

from weighted_interval_scheduling import schedule_intervals


def _overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


def _brute_force_best_weight(intervals):
    n = len(intervals)
    best = 0.0
    for mask in range(1 << n):
        subset = [i for i in range(n) if mask & (1 << i)]
        if all(not _overlaps(intervals[subset[i]], intervals[subset[j]]) for i in range(len(subset)) for j in range(i + 1, len(subset))):
            best = max(best, sum(intervals[i][2] for i in subset))
    return best


def _is_valid_and_matches_weight(intervals, total, chosen):
    for i in range(len(chosen)):
        for j in range(i + 1, len(chosen)):
            if _overlaps(intervals[chosen[i]], intervals[chosen[j]]):
                return False
    return abs(sum(intervals[i][2] for i in chosen) - total) < 1e-9


class TestScheduleIntervals:
    def test_no_intervals_gives_zero_weight(self):
        assert schedule_intervals([]) == (0.0, [])

    def test_a_single_interval_is_always_chosen(self):
        total, chosen = schedule_intervals([(0, 5, 10)])
        assert total == 10
        assert chosen == [0]

    def test_disjoint_intervals_are_all_chosen(self):
        intervals = [(0, 1, 5), (2, 3, 5), (4, 5, 5)]
        total, chosen = schedule_intervals(intervals)
        assert total == 15
        assert sorted(chosen) == [0, 1, 2]

    def test_overlapping_intervals_pick_the_heavier_one(self):
        intervals = [(0, 5, 3), (1, 4, 10)]
        total, chosen = schedule_intervals(intervals)
        assert total == 10
        assert chosen == [1]

    def test_choosing_two_lighter_intervals_can_beat_one_heavy_one(self):
        intervals = [(0, 10, 7), (0, 5, 4), (5, 10, 4)]
        total, chosen = schedule_intervals(intervals)
        assert total == 8
        assert sorted(chosen) == [1, 2]

    def test_a_classic_textbook_scenario(self):
        intervals = [(1, 3, 5), (2, 5, 6), (4, 6, 5), (6, 7, 4), (5, 8, 11), (7, 9, 2)]
        total, chosen = schedule_intervals(intervals)
        expected = _brute_force_best_weight(intervals)
        assert abs(total - expected) < 1e-9
        assert _is_valid_and_matches_weight(intervals, total, chosen)

    def test_touching_endpoints_do_not_count_as_overlapping(self):
        intervals = [(0, 5, 3), (5, 10, 4)]
        total, chosen = schedule_intervals(intervals)
        assert total == 7
        assert sorted(chosen) == [0, 1]


class TestRandomStressAgainstBruteForce:
    def test_many_random_interval_sets_match_brute_force(self):
        """The core correctness property: the total weight found
        must match a brute-force search over every valid subset,
        and the reconstructed chosen intervals must themselves be
        non-overlapping and sum to that weight - across many
        random interval sets, which is exactly what would catch a
        bug in the binary-search predecessor lookup or the
        backward reconstruction walk."""
        rng = random.Random(1)
        for _ in range(200):
            n = rng.randint(1, 12)
            intervals = []
            for _ in range(n):
                start = rng.randint(0, 15)
                end = start + rng.randint(1, 5)
                weight = rng.randint(1, 20)
                intervals.append((start, end, weight))

            total, chosen = schedule_intervals(intervals)
            expected = _brute_force_best_weight(intervals)

            assert abs(total - expected) < 1e-6
            assert _is_valid_and_matches_weight(intervals, total, chosen)
