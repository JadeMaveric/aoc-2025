#!/usr/bin/env python


def sign(num: int) -> int:
    if num < 0:
        return -1
    else:
        return 1


def rotate(cursor: int, offset: int, limit=100):
    """
    Returns: tuple[cursor, clicked, full_clicks]
    """
    full_clicks = 0  # clicks due to a full rotation
    clicked = cursor != 0  # clicks due to a partial rotation

    if abs(offset) >= limit:
        full_clicks = abs(offset) // limit
        abs_offset = abs(offset) - limit * full_clicks
        offset = sign(offset) * abs_offset

    cursor = cursor + offset

    clicked = clicked and (cursor < 0 or cursor > 100)

    cursor = cursor % limit

    return cursor, clicked, full_clicks


def sideA(lines: list[str]):
    parsed = [int(line.replace("L", "-").replace("R", "+")) for line in lines]

    acc = 50
    ans = 0

    for num in parsed:
        acc, clicked, full_clicks = rotate(acc, num)

        print(
            num,
            "=>",
            acc,
            "clicked" if clicked else "",
            f"{full_clicks=}" if full_clicks else "",
            sep="\t",
        )

        ans += acc == 0
        ans += clicked
        ans += full_clicks

    return ans


TESTS = [
    (50, -60, 90, True, 0, "partial rotation - left click"),
    (50, 60, 10, True, 0, "partial rotation - right click"),
    (50, -100, 50, False, 1, "full rotation - left click"),
    (50, 100, 50, False, 1, "full rotation - right click"),
    (68, -350, 18, False, 3, "full rotation - multiple clicks"),
]


def run_test(
    in_cursor: int,
    in_offset: int,
    out_cursor: int,
    out_clicked: bool,
    out_full_clicks: int,
    test_name: str,
):
    cursor, clicked, full_clicks = rotate(in_cursor, in_offset)
    try:
        assert cursor == out_cursor, f"{cursor=}. Expected {out_cursor}"
        assert clicked is out_clicked, f"{clicked=}. Expected {out_clicked}"
        assert full_clicks == out_full_clicks, (
            f"{full_clicks=}. Expected {out_full_clicks}"
        )
    except AssertionError as e:
        print(f"FAILED: {test_name}")
        print(f"rotate({in_cursor=}, {in_offset=})")
        print(e)
        exit(1)


if __name__ == "__main__":
    for test_case in TESTS:
        run_test(*test_case)

    with open("input-1.txt") as file:
        lines = file.readlines()
        ans = sideA(lines)
        print(f"Answer: {ans}")
