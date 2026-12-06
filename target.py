"""
target.py - a small server for SIS 4 load testing.

Based on the practice target.py from the class handout. Changes:
  * WORKERS raised from 5 to 10
  * three endpoints instead of one, with different work times:
        GET /items        list page (20 items)       30 ms
        GET /items/<id>   one item                   30 ms
        GET /report       deliberately slow report  230 ms
  * an in-memory data set of 1000 items, so "data volume" is known
  * listen backlog raised from 5 to 128 (see LISTEN_BACKLOG below)

All endpoints share the same pool of WORKERS, like a real app
shares one thread pool or one DB connection pool.

Run it:   python3 target.py
It listens on http://127.0.0.1:8000  (localhost only - do not change this)
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = 10                 # how many requests the server works on at once
WORK_SECONDS = {             # how long one request takes, per endpoint
    "list": 0.030,
    "detail": 0.030,
    "report": 0.230,
}
LISTEN_BACKLOG = 128         # queue for NEW TCP connections (Python default is 5).
                             # With 5, a burst of new users overflows it and some
                             # connections wait ~1 s (TCP retry) -> fake 1-3 s tails.
                             # Set it back to 5 to see the effect.
ITEM_COUNT = 1000            # data volume: items kept in memory
PAGE_SIZE = 20

ITEMS = [{"id": i, "name": f"item-{i}", "price": i % 100 + 0.99}
         for i in range(1, ITEM_COUNT + 1)]

gate = threading.Semaphore(WORKERS)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        path = self.path.split("?")[0]

        if path == "/items":
            kind, payload = "list", ITEMS[:PAGE_SIZE]
        elif path.startswith("/items/"):
            try:
                item_id = int(path[len("/items/"):])
            except ValueError:
                return self._send(400, {"error": "bad id"})
            if not 1 <= item_id <= ITEM_COUNT:
                return self._send(404, {"error": "not found"})
            kind, payload = "detail", ITEMS[item_id - 1]
        elif path == "/report":
            kind = "report"
            payload = {"count": ITEM_COUNT,
                       "total_price": round(sum(i["price"] for i in ITEMS), 2)}
        else:
            return self._send(404, {"error": "not found"})

        with gate:                      # only WORKERS get through here at a time
            time.sleep(WORK_SECONDS[kind])
            self._send(200, payload)

    def _send(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass                            # quiet, so you can watch Locust instead


if __name__ == "__main__":
    print("listening on http://127.0.0.1:8000")
    print(f"workers: {WORKERS}, work time per endpoint (s): {WORK_SECONDS}, "
          f"listen backlog: {LISTEN_BACKLOG}")
    ThreadingHTTPServer.request_queue_size = LISTEN_BACKLOG
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
