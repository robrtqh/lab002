import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from lab3.core.game_errors import HeroAlreadyExistsError, HeroNotFoundError, InsufficientGoldError
from lab3.core.unknown_code_error import UnknownCodeError
from lab6.dto.api_error import ApiError, FieldError
from lab6.errors import InventoryIndexError

LOG = logging.getLogger("lab6")

# (тип исключения, HTTP-статус, код ошибки)
KNOWN_ERRORS = [
    (HeroNotFoundError, 404, "HERO_NOT_FOUND"),
    (HeroAlreadyExistsError, 409, "HERO_NAME_TAKEN"),
    (InsufficientGoldError, 409, "INSUFFICIENT_GOLD"),
    (UnknownCodeError, 400, "UNKNOWN_CODE"),
    (InventoryIndexError, 400, "INVALID_INVENTORY_INDEX"),
]


def _error(status: int, code: str, message: str, fields=None) -> JSONResponse:
    body = ApiError(code=code, message=message, fields=fields or [])
    return JSONResponse(status_code=status, content=body.model_dump(by_alias=True))


def _handler_for(status: int, code: str):
    async def handle(request: Request, error: Exception):
        return _error(status, code, str(error))
    return handle


async def validation_error(request: Request, error: RequestValidationError):
    fields = [
        FieldError(
            field=str(item["loc"][-1]),
            message=item["msg"].removeprefix("Value error, "),
        )
        for item in error.errors()
    ]
    return _error(400, "VALIDATION_ERROR", "Проверьте поля запроса", fields)


async def http_error(request: Request, error: StarletteHTTPException):
    return _error(error.status_code, "HTTP_ERROR", str(error.detail))


async def unexpected_error(request: Request, error: Exception):
    # стектрейс только в лог сервера, клиент получает короткий ответ
    LOG.error("Ошибка при обработке %s %s", request.method, request.url.path, exc_info=error)
    return _error(500, "INTERNAL_ERROR", "Не удалось выполнить запрос")


def register_error_handlers(app: FastAPI) -> None:
    for error_type, status, code in KNOWN_ERRORS:
        app.add_exception_handler(error_type, _handler_for(status, code))
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_exception_handler(StarletteHTTPException, http_error)
    app.add_exception_handler(Exception, unexpected_error)