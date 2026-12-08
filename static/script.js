const NS = "http://www.w3.org/2000/svg";
const map = document.getElementById("map");
const startSel = document.getElementById("start");
const endSel = document.getElementById("end");
const result = document.getElementById("result");
let campus, pos = {};

function el(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  (parent || map).appendChild(e);
  return e;
}

// Draw the whole map. Called once at start and again after each search.
function draw(route) {
  map.innerHTML = "";
  const routePairs = new Set();
  if (route) route.path.slice(1).forEach((id, i) => {
    routePairs.add(route.path[i] + ">" + id);
    routePairs.add(id + ">" + route.path[i]);
  });
  campus.paths.forEach(p => {
    const a = pos[p.from], b = pos[p.to];
    let cls = "edge" + (p.accessible ? "" : " steps");
    if (routePairs.has(p.from + ">" + p.to)) cls += " route";
    el("line", {x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: cls});
    const t = el("text", {x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 - 6, class: "dist", "text-anchor": "middle"});
    t.textContent = p.distance + " m";
  });
  campus.locations.forEach(l => {
    let cls = "node";
    if (route && route.path.includes(l.id)) cls += " onroute";
    if (route && l.id === route.path[0]) cls += " start";
    if (route && l.id === route.path[route.path.length - 1]) cls += " end";
    const g = el("g", {class: cls});
    el("circle", {cx: l.x, cy: l.y, r: 11}, g);
    const t = el("text", {x: l.x, y: l.y + 28}, g);
    t.textContent = l.name;
  });
}

function showError(msg) {
  result.className = "error";
  result.textContent = msg;
  draw(null);
}

async function findRoute() {
  const res = await fetch("/api/route", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({start: startSel.value, end: endSel.value,
                          accessible: document.getElementById("accessible").checked})
  });
  const data = await res.json();
  if (!res.ok) return showError(data.error);
  result.className = "ok";
  result.innerHTML =
    "<p><strong>Route:</strong> " + data.names.join(" → ") + "</p>" +
    "<p><strong>Total distance:</strong> " + data.distance + " meters</p>" +
    "<p><strong>Locations crossed:</strong> " + data.locations_crossed + "</p>" +
    "<p><strong>Wheelchair-accessible:</strong> " + (data.accessible ? "Yes" : "No") + "</p>";
  draw(data);
}

fetch("/api/campus").then(r => r.json()).then(data => {
  campus = data;
  campus.locations.forEach(l => {
    pos[l.id] = l;
    startSel.add(new Option(l.name, l.id));
    endSel.add(new Option(l.name, l.id));
  });
  endSel.selectedIndex = 2;
  draw(null);
});
document.getElementById("find").addEventListener("click", findRoute);
