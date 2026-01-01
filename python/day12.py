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
from enum import IntFlag
from typing import Literal

from rich import print, traceback
from rich.color import ANSI_COLOR_NAMES

traceback.install(show_locals=True)


class DebugMode(IntFlag):
    ALL_STEP = 1
    VALID_STEP = 2
    FINAL_STEP = 4


DEBUG_MODE = DebugMode(0)

SHAPE_SIZE = 3  # 3x3 grid
COLOR_BG = "grey37"
COLOR_OVERLAP = "red1"
COLOR_WARN = "yellow3"

BLACKLISTED_TILE_COLORS = ["grey", "gray"]
TILE_COLORS = [
    color
    for color in ANSI_COLOR_NAMES.keys()
    if not any(color.startswith(bc) for bc in BLACKLISTED_TILE_COLORS)
]

Region = tuple[tuple[int, int], list[int]]  # (width, height, requirement)
Rotation = Literal[0, 90, 180, 270]
ROTATIONS: tuple[Rotation, ...] = (0, 90, 180, 270)
Coord = tuple[int, int, Rotation]  # (row, col, rotation)


@dataclass
class Shape:
    blocks: list[str]
    rotations: list[tuple[str, ...]] = field(init=False)

    def __post_init__(self):
        self.rotations = []

        for r in ROTATIONS:
            rotated = rotate_ccw(self, r)
            if rotated not in self.rotations:
                self.rotations.append(rotated)


@dataclass
class ShapeCoord:
    shape: Shape  # pointer
    row: int
    col: int
    rotation_idx: int
    color: str = field(init=False)

    def __post_init__(self):
        self.color = random.choice(TILE_COLORS)

    def copy(self):
        return copy.copy(self)


# State for backtracking
# tuple<(is_valid, ShapeCoord)>
State = tuple[tuple[bool, ShapeCoord], ...]


def print_shape(shape: Shape):
    # print("\n".join(shape.blocks))
    # Print all rotations together
    for row in zip(*shape.rotations):
        print("\t".join(row))


def print_region(region: Region):
    row, col = region[0]
    print(f"{col}x{row}: {' '.join(str(n) for n in region[1])}")


def print_grid(region: Region, shapes: list[Shape], coords: list[ShapeCoord]):
    row, col = region[0]
    grid = [[f"[{COLOR_BG}]."] * col for _ in range(row)]

    for coord in coords:
        shape = coord.shape
        row, col, rotation_idx = coord.row, coord.col, coord.rotation_idx
        color = coord.color

        blocks = shape.rotations[rotation_idx]

        for r in range(len(blocks)):
            for c in range(len(blocks[r])):
                shape_cell = blocks[r][c]
                if shape_cell == "#":
                    grid_cell = grid[row + r][col + c]
                    if grid_cell.endswith("#"):
                        grid[row + r][col + c] = f"[{COLOR_OVERLAP}]#"
                    else:
                        grid[row + r][col + c] = f"[{color}]#"

    for row in grid:
        for cell in row:
            print(cell, end="")
        print("")


def rotate_ccw(shape: Shape, rotation: Rotation) -> tuple[str, ...]:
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

    s = shape.blocks
    for _ in range(rotation // 90):
        s = (
            (s[0][2], s[1][2], s[2][2]),
            (s[0][1], s[1][1], s[2][1]),
            (s[0][0], s[1][0], s[2][0]),
        )

    return tuple("".join(row) for row in s)


def parse(lines: list[str]):
    parse_step = "shapes"

    shapes: list[Shape] = []
    regions: list[Region] = []

    curr_blocks: list[str] = []

    for line in lines:
        if "x" in line:
            parse_step = "regions"

        if parse_step == "shapes":
            if ":" in line:
                continue

            elif not line:
                shapes.append(Shape(blocks=curr_blocks))
                curr_blocks = []
                continue

            else:
                curr_blocks.append(line)

        elif parse_step == "regions":
            dimensions, shape_counts = line.split(":")
            col, row = dimensions.split("x")
            dimensions = (int(row), int(col))
            shape_counts = [int(n) for n in shape_counts.split()]
            regions.append((dimensions, shape_counts))

        else:
            raise ValueError(f"Unknown {parse_step=}")

    return shapes, regions


def get_max_coord(a: ShapeCoord, b: ShapeCoord) -> ShapeCoord:
    if a.rotation_idx > b.rotation_idx:
        return a

    if a.row > b.row:
        return a

    if a.col > b.col:
        return a

    return b


def get_next_coord(region: Region, coord: ShapeCoord, skip_row=False):
    # Try to increment in the following order
    # 1. First increment col
    # 2. Increment row, roll over col
    # 3. Increment rotation, roll over row + col
    row, col = region[0]

    next_coord = copy.copy(coord)

    next_coord.col += 1

    # Every shape in the input uses all 3 blocks
    # in both directions. So they're always 3x3, never 2x3 etc
    if skip_row or next_coord.col > (col - SHAPE_SIZE):
        next_coord.col = 0
        next_coord.row += 1

    if next_coord.row > (row - SHAPE_SIZE):
        next_coord.col = 0
        next_coord.row = 0
        next_coord.rotation_idx += 1

    if next_coord.rotation_idx >= len(coord.shape.rotations):
        return None

    return next_coord


def does_block_fit(
    region: Region,
    shapes: list[Shape],
    coords: State,
    block: ShapeCoord,
    occupied: set[tuple[int, int]],
) -> bool:
    """Checks if a block can fit into the grid"""

    shape = block.shape
    tiles = shape.rotations[block.rotation_idx]

    for r, row in enumerate(tiles):
        for c, cell in enumerate(row):
            if cell == "#":
                pos = (block.row + r, block.col + c)
                if pos in occupied:
                    return False

    return True


def does_row_fit(
    region: Region,
    shapes: list[Shape],
    coords: State,
    block: ShapeCoord,
    row_occupancy: list[int],
) -> bool:
    shape = block.shape
    tiles = shape.rotations[block.rotation_idx]

    for r, row in enumerate(tiles):
        pos_row = block.row + r
        shape_occupancy = 0
        for _, cell in enumerate(row):
            if cell == "#":
                shape_occupancy += 1
        if shape_occupancy > row_occupancy[pos_row]:
            return False

    return True


def do_all_blocks_fit(region: Region, shapes: list[Shape], init_state: State) -> bool:
    global DEBUG_MODE
    # TODO: Optimise using seen: Set<(shape_idx, row, col, rotation)>
    # This is necessary since shapes can be repeated
    stack: list[State] = []
    stack.append(init_state)

    (height, width) = region[0]

    ops = 0

    while stack:
        state = stack.pop()

        # Find the first misplaced block
        # print("")
        for idx, (is_valid, coord) in enumerate(state):
            if not is_valid:
                # print(f"Checking shape: {idx=} {coord=}")
                break
        else:
            # No misplaced blocks, this means that all fit
            print(f"[{COLOR_WARN}]WARN: No misplaced blocks found")
            print(f"Total Operations: {ops}")

            if DEBUG_MODE & DebugMode.FINAL_STEP:
                coords = list(state)
                print_grid(region, shapes, [c[1] for c in coords if c[0]])
                if mode := input(">>>"):
                    DEBUG_MODE = DEBUG_MODE ^ int(mode)

            return True

        # If the previous block is the same shape as the current one
        # then there's no point checking positions before the prev block
        prev_coord = state[idx - 1][1] if idx > 0 else None
        if prev_coord and prev_coord.shape == coord.shape:
            max_coord = get_max_coord(coord, prev_coord)
            if max_coord != coord:
                coord.row = max_coord.row
                coord.col = max_coord.col
                coord.rotation_idx = max_coord.rotation_idx

        next_coord = get_next_coord(region, coord)

        occupied: set[tuple[int, int]] = set()
        row_occupancy: list[int] = [width] * region[0][1]
        if True:
            for is_valid, coord in state:
                if not is_valid:
                    continue

                shape = coord.shape
                tiles = shape.rotations[coord.rotation_idx]

                for r, row in enumerate(tiles):
                    for c, cell in enumerate(row):
                        if cell == "#":
                            pos = (coord.row + r, coord.col + c)
                            occupied.add(pos)
                            row_occupancy[pos[0]] -= 1

        while next_coord:
            ops += 1

            if not does_row_fit(region, shapes, state, next_coord, row_occupancy):
                next_coord = get_next_coord(region, next_coord, skip_row=True)
            elif not does_block_fit(region, shapes, state, next_coord, occupied):
                next_coord = get_next_coord(region, next_coord)
            else:
                break

            if not next_coord:
                break

            if (DEBUG_MODE & DebugMode.ALL_STEP) and next_coord:
                coords = list(state)
                coords[idx] = (True, next_coord)
                print_grid(region, shapes, [c[1] for c in coords if c[0]])
                if mode := input(">>>"):
                    DEBUG_MODE = DEBUG_MODE ^ int(mode)

        if next_coord:
            # print(f"Found valid position! {next_coord}")
            next_state = list(state)
            next_state[idx] = (True, next_coord)
            stack.append(tuple(next_state))
        elif idx == 0:
            # Nothing more to backtrack
            # print("Uh oh, no more pieces to play with.")
            return False
        else:
            # print("Couldn't find position, undoing previous.")
            next_state = list(state)
            parent_block = next_state[idx - 1][1]
            next_state[idx - 1] = (False, parent_block)
            for i in range(idx, len(state)):
                _, coord = next_state[i]
                coord.col = -1
                coord.row = 0
                coord.rotation_idx = 0
                next_state[i] = False, coord
            stack.append(tuple(next_state))

        if (DEBUG_MODE & DebugMode.VALID_STEP) and next_coord:
            coords = list(state)
            coords[idx] = (True, next_coord)
            # print(f"{len(stack)=}")
            print_grid(region, shapes, [c[1] for c in coords if c[0]])
            if mode := input(">>>"):
                DEBUG_MODE = DEBUG_MODE ^ int(mode)

    return False


def solve(lines: list[str]):
    shapes, regions = parse(lines)

    acc = 0

    regions = [regions[1]]

    for region in regions:
        shape_counts = region[1]
        shape_coords: list[ShapeCoord] = []

        for shape_idx, shape_count in enumerate(shape_counts):
            for _ in range(shape_count):
                coord = ShapeCoord(shapes[shape_idx], 0, -1, 0)
                shape_coords.append(coord)

        if do_all_blocks_fit(region, shapes, tuple((False, c) for c in shape_coords)):
            acc += 1

    return acc


def main(filename: str):
    with open(filename) as f:
        lines = [line.strip() for line in f.readlines()]
        ans = solve(lines)
        print(f"Answer: {ans}")


if __name__ == "__main__":
    main("test-12.txt")
