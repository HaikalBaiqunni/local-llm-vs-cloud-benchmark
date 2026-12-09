"""A least-recently-used cache with time-to-live expiration."""

import time
from collections import OrderedDict
from typing import Any, Callable, Optional


class TTLCache:
    """An LRU cache whose entries expire a fixed amount of time after being stored."""

    def __init__(
        self,
        capacity: int,
        ttl: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Initialize the TTL cache.

        Args:
            capacity: Maximum number of non-expired entries to retain.
            ttl: Time-to-live for each entry, in units returned by ``clock``.
            clock: Zero-argument callable returning the current time.
        """
        self._capacity = max(0, int(capacity))
        self._ttl = float(ttl)
        self._clock = clock
        self._store = OrderedDict()

    def _purge_expired(self, now: Optional[float] = None) -> None:
        """Remove all expired entries from the internal store.

        Args:
            now: Current time to use for expiration checks. If omitted, it is obtained
                from ``self._clock``.
        """
        if now is None:
            now = self._clock()

        expired_keys = [
            key
            for key, (_, stored_at) in self._store.items()
            if now - stored_at >= self._ttl
        ]
        for key in expired_keys:
            del self._store[key]

    def put(self, key: Any, value: Any) -> None:
        """Insert or update a cache entry.

        If the key already exists, its value is replaced and both its TTL and recency
        are reset. Otherwise, expired entries are dropped first; if the cache is still
        full, the least recently used non-expired entry is evicted before insertion.

        Args:
            key: Hashable cache key.
            value: Value to store for the key.
        """
        now = self._clock()

        if key in self._store:
            self._store[key] = (value, now)
            self._store.move_to_end(key)
            return

        if self._capacity == 0:
            return

        self._purge_expired(now)

        while len(self._store) >= self._capacity:
            self._store.popitem(last=False)

        self._store[key] = (value, now)

    def get(self, key: Any, default: Any = None) -> Any:
        """Retrieve a value from the cache.

        A successful hit updates the entry's recency but does not reset its TTL.
        Expired entries are removed and treated as missing.

        Args:
            key: Hashable cache key to look up.
            default: Value returned if the key is missing or expired.

        Returns:
            The cached value, or ``default`` if the entry cannot be retrieved.
        """
        if key not in self._store:
            return default

        value, stored_at = self._store[key]
        now = self._clock()

        if now - stored_at >= self._ttl:
            del self._store[key]
            return default

        self._store.move_to_end(key)
        return value

    def __len__(self) -> int:
        """Return the number of non-expired entries in the cache."""
        self._purge_expired()
        return len(self._store)