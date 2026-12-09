```python
import time
from collections import OrderedDict
from typing import Any, Callable, Tuple, Optional


class TTLCache:
    """
    A cache with Time-To-Live (TTL) expiration and Least Recently Used (LRU) eviction.

    Attributes:
        capacity (int): The maximum number of non-expired entries allowed in the cache.
        ttl (float): The duration in seconds before an entry is considered expired.
        clock (Callable[[], float]): A zero-argument callable returning the current time.
    """

    def __init__(self, capacity: int, ttl: float, clock: Callable[[], float] = time.monotonic):
        """
        Initializes the TTLCache.

        Args:
            capacity: Maximum number of entries allowed.
            ttl: Time-to-live in seconds.
            clock: A callable returning the current time (defaults to time.monotonic).
        """
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        # Internal storage: {key: (value, stored_at_timestamp)}
        # OrderedDict is used to maintain LRU order (end is most recent).
        self._cache: OrderedDict[Any, Tuple[Any, float]] = OrderedDict()

    def put(self, key: Any, value: Any) -> None:
        """
        Stores the value associated with the key.

        If the key already exists, the value is updated and both its TTL and 
        recency are reset. If the cache is full, all expired entries are 
        removed first. If the cache remains full after cleaning, the 
        least recently used entry is evicted.

        Args:
            key: The key to store.
            value: The value to store.
        """
        if key in self._cache:
            # Remove existing to reset both TTL and recency upon re-insertion
            del self._cache[key]
        elif len(self._cache) >= self.capacity:
            now = self.clock()
            # 1. Drop all expired entries
            expired_keys = [
                k for k, (_, timestamp) in self._cache.items()
                if now - timestamp >= self.ttl
            ]
            for k in expired_keys:
                del self._cache[k]

            # 2. If still full, evict the least recently used (the first item)
            if len(self._cache) >= self.capacity:
                self._cache.popitem(last=False)

        self._cache[key] = (value, self.clock())

    def get(self, key: Any, default: Optional[Any] = None) -> Any:
        """
        Returns the value for the key, or the default if the key is missing or expired.

        A successful hit updates the key's recency (moves to end) but does 
        not reset its TTL.

        Args:
            key: The key to retrieve.
            default: The value to return if the key is missing or expired.

        Returns:
            The stored value or the provided default.
        """
        if key not in self._cache:
            return default

        value, timestamp = self._cache[key]
        if self.clock() - timestamp >= self.ttl:
            del self._cache[key]
            return default

        # Update recency: move key to the end of OrderedDict
        self._cache.move_to_end(key)
        return value

    def __len__(self) -> int:
        """
        Returns the number of non-expired entries in the cache.

        Returns:
            The count of entries where (current_time - stored_at) < ttl.
        """
        now = self.clock()
        return sum(
            1 for _, (_, timestamp) in self._cache.items()
            if now - timestamp < self.ttl
        )
```