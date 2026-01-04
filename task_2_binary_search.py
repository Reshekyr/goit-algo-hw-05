# task_2_binary_search.py
from __future__ import annotations

from typing import List, Optional, Tuple


def binary_search_upper_bound(arr: List[float], target: float) -> Tuple[int, Optional[float]]:
    """
    Binary search in sorted array of floats.

    Returns:
      (iterations, upper_bound)
    where upper_bound is the smallest element >= target, or None if doesn't exist.
    """
    left = 0
    right = len(arr) - 1
    iterations = 0
    candidate_index: Optional[int] = None

    while left <= right:
        iterations += 1
        mid = (left + right) // 2

        if arr[mid] >= target:
            candidate_index = mid
            right = mid - 1
        else:
            left = mid + 1

    upper_bound = arr[candidate_index] if candidate_index is not None else None
    return iterations, upper_bound


if __name__ == "__main__":
    data = [0.1, 0.5, 1.3, 2.0, 2.0, 4.7, 10.2]
    print(binary_search_upper_bound(data, 2.0))   # iterations, 2.0
    print(binary_search_upper_bound(data, 2.1))   # -> 4.7
    print(binary_search_upper_bound(data, 11.0))  # -> None
