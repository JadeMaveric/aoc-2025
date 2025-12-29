from enum import StrEnum

from rich import traceback

traceback.install(show_locals=True)

Grid = list[list[str | int]]
Coord = tuple[int, int]  # (row, col)


class Tile(StrEnum):
    FLOOR = "."
    START = "S"
    SPLIT = "^"
    SPLIT_USED = "+"
    RAY = "|"


def print_grid(grid: Grid):
    for row in grid:
        print("".join([str(c)[-1] for c in row]))


def add_ray(grid: Grid, src: Coord, dest: Coord):
    """Mutates grid to count a ray at the given position"""
    s_row, s_col = src
    d_row, d_col = dest

    if type(grid[d_row][d_col]) is str:
        if grid[d_row][d_col] != Tile.FLOOR:
            raise ValueError(f"Expected FLOOR, got {grid[d_row][d_col]}")

        grid[d_row][d_col] = 0

    if type(grid[s_row][s_col]) is str:
        if grid[s_row][s_col] != Tile.START:
            raise ValueError(f"Expected STARt, got {grid[s_row][s_col]}")

        grid[s_row][s_col] = 1

    grid[d_row][d_col] = int(grid[d_row][d_col]) + int(grid[s_row][s_col])


def drop_ray(grid: Grid, coord: Coord):
    """Mutates grid to drop a ray at the given position"""
    row, col = coord

    if grid[row][col] in (Tile.FLOOR, Tile.SPLIT, Tile.SPLIT_USED):
        return

    if type(grid[row][col]) is int:
        pass
    elif grid[row][col] not in (Tile.RAY, Tile.START):
        raise ValueError(f"Unknown Tile: {grid[row][col]}")

    # Get the tile below
    if (row + 1) >= len(grid):
        return  # Already reached the bottom

    bottom_tile = grid[row + 1][col]

    if bottom_tile == Tile.FLOOR:
        add_ray(grid, coord, (row + 1, col))

    elif bottom_tile == Tile.SPLIT:
        if (col - 1) >= 0:
            add_ray(grid, coord, (row + 1, col - 1))
            grid[row + 1][col] = Tile.SPLIT_USED
        if (col + 1) <= len(grid[0]):
            add_ray(grid, coord, (row + 1, col + 1))
            grid[row + 1][col] = Tile.SPLIT_USED

    elif bottom_tile == Tile.RAY:
        return

    elif type(bottom_tile) is int:
        add_ray(grid, coord, (row + 1, col))

    else:
        raise ValueError(
            f"Unexpected tile found below ray/start: {bottom_tile} @ ({coord})"
        )

    # print_grid(grid)
    # input(">>>")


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

    part_1 = 0

    for row in range(n_rows):
        for col in range(n_cols):
            part_1 += grid[row][col] == Tile.SPLIT_USED

    part_2 = 0

    for cell in grid[-1]:
        if type(cell) is not int:
            continue

        part_2 += cell

    return part_1, part_2


if __name__ == "__main__":
    with open("test-7.txt") as file:
        lines = [list(line.strip()) for line in file.readlines()]
        ans = main(lines)  # type: ignore
        print(f"Answer: {ans}")
