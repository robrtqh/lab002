from fastapi import APIRouter

from lab6.dependencies import ServiceDep
from lab6.dto.responses import HeroClassResponse, ItemResponse, LocationResponse, TacticResponse
from lab6.routers.common import INTERNAL

router = APIRouter(prefix="/api/v1", tags=["Игровой каталог"], responses=INTERNAL)


@router.get("/hero-classes", response_model=list[HeroClassResponse],
            summary="Классы героев и стартовое снаряжение")
def get_hero_classes(service: ServiceDep):
    return service.get_hero_classes()


@router.get("/locations", response_model=list[LocationResponse],
            summary="Локации и рекомендуемые уровни")
def get_locations(service: ServiceDep):
    return service.get_locations()


@router.get("/tactics", response_model=list[TacticResponse], summary="Тактики боя")
def get_tactics(service: ServiceDep):
    return service.get_tactics()


@router.get("/shop/items", response_model=list[ItemResponse], summary="Ассортимент магазина")
def get_shop(service: ServiceDep):
    return service.get_shop()