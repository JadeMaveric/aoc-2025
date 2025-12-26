from enum import StrEnum

from tqdm import tqdm

Coord = tuple[int, int]


class Tile(StrEnum):
    PLAIN = "."
    RED = "#"


def area(a: Coord, b: Coord):
    x1, y1 = a
    x2, y2 = b
    return (abs(x2 - x1) + 1) * (abs(y2 - y1) + 1)


def print_grid(red_tiles: list[Coord]):
    for row in range(13):
        for col in range(13):
            if (row, col) in red_tiles:
                print(Tile.RED, end="")
            else:
                print(Tile.PLAIN, end="")
        print("")


def is_valid(vertices: list[Coord], a: Coord, b: Coord):
    """Returns True if the rect formed by a & b lines within vertices"""
    pass


def iterate(nums: list[Coord]):
    for row in range(len(nums)):
        for col in range(row + 1, len(nums)):
            yield (row, col)


def main(lines: list[str]):
    red_tiles: list[Coord] = [
        (int(num[1]), int(num[0])) for line in lines if (num := line.split(","))
    ]

    max_area = 0
    max_valid_area = 0

    iter_len = (len(red_tiles) ** 2 - len(red_tiles)) // 2
    for i, j in tqdm(iterate(red_tiles), total=iter_len):
        a = red_tiles[i]
        b = red_tiles[j]
        curr_area = area(a, b)

        max_area = max(max_area, curr_area)

        if curr_area < max_valid_area:
            if is_valid(red_tiles, a, b):
                max_valid_area = curr_area

    return max_area, max_valid_area


if __name__ == "__main__":
    with open("input-9.txt") as f:
        lines = f.readlines()
        ans = main(lines)
        print(f"Answer: {ans}")
