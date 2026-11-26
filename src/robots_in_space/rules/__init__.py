"""Pure rules for puzzle movement and completion."""

from robots_in_space.rules.movement import (
    IllegalMoveError,
    apply_move,
    apply_sequence,
    available_moves,
    destination_for_move,
    is_legal_move,
)
from robots_in_space.rules.objectives import is_solved

__all__ = [
    "IllegalMoveError",
    "apply_move",
    "apply_sequence",
    "available_moves",
    "destination_for_move",
    "is_legal_move",
    "is_solved",
]
