"""Core sampling logic for log-sample-tools.

The problem: a log file with thousands of near-identical lines is hard to skim.
We want to keep the first and last line (they usually carry the start and end of
an event) and then keep a bounded number of lines from the middle.

The chosen interpretation: sampling is positional, not content-based. We keep
the first and last lines, and then keep every k-th line from the middle, where
k is chosen so the middle contributes at most ``max_middle`` lines. This is
simple, deterministic, and does not require parsing the log format. A
content-based sampler would collapse distinct messages and hide the very
repetition the user may want to see the shape of.
"""

from __future__ import annotations

from typing import Iterable, Iterator, List, Sequence


def sample_lines(
    lines: Iterable[str],
    max_middle: int = 5,
) -> List[str]:
    """Return a sampled list of lines, always including the first and last.

    ``max_middle`` is the maximum number of lines kept from the strict middle
    (everything between the first and last line). If the input has at most
    ``max_middle + 2`` lines, every line is returned unchanged. Otherwise the
    middle is thinned by keeping every ``k``-th line, where ``k`` is the
    smallest integer such that the kept middle has at most ``max_middle``
    lines.

    The first and last lines are always present, even for a single-line input
    (in which case the same line is both first and last and appears once).

    Raises ``ValueError`` if ``max_middle`` is negative.
    """
    if max_middle < 0:
        raise ValueError("max_middle must be non-negative")

    materialized: Sequence[str] = list(lines)
    n = len(materialized)

    if n == 0:
        return []
    if n <= max_middle + 2:
        return list(materialized)

    # n > max_middle + 2, so n >= 3 and there is a non-empty middle.
    middle = materialized[1:-1]
    middle_len = len(middle)

    # Smallest k such that ceil(middle_len / k) <= max_middle.
    # max_middle is at least 0 here; guard against 0 by treating it as no
    # middle lines kept, which still preserves first and last.
    if max_middle == 0:
        return [materialized[0], materialized[-1]]

    k = (middle_len + max_middle - 1) // max_middle

    kept: List[str] = [materialized[0]]
    for i in range(0, middle_len, k):
        kept.append(middle[i])
    kept.append(materialized[-1])
    return kept


def sample_text(
    text: str,
    max_middle: int = 5,
) -> str:
    """Sample the lines of ``text`` and join them with newlines.

    A trailing newline in the input is preserved. This matters because logs
    are line-oriented and callers often concatenate the result with more
    output; silently dropping the final newline would merge two records.
    """
    had_trailing_newline = text.endswith("\n")
    # splitlines() drops the terminator, so re-adding one at the end restores
    # the original shape for the common case of a well-formed text file.
    lines = text.splitlines()
    sampled = sample_lines(lines, max_middle=max_middle)
    if not sampled:
        return ""
    result = "\n".join(sampled)
    if had_trailing_newline:
        result += "\n"
    return result
