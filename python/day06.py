#!/usr/bin/env python


def main_1(lines: list[str]) -> int:
    ops = lines[-1].split()
    acc = [0] * len(ops)

    for line in lines[:-1]:
        nums = [int(n) for n in line.split()]

        for idx, num in enumerate(nums):
            if not acc[idx]:
                acc[idx] = num
                continue

            if ops[idx] == "+":
                acc[idx] += num
            elif ops[idx] == "*":
                acc[idx] *= num
            else:
                raise ValueError(f"Unknown op: {ops[idx]}")

    return sum(acc)


def transpose(lines: list[str]) -> list[str]:
    return ["".join(column) for column in zip(*lines)]


def main_2(lines: list[str]) -> int:
    ops = lines[-1].split()

    lines = transpose(lines[:-1])

    idx = 0
    acc = [0] * len(ops)
    for row in lines:
        if row.isspace():
            idx += 1
            continue

        num = int(row)

        if not acc[idx]:
            acc[idx] = num
            continue

        if ops[idx] == "+":
            acc[idx] += num
        elif ops[idx] == "*":
            acc[idx] *= num
        else:
            raise ValueError(f"Unknown op: {ops[idx]}")

    return sum(acc)


def main(lines: list[str]) -> tuple[int, int]:
    return (main_1(lines), main_2(lines))


if __name__ == "__main__":
    with open("input-6.txt") as file:
        lines = file.readlines()
        ans = main(lines)
        print(f"Answer: {ans}")
