"""Tests for invariants enforced by the domain models."""

import pytest

from robots_in_space.models import Capsule, Checkpoint, Game, Platform, Position, Robot


@pytest.mark.parametrize("dimensions", [(0, 5), (5, 0), (-1, 5), (5, -1)])
def test_platform_dimensions_must_be_positive(dimensions: tuple[int, int]) -> None:
    with pytest.raises(ValueError, match="dimensions must be positive"):
        Platform(rows=dimensions[0], columns=dimensions[1])


def test_checkpoint_must_be_within_platform_bounds() -> None:
    with pytest.raises(ValueError, match="Checkpoint must be on the platform"):
        Platform(checkpoint=Checkpoint(Position(5, 2)))


@pytest.mark.parametrize("identifier", ["", "F", "a", "AA", "X"])
def test_robot_identifier_must_be_a_through_e(identifier: str) -> None:
    with pytest.raises(ValueError, match="identifier must be one of"):
        Robot(identifier, Position(0, 0))


def test_game_pieces_must_be_within_platform_bounds() -> None:
    with pytest.raises(ValueError, match="All pieces must be on the platform"):
        Game(capsule=Capsule(Position(5, 0)))


def test_game_pieces_cannot_overlap() -> None:
    with pytest.raises(ValueError, match="Pieces cannot occupy the same position"):
        Game(
            capsule=Capsule(Position(0, 0)),
            robots=(Robot("A", Position(0, 0)),),
        )


def test_robot_identifiers_must_be_unique_within_game() -> None:
    with pytest.raises(ValueError, match="Robot identifiers must be unique"):
        Game(
            capsule=Capsule(Position(0, 0)),
            robots=(Robot("A", Position(0, 1)), Robot("A", Position(0, 2))),
        )
