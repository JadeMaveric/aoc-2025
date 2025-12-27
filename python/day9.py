from enum import StrEnum
from typing import Optional

from rich import print
from tqdm import tqdm

DEBUG = False


Coord = tuple[int, int]
X, Y = 0, 1


class Tile(StrEnum):
    PLAIN = "."
    RED = "#"
    GREEN = "*"
    RECT = "r"
    MARKED = "X"


def area(a: Coord, b: Coord):
    x1, y1 = a
    x2, y2 = b
    return (abs(x2 - x1) + 1) * (abs(y2 - y1) + 1)


def line_contains(p1: Coord, p2: Coord, c: Coord):
    if min(p1[Y], p2[Y]) <= c[Y] <= max(p1[Y], p2[Y]):
        if min(p1[X], p2[X]) <= c[X] <= max(p1[X], p2[X]):
            return True

    return False


def build_grid(red_tiles: list[Coord]) -> list[list[Tile]]:
    lim_x = 2 + max(p[X] for p in red_tiles)
    lim_y = 2 + max(p[Y] for p in red_tiles)

    print(f"Building grid of size {lim_x=} {lim_y=}")
    # grid = [[Tile.PLAIN] * lim_x for _ in range(lim_y)]
    grid = []

    with tqdm(total=lim_x * lim_y, desc="Building grid") as pbar:
        for row in range(lim_y):
            grid.append([Tile.PLAIN] * lim_x)
            for col in range(lim_x):
                # NOTE: x=col, y=row is how the AOC question prints it
                x, y = col, row
                # x, y = col, lim_y - (row + 1)

                if (x, y) in red_tiles:
                    tile = Tile.RED
                    color = "[red]"
                elif polygon_excludes(red_tiles, (x, y)):
                    tile = Tile.PLAIN
                    color = "[white]"
                else:
                    tile = Tile.GREEN
                    color = "[green]"

                grid[row][col] = tile

                if DEBUG:
                    print(f"{color}{tile}", end="")

                pbar.update(1)

            if DEBUG:
                print("")

    return grid


def print_grid(
    red_tiles: list[Coord],
    rect: Optional[tuple[Coord, ...]] = None,
    poi: Optional[Coord] = None,
):
    if not DEBUG:
        return

    points = list(red_tiles)
    # points = set([(1, 4)])
    lim_x = 2 + max(p[X] for p in points)
    lim_y = 2 + max(p[Y] for p in points)

    rect = rect or tuple()
    rect_edges = []
    for i in range(len(rect)):
        curr = rect[i]
        next = rect[(i + 1) % len(rect)]
        rect_edges.append((curr, next))

    for row in range(lim_y):
        for col in range(lim_x):
            # NOTE: x=col, y=row is how the AOC question prints it
            x, y = col, row
            # x, y = col, lim_y - (row + 1)

            if (x, y) == poi:
                color = "[green1]"
            elif rect and (x, y) in rect:
                color = "[red]"
            elif rect_edges and any(
                line_contains(p1, p2, (x, y)) for p1, p2 in rect_edges
            ):
                color = "[yellow]"
            else:
                color = ""

            if (x, y) in points:
                tile = Tile.RED
            elif rect and (x, y) in rect:
                tile = Tile.RECT
            else:
                tile = Tile.PLAIN

            print(f"{color}{tile}", end="")
        print("")


def rect_contains(a: Coord, b: Coord, c: Coord):
    """Returns True if c is strictly inside rect(a, b)"""

    if c[X] >= max(a[X], b[X]):
        return False

    if c[X] <= min(a[X], b[X]):
        return False

    if c[Y] >= max(a[Y], b[Y]):
        return False

    if c[Y] <= min(a[Y], b[Y]):
        return False

    return True


def test_rect_contains():
    test_cases: list[tuple[str, Coord, Coord, Coord, bool]] = [
        # ─────────────────────────────────────────────
        # Strictly inside
        # ─────────────────────────────────────────────
        ("inside-center", (0, 0), (10, 10), (5, 5), True),
        ("inside-offset", (2, 3), (8, 9), (4, 6), True),
        # ─────────────────────────────────────────────
        # On edges (strict containment → False)
        # ─────────────────────────────────────────────
        ("on-left-edge", (0, 0), (10, 10), (0, 5), False),
        ("on-right-edge", (0, 0), (10, 10), (10, 5), False),
        ("on-bottom-edge", (0, 0), (10, 10), (5, 0), False),
        ("on-top-edge", (0, 0), (10, 10), (5, 10), False),
        # ─────────────────────────────────────────────
        # On corners
        # ─────────────────────────────────────────────
        ("on-bottom-left-corner", (0, 0), (10, 10), (0, 0), False),
        ("on-top-right-corner", (0, 0), (10, 10), (10, 10), False),
        # ─────────────────────────────────────────────
        # Outside rectangle
        # ─────────────────────────────────────────────
        ("outside-left", (0, 0), (10, 10), (-1, 5), False),
        ("outside-right", (0, 0), (10, 10), (11, 5), False),
        ("outside-below", (0, 0), (10, 10), (5, -1), False),
        ("outside-above", (0, 0), (10, 10), (5, 11), False),
        ("outside-diagonal", (0, 0), (10, 10), (11, 11), False),
        # ─────────────────────────────────────────────
        # Reversed rectangle points
        # ─────────────────────────────────────────────
        ("inside-reversed-rect", (10, 10), (0, 0), (5, 5), True),
        ("edge-reversed-rect", (10, 10), (0, 0), (0, 5), False),
        # ─────────────────────────────────────────────
        # Degenerate rectangles
        # ─────────────────────────────────────────────
        ("degenerate-zero-width", (5, 0), (5, 10), (5, 5), False),
        ("degenerate-zero-height", (0, 5), (10, 5), (5, 5), False),
        ("degenerate-point-rect", (5, 5), (5, 5), (5, 5), False),
    ]

    for name, a, b, c, expected in test_cases:
        try:
            actual = rect_contains(a, b, c)
            assert actual == expected, f"{actual=}, {expected=}"
        except Exception as e:
            print(f"FAILED: {name}")
            print(f"rect_contains({a}, {b}, {c})")
            print(repr(e))
            exit(1)


def is_horizontal(a: Coord, b: Coord) -> bool:
    return a[Y] == b[Y]


def polygon_excludes(polygon: list[Coord], p: Coord):
    """Returns True if p is strictly outside the polygon"""

    outside = True

    # Count by drawing a line towards the right
    for i in range(len(polygon)):
        p1 = polygon[i]
        p2 = polygon[(i + 1) % len(polygon)]

        # Point is on the line segment
        if line_contains(p1, p2, p):
            return False

        # Point is parallel to this edge
        if is_horizontal(p1, p2):
            continue

        # Point is already past this edge
        if p[X] > p1[X]:
            continue

        # Point is above the edge
        if p[Y] > max(p1[Y], p2[Y]):
            continue

        # Point is below the edge
        if p[Y] <= min(p1[Y], p2[Y]):
            continue

        outside = not outside

    return outside


def test_polygon_excludes():
    # Axis-aligned square
    SQUARE = [(0, 0), (10, 0), (10, 10), (0, 10)]

    # Rectangle not at origin
    RECT = [(5, 5), (15, 5), (15, 12), (5, 12)]

    # Concave "L" shape
    L_SHAPE = [(0, 0), (6, 0), (6, 2), (2, 2), (2, 6), (0, 6)]
    T_SHAPE = [(0, 4), (0, 6), (6, 6), (6, 8), (8, 8), (8, 2), (6, 2), (6, 4)]
    # FIXME: I've been thinking about this wrong. My original idea of check line intersections
    # instead of point inclusiveness was correct. My current test cases can't check this properly
    # U_SHAPE = [(2, 0), (2, 1), (2, 4), (8, 4), (8, 0), (6, 0), (6, 2), (4, 2), (4, 0)]
    # ..+--+.+--+..
    # ..+..|.|..+..
    # ..|..+-+..|..
    # ..|.......|..
    # ..+-------+..

    test_cases: list[tuple[str, list[Coord], Coord, bool]] = [
        # ─────────────────────────────────────────────
        # Square — inside
        # ─────────────────────────────────────────────
        ("square-inside-center", SQUARE, (5, 5), False),
        ("square-inside-offset", SQUARE, (1, 9), False),
        # ─────────────────────────────────────────────
        # Square — edges (strictly outside)
        # ─────────────────────────────────────────────
        ("square-on-left-edge", SQUARE, (0, 5), False),
        ("square-on-right-edge", SQUARE, (10, 5), False),
        ("square-on-bottom-edge", SQUARE, (5, 0), False),
        ("square-on-top-edge", SQUARE, (5, 10), False),
        # ─────────────────────────────────────────────
        # Square — corners
        # ─────────────────────────────────────────────
        ("square-on-bottom-left-corner", SQUARE, (0, 0), False),
        ("square-on-top-right-corner", SQUARE, (10, 10), False),
        # ─────────────────────────────────────────────
        # Square — outside
        # ─────────────────────────────────────────────
        ("square-outside-left", SQUARE, (-1, 5), True),
        ("square-outside-right", SQUARE, (11, 5), True),
        ("square-outside-below", SQUARE, (5, -1), True),
        ("square-outside-above", SQUARE, (5, 11), True),
        ("square-outside-diagonal", SQUARE, (12, 12), True),
        # ─────────────────────────────────────────────
        # Rectangle — translated
        # ─────────────────────────────────────────────
        ("rect-inside", RECT, (10, 8), False),
        ("rect-outside-left", RECT, (4, 8), True),
        ("rect-on-edge", RECT, (5, 8), False),
        # ─────────────────────────────────────────────
        # Concave polygon
        # ─────────────────────────────────────────────
        ("concave-inside-main-area", L_SHAPE, (1, 1), False),
        ("concave-inside-upper-arm", L_SHAPE, (1, 5), False),
        ("concave-inside-right-arm", L_SHAPE, (5, 1), False),
        ("concave-hole-area", L_SHAPE, (3, 3), True),
        ("concave-on-inner-corner", L_SHAPE, (2, 2), False),
        ("concave-outside", L_SHAPE, (7, 3), True),
        ("concave-left-edge", L_SHAPE, (0, 2), False),
        # ----------------------------------------------
        ("T-stem", T_SHAPE, (3, 6), False),
        ("inside-top-bar-left", T_SHAPE, (1, 5), False),
        ("inside-top-bar-center", T_SHAPE, (3, 5), False),
        ("inside-top-bar-right-edge-adjacent", T_SHAPE, (5, 5), False),
        ("inside-stem-center", T_SHAPE, (7, 5), False),
        ("inside-stem-lower", T_SHAPE, (7, 3), False),
        ("inside-stem-upper", T_SHAPE, (7, 7), False),
        ("inside-concave-hole", T_SHAPE, (6, 5), False),
        ("inside-concave-hole-offset", T_SHAPE, (5, 4), False),
        ("on-left-edge", T_SHAPE, (0, 5), False),
        ("on-top-edge", T_SHAPE, (4, 6), False),
        ("on-bottom-edge", T_SHAPE, (7, 2), False),
        ("on-right-edge", T_SHAPE, (8, 5), False),
        ("on-inner-corner", T_SHAPE, (6, 4), False),
        ("outside-left", T_SHAPE, (-1, 5), True),
        ("outside-right", T_SHAPE, (9, 5), True),
        ("outside-below", T_SHAPE, (7, 1), True),
        ("outside-above", T_SHAPE, (4, 9), True),
        ("outside-diagonal", T_SHAPE, (9, 9), True),
        ("just-left-of-stem", T_SHAPE, (5, 3), True),
        ("just-below-top-bar", T_SHAPE, (3, 3), True),
        ("just-above-bottom-stem", T_SHAPE, (7, 1), True),
    ]

    for name, polygon, point, expected in test_cases:
        try:
            actual = polygon_excludes(polygon, point)
            assert actual == expected, f"{actual=}, {expected=}"
        except Exception as e:
            print(f"FAILED: {name}")
            print(f"polygon_excludes({polygon}, {point})")
            print(repr(e))
            print_grid(polygon, poi=point)
            exit(1)


def is_valid(polygon: list[Coord], a: Coord, b: Coord):
    """Returns True if the rect formed by a & b lines within vertices"""

    # The rect<a,b> will be valid if every vertex is on / outside the rect
    # ie: If any vertex is inside the rect, it is invalid

    rect = (
        (min(a[X], b[X]), min(a[Y], b[Y])),
        (min(a[X], b[X]), max(a[Y], b[Y])),
        (max(a[X], b[X]), min(a[Y], b[Y])),
        (max(a[X], b[X]), max(a[Y], b[Y])),
    )

    for vertex in polygon:
        if vertex in rect:
            continue

        is_inside = rect_contains(a, b, vertex)

        if DEBUG and is_inside:
            print_grid(polygon, rect=rect, poi=vertex)
            print(f"{is_inside=}")
            input(">>>")

        if is_inside:
            return False

    for vertex in rect:
        if vertex in polygon:
            continue

        is_outside = polygon_excludes(polygon, vertex)

        if DEBUG and is_outside:
            print_grid(polygon, rect=rect, poi=vertex)
            print(f"{is_outside=}")
            input(">>>")

        if is_outside:
            return False

    if DEBUG:
        print_grid(polygon, rect=rect)
        print(f"area={area(a, b)}")
        input(">>>")

    return True


def is_valid_naive(grid: list[list[Tile]], a: Coord, b: Coord):
    x_min = min(a[X], b[X])
    x_max = max(a[X], b[X])
    y_min = min(a[Y], b[Y])
    y_max = max(a[Y], b[Y])

    for row in range(y_min, y_max + 1):
        for col in range(x_min, x_max + 1):
            try:
                if grid[row][col] == Tile.PLAIN:
                    return False
            except IndexError as e:
                e.add_note(f"{x=} {y=}")
                e.add_note(f"{a=} {b=}")
                e.add_note(f"{len(grid)=}")
                e.add_note(f"{len(grid[0])=}")
                raise

    return True


def iterate(nums: list[Coord]):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            yield (i, j)


def main(lines: list[str]):
    red_tiles: list[Coord] = [
        (int(num[X]), int(num[Y])) for line in lines if (num := line.split(","))
    ]

    grid = build_grid(red_tiles)

    max_area = 0
    max_valid_area = 0

    iter_len = (len(red_tiles) ** 2 - len(red_tiles)) // 2
    for i, j in tqdm(iterate(red_tiles), total=iter_len):
        a = red_tiles[i]
        b = red_tiles[j]
        curr_area = area(a, b)

        max_area = max(max_area, curr_area)

        if curr_area > max_valid_area:
            if is_valid_naive(grid, a, b):
                max_valid_area = curr_area

    return max_area, max_valid_area


if __name__ == "__main__":
    # test_rect_contains()
    # test_polygon_excludes()

    with open("input-9.txt") as f:
        lines = f.readlines()
        ans = main(lines)
        print(f"Answer: {ans}")
        assert ans[1] < 2536218224  # too high
