"""Tests for the Rich terminal puzzle frontend."""

from io import StringIO
from pathlib import Path

from click.testing import CliRunner
from rich.console import Console

from robots_in_space.cli import main
from robots_in_space.frontend.terminal import show_game, show_steps
from robots_in_space.models import (
    Capsule,
    Direction,
    Game,
    Move,
    MoveSequence,
    PieceId,
    Position,
    Robot,
)


def test_show_game_renders_board_and_checkpoint() -> None:
    output = StringIO()
    console = Console(file=output, force_terminal=False, color_system=None)
    game = Game(
        capsule=Capsule(Position(0, 0)),
        robots=(Robot("A", Position(0, 3)),),
    )

    show_game(console, game, title="Puzzle")

    rendered = output.getvalue()
    assert "Puzzle" in rendered
    assert "X" in rendered
    assert "A" in rendered
    assert "+" in rendered


def test_show_steps_renders_initial_state_and_each_intermediate_move() -> None:
    output = StringIO()
    console = Console(file=output, force_terminal=False, color_system=None)
    game = Game(
        capsule=Capsule(Position(0, 0)),
        robots=(Robot("A", Position(0, 3)), Robot("B", Position(3, 2))),
    )
    solution = MoveSequence(
        (
            Move(PieceId.CAPSULE, Direction.RIGHT),
            Move(PieceId.CAPSULE, Direction.DOWN),
        )
    )

    show_steps(console, game, solution)

    rendered = output.getvalue()
    assert "Start" in rendered
    assert "Step 1: X-R" in rendered
    assert "Step 2: X-D" in rendered
    assert rendered.count("Step") > 1


def test_visualize_command_shows_board_and_replays_saved_steps(tmp_path: Path) -> None:
    puzzle_file = tmp_path / "puzzle.txt"
    puzzle_file.write_text(
        "·····\n·····\nX··A·\n·····\n·····\nMoves: X-R\n",
        encoding="utf-8",
    )

    board_result = CliRunner().invoke(main, ["visualize", str(puzzle_file)])
    steps_result = CliRunner().invoke(main, ["visualize", str(puzzle_file), "--steps"])

    assert board_result.exit_code == 0, board_result.output
    assert "Puzzle" in board_result.output
    assert steps_result.exit_code == 0, steps_result.output
    assert "Start" in steps_result.output
    assert "Step 1: X-R" in steps_result.output


def test_visualize_command_reports_illegal_saved_moves(tmp_path: Path) -> None:
    puzzle_file = tmp_path / "puzzle.txt"
    puzzle_file.write_text(
        "X····\n·····\n·····\n·····\n·····\nMoves: X-R\n",
        encoding="utf-8",
    )

    result = CliRunner().invoke(main, ["visualize", str(puzzle_file), "--steps"])

    assert result.exit_code == 1
    assert "not legal" in result.output


def test_visualize_command_reports_invalid_puzzle_files(tmp_path: Path) -> None:
    puzzle_file = tmp_path / "invalid.txt"
    puzzle_file.write_text("not a board", encoding="utf-8")

    result = CliRunner().invoke(main, ["visualize", str(puzzle_file)])

    assert result.exit_code == 1
    assert "five rows" in result.output


def test_export_gif_command_writes_animated_solution(tmp_path: Path) -> None:
    puzzle_file = tmp_path / "puzzle.solution.txt"
    puzzle_file.write_text(
        "·····\n·····\nX··A·\n·····\n·····\nMoves: X-R\n",
        encoding="utf-8",
    )
    output_file = tmp_path / "solution.gif"

    result = CliRunner().invoke(
        main,
        ["export-gif", str(puzzle_file), "--output", str(output_file)],
    )

    assert result.exit_code == 0, result.output
    assert output_file.read_bytes().startswith(b"GIF89a")
    assert "Saved animation" in result.output


def test_export_gif_command_requires_a_saved_solution(tmp_path: Path) -> None:
    puzzle_file = tmp_path / "puzzle.txt"
    puzzle_file.write_text("X····\n·····\n·····\n·····\n·····\n", encoding="utf-8")

    result = CliRunner().invoke(main, ["export-gif", str(puzzle_file)])

    assert result.exit_code == 1
    assert "no saved moves" in result.output
