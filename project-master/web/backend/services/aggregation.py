from collections import defaultdict
from datetime import datetime


def exits_per_hour(events):
    """
    events: list of dicts with 'exit_time'
    returns: [{hour: 'HH:00', count: int}, ...]
    """
    buckets = defaultdict(int)

    for e in events:
        ts: datetime = e["exit_time"]
        hour_key = ts.strftime("%H:00")
        buckets[hour_key] += 1

    return [
        {"hour": hour, "count": count}
        for hour, count in sorted(buckets.items())
    ]
