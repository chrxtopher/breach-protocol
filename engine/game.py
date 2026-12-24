from enum import Enum

from engine.buffer import Buffer
from engine.matrix import Matrix
from engine.sequences import generate_sequences, is_sequence_complete

DIFFICULTIES = {
    "easy": {
        "path_length": 5,
        "sequence_count": 2,
        "max_length": 4,
        "min_shared": 1,
        "spare_moves": 4,
    },
    "normal": {
        "path_length": 8,
        "sequence_count": 3,
        "max_length": 4,
        "min_shared": 2,
        "spare_moves": 3,
    },
    "hard": {
        "path_length": 12,
        "sequence_count": 4,
        "max_length": 6,
        "min_shared": 4,
        "spare_moves": 2,
    },
}


class GameState(Enum):
    WIN = "WIN"
    LOSS = "LOSS"
    SELECTING = "SELECTING"


class Game:
    def __init__(self, difficulty: str = "normal") -> None:
        if difficulty not in DIFFICULTIES:
            raise ValueError(
                f"Invalid difficulty: '{difficulty}'. Must be one of {list(DIFFICULTIES)}"
            )
        settings = DIFFICULTIES[difficulty]
        self.matrix = Matrix()
        self.buffer_capacity = settings["path_length"] + settings["spare_moves"]
        self.sequences = generate_sequences(
            self.matrix,
            settings["path_length"],
            settings["sequence_count"],
            settings["max_length"],
            settings["min_shared"],
        )
        self.reset_game()

    # noinspection PyAttributeOutsideInit
    def reset_game(self) -> None:
        """Restarts the round on the same board.

        Called by __init__, so a new game starts from these same values.

        Keeps the matrix and sequences, but empties the buffer and used cells,
        returns selection to row 0, and sets the state back to SELECTING.
        """

        self.buffer = Buffer(self.buffer_capacity)
        self.used_cells = set()
        self.state = GameState.SELECTING
        self.selecting_row = True
        self.line_index = 0

    def get_available_cells(self) -> list[tuple[int, int]]:
        """Returns a list of valid cell coordinates that the player can choose from.

        Returns:
            list[tuple[int, int]]: A list of valid cell coordinates.
        """
        available_cells = []

        for i in range(self.matrix.size):
            cell = (self.line_index, i) if self.selecting_row else (i, self.line_index)

            if cell not in self.used_cells:
                available_cells.append(cell)

        return available_cells

    def select_cell(self, row: int, col: int) -> None:
        """Records the player's cell selection to the buffer and used cells.

        Inverts row/column selection and updates the game state.

        Raises:
            ValueError: If the game state is not GameState.SELECTING, the player cannot select cells.
            ValueError: If the player's selection has already been used.
        """
        if self.state != GameState.SELECTING:
            raise ValueError("Invalid state - player is not selecting")
        if (row, col) not in self.get_available_cells():
            raise ValueError(f"This cell is not available - ({row}, {col})")

        # record the player's selection
        self.buffer.add(self.matrix.get_cell(row, col))
        self.used_cells.add((row, col))

        # update line index and invert row/col selection
        self.line_index = col if self.selecting_row else row
        self.selecting_row = not self.selecting_row

        self._update_state()

    def _update_state(self) -> None:
        """Updates the game state to WIN or LOSS, or stays as SELECTING

        WIN:
            - all sequences have been completed

        LOSS:
            - player buffer is full, but not all sequences have been completed
            - there are no available cells for the player to select from
        """

        if all(
            is_sequence_complete(self.buffer.get_contents(), sequence)
            for sequence in self.sequences
        ):
            self.state = GameState.WIN
        elif self.buffer.is_full() or not self.get_available_cells():
            self.state = GameState.LOSS
