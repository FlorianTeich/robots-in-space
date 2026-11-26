"""Persistence adapters for puzzle data."""

from robots_in_space.repositories.text_puzzle import (
    PuzzleFormatError,
    TextPuzzleRepository,
)

__all__ = ["PuzzleFormatError", "TextPuzzleRepository"]
