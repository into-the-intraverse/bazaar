from fastapi import HTTPException


class ApiError(HTTPException):
    """Every error body is {"code": str, "message": str}."""

    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(status_code=status, detail={"code": code, "message": message})
