"""Учебный API заказов и четыре теста. Запуск: python3 test_orders.py -v."""

import json
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from urllib.request import Request, urlopen
from wsgiref.simple_server import WSGIRequestHandler, make_server


def total_with_delivery(subtotal):
    delivery = 500 if subtotal < 3000 else 0
    return subtotal + delivery


def init_db(db_path):
    with closing(sqlite3.connect(db_path)) as db:
        db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, total INTEGER NOT NULL)")
        db.commit()


def save_order(db_path, total):
    with closing(sqlite3.connect(db_path)) as db:
        cursor = db.execute("INSERT INTO orders (total) VALUES (?)", (total,))
        db.commit()
        return cursor.lastrowid


def read_order(db_path, order_id):
    with closing(sqlite3.connect(db_path)) as db:
        row = db.execute(
            "SELECT total FROM orders WHERE id = ?", (order_id,)
        ).fetchone()
    return {"id": order_id, "total": row[0]} if row else None


def create_app(db_path):
    def app(environ, start_response):
        method = environ["REQUEST_METHOD"]
        path = environ["PATH_INFO"]
        status, body = "404 Not Found", {"error": "not found"}

        if method == "GET" and path == "/ready":
            try:
                with closing(sqlite3.connect(db_path)) as db:
                    db.execute("SELECT id, total FROM orders LIMIT 0")
            except sqlite3.Error:
                status, body = "503 Service Unavailable", {"ready": False}
            else:
                status, body = "200 OK", {"ready": True}
        elif method == "POST" and path == "/orders":
            size = int(environ["CONTENT_LENGTH"])
            cart = json.loads(environ["wsgi.input"].read(size))
            total = total_with_delivery(sum(cart["prices"]))
            order_id = save_order(db_path, total)
            status, body = "201 Created", {"id": order_id, "total": total}
        elif method == "GET" and path.startswith("/orders/"):
            key = path.removeprefix("/orders/")
            if key.isascii() and key.isdecimal():
                order = read_order(db_path, int(key))
                if order is not None:
                    status, body = "200 OK", order

        start_response(status, [("Content-Type", "application/json")])
        return [json.dumps(body).encode()]

    return app


class QuietRequestHandler(WSGIRequestHandler):
    def log_message(self, format, *args):
        pass


class PricingTests(unittest.TestCase):
    def test_free_delivery_threshold(self):
        for subtotal, expected in [(2999, 3499), (3000, 3000), (3001, 3001)]:
            with self.subTest(subtotal=subtotal):
                self.assertEqual(total_with_delivery(subtotal), expected)


class OrderStorageTests(unittest.TestCase):
    def test_order_is_persisted(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "orders.sqlite"
            init_db(db_path)

            order_id = save_order(db_path, 2750)
            order = read_order(db_path, order_id)

            self.assertEqual(order, {"id": order_id, "total": 2750})


class OrderApiTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        db_path = Path(directory) / "orders.sqlite"
        init_db(db_path)
        server = self.enterContext(make_server(
            "127.0.0.1", 0, create_app(db_path), handler_class=QuietRequestHandler
        ))
        worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)
        self.base_url = f"http://127.0.0.1:{server.server_port}"

    def request(self, path, *, payload=None):
        data = json.dumps(payload).encode() if payload is not None else None
        request = Request(self.base_url + path, data=data,
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=2) as response:
            return response.status, json.load(response)

    def test_create_and_read_order(self):
        status, created = self.request("/orders", payload={"prices": [1200, 1300]})
        self.assertEqual(status, 201)

        status, saved = self.request(f"/orders/{created['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(saved, {"id": created["id"], "total": 3000})

    def test_smoke_ready(self):
        status, body = self.request("/ready")

        self.assertEqual(status, 200)
        self.assertEqual(body, {"ready": True})


if __name__ == "__main__":
    unittest.main()
