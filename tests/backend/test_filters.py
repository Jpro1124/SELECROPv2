"""Environmental filter correctness, with disposable engineering rasters and real GIS."""
import base64
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

import numpy as np
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.transform import from_bounds, from_origin
from shapely.geometry import box

from selecrop import create_app
from selecrop.services.filter_service import RasterFilters
from selecrop.gis import checksum, native_cell
from selecrop.database.registry import Registry
from selecrop.errors import AssessmentError


def pixels(result):
    return np.array(Image.open(io.BytesIO(base64.b64decode(result["image_data_url"].split(",", 1)[1]))))


class FilterEngineeringTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.registry = Registry(self.root / "test.sqlite3")
        with self.registry.connect() as db:
            db.execute("INSERT INTO releases(id,status,metadata) VALUES('engineering-filter','validated','{}')")
        self.registry.activate("engineering-filter")
        self.add_raster("ph", [[0, 1, -9999], [2, 3, 4], [5, 6, 7]])
        self.add_raster("texture", [[1, 1, 1], [2, 9, 2], [2, 2, 2]], categories={"1": "Fixture A", "2": "Fixture B"})
        spec = {"width": 3, "height": 3, "projected_bounds": [0, 0, 3, 3], "bounds": [[0, 0], [.000027, .000027]]}
        displays = Mock()
        displays.specification.return_value = (None, box(0, 0, 3, 3), spec)
        self.service = RasterFilters(self.registry, displays)

    def add_raster(self, key, values, categories=None):
        path = self.root / (key + ".tif")
        with rasterio.open(path, "w", driver="GTiff", width=3, height=3, count=1, dtype="float32", crs="EPSG:3857",
                           transform=from_origin(0, 3, 1, 1), nodata=-9999) as ds:
            ds.write(np.array(values, dtype="float32"), 1)
            # An explicit validity mask excludes a finite source value as well.
            mask = np.full((3, 3), 255, dtype="uint8")
            if key == "ph": mask[2, 2] = 0
            ds.write_mask(mask)
        meta = {"type": "categorical" if categories else "numeric", "categories": categories, "display_breaks": None if categories else [0, 2, 4, 7]}
        with self.registry.connect() as db:
            db.execute("INSERT INTO layers VALUES(?,?,?,?,?,?)", ("engineering-filter", key, str(path), checksum(path), "validated", json.dumps(meta)))

    def search(self, filters):
        return self.service.search({"release_id": "engineering-filter", "filters": filters})

    def test_inclusive_zero_and_upper_lower_limits_with_source_nodata_and_mask(self):
        result = self.search({"ph": {"min": 0, "max": 2}})
        np.testing.assert_array_equal(pixels(result)[:, :, 3] > 0, [[True, True, False], [True, False, False], [False, False, False]])
        self.assertEqual(result["matched_pixels"], 3)
        self.assertEqual(result["excluded_missing_pixels"], 2)
        self.assertEqual(result["evaluated_pixels"], 7)
        self.assertEqual(self.search({"ph": {"min": 0, "max": 0}})["matched_pixels"], 1)
        self.assertEqual(self.search({"ph": {"min": 5}})["matched_pixels"], 2)
        self.assertEqual(self.search({"ph": {"max": 0}})["matched_pixels"], 1)

    def test_combined_filters_use_and_and_exclude_unmapped_categories(self):
        result = self.search({"ph": {"min": 0, "max": 4}, "texture": {"codes": [2]}})
        np.testing.assert_array_equal(pixels(result)[:, :, 3] > 0, [[False, False, False], [True, False, True], [False, False, False]])
        self.assertEqual(result["matched_pixels"], 2)
        self.assertEqual(result["excluded_missing_pixels"], 3)
        # A missing unselected factor does not disqualify a texture-only match.
        self.assertEqual(self.search({"texture": {"codes": [1]}})["matched_pixels"], 3)

    def test_no_matches_has_transparent_image_and_valid_unknowns_remain_excluded(self):
        result = self.search({"ph": {"min": 100}})
        self.assertEqual(result["matched_pixels"], 0)
        self.assertFalse(pixels(result)[:, :, 3].any())
        self.assertEqual(result["excluded_missing_pixels"], 2)

    def test_multiple_legend_bins_and_custom_ranges_use_or_with_exact_boundaries(self):
        first = self.search({"ph": {"bins": [0]}})
        np.testing.assert_array_equal(pixels(first)[:, :, 3] > 0, [[True, True, False], [False, False, False], [False, False, False]])
        # The exact break at 2 belongs only to the upper bin, matching the renderer.
        self.assertEqual(self.search({"ph": {"bins": [1]}})["matched_pixels"], 2)
        result = self.search({"ph": {"bins": [0, 2], "ranges": [{"min": 3, "max": 3}]}})
        np.testing.assert_array_equal(pixels(result)[:, :, 3] > 0, [[True, True, False], [False, True, True], [True, True, False]])
        self.add_raster("elevation", [[0, 1, -9999], [2, 3, 4], [5, 6, 7]])
        # The final legend bin includes its exact upper bound, 7.
        self.assertEqual(self.search({"elevation": {"bins": [2]}})["matched_pixels"], 4)

    def test_multiple_categories_and_custom_ranges_preserve_and_across_factors(self):
        result = self.search({"ph": {"ranges": [{"min": 0, "max": 0}, {"min": 3, "max": 5}]}, "texture": {"codes": [1, 2]}})
        np.testing.assert_array_equal(pixels(result)[:, :, 3] > 0, [[True, False, False], [False, False, True], [True, False, False]])
        self.assertEqual(result["excluded_missing_pixels"], 3)

    def test_reject_invalid_inputs_instead_of_evaluating_arbitrary_conditions(self):
        invalid = [{}, {"boundary": {"min": 0}}, {"ph": {}}, {"ph": {"min": 3, "max": 2}},
                   {"ph": {"min": True}}, {"ph": {"min": "1"}}, {"ph": {"min": float("nan")}},
                   {"ph": {"min": 10**1000}}, {"ph": {"min": None, "max": None}},
                   {"ph": {"operator": "eval"}}, {"texture": {"codes": [9]}}, {"texture": {"codes": [True]}},
                   {"texture": {"min": 1, "max": 2}}, {"texture": {"codes": []}},
                   {"ph": {"bins": [True]}}, {"ph": {"bins": [-1]}}, {"ph": {"bins": [3]}},
                   {"ph": {"bins": ["0"]}}, {"ph": {"bins": [], "ranges": []}}, {"ph": {"ranges": [None]}},
                   {"ph": {"ranges": [{"min": 2, "max": 1}]}}, {"ph": {"ranges": [{"min": 0}] * 33}},
                   {"ph": {"bins": [0], "min": 0}}, {"ph": {"bins": None}}]
        for filters in invalid:
            with self.subTest(filters=filters), self.assertRaises(AssessmentError) as caught:
                self.search(filters)
            self.assertEqual(caught.exception.code, "invalid_filter")
        for payload in (None, [], {"filters": {"ph": {"min": 0}}}, {"release_id": "engineering-filter", "provider": "mock", "filters": {"ph": {"min": 0}}}):
            with self.assertRaises(AssessmentError): self.service.search(payload)

    def test_changed_asset_fails_explicitly_and_no_guest_or_training_rows_are_written(self):
        with open(self.root / "ph.tif", "ab") as stream: stream.write(b"changed")
        with self.assertRaises(AssessmentError) as caught: self.search({"ph": {"min": 0}})
        self.assertEqual(caught.exception.code, "asset_changed")
        with self.registry.connect() as db:
            for table in ("saved_assessments", "models", "crop_criteria"):
                self.assertEqual(db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0], 0)

    def test_pinned_release_survives_an_active_release_change_and_unavailable_factors_fail(self):
        with self.registry.connect() as db:
            db.execute("INSERT INTO releases(id,status,metadata) VALUES('new-engineering-release','validated','{}')")
        self.registry.activate("new-engineering-release")
        self.assertEqual(self.search({"ph": {"min": 0, "max": 0}})["release_id"], "engineering-filter")
        with self.registry.connect() as db:
            db.execute("UPDATE layers SET status='unavailable' WHERE release_id='engineering-filter' AND key='ph'")
        with self.assertRaises(AssessmentError) as caught: self.search({"ph": {"min": 0}})
        self.assertEqual(caught.exception.code, "filter_unavailable")


class RealFilterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.app = create_app({"TESTING": True, "DATABASE": str(Path(cls.temp.name) / "test.sqlite3"), "DISPLAY_CACHE": str(Path(cls.temp.name) / "display")})
        cls.client = cls.app.test_client()
        cls.registry = cls.app.extensions["registry"]
        cls.release = cls.registry.active()

    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()

    def test_real_mask_matches_independent_native_samples_and_city_boundary(self):
        # Codes are source-specific: Sandy clay loam was HWSD 10, OpenLandMap 6.
        categories = self.registry.layer("texture", self.release)["metadata"]["categories"]
        texture_code = next(int(code) for code, label in categories.items() if label == "Sandy clay loam")
        conditions = {"ph": {"min": 5, "max": 6}, "texture": {"codes": [texture_code]}, "slope": {"min": 0, "max": 20}}
        response = self.client.post("/api/filter-search", json={"release_id": self.release, "filters": conditions})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        result = response.get_json(); alpha = pixels(result)[:, :, 3] > 0
        self.assertEqual(result["release_id"], self.release)
        self.assertEqual(alpha.shape, (result["height"], result["width"]))
        self.assertEqual(int(alpha.sum()), result["matched_pixels"])
        self.assertGreater(result["matched_pixels"], 0)
        transform = from_bounds(*result["projected_bounds"], result["width"], result["height"])
        inverse = Transformer.from_crs(3857, 4326, always_xy=True)
        city = self.app.extensions["environment"].boundaries(self.release)["city_boundary"][0]["geometry"]
        from shapely.geometry import Point
        # Include matching pixels and samples spread over the entire rectangle.
        rows, cols = np.where(alpha)
        samples = list(zip(rows[::max(1, len(rows)//20)], cols[::max(1, len(cols)//20)]))
        samples += [(row, col) for row in range(0, result["height"], 170) for col in range(0, result["width"], 105)]
        entries = {key: self.registry.layer(key, self.release) for key in conditions}
        for row, col in samples:
            x, y = transform @ (col + .5, row + .5)
            lon, lat = inverse.transform(x, y)
            expected = city.covers(Point(lon, lat))
            for key, condition in conditions.items():
                entry = entries[key]
                value, code, reason, _ = native_cell(entry["path"], lon, lat, entry["metadata"])
                expected = expected and reason is None and (code in condition["codes"] if "codes" in condition else condition["min"] <= value <= condition["max"])
            self.assertEqual(bool(alpha[row, col]), bool(expected), (row, col))
        for key, version in result["versions"].items(): self.assertEqual(version, entries[key]["checksum"])

    def test_errors_and_isolated_prototype_production_modes(self):
        self.assertEqual(self.client.post("/api/filter-search", json={"release_id": self.release, "filters": {}}).status_code, 400)
        self.assertEqual(self.client.post("/api/filter-search", json={"release_id": "missing", "filters": {"ph": {"min": 0}}}).status_code, 409)
        for mode in ("prototype", "production"):
            previous = self.app.config["ASSESSMENT_MODE"]
            try:
                self.app.config["ASSESSMENT_MODE"] = mode
                self.assertEqual(self.client.post("/api/filter-search", json={"release_id": self.release, "filters": {"ph": {"min": 0}}}).status_code, 503)
            finally: self.app.config["ASSESSMENT_MODE"] = previous
