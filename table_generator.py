"""Offline pre-computation: puzzle bank + lookup table generation.

This module is never called at agent runtime. It is run once (via main.py)
to produce the puzzle bank and the state -> action lookup table that the
TableDrivenAgent consults during simulation.
"""

import random

GRID_SIZE = 4
BOX_SIZE = 2
DIGITS = (1, 2, 3, 4)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def is_valid_placement(grid, r, c, digit):
    """Check row/column/box constraints for placing `digit` at (r, c)."""
    for col in range(GRID_SIZE):
        if grid[r][col] == digit:
            return False
    for row in range(GRID_SIZE):
        if grid[row][c] == digit:
            return False
    box_r, box_c = (r // BOX_SIZE) * BOX_SIZE, (c // BOX_SIZE) * BOX_SIZE
    for row in range(box_r, box_r + BOX_SIZE):
        for col in range(box_c, box_c + BOX_SIZE):
            if grid[row][col] == digit:
                return False
    return True


def next_empty(grid):
    """Return (row, col) of the first empty cell, scanning left-to-right,
    top-to-bottom, or None if the grid is full."""
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if grid[r][c] == 0:
                return (r, c)
    return None


def grid_to_flat(grid):
    """4x4 list -> flat 16-int tuple."""
    return tuple(grid[r][c] for r in range(GRID_SIZE) for c in range(GRID_SIZE))


def flat_to_grid(flat):
    """flat 16-int tuple -> 4x4 list."""
    return [list(flat[r * GRID_SIZE:(r + 1) * GRID_SIZE]) for r in range(GRID_SIZE)]


# ---------------------------------------------------------------------------
# Solver
# ---------------------------------------------------------------------------

def solve(grid, all_solutions=None, limit=2):
    """Backtracking solver. Returns up to `limit` solutions (deep copies of
    complete grids). Used with limit=2 to check uniqueness and limit=1 to
    find the single solution to replay for table generation."""
    if all_solutions is None:
        all_solutions = []

    if len(all_solutions) >= limit:
        return all_solutions

    pos = next_empty(grid)
    if pos is None:
        all_solutions.append([row[:] for row in grid])
        return all_solutions

    r, c = pos
    for digit in DIGITS:
        if len(all_solutions) >= limit:
            break
        if is_valid_placement(grid, r, c, digit):
            grid[r][c] = digit
            solve(grid, all_solutions, limit)
            grid[r][c] = 0

    return all_solutions


# ---------------------------------------------------------------------------
# Stage A — puzzle bank
# ---------------------------------------------------------------------------

def generate_complete_grid():
    """Fill a 4x4 grid randomly using backtracking. Returns a complete,
    valid grid."""
    grid = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]

    def fill(g):
        pos = next_empty(g)
        if pos is None:
            return True
        r, c = pos
        digits = list(DIGITS)
        random.shuffle(digits)
        for digit in digits:
            if is_valid_placement(g, r, c, digit):
                g[r][c] = digit
                if fill(g):
                    return True
                g[r][c] = 0
        return False

    fill(grid)
    return grid


def make_puzzle(complete_grid, min_givens=6):
    """Strip digits one at a time from a complete grid. Keeps a removal
    only if the resulting puzzle still has a unique solution. Stops when
    min_givens cells remain."""
    puzzle = [row[:] for row in complete_grid]
    cells = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE)]
    random.shuffle(cells)

    givens = GRID_SIZE * GRID_SIZE
    for (r, c) in cells:
        if givens <= min_givens:
            break
        removed_digit = puzzle[r][c]
        if removed_digit == 0:
            continue
        puzzle[r][c] = 0

        trial = [row[:] for row in puzzle]
        solutions = solve(trial, limit=2)
        if len(solutions) == 1:
            givens -= 1
        else:
            puzzle[r][c] = removed_digit  # revert — not unique

    return puzzle


def generate_puzzle_bank(size=50, min_givens=6, seed=42):
    """Returns a list of (puzzle, solution) pairs. `seed` makes the bank
    reproducible."""
    random.seed(seed)
    bank = []
    while len(bank) < size:
        complete = generate_complete_grid()
        puzzle = make_puzzle(complete, min_givens=min_givens)
        solutions = solve([row[:] for row in puzzle], limit=2)
        if len(solutions) == 1:
            bank.append((puzzle, solutions[0]))
    return bank


# ---------------------------------------------------------------------------
# Stage B — lookup table
# ---------------------------------------------------------------------------

def generate_lookup_table(puzzle_bank):
    """For each (puzzle, solution) pair, replay the solution one cell at a
    time (left-to-right, top-to-bottom) and record state -> action. Returns
    a dict mapping state tuples to action tuples."""
    table = {}

    for puzzle, solution in puzzle_bank:
        working = [row[:] for row in puzzle]

        while True:
            pos = next_empty(working)
            if pos is None:
                break
            r, c = pos
            digit = solution[r][c]

            state = (grid_to_flat(working), r, c)
            action = ("place", r, c, digit)
            table[state] = action

            working[r][c] = digit

    return table
