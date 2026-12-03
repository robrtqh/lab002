from typing import Literal

from pydantic import Field

from lab6.dto.base import ApiModel


class EnchantmentResponse(ApiModel):
    code: str
    name: str
    bonus_damage: int
    bonus_defense: float
    bonus_price: int


class ItemResponse(ApiModel):
    code: str
    name: str
    type: Literal["weapon", "armor"]
    description: str
    price: int = Field(description="Цена покупки в золоте")
    sell_price: int = Field(description="Сколько золота герой получит при продаже")
    damage: int | None = Field(description="Базовый урон оружия")
    min_damage: int | None = Field(description="Минимальный урон при обычном ударе")
    max_damage: int | None = Field(description="Максимальный урон при обычном ударе")
    critical_chance: float | None = Field(description="Шанс крита лука, от 0 до 1")
    defense: float | None = Field(description="Доля урона, которую поглощает броня")
    enchantments: list[EnchantmentResponse]


class InventoryEntryResponse(ApiModel):
    inventory_index: int = Field(description="Позиция предмета в инвентаре, с нуля")
    item: ItemResponse


class AchievementResponse(ApiModel):
    code: str
    name: str
    description: str


class HeroResponse(ApiModel):
    name: str = Field(description="Уникальное имя героя, по нему к нему обращаются в API")
    hero_class_code: str
    hero_class_name: str
    level: int
    level_damage_bonus: int = Field(description="Прибавка к урону оружия за уровень")
    evasion: float = Field(description="Вероятность уклонения на текущем уровне, 0..1")
    barrier: int = Field(description="Прочность магического барьера на текущем уровне")
    health: int
    max_health: int
    experience: int = Field(description="Опыт на текущем уровне")
    experience_to_next_level: int
    gold: int
    weapon: ItemResponse
    armor: ItemResponse
    inventory: list[InventoryEntryResponse]
    achievements: list[AchievementResponse]


class HeroClassResponse(ApiModel):
    code: str
    name: str
    base_health: int
    evasion: float
    barrier: int
    starter_kit: list[ItemResponse]


class LocationResponse(ApiModel):
    code: str
    name: str
    recommended_level: int


class TacticResponse(ApiModel):
    code: str
    name: str
    description: str


class TradeResponse(ApiModel):
    item: ItemResponse
    gold_change: int = Field(description="При покупке отрицательное, при продаже положительное")
    hero: HeroResponse


class EquipmentChangeResponse(ApiModel):
    item: ItemResponse
    hero: HeroResponse


class ParticipantResponse(ApiModel):
    code: str
    name: str
    max_health: int


class BattleEventResponse(ApiModel):
    round: int
    type: Literal["hit", "critical_hit", "evade", "absorb", "power_strike", "defend", "death"]
    source: Literal["hero", "enemy"]
    target: Literal["hero", "enemy"]
    amount: int = Field(description="Нанесенный урон (hit), поглощенный (absorb), иначе 0")
    target_health_after: int


class BattleResponse(ApiModel):
    hero: ParticipantResponse
    enemy: ParticipantResponse
    outcome: Literal["victory", "defeat"]
    events: list[BattleEventResponse]


class RewardsResponse(ApiModel):
    experience: int
    gold: int = Field(description="Изменение золота за поход, при поражении отрицательное")
    loot: list[ItemResponse] = Field(description="Если предмет не выпал, список пуст")
    levels_gained: int


class ExpeditionResponse(ApiModel):
    seed: str = Field(description="Начальное значение генератора случайных чисел", examples=["42"])
    location_code: str
    tactic_code: str
    battle: BattleResponse
    rewards: RewardsResponse


class ExpeditionResultResponse(ApiModel):
    expedition: ExpeditionResponse
    hero: HeroResponse