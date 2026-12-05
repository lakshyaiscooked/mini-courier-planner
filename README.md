# Mini-Courier Planner

An integrated Python project for the Design and Analysis of Algorithms (ETCCDA302) capstone at K.R. Mangalam University. It selects parcels for a capacity-limited vehicle, calculates road-network shortest paths, builds an approximate delivery tour, and measures algorithm runtimes on three dataset sizes.

## Contents

- [Features](#features)
- [Algorithms and complexity](#algorithms-and-complexity)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [Command-line options](#command-line-options)
- [Input data](#input-data)
- [Tests and benchmarks](#tests-and-benchmarks)
- [Results](#results)
- [Project files](#project-files)
- [Documentation](#documentation)
- [Assumptions and limitations](#assumptions-and-limitations)

## Features

- Sorts parcels by earliest deadline, then highest value, then parcel ID.
- Uses a full 0/1 Knapsack dynamic-programming table to select the maximum-value load within capacity.
- Represents roads as an undirected weighted adjacency list and implements heap-based Dijkstra directly.
- Feeds Dijkstra shortest-path distances into a Nearest Neighbor TSP approximation.
- Prints the selected load, graph, shortest-path legs, tour, route distance, and component timings.
- Includes small, medium, and large CSV fixtures, automated unit tests, reproducible benchmark scripts, and Matplotlib charts.

## Algorithms and complexity

| Algorithm | Purpose | Time | Space |
|---|---|---:|---:|
| Merge sort | Order parcels by deadline, value, and ID | O(n log n) best, average, and worst case | O(n) |
| 0/1 Knapsack DP | Maximize parcel value within integer capacity C | O(nC) | O(nC) full table |
| Dijkstra with adjacency list and binary min-heap | Find shortest paths from one source | O((V + E) log V) | O(V + E) per run |
| All-source Dijkstra | Precompute distances used by route planning | O(V(V + E) log V) | O(V²) retained distances |
| Nearest Neighbor | Choose a tour from precomputed distances for k stops | O(k²) | O(k) |

Knapsack is pseudo-polynomial in capacity. Nearest Neighbor is a heuristic and does not guarantee the optimal TSP tour. Route-distance preprocessing is measured and reported separately from the Nearest Neighbor selection work.

## Requirements

- Python 3.10 or newer.
- The application and unit tests use only the Python standard library.
- Matplotlib is optional and is needed only to regenerate the benchmark charts.

## Quick start

In Windows PowerShell, open the project folder and run:

```powershell
py -m courier_planner
```

This runs the small example with an 18 kg capacity, starting at `DEPOT`, and returning to the depot. The program reads the CSV files from `data/small/` by default.

Try the larger fixtures:

```powershell
py -m courier_planner --data .\data\medium --capacity 100
py -m courier_planner --data .\data\large --capacity 250
```

To finish the route at the final delivery instead of returning to the depot:

```powershell
py -m courier_planner --no-return
```

## Command-line options

| Option | Default | Description |
|---|---|---|
| `--data PATH` | `data/small` | Folder containing `parcels.csv`, `locations.csv`, and `roads.csv` |
| `--capacity N` | `18` | Vehicle capacity in integer weight units |
| `--depot ID` | `DEPOT` | Starting location ID |
| `--no-return` | Off | Do not append the depot as the final route stop |

For the exact options supported by the installed version, run `py -m courier_planner --help`.

## Input data

Each dataset folder contains three CSV files:

| File | Required columns |
|---|---|
| `parcels.csv` | `parcel_id,name,weight,value,deadline,destination_id` |
| `locations.csv` | `location_id,name` |
| `roads.csv` | `from_location,to_location,distance_km` |

Every parcel destination and road endpoint must match a location ID. The fixture generator uses fixed random seeds and creates connected road graphs. To recreate the fixtures:

```powershell
py scripts\generate_datasets.py
```

## Tests and benchmarks

Run the unit tests from the project root:

```powershell
py -m unittest discover -s tests -v
```

The tests cover sorting, Knapsack selection, shortest paths, disconnected graphs, duplicate destinations, invalid inputs, capacity edge cases, and integrated route planning.

To regenerate runtime measurements and charts, install the optional dependency and run the benchmark:

```powershell
py -m pip install -r requirements.txt
py scripts\benchmark.py
```

The benchmark measures five runs for each algorithm and fixture, then reports the median using `time.perf_counter`. It writes `charts/benchmark_results.csv`, `charts/parcel_algorithms.png`, and `charts/route_algorithms.png`. Results depend on the machine and Python build; they are observations, not theoretical complexity measurements.

## Results

The checked-in sample run selected five parcels totaling **18 kg** and value **142**. The route was `DEPOT → LOC_01 → LOC_04 → LOC_03 → LOC_02 → DEPOT`, with a total road distance of **41.0 km**. The full captured output is in [`evidence/demo_output_final.txt`](evidence/demo_output_final.txt).

Recorded benchmark medians in milliseconds:

| Fixture | Parcels | Locations | Merge sort | Knapsack | Dijkstra all sources | Nearest Neighbor | Overall planner |
|---|---:|---:|---:|---:|---:|---:|---:|
| Small | 8 | 6 | 0.016 | 0.048 | 0.045 | 0.006 | 0.144 |
| Medium | 40 | 20 | 0.114 | 1.347 | 0.736 | 0.041 | 2.318 |
| Large | 120 | 40 | 0.665 | 9.557 | 3.932 | 0.144 | 15.574 |

These are measured on CPython 3.14 in the development environment. Knapsack was the slowest individual component in the largest fixture; the overall time also includes all-source shortest paths and the other planning stages.

### Parcel algorithms

![Measured merge sort and Knapsack runtimes by parcel count](charts/parcel_algorithms.png)

### Route planning and overall runtime

![Measured graph and integrated planning runtimes by location count](charts/route_algorithms.png)

## Project files

```text
mini-courier-planner/
├── courier_planner/       # Algorithms, CSV validation, planner, and CLI
├── data/
│   ├── small/             # Quick demonstration dataset
│   ├── medium/            # Medium benchmark dataset
│   └── large/             # Large benchmark dataset
├── tests/                 # unittest suite
├── scripts/               # Fixture generation and runtime benchmark
├── charts/                # Measured CSV results and generated PNG charts
├── docs/                  # Project report
├── evidence/              # Captured CLI execution trace
├── requirements.txt       # Optional Matplotlib dependency for charts
└── README.md
```

## Documentation

- [Project report (PDF)](docs/project_report.pdf)
- [Editable report source (Markdown)](docs/project_report.md)
- [Measured benchmark data](charts/benchmark_results.csv)

## Assumptions and limitations

- Parcel weights, values, and capacity are integers; example weights are in kilograms.
- Roads are undirected, have nonnegative distances in kilometers, and duplicate edges keep the shortest distance.
- Deadlines affect parcel ordering; the model does not calculate arrival times or enforce delivery time windows.
- Multiple selected parcels for the same destination create one route stop.
- A selected destination that cannot be reached causes a clear planning error.
- The model represents one vehicle and one static trip. It does not model traffic, service duration, multiple vehicles, or exact TSP optimization.

## Academic use

This project is intended as a learning and demonstration aid. Review the implementation, add your name and enrollment number to the report, and prepare to explain the algorithms and modify the input data during the viva.
