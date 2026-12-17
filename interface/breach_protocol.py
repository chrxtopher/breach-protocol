import sys

import pygame

from engine.game import Game, GameState
from engine.sequences import sequence_progress
from interface import settings


class BreachProtocol:
    def __init__(self, difficulty: str = "normal") -> None:
        pygame.init()
        self.difficulty = difficulty
        self.clock = pygame.time.Clock()
        self.screen = pygame.display.set_mode(
            (settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT)
        )
        self.game = Game(difficulty)
        self.font = pygame.font.SysFont(settings.FONT_NAME, settings.FONT_SIZE)
        self.small_font = pygame.font.SysFont(
            settings.FONT_NAME, settings.SMALL_FONT_SIZE
        )
        pygame.display.set_caption("Breach Protocol")

    def run(self) -> None:
        """Begins the game loop."""

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    cell = self._cell_position(event.pos)
                    if (
                        cell is not None
                        and self.game.state == GameState.SELECTING
                        and cell in self.game.get_available_cells()
                    ):
                        self.game.select_cell(*cell)

            self.screen.fill(settings.BACKGROUND)
            self._draw_grid()
            self._draw_buffer()
            self._draw_sequences()
            pygame.display.flip()
            self.clock.tick(settings.FPS)

    def _draw_grid(self) -> None:
        """Draws the 8x8 grid, highlighting cells the player can pick."""

        available = self.game.get_available_cells()
        hovered = self._cell_position(pygame.mouse.get_pos())

        for row in range(self.game.matrix.size):
            for col in range(self.game.matrix.size):
                cell = (row, col)

                # decide colors for grid line and code text based
                # on availability and game state
                if self.game.state == GameState.WIN:
                    line_color = code_color = settings.WIN_GREEN
                elif self.game.state == GameState.LOSS:
                    line_color = code_color = settings.LOSS_RED
                elif cell in available:
                    line_color, code_color = (
                        settings.AVAILABLE_LINE,
                        settings.AVAILABLE_CODE,
                    )
                elif cell in self.game.used_cells:
                    line_color, code_color = settings.USED_LINE, settings.USED_CODE
                else:
                    line_color, code_color = (
                        settings.NORMAL_LINE,
                        settings.NORMAL_CODE,
                    )

                # determine the starting pixel for each cell's rect
                x = settings.LEFT_MARGIN + col * settings.CELL_SIZE
                y = settings.TOP_MARGIN + row * settings.CELL_SIZE

                rect = pygame.Rect(x, y, settings.CELL_SIZE, settings.CELL_SIZE)

                # fill background of a cell positioned under the mouse, if it is available
                if (
                    cell == hovered
                    and cell in available
                    and self.game.state == GameState.SELECTING
                ):
                    pygame.draw.rect(self.screen, settings.HOVER_FILL, rect)

                pygame.draw.rect(self.screen, line_color, rect, 2)

                code = self.game.matrix.get_cell(row, col)
                self._blit_centered(code, rect, code_color, self.font)

    def _draw_buffer(self) -> None:
        """Draws the buffer: one slot per capacity, filled with picked codes."""

        label = self.font.render("BUFFER", True, settings.LABEL_COLOR)
        self.screen.blit(
            label, (settings.PANEL_LEFT_MARGIN, settings.BUFFER_TOP_MARGIN)
        )

        contents = self.game.buffer.get_contents()
        slot_y = settings.BUFFER_TOP_MARGIN + settings.LABEL_GAP

        for i in range(self.game.buffer.capacity):
            slot_x = settings.PANEL_LEFT_MARGIN + i * (
                settings.SLOT_SIZE + settings.SLOT_GAP
            )
            rect = pygame.Rect(
                slot_x,
                slot_y,
                settings.SLOT_SIZE,
                settings.SLOT_SIZE,
            )
            pygame.draw.rect(self.screen, settings.NORMAL_LINE, rect, 1)

            if i < len(contents):
                self._blit_centered(
                    contents[i], rect, settings.AVAILABLE_CODE, self.small_font
                )
            else:
                self._blit_centered("—", rect, settings.AVAILABLE_CODE, self.small_font)

    def _draw_sequences(self) -> None:
        """Draws each target sequence, coloring codes that match the buffer (in order)."""

        label = self.font.render("SEQUENCES", True, settings.LABEL_COLOR)
        self.screen.blit(
            label, (settings.PANEL_LEFT_MARGIN, settings.SEQUENCES_TOP_MARGIN)
        )

        contents = self.game.buffer.get_contents()

        for i, sequence in enumerate(self.game.sequences):
            progress = sequence_progress(contents, sequence)
            slot_y = (
                settings.SEQUENCES_TOP_MARGIN
                + settings.LABEL_GAP
                + i * settings.SEQUENCE_ROW_HEIGHT
            )

            for j, code in enumerate(sequence):
                if j < progress:
                    color = settings.MATCHED_CODE
                elif j == progress:
                    color = settings.AVAILABLE_CODE
                else:
                    color = settings.NORMAL_CODE

                slot_x = settings.PANEL_LEFT_MARGIN + j * settings.SEQUENCE_COL_WIDTH
                rect = pygame.Rect(
                    slot_x,
                    slot_y,
                    settings.SEQUENCE_COL_WIDTH,
                    settings.SEQUENCE_ROW_HEIGHT,
                )

                self._blit_centered(code, rect, color, self.small_font)

    def _cell_position(self, position: tuple[int, int]) -> tuple[int, int] | None:
        """Returns the (row, col) position of a cell under a pixel, or
        None if the pixel is outside the matrix grid.

        Pixel location expected to come from mouse location.
        """

        x, y = position
        col = (x - settings.LEFT_MARGIN) // settings.CELL_SIZE
        row = (y - settings.TOP_MARGIN) // settings.CELL_SIZE
        grid_size = self.game.matrix.size

        if 0 <= row < grid_size and 0 <= col < grid_size:
            return (row, col)

        return None

    def _blit_centered(self, text: str, rect: pygame.Rect, color, font) -> None:
        """Draws text centered inside a rect."""

        text_image = font.render(text, True, color)
        bounds = text_image.get_bounding_rect()
        position = (
            rect.centerx - bounds.centerx,
            rect.centery - bounds.centery,
        )
        self.screen.blit(text_image, position)
