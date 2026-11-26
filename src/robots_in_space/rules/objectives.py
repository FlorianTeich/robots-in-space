"""Puzzle completion predicates."""

from robots_in_space.models import Game


def is_solved(game: Game) -> bool:
    """Return whether the capsule has reached the platform checkpoint."""
    return game.capsule.position == game.platform.checkpoint.position
