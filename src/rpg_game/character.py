# Chứa các lớp nhân vật, quái
from __future__ import annotations

import random
from abc import ABC, abstractmethod
from collections.abc import Sequence

from rpg_game.ai import ActionType, AIDecision, AIStrategy, validate_chance
from rpg_game.item import Armor, StatBonus, Weapon
from rpg_game.skill import (
    Ability,
    FlyingAbility,
    PoisonEffect,
    RegenAbility,
    SilenceEffect,
    StatModifyEffect,
    StatusEffect,
    StunEffect,
    ReflectAbility,
    StealthAbility,
)


class Entity(ABC):
    """
    (Đóng vai trò là 1 Interface)
    Chứa các thông tin về 1 vật thể như con người hoặc quái vật.
    """

    entity_count: int = 0

    def __init__(
        self,
        name: str,
        max_hp: int,
        attack: int = 0,
        defense: int = 0,
        speed: int = 0,
        status_resist: float = 0.0,
        dodge: float = 0,
    ) -> None:
        if not name.strip():
            raise ValueError("Tên thực thể không được để trống.")
        if max_hp <= 0:
            raise ValueError("HP tối đa phải lớn hơn 0.")
        if attack < 0 or defense < 0 or speed < 0:
            raise ValueError("Các chỉ số ATK, DEF, SPEED không được âm.")
        if not (0.0 <= status_resist <= 1.0):
            raise ValueError(
                "Chỉ số kháng hiệu ứng phải trong khoảng từ 0.0 đến 1.0 tương ứng với [0, 100]%."
            )
        if not (0.0 <= dodge <= 1.0):
            raise ValueError("Chỉ số né phải nằm trong khoảng [0, 1] tương ứng với [0, 100]%")

        Entity.entity_count += 1
        self._entity_id: int = Entity.entity_count
        self._name: str = name.strip()
        self._max_hp: int = max_hp
        self._hp: int = max_hp
        self._attack: int = attack
        self._defense: int = defense
        self._speed: int = speed
        self._status_resist: float = status_resist
        self._dodge: float = dodge
        self._rage: float = 0
        self._status_effect: list[StatusEffect] = []

    @property
    def entity_id(self) -> int:
        """Trả về ID của thực thể."""
        return self._entity_id

    @property
    def name(self) -> str:
        """Trả về tên thực thể."""
        return self._name

    @property
    def max_hp(self) -> int:
        """Trả về HP tối đa."""
        return self._max_hp

    @property
    def hp(self) -> int:
        """Trả về HP hiện tại."""
        return self._hp

    @hp.setter
    def hp(self, value: int) -> None:
        """Cập nhật HP hiện tại, tự giới hạn trong khoảng [0, max_hp]."""
        self._hp = max(0, min(value, self._max_hp))

    @property
    def attack(self) -> int:
        """Trả về chỉ số tấn công."""
        return self._attack

    @property
    def defense(self) -> int:
        """Trả về chỉ số phòng thủ."""
        return self._defense

    @property
    def speed(self) -> int:
        """Trả về chỉ số tốc độ đánh (dùng để sắp xếp thứ tự lượt đánh)."""
        return self._speed

    @property
    def status_resist(self) -> float:
        """Trả về tỉ lệ kháng hiệu ứng bất lợi (từ 0% đến 100%)."""
        return self._status_resist

    @status_resist.setter
    def status_resist(self, value: float) -> None:
        """Cập nhật chỉ số kháng hiệu ứng và giới hạn nó trong khoảng [0, 100]"""
        self._status_resist = max(0, min(value, 1))

    @property
    def is_alive(self) -> bool:
        """Kiểm tra thực thể còn sống hay không."""
        return self._hp > 0

    @property
    def dodge(self) -> float:
        """Trả về tỉ lệ né tránh."""
        return self._dodge

    @dodge.setter
    def dodge(self, value: float) -> None:
        """Cập nhật chỉ số né và giới hạn trong khoảng [0, 1]"""
        self._dodge = max(0, min(1, value))

    @property
    def rage(self) -> float:
        """Trả về lượng nộ hiện tại."""
        return self._rage

    @rage.setter
    def rage(self, value: float) -> None:
        """Cập nhật lượng nộ hiện tại và giới hạn nó trong khoảng [0, 100]"""
        self._rage = max(0, min(1, value))

    def take_damage(self, amount: int) -> int:
        """Nhận sát thương (đã giảm theo defense) và trả về lượng HP thực tế bị mất."""
        if amount < 0:
            raise ValueError("Lượng sát thương không được âm.")
        if amount == 0:
            return 0
        actual_damage = max(1, amount - self._defense)
        self.hp = self._hp - round(actual_damage)
        return actual_damage

    def heal(self, amount: int) -> int:
        """Hồi HP (không vượt quá max_hp) và trả về lượng HP thực tế được hồi."""
        if amount < 0:
            raise ValueError("Lượng hồi máu không được âm.")
        old_hp = self._hp
        self.hp = self._hp + round(amount)
        return self._hp - old_hp

    def add_effect(self, effect: StatusEffect) -> None:
        for existing in self._status_effect:
            if type(existing) is type(effect) and existing.name == effect.name:
                existing.apply_effect_again(effect.duration)
                return
        self._status_effect.append(effect)

    def __str__(self) -> str:
        return (
            f"{self._name} (HP: {self._hp}/{self._max_hp}, "
            f"ATK: {self._attack}, DEF: {self._defense}, "
            f"SPD: {self._speed}, RES: {(self._status_resist * 100):g}%)"
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(id={self._entity_id}, name={self._name!r}, "
            f"hp={self._hp}/{self._max_hp}, atk={self._attack}, def={self._defense}, "
            f"spd={self._speed}, res={(self._status_resist * 100):g}%)"
        )


class Hero(Entity):
    """
    @abstractclass
    Chứa thông tin về lớp nhân vật anh hùng.
    """

    growth_rate: float = 0.12  # override lại cho mỗi loại nhân vật
    MAX_ABILITIES = 2

    def __init__(
        self,
        name: str,
        max_hp: int,
        attack: int = 0,
        defense: int = 0,
        speed: int = 0,
        status_resist: float = 0.0,
        weapon: Weapon | None = None,
    ) -> None:
        super().__init__(
            name=name,
            max_hp=max_hp,
            attack=attack,
            defense=defense,
            speed=speed,
            status_resist=status_resist,
        )
        self._inventory: list[str] = []
        self._weapon: Weapon | None = weapon
        self._armor: Armor | None = None
        self._ability: list[Ability] = []
        self._cooldowns: dict[str, int] = {"skill_1": 0, "skill_2": 0}

    @property
    def weapon(self) -> Weapon | None:
        """Trả về vũ khí đang trang bị."""
        return self._weapon

    @property
    def armor(self) -> Armor | None:
        """Trả về giáp đang trang bị."""
        return self._armor

    def equip_weapon(self, weapon: Weapon | None) -> None:
        """Trang bị hoặc tháo vũ khí."""
        self._weapon = weapon

    def equip_armor(self, armor: Armor | None) -> None:
        """Trang bị hoặc tháo giáp."""
        self._armor = armor

    def apply_boss_bonus(self, rate: float | None = None) -> None:
        """Tăng các chỉ số cơ bản theo hệ số riêng sau khi vượt qua Boss."""
        growth = self.growth_rate if rate is None else rate
        if growth <= 0:
            raise ValueError("Hệ số tăng chỉ số phải lớn hơn 0.")
        factor = 1.0 + growth
        self._max_hp = max(1, round(self._max_hp * factor))
        self._hp = min(self._hp, self._max_hp)
        self._attack = round(self._attack * factor)
        self._defense = round(self._defense * factor)
        self._speed = round(self._speed * factor)

    def basic_attack(self, style: str, target: Entity) -> tuple[str, int]:
        """Tính sát thương đánh thường theo 3 kiểu: power, technique, speed."""
        attack_style = style.strip().lower()
        if attack_style == "power":
            damage = self._attack * 1.5
        elif attack_style == "technique":
            damage = self._attack * 1.0
            self.rage = self.rage + 0.2
        elif attack_style == "speed":
            damage = self._attack * 0.8
            self.rage = self.rage + 0.05
            if random.random() < 0.2:
                damage *= 2
        else:
            raise ValueError(
                f"Kiểu đánh không hợp lệ: '{style}'. Chỉ chấp nhận: 'power', 'technique', 'speed'."
            )

        damage_int = round(damage)
        target.take_damage(damage_int)

        return (
            f"{self.name} đánh thường gây ra {damage_int} sát thương lên {target.name}.",
            damage_int,
        )

    def add_ability(self, ability: Ability) -> str:
        """Thêm nội tại cho nhân vật. Trả về log."""
        if len(self._ability) < 2:
            self._ability.append(ability)
            return f'Đã thêm nội tại "{ability.name}" cho nhân vật {self.name}.'

        return "Nhân vật đã có 2 nội tại, gỡ 1 nội tại trước khi thêm."

    def can_use_skill(self, skill_name: str) -> bool:
        """Kiểm tra kỹ năng đã hết hồi chiêu chưa."""
        return self._cooldowns.get(skill_name, 0) == 0

    def start_cooldown(self, skill_name: str, turns: int) -> None:
        """Đặt thời gian hồi chiêu sau khi dùng kỹ năng."""
        self._cooldowns[skill_name] = max(0, turns)

    def reduce_cooldowns(self) -> None:
        """Giảm thời gian hồi chiêu của tất cả kỹ năng đi 1 sau mỗi lượt."""
        for name in self._cooldowns:
            self._cooldowns[name] = max(0, self._cooldowns[name] - 1)

    @abstractmethod
    def skill_1(self, targets: list[Entity]) -> str:
        """Kỹ năng thứ nhất của nhân vật. Thực thi kĩ năng lên 1 hoặc nhiều mục tiêu
        và trả về chuỗi log."""
        pass

    @abstractmethod
    def skill_2(self, targets: list[Entity]) -> str:
        """Kỹ năng thứ hai của nhân vật. Thực thi kĩ năng lên 1 hoặc nhiều mục tiêu
        và trả về chuỗi log."""
        pass

    @abstractmethod
    def ultimate_skill(self, targets: list[Entity]) -> str:
        """Kỹ năng tối thượng của nhân vật. Thực thi kĩ năng lên 1 hoặc nhiều mục tiêu
        và trả về chuỗi log."""
        pass

    def __str__(self) -> str:
        weapon_label = self._weapon if self._weapon else "Không"
        armor_label = self._armor if self._armor else "Không"
        return f"{super().__str__()} | Vũ khí: {weapon_label} | Giáp: {armor_label}"


class Warrior(Hero):
    """Lớp nhân vật Chiến binh. Cân bằng giữa máu và lượng damage gây ra."""

    growth_rate = 0.15
    SKILL_NAMES: dict[str, str] = {
        "skill_1": "Trảm Phá Giáp",
        "skill_2": "Chiến Ý",
        "ultimate": "DEMACIA",
    }

    def __init__(self, name: str) -> None:
        super().__init__(
            name=name,
            max_hp=140,
            attack=26,
            defense=10,
            speed=12,
            weapon=Weapon.from_attack("Kiếm Doran", attack_bonus=4),
        )
        self.add_ability(RegenAbility())

    def skill_1(self, targets: list[Entity]) -> str:
        """Chiêu đơn mục tiêu. Gây dame lớn. Thêm hiệu ứng giảm giáp của địch"""

        if not self.can_use_skill("skill_1"):
            raise ValueError("Kỹ năng đang hồi chiêu.")

        effect = StatModifyEffect.from_percent("Phá Giáp", {"defense": -0.25}, 2)

        targets[0].take_damage(round(self.attack * 1.8))
        targets[0].add_effect(effect)
        self.start_cooldown(skill_name="skill_1", turns=3)
        return f"Nhân vật {self.name} sử dụng kĩ năng {self.SKILL_NAMES['skill_1']}."

    def skill_2(self, targets: list[Entity] | None = None) -> str:
        """Skill buff ATK cho bản thân."""

        if not self.can_use_skill("skill_2"):
            raise ValueError("Kỹ năng đang hồi chiêu.")

        effect = StatModifyEffect.from_percent("Chiến Ý", {"attack": 0.25}, 2)

        self.add_effect(effect)
        self.start_cooldown(skill_name="skill_2", turns=3)
        return f"Nhân vật {self.name} sử dụng kĩ năng {self.SKILL_NAMES['skill_2']}."

    def ultimate_skill(self, targets: list[Entity]) -> str:
        """Ultimate gây lượng damage cực lớn đơn mục tiêu"""
        if self.rage < 1:
            raise ValueError("Chưa đủ nộ để sử dụng Ultimate.")

        effect = StunEffect()
        if targets[0].hp < 0.4 * targets[0].max_hp:
            damage = 3.2 * self.attack
        else:
            damage = 2.5 * self.attack

        targets[0].take_damage(round(damage))
        targets[0].add_effect(effect)

        self.rage = 0

        return f"Nhân vật {self.name} sử dụng kĩ năng tối thượng {self.SKILL_NAMES['ultimate']}."


class Mage(Hero):
    """Lớp nhân vật pháp sư. Máu giấy và lượng damage gây ra lớn."""

    SKILL_NAMES: dict[str, str] = {
        "skill_1": "Cầu Lửa",
        "skill_2": "Phong Ấn",
        "ultimate": "Bão Thiên Thạch",
    }
    growth_rate = 0.14

    def __init__(self, name: str) -> None:
        super().__init__(
            name=name,
            max_hp=95,
            attack=32,
            defense=5,
            speed=14,
            weapon=Weapon.from_attack("Nhẫn Doran", attack_bonus=5),
        )
        self.add_ability(FlyingAbility())

    def skill_1(self, targets: list[Entity]) -> str:
        """Chiêu đơn mục tiêu. Lượng damage vừa phải và có hiệu ứng độc."""

        if not self.can_use_skill(skill_name="skill_1"):
            raise ValueError("Kỹ năng đang trong thời gian hồi chiêu.")

        effect = PoisonEffect(round(self.attack * 0.15), 3)

        targets[0].take_damage(round(self.attack * 1.4))
        targets[0].add_effect(effect)
        self.start_cooldown("skill_1", 2)

        return f"Nhân vật {self.name} sử dụng kĩ năng {self.SKILL_NAMES['skill_1']}."

    def skill_2(self, targets: list[Entity]) -> str:
        """Chiêu đơn mục tiêu, lượng damage yếu và gây hiệu ứng câm lặng."""

        if not self.can_use_skill(skill_name="skill_2"):
            raise ValueError("Kỹ năng đang trong thời gian hồi chiêu.")

        effect = SilenceEffect(duration=2)
        targets[0].take_damage(round(self.attack * 0.9))
        targets[0].add_effect(effect)
        self.start_cooldown(skill_name="skill_2", turns=3)
        return f"Nhân vật {self.name} sử dụng kĩ năng {self.SKILL_NAMES['skill_2']}."

    def ultimate_skill(self, targets: list[Entity]) -> str:
        """Chiêu đa mục tiêu. Gây lượng damage lớn lên toàn bộ quái và giảm ATK địch."""
        if self.rage < 1:
            raise ValueError("Chưa đủ nộ để sử dụng kỹ năng tối thượng.")

        damage = round(self.attack * 1.8)
        effect = StatModifyEffect.from_percent("Kiệt sức", {"attack": -0.2}, 2)

        for target in targets:
            target.take_damage(damage)
            target.add_effect(effect)

        self.rage = 0

        return f"Nhân vật {self.name} sử dụng kĩ năng tối thượng {self.SKILL_NAMES['ultimate']}."


class Archer(Hero):
    """Lớp nhân vật xạ thủ. Lượng máu và damge gây ra vừa phải, tốc độ đánh nhanh."""

    SKILL_NAMES: dict[str, str] = {
        "skill_1": "Mũi Tên Độc",
        "skill_2": "Tập Trung",
        "ultimate": "Mưa Tên Xuyên Giáp",
    }
    growth_rate = 0.13

    def __init__(self, name: str) -> None:
        super().__init__(
            name=name,
            max_hp=110,
            attack=28,
            defense=6,
            speed=18,
            weapon=Weapon("Cung Doran", bonus=StatBonus(attack=3, speed=2)),
        )

        self.add_ability(StealthAbility())

    def skill_1(self, targets: list[Entity]) -> str:
        """Chiêu đơn mục tiêu. Gây damage vừa phải và gắn hiệu ứng độc 2 lượt."""

        if not self.can_use_skill(skill_name="skill_1"):
            raise ValueError("Kỹ năng đang trong thời gian hồi chiêu.")

        effect = PoisonEffect(round(self.attack * 0.2), 2)

        targets[0].take_damage(round(self.attack * 1.2))
        targets[0].add_effect(effect)
        self.start_cooldown(skill_name="skill_1", turns=2)
        return f"Nhân vật {self.name} sử dụng kĩ năng {self.SKILL_NAMES['skill_1']}."

    def skill_2(self, targets: list[Entity] | None = None) -> str:
        """Skill buff ATK và SPEED cho bản thân."""

        if not self.can_use_skill(skill_name="skill_2"):
            raise ValueError("Kỹ năng đang trong thời gian hồi chiêu.")

        effect = StatModifyEffect.from_percent("Tập Trung", {"attack": 0.2, "speed": 0.25}, 2)

        self.add_effect(effect)
        self.start_cooldown(skill_name="skill_2", turns=3)
        return f"Nhân vật {self.name} sử dụng kĩ năng {self.SKILL_NAMES['skill_2']}."

    def ultimate_skill(self, targets: list[Entity]) -> str:
        """Chiêu đa mục tiêu. Gây damage lên toàn bộ quái và giảm giáp địch."""
        if self.rage < 1:
            raise ValueError("Chưa đủ nộ để sử dụng kỹ năng tối thượng.")

        damage = round(self.attack * 1.4)
        effect = StatModifyEffect.from_percent("Xuyên Giáp", {"defense": -0.2}, 2)

        for target in targets:
            target.take_damage(damage)
            target.add_effect(effect)

        self.rage = 0
        return f"Nhân vật {self.name} sử dụng kĩ năng tối thượng {self.SKILL_NAMES['ultimate']}."


class Tanker(Hero):
    """Lớp nhân vật đỡ đòn. Máu và giáp rất cao, có khả năng phản sát thương và tăng máu tối đa."""

    SKILL_NAMES: dict[str, str] = {
        "skill_1": "Giáp Kiên Cố",
        "skill_2": "Trái Tim Khổng Thần",
        "ultimate": "Chấn Động Khiên",
    }
    growth_rate = 0.16

    def __init__(self, name: str) -> None:
        super().__init__(
            name=name,
            max_hp=190,
            attack=16,
            defense=14,
            speed=9,
            weapon=Weapon("Khiên Doran", bonus=StatBonus(max_hp=20, defense=3)),
        )
        self.add_ability(ReflectAbility())

    def skill_1(self, targets: list[Entity] | None = None) -> str:
        """Skill buff DEF cho bản thân."""

        if not self.can_use_skill(skill_name="skill_1"):
            raise ValueError("Kỹ năng đang trong thời gian hồi chiêu.")

        effect = StatModifyEffect.from_percent("Giáp Kiên Cố", {"defense": 0.3}, 2)

        self.add_effect(effect)
        self.start_cooldown(skill_name="skill_1", turns=2)
        return f"Nhân vật {self.name} sử dụng kĩ năng {self.SKILL_NAMES['skill_1']}."

    def skill_2(self, targets: list[Entity]) -> str:
        """
        HEARTSTEEL IRL. Mỗi khi sử dụng kỹ năng, tăng máu tối đa bằng lượng máu mặc định
        + 1 phần lượng damage thực tế gây ra.
        """

        if not self.can_use_skill(skill_name="skill_2"):
            raise ValueError("Kỹ năng đang trong thời gian hồi chiêu.")

        damage = round(self.attack + self.max_hp * 0.12)
        actual_damage = targets[0].take_damage(damage)
        bonus_hp = 5 + round(actual_damage * 0.1)
        self._max_hp += bonus_hp
        self.hp += bonus_hp

        self.start_cooldown(skill_name="skill_2", turns=3)
        return (
            f"Nhân vật {self.name} sử dụng kĩ năng {self.SKILL_NAMES['skill_2']}, "
            f"tăng thêm {bonus_hp} HP tối đa."
        )

    def ultimate_skill(self, targets: list[Entity]) -> str:
        """Chiêu đa mục tiêu. Gây sát thương lên toàn bộ quái và làm choáng 1 lượt."""
        if self.rage < 1:
            raise ValueError("Chưa đủ nộ để sử dụng kỹ năng tối thượng.")

        damage = round(self.attack * 1.5)
        effect = StunEffect(duration=1)

        for target in targets:
            target.take_damage(damage)
            target.add_effect(effect)

        self.rage = 0
        return f"Nhân vật {self.name} sử dụng kĩ năng tối thượng {self.SKILL_NAMES['ultimate']}."


class Monster(Entity):
    """
    Chứa thông tin cơ bản của lớp quái vật
    """

    def __init__(
        self,
        name: str,
        max_hp: int,
        attack: int = 0,
        defense: int = 0,
        speed: int = 0,
        status_resist: float = 0,
        dodge: float = 0,
        ai_strategy: AIStrategy | None = None,
        drop_rate: float = 0.0,
    ) -> None:
        super().__init__(name, max_hp, attack, defense, speed, status_resist, dodge)
        if not ai_strategy:
            raise ValueError("Quái không có AI.")
        self._ai_strategy = ai_strategy
        self._drop_rate = validate_chance(drop_rate)

    @property
    def ai_strategy(self) -> AIStrategy:
        return self._ai_strategy

    @ai_strategy.setter
    def ai_strategy(self, new_strategy: AIStrategy) -> None:
        self._ai_strategy = new_strategy

    @property
    def drop_rate(self) -> float:
        return self._drop_rate

    @property
    def ultimate_damage(self) -> int:
        return 0

    def __str__(self) -> str:
        return f"{super().__str__()} | AI: {self._ai_strategy.name}"

    def choose_action(
        self, allies: Sequence[Entity], enemies: Sequence[Entity], rng: random.Random
    ) -> AIDecision:
        return self._ai_strategy.choose_action(self, allies, enemies, rng)


class Boss(Monster):
    """
    Chứa thông tin cơ bản của lớp Boss
    """

    def __init__(
        self,
        name: str,
        max_hp: int,
        attack: int = 0,
        defense: int = 0,
        speed: int = 0,
        status_resist: float = 0,
        dodge: float = 0,
        ai_strategy: AIStrategy | None = None,
        drop_rate: float = 1.0,
        ultimate_cycle: int = 5,
        ultimate_damage: int = 0,
        ultimate_name: str = "",
    ) -> None:
        super().__init__(
            name, max_hp, attack, defense, speed, status_resist, dodge, ai_strategy, drop_rate
        )
        if ultimate_cycle < 1:
            raise ValueError("ultimate_cycle không hợp lệ")
        self._charge: int = 0
        self._ultimate_cycle = ultimate_cycle
        if ultimate_damage < 0:
            raise ValueError("Sát thương ultimate của Boss không hợp lệ.")
        self._ultimate_damage = ultimate_damage
        self._ultimate_name = ultimate_name

    @property
    def charge(self) -> int:
        return self._charge

    @property
    def ultimate_cycle(self) -> int:
        return self._ultimate_cycle

    @property
    def ultimate_name(self) -> str:
        return self._ultimate_name

    @property
    def turns_til_ult(self) -> int:
        return self._ultimate_cycle - self._charge

    @property
    def ultimate_damage(self) -> int:
        return self._ultimate_damage

    def __str__(self) -> str:
        return f"{super().__str__()} | Charge: {self._charge}/{self._ultimate_cycle}"

    def choose_action(
        self, allies: Sequence[Entity], enemies: Sequence[Entity], rng: random.Random
    ) -> AIDecision:
        if self._charge < self._ultimate_cycle:
            self._charge += 1
            return super().choose_action(allies, enemies, rng)
        else:
            available_enemies: list[Entity] = []
            for enemy in enemies:
                if enemy.is_alive:
                    available_enemies.append(enemy)

            if not available_enemies:
                raise ValueError("AI không còn mục tiêu để chọn (Ultimate).")

            self._charge = 0
            description = f"Boss {self.name} kích hoạt {self._ultimate_name}."
            return AIDecision(
                action_type=ActionType.ULTIMATE,
                targets=tuple(available_enemies),
                description=description,
            )
