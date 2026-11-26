"""Rich terminal rendering for puzzle boards and move sequences."""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from robots_in_space.models import Game, MoveSequence, PieceId, Position
from robots_in_space.rules import apply_move


def show_game(console: Console, game: Game, *, title: str = "Puzzle") -> None:
    """Render one puzzle state as a labeled 5 x 5 board."""
    console.print(Panel(_board(game), title=title, expand=False))


def show_steps(console: Console, game: Game, sequence: MoveSequence) -> None:
    """Render the starting board and every state after a move."""
    show_game(console, game, title="Start")
    state = game
    for step_number, move in enumerate(sequence.moves, start=1):
        state = apply_move(state, move)
        show_game(console, state, title=f"Step {step_number}: {move}")


def _board(game: Game) -> Table:
    """Build a styled grid for a game state."""
    cells = [
        ["·" for _ in range(game.platform.columns)] for _ in range(game.platform.rows)
    ]
    checkpoint = game.platform.checkpoint.position
    cells[checkpoint.row][checkpoint.column] = "+"
    cells[game.capsule.position.row][game.capsule.position.column] = "X"
    for robot in game.robots:
        cells[robot.position.row][robot.position.column] = robot.identifier

    table = Table.grid(padding=(0, 1), collapse_padding=True)
    for _ in range(game.platform.columns):
        table.add_column(justify="center", width=3)
    for row_index, row in enumerate(cells):
        table.add_row(
            *(
                _styled_cell(cell, row_index, column_index, checkpoint)
                for column_index, cell in enumerate(row)
            )
        )
    return table


def _styled_cell(cell: str, row: int, column: int, checkpoint: Position) -> str:
    """Style a cell, emphasizing the checkpoint and movable pieces."""
    if cell == PieceId.CAPSULE.value:
        return "[bold cyan]X[/]"
    if cell in {piece.value for piece in PieceId if piece is not PieceId.CAPSULE}:
        return f"[bold magenta]{cell}[/]"
    if (row, column) == (checkpoint.row, checkpoint.column):
        return "[bold yellow]+[/]"
    return cell
