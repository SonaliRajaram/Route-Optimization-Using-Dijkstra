from flask import Flask, render_template, request
from src.routing import load_map_around_points, compute_shortest_path
from src.visualize import visualize_route
import os
from datetime import datetime

app = Flask(__name__)

@app.route('/')
def index():
    return render_template("index.html")


@app.route('/route', methods=['POST'])
def route():

    place = request.form['place']
    r_lat = float(request.form['r_lat'])
    r_lon = float(request.form['r_lon'])
    c_lat = float(request.form['c_lat'])
    c_lon = float(request.form['c_lon'])
    mode = request.form['mode']

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = f"output/runs/{run_id}"
    os.makedirs(folder, exist_ok=True)

    # load map 
    G_geo = load_map_around_points(
        (r_lat, r_lon),
        (c_lat, c_lon)
    )

    # compute route 
    path, cost = compute_shortest_path(
        G_geo,
        (r_lat, r_lon),
        (c_lat, c_lon),
        mode
    )

    if not path or len(path) < 2:
        return "No valid route found.", 400

    # save PNG 
    image_path = f"{folder}/route.png"
    visualize_route(G_geo, path, image_path)

    # summary 
    with open(f"{folder}/summary.txt","w") as f:
        f.write(f"RUN ID: {run_id}\n")
        f.write(f"PLACE: {place}\n")
        f.write(f"MODE: {mode}\n")
        f.write(f"COST: {cost}\n")

    return render_template(
        "result.html",
        run_id=run_id,
        place=place,
        cost=round(cost, 2),
        img=image_path.replace("output/",""),
        route_coords=[
            [G_geo.nodes[n]['y'], G_geo.nodes[n]['x']]
            for n in path
        ]
    )


if __name__ == "__main__":
    app.run(debug=True)
