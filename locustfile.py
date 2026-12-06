"""
locustfile.py - workload model for SIS 4.

Mix (assumed - there is no analytics for this toy app):
    60%  GET /items        browse the list
    30%  GET /items/[id]   open one item
    10%  GET /report       open the slow report page
Think time: 0.5-1.5 s between actions (1.0 s on average).

Run it (UI):
    locust -f locustfile.py --host http://127.0.0.1:8000
Run it headless: see run_all.sh
"""
import random

from locust import HttpUser, between, task


class ShopUser(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(6)
    def list_items(self):
        self.client.get("/items", name="GET /items")

    @task(3)
    def view_item(self):
        item_id = random.randint(1, 1000)
        self.client.get(f"/items/{item_id}", name="GET /items/[id]")

    @task(1)
    def view_report(self):
        self.client.get("/report", name="GET /report")
