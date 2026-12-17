import pytest

from engine.buffer import Buffer
from engine.game import Game, GameState, DIFFICULTIES

def _make_test_game() -> Game:
    """Creates a game with a known grid for testing."""
    game = Game("easy")
    grid = [["00"] * 8 for _ in range(8)]
    grid[0][0] = "1A"
    grid[3][0] = "2B"
    grid[3][5] = "3C"
    game.matrix.grid = grid
    game.sequences = [["A1", "2B"], ["2B", "3C"]]
    return game

class TestGameInit:
    def test_initial_game_state(self) -> None:
        game = Game()
        assert game.state == GameState.SELECTING
        assert game.selecting_row == True
        assert game.line_index == 0
        assert not game.used_cells

    def test_buffer_capacity_matches_difficulty(self) -> None:
        for difficulty, settings in DIFFICULTIES.items():
            game = Game(difficulty)
            expected_capacity = settings["path_length"] + settings["spare_moves"]
            assert game.buffer.capacity == expected_capacity

    def test_number_of_sequences_matches_sequence_count(self):
        for difficulty, settings in DIFFICULTIES.items():
            game = Game(difficulty)
            assert len(game.sequences) == settings["sequence_count"]

    def test_invalid_difficulty_raises_error(self) -> None:
        with pytest.raises(KeyError):
            Game("invalid")

