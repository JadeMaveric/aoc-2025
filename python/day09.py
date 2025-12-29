from enum import IntEnum, StrEnum
from typing import Optional

from rich import print
from tqdm import tqdm

FILE = "input-9.txt"
DEBUG = True


Coord = tuple[int, int]
X, Y = 0, 1


class Tile(StrEnum):
    PLAIN = "."
    RED = "#"
    GREEN = "*"
    RECT = "r"
    RED_RECT = "R"
    MARKED = "X"


class Direction(IntEnum):
    NONE = -1
    RIGHT = 0
    DOWN = 1
    LEFT = 2
    UP = 3

    @staticmethod
    def is_clockwise(dir1: Direction, dir2: Direction):
        return (dir1 + 1) % 4 == dir2

    @staticmethod
    def of_edge(edge: tuple[Coord, Coord]) -> Direction:
        p1, p2 = edge

        if p1[X] < p2[X]:
            edge_dir = Direction.RIGHT
        elif p1[X] > p2[X]:
            edge_dir = Direction.LEFT
        elif p1[Y] < p2[Y]:
            edge_dir = Direction.UP
        elif p1[Y] > p2[Y]:
            edge_dir = Direction.DOWN
        else:
            edge_dir = Direction.NONE

        return edge_dir


def area(a: Coord, b: Coord):
    x1, y1 = a
    x2, y2 = b
    return (abs(x2 - x1) + 1) * (abs(y2 - y1) + 1)


def rect_contains(a: Coord, b: Coord, c: Coord):
    """Returns True if c is on / inside rect(a, b)"""

    if c[X] > max(a[X], b[X]):
        return False

    if c[X] < min(a[X], b[X]):
        return False

    if c[Y] > max(a[Y], b[Y]):
        return False

    if c[Y] < min(a[Y], b[Y]):
        return False

    return True


def polygon_excludes(polygon: list[Coord], p: Coord):
    """Returns True if p is strictly outside the polygon"""

    outside = True

    # Count by drawing a line towards the right
    for i in range(len(polygon)):
        p1 = polygon[i]
        p2 = polygon[(i + 1) % len(polygon)]

        # Point is on the line segment
        if min(p1[Y], p2[Y]) <= p[Y] <= max(p1[Y], p2[Y]):
            if min(p1[X], p2[X]) <= p[X] <= max(p1[X], p2[X]):
                return False

        # Point is parallel to this edge
        if is_horizontal(p1, p2):
            continue

        # Point is already past this edge
        if p[X] > p1[X]:
            continue

        # Point is above the edge
        if p[Y] >= max(p1[Y], p2[Y]):
            continue

        # Point is below the edge
        if p[Y] < min(p1[Y], p2[Y]):
            continue

        outside = not outside

    return outside


def build_rect_coords(a: Coord, b: Coord) -> tuple[Coord, Coord, Coord, Coord]:
    return ((a[0], a[1]), (a[0], b[1]), (b[0], a[1]), (b[0], b[1]))


def is_line(a: Coord, b: Coord) -> bool:
    top = max(a[Y], b[Y])
    bottom = min(a[Y], b[Y])
    left = min(a[X], a[X])
    right = max(a[X], b[X])

    return (top == bottom) or (left == right)


def rect_center(a: Coord, b: Coord) -> Coord:
    top = max(a[Y], b[Y])
    bottom = min(a[Y], b[Y])
    left = min(a[X], a[X])
    right = max(a[X], b[X])

    mid_x = (left + right) // 2
    mid_y = (bottom + top) // 2

    return (mid_x, mid_y)


def print_grid(
    red_tiles: list[Coord],
    rect: Optional[tuple[Coord, Coord]] = None,
    poi: Optional[Coord] = None,
    marked: Optional[list[Coord]] = None,
):
    if not DEBUG:
        return

    points = [*(red_tiles or []), *(rect or []), *(poi or [])]
    # points = set([(1, 4)])
    lim_x = 2 + max(p[X] for p in points)
    lim_y = 2 + max(p[Y] for p in points)

    rect = rect or tuple()
    _marked = set(marked or [])

    for row in range(lim_y):
        for col in range(lim_x):
            # NOTE: x=col, y=row is how the AOC question prints it
            # x, y = col, row
            x, y = col, lim_y - (row + 1)

            if (x, y) in _marked:
                color = "[cyan1]"
            elif (x, y) == poi:
                color = "[green1]"
            elif rect and (x, y) in rect:
                color = "[red1]"
            elif rect and rect_contains(*rect, (x, y)):
                color = "[yellow]"
            elif (x, y) in points:
                color = "[red]"
            else:
                color = "[grey37]"

            if (x, y) in points:
                tile = Tile.RED
            elif rect and (x, y) in rect:
                tile = Tile.RECT
            else:
                tile = Tile.PLAIN

            print(f"{color}{tile}", end="")
        print("")


def is_horizontal(p1: Coord, p2: Coord) -> bool:
    return p1[Y] == p2[Y]


def is_clockwise(polygon: list[Coord]) -> bool:
    curr_dir = Direction.NONE

    for i in range(len(polygon)):
        p1 = polygon[i]
        p2 = polygon[(i + 1) % len(polygon)]
        edge_dir = Direction.of_edge((p1, p2))

        if edge_dir == Direction.NONE:
            raise ValueError(f"Edge({p1}, {p2}) doesn't have a valid direction")

        if curr_dir == Direction.NONE:
            curr_dir = edge_dir
            continue

        return Direction.is_clockwise(curr_dir, edge_dir)

    raise ValueError("Cannot find the clockwise direction of an empty polygon")


def make_clockwise(polygon: list[Coord]):
    if not is_clockwise(polygon):
        polygon.reverse()

    return polygon


def have_common_segment(
    rect_edge: tuple[Coord, Coord], poly_edge: tuple[Coord, Coord]
) -> bool:
    def _helper(
        rect_edge: tuple[Coord, Coord], poly_edge: tuple[Coord, Coord], x: int, y: int
    ):
        if rect_edge[0][y] != poly_edge[0][y]:
            return False

        rect_min = min(p[x] for p in rect_edge)
        rect_max = max(p[x] for p in rect_edge)
        poly_min = min(p[x] for p in poly_edge)
        poly_max = max(p[x] for p in poly_edge)

        if rect_min <= poly_min < rect_max:
            return True

        if poly_min <= rect_min < poly_max:
            return True

        return False

    if is_horizontal(*rect_edge):
        if not is_horizontal(*poly_edge):
            # We only want parallel edges
            return False

        return _helper(rect_edge, poly_edge, x=X, y=Y)

    else:  # not horizontal
        if is_horizontal(*poly_edge):
            # We only want parallel edges
            return False

        return _helper(rect_edge, poly_edge, x=Y, y=X)


def do_lines_intersect(
    rect_edge: tuple[Coord, Coord], poly_edge: tuple[Coord, Coord]
) -> bool:
    """
    Returns True if 2 lines intersect.

    line1 => the source line, line2 => the line to check
    Return True if any point on line2 (including ends) would
    intersect with any point of line1 (excluding ends)

    Note: We ignore the endpoints of line1 since it's assumed to be part of a rect.
    """
    a1, a2 = rect_edge
    b1, b2 = poly_edge

    def _helper(x: int, y: int) -> bool:
        b_x = b1[x]
        min_x = min(a1[x], a2[x])
        max_x = max(a1[x], a2[x])

        # This means the lines don't intersect
        # We ignore endpoints since they would be parallel
        # to the adjecent edge
        if not (min_x < b_x < max_x):
            return False

        a_y = a1[y]
        min_y = min(b1[y], b2[y])
        max_y = max(b1[y], b2[y])

        # Lines intersect if at least one vertex cross the path
        if min_y <= a_y <= max_y:
            return True

        return False

    if is_horizontal(a1, a2):
        if is_horizontal(b1, b2):
            # We only want to check orthogonal lines
            return False

        return _helper(x=X, y=Y)

    else:
        if not is_horizontal(b1, b2):
            # We only want to check orthogonal lines
            return False

        return _helper(x=Y, y=X)


def edges(polygon: list[Coord]):
    for i in range(len(polygon)):
        p1 = polygon[i]
        p2 = polygon[(i + 1) % len(polygon)]
        yield (p1, p2)


def find_intersecting_lines(
    red_tiles: list[Coord], edge: tuple[Coord, Coord]
) -> list[tuple[Coord, Coord]]:
    intersecting_lines = []

    for e in edges(red_tiles):
        if do_lines_intersect(edge, e) is True:
            intersecting_lines.append(e)

    return intersecting_lines


def is_valid(red_tiles: list[Coord], rect: tuple[Coord, Coord]) -> bool:
    # if rect == ((7, 1), (2, 3)):
    #     breakpoint()

    top = max(p[Y] for p in rect)
    bottom = min(p[Y] for p in rect)
    left = min(p[X] for p in rect)
    right = max(p[X] for p in rect)

    # Top Edge
    top_edge = ((left, top), (right, top))
    right_edge = ((right, top), (right, bottom))
    bottom_edge = ((right, bottom), (left, bottom))
    left_edge = ((left, bottom), (left, top))

    is_line = (top == bottom) or (left == right)
    mid_point = rect_center(*rect)

    for poly_edge in edges(red_tiles):
        no_intersections = True
        # Top Edge
        # Validate that no intersecting line has a point below the edge
        if do_lines_intersect(top_edge, poly_edge):
            no_intersections = False
            min_y = min(p[Y] for p in poly_edge)
            if min_y < top:
                return False

        # Bottom Edge
        # Validate that no intersecting line has a point above the edge
        if do_lines_intersect(bottom_edge, poly_edge):
            no_intersections = False
            max_y = max(p[Y] for p in poly_edge)
            if max_y > bottom:
                return False

        # Left Edge
        # Validate that no intersecting line has a point right of the edge
        if do_lines_intersect(left_edge, poly_edge):
            no_intersections = False
            max_x = max(p[X] for p in poly_edge)
            if max_x > left:
                return False

        # Right Edge
        # Validate that no intersecting line has a point left of the edge
        if do_lines_intersect(right_edge, poly_edge):
            no_intersections = False
            min_x = min(p[X] for p in poly_edge)
            if min_x < right:
                return False

        if no_intersections and not is_line:
            if polygon_excludes(red_tiles, mid_point):
                return False

    return True


def iterate(nums: list[Coord]):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            yield (i, j)


def solve(lines: list[str]):
    red_tiles: list[Coord] = [
        (int(num[X]), int(num[Y])) for line in lines if (num := line.split(","))
    ]
    red_tiles = make_clockwise(red_tiles)

    max_area = 0
    max_valid_area = 0

    iter_len = (len(red_tiles) ** 2 - len(red_tiles)) // 2
    for i, j in tqdm(iterate(red_tiles), total=iter_len):
        a = red_tiles[i]
        b = red_tiles[j]
        curr_area = area(a, b)

        max_area = max(max_area, curr_area)

        if curr_area > max_valid_area:
            valid = is_valid(red_tiles, (a, b))
            if valid:
                max_valid_area = curr_area
            if DEBUG:
                print_grid(red_tiles, (a, b))
                print(f"is_valid(({a}, {b})) = {valid}")
                print(f"{curr_area=}")
                print(f"{max_valid_area=}")
                input(">>>")

    return max_area, max_valid_area


def main():
    test_rect_contains()
    test_polygon_excludes()
    test_do_lines_intersect()
    test_is_valid()

    if FILE == "input-9.txt":
        # To prevent me from accidentally running
        # in debug mode on large inputs
        global DEBUG
        DEBUG = False

    with open(FILE) as f:
        lines = f.readlines()
        ans = solve(lines)
        print(f"Answer: {ans}")
        if FILE == "input-9.txt":
            assert ans[0] == 4777409595
            assert ans[1] == 1473551379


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
        ("on-left-edge", (0, 0), (10, 10), (0, 5), True),
        ("on-right-edge", (0, 0), (10, 10), (10, 5), True),
        ("on-bottom-edge", (0, 0), (10, 10), (5, 0), True),
        ("on-top-edge", (0, 0), (10, 10), (5, 10), True),
        # ─────────────────────────────────────────────
        # On corners
        # ─────────────────────────────────────────────
        ("on-bottom-left-corner", (0, 0), (10, 10), (0, 0), True),
        ("on-top-right-corner", (0, 0), (10, 10), (10, 10), True),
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
        ("edge-reversed-rect", (10, 10), (0, 0), (0, 5), True),
        # ─────────────────────────────────────────────
        # Degenerate rectangles
        # ─────────────────────────────────────────────
        ("degenerate-zero-width", (5, 0), (5, 10), (5, 5), True),
        ("degenerate-zero-height", (0, 5), (10, 5), (5, 5), True),
        ("degenerate-point-rect", (5, 5), (5, 5), (5, 5), True),
    ]

    for name, a, b, c, expected in test_cases:
        try:
            actual = rect_contains(a, b, c)
            assert actual == expected, f"{actual=}, {expected=}"
        except Exception as e:
            print(f"FAILED: {name}")
            print(f"rect_contains({a}, {b}, {c})")
            print(repr(e))
            print_grid([a, b], rect=(a, b), poi=c)
            exit(1)


def test_do_lines_intersect():
    test_cases: list[tuple[str, tuple[Coord, Coord], tuple[Coord, Coord], bool]] = [
        # ─────────────────────────────────────────────
        # Horizontal line1, Vertical line2 — intersect
        # ─────────────────────────────────────────────
        ("hv-proper-intersection", ((0, 5), (10, 5)), ((5, 0), (5, 10)), True),
        (
            "hv-intersection-at-line2-endpoint",
            ((0, 5), (10, 5)),
            ((5, 5), (5, 10)),
            True,
        ),
        # ─────────────────────────────────────────────
        # Horizontal line1, Vertical line2 — no intersect
        # ─────────────────────────────────────────────
        ("hv-miss-x-outside", ((0, 5), (10, 5)), ((11, 0), (11, 10)), False),
        ("hv-miss-y-above", ((0, 5), (10, 5)), ((5, 6), (5, 10)), False),
        ("hv-miss-y-below", ((0, 5), (10, 5)), ((5, 0), (5, 4)), False),
        # ─────────────────────────────────────────────
        # Endpoint handling (line1 endpoints excluded)
        # ─────────────────────────────────────────────
        (
            "hv-touching-line1-left-endpoint",
            ((0, 5), (10, 5)),
            ((0, 0), (0, 10)),
            False,
        ),
        (
            "hv-touching-line1-right-endpoint",
            ((0, 5), (10, 5)),
            ((10, 0), (10, 10)),
            False,
        ),
        # ─────────────────────────────────────────────
        # Vertical line1, Horizontal line2 — intersect
        # ─────────────────────────────────────────────
        ("vh-proper-intersection", ((5, 0), (5, 10)), ((0, 5), (10, 5)), True),
        (
            "vh-intersection-at-line2-endpoint",
            ((5, 0), (5, 10)),
            ((5, 5), (10, 5)),
            True,
        ),
        # ─────────────────────────────────────────────
        # Vertical line1, Horizontal line2 — no intersect
        # ─────────────────────────────────────────────
        ("vh-miss-x-left", ((5, 0), (5, 10)), ((0, 5), (4, 5)), False),
        ("vh-miss-x-right", ((5, 0), (5, 10)), ((6, 5), (10, 5)), False),
        (
            "vh-touching-line1-bottom-endpoint",
            ((5, 0), (5, 10)),
            ((0, 0), (10, 0)),
            False,
        ),
        (
            "vh-touching-line1-top-endpoint",
            ((5, 0), (5, 10)),
            ((0, 10), (10, 10)),
            False,
        ),
        # ─────────────────────────────────────────────
        # Parallel lines (should always be False)
        # ─────────────────────────────────────────────
        ("parallel-horizontal", ((0, 5), (10, 5)), ((0, 6), (10, 6)), False),
        ("parallel-vertical", ((5, 0), (5, 10)), ((6, 0), (6, 10)), False),
        # ─────────────────────────────────────────────
        # Reversed point order (robustness)
        # ─────────────────────────────────────────────
        ("hv-reversed-line1", ((10, 5), (0, 5)), ((5, 0), (5, 10)), True),
        ("vh-reversed-line2", ((5, 0), (5, 10)), ((10, 5), (0, 5)), True),
    ]

    for name, line1, line2, expected in test_cases:
        try:
            actual = do_lines_intersect(line1, line2)
            assert actual == expected, f"{actual=}, {expected=}"
        except Exception as e:
            print(f"FAILED: {name}")
            print(f"do_lines_intersect({line1}, {line2})")
            print(repr(e))
            print_grid(list(line1), line2)
            exit(1)


def test_polygon_excludes():
    # Axis-aligned square
    SQUARE = [(0, 0), (10, 0), (10, 10), (0, 10)]

    # Rectangle not at origin
    RECT = [(5, 5), (15, 5), (15, 12), (5, 12)]

    # Concave "L" shape
    CONCAVE = [(0, 0), (6, 0), (6, 2), (2, 2), (2, 6), (0, 6)]

    T_SHAPE = [(0, 4), (0, 6), (6, 6), (6, 8), (8, 8), (8, 2), (6, 2), (6, 4)]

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
        ("concave-inside-main-area", CONCAVE, (1, 1), False),
        ("concave-inside-upper-arm", CONCAVE, (1, 5), False),
        ("concave-inside-right-arm", CONCAVE, (5, 1), False),
        ("concave-hole-area", CONCAVE, (3, 3), True),
        ("concave-on-inner-corner", CONCAVE, (2, 2), False),
        ("concave-outside", CONCAVE, (7, 3), True),
        ("concave-left-edge", CONCAVE, (0, 2), False),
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


def test_is_valid():
    test_cases = [
        (
            "U",
            [
                ".1*2..5*6.",
                ".***..***.",
                ".***..***.",
                ".**3**4**.",
                ".********.",
                ".8******7.",
            ],
        ),
        (
            "H",
            [
                ".1*2..5*6.",
                ".***..***.",
                ".**3**4**.",
                ".********.",
                ".**A**9**.",
                ".***..***.",
                ".C*B..8*7.",
            ],
        ),
        (
            "L",
            [
                "..........",
                ".1**2.....",
                ".****.....",
                ".****.....",
                ".***3***4.",
                ".********.",
                ".6******5.",
                "..........",
            ],
        ),
        (
            "plus",
            [
                "............",
                "....1**2....",
                "....****....",
                ".b**c**3**4.",
                ".**********.",
                ".a**9**6**5.",
                "....****....",
                "....8**7....",
                ".........",
            ],
        ),
        (
            "inverted-plus",
            [
                "................",
                ".1****2..d****e.",
                ".******..******.",
                ".**4**3..c**b**.",
                ".***........***.",
                ".***........***.",
                ".**5**6..9**a**.",
                ".******..******.",
                ".*****7**8*****.",
                ".g************f.",
                "................",
            ],
        ),
    ]

    def extract_arguments(grid: list[str]) -> list[Coord]:
        red_points: list[tuple[int, Coord]] = []

        for row in range(len(grid)):
            for col in range(len(grid[row])):
                cell = grid[row][col]
                y = len(grid) - row - 1
                x = col

                try:
                    pos = int(f"{cell}", 32)
                    red_points.append((pos, (x, y)))
                except ValueError:
                    continue

        red_points.sort()

        red_tiles = [p[1] for p in red_points]

        return red_tiles

    def is_valid_naive(
        grid: list[str], rect: tuple[Coord, Coord]
    ) -> tuple[bool, list[Coord]]:
        top = max(p[Y] for p in rect)
        bottom = min(p[Y] for p in rect)
        left = min(p[X] for p in rect)
        right = max(p[X] for p in rect)

        for x in range(left, right + 1):
            for y in range(bottom, top + 1):
                row = len(grid) - y - 1
                col = x
                cell = grid[row][col]

                if cell == Tile.PLAIN:
                    return False, [(x, y)]

        return True, []

    for name, grid in test_cases:
        red_tiles = extract_arguments(grid)
        # print_grid(red_tiles)
        # exit(0)

        for i, j in iterate(red_tiles):
            rect = (red_tiles[i], red_tiles[j])

            if is_line(*rect):
                continue

            expected, marked = is_valid_naive(grid, rect)

            try:
                actual = is_valid(red_tiles, rect)
                # print_grid(red_tiles, rect, marked=marked)
                # print(f"{actual=} {expected=}")
                # input(">>>")
                assert actual == expected, f"Got {actual}, expected {expected}"
            except Exception as e:
                print(f"FAILED: {name}")
                print(repr(e))
                print(f"{red_tiles=}")
                print(f"{rect=}")
                mid_point = rect_center(*rect)
                print(f"{mid_point=}")
                print(f"in_polygon={not polygon_excludes(red_tiles, mid_point)}")
                print_grid(red_tiles, rect, marked=marked + [mid_point])
                exit(1)


if __name__ == "__main__":
    main()
