```python
from collections import OrderedDict
import time
from typing import Any, Callable


class TTLCache:
    """
    A Least Recently Used (LRU) cache with Time-To-Live (TTL) expiration.

    Attributes:
        capacity (int): The maximum number of non-expired items allowed.
        ttl (float): The duration in seconds before an entry expires.
        clock (Callable[[], float]): A function to get the current time.
    """

    def __init__(self, capacity: int, ttl: float, clock: Callable[[], float] = time.monotonic):
        """
        Initializes the TTLCache.

        Args:
            capacity: Maximum number of items to store.
            ttl: Time-to-live in seconds.
            clock: A zero-argument callable returning the current time.
        """
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        # _cache maps key -> (value, timestamp)
        self._cache: OrderedDict[Any, tuple[Any, float]] = OrderedDict()

    def put(self, key: Any, value: Any) -> None:
        """
        Stores the value in the cache. If the key exists, it updates the
        value and resets both its TTL and its recency. If the cache is
        full, it first removes all expired entries; if still at capacity,
        it evicts the least recently used entry.

        Args:
            key: The key to store.
            value: The value to store.
        """
        if key in self._cache:
            self._cache.move_to_end(key)
            self._cache[key] = (value, self.clock())
            return

        if len(self._cache) >= self.capacity:
            now = self.clock()
            # 1. Drop all expired entries
            expired_keys = [
                k for k, (_, timestamp) in self._cache.items()
                if now - timestamp >= self.ttl
            ]
            for k in expired_keys:
                del self._cache[k]

            # 2. If still full, evict the least recently used entry
            if len(self._cache) >= self.capacity:
                self._cache.popitem(last=False)

        self._cache[key] = (value, self.clock())

    def get(self, key: Any, default: Any = None) -> Any:
        """
        Returns the value associated with the key, or default if the key
        is missing or expired. A successful hit updates the key's recency.

        Args:
            key: The key to retrieve.
            default: Value to return if key is missing or expired.

        Returns:
            The stored value or the default value.
        """
        if key not in self._cache:
            return default

        value, timestamp = self._cache[key]
        if self.clock() - timestamp >= self.ttl:
            del self._cache[key]
            return default

        # Hit: move to end to mark as most recently used
        self._cache.move_to_end(key)
        return value

    def __len__(self) -> int:
        """
        Returns the number of non-expired entries in the cache.

        Returns:
            The count of active, non-expired entries.
        """
        now = self.clock()
        return sum(1 for _, timestamp in self._cache.values() if now - timestamp < self.ttl)
```