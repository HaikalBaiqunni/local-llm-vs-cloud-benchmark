from task2 import merge_intervals


def test_empty():
    assert merge_intervals([]) == []


def test_overlap_and_unsorted():
    assert merge_intervals([(5, 8), (1, 3), (2, 4)]) == [(1, 4), (5, 8)]


def test_touching_merge():
    assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]


def test_contained_interval_keeps_larger_end():
    assert merge_intervals([(1, 10), (2, 3), (4, 5)]) == [(1, 10)]


def test_input_not_mutated():
    data = [(5, 8), (1, 3)]
    snapshot = list(data)
    merge_intervals(data)
    assert data == snapshot


def test_returns_tuples():
    out = merge_intervals([(1, 2), (2, 3)])
    assert all(isinstance(x, tuple) for x in out)


def test_single():
    assert merge_intervals([(4, 4)]) == [(4, 4)]
