import io
import json
import unittest
from unittest.mock import Mock, patch
from urllib.error import URLError
from selecrop import create_app
from selecrop.services.place_search_service import PlaceSearch
from selecrop.services.mock_provider import environmental_layers
from selecrop.errors import AssessmentError


def feature(city="Mati", postcode="8200", coordinates=None):
    return {"properties": {"name": "Dahican", "city": city, "countrycode": "PH", "postcode": postcode},
            "geometry": {"type": "Point", "coordinates": coordinates or [126.27, 6.95]}}


class MapServicesTests(unittest.TestCase):
    def test_city_filter_coordinate_order_postcode_and_malformed_records(self):
        found = PlaceSearch.normalize([feature(), feature("Tagum"), feature(), None, feature("Mati", coordinates=[180.1, 7])])
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["latitude"], 6.95)
        self.assertEqual(found[0]["longitude"], 126.27)
        self.assertEqual(found[0]["postcode"], "8200")
        self.assertIsNone(PlaceSearch.normalize([feature(postcode=None)])[0]["postcode"])
        self.assertEqual(PlaceSearch.normalize([feature(coordinates=[float("nan"), 7])]), [])

    def test_search_caches_results_and_throttles_different_requests(self):
        opener = Mock(side_effect=lambda *args, **kwargs: io.BytesIO(json.dumps({"features": [feature()]}).encode()))
        service = PlaceSearch(opener=opener, clock=lambda: 5)
        first = service.search("Dahican")
        self.assertEqual(service.search(" dahican "), first)
        self.assertEqual(opener.call_count, 1)
        self.assertIn("countrycode=PH", opener.call_args.args[0].full_url)
        with self.assertRaises(AssessmentError) as caught:
            service.search("Matiao")
        self.assertEqual(caught.exception.http_status, 429)

    def test_network_failure_returns_a_clear_service_error(self):
        service = PlaceSearch(opener=Mock(side_effect=URLError("private internal error")))
        with self.assertRaises(AssessmentError) as caught:
            service.search("Dahican")
        self.assertEqual(caught.exception.code, "search_unavailable")
        self.assertNotIn("private", str(caught.exception))

    def test_layers_require_verified_tiles_versions_attribution_and_legend(self):
        self.assertEqual(len(environmental_layers({})), 7)
        self.assertTrue(all(not layer["available"] for layer in environmental_layers({})))
        valid = {"verified": True, "tile_url": "https://example.org/{z}/{x}/{y}.png", "version": "test-layer",
                 "attribution": "Test source", "legend": [{"color": "#24583c", "label": "Test class"}]}
        self.assertTrue(environmental_layers({"rainfall": valid})[0]["available"])
        for field in ("verified", "tile_url", "version", "attribution", "legend"):
            invalid = dict(valid)
            invalid.pop(field)
            with self.subTest(field=field):
                self.assertFalse(environmental_layers({"rainfall": invalid})[0]["available"])
        self.assertTrue(all(not layer["available"] for layer in environmental_layers({"terrain": valid})))

    def test_routes_expose_search_errors_and_layer_availability(self):
        client = create_app({"TESTING": True}).test_client()
        self.assertEqual(client.get("/api/places?q=x").status_code, 400)
        with patch.object(PlaceSearch, "search", return_value={"places": [], "source": "Photon / OpenStreetMap"}):
            self.assertEqual(client.get("/api/places?q=Dahican").get_json()["places"], [])
        self.assertEqual(len(client.get("/api/layers").get_json()["layers"]), 7)
