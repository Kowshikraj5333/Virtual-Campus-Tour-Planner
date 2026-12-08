"""Dijkstra's shortest path algorithm using an adjacency list and heapq."""
import heapq


def build_graph(data):
    """Turn the JSON data into an adjacency list.

    graph = {"gate": [("admin", 120, True), ...], ...}
    Paths are two-way, so each one is added in both directions.
    """
    graph = {loc["id"]: [] for loc in data["locations"]}
    for p in data["paths"]:
        graph[p["from"]].append((p["to"], p["distance"], p["accessible"]))
        graph[p["to"]].append((p["from"], p["distance"], p["accessible"]))
    return graph


def dijkstra(graph, start, end, accessible_only=False):
    """Return (path, total_distance), or (None, None) if no route exists."""
    distance = {node: float("inf") for node in graph}   # best known distance
    previous = {node: None for node in graph}           # where we came from
    distance[start] = 0
    queue = [(0, start)]                                # (distance, node) min-heap

    while queue:
        dist, node = heapq.heappop(queue)
        if dist > distance[node]:        # stale entry, a shorter way was found
            continue
        if node == end:                  # shortest path to destination is final
            break
        for neighbour, length, accessible in graph[node]:
            if accessible_only and not accessible:
                continue                 # skip paths with stairs, steep ramps, etc.
            new_dist = dist + length
            if new_dist < distance[neighbour]:
                distance[neighbour] = new_dist
                previous[neighbour] = node
                heapq.heappush(queue, (new_dist, neighbour))

    if distance[end] == float("inf"):
        return None, None

    path, node = [], end                 # walk backwards to rebuild the path
    while node is not None:
        path.append(node)
        node = previous[node]
    return path[::-1], distance[end]
