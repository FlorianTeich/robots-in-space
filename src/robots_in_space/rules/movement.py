"""Pure movement predicates and state transitions."""

from robots_in_space.models import (
    Direction,
    Game,
    Move,
    MoveSequence,
    PieceId,
    Position,
)
from robots_in_space.models.pieces import Capsule, Robot

_DIRECTION_OFFSETS: dict[Direction, tuple[int, int]] = {
    Direction.UP: (-1, 0),
    Direction.RIGHT: (0, 1),
    Direction.DOWN: (1, 0),
    Direction.LEFT: (0, -1),
}


class IllegalMoveError(ValueError):
    """Raised when a move cannot be made under the puzzle rules."""


def _positions_by_piece(game: Game) -> dict[PieceId, Position]:
    """Return the current position for each piece in a game."""
    positions = {PieceId.CAPSULE: game.capsule.position}
    positions.update(
        {PieceId(robot.identifier): robot.position for robot in game.robots},
    )
    return positions


def destination_for_move(game: Game, move: Move) -> Position | None:
    """Return the forced landing position, or ``None`` when the move is illegal.

    A piece slides in a cardinal direction until it reaches the cell directly
    before the nearest piece in that direction. The platform edge never stops
    a piece. At least one cell of travel is required.
    """
    positions = _positions_by_piece(game)
    start = positions.get(move.piece)
    if start is None:
        return None

    occupied = {
        position for piece, position in positions.items() if piece != move.piece
    }
    row_step, column_step = _DIRECTION_OFFSETS[move.direction]
    row, column = start.row, start.column
    previous = start

    while True:
        row += row_step
        column += column_step
        candidate = Position(row=row, column=column)
        if not game.platform.contains(candidate):
            return None
        if candidate in occupied:
            return previous if previous != start else None
        previous = candidate


def is_legal_move(game: Game, move: Move) -> bool:
    """Return whether a piece can make the requested move."""
    return destination_for_move(game, move) is not None


def apply_move(game: Game, move: Move) -> Game:
    """Return a new game after applying a legal move.

    Args:
        game: The current immutable game state.
        move: The piece and direction to move.

    Raises:
        IllegalMoveError: If the piece cannot be stopped by another piece
            before reaching the platform edge.

    """
    destination = destination_for_move(game, move)
    if destination is None:
        raise IllegalMoveError(f"Move {move} is not legal in the current game.")

    if move.piece is PieceId.CAPSULE:
        capsule = Capsule(destination)
        robots = game.robots
    else:
        capsule = game.capsule
        robots = tuple(
            Robot(robot.identifier, destination)
            if robot.identifier == move.piece.value
            else robot
            for robot in game.robots
        )
    return Game(capsule=capsule, robots=robots, platform=game.platform)


def apply_sequence(game: Game, sequence: MoveSequence) -> Game:
    """Apply moves in order and return the resulting game state.

    Raises:
        IllegalMoveError: If any move is illegal. The input game is never
            modified, even if an intermediate move fails.

    """
    state = game
    for move in sequence.moves:
        state = apply_move(state, move)
    return state


def available_moves(game: Game) -> tuple[Move, ...]:
    """Return all legal moves in stable piece and direction order."""
    piece_ids = (PieceId.CAPSULE, *(PieceId(robot.identifier) for robot in game.robots))
    return tuple(
        move
        for piece in piece_ids
        for direction in Direction
        if is_legal_move(game, move := Move(piece, direction))
    )
