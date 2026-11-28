"""Exercise simultaneous submissions to one slot in an isolated local database."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
import sys

from lab.server import system
from portal.models import Booking, Slot, db
from tests.test_web import login, post


def run(out, users=5):
    with system(users) as (app, _, _):
        with app.app_context():
            db.session.get(Slot, 1).capacity = 1
            db.session.commit()
        ready = Barrier(users, timeout=30)

        def compete(index):
            name = f"load{index}"
            client = app.test_client()
            assert login(client, name).status_code == 302
            ready.wait()
            response = post(client, "/services/1/book", {"slot": 1, "note": name})
            return {"user": name, "status": response.status_code,
                    "full": "该时段已满" in response.text, "location": response.location}

        with ThreadPoolExecutor(max_workers=users) as pool:
            results = list(pool.map(compete, range(users)))
        with app.app_context():
            owners = [row.user.username for row in Booking.query.filter_by(slot_id=1)]
        winners = [r["user"] for r in results if r["status"] == 302 and r["location"] == "/mine"]
        rejected = sum(r["status"] == 409 and r["full"] for r in results)
        record = dict(capacity=1, results=results, owners=owners, successes=len(winners),
                      full_rejections=rejected, unexpected=users-len(winners)-rejected)
        (out / "contention.json").write_text(json.dumps(record, ensure_ascii=False, indent=2))
        assert owners == winners and len(winners) == 1 and rejected == users - 1


if __name__ == "__main__":
    run(Path(sys.argv[1]))
