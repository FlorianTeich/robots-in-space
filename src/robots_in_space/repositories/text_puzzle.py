"""Repository for the UTF-8 text puzzle protocol."""

from pathlib import Path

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

_BOARD_SIZE = 5
_MOVE_LINE_INDEX = _BOARD_SIZE
_CHECKPOINT_INDEX = 2


class PuzzleFormatError(ValueError):
    """Raised when a puzzle file cannot be represented as a playable game."""


class TextPuzzleRepository:
    """Load and save puzzles using the version 1 text protocol."""

    @staticmethod
    def load(path: Path) -> Game:
        """Read a puzzle board from ``path``."""
        lines = path.read_text(encoding="utf-8").splitlines()
        if len(lines) not in {_BOARD_SIZE, _BOARD_SIZE + 1} or any(
            len(row) != _BOARD_SIZE for row in lines[:_BOARD_SIZE]
        ):
            raise PuzzleFormatError(
                "Puzzle must contain exactly five rows of five cells.",
            )
        if len(lines) == _BOARD_SIZE + 1 and not lines[_MOVE_LINE_INDEX].startswith(
            "Moves: "
        ):
            raise PuzzleFormatError(
                "The optional sixth line must start with 'Moves: '.",
            )
        grid = lines[:_BOARD_SIZE]
        permitted = {"·", "X", "A", "B", "C", "D", "E", "+"}
        if any(cell not in permitted for row in grid for cell in row):
            raise PuzzleFormatError("Puzzle contains an unsupported cell symbol.")
        if sum(row.count("X") for row in grid) != 1:
            raise PuzzleFormatError("Puzzle must contain exactly one capsule (X).")
        identifiers = [cell for row in grid for cell in row if cell in "ABCDE"]
        if len(identifiers) != len(set(identifiers)):
            raise PuzzleFormatError("Robot identifiers cannot be repeated.")
        if any(
            cell == "+" and (r, c) != (_CHECKPOINT_INDEX, _CHECKPOINT_INDEX)
            for r, row in enumerate(grid)
            for c, cell in enumerate(row)
        ):
            raise PuzzleFormatError("Checkpoint marker must be at the center cell.")

        capsule = next(
            Capsule(Position(row_index, column_index))
            for row_index, row in enumerate(grid)
            for column_index, cell in enumerate(row)
            if cell == "X"
        )
        robots: list[Robot] = []
        for row_index, row in enumerate(grid):
            for column_index, cell in enumerate(row):
                position = Position(row_index, column_index)
                if cell in "ABCDE":
                    robots.append(Robot(cell, position))
        return Game(capsule=capsule, robots=tuple(robots))

    @staticmethod
    def load_solution(path: Path) -> MoveSequence:
        """Read the optional saved move sequence from ``path``."""
        lines = path.read_text(encoding="utf-8").splitlines()
        if len(lines) <= _MOVE_LINE_INDEX:
            return MoveSequence()
        notation = lines[_MOVE_LINE_INDEX][len("Moves: ") :]
        if not notation:
            return MoveSequence()
        moves: list[Move] = []
        for part in notation.split(", "):
            try:
                piece_text, direction_text = part.split("-", maxsplit=1)
                piece = PieceId(piece_text)
                moves.extend(
                    Move(piece, Direction(direction)) for direction in direction_text
                )
            except (ValueError, TypeError) as error:
                raise PuzzleFormatError(f"Invalid move notation: {part!r}.") from error
        return MoveSequence(tuple(moves))

    @staticmethod
    def save_solution(source: Path, game: Game, solution: MoveSequence) -> Path:
        """Write board and solution to a sibling ``.solution.txt`` file."""
        output = source.with_name(f"{source.stem}.solution{source.suffix}")
        grid = [["·" for _ in range(_BOARD_SIZE)] for _ in range(_BOARD_SIZE)]
        grid[_CHECKPOINT_INDEX][_CHECKPOINT_INDEX] = "+"
        grid[game.capsule.position.row][game.capsule.position.column] = "X"
        for robot in game.robots:
            grid[robot.position.row][robot.position.column] = robot.identifier
        rows = ["".join(row) for row in grid]
        output.write_text(
            "\n".join((*rows, f"Moves: {solution}")) + "\n",
            encoding="utf-8",
        )
        return output
