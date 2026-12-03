import functools
import threading

from lab3.game.game_facade import GameFacade
from lab3.hero.hero import Hero
from lab6.dto.requests import CreateHeroRequest, ExpeditionRequest, InventoryRequest, PurchaseRequest
from lab6.errors import InventoryIndexError
from lab6.mapper import ApiMapper


def synchronized(method):
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return wrapper


class GameApiService:
    def __init__(self, game: GameFacade):
        self._game = game
        self._mapper = ApiMapper(game)
        self._lock = threading.RLock()

    @synchronized
    def get_heroes(self):
        return [self._mapper.hero(hero) for hero in self._game.get_heroes()]

    @synchronized
    def get_hero(self, name: str):
        return self._mapper.hero(self._game.get_hero(name))

    @synchronized
    def create_hero(self, request: CreateHeroRequest):
        return self._mapper.hero(self._game.create_hero(request.name, request.hero_class_code))

    @synchronized
    def get_hero_classes(self):
        return [self._mapper.hero_class(c) for c in self._game.get_hero_classes()]

    @synchronized
    def get_locations(self):
        return [self._mapper.location(location) for location in self._game.get_locations()]

    @synchronized
    def get_tactics(self):
        return [self._mapper.tactic(tactic) for tactic in self._game.get_tactics()]

    @synchronized
    def get_shop(self):
        return [self._mapper.item(item) for item in self._game.get_showcase()]

    @synchronized
    def buy(self, name: str, request: PurchaseRequest):
        item = self._game.buy(name, request.item_code)
        hero = self._mapper.hero(self._game.get_hero(name))
        return self._mapper.trade(item, -item.price, hero)

    @synchronized
    def sell(self, name: str, request: InventoryRequest):
        hero = self._game.get_hero(name)
        item = self._check_inventory(hero, request.inventory_index)
        price = self._game.sell(name, request.inventory_index)
        return self._mapper.trade(item, price, self._mapper.hero(hero))

    @synchronized
    def equip(self, name: str, request: InventoryRequest):
        hero = self._game.get_hero(name)
        self._check_inventory(hero, request.inventory_index)
        item = self._game.equip(name, request.inventory_index)
        return self._mapper.equipment_change(item, self._mapper.hero(hero))

    @synchronized
    def explore(self, name: str, request: ExpeditionRequest):
        report = self._game.explore(name, request.location_code, request.tactic_code)
        return self._mapper.expedition_result(report, self._mapper.hero(self._game.get_hero(name)))

    @synchronized
    def get_journal(self, name: str):
        self._game.get_hero(name)  # нет героя: 404, у существующего журнал может быть пуст
        return [self._mapper.expedition(report) for report in self._game.get_journal(name)]

    @staticmethod
    def _check_inventory(hero: Hero, index: int):
        if index < 0 or index >= len(hero.inventory):
            raise InventoryIndexError()
        return hero.inventory[index]