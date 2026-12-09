from task1 import TTLCache


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def make(cap=2, ttl=10):
    c = Clock()
    return TTLCache(cap, ttl, clock=c), c


def test_basic_put_get_default():
    cache, _ = make()
    cache.put("a", 1)
    assert cache.get("a") == 1
    assert cache.get("zzz") is None
    assert cache.get("zzz", 42) == 42


def test_expires_when_age_reaches_ttl():
    cache, c = make()
    cache.put("a", 1)
    c.t = 9.9
    assert cache.get("a") == 1
    c.t = 10
    assert cache.get("a") is None


def test_lru_eviction_uses_recency_of_get():
    cache, _ = make(cap=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")
    cache.put("c", 3)
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3


def test_put_existing_resets_ttl_and_value():
    cache, c = make()
    cache.put("a", 1)
    c.t = 6
    cache.put("a", 2)
    c.t = 12
    assert cache.get("a") == 2


def test_get_does_not_reset_ttl():
    cache, c = make()
    cache.put("a", 1)
    c.t = 6
    assert cache.get("a") == 1
    c.t = 11
    assert cache.get("a") is None


def test_len_ignores_expired():
    cache, c = make()
    cache.put("a", 1)
    cache.put("b", 2)
    assert len(cache) == 2
    c.t = 11
    assert len(cache) == 0


def test_expired_entries_dropped_before_lru_eviction():
    cache, c = make(cap=2)
    cache.put("a", 1)
    c.t = 5
    cache.put("b", 2)
    c.t = 11  # a expired (age 11), b alive (age 6)
    cache.put("c", 3)  # must drop expired a, NOT evict live b
    assert cache.get("b") == 2
    assert cache.get("c") == 3
    assert len(cache) == 2
