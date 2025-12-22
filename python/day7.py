from enum import StrEnum

from rich import traceback

traceback.install(show_locals=True)

Grid = list[list[str]]
Coord = tuple[int, int]  # (row, col)


class Tile(StrEnum):
    FLOOR = "."
    START = "S"
    SPLIT = "^"
    SPLIT_USED = "+"
    RAY = "|"


def print_grid(grid: Grid):
    for row in grid:
        print("".join(row))


def drop_ray(grid: Grid, coord: Coord):
    """Mutates grid to drop a ray at the given position"""
    row, col = coord

    if grid[row][col] in (Tile.FLOOR, Tile.SPLIT, Tile.SPLIT_USED):
        return

    if grid[row][col] not in (Tile.RAY, Tile.START):
        raise ValueError(f"Unknown Tile: {grid[row][col]}")

    # Get the tile below
    if (row + 1) >= len(grid):
        return  # Already reached the bottom

    bottom_tile = grid[row + 1][col]

    if bottom_tile == Tile.FLOOR:
        grid[row + 1][col] = Tile.RAY

    elif bottom_tile == Tile.SPLIT:
        if (col - 1) >= 0:
            grid[row + 1][col - 1] = Tile.RAY
            grid[row + 1][col] = Tile.SPLIT_USED
        if (col + 1) <= len(grid[0]):
            grid[row + 1][col + 1] = Tile.RAY
            grid[row + 1][col] = Tile.SPLIT_USED

    elif bottom_tile in (Tile.RAY, Tile.SPLIT_USED):
        return
    else:
        raise ValueError(
            f"Unexpected tile found below ray/start: {bottom_tile} @ ({coord})"
        )

    # print_grid(grid)
    # input(">>>")
    return grid


def step(grid: Grid) -> Grid:
    """Returns: (Grid, count_changes)"""

    n_rows = len(grid)
    n_cols = len(grid[0])

    for row in range(n_rows):
        for col in range(n_cols):
            drop_ray(grid, (row, col))

    return grid


def main(grid: Grid):
    grid = step(grid)
    n_rows = len(grid)
    n_cols = len(grid[0])

    acc = 0

    for row in range(n_rows):
        for col in range(n_cols):
            acc += grid[row][col] == Tile.SPLIT_USED

    return acc


if __name__ == "__main__":
    with open("input-7.txt") as file:
        lines = [list(line.strip()) for line in file.readlines()]
        ans = main(lines)
        print(f"Answer: {ans}")
