#!/usr/bin/env python


Range = tuple[int, int]


def is_fresh(fresh_ranges: list[Range], ingredient_id: int) -> bool:
    for min_id, max_id in fresh_ranges:
        if min_id <= ingredient_id <= max_id:
            return True

    return False


def normalize_ranges(fresh_ranges: list[Range]) -> list[Range]:
    if not fresh_ranges:
        return []

    sorted_ranges = sorted(fresh_ranges, key=lambda r: r[0])

    combined_ranges = []

    for i in range(len(sorted_ranges)):
        curr_min, curr_max = sorted_ranges[i]

        if not combined_ranges:
            combined_ranges.append((curr_min, curr_max))
            continue

        prev_min, prev_max = combined_ranges[-1]

        # Combined overlapping & consecutive ranges
        # +1 to handle the consecutive case: (5-10),(11-15) = (5,15)
        if (prev_max + 1) >= curr_min:
            combined_ranges[-1] = (prev_min, max(prev_max, curr_max))
        else:
            combined_ranges.append((curr_min, curr_max))

    return combined_ranges


def main(lines: list[str]) -> tuple[int, int]:
    fresh_ranges: list[Range] = []
    ingredient_ids: list[int] = []
    parse_step = "fresh_ranges"

    for line in lines:
        if not line:
            parse_step = "ingredient_ids"
            continue

        if parse_step == "fresh_ranges":
            min_id, max_id = [int(n) for n in line.split("-")]
            fresh_ranges.append((min_id, max_id))
        elif parse_step == "ingredient_ids":
            ingredient_ids.append(int(line))
        else:
            raise ValueError(f"Unknown parse step `{parse_step}`")

    fresh_ranges = normalize_ranges(fresh_ranges)

    # Part 1

    acc = 0

    for ingredient_id in ingredient_ids:
        acc += is_fresh(fresh_ranges, ingredient_id)

    # Part 2
    # +1 cause inclusive. ie: (1-3) => (3 - 1) + 1
    total = sum((max_id - min_id + 1 for min_id, max_id in fresh_ranges))

    return acc, total


TESTS = [
    # (test_name, grid, coord, expected_count)
    ("not fresh", [(10, 15), (12, 18)], 5, False),
    ("fresh", [(10, 15), (12, 18)], 17, True),
]

TEST_2 = [
    ("no combined", [(3, 10), (12, 15)], [(3, 10), (12, 15)]),
    ("overlapping", [(9, 15), (3, 10)], [(3, 15)]),
    ("consecutive", [(3, 10), (11, 15)], [(3, 15)]),
    ("multiple", [(3, 10), (11, 15), (14, 20)], [(3, 20)]),
    ("mix", [(1, 2), (3, 10), (12, 15), (14, 20)], [(1, 10), (12, 20)]),
    ("inclusive", [(5, 9), (2, 12)], [(2, 12)]),
]


def run_test(
    test_name: str, fresh_ranges: list[Range], ingredient_id: int, excepted: bool
):
    try:
        actual = is_fresh(fresh_ranges, ingredient_id)
        assert actual == excepted, f"{actual=}. {excepted=}"
    except Exception as e:
        print(f"FAILED: {test_name}")
        print(f"is_fresh({fresh_ranges}, {ingredient_id})")
        print(repr(e))
        exit(1)


def run_test_2(test_name: str, fresh_ranges: list[Range], excepted: list[Range]):
    try:
        actual = normalize_ranges(fresh_ranges)
        assert actual == excepted, f"{actual=}. {excepted=}"
    except Exception as e:
        print(f"FAILED: {test_name}")
        print(f"normalize_ranges({fresh_ranges})")
        print(repr(e))
        exit(1)


if __name__ == "__main__":
    for test_case in TESTS:
        run_test(*test_case)
    for test_case in TEST_2:
        run_test_2(*test_case)

    with open("input-5.txt") as file:
        lines = [line.strip() for line in file.readlines()]
        ans = main(lines)
        print(f"Answer: {ans}")
