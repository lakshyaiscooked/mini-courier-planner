"""Generate deterministic, connected sample datasets for benchmark sizes."""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data"


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def make(size, parcel_count, location_count, seed):
    rng = random.Random(seed)
    folder = ROOT / size; folder.mkdir(parents=True, exist_ok=True)
    location_ids = ["DEPOT"] + [f"LOC_{i:02d}" for i in range(1, location_count)]
    write(folder / "locations.csv", [{"location_id": x, "name": "Central Depot" if x == "DEPOT" else f"Delivery Point {x[4:]}"} for x in location_ids])
    parcels = []
    deadlines = ["2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08"]
    for i in range(parcel_count):
        parcels.append({"parcel_id": f"P{i+1:03d}", "name": f"Parcel {i+1:03d}", "weight": rng.randint(1, 10),
                        "value": rng.randint(8, 55), "deadline": rng.choice(deadlines),
                        "destination_id": rng.choice(location_ids[1:])})
    write(folder / "parcels.csv", parcels)
    roads = {}
    # A cycle guarantees connectivity; deterministic extra chords represent alternate roads.
    for i, a in enumerate(location_ids):
        b = location_ids[(i + 1) % len(location_ids)]
        pair = tuple(sorted((a, b))); roads[pair] = rng.randint(2, 12)
    for i, a in enumerate(location_ids):
        for step in (2, 4):
            b = location_ids[(i + step) % len(location_ids)]
            if a != b:
                pair = tuple(sorted((a, b))); roads.setdefault(pair, rng.randint(3, 16))
    write(folder / "roads.csv", [{"from_location": a, "to_location": b, "distance_km": d} for (a, b), d in sorted(roads.items())])


if __name__ == "__main__":
    make("small", 8, 6, 17)
    make("medium", 40, 20, 29)
    make("large", 120, 40, 41)
