"""Movable pieces in the puzzle."""

from dataclasses import dataclass

from robots_in_space.models.geometry import Position


@dataclass(frozen=True, slots=True)
class Capsule:
    """The astronaut capsule, represented by ``X``."""

    position: Position


@dataclass(frozen=True, slots=True)
class Robot:
    """A robot with a letter identifier from ``A`` through ``E``."""

    identifier: str
    position: Position

    def __post_init__(self) -> None:
        """Validate the robot identifier."""
        if self.identifier not in {"A", "B", "C", "D", "E"}:
            raise ValueError("Robot identifier must be one of A, B, C, D, or E.")
