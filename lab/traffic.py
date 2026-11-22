"""Run via python -m lab.measure. Synthetic users, loopback only."""
import itertools
import re
from locust import HttpUser, between, task

sequence = itertools.count()


class Resident(HttpUser):
    wait_time = between(0.3, 0.7)

    def on_start(self):
        self.number = next(sequence)
        self.booked = False
        # Each user receives an authenticated test fixture before the timed workload.
        self.client.cookies.set("session", self.environment.fixture_cookies[self.number], domain="127.0.0.1", path="/")

    @task
    def visit(self):
        self.client.get("/services?q=铁路",name="service-search")
        if not self.booked:
            page = self.client.get("/services/1/book",name="booking-form")
            match = re.search(r'name="csrf_token"[^>]*value="([^"]+)"',page.text)
            with self.client.post("/services/1/book",data={"slot":1,"note":"负载测试","csrf_token":match[1] if match else ""},
                                  allow_redirects=False,name="booking-submit",catch_response=True) as result:
                if result.status_code!=302:
                    result.failure(f"status {result.status_code}")
                else:
                    result.success()
            self.booked=True
