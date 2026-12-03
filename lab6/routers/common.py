from lab6.dto.api_error import ApiError

INTERNAL = {500: {"model": ApiError, "description": "Внутренняя ошибка сервера"}}
HERO_NOT_FOUND = {404: {"model": ApiError, "description": "HERO_NOT_FOUND: герой не найден"}}
BAD_REQUEST = {
    400: {
        "model": ApiError,
        "description": "VALIDATION_ERROR, UNKNOWN_CODE или INVALID_INVENTORY_INDEX",
    }
}