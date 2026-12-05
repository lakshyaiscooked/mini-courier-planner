# Mini-Courier Planner Project Report

**Design and Analysis of Algorithms (ETCCDA302)**  
K.R. Mangalam University, Gurugram, Haryana  
Programme: B.Tech CSE and Specializations  
Faculty: Dr. Shweta Agarwal  
Student name and enrollment number: complete before submission

## Abstract

Mini-Courier Planner integrates four Design and Analysis of Algorithms techniques in one repeatable Python application. It sorts parcels by deadline and value, uses a 0/1 Knapsack dynamic-programming table to select a high-value load within capacity, computes graph shortest paths with heap-based Dijkstra, and applies Nearest Neighbor to choose an approximate depot tour. CSV datasets are validated, algorithm stages are timed, and benchmark results are plotted from repeated measurements. The sample run selected five parcels within an 18 kg capacity and generated a 41.0 km tour. The project is a learning prototype: it does not model delivery time windows or claim an optimal TSP tour.

## 1. Problem, objectives, and scope

The assignment asks for an integrated prototype that prioritizes parcels, packs a vehicle, routes among delivery points, and compares algorithm runtimes. The application accepts three related CSV files plus a capacity and depot. It outputs a selected parcel subset and a route visiting each distinct selected destination.

Objectives are to (1) implement and explain the four assessed algorithms, (2) validate the relationships among input files, (3) expose intermediate and final outputs for demonstration, and (4) collect repeatable measurements on three data sizes. This is a single-trip, single-vehicle, static-road model.

## 2. System design and assumptions

The workflow is: load and validate CSV files; merge-sort all parcels by deadline, then descending value and parcel ID; solve 0/1 Knapsack using the sorted order; collect distinct selected destinations; build an undirected adjacency list; run Dijkstra from every location to build shortest-path distances and predecessors; use these distances in Nearest Neighbor; then report route paths, distance, and timings.

Road weights are nonnegative kilometers. Vehicle capacity and parcel weights are integer kilograms in the examples. Parcel values are integer importance scores. Dates order the parcel listing but are not interpreted as deadline feasibility constraints. `DEPOT` is the start. By default, the route returns to `DEPOT`; `--no-return` omits the final leg. Multiple selected parcels at one destination create one stop. A disconnected graph is permitted in input, but the tour reports an error if a selected destination is unreachable. The sample network is undirected and connected.

### Architecture and data flow

```text
parcels.csv ──> validate ──> merge sort ──> 0/1 Knapsack ──> selected stops ─┐
locations.csv ─> validate/build adjacency list ──> Dijkstra from each node ───┤
roads.csv ─────> validate/build adjacency list ──────────────────────────────┘
     selected stops + shortest distances ──> Nearest Neighbor ──> route + distance
     all stages ──> perf_counter measurements ──> CLI and benchmark CSV/charts
```

## 3. Data structures and input format

Parcels are dictionaries with `id`, `name`, integer `weight`, integer `value`, ISO-like sortable `deadline`, and `destination`. Locations map IDs to display names. The road graph is an adjacency list: each location maps neighboring IDs to nonnegative distances. Distances and predecessors are dictionaries returned by Dijkstra. The Knapsack table is a two-dimensional list indexed by parcel prefix and capacity.

The small fixture has eight parcels, six locations and twelve roads. Medium has 40 parcels and 20 locations; large has 120 parcels and 40 locations. The fixture generator uses fixed seeds and ensures connectivity through a cycle, with additional alternate roads. Every parcel destination is selected from the corresponding location IDs.

## 4. Algorithms and justification

### 4.1 Merge sort

Merge sort provides predictable O(n log n) comparison work and stable ordering independent of input order. The comparison key is `(deadline, -value, id)`. This prioritizes earlier deadlines, breaking ties by larger value and then ID. Merge sort is implemented recursively; merging takes linear time per level and temporary lists use O(n) auxiliary space. Best, average and worst time are O(n log n).

### 4.2 0/1 Knapsack dynamic programming

For parcel `i` and capacity `c`, `DP[i][c]` is the maximum value using the first `i` parcels within capacity `c`. If parcel `i` is too heavy, carry forward `DP[i-1][c]`; otherwise:

```text
DP[i][c] = max(DP[i-1][c], value[i] + DP[i-1][c-weight[i]])
```

The table is filled in increasing parcel and capacity order. Backtracking from `DP[n][C]` identifies the selected parcels. This is 0/1 selection because each row derives from the previous row, so a parcel cannot be reused. For n parcels and integer capacity C, time and table space are O(nC). This is pseudo-polynomial in numeric capacity.

### 4.3 Dijkstra shortest paths

The graph is an adjacency list. Dijkstra uses Python's binary min-heap priority queue and discards stale heap entries. Each relaxation updates a neighbor only when the candidate distance is smaller. The predecessor map reconstructs paths. With V vertices and E undirected edges, one source run is O((V+E) log V) in this implementation; all-pairs preprocessing runs it V times, O(V(V+E) log V). Working storage is O(V+E), excluding the retained all-pairs result O(V²). Negative road weights are rejected.

### 4.4 Nearest Neighbor TSP approximation

Starting from the depot, repeatedly choose the nearest unvisited selected destination using Dijkstra's shortest-path distance. If configured, append the depot as a final stop. The distance between successive tour stops is therefore the length of a shortest road path, not necessarily a direct road edge. For k stops, repeatedly scanning the unvisited set takes O(k²) selection work after shortest-path distances exist. It is a heuristic: a locally nearest choice can make later legs expensive, so the resulting tour is not guaranteed optimal.

## 5. Pseudocode

```text
PLAN(parcels, graph, capacity, depot):
  ordered <- MERGE_SORT(parcels, deadline ascending, value descending)
  selected, table <- KNAPSACK_01(ordered, capacity)
  destinations <- distinct selected parcel destinations, excluding depot
  for each location u:
    distances[u], predecessor[u] <- DIJKSTRA(graph, u)
  route <- [depot]; current <- depot
  while destinations is not empty:
    next <- destination minimizing distances[current][destination]
    append next to route; remove next; current <- next
  append depot if return-to-depot is enabled and route has deliveries
  return selected, table, route, sum of shortest distances for route legs
```

## 6. Implementation and execution

`courier_planner/algorithms.py` contains explicit implementations; `planner.py` loads, validates and integrates data; `cli.py` provides a terminal demonstration. The app needs Python 3.10+ and no third-party runtime package. Matplotlib is required only for benchmark plotting. In PowerShell, from the project root:

```powershell
py -m courier_planner
py -m unittest discover -s tests -v
py scripts\benchmark.py
```

## 7. Results and validation

In the checked execution trace, merge sort placed earlier deadlines first. Knapsack selected P005, P006, P004, P002 and P003, for total weight 18 kg and value 142. Their distinct destinations were visited in the order `DEPOT -> LOC_01 -> LOC_04 -> LOC_03 -> LOC_02 -> DEPOT`. Dijkstra reconstructed every route leg, including the alternate shortest path `LOC_01 -> LOC_05 -> LOC_04`. Total distance was 41.0 km.

Seven automated tests passed. They cover stable ordering and empty input; known Knapsack optimum, zero capacity and overweight parcels; Dijkstra paths and disconnected nodes; one-stop and unreachable Nearest Neighbor cases; duplicate parcel destinations; invalid destination/depot and negative capacity; undirected graph construction and negative edges. These tests verify selected independent cases, not a formal proof of correctness for all possible inputs.

## 8. Performance evaluation

The benchmark performs five timed repetitions per component and dataset, reporting the median with `time.perf_counter`. Dataset sizes are 8/40/120 parcels and 6/20/40 locations. Knapsack capacities are 18/100/250. Graph fixtures are connected, and Nearest Neighbor visits every non-depot location for a consistent size comparison. Raw results are in `charts/benchmark_results.csv`; charts are generated by Matplotlib from those values.

Recorded medians from CPython 3.14 on the execution environment:

| Dataset | Merge sort (ms) | Knapsack (ms) | Dijkstra all pairs (ms) | Nearest Neighbor (ms) | Overall (ms) |
|---|---:|---:|---:|---:|---:|
| Small | 0.016 | 0.048 | 0.045 | 0.006 | 0.144 |
| Medium | 0.114 | 1.347 | 0.736 | 0.041 | 2.318 |
| Large | 0.665 | 9.557 | 3.932 | 0.144 | 15.574 |

![Measured merge sort and Knapsack runtime chart](../charts/parcel_algorithms.png)

![Measured graph planning and integrated runtime chart](../charts/route_algorithms.png)

Knapsack was the slowest individual component for the largest case because its work grows with both parcel count and capacity. The integrated total is higher because it includes sorting, Knapsack, all-source shortest paths, route planning, and validation/output preparation. The nearest-neighbor selection is comparatively small because its input has at most 39 stops and distances are already available. These short absolute runtimes are sensitive to machine load, interpreter, and timer resolution. They illustrate the trend, not a universal benchmark.

### Complexity summary

| Algorithm | Best | Average | Worst | Auxiliary space |
|---|---|---|---|---|
| Merge sort | O(n log n) | O(n log n) | O(n log n) | O(n) |
| 0/1 Knapsack DP | O(nC) | O(nC) | O(nC) | O(nC) full table |
| Dijkstra, one source, adjacency list + binary heap | O((V+E) log V) | O((V+E) log V) | O((V+E) log V) | O(V+E) |
| Dijkstra, all sources | O(V(V+E) log V) | same | same | O(V²) retained distances plus per-run workspace |
| Nearest Neighbor after distances | O(k²) | O(k²) | O(k²) | O(k) route/set |

For disconnected graphs the Dijkstra heap may process fewer edges, but the stated bound remains valid. Knapsack's O(nC) is pseudo-polynomial. A larger production system could use rolling DP rows plus reconstruction metadata, run shortest paths only from the depot and distinct selected stops, and improve tours with 2-opt. The route heuristic should be tested against exact solutions only on small instances.

## 9. Limitations and future work

Delivery deadlines are ordering hints and do not enforce arrival-time constraints. The parcel value does not automatically change with lateness. The model assumes one vehicle and static nonnegative road weights. It does not estimate travel time or service time. Nearest Neighbor does not guarantee an optimal tour. Future work can add time windows, traffic-dependent edges, multiple vehicle capacities, optional 2-opt improvement, and a UI while preserving the explicit algorithms for assessment.

## 10. Conclusion

The project joins sorting, dynamic programming, graph shortest paths, and approximation in a single CSV-driven application. It exposes a full Knapsack table, shortest path reconstruction, route totals, and repeatable measured performance outputs. The supplied test suite passed all seven cases in the recorded run. Before submission, the student should personalize the report, check Zosima's file requirements, rerun the demo, and practice explaining the recurrences and complexity.

## References

1. Course assignment, *Capstone Assignment: Mini-Courier Planner*, Design and Analysis of Algorithms (ETCCDA302), K.R. Mangalam University, supplied DOCX.
2. Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, and Clifford Stein, *Introduction to Algorithms*, 4th ed., MIT Press, 2022.
3. Python documentation, `heapq` and `time`: https://docs.python.org/3/library/heapq.html and https://docs.python.org/3/library/time.html.
