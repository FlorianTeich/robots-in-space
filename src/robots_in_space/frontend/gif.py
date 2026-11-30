"""Animated GIF rendering for puzzle solutions."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from robots_in_space.models import Game, MoveSequence
from robots_in_space.rules import apply_move

_CELL_SIZE = 80
_MARGIN = 30
_HEADER_HEIGHT = 70
_BACKGROUND = "#111827"
_BOARD = "#1f2937"
_GRID = "#64748b"
_COLORS = {
    "X": "#22d3ee",
    "A": "#f472b6",
    "B": "#fb7185",
    "C": "#a78bfa",
    "D": "#fbbf24",
    "E": "#34d399",
}


def save_solution_gif(game: Game, sequence: MoveSequence, output: Path) -> None:
    """Render a puzzle and its move sequence as an animated GIF.

    Args:
        game: Initial puzzle state.
        sequence: Moves to replay from the initial state.
        output: Destination GIF path.

    """
    states = [game]
    for move in sequence.moves:
        states.append(apply_move(states[-1], move))

    frames = [
        _render_frame(
            state,
            f"{'Start' if step == 0 else f'Move {step}'}",
            step,
            len(sequence.moves),
        )
        for step, state in enumerate(states)
    ]
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=700,
        loop=0,
        optimize=False,
    )


def _render_frame(game: Game, title: str, step: int, total: int) -> Image.Image:
    """Draw one labeled board state."""
    width = _MARGIN * 2 + game.platform.columns * _CELL_SIZE
    height = _HEADER_HEIGHT + _MARGIN * 2 + game.platform.rows * _CELL_SIZE
    image = Image.new("RGB", (width, height), _BACKGROUND)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=24)
    small_font = ImageFont.load_default(size=15)
    draw.text((_MARGIN, 18), "ROBOTS IN SPACE", fill="#f8fafc", font=font)
    draw.text(
        (width - _MARGIN, 28),
        f"{step:02d} / {total:02d}",
        fill="#94a3b8",
        font=small_font,
        anchor="ra",
    )
    _draw_board(draw, game, font)
    draw.text(
        (width // 2, height - 20), title, fill="#cbd5e1", font=small_font, anchor="ms"
    )
    return image


def _draw_board(
    draw: ImageDraw.ImageDraw,
    game: Game,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
) -> None:
    """Draw the grid, checkpoint, and pieces onto a frame."""
    left, top = _MARGIN, _HEADER_HEIGHT
    right = left + game.platform.columns * _CELL_SIZE
    bottom = top + game.platform.rows * _CELL_SIZE
    draw.rectangle((left, top, right, bottom), fill=_BOARD)
    checkpoint = game.platform.checkpoint.position
    cx = left + checkpoint.column * _CELL_SIZE + _CELL_SIZE // 2
    cy = top + checkpoint.row * _CELL_SIZE + _CELL_SIZE // 2
    draw.rounded_rectangle(
        (cx - 25, cy - 25, cx + 25, cy + 25), radius=15, fill="#854d0e"
    )
    draw.text((cx, cy), "+", fill="#fef08a", font=font, anchor="mm")
    for column in range(game.platform.columns + 1):
        x = left + column * _CELL_SIZE
        draw.line((x, top, x, bottom), fill=_GRID, width=2)
    for row in range(game.platform.rows + 1):
        y = top + row * _CELL_SIZE
        draw.line((left, y, right, y), fill=_GRID, width=2)
    pieces = (
        ("X", game.capsule.position),
        *((robot.identifier, robot.position) for robot in game.robots),
    )
    for identifier, position in pieces:
        x = left + position.column * _CELL_SIZE + _CELL_SIZE // 2
        y = top + position.row * _CELL_SIZE + _CELL_SIZE // 2
        radius = 25
        draw.ellipse(
            (x - radius, y - radius, x + radius, y + radius),
            fill=_COLORS[identifier],
            outline="#f8fafc",
            width=2,
        )
        draw.text((x, y), identifier, fill="#0f172a", font=font, anchor="mm")
