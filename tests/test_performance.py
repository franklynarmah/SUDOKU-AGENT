import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from table_generator import (
    generate_puzzle_bank,
    generate_lookup_table
)
from main import run_simulation


def run_performance_experiment():
    sizes = [10, 50, 100]

    print("\n=== PERFORMANCE EXPERIMENT ===")

    for size in sizes:
        print(f"\nTesting with {size} puzzles...")

        puzzle_bank = generate_puzzle_bank(
            size=size,
            min_givens=6,
            seed=42
        )

        table = generate_lookup_table(puzzle_bank)

        results = [
            run_simulation(puzzle, table, verbose=False)
            for puzzle, _solution in puzzle_bank
        ]

        total = len(results)
        solved = sum(r["solved"] for r in results)
        avg_steps = sum(r["steps"] for r in results) / total
        avg_completion = sum(
            r["completion_pct"] for r in results
        ) / total

        missed = sum(r["missed_lookups"] for r in results)
        invalid = sum(r["invalid_attempts"] for r in results)

        print(f"Puzzle bank size: {size}")
        print(f"Lookup table entries: {len(table)}")
        print(f"Puzzles solved: {solved}/{total}")
        print(f"Success rate: {solved / total * 100:.1f}%")
        print(f"Average steps: {avg_steps:.2f}")
        print(f"Average completion: {avg_completion:.2f}%")
        print(f"Missed lookups: {missed}")
        print(f"Invalid attempts: {invalid}")


if __name__ == "__main__":
    run_performance_experiment()