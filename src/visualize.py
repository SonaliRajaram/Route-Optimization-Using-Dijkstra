import osmnx as ox
import matplotlib
matplotlib.use("Agg")

def visualize_route(G, path, filename):

    fig, ax = ox.plot_graph_route(
        G,
        path,
        route_color="blue",
        route_linewidth=3,
        node_size=0,
        bgcolor='white',
        show=False,
        save=False
    )

    # draw start + end markers
    start = path[0]
    end = path[-1]

    ax.scatter(G.nodes[start]['x'], G.nodes[start]['y'],
               c="green", s=80, label="Restaurant")

    ax.scatter(G.nodes[end]['x'], G.nodes[end]['y'],
               c="red", s=80, label="Customer")

    ax.legend()

    fig.savefig(filename, dpi=200, bbox_inches="tight")
