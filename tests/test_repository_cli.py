"""Tests for puzzle file persistence and the solve command."""

from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from robots_in_space.ai import PuzzleSolver
from robots_in_space.cli import main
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
from robots_in_space.repositories import PuzzleFormatError, TextPuzzleRepository


def test_repository_round_trips_a_solution_in_the_puzzle_file(tmp_path: Path) -> None:
    source = tmp_path / "puzzle.txt"
    source.write_text("·····\n·····\nX··A·\n·····\n·····\n", encoding="utf-8")
    repository = TextPuzzleRepository()

    game = repository.load(source)
    solution = MoveSequence((Move(PieceId.CAPSULE, Direction.RIGHT),))
    output = repository.save_solution(source, game, solution)

    assert output == tmp_path / "puzzle.solution.txt"
    assert repository.load(output) == game
    assert repository.load_solution(output) == solution


def test_solve_command_writes_solution_file(tmp_path: Path) -> None:
    source = tmp_path / "puzzle.txt"
    source.write_text("·····\n·····\nX··A·\n·····\n·····\n", encoding="utf-8")

    result = CliRunner().invoke(main, ["solve", str(source)])

    assert result.exit_code == 0, result.output
    assert (tmp_path / "puzzle.solution.txt").exists()
    assert "Solution" in result.output


@pytest.mark.parametrize(
    ("contents", "message"),
    [
        ("short\n", "five rows"),
        ("·····\n" * 4 + "····\n", "five rows"),
        ("·····\n" * 4 + "··X··\nExtra\n", "sixth line"),
        ("·····\n·····\n··X?·\n·····\n·····\n", "unsupported"),
        ("·····\n·····\n··A··\n·····\n·····\n", "exactly one capsule"),
        ("·····\n·····\nX·A··\n··A··\n·····\n", "cannot be repeated"),
        ("+····\n·····\n··X··\n·····\n·····\n", "center cell"),
    ],
)
def test_repository_rejects_invalid_puzzle_files(
    tmp_path: Path, contents: str, message: str
) -> None:
    puzzle_file = tmp_path / "invalid.txt"
    puzzle_file.write_text(contents, encoding="utf-8")

    with pytest.raises(PuzzleFormatError, match=message):
        TextPuzzleRepository.load(puzzle_file)


def test_repository_loads_solution_moves_and_empty_optional_moves(
    tmp_path: Path,
) -> None:
    puzzle_file = tmp_path / "moves.txt"
    board = "·····\n·····\nX···A\n·····\n·····\n"
    puzzle_file.write_text(board, encoding="utf-8")

    assert TextPuzzleRepository.load_solution(puzzle_file) == MoveSequence()

    puzzle_file.write_text(board + "Moves: \n", encoding="utf-8")
    assert TextPuzzleRepository.load_solution(puzzle_file) == MoveSequence()

    puzzle_file.write_text(board + "Moves: X-R, A-UL\n", encoding="utf-8")
    assert str(TextPuzzleRepository.load_solution(puzzle_file)) == "X-R, A-UL"


@pytest.mark.parametrize("notation", ["X", "Z-R", "X-Q"])
def test_repository_rejects_invalid_saved_moves(tmp_path: Path, notation: str) -> None:
    puzzle_file = tmp_path / "moves.txt"
    puzzle_file.write_text("·····\n" * 5 + f"Moves: {notation}\n", encoding="utf-8")

    with pytest.raises(PuzzleFormatError, match="Invalid move notation"):
        TextPuzzleRepository.load_solution(puzzle_file)


def test_solver_returns_none_when_no_legal_moves_can_reach_checkpoint() -> None:
    game = Game(capsule=Capsule(Position(0, 0)))

    assert PuzzleSolver().solve(game) is None


def test_solver_returns_an_empty_sequence_for_an_already_solved_game() -> None:
    game = Game(capsule=Capsule(Position(2, 2)))

    assert PuzzleSolver().solve(game) == MoveSequence()


def test_solver_skips_states_already_seen() -> None:
    game = Game(
        capsule=Capsule(Position(0, 0)),
        robots=(Robot("A", Position(0, 2)),),
    )
    repeated_move = Move(PieceId.CAPSULE, Direction.RIGHT)

    def moves_for(state: Game) -> tuple[Move, ...]:
        return (repeated_move, repeated_move) if state == game else ()

    with patch("robots_in_space.ai.solver.available_moves", side_effect=moves_for):
        assert PuzzleSolver().solve(game) is None


def test_solver_reconstructs_a_multi_move_solution() -> None:
    game = Game(
        capsule=Capsule(Position(0, 0)),
        robots=(
            Robot("A", Position(0, 3)),
            Robot("B", Position(3, 2)),
        ),
    )

    solution = PuzzleSolver().solve(game)

    assert solution is not None
    assert len(solution.moves) > 1
    assert str(solution) == "X-RD"


def test_move_sequence_formats_consecutive_and_different_pieces() -> None:
    sequence = MoveSequence(
        (
            Move(PieceId.ROBOT_A, Direction.UP),
            Move(PieceId.ROBOT_A, Direction.LEFT),
            Move(PieceId.CAPSULE, Direction.DOWN),
        )
    )

    assert str(sequence) == "A-UL, X-D"


def test_empty_move_sequence_formats_as_empty_text() -> None:
    assert not str(MoveSequence())


def test_solve_command_reports_invalid_puzzle_and_no_solution(tmp_path: Path) -> None:
    invalid = tmp_path / "invalid.txt"
    invalid.write_text("bad", encoding="utf-8")
    runner = CliRunner()

    invalid_result = runner.invoke(main, ["solve", str(invalid)])
    assert invalid_result.exit_code == 1
    assert "five rows" in invalid_result.output

    unsolvable = tmp_path / "unsolvable.txt"
    unsolvable.write_text("X····\n" + "·····\n" * 4, encoding="utf-8")
    result = runner.invoke(main, ["solve", str(unsolvable)])
    assert result.exit_code == 0
    assert "No solution exists" in result.output
    assert not (tmp_path / "unsolvable.solution.txt").exists()


def test_solve_command_reports_solution_write_errors(tmp_path: Path) -> None:
    source = tmp_path / "puzzle.txt"
    source.write_text("·····\n·····\nX··A·\n·····\n·····\n", encoding="utf-8")

    with patch.object(
        TextPuzzleRepository,
        "save_solution",
        side_effect=OSError("disk full"),
    ):
        result = CliRunner().invoke(main, ["solve", str(source)])

    assert result.exit_code == 1
    assert "Could not write solution: disk full" in result.output
