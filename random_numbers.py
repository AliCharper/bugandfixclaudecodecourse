"""Utilities for generating random numbers."""

import random


def generateRandomNumbers(count: int, low: int = 0, high: int = 100) -> list[int]:
    """Return a list of `count` random integers in the inclusive range [low, high]."""
    if count < 0:
        raise ValueError("count must be non-negative")
    if low > high:
        raise ValueError("low must be <= high")
    return [random.randint(low, high) for _ in range(count)]


if __name__ == "__main__":
    print(generateRandomNumbers(2))
