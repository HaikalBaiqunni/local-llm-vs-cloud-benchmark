```python
"""
task1.py

A simple TTL (time‑to‑live) cache implementation.
"""

from __future__ import annotations

import time
from collections import OrderedDict
from typing import Callable, Generic, Iterable, Iterator, MutableMapping, Tuple, TypeVar, Optional

K = TypeVar("K")
V = TypeVar("V")


class TTLCache(Generic[K, V]):
    """
    A cache that stores key/value pairs with a time‑to‑live (TTL) and a
    least‑recently‑used (LRU) eviction policy.

    Parameters
    ----------
    capacity : int
        Maximum number of entries the cache can hold.
    ttl : float
        Time‑to‑live in seconds for each entry.
    clock : Callable[[], float], optional
        A zero‑argument callable returning the current time.  Defaults to
        :func:`time.monotonic`.  This can be overridden in tests to fake time.

    Notes
    -----
    * ``put`` updates an existing key's value, resets its TTL, and marks it as
      most recently used.
    * ``get`` returns the value if it exists and is not expired; otherwise
      returns the provided default.  A hit marks the key as most recently
      used but does **not** reset its TTL.
    * When inserting a new key and the cache is full, all expired entries are
      first removed.  If the cache remains full, the least recently used
      entry is evicted.
    * ``__len__`` returns the number of non‑expired entries currently in the
      cache.  It does not modify the cache.
    """

    def __init__(self, capacity: int, ttl: float, clock: Callable[[], float] = time.monotonic) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        if ttl <= 0:
            raise ValueError("ttl must be positive")
        self._capacity: int = capacity
        self._ttl: float = ttl
        self._clock: Callable[[], float] = clock
        # OrderedDict to keep track of recency: last item is most recently used.
        self._store: "OrderedDict[K, Tuple[V, float]]" = OrderedDict()

    def put(self, key: K, value: V) -> None:
        """
        Insert or update a key/value pair.

        If the key already exists, its value and stored time are updated and
        it becomes the most recently used entry.  If the key is new and the
        cache is full, expired entries are purged first; if it remains full,
        the least recently used entry is evicted.

        Parameters
        ----------
        key : K
            The key to store.
        value : V
            The value to associate with the key.
        """
        now = self._clock()
        if key in self._store:
            # Update value and timestamp, and mark as most recently used.
            self._store[key] = (value, now)
            self._store.move_to_end(key)
            return

        # If the cache is full, first remove all expired entries.
        if len(self._store) >= self._capacity:
            self._purge_expired()

        # After purging, if still full, evict LRU.
        if len(self._store) >= self._capacity:
            # popitem(last=False) removes the least recently used item.
            self._store.popitem(last=False)

        # Insert new entry as most recently used.
        self._store[key] = (value, now)
        # No need to move_to_end since it's new.

    def get(self, key: K, default: Optional[V] = None) -> Optional[V]:
        """
        Retrieve the value for a key if it exists and is not expired.

        A cache hit updates the key's recency but does not reset its TTL.

        Parameters
        ----------
        key : K
            The key to look up.
        default : Optional[V], optional
            Value to return if the key is missing or expired.  Defaults to None.

        Returns
        -------
        Optional[V]
            The stored value or the default.
        """
        entry = self._store.get(key)
        if entry is None:
            return default

        value, stored_at = entry
        if self._clock() - stored_at >= self._ttl:
            # Entry expired: remove and return default.
            del self._store[key]
            return default

        # Hit: update recency.
        self._store.move_to_end(key)
        return value

    def __len__(self) -> int:
        """
        Return the number of non‑expired entries in the cache.

        This method does not modify the cache.
        """
        now = self._clock()
        count = 0
        for _, (_, stored_at) in self._store.items():
            if now - stored_at < self._ttl:
                count += 1
        return count

    # --------------------------------------------------------------------- #
    # Internal helpers
    # --------------------------------------------------------------------- #

    def _purge_expired(self) -> None:
        """
        Remove all expired entries from the cache.
        """
        now = self._clock()
        keys_to_remove: list[K] = [
            key for key, (_, stored_at) in self._store.items()
            if now - stored_at >= self._ttl
        ]
        for key in keys_to_remove:
            del self._store[key]
```