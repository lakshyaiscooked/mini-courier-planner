"""Explicit DAA implementations used by Mini-Courier Planner."""
from __future__ import annotations

import heapq
from math import inf
from typing import Iterable


def merge_sort_parcels(parcels: Iterable[dict]) -> list[dict]:
    """Stable merge sort by earliest deadline, then descending priority."""
    items = list(parcels)
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left, right = merge_sort_parcels(items[:mid]), merge_sort_parcels(items[mid:])
    merged, i, j = [], 0, 0
    key = lambda p: (p["deadline"], -p["value"], p["id"])
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    return merged + left[i:] + right[j:]


def knapsack_01(parcels: list[dict], capacity: int) -> tuple[list[dict], int, list[list[int]]]:
    """Return optimal parcel selection, value, and full DP table (integer weights)."""
    if capacity < 0:
        raise ValueError("Capacity cannot be negative")
    if any(p["weight"] <= 0 or p["value"] < 0 for p in parcels):
        raise ValueError("Parcel weights must be positive and values nonnegative")
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i, p in enumerate(parcels, 1):
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]
            if p["weight"] <= c:
                dp[i][c] = max(dp[i][c], p["value"] + dp[i - 1][c - p["weight"]])
    chosen, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(parcels[i - 1]); c -= parcels[i - 1]["weight"]
    chosen.reverse()
    return chosen, dp[n][capacity], dp


def dijkstra(graph: dict[str, dict[str, float]], source: str) -> tuple[dict[str, float], dict[str, str | None]]:
    """Heap-based Dijkstra for nonnegative adjacency-list edge weights."""
    if source not in graph:
        raise ValueError(f"Unknown source location: {source}")
    distances = {node: inf for node in graph}; previous = {node: None for node in graph}
    distances[source] = 0.0
    queue = [(0.0, source)]
    while queue:
        distance, node = heapq.heappop(queue)
        if distance != distances[node]:
            continue
        for neighbor, weight in graph[node].items():
            if weight < 0:
                raise ValueError("Dijkstra requires nonnegative road distances")
            candidate = distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor], previous[neighbor] = candidate, node
                heapq.heappush(queue, (candidate, neighbor))
    return distances, previous


def reconstruct_path(previous: dict[str, str | None], source: str, target: str) -> list[str]:
    if target not in previous:
        return []
    path, node = [], target
    while node is not None:
        path.append(node)
        if node == source:
            return list(reversed(path))
        node = previous[node]
    return []


def nearest_neighbor_tour(distances: dict[str, dict[str, float]], start: str,
                        destinations: Iterable[str], return_to_start: bool = True) -> tuple[list[str], float]:
    """Nearest unvisited destination using all-pairs shortest-path distances."""
    remaining = set(destinations) - {start}
    if start not in distances:
        raise ValueError(f"Unknown start location: {start}")
    route, current, total = [start], start, 0.0
    while remaining:
        reachable = [(distances[current].get(node, inf), node) for node in remaining]
        cost, nxt = min(reachable)
        if cost == inf:
            raise ValueError(f"Unreachable destinations from {current}: {sorted(remaining)}")
        total += cost; route.append(nxt); remaining.remove(nxt); current = nxt
    if return_to_start and current != start:
        cost = distances[current].get(start, inf)
        if cost == inf:
            raise ValueError(f"Cannot return to depot {start} from {current}")
        total += cost; route.append(start)
    return route, total

