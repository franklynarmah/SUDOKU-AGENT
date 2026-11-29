"""Standalone helper for browsing the generated lookup table.

Not part of the architecture spec — a convenience script for development
and demo purposes. Run directly:

    python inspect_table.py                  # summary + sample entries
    python inspect_table.py --all             # print every entry
    python inspect_table.py --board 3,4,2,1,2,0,0,0,0,0,4,0,4,0,0,3
                                               # entries matching a board
    python inspect_table.py --dump table.json # dump the full table to JSON
"""

import argparse
import json

from table_generator import generate_puzzle_bank, generate_lookup_table


def format_state(state):
    board, row, col = state
    return f"board={board}, next_empty=({row},{col})"


def print_entries(table, states):
    for state in states:
        action = table[state]
        print(f"  {format_state(state)}")
        print(f"    -> {action}")


def main():
    parser = argparse.ArgumentParser(description="Inspect the Sudoku agent's lookup table.")
    parser.add_argument("--size", type=int, default=50, help="puzzle bank size (default 50)")
    parser.add_argument("--min-givens", type=int, default=6, help="min givens per puzzle (default 6)")
    parser.add_argument("--seed", type=int, default=42, help="puzzle bank seed (default 42)")
    parser.add_argument("--all", action="store_true", help="print every table entry")
    parser.add_argument("--sample", type=int, default=5, help="number of sample entries to show (default 5)")
    parser.add_argument("--board", type=str, default=None,
                         help="comma-separated 16-int board to filter entries by, e.g. 3,4,2,1,...")
    parser.add_argument("--dump", type=str, default=None, help="dump the full table to this JSON file")
    args = parser.parse_args()

    bank = generate_puzzle_bank(size=args.size, min_givens=args.min_givens, seed=args.seed)
    table = generate_lookup_table(bank)

    print(f"Puzzle bank: {len(bank)} puzzles (min_givens={args.min_givens}, seed={args.seed})")
    print(f"Lookup table: {len(table)} entries")
    print()

    if args.board is not None:
        target = tuple(int(x) for x in args.board.split(","))
        matches = [state for state in table if state[0] == target]
        print(f"Entries matching board {target}: {len(matches)}")
        print_entries(table, matches)
        print()

    if args.all:
        print("All entries:")
        print_entries(table, list(table.keys()))
    elif args.board is None:
        print(f"Sample entries (first {args.sample}):")
        print_entries(table, list(table.keys())[:args.sample])

    if args.dump:
        serializable = {str(state): list(action) for state, action in table.items()}
        with open(args.dump, "w") as f:
            json.dump(serializable, f, indent=2)
        print(f"\nFull table dumped to {args.dump}")


if __name__ == "__main__":
    main()
