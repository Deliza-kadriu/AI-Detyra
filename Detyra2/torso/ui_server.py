"""Serve the Torso Search Lab locally using Python's standard library."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from torso import certified_widths, compare, eliminate, graph_edges, hypervolume, pareto_front
from torso import synthetic_graph

UI = Path(__file__).resolve().parent / "ui"
ASSETS = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
}


def integer(values, key, minimum, maximum):
    value = values.get(key)
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{key}: {minimum}–{maximum}")
    return value


def experiment(graph, values, seed):
    starts = integer(values, "starts", 1, 100)
    steps = integer(values, "steps", 0, 1000)
    if starts * (steps + 1) > 20000:
        raise ValueError("Përdor deri në 20 000 vlerësime për secilin algoritëm.")
    trace = []

    def capture_trial(index, trial):
        if index <= 100:
            trace.append(trial)

    initial, random, hill, accepted = compare(graph, starts, steps, seed, capture_trial)
    optimum = certified_widths(graph)

    def describe(archive):
        widths = [width for width, _ in archive]
        return {
            "score": hypervolume(widths),
            "front": [
                {"t": t, "width": width, "order": archive[t][1]}
                for t, width in pareto_front(widths)
            ],
        }

    return {
        "edges": graph_edges(graph),
        "budget": starts * (steps + 1),
        "accepted": accepted,
        "initial": describe(initial)["score"],
        "random": describe(random),
        "hill": describe(hill),
        "bound": hypervolume(optimum),
        "exact": pareto_front(optimum),
        "trace": trace,
        "steps": steps,
    }


def replay(graph, values):
    order = values.get("order")
    if (not isinstance(order, list) or any(type(node) is not int for node in order)
            or sorted(order) != list(range(len(graph)))):
        raise ValueError("Renditja duhet të përmbajë secilën nyje një herë.")
    frames = [{"edges": graph_edges(graph)}]

    def capture(node, degree, remaining):
        frames.append({"node": node, "degree": degree, "edges": graph_edges(remaining)})

    eliminate(graph, order, on_step=capture)
    return frames


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, content, mime="application/json"):
        if mime == "application/json":
            content = json.dumps(content).encode()
        self.send_response(status)
        self.send_header("Content-Type", f"{mime}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        asset = ASSETS.get(urlsplit(self.path).path)
        if asset is None:
            return self.reply(404, {"error": "Faqja nuk u gjet."})
        name, mime = asset
        self.reply(200, (UI / name).read_bytes(), mime)

    def do_POST(self):
        route = urlsplit(self.path).path
        if route not in ("/api/run", "/api/replay"):
            return self.reply(404, {"error": "Faqja nuk u gjet."})
        hosts = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
        host = self.headers.get("Host")
        origin = self.headers.get("Origin")
        if host not in hosts or (origin and origin != f"http://{host}"):
            return self.reply(403, {"error": "Përdor adresën lokale të aplikacionit."})
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.reply(415, {"error": "Pritej application/json."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                raise ValueError("Kërkesa është e pavlefshme.")
            values = json.loads(self.rfile.read(length))
            if not isinstance(values, dict):
                raise ValueError("Kërkesa duhet të jetë objekt JSON.")
            nodes = integer(values, "nodes", 5, 30)
            seed = integer(values, "seed", 0, 1_000_000)
            graph = synthetic_graph(nodes, seed)
            result = experiment(graph, values, seed) if route == "/api/run" else replay(graph, values)
        except (ValueError, UnicodeError) as error:
            return self.reply(400, {"error": str(error)})
        self.reply(200, result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Torso Search Lab \u2192 http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
