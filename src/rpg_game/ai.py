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
    AOE_ATTACK = "aoe"
    HEAL = "heal"
    SHIELD = "shield"
    TAUNT = "taunt"
    DEBUFF = "debuff"
    ULTIMATE = "ultimate"


@dataclass(frozen=True)
class AIDecision:
    action_type: ActionType
    targets: tuple[Entity, ...]
    effect_name: str | None = None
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


class AggressiveAI:
    def __init__(self, aoe_chance: float = 0.0, focus_low_hp_chance: float = 0.0) -> None:
        if not (0.0 <= aoe_chance <= 1.0):
            raise ValueError("AOE chance value is not valid.") 
        self._aoe_chance = aoe_chance

        if not (0.0 <= focus_low_hp_chance <= 1.0):
                    raise ValueError("Focus low hp chance value is not valid.") 
        self._focus_low_hp_chance = focus_low_hp_chance

    @property
    def name(self) -> str:
        return "Aggressive"

    def __repr__(self) -> str:
        return f"AgressiveAI(aoe_chance={self._aoe_chance}, focus_low_hp_chance={self._focus_low_hp_chance})"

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
            raise ValueError("Nothing for AI to target.")

        if len(available_targets) >= 2 and rng.random() < self._aoe_chance:
            targets_names = ", ".join(target.name for target in available_targets)
            description = f"{subject.name} performs an AOE attack on {targets_names}"
            return AIDecision(action_type=ActionType.AOE_ATTACK, 
                              targets=tuple(available_targets), 
                              description=description)

        if rng.random() < self._focus_low_hp_chance:
            target = min(available_targets, key=lambda target: target.hp)
        else:
            target = rng.choice(available_targets)

        description = f"{subject.name} attacks {target.name}"
        return AIDecision(action_type=ActionType.ATTACK,
                          targets=(target,),
                          description=description)
            

class DefensiveAI:
    pass


class DebuffAI:
    pass


class RandomAI:
    pass






