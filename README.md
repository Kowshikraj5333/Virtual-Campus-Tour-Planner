# Virtual Campus Tour Planner

A Flask web app that finds the shortest walking route between campus locations using Dijkstra's algorithm, with an accessible (wheelchair-friendly) mode.

## Install and run
Requires Python 3.9+.

    cd Virtual-Campus-Tour-Planner
    python -m venv venv
    venv\Scripts\activate          (Windows)   |   source venv/bin/activate   (macOS/Linux)
    pip install -r requirements.txt
    python app.py

Open http://127.0.0.1:5000 in your browser. Run the tests with `python test_app.py`.

## What each file does
| File | Purpose |
|---|---|
| campus_data.json | The campus: 10 locations (id, name, x, y) and 15 pathways (from, to, distance, accessible). Edit it to model your own campus. |
| algorithms/dijkstra.py | `build_graph` makes the adjacency list. `dijkstra` finds the shortest path. |
| app.py | Flask server. `/` serves the page, `/api/campus` sends the map data, `/api/route` calculates a route and returns JSON. |
| templates/index.html | Page structure: dropdowns, checkbox, button, result box, SVG map. |
| static/style.css | Layout, colours, responsive design. |
| static/script.js | Draws the map, calls `/api/route`, shows the result, highlights the route. |
| test_app.py | Automated checks for routes, accessibility and errors. |

## How the pieces connect
Browser loads `/` → script.js fetches `/api/campus` and draws the map → you click Find route → script.js POSTs `{start, end, accessible}` to `/api/route` → app.py loads the JSON, builds the graph, runs Dijkstra → JSON comes back → script.js shows the text and redraws the map with the route in orange.

## Dijkstra's algorithm in plain words
1. Give every location a distance of infinity, except the start, which is 0.
2. Keep a priority queue (Python's `heapq`) of locations to visit, nearest first.
3. Take the nearest location. For each neighbour, work out distance-so-far + path length. If that beats the neighbour's current distance, update it, remember which location we came from (`previous`), and add it to the queue.
4. Repeat until the destination is taken from the queue. Its distance is now guaranteed to be the minimum.
5. Rebuild the route by following `previous` from the destination back to the start, then reverse it.

It minimises total metres, not the number of stops. In accessible mode, pathways with `accessible: false` are skipped in step 3. If the destination is never reached, the app reports that no route exists.

## Sample test cases (all verified)
| Route | Mode | Expected route | Distance |
|---|---|---|---|
| Main Gate → Library | normal | Main Gate → Administrative Block → Library | 250 m |
| Canteen → Auditorium | normal | Canteen → Administrative Block → Library → Auditorium | 500 m |
| Library → Sports Ground | normal | Library → Laboratory → Electronics Block → Sports Ground | 450 m |
| Computer Science Block → Laboratory | normal | CS Block → Electronics Block → Laboratory | 270 m |
| Library → Auditorium | accessible | Library → Laboratory → Auditorium (direct 230 m path has stairs) | 340 m |
| Main Gate → Canteen | accessible | Main Gate → Parking Area → Canteen (shorter 260 m path has stairs) | 270 m |
| Same start and destination | any | Error: locations are the same | n/a |
