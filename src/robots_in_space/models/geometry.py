"""Board geometry and target models."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Position:
    """A zero-based row and column on a platform."""

    row: int
    column: int


@dataclass(frozen=True, slots=True)
class Checkpoint:
    """The destination that the capsule must reach."""

    position: Position


@dataclass(frozen=True, slots=True)
class Platform:
    """A rectangular platform and its checkpoint.

    Args:
        rows: Number of rows on the platform.
        columns: Number of columns on the platform.
        checkpoint: Destination position, defaulting to the center cell.

    Raises:
        ValueError: If a dimension is not positive or the checkpoint is outside
            the platform.

    """

    rows: int = 5
    columns: int = 5
    checkpoint: Checkpoint = Checkpoint(Position(row=2, column=2))

    def __post_init__(self) -> None:
        """Validate dimensions and checkpoint placement."""
        if self.rows <= 0 or self.columns <= 0:
            raise ValueError("Platform dimensions must be positive.")
        if not self.contains(self.checkpoint.position):
            raise ValueError("Checkpoint must be on the platform.")

    def contains(self, position: Position) -> bool:
        """Return whether a position lies within the platform bounds."""
        return 0 <= position.row < self.rows and 0 <= position.column < self.columns
