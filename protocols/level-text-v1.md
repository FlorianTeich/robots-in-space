# Level Text Format, Version 1

This protocol defines the on-disk representation for the initial levels listed
in `task/task.md` and how to translate a level to and from the puzzle model.

## File format

- Store each level as one UTF-8 plain-text file named `data/level-NN.txt`,
  where `NN` is its two-digit source number.
- A puzzle file contains five rows, each with exactly five single-character
  cells. Rows run from top to bottom; columns run from left to right.
- The permitted cell symbols are:

  | Symbol | Meaning |
  | --- | --- |
  | `·` | Empty cell |
  | `X` | The capsule (exactly once) |
  | `A` through `E` | A robot (each identifier at most once) |
| `+` | The checkpoint marker |

- A cell contains one symbol. Do not include level labels, separators,
  indentation, or other characters in a level file. A final newline is allowed.
- A solved puzzle file may add one optional sixth line in the form
  `Moves: A-R, X-UL`. Each group names one piece and its consecutive directions;
  directions are `U`, `R`, `D`, and `L`. An empty move sequence is written as
  `Moves: `.
- These files transcribe the source layouts faithfully. The source omits `+`
  when the center cell is occupied, and contains a few misplaced checkpoint
  markers and repeated piece identifiers. Preserve those source details; do
  not silently repair them in the data files.

## Reading a level

1. Read the file as UTF-8 and split it into rows, allowing one trailing newline
   and the optional sixth `Moves:` line.
2. Validate the raw shape: five rows of five permitted symbols. Return or
   retain this raw grid even when its contents fail game validation.
3. For a playable game, require exactly one `X`, no repeated `A`–`E` symbols,
   no overlapping pieces, and no checkpoint marker outside row 2, column 2.
   The task defines the checkpoint as the center cell. If that cell is occupied
   by a piece, its symbol takes precedence and no `+` is printed there.
4. Convert each piece at row `r`, column `c` to `Position(row=r, column=c)`.
   Treat `+` as a marker, never as a movable piece. Build a 5 × 5 platform
   whose checkpoint is `Position(row=2, column=2)`, then construct the game.
5. Reject an invalid grid when converting it to a playable `Game`, and report
   the level number and validation issue to the caller.
6. When present, parse `Moves:` into an ordered sequence of piece/direction
   moves. The move record does not alter the starting board.

## Writing a level

1. For a new playable level, require a 5 × 5 game with one capsule, no more
   than five uniquely identified robots, no overlaps, and the checkpoint at
   the center cell.
2. Start with a 5 × 5 grid of `·` cells. Put `+` in the center unless a piece
   occupies that cell, then place the capsule and robots at their positions.
3. Write the five rows in top-to-bottom order, with no separators between cells
   and a newline between rows. Encode the file as UTF-8.
4. To save a solution, append `Moves: ` followed by the compact move notation
   and a newline. Keep the original board rows so the solution can be replayed.

## Source mapping

The two-digit filename number preserves the level number in the examples
section of `task/task.md`. Rows and columns use the source's top-left-origin
layout and map to zero-based model coordinates. The task says the checkpoint is
central, but some source diagrams conflict with that rule. Levels 23 and 38
show an off-center `+`; levels 14, 32, and 33 repeat a robot identifier; level
39 repeats `X`. Level 11 and 21 omit `+` because a piece occupies the center.
These records remain faithful transcriptions and must be flagged before use as
playable games.
