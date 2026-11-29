"""Tkinter UI: animates the table-driven agent solving a 4x4 Sudoku puzzle.

Grey cells = given digits. Blue cells = agent-placed digits. The grid is
stepped through with a short delay via `after()` so the solve is visible,
and a performance report is shown below the grid once the agent stops.
"""

import tkinter as tk
from tkinter import font as tkfont

from table_generator import generate_puzzle_bank, generate_lookup_table, GRID_SIZE
from environment import SudokuEnvironment
from agent import TableDrivenAgent

CELL_SIZE = 80
MARGIN = 20
BOARD_PX = CELL_SIZE * GRID_SIZE
STEP_DELAY_MS = 500

COLOR_GIVEN = "#B0B0B0"      # grey
COLOR_AGENT = "#4A90D9"      # blue
COLOR_EMPTY = "#FFFFFF"      # white
COLOR_VIOLATION = "#E05050"  # red (unused in normal flow, kept for completeness)
COLOR_GRID_LINE = "#202020"


class SudokuUI:
    def __init__(self, root, puzzle, table):
        self.root = root
        self.table = table
        self.puzzle = puzzle

        self.env = SudokuEnvironment(puzzle)
        self.agent = TableDrivenAgent(table)

        self.root.title("Table-Driven Sudoku Agent")

        self.digit_font = tkfont.Font(size=28, weight="bold")
        self.status_font = tkfont.Font(size=11)
        self.report_font = tkfont.Font(size=11, family="Courier")

        self.canvas = tk.Canvas(
            root,
            width=BOARD_PX + 2 * MARGIN,
            height=BOARD_PX + 2 * MARGIN,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=10)

        self.status_label = tk.Label(root, text="Ready.", font=self.status_font, anchor="w")
        self.status_label.pack(fill="x", padx=10)

        button_frame = tk.Frame(root)
        button_frame.pack(pady=(0, 5))

        self.run_button = tk.Button(button_frame, text="Run", command=self.start)
        self.run_button.pack(side="left", padx=5)

        self.reset_button = tk.Button(button_frame, text="New Puzzle", command=self.new_puzzle)
        self.reset_button.pack(side="left", padx=5)

        self.report_text = tk.Text(
            root, height=8, width=44, font=self.report_font, state="disabled",
            bg="#F4F4F4", relief="flat",
        )
        self.report_text.pack(padx=10, pady=(0, 10))

        self._running = False
        self._draw_board()

    # -- drawing -------------------------------------------------------------

    def _cell_coords(self, r, c):
        x0 = MARGIN + c * CELL_SIZE
        y0 = MARGIN + r * CELL_SIZE
        return x0, y0, x0 + CELL_SIZE, y0 + CELL_SIZE

    def _draw_board(self):
        self.canvas.delete("all")
        percept = self.env.get_percept()
        grid = percept["grid"]
        cell_status = percept["cell_status"]

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x0, y0, x1, y1 = self._cell_coords(r, c)
                status = cell_status[r][c]
                if status == "fixed":
                    fill = COLOR_GIVEN
                elif status == "agent":
                    fill = COLOR_AGENT
                else:
                    fill = COLOR_EMPTY

                self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=COLOR_GRID_LINE)

                digit = grid[r][c]
                if digit != 0:
                    text_color = "white" if status == "agent" else "black"
                    self.canvas.create_text(
                        (x0 + x1) / 2, (y0 + y1) / 2,
                        text=str(digit), font=self.digit_font, fill=text_color,
                    )

        # Thick lines around each 2x2 box.
        for i in range(0, GRID_SIZE + 1, 2):
            self.canvas.create_line(
                MARGIN, MARGIN + i * CELL_SIZE,
                MARGIN + BOARD_PX, MARGIN + i * CELL_SIZE,
                width=3, fill=COLOR_GRID_LINE,
            )
            self.canvas.create_line(
                MARGIN + i * CELL_SIZE, MARGIN,
                MARGIN + i * CELL_SIZE, MARGIN + BOARD_PX,
                width=3, fill=COLOR_GRID_LINE,
            )

    # -- animation loop -------------------------------------------------------

    def start(self):
        if self._running:
            return
        self._running = True
        self.run_button.config(state="disabled")
        self.status_label.config(text="Running...")
        self._clear_report()
        self.root.after(STEP_DELAY_MS, self._step)

    def _step(self):
        percept = self.env.get_percept()
        self.agent.perceive(percept)
        action = self.agent.decide_action()

        if action[0] == "stop":
            self._finish()
            return

        _, r, c, digit = action
        success = self.agent.execute_action(action, self.env)
        self._draw_board()

        if success:
            self.status_label.config(text=f"Placed {digit} at row {r}, col {c}")
        else:
            self.status_label.config(text=f"Rejected move at row {r}, col {c}")

        self.root.after(STEP_DELAY_MS, self._step)

    def _finish(self):
        self._running = False
        self.run_button.config(state="normal")
        report = self.env.performance_report()
        report["missed_lookups"] = self.agent.missed_lookups

        status = "SOLVED" if report["solved"] else "NOT SOLVED"
        self.status_label.config(text=f"Done — {status}")
        self._show_report(report)

    # -- report panel ----------------------------------------------------------

    def _clear_report(self):
        self.report_text.config(state="normal")
        self.report_text.delete("1.0", "end")
        self.report_text.config(state="disabled")

    def _show_report(self, report):
        lines = [
            "Performance Report",
            "-" * 30,
            f"Solved:            {report['solved']}",
            f"Steps taken:       {report['steps']}",
            f"Completion %:      {report['completion_pct']:.1f}",
            f"Invalid attempts:  {report['invalid_attempts']}",
            f"Missed lookups:    {report['missed_lookups']}",
            f"Total empty cells: {report['total_empty']}",
        ]
        self.report_text.config(state="normal")
        self.report_text.delete("1.0", "end")
        self.report_text.insert("1.0", "\n".join(lines))
        self.report_text.config(state="disabled")

    # -- new puzzle ------------------------------------------------------------

    def new_puzzle(self):
        if self._running:
            return
        import random
        puzzle, _solution = random.choice(PUZZLE_BANK)
        self.puzzle = puzzle
        self.env = SudokuEnvironment(puzzle)
        self.agent = TableDrivenAgent(self.table)
        self.status_label.config(text="Ready.")
        self._clear_report()
        self._draw_board()


PUZZLE_BANK = []


def main():
    global PUZZLE_BANK
    print("Generating puzzle bank and lookup table...")
    PUZZLE_BANK = generate_puzzle_bank(size=50, min_givens=6, seed=42)
    table = generate_lookup_table(PUZZLE_BANK)
    print(f"Lookup table ready: {len(table)} entries.")

    root = tk.Tk()
    app = SudokuUI(root, PUZZLE_BANK[0][0], table)
    root.mainloop()


if __name__ == "__main__":
    main()
