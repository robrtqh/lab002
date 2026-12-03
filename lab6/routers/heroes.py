from urllib.parse import quote

from fastapi import APIRouter, Response

from lab6.dependencies import ServiceDep
from lab6.dto.api_error import ApiError
from lab6.dto.requests import CreateHeroRequest
from lab6.dto.responses import HeroResponse
from lab6.routers.common import BAD_REQUEST, HERO_NOT_FOUND, INTERNAL

router = APIRouter(prefix="/api/v1/heroes", tags=["Герои"], responses=INTERNAL)


@router.get("", response_model=list[HeroResponse], summary="Список героев")
def get_heroes(service: ServiceDep):
    return service.get_heroes()


@router.get("/{heroName}", response_model=HeroResponse, responses=HERO_NOT_FOUND,
            summary="Герой, инвентарь, экипировка и достижения")
def get_hero(heroName: str, service: ServiceDep):  # имя параметра совпадает с контрактом
    return service.get_hero(heroName)


@router.post(
    "", response_model=HeroResponse, status_code=201, summary="Создать героя",
    responses={
        **BAD_REQUEST,
        201: {"description": "Герой создан",
              "headers": {"Location": {"description": "Адрес созданного героя",
                                       "schema": {"type": "string"}}}},
        409: {"model": ApiError, "description": "HERO_NAME_TAKEN: имя уже занято"},
    },
)
def create_hero(payload: CreateHeroRequest, response: Response, service: ServiceDep):
    hero = service.create_hero(payload)
    response.headers["Location"] = f"/api/v1/heroes/{quote(hero.name, safe='')}"
    return hero