"""Command line demonstration of the integrated courier planner."""
from __future__ import annotations

import argparse
from pathlib import Path

from .planner import load_data, plan


def main() -> None:
    parser = argparse.ArgumentParser(description="Plan a courier packing list and delivery route")
    parser.add_argument("--data", default=str(Path(__file__).resolve().parents[1] / "data" / "small"), help="directory containing parcels.csv, locations.csv, roads.csv")
    parser.add_argument("--capacity", type=int, default=18, help="vehicle capacity in weight units")
    parser.add_argument("--depot", default="DEPOT", help="starting location ID")
    parser.add_argument("--no-return", action="store_true", help="finish at the last delivery instead of returning to depot")
    args = parser.parse_args()
    parcels, locations, roads = load_data(args.data)
    result = plan(parcels, locations, roads, args.capacity, args.depot, not args.no_return)
    print("MINI-COURIER PLANNER")
    print(f"Input: {len(parcels)} parcels, {len(locations)} locations, {len(roads)} undirected roads")
    print("Sorted by deadline, then value:")
    for p in result["sorted"]:
        print(f"  {p['id']:>4}  deadline={p['deadline']:<10} value={p['value']:>3} weight={p['weight']:>2} destination={p['destination']}")
    print(f"\nSelected parcels (capacity {args.capacity}):")
    if result["selected"]:
        for p in result["selected"]:
            print(f"  {p['id']} {p['name']} ({p['weight']} kg, value {p['value']}) -> {p['destination']}")
    else:
        print("  (none)")
    print(f"Packing total: {result['total_weight']} kg; value {result['total_value']}")
    print(f"DP table dimensions: {len(result['dp'])} rows x {len(result['dp'][0])} capacity columns")
    print("\nWeighted adjacency list:")
    for node, neighbors in result["graph"].items():
        print(f"  {node}: " + ", ".join(f"{v}({w:g} km)" for v, w in neighbors.items()))
    print("\nDijkstra shortest paths used by the delivery tour:")
    for leg in result["paths"]:
        print(f"  {leg['from']} -> {leg['to']}: {' -> '.join(leg['path'])} ({leg['distance']:.1f} km)")
    print("\nNearest Neighbor tour:")
    print("  " + " -> ".join(result["route"]) if len(result["route"]) > 1 else f"  {args.depot} (no selected delivery stops)")
    print(f"Total road distance: {result['route_distance']:.1f} km")
    print("\nMeasured component times (single demonstration run):")
    for name, seconds in result["timings"].items():
        print(f"  {name}: {seconds * 1000:.3f} ms")


if __name__ == "__main__":
    main()
