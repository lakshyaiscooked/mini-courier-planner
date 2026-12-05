"""CSV loading, validation, and integrated courier planning workflow."""
from __future__ import annotations

import csv
from pathlib import Path
from time import perf_counter

from .algorithms import dijkstra, knapsack_01, merge_sort_parcels, nearest_neighbor_tour, reconstruct_path


def read_csv(path: str | Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def load_data(data_dir: str | Path) -> tuple[list[dict], dict[str, str], list[dict]]:
    root = Path(data_dir)
    parcels = [{"id": r["parcel_id"], "name": r["name"], "weight": int(r["weight"]),
                "value": int(r["value"]), "deadline": r["deadline"], "destination": r["destination_id"]}
                for r in read_csv(root / "parcels.csv")]
    locations = {r["location_id"]: r["name"] for r in read_csv(root / "locations.csv")}
    roads = [{"from": r["from_location"], "to": r["to_location"], "distance": float(r["distance_km"])}
            for r in read_csv(root / "roads.csv")]
    validate_data(parcels, locations, roads)
    return parcels, locations, roads


def validate_data(parcels: list[dict], locations: dict[str, str], roads: list[dict]) -> None:
    if not locations:
        raise ValueError("At least one delivery point is required")
    ids = [p["id"] for p in parcels]
    if len(ids) != len(set(ids)):
        raise ValueError("Parcel IDs must be unique")
    for p in parcels:
        if p["destination"] not in locations:
            raise ValueError(f"Parcel {p['id']} has invalid destination {p['destination']}")
        if p["weight"] <= 0 or p["value"] < 0:
            raise ValueError(f"Parcel {p['id']} must have positive weight and nonnegative value")
    for road in roads:
        if road["from"] not in locations or road["to"] not in locations:
            raise ValueError(f"Road references unknown location: {road}")
        if road["distance"] < 0:
            raise ValueError("Road distances cannot be negative")


def build_graph(locations: dict[str, str], roads: list[dict]) -> dict[str, dict[str, float]]:
    graph = {node: {} for node in locations}
    for road in roads:
        a, b, w = road["from"], road["to"], road["distance"]
        graph[a][b] = min(graph[a].get(b, float("inf")), w)
        graph[b][a] = min(graph[b].get(a, float("inf")), w)
    return graph


def plan(parcels: list[dict], locations: dict[str, str], roads: list[dict], capacity: int,
        depot: str, return_to_depot: bool = True) -> dict:
    if capacity < 0:
        raise ValueError("Capacity cannot be negative")
    if depot not in locations:
        raise ValueError(f"Unknown depot {depot}")
    validate_data(parcels, locations, roads)
    timings = {}
    t = perf_counter(); sorted_parcels = merge_sort_parcels(parcels); timings["sorting"] = perf_counter() - t
    t = perf_counter(); selected, value, dp = knapsack_01(sorted_parcels, capacity); timings["knapsack"] = perf_counter() - t
    graph = build_graph(locations, roads)
    t = perf_counter()
    all_distances, all_previous = {}, {}
    for source in graph:
        all_distances[source], all_previous[source] = dijkstra(graph, source)
    timings["dijkstra_all_pairs"] = perf_counter() - t
    destinations = sorted({p["destination"] for p in selected if p["destination"] != depot})
    t = perf_counter()
    route, route_distance = nearest_neighbor_tour(all_distances, depot, destinations, return_to_depot)
    timings["nearest_neighbor"] = perf_counter() - t
    paths = []
    for a, b in zip(route, route[1:]):
        paths.append({"from": a, "to": b, "path": reconstruct_path(all_previous[a], a, b), "distance": all_distances[a][b]})
    return {"sorted": sorted_parcels, "selected": selected, "total_weight": sum(p["weight"] for p in selected),
            "total_value": value, "dp": dp, "graph": graph, "route": route,
            "route_distance": route_distance, "paths": paths, "timings": timings}

