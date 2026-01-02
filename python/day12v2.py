# Instead of checking all positions for a shape
# and choosing a valid one, we can instead find all valid shapes
# for a given position.

# This has the advantage that since we have duplicate shapes
# We don't need to scan through all duplicates - only each unique shape (& rotation)


# Choice:
# [RemainingCount]: [Array<Rotation>]

# State:
# Grid[Bool]
# Action:
# place(shape, row, col, rotation)


# Convert to an exact cover problem by introducing
# 1x1 blocks to represent the "gaps"


# Scratch that, I think I've understood how to represent this as an exact cover problem

# Columns => 1 for each block
#   Input < 50x50      => max 2500 columns
# Rows => 1 for each block orientation
#   Input < 50 * 6 * 4 => max 1200 rows


from dataclasses import dataclass
from functools import cached_property
from typing import Literal, cast

from rich import print
from tqdm import tqdm

Rotation = Literal[0, 90, 180, 270]
ROTATIONS: tuple[Rotation, ...] = (0, 90, 180, 270)


Blocks = tuple[str, str, str]
SHAPE_SIZE = 3


@dataclass
class Region:
    width: int
    height: int
    shape_counts: list[int]

    @cached_property
    def valid_height(self):
        return self.height - (SHAPE_SIZE - 1)

    @cached_property
    def valid_width(self):
        return self.width - (SHAPE_SIZE - 1)

    def __str__(self):
        return (
            f"{self.width}x{self.height}: {' '.join(str(n) for n in self.shape_counts)}"
        )


@dataclass
class Shape:
    blocks: Blocks

    @cached_property
    def rotations(self):
        rotations = []

        for r in ROTATIONS:
            rotated = self._rotate_ccw(r)
            if rotated not in rotations:
                rotations.append(rotated)

        return rotations

    @cached_property
    def size(self):
        return sum(sum(cell == "#" for cell in row) for row in self.blocks)

    def _rotate_ccw(self, rotations: Rotation) -> Blocks:
        s = self.blocks
        for _ in range(rotations // 90):
            s = (
                "".join((s[0][2], s[1][2], s[2][2])),
                "".join((s[0][1], s[1][1], s[2][1])),
                "".join((s[0][0], s[1][0], s[2][0])),
            )

        return s

    def __str__(self):
        lines = ("\t".join(row) for row in zip(*self.rotations))
        return "\n".join(lines)


State = tuple[set[int], set[int]]  # dead_rows, dead_cols
UndoKey = tuple[set[int], set[int]]  # new_dead_cols, new_dead_rows


class SearchSpace:
    cells: list[list[bool]]
    dead_rows: set[int]
    dead_cols: set[int]
    stack: list[State]

    def __init__(self, region: Region, shapes: list[Shape]):
        self.cells = []
        self.dead_rows = set()
        self.dead_cols = set()
        self._block: list[tuple[Shape, Blocks, int, int]] = []
        # To track what we've inserted
        # tuple(Shape, rotation, row, col)

        total = 0
        for shape_idx, shape_count in enumerate(region.shape_counts):
            if shape_count:
                n_rotations = len(shapes[shape_idx].rotations)
                # Each rotation can be in every tile
                total += (
                    shape_count * n_rotations * region.valid_width * region.valid_height
                )

        n_constraints = region.width * region.height
        n_constraints += sum(region.shape_counts)

        with tqdm(total=total, desc="Building SearchSpace") as pbar:
            shape_constraint_idx = -1
            for shape_idx, shape_count in enumerate(region.shape_counts):
                if not shape_count:
                    continue

                for _ in range(shape_count):
                    shape_constraint_idx += 1

                    shape = shapes[shape_idx]
                    for blocks in shape.rotations:
                        for region_row in range(region.valid_height):
                            for region_col in range(region.valid_width):
                                constraints = [False] * n_constraints

                                for block_row in range(len(blocks)):
                                    for block_col in range(len(blocks[0])):
                                        row = region_row + block_row
                                        col = region_col + block_col
                                        grid_idx = row_col_to_idx(region, row, col)
                                        constraints[grid_idx] = True

                                constraints[
                                    region.width * region.height + shape_constraint_idx
                                ] = True

                                self.cells.append(constraints)
                                self._block.append(
                                    (shape, blocks, region_row, region_col)
                                )
                                pbar.update(1)

        print(
            f"SearchSpace size: ({len(self.cells)} x {len(self.cells[0])}) = {len(self.cells) * len(self.cells[0])}"
        )
        assert len(self.cells) == total, f"Expected: {total}. Got: {len(self.cells)}"

    def cover(self, row: int, col: int) -> UndoKey:
        new_dead_cols = set[int]()
        new_dead_rows = set[int]()
        undo_key = (new_dead_cols, new_dead_rows)

        if col in self.dead_cols:
            return undo_key

        if row in self.dead_rows:
            return undo_key

        self.dead_cols.add(col)
        new_dead_cols.add(col)

        selected_row = self.cells[row]

        for c, val in enumerate(selected_row):
            if val is True:
                self.dead_cols.add(c)
                new_dead_cols.add(c)

        for row in range(len(self.cells)):
            if row in self.dead_rows:
                continue

            if intersection(selected_row, self.cells[row]):
                self.dead_rows.add(row)
                new_dead_rows.add(row)

        return undo_key

    def uncover(self, key: UndoKey):
        try:
            cols, rows = key
        except ValueError as e:
            if e.args[0].startswith("not enough values to unpack"):
                return
            else:
                raise

        self.dead_cols.difference_update(cols)
        self.dead_rows.difference_update(rows)

    def get_next_row(self, col: int, curr_row: int):
        for row in range(curr_row + 1, len(self.cells)):
            if self.cells[row][col] is True:
                return row
        return None

    def delete_row(self, row: int):
        self.dead_rows.add(row)

    def delete_col(self, col: int):
        self.dead_cols.add(col)

    def iter_rows(self):
        for r in range(len(self.cells)):
            if r not in self.dead_rows:
                yield r

    def iter_cols(self):
        for c in range(len(self.cells[0])):
            if c not in self.dead_cols:
                yield c


def row_col_to_idx(region: Region, row: int, col: int) -> int:
    return row * region.width + col


def idx_to_row_col(region: Region, idx: int) -> tuple[int, int]:
    row = idx // region.width
    col = idx % region.width

    return (row, col)


def intersection(a: list[bool], b: list[bool]) -> bool:
    return any((x and y) for x, y in zip(a, b))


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
                assert len(curr_blocks) == SHAPE_SIZE
                blocks = cast(Blocks, curr_blocks)
                shapes.append(Shape(blocks=blocks))
                curr_blocks = []
                continue

            else:
                curr_blocks.append(line)

        elif parse_step == "regions":
            dimensions, shape_counts = line.split(":")
            col, row = dimensions.split("x")
            regions.append(
                Region(
                    width=int(col),
                    height=int(row),
                    shape_counts=[int(n) for n in shape_counts.split()],
                )
            )

        else:
            raise ValueError(f"Unknown {parse_step=}")

    return shapes, regions


def can_all_blocks_fit(region: Region, shapes: list[Shape]) -> bool:
    required_blocks = 0
    required_grids = 0
    for idx, count in enumerate(region.shape_counts):
        required_blocks += shapes[idx].size * count
        required_grids += count

    # Heuristic: If sum of blocks > available space, return False
    available_blocks = region.width * region.height
    if required_blocks > available_blocks:
        print(region)
        print(f"{required_blocks=} > {available_blocks=}")
        return False

    # Heuristic: If num of 3x3 grids >= num of shapes, return True
    available_grids = (region.width // SHAPE_SIZE) * (region.height // SHAPE_SIZE)
    if available_grids >= required_grids:
        print(region)
        print(f"{available_grids=} >= {required_grids=}")
        return True

    return False

    ss = SearchSpace(region, shapes)

    stack: list[tuple[int, int, UndoKey]] = []
    # (row, col, UndoKey)

    stack.append((-1, -1, UndoKey()))

    while True:
        if not stack:
            break

        # Pick the next column
        (row, col, undo_key) = stack[-1]
        col += 1

        # If no rows exist, we have found a solution
        if len(ss.dead_rows) == len(ss.cells):
            return True

        # We have processed all positions on the grid,
        # but rows still exists => all shapes couldn't fit
        # Backtrack
        if col > region.width - (SHAPE_SIZE - 1):
            ss.uncover(undo_key)
            stack.pop()
            continue

        # Pick the next valid row in the column
        row = ss.get_next_row(col=col, curr_row=row)

        # If no valid rows exist, continue to next col. In our case we don't
        # care about filling every single block. Only using all shapes
        if not row:
            stack.append((-1, col + 1, UndoKey()))
            continue

        # Cover that row
        # Save it as a partial solution (row, col, UndoKey)
        undo_key = ss.cover(row, col)
        stack.append((row, col, undo_key))

    return True


def solve(lines: list[str]):
    shapes, regions = parse(lines)

    acc = 0

    for region in regions:
        if can_all_blocks_fit(region, shapes):
            acc += 1

    return acc


def main(filename: str):
    with open(filename) as f:
        lines = [line.strip() for line in f.readlines()]
        ans = solve(lines)
        print(f"Answer: {ans}")


if __name__ == "__main__":
    main("input-12.txt")
