import pytest

from engine.matrix import Matrix
from engine.sequences import (
    assign_coordinate_indices_to_sequences,
    assign_sequence_lengths,
    generate_sequences,
    is_sequence_complete,
    sequence_progress,
    sequences_are_fair,
    trace_path,
)

PATH_LENGTH = 8
SEQUENCE_COUNT = 3
MAX_LENGTH = 4
MIN_SHARED = 1
SEQUENCE_LENGTHS = [4, 3, 3]


# trace_path tests
class TestTracePath:
    def test_path_length(self) -> None:
        """Traces a path of the correct length"""
        matrix = Matrix()
        path = trace_path(matrix, 0)
        path2 = trace_path(matrix, 5)
        path3 = trace_path(matrix, 10)
        assert len(path) == 0
        assert len(path2) == 5
        assert len(path3) == 10

    def test_error_if_path_too_long(self) -> None:
        """Error is raised if path is longer than matrix.size * 2"""
        matrix = Matrix(4)
        with pytest.raises(ValueError):
            trace_path(matrix, 10)

    def test_first_path_code_is_in_row_0(self) -> None:
        """Path begins in first row of matrix"""
        matrix = Matrix()
        path = trace_path(matrix, 5)

        # check the first digit of the first tuple
        assert path[0][0] == 0

    def test_each_position_is_inside_grid(self) -> None:
        """All path coordinates fall within matrix bounds"""
        matrix = Matrix()
        path = trace_path(matrix, 5)
        for row, col in path:
            assert 0 <= row < matrix.size
            assert 0 <= col < matrix.size

    def test_all_positions_are_unique(self) -> None:
        """Path contains no duplicates"""
        matrix = Matrix()
        path = trace_path(matrix, 5)
        path2 = trace_path(matrix, (matrix.size * 2))
        assert len(set(path)) == len(path)
        assert len(set(path2)) == len(path2)

    def test_row_col_rotation(self) -> None:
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
class TestGenerateSequences:
    def test_returns_correct_number_of_sequences(self) -> None:
        """generate_sequences() returns sequence_count sequences"""

        # loop tests 100 random grids to prevent lucky passes
        for _ in range(100):
            matrix = Matrix()
            sequences = generate_sequences(
                matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
            )

            assert len(sequences) == SEQUENCE_COUNT

    def test_no_sequences_longer_than_max_length(self) -> None:
        """Generated sequences are not longer than MAX_LENGTH"""

        # loop tests 100 random grids to prevent lucky passes
        for _ in range(100):
            matrix = Matrix()
            sequences = generate_sequences(
                matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
            )

            for sequence in sequences:
                assert len(sequence) <= MAX_LENGTH

    def test_every_code_is_in_code_pool(self) -> None:
        """Confirm each code in each sequence comes from the code pool used
        to make the matrix.
        """

        # loop tests 100 random grids to prevent lucky passes
        for _ in range(100):
            matrix = Matrix()
            sequences = generate_sequences(
                matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
            )

            for sequence in sequences:
                for code in sequence:
                    assert code in matrix.code_pool

    def test_sequences_sorted_shortest_first(self) -> None:
        """generated sequences are sorted shortest to longest"""

        # loop tests 100 random grids to prevent lucky passes
        for _ in range(100):
            matrix = Matrix()
            sequences = generate_sequences(
                matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
            )

            assert sequences == sorted(sequences, key=len)

    def test_sequences_pass_fairness_check(self) -> None:
        """Each set of sequences pass sequences_are_fair"""

        # loop tests 100 random grids to prevent lucky passes
        for _ in range(100):
            matrix = Matrix()
            sequences = generate_sequences(
                matrix, PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
            )
            assert sequences_are_fair(sequences)


# assign_sequence_lengths tests
class TestAssignSequenceLengths:
    def test_error_if_max_length_too_small(self) -> None:
        """Error raised if max_length < 2"""
        with pytest.raises(ValueError):
            assign_sequence_lengths(PATH_LENGTH, SEQUENCE_COUNT, 1, MIN_SHARED)

    def test_error_if_max_length_too_large(self) -> None:
        """Error raised if max_length >= path_length"""
        with pytest.raises(ValueError):
            assign_sequence_lengths(PATH_LENGTH, SEQUENCE_COUNT, 10, MIN_SHARED)

        # edge case of max_length == path_length
        with pytest.raises(ValueError):
            assign_sequence_lengths(
                PATH_LENGTH, SEQUENCE_COUNT, PATH_LENGTH, MIN_SHARED
            )

    def test_error_if_min_shared_less_than_one(self) -> None:
        """Error raised if min_shared < 1"""
        with pytest.raises(ValueError):
            assign_sequence_lengths(PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, 0)

    def test_error_if_min_shared_too_large(self) -> None:
        """Error raised if min_shared > (sequence_count * max_length) - path_length"""
        with pytest.raises(ValueError):
            assign_sequence_lengths(PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, 10)

    def test_sequence_count_lengths_returned(self) -> None:
        """Returns the correct number of sequence lengths"""
        lengths = assign_sequence_lengths(
            PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
        )
        assert len(lengths) == SEQUENCE_COUNT

    def test_sequence_lengths_are_suitable(self) -> None:
        """First length == max_length, all others are <= max_length"""
        lengths = assign_sequence_lengths(
            PATH_LENGTH, SEQUENCE_COUNT, MAX_LENGTH, MIN_SHARED
        )
        assert lengths[0] == MAX_LENGTH
        for length in lengths:
            assert length <= MAX_LENGTH


# assign_coordinates_indices_to_sequences tests
class TestAssignCoordinateIndicesToSequences:
    def test_index_sequences_have_assigned_lengths(self) -> None:
        """Each index list is as long as previously assigned"""

        for _ in range(100):
            index_sequences = assign_coordinate_indices_to_sequences(
                PATH_LENGTH, SEQUENCE_LENGTHS
            )

            for index_sequence, length in zip(index_sequences, SEQUENCE_LENGTHS):
                assert len(index_sequence) == length

    def test_every_path_index_is_in_at_least_one_sequence(self) -> None:
        """Each coordinate index appears in at least one index_sequence"""

        indices = range(PATH_LENGTH)
        for _ in range(100):
            index_sequences = assign_coordinate_indices_to_sequences(
                PATH_LENGTH, SEQUENCE_LENGTHS
            )
            # flattened list of all indices in index_sequences
            flattened = [
                index for index_sequence in index_sequences for index in index_sequence
            ]

            assert set(flattened) == set(indices)

    def test_each_index_sequence_is_sorted(self) -> None:
        """Indices within each index sequence are in ascending (path) order"""

        for _ in range(100):
            index_sequences = assign_coordinate_indices_to_sequences(
                PATH_LENGTH, SEQUENCE_LENGTHS
            )

            for index_sequence in index_sequences:
                assert index_sequence == sorted(index_sequence)


# sequences_are_fair tests
class TestSequencesAreFair:
    def test_return_false_if_sequences_are_identical(self) -> None:
        """Not fair if two sequences are identical"""

        sequences = [["A1", "A2", "A3"], ["A1", "A2", "A3"]]
        assert not sequences_are_fair(sequences)

    def test_return_false_if_one_freebie_with_two_sequences(self) -> None:
        """Not fair if a freebie is possible with only two sequences"""

        sequences = [["A1", "A3"], ["A1", "A2", "A3"]]
        assert not sequences_are_fair(sequences)

    def test_return_false_if_two_freebies_with_three_sequences(self) -> None:
        """Not fair if more than one freebie is possible"""

        sequences = [["A1", "B1"], ["A2", "B2"], ["A1", "A2", "B1", "B2"]]
        assert not sequences_are_fair(sequences)

    def test_return_true_if_one_freebie_with_three_sequences(self) -> None:
        """Fair if one freebie is possible with three or more sequences"""

        sequences = [["A1", "A3"], ["A1", "A2", "A3"], ["B1", "B2", "B3"]]
        assert sequences_are_fair(sequences)

    def test_return_true_if_no_freebies(self) -> None:
        """Fair if no freebie is possible and no sequences are identical"""

        sequences = [["A1", "A2", "A3"], ["B1", "B2", "B3"]]
        assert sequences_are_fair(sequences)

    def test_fair_if_codes_are_shared_but_ordered_differently(self) -> None:
        """Fair if sequences share the same codes but in a different order"""

        sequences = [["A1", "B1", "C1"], ["C1", "A1", "B1"], ["B1", "C1", "A1"]]
        assert sequences_are_fair(sequences)


# sequence_progress tests
class TestSequenceProgress:
    def test_progress_is_zero_for_empty_buffer(self) -> None:
        """Progress is 0 when nothing has been selected yet"""

        sequence = ["A1", "A2", "A3", "A4"]
        buffer = []
        assert sequence_progress(buffer, sequence) == 0

    def test_progress_counts_partial_match(self) -> None:
        """Progress goes up by one for each matched code, in order"""

        sequence = ["A1", "A2", "A3", "A4"]
        buffer = ["A1"]
        assert sequence_progress(buffer, sequence) == 1
        buffer.append("A2")
        assert sequence_progress(buffer, sequence) == 2
        buffer.append("A3")
        assert sequence_progress(buffer, sequence) == 3

    def test_progress_skips_junk_codes(self) -> None:
        """Selected codes the sequence isn't waiting for do not count progress"""

        sequence = ["A1", "A2", "A3", "A4"]
        buffer = ["A1", "B1", "B2", "A2"]
        assert sequence_progress(buffer, sequence) == 2
        buffer.append("B3")
        assert sequence_progress(buffer, sequence) == 2
        buffer.append("A3")
        assert sequence_progress(buffer, sequence) == 3

    def test_progress_only_counts_correct_order(self) -> None:
        """Only the next code the sequence needs counts; out of order is ignored"""

        sequence = ["A1", "A2", "A3", "A4"]
        buffer = ["A4", "A3", "A2", "A1"]
        assert sequence_progress(buffer, sequence) == 1
        buffer.append("A3")
        assert sequence_progress(buffer, sequence) == 1
        buffer.append("A2")
        assert sequence_progress(buffer, sequence) == 2

    def test_sequence_complete_when_all_codes_match(self) -> None:
        """Sequence is complete when every code has been matched in order"""

        sequence = ["A1", "A2", "A3", "A4"]
        buffer = ["A1", "A2", "A3", "A4"]
        assert is_sequence_complete(buffer, sequence)

    def test_sequence_not_complete_when_partial(self) -> None:
        """Sequence is not complete while some codes are still unmatched"""

        sequence = ["A1", "A2", "A3", "A4"]
        buffer = ["A1", "A2"]
        assert not is_sequence_complete(buffer, sequence)
        buffer.append("A3")
        assert not is_sequence_complete(buffer, sequence)
