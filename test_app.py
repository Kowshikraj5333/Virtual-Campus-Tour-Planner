"""Run with:  python test_app.py"""
from app import app
from algorithms.dijkstra import dijkstra

c = app.test_client()
def go(s, e, acc=False):
    r = c.post("/api/route", json={"start": s, "end": e, "accessible": acc})
    return r.status_code, r.get_json()

cases = [
    ("Main Gate -> Library",        "gate", "library", False, 250),
    ("Canteen -> Auditorium",       "canteen", "auditorium", False, 500),
    ("Library -> Sports Ground",    "library", "sports", False, 450),
    ("CS Block -> Laboratory",      "cs", "lab", False, 270),
    ("Library -> Auditorium (acc.)","library", "auditorium", True, 340),
    ("Gate -> Canteen (acc.)",      "gate", "canteen", True, 270),
    ("Canteen -> Auditorium (acc.)","canteen", "auditorium", True, 570),
]
for name, s, e, acc, want in cases:
    code, d = go(s, e, acc)
    assert code == 200 and d["distance"] == want, (name, d)
    print(f"OK  {name}: {' -> '.join(d['names'])} = {d['distance']} m, accessible={d['accessible']}")

assert go("library", "auditorium")[1]["distance"] == 230          # stairs allowed
assert go("gate", "nowhere")[0] == 400                            # invalid location
assert go("gate", "gate")[0] == 400                               # same location
g = {"a": [], "b": []}                                            # disconnected graph
assert dijkstra(g, "a", "b") == (None, None)
g = {"a": [("b", 5, False)], "b": [("a", 5, False)]}              # only inaccessible
assert dijkstra(g, "a", "b", True) == (None, None)
print("OK  error handling and no-route cases")
