"""SudokuEnvironment: the simulated 4x4 Sudoku environment.

Fully observable, deterministic, static, discrete, single-agent. Tracks the
working grid plus which cells were given vs. placed by the agent, and
reports performance metrics at the end of an episode.
"""

from table_generator import GRID_SIZE, BOX_SIZE, DIGITS, is_valid_placement


class SudokuEnvironment:
    def __init__(self, puzzle):
        self._given = [row[:] for row in puzzle]          # read-only record of givens
        self._grid = [row[:] for row in puzzle]            # working copy
        self._steps = 0
        self._invalid_attempts = 0
        self._total_empty = sum(
            1 for r in range(GRID_SIZE) for c in range(GRID_SIZE) if puzzle[r][c] == 0
        )

    # -- percept -----------------------------------------------------------

    def get_percept(self):
        grid = [row[:] for row in self._grid]
        cell_status = self._cell_status()
        rule_status = self._rule_status()
        return {
            "grid": grid,
            "cell_status": cell_status,
            "rule_status": rule_status,
        }

    def _cell_status(self):
        status = [["" for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self._given[r][c] != 0:
                    status[r][c] = "fixed"
                elif self._grid[r][c] != 0:
                    status[r][c] = "agent"
                else:
                    status[r][c] = "empty"
        return status

    def _rule_status(self):
        grid = self._grid
        duplicates = []
        missing = {}

        for r in range(GRID_SIZE):
            values = [grid[r][c] for c in range(GRID_SIZE) if grid[r][c] != 0]
            if len(values) != len(set(values)):
                duplicates.append(f"row {r}")
            missing[f"row_{r}"] = [d for d in DIGITS if d not in values]

        for c in range(GRID_SIZE):
            values = [grid[r][c] for r in range(GRID_SIZE) if grid[r][c] != 0]
            if len(values) != len(set(values)):
                duplicates.append(f"col {c}")
            missing[f"col_{c}"] = [d for d in DIGITS if d not in values]

        for box_r in range(0, GRID_SIZE, BOX_SIZE):
            for box_c in range(0, GRID_SIZE, BOX_SIZE):
                values = [
                    grid[r][c]
                    for r in range(box_r, box_r + BOX_SIZE)
                    for c in range(box_c, box_c + BOX_SIZE)
                    if grid[r][c] != 0
                ]
                if len(values) != len(set(values)):
                    duplicates.append(f"box {box_r}_{box_c}")
                missing[f"box_{box_r}_{box_c}"] = [d for d in DIGITS if d not in values]

        return {"duplicates": duplicates, "missing": missing}

    # -- actions -------------------------------------------------------------

    def apply_action(self, action):
        kind = action[0]

        if kind == "place":
            _, r, c, digit = action
            if self._given[r][c] != 0 or self._grid[r][c] != 0:
                self._invalid_attempts += 1
                return False
            if not is_valid_placement(self._grid, r, c, digit):
                self._invalid_attempts += 1
                return False
            self._grid[r][c] = digit
            self._steps += 1
            return True

        if kind == "erase":
            _, r, c = action
            if self._given[r][c] != 0:
                self._invalid_attempts += 1
                return False
            self._grid[r][c] = 0
            self._steps += 1
            return True

        if kind == "stop":
            return True

        self._invalid_attempts += 1
        return False

    # -- status / reporting -------------------------------------------------

    def is_solved(self):
        grid = self._grid
        for r in range(GRID_SIZE):
            if set(grid[r]) != set(DIGITS):
                return False
        for c in range(GRID_SIZE):
            col = [grid[r][c] for r in range(GRID_SIZE)]
            if 0 in col or set(col) != set(DIGITS):
                return False
        for box_r in range(0, GRID_SIZE, BOX_SIZE):
            for box_c in range(0, GRID_SIZE, BOX_SIZE):
                box = [
                    grid[r][c]
                    for r in range(box_r, box_r + BOX_SIZE)
                    for c in range(box_c, box_c + BOX_SIZE)
                ]
                if 0 in box or set(box) != set(DIGITS):
                    return False
        return True

    def performance_report(self):
        filled = sum(
            1 for r in range(GRID_SIZE) for c in range(GRID_SIZE)
            if self._grid[r][c] != 0 and self._given[r][c] == 0
        )
        completion_pct = (
            (filled / self._total_empty) * 100 if self._total_empty else 100.0
        )
        return {
            "solved": self.is_solved(),
            "steps": self._steps,
            "completion_pct": completion_pct,
            "invalid_attempts": self._invalid_attempts,
            "total_empty": self._total_empty,
        }

    def display(self):
        for r in range(GRID_SIZE):
            row_str = " ".join(str(v) if v != 0 else "." for v in self._grid[r])
            print(row_str)

    # -- convenience for UI --------------------------------------------------

    @property
    def grid(self):
        return [row[:] for row in self._grid]

    @property
    def given(self):
        return [row[:] for row in self._given]
