#!/usr/bin/env python


def is_invalid_part1(product_id: str) -> bool:
    # An invalid id is made up of a sequence repeated twice

    if len(product_id) % 2 == 1:
        return False

    left = product_id[: len(product_id) // 2]
    right = product_id[len(product_id) // 2 :]

    return left == right


def chunkify(sequence: str, size: int):
    for start_idx in range(0, len(sequence), size):
        yield sequence[start_idx : start_idx + size]


def is_invalid(product_id: str) -> bool:
    # An invalid id is made up of a sequence repeated at least twice

    max_seq_length = len(product_id) // 2

    for seq_len in range(1, max_seq_length + 1):
        chunks = chunkify(product_id, seq_len)
        ref = next(chunks)
        if all(chunk == ref for chunk in chunks):
            return True

    return False


def main(line: str):
    acc = 0

    for r in line.split(","):
        a, b = r.split("-")
        # print(r)
        for num in range(int(a), int(b) + 1):
            if is_invalid(str(num)):
                # print("", "=>", num, sep="\t")
                acc += num

    return acc


TESTS = [
    ("valid id", "1234", False),
    ("invalid id", "1212", True),
    # Part 2
    ("multiple repeats", "121212", True),
    ("single digit repeat", "111111", True),
    ("single digit repeat", "111", True),
    ("single digit valid", "111211", False),
    ("multi digit repeat", "824824824", True),
]


def run_test(test_name: str, product_id: str, out_invalid: bool):
    validity = is_invalid(product_id)
    try:
        assert validity == out_invalid, f"{validity=}. Expected {out_invalid}"
    except AssertionError as e:
        print(f"FAILED: {test_name}")
        print(f"rotate({product_id=})")
        print(e)
        exit(1)


if __name__ == "__main__":
    for test_case in TESTS:
        run_test(*test_case)

    with open("input-2.txt") as file:
        line = file.readline()
        ans = main(line)
        print(f"Answer: {ans}")
