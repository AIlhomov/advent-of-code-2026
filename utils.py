"""Generic parsing helpers. Import in solutions with: from utils import *"""

import re
from collections import Counter, defaultdict, deque  # noqa: F401
from functools import cache  # noqa: F401
from itertools import combinations, permutations, product  # noqa: F401
import heapq  # noqa: F401
import math  # noqa: F401

DIRS4 = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # up, right, down, left (row, col)
DIRS8 = DIRS4 + [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def lines(data: str) -> list[str]:
    return data.splitlines()


def blocks(data: str) -> list[str]:
    """Split on blank lines."""
    return data.split("\n\n")


def ints(s: str) -> list[int]:
    """All integers (incl. negatives) in a string."""
    return [int(x) for x in re.findall(r"-?\d+", s)]


def grid(data: str) -> dict[tuple[int, int], str]:
    """{(row, col): char} for a character grid."""
    return {(r, c): ch for r, line in enumerate(data.splitlines()) for c, ch in enumerate(line)}
