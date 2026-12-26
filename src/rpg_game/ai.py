# Chứa các lớp hành vi AI của quái vật
from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from rpg_game.character import Entity


class ActionType(Enum):
    ATTACK = "attack"
    HEAL = "heal"
    BUFF = "buff"
    DEBUFF = "debuff"
    ULTIMATE = "ultimate"


@dataclass(frozen=True)
class AIDecision:
    action_type: ActionType
    targets: tuple[Entity, ...]
    effect_name: tuple[str, ...] = ()
    description: str = ""


class AIStrategy(Protocol):
    @property
    def name(self) -> str:
        ...

    def choose_action(
            self, 
            subject: Entity,
            allies: Sequence[Entity], 
            enemies: Sequence[Entity], 
            rng: random.Random) -> AIDecision:
        ...


def validate_chance(value: float) -> float:
    if value <= 0.0:
        return 0.0
    if value >= 1.0:
        return 1.0
    return value


class AggressiveAI:
    def __init__(self, aoe_chance: float = 0.0, focus_low_hp_chance: float = 0.0) -> None:
        self._aoe_chance = validate_chance(aoe_chance)
        self._focus_low_hp_chance = validate_chance(focus_low_hp_chance)

    @property
    def name(self) -> str:
        return "Aggressive"

    def __repr__(self) -> str:
        return (f"AggressiveAI("
                f"aoe_chance={self._aoe_chance}," 
                f"focus_low_hp_chance={self._focus_low_hp_chance})")

    def choose_action(
            self, 
            subject: Entity, 
            allies: Sequence[Entity], 
            enemies: Sequence[Entity], 
            rng: random.Random) -> AIDecision:

        available_targets: list[Entity] = []
        for enemy in enemies:
            if enemy.is_alive:
                available_targets.append(enemy)

        if not available_targets:
            raise ValueError("AI không còn mục tiêu để chọn.")

        if len(available_targets) >= 2 and rng.random() < self._aoe_chance:
            description = f"{subject.name} thực hiện đòn tấn công diện rộng lên tất cả kẻ thù."
            return AIDecision(action_type=ActionType.ATTACK, 
                              targets=tuple(available_targets), 
                              description=description)

        if rng.random() < self._focus_low_hp_chance:
            target = min(available_targets, key=lambda target: target.hp)
        else:
            target = rng.choice(available_targets)

        description = f"{subject.name} tấn công {target.name}"
        return AIDecision(action_type=ActionType.ATTACK,
                          targets=(target,),
                          description=description)
            

class DefensiveAI:
    def __init__(
            self, 
            heal_threshold: float = 1.0,
            heal_chance: float = 0.0, 
            taunt_chance: float = 0.0, 
            shield_chance: float = 0.0,
            aoe_chance: float = 0.0) -> None:
        self._heal_threshold =  validate_chance(heal_threshold)
        self._heal_chance =  validate_chance(heal_chance)
        self._taunt_chance =  validate_chance(taunt_chance)
        self._shield_chance =  validate_chance(shield_chance)
        self._aoe_chance =  validate_chance(aoe_chance)

    @property
    def name(self) -> str:
        return "Defensive"

    def __repr__(self) -> str:
        return (f"DefensiveAI("
                f"heal_threshold={self._heal_threshold},"
                f"heal_chance={self._heal_chance},"
                f"taunt_chance={self._taunt_chance},"
                f"shield_chance={self._shield_chance},"
                f"aoe_chance={self._aoe_chance})")

    def choose_action(
            self, 
            subject: Entity, 
            allies: Sequence[Entity], 
            enemies: Sequence[Entity], 
            rng: random.Random) -> AIDecision:
        available_allies: list[Entity] = []
        for ally in allies:
            if ally.is_alive:
                available_allies.append(ally)

        if not available_allies:
            raise ValueError("AI không còn mục tiêu để chọn.")

        lowest_hp_ally = min(available_allies, key=lambda ally: ally.hp / ally.max_hp)
        lowest_threshold = lowest_hp_ally.hp / lowest_hp_ally.max_hp

        if lowest_threshold < self._heal_threshold and rng.random() < self._heal_chance:
            if len(available_allies) >= 2 and rng.random() < self._aoe_chance:
                description = f"{subject.name} hồi máu cho tất cả đồng minh"
                return AIDecision(action_type=ActionType.HEAL, 
                                  targets=tuple(available_allies),
                                  description=description)
            else:
                description = f"{subject.name} hồi máu cho {lowest_hp_ally.name}"
                return AIDecision(action_type=ActionType.HEAL, 
                                  targets=(lowest_hp_ally,),
                                  description=description)

        if len(available_allies) >= 2 and rng.random() < self._taunt_chance:
            if rng.random() < self._shield_chance:
                description = f"{subject.name} thực hiện taunt và tạo khiên cho bản thân."
                return AIDecision(action_type=ActionType.BUFF,
                                  targets=(subject,),
                                  effect_name=("taunt", "shield"),
                                  description=description)
            else:
                description = f"{subject.name} thực hiện taunt."
                return AIDecision(action_type=ActionType.BUFF,
                                  targets=(subject,),
                                  effect_name=("taunt",),
                                  description=description)
        else:
            if len(available_allies) >= 2 and rng.random() < self._aoe_chance:
                description = f"{subject.name} tạo khiên cho tất cả đồng minh."
                return AIDecision(action_type=ActionType.BUFF,
                                  targets=tuple(available_allies),
                                  effect_name=("shield",),
                                  description=description)
            else:
                description = f"{subject.name} tạo khiên cho bản thân."
                return AIDecision(action_type=ActionType.BUFF,
                                  targets=(subject,),
                                  effect_name=("shield",),
                                  description=description)
        

class DebuffAI:
    def __init__(
            self,
            debuffs: Sequence[str] = ("poison", 
                                      "stun", 
                                      "vulnerable", 
                                      "heal_reduction", 
                                      "stat_down"),
            aoe_chance: float = 0.0) -> None:
        if not debuffs:
            raise ValueError("Ai không có debuff khả dụng.")
        self._debuffs = tuple(debuffs)
        self._aoe_chance = validate_chance(aoe_chance)

    @property
    def name(self) -> str:
        return "Debuff"

    def __repr__(self) -> str:
        return (f"DebuffAI("
                f"debuffs={self._debuffs},"
                f"aoe_chance={self._aoe_chance})")
        
    def choose_action(
            self, 
            subject: Entity, 
            allies: Sequence[Entity], 
            enemies: Sequence[Entity], 
            rng: random.Random) -> AIDecision:
        available_enemies: list[Entity] = []
        for enemy in enemies:
            if enemy.is_alive:
                available_enemies.append(enemy)

        if not available_enemies:
            raise ValueError("AI không còn mục tiêu để chọn.")

        chosen_debuff = rng.choice(self._debuffs)
        if len(available_enemies) >= 2 and rng.random() < self._aoe_chance:
            description = f"{subject.name} thực hiện debuff {chosen_debuff} lên tất cả kẻ địch."
            return AIDecision(action_type=ActionType.DEBUFF,
                              targets=tuple(available_enemies),
                              effect_name=(chosen_debuff,),
                              description=description)
        else:
            target = rng.choice(available_enemies)
            description = f"{subject.name} thực hiện debuff {chosen_debuff} lên {target.name}"
            return AIDecision(action_type=ActionType.DEBUFF,
                              targets=(target,),
                              effect_name=(chosen_debuff,),
                              description=description)           
    

class RandomAI:
    def __init__(
            self, 
            strategies: Sequence[AIStrategy] | None = None,
            weight: Sequence[float] | None = None) -> None:
        if not strategies:
            self._strategies: tuple[AIStrategy, ...] = (AggressiveAI(), DefensiveAI(), DebuffAI())
        else:
            self._strategies = tuple(strategies)
        self._weight = weight

    @property
    def name(self) -> str:
        return "Random"

    def __repr__(self) -> str:
        return (f"RandomAI("
                f"strategies={self._strategies},"
                f"weight={self._weight})")

    def choose_action(
            self, 
            subject: Entity, 
            allies: Sequence[Entity], 
            enemies: Sequence[Entity], 
            rng: random.Random) -> AIDecision:
        if self._weight is not None:
            chosen_strat = rng.choices(self._strategies, weights=self._weight, k=1)[0]
            return chosen_strat.choose_action(subject, allies, enemies, rng)
        else:
            chosen_strat = rng.choice(self._strategies)
            return chosen_strat.choose_action(subject, allies, enemies, rng)






