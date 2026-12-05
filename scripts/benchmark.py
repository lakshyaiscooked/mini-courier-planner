"""Repeatable benchmark; charts and CSV contain measurements from this run."""
import csv
import random
import statistics
import sys
from pathlib import Path
from time import perf_counter

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from courier_planner.algorithms import dijkstra, knapsack_01, merge_sort_parcels, nearest_neighbor_tour
from courier_planner.planner import load_data, plan

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "charts"


def timed(fn, repeats=5):
    samples=[]
    for _ in range(repeats):
        start=perf_counter(); fn(); samples.append(perf_counter()-start)
    return statistics.median(samples)


def main():
    OUT.mkdir(exist_ok=True)
    rows=[]
    settings=[("small",8,6), ("medium",40,20), ("large",120,40)]
    rng=random.Random(20261205)
    for label,n,m in settings:
        parcels,locs,roads=load_data(ROOT/"data"/label)
        cap={"small":18,"medium":100,"large":250}[label]
        graph={k:{} for k in locs}
        for e in roads:
            graph[e["from"]][e["to"]]=e["distance"]; graph[e["to"]][e["from"]]=e["distance"]
        all_d={k:dijkstra(graph,k)[0] for k in graph}
        selected_dest=[x for x in list(locs)[1:]]
        cases={
            "sorting":lambda: merge_sort_parcels(parcels),
            "knapsack":lambda: knapsack_01(parcels,cap),
            "dijkstra_all_pairs":lambda: [dijkstra(graph,k) for k in graph],
            "nearest_neighbor":lambda: nearest_neighbor_tour(all_d,"DEPOT",selected_dest),
            "overall_planner":lambda: plan(parcels,locs,roads,cap,"DEPOT"),
        }
        for name,fn in cases.items():
            seconds=timed(fn,5)
            rows.append({"dataset":label,"parcels":n,"locations":m,"algorithm":name,"median_seconds":f"{seconds:.9f}","repeats":5})
            print(f"{label:6} {name:20} {seconds*1000:9.3f} ms (median of 5)")
    csv_path=OUT/"benchmark_results.csv"
    with csv_path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    labels=[x[0] for x in settings]
    fig,axes=plt.subplots(1,2,figsize=(12,5),constrained_layout=True)
    for ax,algorithm,title in zip(axes,["sorting","knapsack"],["Merge sort","0/1 Knapsack DP"]):
        series=[float(next(r["median_seconds"] for r in rows if r["dataset"]==label and r["algorithm"]==algorithm))*1000 for label in labels]
        ax.plot([8,40,120],series,marker="o",label=title)
        ax.set_title(title); ax.set_xlabel("Number of parcels"); ax.set_ylabel("Median runtime (ms)"); ax.grid(True,alpha=.3); ax.legend()
    fig.suptitle("Parcel algorithm runtime by measured dataset size")
    fig.savefig(OUT/"parcel_algorithms.png",dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True)
    names=["dijkstra_all_pairs","nearest_neighbor","overall_planner"]
    for name in names:
        vals=[float(next(r["median_seconds"] for r in rows if r["dataset"]==label and r["algorithm"]==name))*1000 for label in labels]
        ax.plot([6,20,40],vals,marker="o",label=name.replace("_"," "))
    ax.set_title("Graph planning and integrated runtime")
    ax.set_xlabel("Number of locations (parcels: 8, 40, 120)"); ax.set_ylabel("Median runtime (ms)"); ax.grid(True,alpha=.3); ax.legend()
    fig.savefig(OUT/"route_algorithms.png",dpi=180); plt.close(fig)
    print(f"Saved measured results and charts under {OUT}")


if __name__=="__main__": main()
