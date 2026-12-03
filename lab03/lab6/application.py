import os
from pathlib import Path

from fastapi import FastAPI

from lab3.game.game_facade import GameFacade
from lab6.error_handlers import register_error_handlers
from lab6.routers import catalog, gameplay, heroes
from lab6.service import GameApiService


def _clean_openapi(app: FastAPI) -> None:
    original = app.openapi

    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema
        schema = original()
        for path in schema["paths"].values():
            for operation in path.values():
                operation["responses"].pop("422", None)
        schemas = schema.get("components", {}).get("schemas", {})
        schemas.pop("HTTPValidationError", None)
        schemas.pop("ValidationError", None)
        return schema

    app.openapi = custom_openapi


def create_app(save_file: Path | None = None) -> FastAPI:
    if save_file is None:
        save_file = Path(os.environ.get("GAME_SAVE_FILE", "saves/api-heroes.json"))

    app = FastAPI(
        title="API нашей замечательной игры", version="1.0.0",
        docs_url="/docs", openapi_url="/openapi", redoc_url=None,
    )
    app.state.service = GameApiService(GameFacade(save_file))
    register_error_handlers(app)
    for router in (catalog.router, heroes.router, gameplay.router):
        app.include_router(router)
    _clean_openapi(app)
    return app