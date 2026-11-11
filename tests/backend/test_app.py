import unittest
from copy import deepcopy
from selecrop import create_app
from selecrop.services.mock_provider import MockProvider


class PrototypeTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app({"TESTING": True, "ASSESSMENT_MODE": "prototype"}).test_client()
        self.point = {"latitude": 6.955, "longitude": 126.216}

    def post(self, **extras):
        return self.client.post("/api/assess", json={**self.point, **extras})

    def test_public_pages_and_original_logo(self):
        for path in ("/", "/assess", "/criteria", "/help", "/admin", "/api/criteria", "/api/sources"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)
        response = self.client.get("/brand/logo.png")
        self.assertEqual(response.mimetype, "image/png")
        self.assertTrue(response.data.startswith(b"\x89PNG"))
        response.close()

    def test_multiple_passing_crops_are_retained(self):
        data = self.post().get_json()
        self.assertEqual(data["recommended_crop_ids"], ["cacao", "robusta"])
        self.assertEqual(len(data["crops"]), 3)
        self.assertTrue(all(len(crop["comparisons"]) == 7 for crop in data["crops"]))
        self.assertEqual(data["location"]["city_validity"], "unverified")
        self.assertTrue(data["values_simulated"] and data["results_simulated"])
        self.assertIn("Prototype", data["warning"])

    def test_each_shared_missing_factor_makes_all_crops_insufficient(self):
        for key, *_ in MockProvider.FACTORS:
            with self.subTest(key=key):
                data = self.post(scenario="missing", missing_factor=key).get_json()
                self.assertEqual(data["missing_factors"], [key])
                self.assertFalse(data["complete"])
                self.assertFalse(data["recommended_crop_ids"])
                self.assertTrue(all(crop["criteria_status"] == "insufficient_data" for crop in data["crops"]))
                factor = next(f for f in data["factors"] if f["key"] == key)
                self.assertIsNone(factor["value"])
                self.assertTrue(factor["missing_reason"])

    def test_zero_is_a_valid_value_and_no_crop_passes(self):
        data = self.post(scenario="none").get_json()
        rainfall = next(f for f in data["factors"] if f["key"] == "rainfall")
        self.assertEqual(rainfall["value"], 0)
        self.assertTrue(rainfall["available"])
        self.assertTrue(data["complete"])
        self.assertEqual(data["recommended_crop_ids"], [])
        self.assertTrue(all(crop["criteria_status"] == "fails_one_or_more" for crop in data["crops"]))
        self.assertTrue(all("rainfall" in crop["limiting_factors"] for crop in data["crops"]))

    def test_coordinates_reject_invalid_types_ranges_and_nonfinite_values(self):
        for value in (None, True, "6.955", [], {}, 91, -91, float("nan"), float("inf")):
            with self.subTest(value=value):
                self.assertEqual(self.client.post("/api/assess", json={**self.point, "latitude": value}).status_code, 400)
        self.assertEqual(self.client.post("/api/assess", json={**self.point, "longitude": 181}).status_code, 400)
        self.assertEqual(self.client.post("/api/assess", json=[]).status_code, 400)
        self.assertEqual(self.client.post("/api/assess", data="bad", content_type="application/json").status_code, 400)

    def test_coordinate_edges_and_zero_remain_valid_but_boundary_unverified(self):
        for latitude, longitude in ((0, 0), (90, 180), (-90, -180)):
            response = self.client.post("/api/assess", json={"latitude": latitude, "longitude": longitude})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.get_json()["location"]["city_validity"], "unverified")

    def test_outside_service_and_release_errors_are_distinct(self):
        for extras, code, status in (({"scenario": "outside"}, "outside_city_demo", 422),
                                     ({"scenario": "error"}, "service_error", 503),
                                     ({"release_id": "obsolete"}, "refresh_required", 409),
                                     ({"scenario": "invalid"}, "invalid_scenario", 400)):
            with self.subTest(code=code):
                response = self.post(**extras)
                self.assertEqual(response.status_code, status)
                self.assertEqual(response.get_json()["error"], code)
                self.assertNotIn("crops", response.get_json())

    def test_reproducible_profile_and_assessment_under_pinned_release(self):
        environment = self.client.post("/api/environment", json=self.point).get_json()
        data = self.post(release_id=environment["versions"]["release"]).get_json()
        self.assertEqual(environment["factors"], data["factors"])
        self.assertEqual(environment["versions"], data["versions"])
        second = self.post().get_json()
        first = deepcopy(data)
        del first["request_id"], second["request_id"]
        self.assertEqual(first, second)

    def test_production_never_silently_falls_back_to_mock(self):
        client = create_app({"TESTING": True, "ASSESSMENT_MODE": "production"}).test_client()
        response = client.post("/api/assess", json=self.point)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_json()["error"], "configuration_not_ready")
        self.assertNotIn("factors", response.get_json())

    def test_criteria_are_draft_and_models_are_unavailable(self):
        data = self.client.get("/api/criteria").get_json()
        self.assertEqual(data["status"], "not_reviewed")
        self.assertTrue(all(crop["rules"] is None for crop in data["crops"]))
        self.assertTrue(all(not crop["model"]["available"] for crop in self.post().get_json()["crops"]))
        self.assertEqual(self.client.post("/admin").status_code, 405)


if __name__ == "__main__":
    unittest.main()
