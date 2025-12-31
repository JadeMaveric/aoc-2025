# NOTE:
# Backtracking
#   parameters:
#     a. Rotation
#     b. Vertical offset
#     c. Horizontal offset
#   ...
#   constraints:
#     a. The number of blocks of each present <= free blocks on the grid (always)
#     b. no overlap
#     c. within bounds
#     d. Number of blocks for each row & col <= free blocks on each row / col

# NOTE:
#   implementation
#     a. Represent a grid as a set<Points>
#     b. memoize so we don't reprocess

import copy
import random
from dataclasses import dataclass, field
from typing import Literal

from rich import print
from rich.color import ANSI_COLOR_NAMES

SHAPE_SIZE = 3  # 3x3 grid
COLOR_BG = "grey37"

BLACKLISTED_TILE_COLORS = ["grey", "gray"]
TILE_COLORS = [
    color
    for color in ANSI_COLOR_NAMES.keys()
    if not any(color.startswith(bc) for bc in BLACKLISTED_TILE_COLORS)
]
print(len(TILE_COLORS))

Shape = list[str]
Region = tuple[tuple[int, int], tuple[int, ...]]
Rotation = Literal[0, 90, 180, 270]
Coord = tuple[int, int, Rotation]  # (row, col, rotation)


@dataclass
class ShapeCoord:
    shape_idx: int
    row: int
    col: int
    rotation: Rotation
    color: str = field(init=False)

    def __post_init__(self):
        self.color = random.choice(TILE_COLORS)


def print_shape(shape: Shape):
    print("\n".join(shape))


def print_region(
    region: Region,
):
    row, col = region[0]
    print(f"{col}x{row}: {' '.join(str(n) for n in region[1])}")


def print_grid(
    region: Region,
    shapes: list[Shape],
    coords: list[ShapeCoord],
):
    row, col = region[0]
    grid = [[f"[{COLOR_BG}]."] * col for _ in range(row)]

    for coord in coords:
        shape = shapes[coord.shape_idx]
        row, col, rotation = coord.row, coord.col, coord.rotation
        color = coord.color

        shape = rotate_ccw(shape, rotation)

        for r in range(len(shape)):
            for c in range(len(shape[r])):
                if (cell := shape[r][c]) == "#":
                    grid[row + r][col + c] = f"[{color}]{cell}"

    for row in grid:
        for cell in row:
            print(cell, end="")
        print("")


def rotate_ccw(shape: Shape, rotation: Rotation) -> Shape:
    # for row in range(len(s)):
    #     for col in range(len(s[row])):
    #         _row = col
    #         _col = (SHAPE_SIZE - 1) - row

    # (+X, +Y)
    # og = (
    #     (s[0][0], s[0][1], s[0][2]),
    #     (s[1][0], s[1][1], s[1][2]),
    #     (s[2][0], s[2][1], s[2][2]),
    # )

    # (-Y, +X)
    # rotated = (
    #     (s[0][2], s[1][2], s[2][2]),
    #     (s[0][1], s[1][1], s[2][1]),
    #     (s[0][0], s[1][0], s[2][0]),
    # )

    s = shape
    for _ in range(rotation // 90):
        s = (
            (s[0][2], s[1][2], s[2][2]),
            (s[0][1], s[1][1], s[2][1]),
            (s[0][0], s[1][0], s[2][0]),
        )

    return ["".join(row) for row in s]


def parse(lines: list[str]):
    parse_step = "shapes"

    shapes: list[Shape] = []
    regions: list[Region] = []

    curr_shape: Shape = []

    for line in lines:
        if "x" in line:
            parse_step = "regions"

        if parse_step == "shapes":
            if ":" in line:
                continue

            elif not line:
                shapes.append(curr_shape)
                curr_shape = []
                continue

            else:
                curr_shape.append(line)

        elif parse_step == "regions":
            dimensions, shape_counts = line.split(":")
            col, row = dimensions.split("x")
            dimensions = (int(row), int(col))
            shape_counts = tuple(int(n) for n in shape_counts.split())
            regions.append((dimensions, shape_counts))

        else:
            raise ValueError(f"Unknown {parse_step=}")

    return shapes, regions


def get_next_coord(region: Region, coord: ShapeCoord):
    # Try to increment in the following order
    # 1. First increment col
    # 2. Increment row, roll over col
    # 3. Increment rotation, roll over row + col
    row, col = region[0]

    next_coord = copy.copy(coord)

    next_coord.col += 1

    if next_coord.col > (col - SHAPE_SIZE):
        next_coord.col = 0
        next_coord.row += 1

    if next_coord.row > (row - SHAPE_SIZE):
        next_coord.col = 0
        next_coord.row = 0
        next_coord.rotation += 90  # type: ignore

    if next_coord.rotation > 270:
        return None

    return next_coord


def does_block_fit(rows: int, cols: int, occupied: list[Coord]):
    """Checks if a block can fit into the grid"""
    pass


def do_all_blocks_fit(rows: int, cols: int, shapes: list[Shape]):
    #
    pass


def solve(lines: list[str]):
    shapes, regions = parse(lines)

    acc = 0

    for region in regions:
        row, col = region[0]
        shape_counts = region[1]

        eligible_shapes: list[Shape] = []
        for idx, shape in enumerate(shapes):
            count = shape_counts[idx]
            eligible_shapes.extend([shape] * count)

        if do_all_blocks_fit(row, col, eligible_shapes):
            acc += 1

        coord = ShapeCoord(4, 0, 0, 0)
        print_grid(region, shapes, [coord])
        while coord := get_next_coord(region, coord):
            input(">>>")
            print_grid(region, shapes, [coord])

        break

    return acc


def main(filename: str):
    with open(filename) as f:
        lines = [line.strip() for line in f.readlines()]
        ans = solve(lines)
        print(f"Answer: {ans}")


if __name__ == "__main__":
    main("test-12.txt")
