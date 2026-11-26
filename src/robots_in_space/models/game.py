"""Puzzle state model."""

from dataclasses import dataclass, field

from robots_in_space.models.geometry import Platform
from robots_in_space.models.pieces import Capsule, Robot


@dataclass(frozen=True, slots=True)
class Game:
    """A puzzle setup containing a capsule and zero or more robots.

    Args:
        capsule: The capsule and its starting position.
        robots: Robots present in the puzzle.
        platform: Board dimensions and destination checkpoint.

    Raises:
        ValueError: If pieces are outside the platform, overlap, or have
            duplicate robot identifiers.

    """

    capsule: Capsule
    robots: tuple[Robot, ...] = ()
    platform: Platform = field(default_factory=Platform)

    def __post_init__(self) -> None:
        """Validate piece positions and identifiers."""
        pieces = (self.capsule, *self.robots)
        positions = [piece.position for piece in pieces]
        if any(not self.platform.contains(position) for position in positions):
            raise ValueError("All pieces must be on the platform.")
        if len(positions) != len(set(positions)):
            raise ValueError("Pieces cannot occupy the same position.")

        robot_ids = [robot.identifier for robot in self.robots]
        if len(robot_ids) != len(set(robot_ids)):
            raise ValueError("Robot identifiers must be unique.")
