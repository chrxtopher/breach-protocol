import pytest

from engine.buffer import Buffer
from engine.game import DIFFICULTIES, Game, GameState


def _make_test_game() -> Game:
    """Creates a game with a known grid for testing.

    Winning path: (0, 0) -> (3, 0) -> (3, 5), which picks 1A, 2B, 3C.
    Every other cell is "00".
    """
    game = Game("easy")
    grid = [["00"] * 8 for _ in range(8)]
    grid[0][0] = "1A"
    grid[3][0] = "2B"
    grid[3][5] = "3C"
    game.matrix.grid = grid
    game.sequences = [["1A", "2B"], ["2B", "3C"]]
    return game


class TestGameInit:
    def test_initial_game_state(self) -> None:
        """A new game starts selecting from row 0 with no used cells"""
        game = Game()
        assert game.state == GameState.SELECTING
        assert game.selecting_row
        assert game.line_index == 0
        assert not game.used_cells

    def test_buffer_capacity_matches_difficulty(self) -> None:
        """Buffer holds path_length + spare_moves for each difficulty"""
        for difficulty, settings in DIFFICULTIES.items():
            game = Game(difficulty)
            expected_capacity = settings["path_length"] + settings["spare_moves"]
            assert game.buffer.capacity == expected_capacity

    def test_number_of_sequences_matches_sequence_count(self) -> None:
        """Game generates sequence_count sequences for each difficulty"""
        for difficulty, settings in DIFFICULTIES.items():
            game = Game(difficulty)
            assert len(game.sequences) == settings["sequence_count"]

    def test_invalid_difficulty_raises_error(self) -> None:
        """An unknown difficulty name raises an error"""
        with pytest.raises(ValueError):
            Game("invalid")


class TestGetAvailableCells:
    def test_all_available_cells_are_on_row_0_at_start(self) -> None:
        """At the start, every cell in row 0 is available"""
        game = Game()
        available_cells = game.get_available_cells()
        assert len(available_cells) == game.matrix.size
        for cell in available_cells:
            assert cell[0] == 0

    def test_available_cells_rotate_row_and_column(self) -> None:
        """After a row pick, the picked cell's column is available, minus that cell"""
        game = Game()
        game.select_cell(0, 3)
        available_cells = game.get_available_cells()
        assert len(available_cells) == game.matrix.size - 1
        assert (0, 3) not in available_cells
        for cell in available_cells:
            assert cell[1] == 3

    def test_available_cells_switch_back_to_row(self) -> None:
        """After a column pick, the picked cell's row is available, minus that cell"""
        game = Game()
        game.select_cell(0, 3)
        game.select_cell(5, 3)
        available_cells = game.get_available_cells()
        assert (5, 3) not in available_cells
        for cell in available_cells:
            assert cell[0] == 5


class TestSelectCell:
    def test_selected_code_is_added_to_buffer(self) -> None:
        """The picked cell's code goes into the buffer"""
        game = _make_test_game()
        game.select_cell(0, 0)
        assert game.buffer.get_contents() == ["1A"]

    def test_selected_cell_is_marked_used(self) -> None:
        """The picked cell is added to used_cells"""
        game = _make_test_game()
        game.select_cell(0, 0)
        assert (0, 0) in game.used_cells

    def test_selection_switches_between_row_and_column(self) -> None:
        """Each pick flips between row and column selection"""
        game = _make_test_game()
        game.select_cell(0, 0)
        assert not game.selecting_row
        assert game.line_index == 0  # column 0
        game.select_cell(3, 0)
        assert game.selecting_row
        assert game.line_index == 3  # row 3

    def test_cell_outside_current_line_raises_error(self) -> None:
        """Picking a cell outside the current row or column raises ValueError"""
        game = _make_test_game()
        with pytest.raises(ValueError):
            game.select_cell(4, 4)

    def test_used_cell_raises_error(self) -> None:
        """Picking a cell that was already used raises ValueError"""
        game = _make_test_game()
        game.select_cell(0, 0)
        # (0, 0) is in column 0, the current line, but it is already used
        with pytest.raises(ValueError):
            game.select_cell(0, 0)

    def test_selecting_after_game_over_raises_error(self) -> None:
        """Picking a cell after the game has ended raises ValueError"""
        game = _make_test_game()
        game.select_cell(0, 0)
        game.select_cell(3, 0)
        game.select_cell(3, 5)
        with pytest.raises(ValueError):
            game.select_cell(3, 1)


class TestUpdateState:
    def test_completing_all_sequences_wins(self) -> None:
        """Playing the winning path completes every sequence and wins"""
        game = _make_test_game()
        game.select_cell(0, 0)
        game.select_cell(3, 0)
        game.select_cell(3, 5)
        assert game.state == GameState.WIN

    def test_game_continues_until_every_sequence_is_complete(self) -> None:
        """Completing one sequence of two keeps the game going"""
        game = _make_test_game()
        game.select_cell(0, 0)
        game.select_cell(3, 0)  # ["1A", "2B"] is complete, ["2B", "3C"] is not
        assert game.state == GameState.SELECTING

    def test_full_buffer_loses(self) -> None:
        """Filling the buffer without completing every sequence loses"""
        game = _make_test_game()
        game.buffer = Buffer(2)
        game.select_cell(0, 1)  # "00"
        game.select_cell(2, 1)  # "00"
        assert game.state == GameState.LOSS

    def test_no_available_cells_loses(self) -> None:
        """Having no cells left to pick loses, even with room in the buffer"""
        game = _make_test_game()
        # use up the rest of column 0 so the next line has nothing left
        game.used_cells = {(row, 0) for row in range(1, game.matrix.size)}
        game.select_cell(0, 0)
        assert not game.buffer.is_full()
        assert game.state == GameState.LOSS

    def test_win_beats_loss_on_final_pick(self) -> None:
        """Completing every sequence with the last buffer slot is a win"""
        game = _make_test_game()
        game.buffer = Buffer(3)
        game.select_cell(0, 0)
        game.select_cell(3, 0)
        game.select_cell(3, 5)
        assert game.buffer.is_full()
        assert game.state == GameState.WIN


class TestResetGame:
    def test_reset_restores_starting_values(self) -> None:
        """Resetting a finished game puts every starting value back"""
        game = _make_test_game()
        game.select_cell(0, 0)
        game.select_cell(3, 0)
        game.select_cell(3, 5)
        game.reset_game()
        assert game.state == GameState.SELECTING
        assert game.selecting_row
        assert game.line_index == 0
        assert not game.used_cells
        assert not game.buffer.get_contents()

    def test_reset_keeps_the_same_board(self) -> None:
        """Resetting keeps the same grid and sequences"""
        game = _make_test_game()
        grid = game.matrix.get_grid()
        sequences = [list(sequence) for sequence in game.sequences]
        game.select_cell(0, 0)
        game.reset_game()
        assert game.matrix.get_grid() == grid
        assert game.sequences == sequences

    def test_reset_buffer_keeps_its_capacity(self) -> None:
        """The new empty buffer has the same capacity as before"""
        for difficulty in DIFFICULTIES:
            game = Game(difficulty)
            capacity = game.buffer.capacity
            game.select_cell(*game.get_available_cells()[0])
            game.reset_game()
            assert game.buffer.capacity == capacity

    def test_reset_after_loss_allows_selecting_again(self) -> None:
        """A lost game can be picked from again after a reset"""
        game = _make_test_game()
        game.used_cells = {(row, 0) for row in range(1, game.matrix.size)}
        game.select_cell(0, 0)  # nothing left in column 0, so this loses
        assert game.state == GameState.LOSS
        game.reset_game()
        game.select_cell(0, 1)  # would raise ValueError if the game were still over
        assert game.buffer.get_contents() == ["00"]

    def test_winning_path_wins_again_after_reset(self) -> None:
        """The same winning path wins a second time after a reset"""
        game = _make_test_game()
        for _ in range(2):
            game.select_cell(0, 0)
            game.select_cell(3, 0)
            game.select_cell(3, 5)
            assert game.state == GameState.WIN
            game.reset_game()
