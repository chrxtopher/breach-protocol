import random

GRID_SIZE = 8
CODE_POOL_SIZE = 7


def generate_code_pool(size: int = CODE_POOL_SIZE) -> list[str]:
    """Generates list of random hex codes (00-FF) for Matrix grid.

    CODE_POOL_SIZE by default

    Returns:
        list[str] -- [2-digit hex codes]
    """

    if size > 256:
        raise ValueError("Size exceeds hex code ceiling (256)")
    codes = set()
    while len(codes) < size:
        n = random.randint(0, 255)
        codes.add(f"{n:02X}")

    return list(codes)


class Matrix:
    """A square grid of 2-digit hex codes drawn from a code pool"""

    def __init__(self, size: int = GRID_SIZE) -> None:
        self.size = size
        self.code_pool = generate_code_pool(CODE_POOL_SIZE)
        self.grid = [
            [random.choice(self.code_pool) for _ in range(size)] for _ in range(size)
        ]

    def get_grid(self) -> list[list[str]]:
        return [list(row) for row in self.grid]

    def get_row(self, row: int) -> list[str]:
        return list(self.grid[row])

    def get_col(self, col: int) -> list[str]:
        return [row[col] for row in self.grid]

    def get_cell(self, row: int, col: int) -> str:
        return self.grid[row][col]
