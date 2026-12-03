from lab3.combat.battle_report import BattleReport
from lab3.game.game_facade import GameFacade
from lab3.hero.hero import Hero
from lab3.hero.hero_class import HeroClass
from lab3.item.armor import Armor
from lab3.item.bow import Bow
from lab3.item.item import Item
from lab3.item.staff import Staff
from lab3.item.weapon import Weapon
from lab3.world.expedition_report import ExpeditionReport
from lab3.world.rewards import Rewards
from lab6.dto.responses import (
    AchievementResponse, BattleEventResponse, BattleResponse, EnchantmentResponse,
    EquipmentChangeResponse, ExpeditionResponse, ExpeditionResultResponse,
    HeroClassResponse, HeroResponse, InventoryEntryResponse, ItemResponse,
    LocationResponse, ParticipantResponse, RewardsResponse, TacticResponse,
    TradeResponse,
)


class ApiMapper:
    def __init__(self, game: GameFacade):
        self._game = game

    def hero_class(self, hero_class: HeroClass) -> HeroClassResponse:
        kit = [self.item(item) for item in self._game.get_starter_kit(hero_class.code)]
        return HeroClassResponse(
            code=hero_class.code, name=hero_class.display_name, base_health=hero_class.base_health,
            evasion=hero_class.evasion, barrier=hero_class.barrier, starter_kit=kit,
        )

    @staticmethod
    def location(location) -> LocationResponse:
        return LocationResponse(
            code=location.code, name=location.display_name, recommended_level=location.recommended_level
        )

    @staticmethod
    def tactic(tactic) -> TacticResponse:
        return TacticResponse(code=tactic.code, name=tactic.display_name, description=tactic.description)

    def hero(self, hero: Hero) -> HeroResponse:
        hero_class = hero.hero_class
        return HeroResponse(
            name=hero.name, hero_class_code=hero_class.code, hero_class_name=hero_class.display_name,
            level=hero.level, level_damage_bonus=hero.level_damage_bonus,
            evasion=hero_class.evasion_at(hero.level), barrier=hero_class.barrier_at(hero.level),
            health=hero.health, max_health=hero.max_health,
            experience=hero.experience, experience_to_next_level=hero.experience_to_next_level,
            gold=hero.gold, weapon=self.item(hero.weapon), armor=self.item(hero.armor),
            inventory=[
                InventoryEntryResponse(inventory_index=index, item=self.item(item))
                for index, item in enumerate(hero.inventory)
            ],
            achievements=[
                AchievementResponse(code=a.code, name=a.display_name, description=a.description)
                for a in hero.achievements
            ],
        )

    def item(self, item: Item) -> ItemResponse:
        damage = min_damage = max_damage = None
        if isinstance(item, Weapon):
            damage = min_damage = max_damage = item.damage
        if isinstance(item, Staff):
            min_damage, max_damage = item.min_damage, item.max_damage
        return ItemResponse(
            code=item.code, name=item.name,
            type="weapon" if isinstance(item, Weapon) else "armor",
            description=item.description, price=item.price,
            sell_price=self._game.get_sell_price(item),
            damage=damage, min_damage=min_damage, max_damage=max_damage,
            critical_chance=item.critical_chance if isinstance(item, Bow) else None,
            defense=item.defense if isinstance(item, Armor) else None,
            enchantments=[
                EnchantmentResponse(
                    code=e.code, name=e.name, bonus_damage=e.bonus_damage,
                    bonus_defense=e.bonus_defense, bonus_price=e.bonus_price,
                )
                for e in item.enchantments
            ],
        )

    def trade(self, item: Item, gold_change: int, hero: HeroResponse) -> TradeResponse:
        return TradeResponse(item=self.item(item), gold_change=gold_change, hero=hero)

    def equipment_change(self, item: Item, hero: HeroResponse) -> EquipmentChangeResponse:
        return EquipmentChangeResponse(item=self.item(item), hero=hero)

    def expedition_result(self, report: ExpeditionReport, hero: HeroResponse) -> ExpeditionResultResponse:
        return ExpeditionResultResponse(expedition=self.expedition(report), hero=hero)

    def expedition(self, report: ExpeditionReport) -> ExpeditionResponse:
        return ExpeditionResponse(
            seed=str(report.seed), location_code=report.location_code, tactic_code=report.tactic_code,
            battle=self._battle(report.battle), rewards=self._rewards(report.rewards),
        )

    def _battle(self, battle: BattleReport) -> BattleResponse:
        return BattleResponse(
            hero=self._participant(battle.hero), enemy=self._participant(battle.enemy),
            outcome=battle.outcome.name.lower(),
            events=[
                BattleEventResponse(
                    round=e.round, type=e.type.name.lower(), source=e.source.name.lower(),
                    target=e.target.name.lower(), amount=e.amount,
                    target_health_after=e.target_health_after,
                )
                for e in battle.events
            ],
        )

    @staticmethod
    def _participant(participant) -> ParticipantResponse:
        return ParticipantResponse(code=participant.code, name=participant.name, max_health=participant.max_health)

    def _rewards(self, rewards: Rewards) -> RewardsResponse:
        loot = [] if rewards.loot is None else [self.item(rewards.loot)]
        return RewardsResponse(
            experience=rewards.experience, gold=rewards.gold, loot=loot, levels_gained=rewards.levels_gained
        )