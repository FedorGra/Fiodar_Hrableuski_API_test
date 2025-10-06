from typing import Dict, Any, List
from jsonschema import validate, ValidationError
import re


class APIValidators:
    """Collection of API response validators"""

    @staticmethod
    def validate_status_code(response, expected_code: int):
        """Validate HTTP status code"""
        assert response.status_code == expected_code, \
            f"Expected status code {expected_code}, got {response.status_code}"

    @staticmethod
    def validate_json_response(response):
        """Validate response is valid JSON"""
        try:
            response.json()
            return True
        except ValueError:
            raise AssertionError("Response is not valid JSON")

    @staticmethod
    def validate_response_time(response, max_time_ms: int = 3000):
        """Validate response time is within acceptable limits"""
        response_time = response.elapsed.total_seconds() * 1000
        assert response_time < max_time_ms, \
            f"Response time {response_time}ms exceeds maximum {max_time_ms}ms"

    @staticmethod
    def validate_required_fields(data: Dict, required_fields: List[str]):
        """Validate all required fields are present"""
        missing_fields = [field for field in required_fields if field not in data]
        assert not missing_fields, \
            f"Missing required fields: {missing_fields}"

    @staticmethod
    def validate_field_type(data: Dict, field: str, expected_type: type):
        """Validate field has expected type"""
        if field in data:
            assert isinstance(data[field], expected_type), \
                f"Field '{field}' should be {expected_type.__name__}, got {type(data[field]).__name__}"

    @staticmethod
    def validate_non_empty(data: Any):
        """Validate data is not empty"""
        assert data, "Response data is empty"

    @staticmethod
    def validate_positive_number(value, field_name: str):
        """Validate number is positive"""
        assert isinstance(value, (int, float)), \
            f"{field_name} should be numeric, got {type(value).__name__}"
        assert value >= 0, \
            f"{field_name} should be non-negative, got {value}"

    @staticmethod
    def validate_string_format(value: str, pattern: str, field_name: str):
        """Validate string matches regex pattern"""
        assert re.match(pattern, value), \
            f"{field_name} '{value}' doesn't match expected format"

    @staticmethod
    def validate_array_not_empty(data: List, field_name: str):
        """Validate array contains at least one element"""
        assert isinstance(data, list), \
            f"{field_name} should be a list, got {type(data).__name__}"
        assert len(data) > 0, \
            f"{field_name} array is empty"

    @staticmethod
    def validate_error_response(data: Dict):
        """Validate error response structure"""
        assert "error" in data or "status" in data, \
            "Error response should contain 'error' or 'status' field"


class SchemaValidators:
    """JSON Schema validators for API responses"""

    COIN_SCHEMA = {
        "type": "object",
        "required": ["id", "symbol", "name"],
        "properties": {
            "id": {"type": "string"},
            "symbol": {"type": "string"},
            "name": {"type": "string"}
        }
    }

    COIN_DETAILS_SCHEMA = {
        "type": "object",
        "required": ["id", "symbol", "name", "market_data"],
        "properties": {
            "id": {"type": "string"},
            "symbol": {"type": "string"},
            "name": {"type": "string"},
            "market_data": {"type": "object"}
        }
    }

    PRICE_SCHEMA = {
        "type": "object",
        "patternProperties": {
            ".*": {
                "type": "object",
                "patternProperties": {
                    ".*": {"type": "number"}
                }
            }
        }
    }

    @staticmethod
    def validate_schema(data: Dict, schema: Dict):
        """Validate data against JSON schema"""
        try:
            validate(instance=data, schema=schema)
        except ValidationError as e:
            raise AssertionError(f"Schema validation failed: {e.message}")