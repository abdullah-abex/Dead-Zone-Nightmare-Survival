import heapq
from collections import deque


# ==============================
# MOVEMENT DIRECTIONS
# ==============================

D = [
    (0, -1),
    (0, 1),
    (-1, 0),
    (1, 0)
]


# ==============================
# HELPER FUNCTIONS
# ==============================

def valid(g, c):
    x, y = c
    return 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] == 0


def ns(g, c):
    x, y = c

    for dx, dy in D:
        n = (x + dx, y + dy)

        if valid(g, n):
            yield n


def rebuild(p, g):
    out = []

    while g in p:
        out.append(g)
        g = p[g]

    return out[::-1]


def h(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# ==============================
# BREADTH-FIRST SEARCH (BFS)
# ==============================

def bfs(g, s, t):
    if not valid(g, s) or not valid(g, t):
        return []

    q = deque([s])
    p = {s: None}

    while q:
        c = q.popleft()

        if c == t:
            return rebuild(p, t)

        for n in ns(g, c):
            if n not in p:
                p[n] = c
                q.append(n)

    return []


# ==============================
# DEPTH-FIRST SEARCH (DFS)
# ==============================

def dfs(g, s, t):
    if not valid(g, s) or not valid(g, t):
        return []

    q = [s]
    p = {s: None}

    while q:
        c = q.pop()

        if c == t:
            return rebuild(p, t)

        for n in ns(g, c):
            if n not in p:
                p[n] = c
                q.append(n)

    return []


# ==============================
# A* SEARCH
# ==============================

def astar(g, s, t):
    if not valid(g, s) or not valid(g, t):
        return []

    q = [(0, 0, s)]
    p = {s: None}
    cost = {s: 0}
    i = 0

    while q:
        _, _, c = heapq.heappop(q)

        if c == t:
            return rebuild(p, t)

        for n in ns(g, c):
            nc = cost[c] + 1

            if nc < cost.get(n, 10**9):
                cost[n] = nc
                p[n] = c
                i += 1

                heapq.heappush(q, (nc + h(n, t), i, n))

    return []


# ==============================
# HILL CLIMBING
# ==============================

def hill_climbing(g, s, t, max_steps=500):
    if not valid(g, s) or not valid(g, t):
        return []

    c = s
    path = [c]
    seen = {c}

    for _ in range(max_steps):
        if c == t:
            return path

        choices = [n for n in ns(g, c) if n not in seen]

        if not choices:
            return []

        n = min(choices, key=lambda z: h(z, t))

        if h(n, t) >= h(c, t):
            return []

        c = n
        path.append(c)
        seen.add(c)

    return path if c == t else []