#!/usr/bin/env python

from enum import StrEnum

Coord = tuple[int, int]  # (row, col)


class Tile(StrEnum):
    PAPER_ROLL = "@"
    FLOOR = "."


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


def main(lines: list[str]):
    grid = lines

    acc = 0

    for row in range(len(grid)):
        for col in range(len(grid[row])):
            if grid[row][col] != Tile.PAPER_ROLL:
                continue

            count = count_neighbors(grid, (row, col))
            acc += count < 4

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
