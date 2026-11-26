"""Search algorithms for solving robots-in-space puzzles."""

from collections import deque

from robots_in_space.models import Game, Move, MoveSequence
from robots_in_space.rules import apply_move, available_moves, is_solved


class PuzzleSolver:
    """Find a shortest legal move sequence that puts the capsule on the checkpoint.

    The solver uses breadth-first search, so the first solution it finds has the
    fewest individual moves. It does not modify the supplied game.
    """

    def solve(self, game: Game) -> MoveSequence | None:
        """Solve a game, returning ``None`` if no solution exists.

        Args:
            game: The starting puzzle configuration.

        Returns:
            A shortest sequence of legal moves, or ``None`` if the reachable
            state space contains no solved game. An already solved game returns
            an empty sequence.

        """
        if is_solved(game):
            return MoveSequence()

        queue = deque([game])
        parents: dict[Game, tuple[Game, Move] | None] = {game: None}

        while queue:
            current = queue.popleft()
            for move in available_moves(current):
                next_game = apply_move(current, move)
                if next_game in parents:
                    continue

                parents[next_game] = (current, move)
                if is_solved(next_game):
                    return self._reconstruct(next_game, parents)
                queue.append(next_game)

        return None

    @staticmethod
    def _reconstruct(
        solved_game: Game,
        parents: dict[Game, tuple[Game, Move] | None],
    ) -> MoveSequence:
        """Build the ordered move sequence from predecessor links."""
        reversed_moves: list[Move] = []
        current = solved_game
        while (parent := parents[current]) is not None:
            current, move = parent
            reversed_moves.append(move)
        return MoveSequence(tuple(reversed(reversed_moves)))
