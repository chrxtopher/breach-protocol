from engine.matrix import Matrix
from engine.buffer import Buffer
from engine.sequences import generate_sequences

DIFFICULTIES = {
    "easy": {
        "path_length": 5,
        "sequence_count": 2,
        "max_length": 4,
        "min_shared": 1,
        "spare_moves": 3,
    },
    "normal": {
        "path_length": 8,
        "sequence_count": 3,
        "max_length": 4,
        "min_shared": 2,
        "spare_moves": 2,
    },
    "hard": {
        "path_length": 12,
        "sequence_count": 4,
        "max_length": 6,
        "min_shared": 4,
        "spare_moves": 2,
    },
}


class Game:
    def __init__(self, difficulty: str = "normal") -> None:
        settings = DIFFICULTIES[difficulty]
        self.matrix = Matrix()
        self.buffer = Buffer(settings["path_length"] + settings["spare_moves"])
        self.state = "SELECTING"
        self.used_cells = set()
        self.selecting_row = True
        self.line_index = 0
        self.sequences = generate_sequences(
            self.matrix,
            settings["path_length"],
            settings["sequence_count"],
            settings["max_length"],
            settings["min_shared"],
        )
