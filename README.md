# Table-Driven Sudoku Agent

DCIT313 (Introduction to Artificial Intelligence) Project 1 — design and
implementation of a table-driven agent for a simulated 4×4 Sudoku
environment.

## How it works

The agent does **no Sudoku reasoning at runtime**. All intelligence is
pre-computed offline into a lookup table:

1. Generate a bank of 4×4 puzzles, each with a unique solution and ~6 given
   cells (`table_generator.generate_puzzle_bank`).
2. Solve each puzzle and replay the solution cell-by-cell, recording every
   `state -> action` pair seen along the way (`generate_lookup_table`).
3. At runtime, the agent just perceives the current state, looks it up in
   the table, and returns the stored action — or `Stop` if the state isn't
   in the table.

State = `(board_tuple, row, col)` — the flattened 16-cell grid plus the
next empty cell. Action = `("place", row, col, digit)`.

## Project structure

| File | Purpose |
|------|---------|
| `table_generator.py` | Offline: puzzle bank + lookup table generation, backtracking solver |
| `environment.py` | `SudokuEnvironment` — percepts, action dispatch, performance report |
| `agent.py` | `TableDrivenAgent` — perceive / decide / execute via table lookup |
| `main.py` | Console simulation loop, test suite, edge-case and limitation demos |
| `ui.py` | Tkinter UI — animated step-by-step solve with a performance report |
| `inspect_table.py` | Dev helper for browsing/dumping the generated lookup table |

## Requirements

Python 3, standard library only (`random`, `tkinter`). No installs needed.

## Running it

**Console simulation** — builds the puzzle bank + table, runs a demo solve,
the full test suite across the bank, an edge case, and a limitation demo:

```
python main.py
```

**Visual demo** — opens a window with an animated 4×4 grid:

```
python ui.py
```

Click **Run** to watch the agent fill the grid step by step (grey = given
cell, blue = agent-placed digit). The performance report appears below the
grid once it finishes. Click **New Puzzle** to try another puzzle from the
bank.

**Inspecting the lookup table**:

```
python inspect_table.py                  # summary + sample entries
python inspect_table.py --all             # print every entry
python inspect_table.py --sample 20       # show more samples
python inspect_table.py --dump table.json # dump the full table to JSON
```

## Testing / evaluation

`main.py` exercises all the required test categories:

- **Normal cases** — every puzzle in the generated bank (expected: 100% solved).
- **Performance metrics** — steps, completion %, success rate, invalid attempts,
  missed lookups (see `environment.performance_report`).
- **Edge case** — a puzzle whose intermediate states aren't in the table,
  showing the agent correctly `Stop`s instead of guessing.
- **Limitation demo** — a 9×9-shaped grid the agent was never trained on,
  showing table-driven agents cannot generalize beyond their pre-computed states.
