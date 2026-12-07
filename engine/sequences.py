import random

from engine.matrix import Matrix


def generate_sequences(
    matrix: Matrix,
    path_length: int,
    sequence_count: int,
    max_length: int,
    min_shared: int,
) -> list[list[str]]:
    """Generate solvable target sequences of hex codes, shortest first.

    If the generated sequences fail the fairness check, attempt to generate them
    again. Max 100 attempts are made (in 30,000 simulations, 100 was never reached).

    Returns:
        list[list[str]] -- [list of hex codes]

    Raises:
        RuntimeError: [if no fair set of sequences is found in 100 attempts]
    """

    for _ in range(100):
        path = trace_path(matrix, path_length)
        path_codes = [matrix.get_cell(row, col) for row, col in path]
        sequence_lengths = assign_sequence_lengths(
            path_length, sequence_count, max_length, min_shared
        )
        sequences_to_convert = assign_coordinate_indices_to_sequences(
            path_length, sequence_lengths
        )

        # convert all indices to their corresponding hex codes
        sequences = [
            [path_codes[coordinate_index] for coordinate_index in sequence]
            for sequence in sequences_to_convert
        ]

        if sequences_are_fair(sequences):
            # sorting sequences by length places shorter sequences before longer ones
            return sorted(sequences, key=len)

    raise RuntimeError("Could not build fair sequences in 100 attempts")


def trace_path(matrix: Matrix, path_length: int) -> list[tuple[int, int]]:
    """Traverse a matrix to find a solvable path of (row, col) coordinates

    Returns:
        list[tuple[int, int]] -- [(row, col)]
    """

    if path_length > matrix.size * 2:
        raise ValueError("Path length is too long for this grid")

    # start on a random cell in the top row
    row, col = (0, random.randrange(matrix.size))
    path = []
    selecting_from_column = True

    for _ in range(path_length):
        path.append((row, col))

        if len(path) == path_length:
            break

        if selecting_from_column:
            options = [r for r in range(matrix.size) if (r, col) not in path]
            row = random.choice(options)
        else:
            options = [c for c in range(matrix.size) if (row, c) not in path]
            col = random.choice(options)

        # rotate column/row selection for next coordinates
        selecting_from_column = not selecting_from_column

    return path


def assign_sequence_lengths(
    path_length: int, sequence_count: int, max_length: int, min_shared: int
) -> list[int]:
    """Determines the length of each target sequence

    Returns:
        list[int] -- [length of each target sequence]
    """

    # guards to prevent looping forever
    if max_length < 2:
        raise ValueError("max_length must be at least 2")
    if max_length >= path_length:
        raise ValueError("max_length must be shorter than the path")
    if min_shared < 1:
        raise ValueError("min_shared must be at least 1")
    if sequence_count * max_length - path_length < min_shared:
        raise ValueError("min_shared is too high for these sequences")

    while True:
        # ensure at least one sequence has a length of max_length
        lengths = [max_length] + [
            random.randint(2, max_length) for _ in range(sequence_count - 1)
        ]
        if sum(lengths) - path_length >= min_shared:
            return lengths


def assign_coordinate_indices_to_sequences(
    path_length: int, sequence_lengths: list[int]
) -> list[list[int]]:
    """Deals indices of coordinates within the path to one or more target sequences.

    Every index goes to at least one sequence, so the whole path is needed for each
    solution.

    Effectively determines the contents of each target sequence, derived from the
    whole path.

    Returns:
        list[list[int]] -- [[indices of coordinates within the path]]
    """

    sequences = [set() for _ in sequence_lengths]

    # shuffled index order of coordinates
    # used to deal an index to each sequence in a random order
    shuffled_order = random.sample(range(path_length), path_length)

    for coordinate_index in shuffled_order:
        # store indices of sequences that have room for more coordinates
        has_room = [
            sequence_index
            for sequence_index in range(len(sequences))
            if len(sequences[sequence_index]) < sequence_lengths[sequence_index]
        ]

        sequences[random.choice(has_room)].add(coordinate_index)

    # top up any sequences that are still shorter than their target length
    # added indices are unique to that sequence, but shared with another
    for sequence_index, sequence in enumerate(sequences):
        missing_count = sequence_lengths[sequence_index] - len(sequence)
        options = [
            coordinate_index
            for coordinate_index in range(path_length)
            if coordinate_index not in sequence
        ]

        sequence.update(random.sample(options, missing_count))

    # sorts each sequence of coordinate indices back into path order
    # sorting preserves solvability
    return [sorted(sequence) for sequence in sequences]


def sequences_are_fair(sequences: list[list[str]]) -> bool:
    """Check that a set of target sequences is fair to the player.

    A set is unfair if any two sequences are identical, or if too many
    sequences are freebies. A freebie is a shorter sequence that gets
    completed by matching a longer one. At most one freebie is allowed,
    and never in a set of two sequences.

    Returns:
        bool -- True if the sequences are fair, False otherwise
    """

    # the number of shorter sequences completed by fulfilling a longer one
    freebie_count = 0
    for i, sequence in enumerate(sequences):
        for j, other_sequence in enumerate(sequences):
            # skip an iteration if comparing a sequence to itself
            if i == j:
                continue

            # return if two sequences are identical
            if sequence == other_sequence:
                return False

            if len(other_sequence) > len(sequence) and is_sequence_complete(
                other_sequence, sequence
            ):
                freebie_count += 1
                break

    return freebie_count <= 1 and freebie_count < len(sequences) - 1


def sequence_progress(buffer_contents: list[str], sequence: list[str]) -> int:
    """Count how many codes of the target sequence have been matched, in order

    Returns:
        int -- count of codes that the player has selected
    """
    curr_index = 0
    for code in buffer_contents:
        if curr_index < len(sequence) and sequence[curr_index] == code:
            curr_index += 1

    return curr_index


def is_sequence_complete(buffer_contents: list[str], sequence: list[str]) -> bool:
    """Determines if all codes within a target sequence have been selected.

    Returns:
        bool -- True if all codes in the target sequence have been matched to the
        buffer contents, False otherwise
    """

    return sequence_progress(buffer_contents, sequence) == len(sequence)
