# Lõi điều khiển trận đấu
from __future__ import annotations
from functools import partial
from rpg_game.skill import PoisonEffect, StatModifyEffect, StunEffect

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import Enum
  
from rpg_game.ai import ActionType, AIDecision
from rpg_game.character import Entity, Hero, Monster


class BattleStatus(Enum):
    ONGOING = "ongoing"
    WIN = "win"
    LOSS = "loss"


class HeroActionType(Enum):
    BASIC_ATTACK = "basic_attack"
    ULTIMATE = "ultimate"

@dataclass(frozen=True)
class SkillUse:
    skill_name: str
    targets: tuple[Entity, ...] = ()

@dataclass(frozen=True)
class HeroCommand:
    hero: Hero
    action_type: HeroActionType
    targets: tuple[Entity, ...]
    attack_style: str = "technique"
    skills: tuple[SkillUse, ...] = ()

    def effective_speed(self) -> float:
        if self.action_type == HeroActionType.BASIC_ATTACK and self.attack_style == "speed":
            return self.hero.speed * 2.0
        return float(self.hero.speed)


@dataclass(frozen=True)
class _ActionPriority:
    speed: float
    execute: Callable[[], None]


class Battle:
    def __init__(
            self, 
            heroes: Sequence[Hero], 
            monsters: Sequence[Monster], 
            rng: random.Random | None = None, 
            on_log: Callable[[str], None] | None = None 
            # hàm callback mỗi khi có dòng log mới
            ) -> None:
        if not heroes:
            raise ValueError("Lỗi không có Hero.")
        if not monsters:
            raise ValueError("Lỗi không có Monster.")

        self._heroes: list[Hero] = list(heroes)
        self._monsters: list[Monster] = list(monsters)
        self._rng: random.Random = rng if rng is not None else random.Random()
        self._on_log: Callable[[str], None] | None = on_log 
        self._turn_number: int = 0
        self._logs: list[str] = []

    @property
    def heroes(self) -> tuple[Hero, ...]:
        return tuple(self._heroes)

    @property
    def monsters(self) -> tuple[Monster, ...]:
        return tuple(self._monsters)

    @property
    def turn_number(self) -> int:
        return self._turn_number

    @property
    def logs(self) -> tuple[str, ...]:
        return tuple(self._logs)

    @property
    def status(self) -> BattleStatus:
        if not any(hero.is_alive for hero in self._heroes):
            return BattleStatus.LOSS
        if not any(monster.is_alive for monster in self._monsters):
            return BattleStatus.WIN
        return BattleStatus.ONGOING

    @property
    def is_over(self) -> bool:
        return self.status != BattleStatus.ONGOING

    def _record_log(self, message: str) -> None:
        if not message:
            return
        self._logs.append(message)
        if self._on_log is not None:
            self._on_log(message)

    def __repr__(self) -> str:
        return (f"Battle("
                f"heroes={self.heroes},"
                f"monsters={self.monsters},"
                f"rng={self._rng},"
                f"on_log={self._on_log.__repr__()})")

    def _execute_monster_decision(self, monster: Monster, decision: AIDecision) -> None:
        if not monster.is_alive:
            return
        self._record_log(decision.description)
        targets: list[Entity] = [target for target in decision.targets if target.is_alive]
        if decision.action_type == ActionType.ATTACK:
            if len(targets) >= 2: 
                damage = max(0, round(monster.attack * 0.5))  
            else: 
                if not targets:
                    living_heroes = [hero for hero in self._heroes if hero.is_alive]
                    if not living_heroes:
                        return
                    targets = [self._rng.choice(living_heroes)]
                damage = max(0, monster.attack)

            for target in targets:
                dmg_taken = target.take_damage(damage)
                self._record_log(f"{target.name} nhận {dmg_taken} sát thương " 
                                 f"(HP: {target.hp}/{target.max_hp}).")        
                
        elif decision.action_type == ActionType.ULTIMATE:
            damage = monster.ultimate_damage

            for target in targets:
                dmg_taken = target.take_damage(damage)
                self._record_log(f"{target.name} nhận {dmg_taken} sát thương " 
                                 f"(HP: {target.hp}/{target.max_hp}).")        

        elif decision.action_type == ActionType.HEAL:
            base_heal = max(0, round(monster.max_hp * 0.15))
            if len(targets) > 2:
                heal_amount = base_heal // 2
            else:
                heal_amount = base_heal

            for target in targets:
                healed = target.heal(heal_amount)
                self._record_log(f"{target.name} được hồi {heal_amount} " 
                                 f"(HP: {target.hp}/{target.max_hp}).")
            


  

  

  

  
        