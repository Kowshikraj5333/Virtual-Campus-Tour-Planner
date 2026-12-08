import json
from pathlib import Path
from flask import Flask, jsonify, render_template, request
from algorithms.dijkstra import build_graph, dijkstra

app = Flask(__name__)
DATA_FILE = Path(__file__).parent / "campus_data.json"


def load_campus():
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/campus")
def campus():
    return jsonify(load_campus())


@app.route("/api/route", methods=["POST"])
def route():
    body = request.get_json(silent=True) or {}
    start, end = body.get("start"), body.get("end")
    accessible = bool(body.get("accessible", False))

    data = load_campus()
    names = {l["id"]: l["name"] for l in data["locations"]}
    if start not in names or end not in names:
        return jsonify(error="Choose a valid starting location and destination."), 400
    if start == end:
        return jsonify(error="Starting location and destination are the same."), 400

    graph = build_graph(data)
    path, total = dijkstra(graph, start, end, accessible)
    if path is None:
        msg = ("No wheelchair-accessible route exists between these locations."
               if accessible else "No route exists between these locations.")
        return jsonify(error=msg), 404

    # A route is accessible if every step uses an accessible pathway.
    lookup = {}
    for p in data["paths"]:
        lookup[(p["from"], p["to"])] = lookup[(p["to"], p["from"])] = p["accessible"]
    route_accessible = all(lookup[(a, b)] for a, b in zip(path, path[1:]))

    return jsonify(path=path, names=[names[n] for n in path], distance=total,
                   locations_crossed=len(path), accessible=route_accessible)


if __name__ == "__main__":
    app.run(debug=True)
