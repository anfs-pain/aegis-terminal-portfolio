"""Local, read-only integration demo. All snapshots are generated in-process."""
import argparse
import json
import math
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

SCENARIOS = {"steady": 0.0, "variable": 0.7}
PAGE = Path(__file__).with_name("index.html")

class SeriesAdapter:
    def read(self, scenario):
        offset = SCENARIOS[scenario]
        return [round(50 + math.sin(i/3)*3 + offset*i, 2) for i in range(12)]

class SummaryAdapter:
    def summarize(self, samples):
        return {"latest": samples[-1], "mean": round(sum(samples)/len(samples), 2),
                "change": round(samples[-1] - samples[0], 2)}

class StatusAdapter:
    def read(self):
        return {"series": "synthetic", "summary": "deterministic", "orders": "disabled"}

def snapshot(scenario, series=None, summary=None, status=None):
    if scenario not in SCENARIOS:
        raise ValueError("unknown scenario")
    values = (series or SeriesAdapter()).read(scenario)
    return {"scenario": scenario, "synthetic": True, "values": values,
            "summary": (summary or SummaryAdapter()).summarize(values),
            "integrations": (status or StatusAdapter()).read()}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            self.reply(200, "text/html; charset=utf-8", PAGE.read_bytes())
        elif url.path == "/api/snapshot":
            selected = parse_qs(url.query).get("scenario", ["steady"])
            try:
                if len(selected) != 1:
                    raise ValueError("select one scenario")
                self.json(200, snapshot(selected[0]))
            except ValueError as error:
                self.json(400, {"error": str(error)})
        else:
            self.json(404, {"error": "not found"})

    def do_POST(self):
        self.send_response(405)
        self.send_header("Allow", "GET")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def json(self, code, data):
        self.reply(code, "application/json; charset=utf-8", json.dumps(data).encode())

    def reply(self, code, kind, data):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8000)
    a = p.parse_args()
    with HTTPServer(("127.0.0.1", a.port), Handler) as server:
        print("Open http://127.0.0.1:%s" % server.server_port, flush=True)
        server.serve_forever()
