from lab6.dto.base import ApiModel


class FieldError(ApiModel):
    field: str
    message: str


class ApiError(ApiModel):
    """Тело ответа при ошибке: code для программы, message для игрока."""
    code: str
    message: str
    fields: list[FieldError]