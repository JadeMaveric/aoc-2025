from dataclasses import dataclass

from rich import traceback
from tqdm import tqdm, trange

traceback.install(show_locals=True)

Coord = tuple[int, int, int]


def distance_sq(a: Coord, b: Coord) -> int:
    return sum((q - p) ** 2 for p, q in zip(a, b))


def test_distance_sq():
    tests = [
        ("basic", (0, 0, 0), (1, 1, 1), 3),
    ]

    for test_name, a, b, expected in tests:
        try:
            actual = distance_sq(a, b)
            assert actual == expected, f"{actual=}. {expected=}"
        except Exception as e:
            print(f"FAILED: {test_name}")
            print(f"distance_sq({a}, {b})")
            print(repr(e))
            exit(1)


@dataclass
class MemberMeta:
    parent: Coord
    size: int


class DisjointSet:
    def __init__(self, members: list[Coord]):
        # Map<Member, tuple[Parent, size]>
        self.members = {m: MemberMeta(parent=m, size=1) for m in members}
        self.num_sets = len(self.members)

    def find(self, member: Coord):
        meta = self.members[member]

        if meta.parent == member:
            return meta

        return self.find(meta.parent)

    def union(self, a: Coord, b: Coord) -> None:
        a_meta = self.find(a)
        b_meta = self.find(b)

        if a_meta.parent == b_meta.parent:
            return

        b_meta.size += a_meta.size

        self.members[a_meta.parent] = b_meta
        self.num_sets -= 1

    def __len__(self):
        return self.num_sets


def test_disjoint_set():
    dj = DisjointSet([(0, 0, 0), (1, 1, 1), (2, 2, 2), (3, 3, 3)])
    assert len(dj) == 4

    dj.union((0, 0, 0), (1, 1, 1))
    assert len(dj) == 3

    p = dj.find((3, 3, 3))
    assert p.parent == (3, 3, 3)
    assert p.size == 1

    p_1 = dj.find((0, 0, 0))
    p_2 = dj.find((1, 1, 1))
    assert p_1 == p_2
    assert p_1.size == 2, f"Size should be 2 after merging. Got {p_1.size}"


def iterate(grid: list[list]):
    for row in range(len(grid)):
        for col in range(row + 1, len(grid[row])):
            yield (row, col)


def find_min_dist(adj_dist: list[list[int]]):
    min_row = -1
    min_col = -1
    min_dist = adj_dist[0][1]

    for row, col in iterate(adj_dist):
        dist = adj_dist[row][col]

        if dist < 0:
            continue

        if dist < min_dist:
            min_row = row
            min_col = col
            min_dist = dist

    return min_row, min_col, min_dist


def main(lines: list[str], iterations: int, group_limit: int) -> tuple[int, int]:
    lines = [line.strip() for line in lines if line]

    coords: list[Coord] = [
        (int(num[0]), int(num[1]), int(num[2]))
        for line in lines
        if (num := line.split(","))
    ]

    network = DisjointSet(coords)
    adj_dist = [[0] * len(coords) for _ in range(len(coords))]

    # Calculate distances
    iter_len = sum(1 for _ in iterate(adj_dist))
    for row, col in tqdm(
        iterate(adj_dist), total=iter_len, desc="Calculating distances"
    ):
        adj_dist[row][col] = distance_sq(coords[row], coords[col])

    # Make connections
    for _ in trange(iterations, desc="Making connections"):
        min_row, min_col, min_dist = find_min_dist(adj_dist)

        if min_row < 0 or min_col < 0 or min_dist < 0:
            raise ValueError("Couldn't find any validation connections.")

        network.union(coords[min_row], coords[min_col])
        adj_dist[min_row][min_col] = -1
        # print(coords[min_row], coords[min_col], min_dist, len(network), sep="\t")

    # Count graph sizes
    parents = {}
    for m in network.members.keys():
        meta = network.find(m)
        parents[meta.parent] = meta.size

    sorted_sizes = sorted(list(parents.values()), reverse=True)
    best_sizes = sorted_sizes[:group_limit]

    ans_1 = 1
    for size in best_sizes:
        ans_1 *= size

    # Part 2
    # Continue making connections until there's only one circuit
    ans_2 = -1
    for _ in trange(iter_len - iterations, desc="Unifying connections"):
        min_row, min_col, min_dist = find_min_dist(adj_dist)

        if min_row < 0 or min_col < 0 or min_dist < 0:
            raise ValueError("Couldn't find any validation connections.")

        network.union(coords[min_row], coords[min_col])
        adj_dist[min_row][min_col] = -1
        # print(coords[min_row], coords[min_col], min_dist, len(network), sep="\t")

        if len(network) == 1:
            a = coords[min_row]
            b = coords[min_col]
            ans_2 = a[0] * b[0]
            break

    if len(network) != 1:
        raise ValueError(f"Expected only one circuit. Found {len(network)}")

    return ans_1, ans_2


if __name__ == "__main__":
    test_distance_sq()
    test_disjoint_set()

    with open("input-8.txt") as f:
        lines = f.readlines()
        ans = main(lines, iterations=1000, group_limit=3)
        print(f"Answer: {ans}")
