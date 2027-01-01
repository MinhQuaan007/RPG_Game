# Lõi điều khiển trận đấu
from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import Enum
from functools import partial

from rpg_game.ai import ActionType, AIDecision
from rpg_game.character import Entity, Hero, Monster
from rpg_game.skill import (
    PoisonEffect,
    ShieldEffect,
    StatModifyEffect,
    StatusEffect,
    StunEffect,
    TauntEffect,
)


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
        on_log: Callable[[str], None] | None = None,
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
        return (
            f"Battle("
            f"heroes={self.heroes},"
            f"monsters={self.monsters},"
            f"rng={self._rng},"
            f"on_log={self._on_log.__repr__()})"
        )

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
                self._record_log(
                    f"{target.name} nhận {dmg_taken} sát thương (HP: {target.hp}/{target.max_hp})."
                )

        elif decision.action_type == ActionType.ULTIMATE:
            damage = monster.ultimate_damage

            for target in targets:
                dmg_taken = target.take_damage(damage)
                self._record_log(
                    f"{target.name} nhận {dmg_taken} sát thương (HP: {target.hp}/{target.max_hp})."
                )

        elif decision.action_type == ActionType.HEAL:
            base_heal = max(0, round(monster.max_hp * 0.15))
            if len(targets) >= 2:
                heal_amount = base_heal // 2
            else:
                heal_amount = base_heal

            for target in targets:
                healed = target.heal(heal_amount)
                self._record_log(
                    f"{target.name} được hồi {healed} (HP: {target.hp}/{target.max_hp})."
                )

        elif decision.action_type in (ActionType.BUFF, ActionType.DEBUFF):
            for target in targets:
                for effect_name in decision.effect_name:
                    if decision.action_type == ActionType.DEBUFF:
                        if self._rng.random() < target.status_resist:
                            self._record_log(f"{target.name} đã kháng hiệu ứng {effect_name}.")
                            continue

                    effect: StatusEffect | None = None
                    if effect_name == "poison":
                        effect = PoisonEffect(max(1, round(monster.attack * 0.25)))
                    if effect_name == "stun":
                        effect = StunEffect()
                    if effect_name == "stat_down":
                        effect = StatModifyEffect.from_percent(
                            "Giảm chỉ số", {"attack": -0.15, "defense": -0.15}
                        )
                    # if effect_name == "vulnerable":
                    #     effect = VulnerableEffect()
                    # if effect_name == "healing_redcution":
                    #     effect = HealingReductionEffect
                    if effect_name == "shield":
                        effect = ShieldEffect(max(1, round(target.max_hp * 0.2)))
                    if effect_name == "taunt":
                        effect = TauntEffect()
                    if effect is not None:
                        target.add_effect(effect)
                        self._record_log(f"{target.name} nhận hiệu ứng {effect_name}")

    def _execute_hero_command(self, command: HeroCommand) -> None:
        if not command.hero.is_alive:
            return
        for skill_use in command.skills:
            skill_targets: list[Entity] = [
                target for target in skill_use.targets if target.is_alive
            ]

            if skill_use.targets and not skill_targets:
                living_monsters = [monster for monster in self.monsters if monster.is_alive]
                if not living_monsters:
                    return
                skill_targets = [living_monsters[0]]

            if skill_use.skill_name == "skill_1":
                skill_log = command.hero.skill_1(skill_targets)
            else:
                skill_log = command.hero.skill_2(skill_targets)
            self._record_log(skill_log)

        targets: list[Entity] = [target for target in command.targets if target.is_alive]
        if not targets:
            living_monsters = [monster for monster in self.monsters if monster.is_alive]
            if not living_monsters:
                return
            targets = [living_monsters[0]]
        if command.action_type == HeroActionType.BASIC_ATTACK:
            atk_log, _ = command.hero.basic_attack(command.attack_style, targets[0])
            self._record_log(atk_log)
        elif command.action_type == HeroActionType.ULTIMATE:
            ult_log = command.hero.ultimate_skill(targets)
            self._record_log(ult_log)

    def execute_turn(self, hero_commands: Sequence[HeroCommand]) -> list[str]:
        if self.is_over:
            raise ValueError("Trận đấu đã kết thúc.")

        self._turn_number += 1
        start_index = len(self._logs)
        self._record_log(f"----- Lượt thứ {self._turn_number} -----")

        actions: list[_ActionPriority] = []
        for command in hero_commands:
            if command.hero.is_alive:
                actions.append(
                    _ActionPriority(
                        speed=command.effective_speed(),
                        execute=partial(self._execute_hero_command, command),
                    )
                )

        for monster in self.monsters:
            if monster.is_alive:
                decision = monster.choose_action(self.monsters, self.heroes, self._rng)
                actions.append(
                    _ActionPriority(
                        speed=float(monster.speed),
                        execute=partial(self._execute_monster_decision, monster, decision),
                    )
                )

        actions.sort(key=lambda action: action.speed, reverse=True)
        for action in actions:
            if self.is_over:
                break
            action.execute()

        for hero in self._heroes:
            if hero.is_alive:
                hero.reduce_cooldowns()

        return self._logs[start_index:]
