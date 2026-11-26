"""Tests for the puzzle's movement and completion rules."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from robots_in_space.models import (
    Capsule,
    Checkpoint,
    Direction,
    Game,
    Move,
    MoveSequence,
    PieceId,
    Platform,
    Position,
    Robot,
)
from robots_in_space.rules import (
    apply_move,
    apply_sequence,
    available_moves,
    destination_for_move,
    is_legal_move,
    is_solved,
)


def game_with(
    capsule: tuple[int, int],
    *robots: tuple[str, tuple[int, int]],
    checkpoint: tuple[int, int] = (2, 2),
) -> Game:
    """Build a game from row-column pairs for concise rule tests."""
    return Game(
        capsule=Capsule(Position(*capsule)),
        robots=tuple(Robot(name, Position(*position)) for name, position in robots),
        platform=Platform(checkpoint=Checkpoint(Position(*checkpoint))),
    )


@pytest.mark.parametrize(
    ("start", "blocker", "direction", "destination"),
    [
        ((2, 0), (2, 4), Direction.RIGHT, Position(2, 3)),
        ((2, 4), (2, 0), Direction.LEFT, Position(2, 1)),
        ((0, 2), (4, 2), Direction.DOWN, Position(3, 2)),
        ((4, 2), (0, 2), Direction.UP, Position(1, 2)),
    ],
)
def test_destination_is_the_cell_before_the_blocker(
    start: tuple[int, int],
    blocker: tuple[int, int],
    direction: Direction,
    destination: Position,
) -> None:
    game = game_with(start, ("A", blocker))

    assert destination_for_move(game, Move(PieceId.CAPSULE, direction)) == destination


def test_nearest_blocker_stops_the_moving_piece() -> None:
    game = game_with((2, 0), ("A", (2, 2)), ("B", (2, 4)))

    assert destination_for_move(
        game,
        Move(PieceId.CAPSULE, Direction.RIGHT),
    ) == Position(2, 1)


def test_move_is_illegal_when_no_piece_blocks_the_path_before_the_edge() -> None:
    game = game_with((2, 0), ("A", (1, 2)))
    move = Move(PieceId.CAPSULE, Direction.RIGHT)

    assert destination_for_move(game, move) is None
    assert not is_legal_move(game, move)


def test_move_is_illegal_when_blocker_is_adjacent_and_no_travel_is_possible() -> None:
    game = game_with((2, 0), ("A", (2, 1)))

    assert not is_legal_move(game, Move(PieceId.CAPSULE, Direction.RIGHT))


def test_move_is_illegal_for_a_piece_not_in_the_game() -> None:
    game = game_with((2, 0), ("A", (2, 3)))

    assert not is_legal_move(game, Move(PieceId.ROBOT_B, Direction.RIGHT))


def test_robot_can_be_moved_and_game_state_remains_unchanged() -> None:
    game = game_with((0, 0), ("A", (2, 0)), ("B", (4, 0)))

    result = apply_move(game, Move(PieceId.ROBOT_A, Direction.DOWN))

    assert result.robots[0].position == Position(3, 0)
    assert result.capsule == game.capsule
    assert game.robots[0].position == Position(2, 0)


def test_apply_move_rejects_illegal_moves() -> None:
    game = game_with((2, 0))

    with pytest.raises(ValueError, match="not legal"):
        apply_move(game, Move(PieceId.CAPSULE, Direction.RIGHT))


def test_apply_sequence_applies_moves_in_order() -> None:
    game = game_with((2, 0), ("A", (2, 3)), ("B", (4, 3)))
    sequence = MoveSequence(
        (
            Move(PieceId.CAPSULE, Direction.RIGHT),
            Move(PieceId.ROBOT_A, Direction.DOWN),
        ),
    )

    result = apply_sequence(game, sequence)

    assert result.robots[0].position == Position(3, 3)
    assert result.capsule.position == Position(2, 2)


def test_apply_sequence_stops_at_first_illegal_move() -> None:
    game = game_with((2, 0), ("A", (2, 3)))
    sequence = MoveSequence(
        (
            Move(PieceId.CAPSULE, Direction.RIGHT),
            Move(PieceId.ROBOT_A, Direction.UP),
        ),
    )

    with pytest.raises(ValueError, match="not legal"):
        apply_sequence(game, sequence)

    assert game.capsule.position == Position(2, 0)


def test_available_moves_lists_only_legal_piece_direction_pairs() -> None:
    game = game_with((2, 0), ("A", (2, 3)))

    assert set(available_moves(game)) == {
        Move(PieceId.CAPSULE, Direction.RIGHT),
        Move(PieceId.ROBOT_A, Direction.LEFT),
    }


def test_game_is_solved_only_when_capsule_reaches_checkpoint() -> None:
    solved = game_with((2, 2))
    unsolved = game_with((2, 1))

    assert is_solved(solved)
    assert not is_solved(unsolved)


@given(
    row=st.integers(min_value=0, max_value=4),
    start=st.integers(min_value=0, max_value=3),
    gap=st.integers(min_value=1, max_value=4),
)
def test_horizontal_slide_always_stops_immediately_before_nearest_blocker(
    row: int,
    start: int,
    gap: int,
) -> None:
    blocker_column = min(start + gap, 4)
    game = game_with((row, start), ("A", (row, blocker_column)))
    move = Move(PieceId.CAPSULE, Direction.RIGHT)

    destination = destination_for_move(game, move)

    if blocker_column == start + 1:
        assert destination is None
    else:
        assert destination == Position(row, blocker_column - 1)


@given(direction=st.sampled_from(list(Direction)))
def test_any_direction_without_a_collinear_blocker_is_illegal(
    direction: Direction,
) -> None:
    game = game_with((2, 2), ("A", (0, 0)))

    assert not is_legal_move(game, Move(PieceId.CAPSULE, direction))
