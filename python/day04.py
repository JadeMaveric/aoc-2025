#!/usr/bin/env python

from enum import StrEnum

Coord = tuple[int, int]  # (row, col)


class Tile(StrEnum):
    PAPER_ROLL = "@"
    FLOOR = "."
    MARKED_ROLL = "x"


def print_grid(grid):
    for row in grid:
        print(row)


def get_neighbors(grid: list[str], coord: Coord) -> list[Coord]:
    r, c = coord
    max_r, max_c = (len(grid) - 1, len(grid[0]) - 1)

    neighbors = []

    for d_r in (-1, 0, 1):
        for d_c in (-1, 0, 1):
            if d_r == 0 and d_c == 0:
                continue

            if not (0 <= (r + d_r) <= max_r):
                continue

            if not (0 <= (c + d_c) <= max_c):
                continue

            neighbors.append((r + d_r, c + d_c))

    return neighbors


def count_neighbors(grid: list[str], coord: Coord) -> int:
    neighbors = get_neighbors(grid, coord)
    count = 0

    for row, col in neighbors:
        count += grid[row][col] == Tile.PAPER_ROLL

    return count


def remove_rolls(grid: list[str]) -> tuple[int, list[str]]:
    next_grid: list[str] = []

    acc = 0

    for row in range(len(grid)):
        next_line: list[str] = []

        for col in range(len(grid[row])):
            if grid[row][col] != Tile.PAPER_ROLL:
                next_line.append(grid[row][col])
                continue

            count = count_neighbors(grid, (row, col))
            if count < 4:
                acc += 1
                next_line.append(Tile.MARKED_ROLL)
            else:
                next_line.append(Tile.PAPER_ROLL)

        next_grid.append("".join(next_line))

    return acc, next_grid


def main(lines: list[str]) -> int:
    grid = lines
    # print_grid(grid)

    acc = 0

    for i in range(100):
        count, grid = remove_rolls(grid)
        acc += count

        print(f"Iteration {i}: {count=}")

        if count == 0:
            break

    return acc


TESTS = [
    # (test_name, grid, coord, expected_count)
    ("lonely", ["...", ".@.", "..."], (1, 1), 0),
    ("partial", [".@.", ".@.", "..@"], (1, 1), 2),
    ("crowded", ["@@@", "@@@", "@@@"], (1, 1), 8),
]


def run_test(test_name: str, grid: list[str], coord: Coord, expected_count: int):
    try:
        count = count_neighbors(grid, coord)
        assert count == expected_count, f"{count=}. {expected_count=}"
    except Exception as e:
        print(f"FAILED: {test_name}")
        print(f"count_neighbors({grid=}, {coord=})")
        print(e)
        exit(1)


if __name__ == "__main__":
    for test_case in TESTS:
        run_test(*test_case)

    with open("input-4.txt") as file:
        lines = [line.strip() for line in file.readlines()]
        ans = main(lines)
        print(f"Answer: {ans}")
