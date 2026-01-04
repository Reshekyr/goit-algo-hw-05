# task_1_hashtable.py
from __future__ import annotations

from typing import Any, List, Tuple


class HashTable:
    def __init__(self, size: int = 10) -> None:
        self.size = size
        self.table: List[List[Tuple[Any, Any]]] = [[] for _ in range(size)]

    def _hash(self, key: Any) -> int:
        return hash(key) % self.size

    def insert(self, key: Any, value: Any) -> None:
        idx = self._hash(key)
        bucket = self.table[idx]

        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return

        bucket.append((key, value))

    def get(self, key: Any) -> Any:
        idx = self._hash(key)
        for k, v in self.table[idx]:
            if k == key:
                return v
        return None

    def delete(self, key: Any) -> bool:
        """
        Deletes key-value pair by key.
        Returns True if deleted, False if key not found.
        """
        idx = self._hash(key)
        bucket = self.table[idx]

        for i, (k, _) in enumerate(bucket):
            if k == key:
                del bucket[i]
                return True
        return False


if __name__ == "__main__":
    ht = HashTable()
    ht.insert("a", 1)
    ht.insert("b", 2)
    print(ht.get("a"))          # 1
    print(ht.delete("a"))       # True
    print(ht.get("a"))          # None
    print(ht.delete("a"))       # False
