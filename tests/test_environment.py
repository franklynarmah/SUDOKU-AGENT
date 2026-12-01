import sys
from pathlib import Path

# Allow the test file to import the project modules
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from environment import SudokuEnvironment


VALID_PUZZLE = [
    [0, 4, 2, 1],
    [2, 1, 3, 4],
    [1, 3, 4, 2],
    [4, 2, 1, 3]
]


def test_overwrite_fixed_cell():
    env = SudokuEnvironment([
        [3, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ])

    assert env.apply_action(("place", 0, 0, 2)) is False


def test_duplicate_in_row():
    env = SudokuEnvironment(VALID_PUZZLE)
    assert env.apply_action(("place", 0, 0, 4)) is False


def test_duplicate_in_column():
    env = SudokuEnvironment(VALID_PUZZLE)
    assert env.apply_action(("place", 0, 0, 2)) is False


def test_duplicate_in_box():
    env = SudokuEnvironment(VALID_PUZZLE)
    assert env.apply_action(("place", 0, 0, 1)) is False


def test_invalid_digit():
    env = SudokuEnvironment(VALID_PUZZLE)
    assert env.apply_action(("place", 0, 0, 5)) is False


def test_valid_placement():
    env = SudokuEnvironment(VALID_PUZZLE)
    assert env.apply_action(("place", 0, 0, 3)) is True


def test_invalid_attempt_counter():
    env = SudokuEnvironment(VALID_PUZZLE)
    env.apply_action(("place", 0, 0, 5))
    assert env.performance_report()["invalid_attempts"] == 1

def test_erase_agent_filled_cell():
    env = SudokuEnvironment(VALID_PUZZLE)

    # First place a valid number
    assert env.apply_action(("place", 0, 0, 3)) is True

    # Then erase that number
    assert env.apply_action(("erase", 0, 0)) is True


def test_cannot_erase_fixed_cell():
    env = SudokuEnvironment(VALID_PUZZLE)

    # Attempt to erase an original puzzle clue
    assert env.apply_action(("erase", 0, 1)) is False

    assert env.performance_report()["invalid_attempts"] == 1    