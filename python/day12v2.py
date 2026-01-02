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


from dataclasses import dataclass, field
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

    def __str__(self):
        return (
            f"{self.width}x{self.height}: {' '.join(str(n) for n in self.shape_counts)}"
        )


@dataclass
class Shape:
    blocks: Blocks
    rotations: list[Blocks] = field(init=False)

    def __post_init__(self):
        self.rotations = []

        for r in ROTATIONS:
            rotated = self._rotate_ccw(r)
            if rotated not in self.rotations:
                self.rotations.append(rotated)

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
UndoKey = tuple[int, set[int]]  # col, new_dead_rows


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

        valid_height = region.height - (SHAPE_SIZE - 1)
        valid_width = region.width - (SHAPE_SIZE - 1)

        total = 0
        for shape_idx, shape_count in enumerate(region.shape_counts):
            if shape_count:
                n_rotations = len(shapes[shape_idx].rotations)
                # Each rotation can be in every tile
                total += shape_count * n_rotations * valid_height * valid_width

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
                        for region_row in range(valid_height):
                            for region_col in range(valid_width):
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

    def cover(self, col: int) -> UndoKey:
        undo_key = (col, set[int]())

        if col in self.dead_cols:
            return undo_key

        self.dead_cols.add(col)

        selected_row = None
        for row in range(len(self.cells)):
            if row in self.dead_rows:
                continue

            if self.cells[row][col] is True:
                selected_row = self.cells[row]
                break
        else:
            return undo_key

        for row in range(len(self.cells)):
            if row in self.dead_rows:
                continue

            if intersection(selected_row, self.cells[row]):
                self.dead_rows.add(row)
                undo_key[1].add(row)

        return undo_key

    def uncover(self, key: UndoKey):
        col, rows = key

        self.dead_cols.remove(col)
        self.dead_rows.difference_update(rows)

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


def solve(lines: list[str]):
    shapes, regions = parse(lines)

    acc = 0

    # for shape in shapes:
    #     print(shape)
    #     print("")
    #
    # for region in regions:
    #     print(region)
    #     print("")

    for region in regions:
        ss = SearchSpace(region, shapes)

    return acc


def main(filename: str):
    with open(filename) as f:
        lines = [line.strip() for line in f.readlines()]
        ans = solve(lines)
        print(f"Answer: {ans}")


if __name__ == "__main__":
    main("test-12.txt")
