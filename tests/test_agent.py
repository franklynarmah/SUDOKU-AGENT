import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent import TableDrivenAgent


def test_agent_stops_when_grid_is_complete():
    agent = TableDrivenAgent({})

    completed_grid = [
        [3, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ]

    agent.perceive({"grid": completed_grid})

    assert agent.decide_action() == ("stop",)


def test_agent_stops_when_lookup_entry_is_missing():
    agent = TableDrivenAgent({})

    puzzle = [
        [0, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ]

    agent.perceive({"grid": puzzle})

    assert agent.decide_action() == ("stop",)
    assert agent._missed_lookups == 1


def test_agent_uses_matching_lookup_entry():
    grid = [
        [0, 4, 2, 1],
        [2, 1, 3, 4],
        [1, 3, 4, 2],
        [4, 2, 1, 3]
    ]

    from table_generator import grid_to_flat

    key = (grid_to_flat(grid), 0, 0)
    expected_action = ("place", 0, 0, 3)

    agent = TableDrivenAgent({key: expected_action})
    agent.perceive({"grid": grid})

    assert agent.decide_action() == expected_action