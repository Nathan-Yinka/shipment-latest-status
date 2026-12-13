from datetime import datetime
from typing import Iterable, NamedTuple


class ScanEvent(NamedTuple):
    event_id: str
    shipment_id: str
    status: str
    time: datetime


# Only used to break ties when two different events carry the same timestamp:
# the status further along the delivery lifecycle wins.
STATUS_RANK = {"picked_up": 1, "in_transit": 2, "out_for_delivery": 3, "delivered": 4}


def _sort_key(event: ScanEvent):
    return (event.time, STATUS_RANK.get(event.status, 0), event.event_id)


def latest_status(events: Iterable[ScanEvent]) -> dict[str, str]:
    """Return {shipment_id: latest status}.

    One pass, keeping only the newest event seen so far per shipment.
    Order of input does not matter, and a duplicate can never beat the
    copy already held, so no separate de-duplication step is needed.
    """
    latest: dict[str, ScanEvent] = {}
    for event in events:
        current = latest.get(event.shipment_id)
        if current is None or _sort_key(event) > _sort_key(current):
            latest[event.shipment_id] = event
    return {shipment_id: event.status for shipment_id, event in latest.items()}
