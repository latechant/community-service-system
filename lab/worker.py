from gevent import monkey
monkey.patch_all()
import gevent
import json
import sys
import time
from pathlib import Path
from locust.env import Environment
from .traffic import Resident

url, users, path=sys.argv[1:]
n=int(users)
env=Environment(user_classes=[Resident],host=url)
env.fixture_cookies=json.load(sys.stdin)
runner=env.create_local_runner()
start=time.monotonic()
runner.start(n,spawn_rate=25)
with gevent.Timeout(45):
    while runner.user_count < n:
        gevent.sleep(0.1)
peak=runner.user_count
assert peak == n
gevent.sleep(12)
runner.stop()
elapsed=time.monotonic()-start
def values(row):
    return dict(requests=row.num_requests,failed=row.num_failures,avg_ms=round(row.avg_response_time,2),
                p90_ms=row.get_response_time_percentile(0.9),rps=round(row.num_requests/elapsed,2))
details={row.name:values(row) for row in env.stats.entries.values()}
Path(path).write_text(json.dumps(dict(users=n,peak=peak,seconds=round(elapsed,2),total=values(env.stats.total),routes=details),indent=2))
runner.quit()
