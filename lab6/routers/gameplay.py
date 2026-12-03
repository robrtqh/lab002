from fastapi import APIRouter

from lab6.dependencies import ServiceDep
from lab6.dto.api_error import ApiError
from lab6.dto.requests import ExpeditionRequest, InventoryRequest, PurchaseRequest
from lab6.dto.responses import (
    EquipmentChangeResponse, ExpeditionResponse, ExpeditionResultResponse, TradeResponse,
)
from lab6.routers.common import BAD_REQUEST, HERO_NOT_FOUND, INTERNAL

router = APIRouter(
    prefix="/api/v1/heroes/{heroName}", tags=["Игра"], responses={**INTERNAL, **HERO_NOT_FOUND}
)


@router.post("/purchases", response_model=TradeResponse, summary="Купить предмет",
             responses={**BAD_REQUEST,
                        409: {"model": ApiError, "description": "INSUFFICIENT_GOLD: не хватает золота"}})
def buy(heroName: str, payload: PurchaseRequest, service: ServiceDep):
    return service.buy(heroName, payload)


@router.post("/sales", response_model=TradeResponse, summary="Продать предмет из инвентаря",
             responses=BAD_REQUEST)
def sell(heroName: str, payload: InventoryRequest, service: ServiceDep):
    return service.sell(heroName, payload)


@router.post("/equipment-changes", response_model=EquipmentChangeResponse,
             summary="Экипировать предмет", responses=BAD_REQUEST,
             description="Предыдущий экипированный предмет возвращается в инвентарь.")
def equip(heroName: str, payload: InventoryRequest, service: ServiceDep):
    return service.equip(heroName, payload)


@router.post("/expeditions", response_model=ExpeditionResultResponse,
             summary="Провести экспедицию", responses=BAD_REQUEST)
def explore(heroName: str, payload: ExpeditionRequest, service: ServiceDep):
    return service.explore(heroName, payload)


@router.get("/expeditions", response_model=list[ExpeditionResponse],
            summary="Журнал экспедиций (с момента запуска сервера)")
def get_journal(heroName: str, service: ServiceDep):
    return service.get_journal(heroName)