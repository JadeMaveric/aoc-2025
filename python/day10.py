from tqdm import tqdm

SEQUENCE_LIMIT = 100


class Machine:
    def __init__(
        self,
        expected_lights: tuple[bool, ...],
        buttons: tuple[tuple[int, ...]],
        joltage: tuple[int, ...],
    ):
        self.expected_lights = expected_lights
        self.buttons = buttons
        self.joltage = joltage

    @classmethod
    def from_line(cls, line: str):
        lights = []
        buttons = []
        joltage = []

        for part in line.split(" "):
            if part[0] == "[" and part[-1] == "]":
                assert len(lights) == 0
                lights = [ch == "#" for ch in part[1:-1]]

            elif part[0] == "(" and part[-1] == ")":
                button = [int(n) for n in part[1:-1].split(",")]
                buttons.append(button)

            elif part[0] == "{" and part[-1] == "}":
                joltage = [int(n) for n in part[1:-1].split(",")]

            else:
                raise ValueError(f"Unknown format: {part}")

        return cls(
            expected_lights=tuple(lights),
            buttons=tuple(buttons),
            joltage=tuple(joltage),
        )

    def __str__(self):
        return " ".join(
            [
                f"[{''.join('#' if light else '.' for light in self.expected_lights)}]",
                *[str(tuple(x)) for x in self.buttons],
                f"{{{','.join(str(n) for n in self.joltage)}}}",
            ]
        )


def toggle_lights(
    lights: tuple[bool, ...], toggle_idx: list[int] | set[int] | tuple[int, ...]
) -> tuple[bool, ...]:
    return tuple(
        light if idx not in toggle_idx else not light
        for idx, light in enumerate(lights)
    )


def increment_joltage(
    joltage: tuple[int, ...], toggle_idx: list[int] | set[int] | tuple[int, ...]
) -> tuple[int, ...]:
    return tuple(j + (1 if idx in toggle_idx else 0) for idx, j in enumerate(joltage))


def is_joltage_exceeded(joltage_1: tuple[int, ...], joltage_2: tuple[int, ...]) -> bool:
    return any((j_1 > j_2 for j_1, j_2 in zip(joltage_1, joltage_2)))


def find_minimum_init_sequence(m: Machine):
    # TODO: Check if collections.deque gives any speed up
    # TODO: Check if using list[bits] (ie: int) instead of list[bool] is faster

    seen = set[tuple[bool, ...]]()
    queue = list[tuple[int, tuple[bool, ...]]]()
    lights = tuple(False for _ in m.expected_lights)
    nodes_checked = 0

    if lights == m.expected_lights:
        return 0

    seen.add(lights)
    queue.append((1, lights))

    while queue:
        depth, lights = queue.pop(0)

        for btn in m.buttons:
            next_lights = toggle_lights(lights, btn)
            nodes_checked += 1

            if next_lights == m.expected_lights:
                print("Nodes checked (part 1): ", nodes_checked)
                return depth

            if next_lights in seen:
                continue

            seen.add(next_lights)
            queue.append((depth + 1, next_lights))

    raise AssertionError("Could not find any sequence of lights to initialise machine")


def find_minimum_joltage_sequence(m: Machine):
    seen = set[tuple[int, ...]]()
    queue = list[tuple[int, tuple[int, ...]]]()
    joltage = tuple(0 for _ in m.joltage)
    nodes_checked = 0

    if joltage == m.joltage:
        return 0

    seen.add(joltage)
    queue.append((1, joltage))

    while queue:
        depth, joltage = queue.pop(0)

        for btn in m.buttons:
            next_joltage = increment_joltage(joltage, btn)
            nodes_checked += 1

            if next_joltage == m.joltage:
                print("Nodes checked (part 2): ", nodes_checked)
                return depth

            if is_joltage_exceeded(joltage, m.joltage):
                continue

            if next_joltage in seen:
                continue

            seen.add(next_joltage)
            queue.append((depth + 1, next_joltage))
            # print(len(queue), (joltage, 2) next_joltage)

        # if len(queue) > 10:
        #     break

    raise AssertionError("Count not find any sequence to achieve desired joltage")


def solve(lines: list[str]):
    machines = [Machine.from_line(line.strip()) for line in lines]

    # machines = [machines[0]]

    acc = 0
    acc_2 = 0

    for m in tqdm(machines):
        acc += find_minimum_init_sequence(m)
        acc_2 += find_minimum_joltage_sequence(m)

    return acc, acc_2


def main(filename):
    with open(filename) as f:
        lines = f.readlines()
        ans = solve(lines)
        print(f"Answer: {ans}")


def test_toggle_lights():
    test_cases = [
        ("simple", (0, 1, 1, 0), (2,), (0, 1, 0, 0)),
        ("none toggled", (0, 1, 1, 0), [], (0, 1, 1, 0)),
        ("all toggled", (0, 1, 1, 0), [0, 1, 2, 3], (1, 0, 0, 1)),
    ]

    for test_name, _lights, toggle_idx, _expected in test_cases:
        lights = tuple(bool(i) for i in _lights)
        expected = tuple(bool(i) for i in _expected)
        try:
            actual = toggle_lights(lights=lights, toggle_idx=toggle_idx)
            assert actual == expected, f"Expected {expected}, got {actual}"
        except Exception as e:
            print(f"FAILED: {test_name}")
            print(f"toggle_lights({lights=}, {toggle_lights=})")
            print(repr(e))
            exit(1)


def test_increment_joltage():
    test_cases = [
        ("simple", (0, 0, 0, 0), (1, 3), (0, 1, 0, 1)),
        ("none toggled", (0, 0, 0, 0), [3], (0, 0, 0, 1)),
        ("all toggled", (0, 0, 0, 0), [0, 1, 2, 3], (1, 1, 1, 1)),
    ]

    for test_name, joltage, toggle_idx, expected in test_cases:
        try:
            actual = increment_joltage(joltage, toggle_idx)
            assert actual == expected, f"Expected {expected}, got {actual}"
        except Exception as e:
            print(f"FAILED: {test_name}")
            print(f"increment_joltage({joltage}, {toggle_idx})")
            print(repr(e))
            exit(1)


def test_is_joltage_exceeded():
    test_cases = [
        ("all less", (0, 0, 0, 0), (1, 1, 1, 1), False),
        ("all more", (1, 1, 1, 1), (0, 0, 0, 3), True),
        ("mixed less", (1, 3, 2, 1), [1, 3, 1, 4], True),
        ("mixed more", (1, 2, 1, 1), (1, 2, 1, 6), False),
    ]

    for test_name, joltage_1, joltage_2, expected in test_cases:
        try:
            actual = is_joltage_exceeded(joltage_1, joltage_2)
            assert actual == expected, f"Expected {expected}, got {actual}"
        except Exception as e:
            print(f"FAILED: {test_name}")
            print(f"is_joltage_exceeded({joltage_1}, {joltage_2})")
            print(repr(e))
            exit(1)


if __name__ == "__main__":
    test_toggle_lights()
    test_increment_joltage()
    test_is_joltage_exceeded()
    print("All tests passed!")

    main("input-10.txt")
