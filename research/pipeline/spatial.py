"""Label-independent buffers and native-cell separation of fixed block splits."""
from collections import Counter
import json
import math

from shapely.geometry import Point, box
from shapely.ops import unary_union

from selecrop.constants import FACTOR_KEYS


def shared_cells(rows):
    shared = {}
    for key in FACTOR_KEYS:
        cells = {}
        for row in rows:
            if row.get("spatial_eligible", True) and row[key] is not None:
                cells.setdefault(json.dumps(row[key + "_cell"], sort_keys=True), set()).add(row["split"])
        shared[key] = sum(len(value) > 1 for value in cells.values())
    return shared


def separate(rows, block_metres, buffer_metres=1000):
    if not math.isfinite(buffer_metres) or buffer_metres <= 0 or buffer_metres >= block_metres / 2:
        raise ValueError("Use a positive buffer smaller than half the geographic block size")
    blocks = {}
    for row in rows:
        if row["block_id"] in blocks and blocks[row["block_id"]] != row["split"]:
            raise ValueError("A block crosses partitions")
        blocks[row["block_id"]] = row["split"]
    polygons = {split: [] for split in ("train", "validation", "test")}
    for key, split in blocks.items():
        column, row = map(int, key.split(":"))
        polygons[split].append(box(column * block_metres, row * block_metres, (column + 1) * block_metres, (row + 1) * block_metres))
    others = {split: unary_union([polygon for other, items in polygons.items() if other != split for polygon in items]) for split in polygons}
    for row in rows:
        distance = Point(row["easting"], row["northing"]).distance(others[row["split"]])
        row["distance_to_other_partition_metres"] = distance
        row["spatial_exclusion_reason"] = "geographic_buffer" if distance < buffer_metres else None
        row["spatial_eligible"] = distance >= buffer_metres
    # Test > validation > training keeps the held-out sets fixed without labels.
    priority = {"train": 0, "validation": 1, "test": 2}
    owners = {}
    for row in rows:
        if row["spatial_eligible"]:
            for key in FACTOR_KEYS:
                if row[key] is not None:
                    cell = (key, json.dumps(row[key + "_cell"], sort_keys=True))
                    owners[cell] = max(owners.get(cell, -1), priority[row["split"]])
    for row in rows:
        if row["spatial_eligible"]:
            conflicting = [key for key in FACTOR_KEYS if row[key] is not None and
                           owners[(key, json.dumps(row[key + "_cell"], sort_keys=True))] > priority[row["split"]]]
            if conflicting:
                row["spatial_eligible"] = False
                row["spatial_exclusion_reason"] = "shared_native_cell:" + ",".join(conflicting)
    shared = shared_cells(rows)
    if any(shared.values()):
        raise ValueError("Native cells still cross retained partitions")
    return {"buffer_metres_per_side": buffer_metres, "block_metres": block_metres,
            "retained_rows": dict(Counter(row["split"] for row in rows if row["spatial_eligible"])),
            "excluded_rows": dict(Counter(row["spatial_exclusion_reason"] for row in rows if not row["spatial_eligible"])),
            "shared_core_native_cells_after_exclusion": shared,
            "method": "Fixed seeded block assignment; exclude points within the per-side buffer of another partition, then purge cross-partition native cells without consulting crop labels",
            "limit": "Spatial/source-cell separation reduces dependence; no field validation or guarantee of independence at every environmental scale"}
