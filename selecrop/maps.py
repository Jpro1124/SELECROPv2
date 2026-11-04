"""Place search and environmental overlay metadata, independent of assessment rules."""
from collections import OrderedDict
from copy import deepcopy
import json
import math
import re
from threading import Lock
from time import monotonic
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError
from .services import AssessmentError, MockProvider


class PlaceSearch:
    """Low-volume, explicit-submit Photon search with cache and request throttling."""
    def __init__(self, endpoint="https://photon.komoot.io/api/", opener=urlopen, clock=monotonic):
        self.endpoint, self.opener, self.clock = endpoint, opener, clock
        self.cache = OrderedDict()
        self.lock = Lock()
        self.last_request = -float("inf")

    def search(self, query):
        query = " ".join(query.split())
        if not 2 <= len(query) <= 120:
            raise AssessmentError("invalid_query", "Enter 2–120 characters to search places in Mati City.")
        cache_key = query.casefold()
        with self.lock:
            now = self.clock()
            if cache_key in self.cache and now - self.cache[cache_key][0] < 86400:
                return deepcopy(self.cache[cache_key][1])
            if now - self.last_request < 1:
                raise AssessmentError("search_rate_limit", "Please wait a moment before searching again.", 429)
            self.last_request = now
            params = urlencode({"q": query, "lat": 6.955, "lon": 126.216, "limit": 15,
                                "countrycode": "PH", "lang": "en"})
            req = Request(self.endpoint + "?" + params, headers={"User-Agent": "SELECROP/0.2.0 (local research prototype)", "Accept": "application/json"})
            try:
                with self.opener(req, timeout=8) as response:
                    payload = json.loads(response.read(524288))
                if not isinstance(payload, dict) or not isinstance(payload.get("features"), list):
                    raise ValueError("Invalid place response")
                places = self.normalize(payload["features"])
            except (URLError, TimeoutError, OSError, ValueError, TypeError):
                raise AssessmentError("search_unavailable", "Place search is unavailable. Try again or select a point on the map.", 503) from None
            result = {"places": places, "source": "Photon / OpenStreetMap", "city_validity": "unverified",
                      "note": "Results filtered by Mati city address labels. Actual city membership still requires validated geometry."}
            self.cache[cache_key] = (now, result)
            self.cache.move_to_end(cache_key)
            while len(self.cache) > 128:
                self.cache.popitem(last=False)
            return deepcopy(result)

    @staticmethod
    def normalize(features):
        places, seen = [], set()
        for feature in features:
            if not isinstance(feature, dict):
                continue
            props, geometry = feature.get("properties"), feature.get("geometry")
            if not isinstance(props, dict) or not isinstance(geometry, dict):
                continue
            city = str(props.get("city", "")).strip().casefold()
            if city not in {"mati", "mati city", "city of mati"} or str(props.get("countrycode", "")).casefold() != "ph":
                continue
            coordinates = geometry.get("coordinates")
            if geometry.get("type") != "Point" or not isinstance(coordinates, list) or len(coordinates) < 2:
                continue
            longitude, latitude = coordinates[:2]
            if any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) for value in (latitude, longitude)):
                continue
            if abs(latitude) > 90 or abs(longitude) > 180 or (latitude, longitude) in seen:
                continue
            seen.add((latitude, longitude))
            name = str(props.get("name") or props.get("street") or "Selected place")[:160]
            address = ", ".join(str(props[key]) for key in ("district", "city", "state", "country") if props.get(key))
            postcode = str(props["postcode"])[:20] if props.get("postcode") else None
            places.append({"name": name, "address": address[:300], "postcode": postcode,
                           "latitude": latitude, "longitude": longitude})
        return places[:6]


def environmental_layers(configured):
    """Only expose trusted, verified tile sources with versions and legends."""
    layers = []
    for definition in MockProvider.factor_definitions():
        key = definition["key"]
        entry = configured.get(key, {}) if isinstance(configured, dict) else {}
        if not isinstance(entry, dict):
            entry = {}
        url = entry.get("tile_url")
        legend = entry.get("legend", [])
        legend_valid = isinstance(legend, list) and bool(legend) and all(
            isinstance(item, dict) and isinstance(item.get("label"), str) and
            re.fullmatch(r"#[0-9a-fA-F]{6}", str(item.get("color", ""))) for item in legend)
        available = bool(entry.get("verified") is True and isinstance(url, str) and
                         (url.startswith("https://") or url.startswith("/static/")) and
                         isinstance(entry.get("version"), str) and entry.get("version") and
                         isinstance(entry.get("attribution"), str) and entry.get("attribution") and legend_valid)
        layers.append({"key": key, "label": definition["label"], "available": available,
                       "tile_url": url if available else None, "version": entry.get("version") if available else None,
                       "attribution": entry.get("attribution") if available else None,
                       "legend": legend if available else [],
                       "reason": None if available else "Dataset not available"})
    return layers
