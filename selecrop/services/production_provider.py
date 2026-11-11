"""Production fails explicitly until validated inference is implemented."""
from ..errors import AssessmentError
from ..validation import validate_request

class ProductionProvider:
    def assess(self, payload):
        validate_request(payload)
        raise AssessmentError("configuration_not_ready", "Assessment configuration is not ready: validated GIS assets, reviewed criteria, and evaluated pipelines are required.", 503)
