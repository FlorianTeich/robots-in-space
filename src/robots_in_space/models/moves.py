"""Moves and ordered move sequences."""

from dataclasses import dataclass
from enum import StrEnum


class PieceId(StrEnum):
    """Identifiers for the capsule and robots."""

    CAPSULE = "X"
    ROBOT_A = "A"
    ROBOT_B = "B"
    ROBOT_C = "C"
    ROBOT_D = "D"
    ROBOT_E = "E"


class Direction(StrEnum):
    """A cardinal direction of travel."""

    UP = "U"
    RIGHT = "R"
    DOWN = "D"
    LEFT = "L"


@dataclass(frozen=True, slots=True)
class Move:
    """A single piece moving in one cardinal direction."""

    piece: PieceId
    direction: Direction

    def __str__(self) -> str:
        """Return the compact move notation, such as ``A-R``."""
        return f"{self.piece.value}-{self.direction.value}"


@dataclass(frozen=True, slots=True)
class MoveSequence:
    """An ordered sequence of moves that can be replayed."""

    moves: tuple[Move, ...] = ()

    def __str__(self) -> str:
        """Return adjacent moves grouped as compact puzzle notation.

        Consecutive moves by the same piece are grouped, while moves by
        different pieces remain in their original order.
        """
        if not self.moves:
            return ""

        parts: list[str] = []
        current_piece = self.moves[0].piece
        directions: list[str] = []
        for move in self.moves:
            if move.piece != current_piece:
                parts.append(f"{current_piece.value}-{''.join(directions)}")
                current_piece = move.piece
                directions = []
            directions.append(move.direction.value)

        parts.append(f"{current_piece.value}-{''.join(directions)}")
        return ", ".join(parts)
