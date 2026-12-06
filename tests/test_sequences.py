import pytest

from engine.matrix import Matrix
from engine.sequences import generate_sequences, sequences_are_fair, trace_path

PATH_LENGTH = 8
SEQUENCE_COUNT = 3
MAX_LENGTH = 4
MIN_SHARED = 1


# trace_path tests


def test_path_length() -> None:
    """Traces a path of the correct length"""
    matrix = Matrix()
    path = trace_path(matrix, 0)
    path2 = trace_path(matrix, 5)
    path3 = trace_path(matrix, 10)
    assert len(path) == 0
    assert len(path2) == 5
    assert len(path3) == 10


def test_error_if_path_too_long() -> None:
    """Error is raised if path is longer than matrix.size * 2"""
    matrix = Matrix(4)
    with pytest.raises(ValueError):
        trace_path(matrix, 10)


def test_first_path_code_is_in_row_0() -> None:
    """Path begins in first row of matrix"""
    matrix = Matrix()
    path = trace_path(matrix, 5)

    # check the first digit of the first tuple
    assert path[0][0] == 0


def test_each_position_is_inside_grid() -> None:
    """All path coordinates fall within matrix bounds"""
    matrix = Matrix()
    path = trace_path(matrix, 5)
    for row, col in path:
        assert 0 <= row < matrix.size
        assert 0 <= col < matrix.size


def test_all_positions_are_unique() -> None:
    """Path contains no duplicates"""
    matrix = Matrix()
    path = trace_path(matrix, 5)
    path2 = trace_path(matrix, (matrix.size * 2))
    assert len(set(path)) == len(path)
    assert len(set(path2)) == len(path2)


def test_row_col_rotation() -> None:
    """Path rotates row/column for each coordinate"""
    matrix = Matrix()
    path = trace_path(matrix, (matrix.size * 2))

    # start loop at path[1] and store path[0] as prev
    for i in range(1, len(path)):
        prev, curr = path[i - 1], path[i]
        if i % 2 == 0:
            assert curr[0] == prev[0]  # checks row
        else:
            assert curr[1] == prev[1]  # checks column


# generate_sequence tests


def test_returns_correct_number_of_sequences() -> None:
    """generate_sequences() returns sequence_count sequences"""

    # loop tests 100 random grids to prevent lucky passes
    for _ in range(100):
        matrix = Matrix()
        sequences = generate_sequences(
            matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
        )

        assert len(sequences) == SEQUENCE_COUNT


def test_no_sequences_longer_than_max_length() -> None:
    """Generated sequences are not longer than MAX_LENGTH"""

    # loop tests 100 random grids to prevent lucky passes
    for _ in range(100):
        matrix = Matrix()
        sequences = generate_sequences(
            matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
        )

        for sequence in sequences:
            assert len(sequence) <= MAX_LENGTH


def test_every_code_is_in_code_pool() -> None:
    """Confirm each code in each sequence comes from the code pool used
        to make the matrix.
    """
    matrix = Matrix()
    sequences = generate_sequences(
        matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
    )

    # loop tests 100 random grids to prevent lucky passes
    for _ in range(100):
        for sequence in sequences:
            for code in sequence:
                assert code in matrix.code_pool


def test_sequences_sorted_shortest_first() -> None:
    """generated sequences are sorted shortest to longest"""

    # loop tests 100 random grids to prevent lucky passes
    for _ in range(100):
        matrix = Matrix()
        sequences = generate_sequences(
            matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
        )

        assert sequences == sorted(sequences, key=len)


def test_sequences_pass_fairness_check() -> None:
    """Each set of sequences pass sequences_are_fair"""

    # loop tests 100 random grids to prevent lucky passes
    for _ in range(100):
        matrix = Matrix()
        sequences = generate_sequences(
            matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
        )
        assert sequences_are_fair(sequences)
