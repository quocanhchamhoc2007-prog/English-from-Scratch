from typing import Any, List, Optional


class AppError(Exception):
    """Base application exception rendered consistently by global error handler."""

    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR",
        status_code: int = 400,
        details: Optional[List[Any]] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or []


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Bạn cần đăng nhập để thực hiện thao tác này.") -> None:
        super().__init__(message=message, code="UNAUTHORIZED", status_code=401)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Bạn không có quyền truy cập tài nguyên này.") -> None:
        super().__init__(message=message, code="FORBIDDEN", status_code=403)


class NotFoundError(AppError):
    def __init__(self, message: str = "Không tìm thấy dữ liệu yêu cầu.") -> None:
        super().__init__(message=message, code="NOT_FOUND", status_code=404)


class ConflictError(AppError):
    def __init__(self, message: str = "Dữ liệu đã tồn tại hoặc xung đột trạng thái.") -> None:
        super().__init__(message=message, code="CONFLICT", status_code=409)


class ValidationAppError(AppError):
    def __init__(self, message: str = "Dữ liệu đầu vào không hợp lệ.", details: Optional[List[Any]] = None) -> None:
        super().__init__(message=message, code="VALIDATION_ERROR", status_code=422, details=details)


class RateLimitError(AppError):
    def __init__(self, message: str = "Bạn thao tác quá nhanh. Vui lòng thử lại sau ít phút.") -> None:
        super().__init__(message=message, code="RATE_LIMITED", status_code=429)


class AIServiceError(AppError):
    def __init__(self, message: str = "Dịch vụ AI tạm thời không khả dụng.", status_code: int = 503) -> None:
        super().__init__(message=message, code="AI_SERVICE_ERROR", status_code=status_code)
