"""User-selected environmental filters, isolated from crop criteria and inference."""
import base64
import io
import math
from threading import Lock

import numpy as np
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_bounds
from shapely.geometry import mapping

from ..gis import checksum
from ..errors import AssessmentError
from ..constants import FACTOR_KEYS


class RasterFilters:
    def __init__(self, registry, displays):
        self.registry, self.displays = registry, displays
        self.lock = Lock()

    def validate(self, payload):
        if not isinstance(payload, dict) or set(payload) - {"release_id", "filters"}:
            raise AssessmentError("invalid_filter", "Submit environmental ranges or categories with a pinned release.")
        if not payload.get("release_id"):
            raise AssessmentError("invalid_filter", "Load the environmental release before filtering.")
        release = self.registry.release(payload["release_id"])["id"]
        filters = payload.get("filters")
        if not isinstance(filters, dict) or not 1 <= len(filters) <= len(FACTOR_KEYS):
            raise AssessmentError("invalid_filter", "Set at least one of the six environmental filters.")
        entries = {entry["key"]: entry for entry in self.registry.layers(release) if entry["key"] != "boundary"}
        normalized = {}
        for key, condition in filters.items():
            if key not in entries or not isinstance(condition, dict):
                raise AssessmentError("invalid_filter", "Use registered environmental factors only.")
            entry = entries[key]
            if entry["status"] != "validated":
                raise AssessmentError("filter_unavailable", "A selected environmental layer is unavailable.", 503)
            meta = entry["metadata"]
            if meta["type"] == "categorical":
                codes = condition.get("codes")
                if (set(condition) != {"codes"} or not isinstance(codes, list) or not codes or len(codes) > 100 or
                        any(type(code) is not int or str(code) not in meta["categories"] for code in codes)):
                    raise AssessmentError("invalid_filter", "Choose registered soil texture categories.")
                normalized[key] = {"codes": sorted(set(codes))}
            else:
                if set(condition) & {"bins", "ranges"}:
                    if set(condition) - {"bins", "ranges"}:
                        raise AssessmentError("invalid_filter", "Choose legend ranges and/or custom ranges.")
                    bins, ranges = condition.get("bins", []), condition.get("ranges", [])
                    if not isinstance(bins, list) or not isinstance(ranges, list) or len(ranges) > 32:
                        raise AssessmentError("invalid_filter", "Use up to 32 custom ranges per factor.")
                    breaks = meta.get("display_breaks")
                    if bins and (not isinstance(breaks, list) or len(breaks) < 2 or
                                 not all(self.finite_number(value) for value in breaks) or
                                 any(left >= right for left, right in zip(breaks, breaks[1:]))):
                        raise AssessmentError("filter_unavailable", "Registered legend ranges are unavailable for this factor.", 503)
                    if len(bins) > 100 or any(type(index) is not int or index < 0 or index >= len(breaks) - 1 for index in bins):
                        raise AssessmentError("invalid_filter", "Choose valid ranges from the registered legend.")
                    if not bins and not ranges:
                        raise AssessmentError("invalid_filter", "Select at least one legend range or enter a custom range.")
                    normalized[key] = {"bins": sorted(set(bins)), "ranges": [self.validate_range(item) for item in ranges]}
                else:
                    # Retain the original API's single custom range contract.
                    normalized[key] = self.validate_range(condition)
        return release, entries, normalized

    @classmethod
    def validate_range(cls, condition):
        if not isinstance(condition, dict) or not condition or set(condition) - {"min", "max"}:
            raise AssessmentError("invalid_filter", "Custom ranges accept minimum and maximum values only.")
        low, high = condition.get("min"), condition.get("max")
        if (low is None and high is None or
                any(value is not None and not cls.finite_number(value) for value in (low, high))):
            raise AssessmentError("invalid_filter", "Enter a finite minimum or maximum for each custom range.")
        if low is not None and high is not None and low > high:
            raise AssessmentError("invalid_filter", "Minimum values must not exceed maximum values.")
        return {"min": low, "max": high}

    @staticmethod
    def finite_number(value):
        try:
            return type(value) in (int, float) and math.isfinite(value)
        except OverflowError:
            return False

    @staticmethod
    def sample(entry, spec):
        """Sample native containing cells at map-pixel centers, without interpolation.

        Chunked coordinate transforms keep memory bounded. This display grid is
        not a new analytical dataset, farm boundary, area estimate or training set.
        """
        height, width = spec["height"], spec["width"]
        transform = from_bounds(*spec["projected_bounds"], width, height)
        values = np.full((height, width), np.nan, dtype=np.float64)
        with rasterio.open(entry["path"]) as source:
            raw = source.read(1, masked=True)
            valid_source = ~np.ma.getmaskarray(raw) & np.isfinite(raw.data)
            if source.nodata is not None:
                valid_source &= raw.data != source.nodata
            projector = Transformer.from_crs(3857, source.crs, always_xy=True)
            inverse = ~source.transform
            for start in range(0, height, 128):
                end = min(start + 128, height)
                rows, columns = np.mgrid[start:end, :width]
                x, y = transform @ (columns + .5, rows + .5)
                x, y = projector.transform(x, y)
                native_columns, native_rows = inverse @ (x, y)
                inside = (np.isfinite(native_rows) & np.isfinite(native_columns) &
                          (native_rows >= 0) & (native_rows < source.height) &
                          (native_columns >= 0) & (native_columns < source.width))
                indices = np.where(inside)
                rr = np.floor(native_rows[inside]).astype(np.int64)
                cc = np.floor(native_columns[inside]).astype(np.int64)
                valid = valid_source[rr, cc]
                values[start:end][indices[0][valid], indices[1][valid]] = raw.data[rr[valid], cc[valid]]
        return values

    def search(self, payload):
        release, entries, filters = self.validate(payload)
        with self.lock:
            _, city, spec = self.displays.specification(next(iter(filters)), release)
            transform = from_bounds(*spec["projected_bounds"], spec["width"], spec["height"])
            inside = geometry_mask([mapping(city)], out_shape=(spec["height"], spec["width"]), transform=transform, invert=True)
            available, matches = inside.copy(), inside.copy()
            versions = {}
            try:
                for key, condition in filters.items():
                    entry = entries[key]
                    if checksum(entry["path"]) != entry["checksum"]:
                        raise AssessmentError("asset_changed", "Registered environmental asset changed. Re-import it as a new release.", 503)
                    values = self.sample(entry, spec)
                    usable = np.isfinite(values)
                    if "codes" in condition:
                        usable &= np.isin(values, [int(code) for code in entry["metadata"]["categories"]])
                        match = usable & np.isin(values, condition["codes"])
                    else:
                        match = np.zeros(values.shape, dtype=bool)
                        breaks = entry["metadata"].get("display_breaks", [])
                        for index in condition.get("bins", []):
                            upper = values <= breaks[index + 1] if index == len(breaks) - 2 else values < breaks[index + 1]
                            match |= usable & (values >= breaks[index]) & upper
                        for limits in condition.get("ranges", [condition] if "min" in condition else []):
                            custom = usable.copy()
                            if limits["min"] is not None:
                                custom &= values >= limits["min"]
                            if limits["max"] is not None:
                                custom &= values <= limits["max"]
                            match |= custom
                    available &= usable
                    matches &= match
                    versions[key] = entry["checksum"]
            except (OSError, rasterio.errors.RasterioError, ValueError):
                raise AssessmentError("filter_unavailable", "Environmental filters could not be evaluated. Reload the registered data and retry.", 503) from None
            rgba = np.zeros((*inside.shape, 4), dtype=np.uint8)
            rgba[matches] = [213, 38, 122, 220]
            image = io.BytesIO()
            Image.fromarray(rgba).save(image, format="PNG")
            return {"release_id": release, "filters": filters, "versions": versions,
                    "bounds": spec["bounds"], "width": spec["width"], "height": spec["height"],
                    "projected_bounds": spec["projected_bounds"], "display_crs": "EPSG:3857",
                    "matched_pixels": int(matches.sum()), "evaluated_pixels": int(available.sum()),
                    "excluded_missing_pixels": int((inside & ~available).sum()),
                    "image_data_url": "data:image/png;base64," + base64.b64encode(image.getvalue()).decode("ascii"),
                    "color": "#d5267a", "method": "native containing cells at map-pixel centers; no interpolation",
                    "note": "Choices within each factor use OR; different selected factors use AND. Missing selected values are excluded. Highlights are map-pixel samples, not farm boundaries, area estimates or crop recommendations. Source rasters retain their documented periods."}
