"""Checksum-keyed EPSG:3857 PNG derivatives; never analytical inputs."""
import hashlib
import json
from pathlib import Path
from threading import Lock
import numpy as np
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_bounds
from rasterio.warp import reproject, Resampling
from shapely.geometry import mapping
from ..gis import checksum, project_geometry
from ..errors import AssessmentError


class Displays:
    def __init__(self, registry, environment, cache):
        self.registry, self.environment, self.cache = registry, environment, Path(cache)
        self.lock = Lock()
        with registry.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS display_products(release_id TEXT,key TEXT,style_version TEXT,path TEXT,checksum TEXT,metadata TEXT,PRIMARY KEY(release_id,key,style_version))")

    def specification(self, key, release=None):
        entry = self.registry.layer(key, release)
        if key == "boundary" or entry["status"] != "validated":
            raise AssessmentError("layer_unavailable", "This registered layer is unavailable.", 404)
        boundary = self.registry.layer("boundary", entry["release_id"])
        style = hashlib.sha256(json.dumps({"renderer": "mercator-overlay-v1", "legend": entry["metadata"]["legend"],
                                          "breaks": entry["metadata"].get("display_breaks"), "height": 2048}, sort_keys=True).encode()).hexdigest()[:16]
        city = self.environment.boundaries(entry["release_id"])["city_boundary"][0]["geometry"]
        projected = project_geometry(city, 4326, 3857)
        left, bottom, right, top = projected.bounds
        inverse = Transformer.from_crs(3857, 4326, always_xy=True)
        west, south = inverse.transform(left, bottom)
        east, north = inverse.transform(right, top)
        width = max(1, round(2048 * (right-left)/(top-bottom)))
        return entry, projected, {"style_version": style, "bounds": [[south, west], [north, east]],
                                  "projected_bounds": [left, bottom, right, top], "width": width, "height": 2048,
                                  "display_crs": "EPSG:3857", "resampling": entry["metadata"]["display_resampling"],
                                  "cache_key": f"{entry['checksum']}/{boundary['checksum']}-{style}"}

    def generate(self, key, release=None):
        entry, city, spec = self.specification(key, release)
        if checksum(entry["path"]) != entry["checksum"]:
            raise AssessmentError("asset_changed", "Registered source changed. Re-import as a new release.", 503)
        directory = self.cache / spec["cache_key"]
        png = directory / "overlay.png"
        with self.lock:
            with self.registry.connect() as db:
                cached = db.execute("SELECT checksum FROM display_products WHERE release_id=? AND key=? AND style_version=?", (entry["release_id"], key, spec["style_version"])).fetchone()
            if cached and png.is_file() and checksum(png) == cached[0]:
                return png, spec, cached[0]
            height, width = spec["height"], spec["width"]
            target_transform = from_bounds(*spec["projected_bounds"], width, height)
            target = np.full((height, width), -9999, dtype=np.float32)
            validity = np.zeros((height, width), dtype=np.uint8)
            with rasterio.open(entry["path"]) as ds:
                raw = ds.read(1, masked=True)
                valid = (~np.ma.getmaskarray(raw) & np.isfinite(raw.data)).astype(np.uint8)
                reproject(raw.filled(ds.nodata), target, src_transform=ds.transform, src_crs=ds.crs,
                          src_nodata=ds.nodata, dst_transform=target_transform, dst_crs="EPSG:3857", dst_nodata=-9999,
                          resampling=Resampling.nearest if entry["metadata"]["type"] == "categorical" else Resampling.bilinear)
                reproject(valid, validity, src_transform=ds.transform, src_crs=ds.crs,
                          dst_transform=target_transform, dst_crs="EPSG:3857", resampling=Resampling.nearest)
            inside = geometry_mask([mapping(city)], out_shape=target.shape, transform=target_transform, invert=True)
            usable = inside & (validity == 1) & (target != -9999) & np.isfinite(target)
            rgba = np.zeros((height, width, 4), dtype=np.uint8)
            rgba[inside] = [160, 160, 160, 230]
            meta = entry["metadata"]
            if meta["type"] == "categorical":
                for item in meta["legend"]:
                    if "code" in item and str(item["code"]) in meta["categories"]:
                        rgba[usable & (target == item["code"])] = self.color(item["color"])
            else:
                breaks = np.array(meta["display_breaks"])
                indices = np.clip(np.searchsorted(breaks[1:-1], target, side="right"), 0, 4)
                for index, item in enumerate(meta["legend"][:5]):
                    rgba[usable & (indices == index)] = self.color(item["color"])
            directory.mkdir(parents=True, exist_ok=True)
            temp = directory / "overlay.tmp.png"
            Image.fromarray(rgba).save(temp)
            temp.replace(png)
            digest = checksum(png)
            with self.registry.connect() as db:
                db.execute("INSERT OR REPLACE INTO display_products VALUES(?,?,?,?,?,?)", (entry["release_id"], key, spec["style_version"], str(png.resolve()), digest, json.dumps(spec)))
            return png, spec, digest

    @staticmethod
    def color(hexadecimal):
        return [int(hexadecimal[index:index+2], 16) for index in (1, 3, 5)] + [255]

    def layers(self, release=None):
        release = self.registry.release(release)["id"]
        result = []
        for entry in self.registry.layers(release):
            if entry["key"] == "boundary":
                continue
            meta = entry["metadata"]
            available = entry["status"] == "validated"
            spec = self.specification(entry["key"], release)[2] if available else {}
            result.append({"key": entry["key"], "label": meta["label"], "available": available, "reason": None if available else "Asset validation failed",
                           "version": entry["checksum"], "type": meta["type"], "unit": meta["unit"], "source": meta["source"],
                           "period": meta.get("period"), "depth": meta.get("depth"), "resolution": meta.get("resolution"), "crs": meta.get("crs"),
                           "nodata": meta.get("nodata"), "counts": meta.get("counts"), "minimum": meta.get("minimum"), "maximum": meta.get("maximum"),
                           "mask_policy": meta.get("mask_policy", "cell_centres"), "coverage_note": meta.get("coverage_note"),
                           "categories": meta.get("categories"), "legend": meta.get("legend", []), "display_breaks": meta.get("display_breaks"),
                           "breaks_method": meta.get("breaks_method"), "resampling": meta.get("display_resampling"), "style_version": spec.get("style_version"),
                           "bounds": spec.get("bounds"), "image_url": f"/api/overlays/{entry['key']}.png?release_id={release}" if available else None})
        return {"release_id": release, "active_release": self.registry.active(), "layers": result,
                "boundary": self.registry.layer("boundary", release)["metadata"],
                "note": "Display breaks represent environmental values, not crop requirements. No Data is grey inside the study boundary; outside is transparent."}
