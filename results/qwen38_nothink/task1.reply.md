```python
"""Task 1: TTL Cache implementation."""

import time
from collections import OrderedDict
from typing import Any, Callable


class TTLCache:
    """A thread-safe-ish (not truly thread-safe) TTL-based LRU cache."""

    def __init__(self, capacity: int, ttl: float, clock: Callable[[], float] = time.monotonic):
        """Initialize the TTLCache.

        Args:
            capacity: Maximum number of entries in the cache.
            ttl: Time-to-live for each entry (in seconds).
            clock: Zero-argument callable returning current time. Defaults to time.monotonic.
        """
        self._capacity = capacity
        self._ttl = ttl
        self._clock = clock
        # OrderedDict maps key -> (value, stored_at)
        self._data: "OrderedDict[Any, tuple[Any, float]]" = OrderedDict()

    def _is_expired(self, key: Any) -> bool:
        """Check if the entry for `key` is expired.

        Args:
            key: The cache key to check.

        Returns:
            True if the entry exists and is expired, False otherwise.
        """
        if key not in self._data:
            return False
        _, stored_at = self._data[key]
        return self._clock() - stored_at >= self._ttl

    def _purge_expired(self) -> None:
        """Remove all expired entries from the cache."""
        now = self._clock()
        keys_to_remove = []
        for key, (_, stored_at) in self._data.items():
            if now - stored_at >= self._ttl:
                keys_to_remove.append(key)
        for key in keys_to_remove:
            del self._data[key]

    def put(self, key: Any, value: Any) -> None:
        """Store a value in the cache.

        If the key already exists, replace its value and reset both its TTL
        and its recency (move to most recently used).

        Args:
            key: The key under which to store the value.
            value: The value to store.
        """
        now = self._clock()

        if key in self._data:
            # Update existing entry: replace value, reset TTL and recency
            self._data[key] = (value, now)
            # Move to end (most recently used)
            self._data.move_to_end(key)
        else:
            # If cache is at capacity, purge expired entries first
            if len(self._data) >= self._capacity:
                self._purge_expired()

            # Still full? Evict LRU
            while len(self._data) >= self._capacity:
                self._data.popitem(last=False)  # Remove least recently used (first item)

            # Insert new entry
            self._data[key] = (value, now)

    def get(self, key: Any, default: Any = None) -> Any:
        """Retrieve a value from the cache.

        If the key exists and is not expired, return its value and mark it as
        most recently used. Note: getting does NOT reset the TTL.

        Args:
            key: The key to look up.
            default: Value to return if the key is missing or expired.

        Returns:
            The cached value if present and not expired, otherwise `default`.
        """
        if key not in self._data:
            return default

        _, stored_at = self._data[key]
        if self._clock() - stored_at >= self._ttl:
            # Expired: remove it
            del self._data[key]
            return default

        # Hit: move to most recently used, but do NOT reset TTL
        self._data.move_to_end(key)
        return self._data[key][0]

    def __len__(self) -> int:
        """Return the number of non-expired entries in the cache."""
        now = self._clock()
        count = 0
        for key, (_, stored_at) in self._data.items():
            if now - stored_at < self._ttl:
                count += 1
        return count

    def __contains__(self, key: Any) -> bool:
        """Check if a key is present and not expired.

        Args:
            key: The key to check.

        Returns:
            True if the key exists and its entry is not expired.
        """
        if key not in self._data:
            return False
        _, stored_at = self._data[key]
        return self._clock() - stored_at < self._ttl
```