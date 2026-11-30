# Robots in Space

![Animated solution to level 01](docs/level-01-solution.gif)

Solve a puzzle text file with the breadth-first search solver:

```console
robots-in-space solve data/level-01.txt
```

When a solution exists, the command prints its move sequence and writes a new
file beside the input, named `level-01.solution.txt`. The new file contains the
original five-row board and an optional `Moves:` line. Existing board-only
files remain valid. See [the text protocol](protocols/level-text-v1.md) for the
file format.

Visualize a puzzle board in the terminal with:

```console
robots-in-space visualize data/level-01.txt
```

To replay a saved solution and display the starting board plus every move:

```console
robots-in-space visualize data/level-01.solution.txt --steps
```

Export the saved solution as an animated GIF:

```console
robots-in-space export-gif data/level-01.solution.txt
```

This writes `data/level-01.solution.gif` by default. Choose another destination
with `--output`:

```console
robots-in-space export-gif data/level-01.solution.txt --output solution.gif
```
