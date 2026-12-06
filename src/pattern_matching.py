"""Exact pattern matching algorithms used by the project.

The search functions are implemented directly. Python's str.find is used only
as an independent reference in tests and benchmark validation.
"""


def naive_search(text, pattern):
    """Return every starting position and the number of character comparisons."""
    matches = []
    comparisons = 0

    text_length = len(text)
    pattern_length = len(pattern)

    if pattern_length == 0:
        return list(range(text_length + 1)), comparisons

    if pattern_length > text_length:
        return matches, comparisons

    for start in range(text_length - pattern_length + 1):
        j = 0

        while j < pattern_length:
            comparisons += 1

            if text[start + j] != pattern[j]:
                break

            j += 1

        if j == pattern_length:
            matches.append(start)

    return matches, comparisons


def preprocess_bad_character(pattern):
    """Build a dictionary containing the last position of each pattern letter."""
    last_position = {}

    for i in range(len(pattern)):
        last_position[pattern[i]] = i

    return last_position


def preprocess_good_suffix(pattern):
    """Build the strong good-suffix shift table for Boyer-Moore."""
    m = len(pattern)
    shift = [0] * (m + 1)
    border_position = [0] * (m + 1)

    i = m
    j = m + 1
    border_position[i] = j

    while i > 0:
        while j <= m and pattern[i - 1] != pattern[j - 1]:
            if shift[j] == 0:
                shift[j] = j - i

            j = border_position[j]

        i -= 1
        j -= 1
        border_position[i] = j

    j = border_position[0]

    for i in range(m + 1):
        if shift[i] == 0:
            shift[i] = j

        if i == j:
            j = border_position[j]

    return shift


def boyer_moore_search(text, pattern, bad_character=None, good_suffix=None):
    """Return every match using the bad-character and good-suffix rules.

    Preprocessing tables can be supplied so a benchmark can time preprocessing
    separately from the query itself.
    """
    matches = []
    comparisons = 0

    n = len(text)
    m = len(pattern)

    if m == 0:
        return list(range(n + 1)), comparisons

    if m > n:
        return matches, comparisons

    if bad_character is None:
        bad_character = preprocess_bad_character(pattern)

    if good_suffix is None:
        good_suffix = preprocess_good_suffix(pattern)

    start = 0

    while start <= n - m:
        j = m - 1

        # Boyer-Moore compares the pattern from right to left.
        while j >= 0:
            comparisons += 1

            if pattern[j] == text[start + j]:
                j -= 1
            else:
                break

        if j < 0:
            matches.append(start)

            # This shift also preserves overlapping occurrences.
            start += max(1, good_suffix[0])
        else:
            mismatched_character = text[start + j]
            bad_shift = j - bad_character.get(mismatched_character, -1)
            good_shift = good_suffix[j + 1]

            if bad_shift < 1:
                bad_shift = 1

            # Both rules are safe; choose the larger valid shift.
            start += max(1, bad_shift, good_shift)

    return matches, comparisons


def python_find_all(text, pattern):
    """Return all matches using str.find; this is a reference, not our algorithm."""
    if pattern == "":
        return list(range(len(text) + 1))

    matches = []
    start = 0

    while True:
        position = text.find(pattern, start)

        if position == -1:
            break

        matches.append(position)
        start = position + 1  # +1 is important: it keeps overlapping matches.

    return matches
