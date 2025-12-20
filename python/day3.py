#!/usr/bin/env python


def max_joltage(bank: str, count=2) -> int:
    digits = []
    start = 0

    for end in range(len(bank) + 1 - count, len(bank) + 1):
        # print(f"`{bank}`[{start}:{end}]", bank[start:end])
        d = max(s for s in bank[start:end])
        digits.append(d)

        if end != 0:
            start = bank.index(d, start) + 1

    return int("".join(digits))


def main(lines: list[str]):
    acc = 0

    for bank in lines:
        val = max_joltage(bank.strip(), 12)
        acc += val
        # print(bank, val, acc)

    return acc


TESTS = [
    ("basic", "12345", 2, 45),
    ("eg-1", "987654321111111", 2, 98),
    ("eg-2", "811111111111119", 2, 89),
    ("eg-3", "234234234234278", 2, 78),
    ("eg-4", "818181911112111", 2, 92),
    ("eg2-1", "987654321111111", 12, 987654321111),
    ("eg2-2", "811111111111119", 12, 811111111119),
    ("eg2-3", "234234234234278", 12, 434234234278),
    ("eg2-4", "818181911112111", 12, 888911112111),
]


def run_test(test_name: str, bank: str, count: int, out_joltage: int):
    joltage = max_joltage(bank, count)
    try:
        assert joltage == out_joltage, f"{joltage=}. Expected {out_joltage}"
    except AssertionError as e:
        print(f"FAILED: {test_name}")
        print(f"max_joltage({bank=}, {count=})")
        print(e)
        exit(1)


if __name__ == "__main__":
    for test_case in TESTS:
        run_test(*test_case)

    with open("input-3.txt") as file:
        lines = file.readlines()
        ans = main(lines)
        print(f"Answer: {ans}")
