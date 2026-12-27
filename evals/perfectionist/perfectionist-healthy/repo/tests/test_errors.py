from src.api.errors import ApiError


def test_error_shape():
    assert ApiError(404, "not_found", "No invoice").detail == {"code": "not_found", "message": "No invoice"}
