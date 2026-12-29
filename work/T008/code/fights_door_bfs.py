"""T008 fights piece: fewest doors from the town entrance to each dungeon node.

Read-only. Reads floor1_map_16.json (the live floor) and prints, for each node,
the fewest doors on a route from town_entrance, counting every edge as one door.
A second number counts only plain doors (secret, locked and stuck excluded),
so a route that needs a search, a lock or a break is visible.
"""
import json
import sys
from collections import deque

PATH = sys.argv[1]
with open(PATH, encoding="utf-8") as f:
    data = json.load(f)

nodes = [n["id"] for n in data.get("nodes", [])]
edges = data.get("edges", [])


def bfs(start, allowed):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for e in edges:
            if not allowed(e):
                continue
            if e["from"] == cur:
                nxt = e["to"]
            elif e["to"] == cur:
                nxt = e["from"]
            else:
                continue
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                queue.append(nxt)
    return dist


all_doors = bfs("town_entrance", lambda e: True)
plain_only = bfs("town_entrance", lambda e: e.get("door", "plain") == "plain")

print("edges:", len(edges), "nodes:", len(nodes))
for n in nodes:
    a = all_doors.get(n, "unreached")
    p = plain_only.get(n, "unreached")
    print("%-22s all_doors=%-10s plain_only=%s" % (n, a, p))
