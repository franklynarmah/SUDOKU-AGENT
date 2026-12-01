"""Simulation loop and test suite for the table-driven Sudoku agent."""

from table_generator import generate_puzzle_bank, generate_lookup_table, GRID_SIZE
from environment import SudokuEnvironment
from agent import TableDrivenAgent

MAX_STEPS = GRID_SIZE * GRID_SIZE  # 16 — one placement per empty cell at most


def run_simulation(puzzle, table, verbose=True):
    """Run one full agent-environment episode on `puzzle` using `table`."""
    env = SudokuEnvironment(puzzle)
    agent = TableDrivenAgent(table)

    if verbose:
        print("Initial puzzle:")
        env.display()
        print()

    for _ in range(MAX_STEPS):
        percept = env.get_percept()
        agent.perceive(percept)
        action = agent.decide_action()

        if action[0] == "stop":
            break

        success = agent.execute_action(action, env)
        if verbose:
            _, r, c, digit = action
            tag = "OK" if success else "REJECTED"
            print(f"Place({r}, {c}, {digit}) -> {tag}")

    report = env.performance_report()
    report["missed_lookups"] = agent.missed_lookups

    if verbose:
        print("\nFinal grid:")
        env.display()
        print("\nPerformance report:")
        for key, value in report.items():
            print(f"  {key}: {value}")
        print()

    return report


def run_test_suite(puzzle_bank, table):
    """Run every puzzle in the bank silently; print and return aggregate stats."""
    results = []
    for puzzle, _solution in puzzle_bank:
        report = run_simulation(puzzle, table, verbose=False)
        results.append(report)

    total = len(results)
    solved = sum(1 for r in results if r["solved"])
    avg_steps = sum(r["steps"] for r in results) / total if total else 0
    avg_completion = sum(r["completion_pct"] for r in results) / total if total else 0
    total_missed = sum(r["missed_lookups"] for r in results)
    total_invalid = sum(r["invalid_attempts"] for r in results)

    print("=== Test suite results ===")
    print(f"Total puzzles:        {total}")
    print(f"Solved:               {solved}")
    print(f"Success rate:         {(solved / total * 100) if total else 0:.1f}%")
    print(f"Average steps:        {avg_steps:.2f}")
    print(f"Average completion %: {avg_completion:.2f}")
    print(f"Total missed lookups: {total_missed}")
    print(f"Total invalid attempts: {total_invalid}")
    print()

    return results


def _unknown_puzzle():
    """A valid puzzle with a different number of givens."""
    return [
        [1, 0, 0, 4],
        [0, 4, 1, 0],
        [0, 1, 4, 0],
        [4, 0, 0, 1],
    ]


def _larger_partial_observability_demo():
    """Limitation demo: a 9x9-shaped percept (too large / wrong shape for
    the 4x4 table) to show the table-driven agent cannot generalize beyond
    its pre-computed table, regardless of grid size or observability."""
    print("=== Limitation demo: agent cannot handle a non-4x4 / unseen scenario ===")
    oversized_puzzle = [[0] * 9 for _ in range(9)]
    oversized_puzzle[0][0] = 1
    try:
        env = SudokuEnvironment(oversized_puzzle)
        agent = TableDrivenAgent(generate_lookup_table([]))  # empty table on purpose
        percept = env.get_percept()
        agent.perceive(percept)
        action = agent.decide_action()
        print(f"Agent action on unfamiliar/oversized grid: {action}")
        print("(Agent immediately stops — it has no table entries for this shape,")
        print(" demonstrating that a table-driven agent cannot generalize beyond")
        print(" the states it was pre-populated with.)")
    except Exception as exc:
        print(f"Agent/environment could not even process the scenario: {exc}")
    print()


def main():
    print("Generating puzzle bank (50 puzzles, 6 givens each)...")
    bank = generate_puzzle_bank(size=50, min_givens=6, seed=42)

    print("Generating lookup table from puzzle bank...")
    table = generate_lookup_table(bank)
    print(f"Lookup table size: {len(table)} entries\n")

    print("=== Demo run (first puzzle in bank) ===")
    run_simulation(bank[0][0], table, verbose=True)

    run_test_suite(bank, table)

    print("=== Edge case: puzzle/state not guaranteed to be in the table ===")
    run_simulation(_unknown_puzzle(), table, verbose=True)

    _larger_partial_observability_demo()
    print("=== Edge case: completed valid puzzle ===")
    completed_puzzle = [
        [3, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ]
    run_simulation(completed_puzzle, table, verbose=True)

    print("=== Edge case: one empty cell ===")
    one_empty_puzzle = [
        [0, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ]
    run_simulation(one_empty_puzzle, table, verbose=True)

    print("=== Edge case: overwrite a fixed cell ===")
    test_env = SudokuEnvironment(completed_puzzle)
    result = test_env.apply_action(("place", 0, 0, 2))
    print(f"Action accepted: {result}")
    print(f"Invalid attempts: {test_env.performance_report()['invalid_attempts']}")
    print()

    print("=== Edge case: duplicate number in a row ===")
    test_env = SudokuEnvironment([
        [0, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ])
    result = test_env.apply_action(("place", 0, 0, 4))
    print(f"Action accepted: {result}")
    print(f"Invalid attempts: {test_env.performance_report()['invalid_attempts']}")
    print()

    print("=== Edge case: duplicate number in a column ===")
    test_env = SudokuEnvironment([
        [0, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ])
    result = test_env.apply_action(("place", 0, 0, 2))
    print(f"Action accepted: {result}")
    print(f"Invalid attempts: {test_env.performance_report()['invalid_attempts']}")
    print()

    print("=== Edge case: duplicate number in a 2x2 box ===")
    test_env = SudokuEnvironment([
        [0, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ])
    result = test_env.apply_action(("place", 0, 0, 1))
    print(f"Action accepted: {result}")
    print(f"Invalid attempts: {test_env.performance_report()['invalid_attempts']}")
    print()

    print("=== Edge case: invalid digit (5) ===")
    test_env = SudokuEnvironment([
        [0, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ])
    result = test_env.apply_action(("place", 0, 0, 5))
    print(f"Action accepted: {result}")
    print(f"Invalid attempts: {test_env.performance_report()['invalid_attempts']}")


if __name__ == "__main__":
    main()
