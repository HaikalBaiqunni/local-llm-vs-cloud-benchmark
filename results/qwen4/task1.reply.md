```python
"""task1.py -- a small TTL (time-to-live) + LRU cache implemented on the standard library only."""

from __future__ import annotations

import time
from collections import OrderedDict
from typing import Any, Callable, Iterator, Optional, Tuple

Clock = Callable[[], float]


class TTLCache:
    """A fixed-capacity cache whose entries expire after a fixed lifetime.

    Behaviour summary
    -----------------
    * Every entry remembers the instant it was stored (``stored_at``) and its
      value.  An entry is considered expired when ``clock() - stored_at >= ttl``.
    * ``put`` inserts or replaces an entry.  Replacing a key refreshes BOTH the
      expiry timestamp (new TTL window) and the recency ordering.
    * ``get`` returns the current value of a live entry, otherwise ``default``.
      A successful hit marks the key as most recently used but does NOT extend
      its lifetime.
    * When a brand new key is inserted into a full cache, expired entries are
      dropped first; only if the cache is still full is the least recently used
      entry evicted.

    Parameters
    ----------
    capacity:
        Maximum number of entries the cache may hold (``capacity <= 0`` means
        nothing is ever retained).
    ttl:
        Lifetime of an entry, in whatever unit ``clock`` reports (seconds for
        :func:`time.monotonic`).
    clock:
        Zero-argument callable returning "now".  Injectable so tests can fake
        the passage of time.

    Examples
    --------
    >>> cache = TTLCache(capacity=1, ttl=10)
    >>> cache.put("a", 1)
    >>> cache.get("a")
    1
    """

    __slots__ = ("capacity", "ttl", "clock", "_store")

    def __init__(self, capacity: int, ttl: float, clock: Clock = time.monotonic) -> None:
        """Create an empty cache.

        :param capacity: maximum number of entries retained.
        :param ttl: entry lifetime in ``clock`` units.
        :param clock: zero-argument callable returning the current time.
        """
        if capacity < 0:
            raise ValueError("capacity must be non-negative")
        self.capacity: int = int(capacity)
        self.ttl: float = float(ttl)
        self.clock: Clock = clock
        # Maps key -> (stored_at, value); ordered oldest-first at the front.
        self._store: "OrderedDict[Any, Tuple[float, Any]]" = OrderedDict()

    # ------------------------------------------------------------------ helpers

    def _is_expired(self, stored_at: float, now: float) -> bool:
        """Return ``True`` if an entry stamped ``stored_at`` has expired at ``now``."""
        return now - stored_at >= self.ttl

    def _drop_expired(self, now: Optional[float] = None) -> int:
        """Remove every expired entry.  Returns how many entries were removed."""
        if now is None:
            now = self.clock()
        stale = [key for key, (stored_at, _) in self._store.items()
                 if self._is_expired(stored_at, now)]
        for key in stale:
            del self._store[key]
        return len(stale)

    # -------------------------------------------------------------------- public

    def put(self, key: Any, value: Any) -> None:
        """Store ``value`` under ``key``, refreshing its TTL and recency.

        If the cache is full and ``key`` is new, expired entries are purged
        first; if space is still unavailable, the least recently used entry is
        evicted to make room.

        :param key: hashable cache key.
        :param value: object to associate with ``key``.
        """
        now = self.clock()

        if key in self._store:
            # Updating an existing key resets both its TTL and its recency.
            del self._store[key]
        elif len(self._store) >= self.capacity:
            self._drop_expired(now)
            while len(self._store) >= self.capacity and self._store:
                self._store.popitem(last=False)  # evict least recently used

        # Inserting at the end of the OrderedDict marks it most-recently-used.
        self._store[key] = (now, value)

        while len(self._store) > self.capacity:  # defensive (e.g. capacity == 0)
            self._store.popitem(last=False)

    def get(self, key: Any, default: Optional[Any] = None) -> Optional[Any]:
        """Return the live value stored under ``key``, else ``default``.

        A hit refreshes recency only; the entry's expiry time is untouched.  An
        expired (or absent) key behaves exactly like a miss and is discarded as
        a side effect.

        :param key: hashable cache key.
        :param default: value returned on a miss or when the entry has expired.
        """
        now = self.clock()
        try:
            stored_at, value = self._store[key]
        except KeyError:
            return default

        if self._is_expired(stored_at, now):
            del self._store[key]
            return default

        self._store.move_to_end(key)  # most recently used; TTL unchanged
        return value

    def clear(self) -> None:
        """Remove every entry from the cache."""
        self._store.clear()

    def __contains__(self, key: Any) -> bool:
        """Return ``True`` if ``key`` is present and not expired (does not touch recency)."""
        now = self.clock()
        entry = self._store.get(key)
        return entry is not None and not self._is_expired(entry[0], now)

    def __len__(self) -> int:
        """Return the number of entries that are currently non-expired."""
        now = self.clock()
        return sum(1 for stored_at, _ in self._store.values()
                   if not self._is_expired(stored_at, now))

    def __iter__(self) -> Iterator[Any]:
        """Iterate over live keys, least recently used first."""
        now = self.clock()
        for key, (stored_at, _) in list(self._store.items()):
            if not self._is_expired(stored_at, now):
                yield key

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return (f"{type(self).__name__}(capacity={self.capacity}, ttl={self.ttl}, "
                f"size={len(self)})")


if __name__ == "__main__":  # pragma: no cover - tiny manual smoke test
    fake_now = [100.0]
    cache = TTLCache(capacity=2, ttl=5.0, clock=lambda: fake_now[0])

    cache.put("a", 1)
    cache.put("b", 2)
    fake_now[0] += 5.0                      # "a" expires (>= ttl)
    print(cache.get("a"))                   # None
    print(len(cache))                       # 1
    cache.put("c", 3)                       # expired "a" is dropped first
    print(list(iter(cache)))                # ['b', 'c']
```