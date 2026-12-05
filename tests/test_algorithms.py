import unittest

from courier_planner.algorithms import dijkstra, knapsack_01, merge_sort_parcels, nearest_neighbor_tour, reconstruct_path
from courier_planner.planner import build_graph, plan, validate_data


class AlgorithmTests(unittest.TestCase):
    def test_merge_sort_deadline_priority_and_empty(self):
        ps = [{"id":"b","deadline":"2","value":1},{"id":"a","deadline":"1","value":2},{"id":"c","deadline":"1","value":3}]
        self.assertEqual([p["id"] for p in merge_sort_parcels(ps)], ["c","a","b"])
        self.assertEqual(merge_sort_parcels([]), [])

    def test_knapsack_known_optimum_zero_capacity_and_overweight(self):
        ps = [{"id":"a","weight":2,"value":3},{"id":"b","weight":3,"value":4},{"id":"c","weight":4,"value":5}]
        selected, value, table = knapsack_01(ps, 5)
        self.assertEqual(value, 7); self.assertEqual({p["id"] for p in selected}, {"a","b"})
        self.assertEqual(len(table), 4); self.assertEqual(knapsack_01(ps, 0)[:2], ([], 0))
        self.assertEqual(knapsack_01([{"id":"x","weight":5,"value":1}], 2)[:2], ([], 0))

    def test_dijkstra_path_and_disconnected(self):
        g = {"s":{"a":2,"b":8},"a":{"s":2,"b":1},"b":{"s":8,"a":1},"z":{}}
        dist, prev = dijkstra(g, "s")
        self.assertEqual(dist["b"], 3); self.assertEqual(reconstruct_path(prev,"s","b"), ["s","a","b"])
        self.assertEqual(reconstruct_path(prev,"s","z"), [])

    def test_nearest_neighbor_single_stop_and_unreachable(self):
        d={"d":{"d":0,"a":2},"a":{"d":2,"a":0}}
        self.assertEqual(nearest_neighbor_tour(d,"d",["a"]), (["d","a","d"],4))
        self.assertEqual(nearest_neighbor_tour(d,"d",[]), (["d"],0))
        with self.assertRaises(ValueError): nearest_neighbor_tour({"d":{"d":0},"a":{"a":0}},"d",["a"])

    def test_same_destination_and_integrated_plan(self):
        ps=[{"id":"x","name":"X","weight":1,"value":2,"deadline":"1","destination":"a"},{"id":"y","name":"Y","weight":1,"value":3,"deadline":"2","destination":"a"}]
        loc={"d":"Depot","a":"A"}; roads=[{"from":"d","to":"a","distance":2}]
        out=plan(ps,loc,roads,2,"d")
        self.assertEqual(out["route"],["d","a","d"]); self.assertEqual(out["route_distance"],4)

    def test_validation_rejects_bad_destination_and_capacity(self):
        with self.assertRaises(ValueError): validate_data([{"id":"x","destination":"bad","weight":1,"value":1}],{"d":"D"},[])
        with self.assertRaises(ValueError): knapsack_01([], -1)
        with self.assertRaises(ValueError): plan([], {"d":"D"}, [], 2, "bad")

    def test_graph_is_undirected_and_rejects_negative_dijkstra_edge(self):
        self.assertEqual(build_graph({"a":"A","b":"B"},[{"from":"a","to":"b","distance":1}])["b"]["a"],1)
        with self.assertRaises(ValueError): dijkstra({"a":{"b":-1},"b":{}},"a")


if __name__ == "__main__":
    unittest.main()
