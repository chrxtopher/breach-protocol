# HexTrace

A grid-hacking puzzle game written in Python, inspired by the Breach Protocol minigame from Cyberpunk 2077. It runs in its own window using [pygame-ce](https://pyga.me/).

> **Status:** alpha (`0.1.0a2`). The game is playable from start to finish, but there is no new-round button or difficulty picker yet.

## How to play

You are shown an 8x8 grid of two-character hex codes (like `1C`, `55`, `BD`). On the right are your **buffer** (the codes you have picked so far) and the **target sequences** you need to complete.

1. Your first pick must come from the **top row**.
2. After that, picks alternate between **column** and **row**: your second pick comes from the column of your first pick, your third from the row of your second pick, and so on.
3. Cells you can pick right now are highlighted. Each cell can only be used once.
4. A target sequence is completed when its codes appear in your buffer **in order**. Other codes in between are fine.
5. You **win** when every target sequence is complete. You **lose** if your buffer fills up first, or if you run out of cells to pick.

Matched codes in each sequence turn green, and the next code you need is highlighted. When the game ends, the grid turns green for a win or red for a loss.

### Controls

| Input | Action |
| --- | --- |
| Left click | Pick a highlighted cell |
| `Esc` | Open or close the pause menu |

The pause menu has two buttons:

- **Reset Board** starts the current puzzle over: same grid and same target sequences, with an empty buffer and your next pick back on the top row.
- **Exit Game** closes the game.

To close the menu without choosing anything, press `Esc` again or click the small **X** in its top-right corner. While the menu is open, clicks don't reach the grid. You can also quit at any time by closing the window.

Every puzzle is guaranteed to be solvable: the game traces a legal path through the grid first, then builds the target sequences out of that path.

## Setup

You need **Python 3.12 or newer** (the project is developed and tested on Python 3.14). The commands below are for Windows PowerShell, run from the project folder.

**1. Create a virtual environment**

```powershell
python -m venv venv
```

A virtual environment ("venv") is a private folder of Python packages just for this project, so they don't clash with anything else on your computer. This creates it in a folder called `venv`.

**2. Activate it**

```powershell
venv\Scripts\Activate.ps1
```

This tells your terminal to use the project's Python and packages. You'll see `(venv)` at the start of your prompt when it's active. (PyCharm does this for you automatically in its terminal.) On macOS or Linux, use `source venv/bin/activate` instead.

**3. Install the dependencies**

```powershell
pip install -r requirements.txt
```

`pip` is Python's package installer, and `-r requirements.txt` tells it to install every package listed in that file at the exact versions listed. This includes:

- **pygame-ce**, the community edition of pygame, which draws the game window. (Classic `pygame` doesn't install cleanly on newer Python versions on Windows, which is why this project uses pygame-ce.)
- **pytest**, for running the tests.
- **Ruff**, for checking and formatting the code.

## Running the game

```powershell
python main.py
```

Run this from the project folder (the one containing `main.py`) with the venv active.

## Running the tests

```powershell
pytest
```

pytest finds every `test_*.py` file in the `tests/` folder, runs each test, and reports which passed or failed. The settings in `pyproject.toml` tell it where the tests live and let the tests import from `engine/`.

## Linting and formatting with Ruff

```powershell
ruff check .
```

This looks for problems in the code, like unused imports or likely bugs. The `.` means "the current folder and everything in it".

```powershell
ruff format .
```

This rewrites your files in a consistent style (spacing, line length, quotes). Use `ruff format --check .` to see what *would* change without touching any files.

## Continuous integration

Every push and pull request to `main` runs a GitHub Actions workflow (`.github/workflows/ci.yml`) on Python 3.14 that:

1. installs the dependencies,
2. runs `ruff check .`,
3. runs `ruff format --check .`,
4. runs `pytest`.

If any step fails, the check shows as failed on the pull request. Running those same three commands locally before you push is a good way to avoid surprises.

## How it's organized

The code is split into two parts. `engine/` holds all of the game's rules: the grid, the target sequences, the buffer, and the win and loss conditions. It never imports pygame, so it can be tested on its own. `interface/` draws the game window and turns mouse clicks into moves, reading from the engine but never changing its rules. `tests/` has unit tests for each engine module, and `main.py` is the entry point that starts the game.

Keeping the rules separate from the display makes the logic easy to test, and means a different interface could be swapped in later without rewriting the game.

## Difficulty

`engine/game.py` defines three difficulty levels (`easy`, `normal`, `hard`) that control how long the hidden solution path is, how many target sequences there are, how long they can be, and how many spare buffer slots you get. The game starts on `normal` by default. A difficulty selection screen is planned, but until then you can change the difficulty by editing one line of code.

**To play on a different difficulty:**

1. Open `main.py` in your editor.
2. Find this line inside `main()`:

   ```python
   ht = HexTrace()
   ```

3. Put the difficulty you want, in quotes, between the parentheses:

   ```python
   ht = HexTrace("hard")
   ```

   The options are `"easy"`, `"normal"`, and `"hard"`, written in lowercase.
4. Save the file and start the game as usual with `python main.py`.

To go back to the default, change the line back to `HexTrace()`. If you misspell the difficulty, the game won't open and you'll see a `ValueError` in the terminal naming the difficulty you typed and listing the three valid options.

## Coming soon

This project is still a work in progress. Here's what's planned next:

- A "new round" button (new grid and new sequences)
- Difficulty selection
- Timer
- Sound and visual polish

## AI Assistance

I built this project with help from [Claude](https://claude.com/) (Opus 5.5 and 5.6). The amount of help differs between the layers of the project:

- **`engine/` (game logic):** I worked through all of this logic myself, with Claude's help along the way (code reviews & debugging).
- **`interface/` (UI):** mostly generated by Claude, under my direction. I review every diff before pushing it.
- **`tests/` (unit tests):** Claude suggested what to test, and ensures my tests are thorough.
- **Documentation:** clarity assisted by Claude, including this README.

## Credits

HexTrace is an unofficial fan project inspired by the hacking minigame in Cyberpunk 2077. It is not affiliated with or endorsed by CD Projekt.
