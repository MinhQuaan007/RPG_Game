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

    def choose_action(self, subject: Entity, allies: Sequence[Entity], enemies: Sequence[Entity], rng: random.Random) -> AIDecision:
        ...


class AggressiveAI:
    pass


class DefenseAI:
    pass


class DebuffAI:
    pass


class RandomAI:
    pass






