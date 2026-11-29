"""TableDrivenAgent: a pure lookup-table agent for the Sudoku environment.

The agent does no Sudoku reasoning at runtime. All intelligence was baked
into the lookup table offline by table_generator.py; here the agent only
perceives, looks up, and acts.
"""

from table_generator import grid_to_flat, next_empty


class TableDrivenAgent:
    def __init__(self, lookup_table):
        self._table = lookup_table
        self._state = None
        self._missed_lookups = 0

    def perceive(self, percept):
        grid = percept["grid"]
        pos = next_empty(grid)
        if pos is None:
            self._state = None
        else:
            row, col = pos
            self._state = (grid_to_flat(grid), row, col)

    def decide_action(self):
        if self._state is None:
            return ("stop",)
        if self._state in self._table:
            return self._table[self._state]
        self._missed_lookups += 1
        return ("stop",)

    def execute_action(self, action, env):
        return env.apply_action(action)

    @property
    def missed_lookups(self):
        return self._missed_lookups

    @property
    def state(self):
        return self._state
