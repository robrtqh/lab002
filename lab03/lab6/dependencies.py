from typing import Annotated

from fastapi import Depends, Request

from lab6.service import GameApiService


def get_service(request: Request) -> GameApiService:
    return request.app.state.service


ServiceDep = Annotated[GameApiService, Depends(get_service)]