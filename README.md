# road-networks-32

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Qolbyadha14/road-networks-32/rank.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Qolbyadha14/road-networks-32/reward.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest Python shortest paths for make.fun's 32 Road Networks bounty: reads up to 32 weighted directed maps (up to 5,000 nodes and 25,000 roads each, up to 10 dispatch hubs) from `/input/<id>.in` and writes, per map, the reachable-node count and the sum of shortest distances from the nearest hub to `/output/<id>.out`. Lowest CPU time wins.

Method: streaming parse (lazy `map(int, ...)` through `islice`, no materialised token list), then one of three exact multi-source Dijkstra variants chosen per map by shape — a min-edge matrix with the O(n²) array Dijkstra for dense maps (parallel roads collapse while parsing), Dial's circular bucket queue with a bitmask of non-empty buckets for small integer weights (max road ≤ 64), and binary-heap Dijkstra over packed integer entries otherwise, with `heapq` imported lazily only when a map needs it. Exact Python integers throughout (distances pass 2³², sums pass 10¹³). Python 3.13, standard library only, deterministic, no network.
