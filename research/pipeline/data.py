"""Read a pinned GIS release without changing the operational registry or sources."""
import csv
import json
import math
import random
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_origin, rowcol
from rasterio.warp import reproject, Resampling
from shapely.geometry import Point, box, mapping

from selecrop.constants import FACTOR_KEYS
from selecrop.data_import.environment_import import safe_path
from selecrop.gis import checksum, project_geometry, read_boundaries

RESEARCH_FACTORS = (*FACTOR_KEYS, "drainage")
UNITS = dict(zip(RESEARCH_FACTORS, ("mm/year", "degrees Celsius", "metres above sea level",
                                  "percent", "pH", "categorical code", "categorical code")))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def snapshot(database, release, manifest):
    """Validate hashes/units and bind manuscript drainage to the same source package.

    Drainage is research-only, including for fresh six-factor registries. Never
    mutate historical rows or broaden the operational factor allowlist.
    """
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        record = db.execute("SELECT * FROM releases WHERE id=?", (release,)).fetchone()
        if not record or record["status"] != "validated":
            raise ValueError("Choose an explicit validated environmental release")
        release_meta = json.loads(record["metadata"])
        layers = {row["key"]: {**dict(row), "metadata": json.loads(row["metadata"])}
                  for row in db.execute("SELECT * FROM layers WHERE release_id=?", (release,))
                  if row["key"] in (*RESEARCH_FACTORS, "boundary")}
    manifest = Path(manifest).resolve()
    if checksum(manifest) != release_meta["manifest_sha256"]:
        raise ValueError("Manifest does not match the pinned environmental release")
    package = json.loads(manifest.read_text(encoding="utf-8"))
    if "drainage" not in layers:
        root = manifest.parent
        hashes = {line.split(None, 1)[1].strip(): line.split(None, 1)[0]
                  for line in (root / "SHA256SUMS.txt").read_text().splitlines() if line.strip()}
        source = next(item for item in package["layers"] if item["id"] == "soil_drainage")
        legend = safe_path(root, "08_Soil_Drainage/drainage_legend.csv")
        if checksum(legend) != hashes[legend.relative_to(root).as_posix()]:
            raise ValueError("Research drainage legend hash mismatch")
        with legend.open(encoding="utf-8-sig", newline="") as stream:
            categories = {row["code"]: row["class"] for row in csv.DictReader(stream) if row["code"] != "0"}
        path = safe_path(root, source["path"])
        if source["sha256"] != hashes[source["path"]]:
            raise ValueError("Research drainage source receipt mismatch")
        layers["drainage"] = {"path": str(path), "checksum": source["sha256"], "status": "validated",
                              "metadata": {"type": "categorical", "unit": source["units"],
                                           "categories": categories, "legend_checksum": checksum(legend),
                                           "source": source.get("source_tags", {}), "depth": None}}
    if not set((*RESEARCH_FACTORS, "boundary")).issubset(layers):
        raise ValueError("Research requires a boundary and all seven source definitions")
    for key, entry in layers.items():
        if entry["status"] != "validated" or checksum(entry["path"]) != entry["checksum"]:
            raise ValueError(f"Source integrity failure: {key}")
        if key != "boundary":
            meta = entry["metadata"]
            if meta["unit"] != UNITS[key]:
                raise ValueError(f"Unresolved units for {key}; no automatic conversion")
            with rasterio.open(entry["path"]) as ds:
                if ds.count != 1 or ds.crs is None or ds.scales != (1.0,) or ds.offsets != (0.0,):
                    raise ValueError(f"Undecoded or invalid source: {key}")
                meta.update(crs=ds.crs.to_string(), resolution=list(ds.res), nodata=ds.nodata)
    boundaries = read_boundaries(layers["boundary"]["path"])
    return layers, boundaries, release_meta


def grid_points(city, cell_size=1000, seed=42):
    """One uniform random point in every positive-area clipped UTM52N cell.

    Rejection sampling uses each intersection's bounds, including coastal cells.
    An exhausted draw budget fails explicitly instead of substituting a centroid.
    """
    if not math.isfinite(cell_size) or cell_size <= 0:
        raise ValueError("Cell size must be positive and finite")
    city_utm = project_geometry(city, 4326, 32652)
    left, bottom, right, top = city_utm.bounds
    columns = range(math.floor(left / cell_size), math.ceil(right / cell_size))
    rows = range(math.floor(bottom / cell_size), math.ceil(top / cell_size))
    if len(columns) * len(rows) > 100000:
        raise ValueError("More than 100,000 grid cells; choose a coarser explicit sampling plan")
    inverse = Transformer.from_crs(32652, 4326, always_xy=True)
    result = []
    for row in rows:
        for column in columns:
            part = city_utm.intersection(box(column * cell_size, row * cell_size,
                                             (column + 1) * cell_size, (row + 1) * cell_size))
            if part.is_empty or part.area <= 0:
                continue
            rng = random.Random(f"{seed}:{column}:{row}")
            xmin, ymin, xmax, ymax = part.bounds
            for _ in range(100000):
                x, y = rng.uniform(xmin, xmax), rng.uniform(ymin, ymax)
                if part.covers(Point(x, y)):
                    lon, lat = inverse.transform(x, y)
                    # Projection roundoff at an exact edge must not create an outside point.
                    if city.covers(Point(lon, lat)):
                        break
            else:
                raise ValueError(f"Could not sample cell {column}:{row}; no substitute point used")
            result.append({"point_id": f"{column}:{row}", "grid_column": column, "grid_row": row,
                           "easting": x, "northing": y, "longitude": lon, "latitude": lat})
    return result


def geographic_split(points, cell_size, block_size=5000, seed=42):
    if not math.isfinite(block_size) or block_size < cell_size or not math.isclose(block_size / cell_size, round(block_size / cell_size)):
        raise ValueError("Block size must be an integer multiple of cell size")
    for point in points:
        point["block_id"] = f"{math.floor(point['easting'] / block_size)}:{math.floor(point['northing'] / block_size)}"
    blocks = sorted({point["block_id"] for point in points})
    if len(blocks) < 5:
        raise ValueError("At least five geographic blocks are needed for the 60/20/20 split")
    random.Random(seed).shuffle(blocks)
    validation = max(1, round(len(blocks) * .2))
    testing = max(1, round(len(blocks) * .2))
    assignment = {block: "validation" if index < validation else "test" if index < validation + testing else "train"
                  for index, block in enumerate(blocks)}
    for point in points:
        point["split"] = assignment[point["block_id"]]
    return assignment


def extract(points, layers):
    """Vectorized native containing-cell extraction; masks never turn into zero."""
    for key in RESEARCH_FACTORS:
        entry = layers[key]
        with rasterio.open(entry["path"]) as ds:
            raw = ds.read(1, masked=True)
            projector = Transformer.from_crs(4326, ds.crs, always_xy=True)
            x, y = projector.transform([p["longitude"] for p in points], [p["latitude"] for p in points], errcheck=True)
            rows, columns = rowcol(ds.transform, x, y)
            rows, columns = rows.astype(int), columns.astype(int)
            for point, row, column in zip(points, rows, columns):
                value = code = None
                reason = "outside_raster_coverage"
                cell = None
                if 0 <= row < ds.height and 0 <= column < ds.width:
                    cell = {"row": int(row), "column": int(column)}
                    sample = raw[row, column]
                    reason = "source_nodata"
                    if not np.ma.is_masked(sample) and np.isfinite(sample):
                        value, reason = float(sample), None
                        if entry["metadata"]["type"] == "categorical":
                            code = int(value) if value.is_integer() else None
                            value = entry["metadata"]["categories"].get(str(code))
                            if value is None:
                                reason = "unmapped_category"
                point[key] = value
                point[f"{key}_missing_reason"] = reason
                point[f"{key}_cell"] = cell
                if entry["metadata"]["type"] == "categorical":
                    point[f"{key}_code"] = code
    return points


def prepare_grids(layers, city, output, resolution=250):
    """Aligned, clipped research derivatives; native sources still supply rows.

    Nearest neighbour preserves source categories/values and gaps. These common
    grid copies do not add analytical detail to the coarse climate products.
    Existing supplied percent slope is retained, never derived from a resampled DEM.
    """
    if not math.isfinite(resolution) or resolution < 30:
        raise ValueError("Research derivative resolution must be finite and at least 30 metres")
    city = project_geometry(city, 4326, 32652)
    left, bottom, right, top = city.bounds
    left, top = math.floor(left / resolution) * resolution, math.ceil(top / resolution) * resolution
    width, height = math.ceil((right - left) / resolution), math.ceil((top - bottom) / resolution)
    if width * height > 20000000:
        raise ValueError("Research derivative grid is too large")
    transform = from_origin(left, top, resolution, resolution)
    inside = geometry_mask([mapping(city)], out_shape=(height, width), transform=transform, invert=True)
    output.mkdir(parents=True)
    report = {}
    for key in RESEARCH_FACTORS:
        target = output / f"{key}.tif"
        values = np.full((height, width), -9999, dtype="float32")
        with rasterio.open(layers[key]["path"]) as source:
            source_values = source.read(1, masked=True).astype("float32").filled(-9999)
            source_values[~np.isfinite(source_values)] = -9999
            reproject(source_values, values, src_transform=source.transform, src_crs=source.crs,
                      src_nodata=-9999, dst_transform=transform, dst_crs="EPSG:32652", dst_nodata=-9999,
                      resampling=Resampling.nearest)
        values[~inside] = -9999
        with rasterio.open(target, "w", driver="GTiff", width=width, height=height, count=1,
                           dtype="float32", crs="EPSG:32652", transform=transform, nodata=-9999, compress="deflate") as ds:
            ds.write(values, 1)
            ds.update_tags(unit=UNITS[key], source_sha256=layers[key]["checksum"],
                           purpose="research derivative; sample native sources", resampling="nearest",
                           mask="Mati polygon cell centres; source gaps retained")
        report[key] = {"file": target.name, "sha256": checksum(target), "unit": UNITS[key],
                       "missing_inside_cells": int((inside & (values == -9999)).sum())}
    return {"crs": "EPSG:32652", "resolution_metres": resolution, "shape": [height, width], "layers": report}
