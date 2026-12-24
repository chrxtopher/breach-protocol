import pygame

from engine.game import Game, GameState
from engine.sequences import sequence_progress
from interface import settings


class HexTrace:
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
        pygame.display.set_caption("HexTrace")

        self.running = False
        self.menu_open = False

        # pause menu buttons, stacked in the middle of the window
        center_x = settings.WINDOW_WIDTH // 2
        center_y = settings.WINDOW_HEIGHT // 2
        offset = (settings.BUTTON_HEIGHT + settings.BUTTON_GAP) // 2

        self.reset_button = pygame.Rect(
            0, 0, settings.BUTTON_WIDTH, settings.BUTTON_HEIGHT
        )
        self.reset_button.center = (center_x, center_y - offset)

        self.exit_button = pygame.Rect(
            0, 0, settings.BUTTON_WIDTH, settings.BUTTON_HEIGHT
        )
        self.exit_button.center = (center_x, center_y + offset)

        # box behind the buttons, with a small X in its top-right corner
        self.menu_panel = pygame.Rect(
            0,
            0,
            settings.BUTTON_WIDTH + 2 * settings.MENU_PADDING,
            2 * settings.BUTTON_HEIGHT
            + settings.BUTTON_GAP
            + 2 * settings.MENU_PADDING,
        )
        self.menu_panel.center = (center_x, center_y)

        self.close_button = pygame.Rect(
            0, 0, settings.CLOSE_BUTTON_SIZE, settings.CLOSE_BUTTON_SIZE
        )
        self.close_button.topright = (
            self.menu_panel.right - settings.CLOSE_BUTTON_INSET,
            self.menu_panel.top + settings.CLOSE_BUTTON_INSET,
        )

    def run(self) -> None:
        """Begins the game loop."""

        self.running = True
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.menu_open = not self.menu_open
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.menu_open:
                        self._handle_menu_click(event.pos)
                        continue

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
            if self.menu_open:
                self._draw_menu()
            pygame.display.flip()
            self.clock.tick(settings.FPS)

        pygame.quit()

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
                    and not self.menu_open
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

    def _draw_menu(self) -> None:
        """Draws a dark overlay with the pause menu buttons on top."""

        overlay = pygame.Surface(
            (settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT), pygame.SRCALPHA
        )
        overlay.fill(settings.OVERLAY_COLOR)
        self.screen.blit(overlay, (0, 0))

        pygame.draw.rect(self.screen, settings.BACKGROUND, self.menu_panel)
        pygame.draw.rect(self.screen, settings.AVAILABLE_LINE, self.menu_panel, 2)

        self._draw_button(self.reset_button, "Reset Board")
        self._draw_button(self.exit_button, "Exit Game")
        self._draw_close_button()

    def _draw_close_button(self) -> None:
        """Draws the small X that closes the menu, brighter while hovered."""

        hovered = self.close_button.collidepoint(pygame.mouse.get_pos())
        color = settings.AVAILABLE_CODE if hovered else settings.NORMAL_CODE

        # two diagonal lines from corner to corner make the X
        rect = self.close_button
        pygame.draw.line(self.screen, color, rect.topleft, rect.bottomright, 3)
        pygame.draw.line(self.screen, color, rect.bottomleft, rect.topright, 3)

    def _draw_button(self, rect: pygame.Rect, label: str) -> None:
        """Draws one menu button, highlighted while the mouse is over it."""

        hovered = rect.collidepoint(pygame.mouse.get_pos())
        fill = settings.BUTTON_HOVER_FILL if hovered else settings.BUTTON_FILL
        pygame.draw.rect(self.screen, fill, rect)
        pygame.draw.rect(self.screen, settings.AVAILABLE_LINE, rect, 2)
        self._blit_centered(label, rect, settings.AVAILABLE_CODE, self.font)

    def _handle_menu_click(self, position: tuple[int, int]) -> None:
        """Runs the action of the menu button under a click, if there is one."""

        if self.close_button.collidepoint(position):
            self.menu_open = False
        elif self.reset_button.collidepoint(position):
            self.game.reset_game()
            self.menu_open = False
        elif self.exit_button.collidepoint(position):
            self.running = False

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
