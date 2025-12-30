from pulp import Optional

Graph = dict[str, dict[str, bool]]


def build_graph(lines: list[str]):
    g = Graph()

    for line in lines:
        try:
            src, dests = line.split(":")
        except ValueError:
            continue
        src_node = g.setdefault(src, {})

        for dest in dests.split():
            src_node[dest] = True

    return g


def is_connected(graph: Graph, src: str, dest: str) -> bool:
    return graph.setdefault(src, {}).get(dest, False)


def get_next(graph: Graph, node: str) -> list[str]:
    return list(graph.setdefault(node, {}).keys())


ReturnVal = tuple[int, dict[tuple[str, ...], int]]


def count_paths(
    graph: Graph,
    src: str,
    dest: str,
    essential: Optional[set[str]] = None,
    memo: Optional[dict[str, ReturnVal]] = None,
) -> ReturnVal:
    if memo is None:
        memo = {}
    if essential is None:
        essential = set()

    if src in memo:
        return memo[src]

    next_nodes = get_next(graph, src)

    if src in essential:
        seen = {src}
    else:
        seen = set()

    if not next_nodes:
        memo[src] = 0, {tuple(seen): 0}

    elif dest in next_nodes:
        # print("Dest found!", src, dest)
        memo[src] = 1, {tuple(seen): 1}

    else:
        num_paths = 0
        seen_paths = {}

        for n in next_nodes:
            ans_paths, ans_seen = count_paths(graph, n, dest, essential, memo)
            num_paths += ans_paths

            for k, v in ans_seen.items():
                key = tuple(seen.union(k))
                if key in seen_paths:
                    seen_paths[key] += v
                else:
                    seen_paths[key] = v

        memo[src] = num_paths, seen_paths

    return memo[src]


def solve(lines: list[str]):
    g = build_graph(lines)

    part1 = count_paths(g, "svr", "out")[0]
    part2 = count_paths(g, "svr", "out", {"dac", "fft"})[1][("dac", "fft")]

    return part1, part2


def main(filename):
    with open(filename) as f:
        lines = f.readlines()
        ans = solve(lines)
        print(f"Answer: {ans}")


if __name__ == "__main__":
    main("input-11.txt")
    # main("test-11.txt")
    # main("test-11b.txt")
