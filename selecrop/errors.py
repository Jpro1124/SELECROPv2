"""Errors shared by routes, GIS, imports and services."""
class AssessmentError(Exception):
    def __init__(self, code, message, http_status=400):
        super().__init__(message)
        self.code = code
        self.http_status = http_status
