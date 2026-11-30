"""Command line interface for robots-in-space."""

from pathlib import Path

import click
from rich.console import Console

from robots_in_space.ai import PuzzleSolver
from robots_in_space.frontend import save_solution_gif, show_game, show_steps
from robots_in_space.repositories import PuzzleFormatError, TextPuzzleRepository
from robots_in_space.rules import IllegalMoveError


@click.group()
def main() -> None:
    """Solve and inspect robots-in-space puzzles."""


@main.command()
@click.argument(
    "puzzle_file", type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
def solve(puzzle_file: Path) -> None:
    """Solve PUZZLE_FILE and write the moves to a new file.

    Raises:
        click.ClickException: If the puzzle is invalid or its solution cannot
            be written.

    """
    repository = TextPuzzleRepository()
    try:
        game = repository.load(puzzle_file)
    except (OSError, PuzzleFormatError) as error:
        raise click.ClickException(str(error)) from error

    solution = PuzzleSolver().solve(game)
    if solution is None:
        click.echo("No solution exists.")
        return

    try:
        output = repository.save_solution(puzzle_file, game, solution)
    except OSError as error:
        message = f"Could not write solution: {error}"
        raise click.ClickException(message) from error
    click.echo(f"Solution ({len(solution.moves)} moves): {solution}")
    click.echo(f"Saved to {output}")


@main.command()
@click.argument(
    "puzzle_file", type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
@click.option(
    "--steps/--board-only",
    default=False,
    help="Replay the saved Moves line and show every intermediate board.",
)
def visualize(puzzle_file: Path, *, steps: bool) -> None:
    """Visualize PUZZLE_FILE in the terminal."""
    repository = TextPuzzleRepository()
    try:
        game = repository.load(puzzle_file)
        sequence = repository.load_solution(puzzle_file) if steps else None
    except (OSError, PuzzleFormatError) as error:
        raise click.ClickException(str(error)) from error

    console = Console()
    try:
        if sequence is None:
            show_game(console, game)
        else:
            show_steps(console, game, sequence)
    except IllegalMoveError as error:
        raise click.ClickException(str(error)) from error


@main.command("export-gif")
@click.argument(
    "puzzle_file", type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
@click.option(
    "--output",
    "output_file",
    type=click.Path(dir_okay=False, path_type=Path),
    help="GIF destination (defaults to PUZZLE_FILE with a .gif extension).",
)
def export_gif(puzzle_file: Path, *, output_file: Path | None) -> None:
    """Export PUZZLE_FILE and its saved Moves line as an animated GIF."""
    repository = TextPuzzleRepository()
    try:
        game = repository.load(puzzle_file)
        sequence = repository.load_solution(puzzle_file)
    except (OSError, PuzzleFormatError) as error:
        raise click.ClickException(str(error)) from error
    if not sequence.moves:
        raise click.ClickException(
            "Puzzle has no saved moves; add a Moves: line or run solve first."
        )

    destination = output_file or puzzle_file.with_suffix(".gif")
    try:
        save_solution_gif(game, sequence, destination)
    except (IllegalMoveError, OSError) as error:
        raise click.ClickException(str(error)) from error
    click.echo(f"Saved animation to {destination}")
