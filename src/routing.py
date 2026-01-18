import osmnx as ox
import networkx as nx
import heapq
import math


# Build Road Graph around midpoint (UNPROJECTED)
def load_map_around_points(source_point, dest_point):

    center_lat = (source_point[0] + dest_point[0]) / 2
    center_lon = (source_point[1] + dest_point[1]) / 2

    # try increasing radius to guarantee coverage
    for radius in [3000, 5000, 8000]:

        print(f"\nLoading graph with radius {radius} m")

        G = ox.graph_from_point(
            (center_lat, center_lon),
            dist=radius,
            network_type="drive"
        )

        print("Original nodes:", len(G.nodes()))
        print("Original edges:", len(G.edges()))

        # keep largest connected component
        largest_cc = max(nx.weakly_connected_components(G), key=len)
        G = G.subgraph(largest_cc).copy()

        print("Connected nodes:", len(G.nodes()))
        print("Connected edges:", len(G.edges()))

        if len(G.nodes()) > 0:
            break

    return G   # STILL geographic (lat/lon)

# Get nearest node (works on GEO graph)
def get_nearest_node(G, point):
    # point = (lat, lon)
    return ox.distance.nearest_nodes(G, point[1], point[0])

# Compute edge weight
def compute_weight(edge, mode="distance"):

    distance = edge[2].get("length", 0)
    time = edge[2].get("travel_time", 0)

    if mode == "distance":
        return distance
    elif mode == "time":
        return time
    elif mode == "balanced":
        return 0.6 * time + 0.4 * distance
    else:
        return distance

# Manual Dijkstra
def dijkstra(G, source, target, mode):

    dist = {n: math.inf for n in G.nodes()}
    parent = {n: None for n in G.nodes()}
    visited = set()

    dist[source] = 0
    pq = [(0, source)]

    while pq:

        cost, node = heapq.heappop(pq)

        if node in visited:
            continue
        visited.add(node)

        if node == target:
            break

        for _, neigh, data in G.edges(node, data=True):

            w = compute_weight((node, neigh, data), mode)
            new_cost = cost + w

            if new_cost < dist[neigh]:
                dist[neigh] = new_cost
                parent[neigh] = node
                heapq.heappush(pq, (new_cost, neigh))

    # reconstruct path
    if dist[target] == math.inf:
        return [], math.inf

    path = []
    n = target
    while n is not None:
        path.append(n)
        n = parent[n]

    path.reverse()
    return path, dist[target]


# Full Pipeline
def compute_shortest_path(G_geo, source_point, dest_point, mode):

    # nearest nodes BEFORE projection
    s = get_nearest_node(G_geo, source_point)
    d = get_nearest_node(G_geo, dest_point)

    print("SOURCE NODE:", s)
    print("DEST NODE:", d)

    # project graph for metric weights
    G = ox.project_graph(G_geo)

    # add speeds + travel time
    G = ox.add_edge_speeds(G)
    G = ox.add_edge_travel_times(G)

    # run Dijkstra
    path, cost = dijkstra(G, s, d, mode)

    print("PATH LENGTH:", len(path))
    print("TOTAL COST:", cost)

    return path, cost
