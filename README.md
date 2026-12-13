# Latest status per shipment

Given a list of shipment scan events (event ID, shipment ID, status, time) that may contain duplicates and may not be in time order, return the latest status for each shipment.

```
e1  S1  picked_up   09:00
e2  S1  in_transit  11:00
e2  S1  in_transit  11:00   (duplicate)
e3  S2  picked_up   10:00
e4  S1  delivered   15:00

=> {"S1": "delivered", "S2": "picked_up"}
```

## Approach

`latest_status` in [latest_status.py](latest_status.py) walks the events once and keeps only the newest event seen so far for each shipment.

- **Out-of-order input**: events are compared by their own time, not by their position in the list, so any ordering gives the same answer.
- **Duplicates**: a repeated event is never newer than the copy already held, so it is ignored. No set of seen event IDs is needed.
- **Ties**: if two different events for a shipment carry the same time, the status further along the delivery lifecycle wins, then the event ID, so the result is deterministic.

## Complexity

- Time: O(n), one pass with a constant-time dictionary lookup per event.
- Memory: O(number of shipments), not O(number of events).

Sorting first would also work but costs O(n log n) for no benefit. Because "keep the newest" gives the same result in any order and in pieces, the same logic scales past one machine: partition events by shipment ID and merge the per-partition results, or run it in the database as an upsert that only updates when the incoming event time is newer than the stored one.

## Run the tests

Requires Python 3.9+. No dependencies.

```
python3 -m unittest -v
```
