# Chứa các lớp liên quan đến chỉ số, khả năng và trạng thái
from __future__ import annotations

import random
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from rpg_game.character import Entity


class StatusEffect(ABC):
    """
    @abstractmethod
    Chứa thông tin về các hiệu ứng kéo dài theo lượt. VD: Choáng, Độc, Câm lặng,...
    """

    def __init__(self, name: str = "", duration: int = 0, is_debuff: bool = True) -> None:
        self._name = name
        self._duration = duration
        self._is_debuff = is_debuff

    @property
    def name(self) -> str:
        return self._name

    @property
    def duration(self) -> int:
        return self._duration

    @property
    def is_debuff(self) -> bool:
        return self._is_debuff

    @property
    def is_expired(self) -> bool:
        return self._duration <= 0

    @property
    def blocks_action(self) -> bool:
        return False

    @property
    def block_skills(self) -> bool:
        return False

    @abstractmethod
    def apply_turn(self, target: Entity) -> str:
        """Thực hiện các tác động của hiệu ứng lên vật thể. Trả về string để lưu log trận đánh."""
        pass

    def tick(self) -> None:
        """Trừ thời gian còn lại của hiệu ứng khi qua lượt mới"""
        self._duration = max(0, self._duration - 1)

    def apply_effect_again(self, duration: int) -> None:
        """Thiết lập lại thời gian kéo dài của hiệu ứng khi apply lại 1 hiệu ứng đang có."""
        self._duration = max(self._duration, duration)

    def __str__(self) -> str:
        return f"Hiệu ứng {self._name} kéo dài {self._duration} lượt"


class PoisonEffect(StatusEffect):
    def __init__(self, damage_per_turn: int, duration: int = 3) -> None:
        super().__init__("Độc", duration, True)
        if damage_per_turn <= 0:
            raise ValueError("Sát thương độc mỗi lượt phải lớn hơn 0.")
        self._damage_per_turn = damage_per_turn

    def apply_turn(self, target: Entity) -> str:
        target.hp = target.hp - self._damage_per_turn
        return f"{target.name} bị trừ {self._damage_per_turn} bởi hiệu ứng {self._name}"


class StunEffect(StatusEffect):
    def __init__(self, duration: int = 1) -> None:
        super().__init__("Choáng", duration, True)

    def apply_turn(self, target: Entity) -> str:
        """Xử lí mất lượt khi bị choáng ở trong battle.py, duyệt qua
        toàn bộ hiệu ứng đang có của vật thể, nếu có một hiệu ứng nào block action
        thì bỏ qua lượt."""
        return f"{target.name} đang bị choáng"

    @property
    def blocks_action(self) -> bool:
        return True


class SilenceEffect(StatusEffect):
    def __init__(self, duration: int = 1) -> None:
        super().__init__("Câm lặng", duration, True)

    def apply_turn(self, target: Entity) -> str:
        """Xử lí câm lặng ở trong battle.py, duyệt qua toàn bộ
        hiệu ứng đang có của nhân vật, nếu có hiệu ứng block skill, nếu lượt đó nhân vật chọn
        sử dụng skill thì chuyển hành động về đánh thường, nếu hành động lượt đó là đánh thường
        thì giữ nguyên"""
        return f"{target.name} đang bị câm lặng"

    @property
    def block_skills(self) -> bool:
        return True


class TauntEffect(StatusEffect):
    """Hiệu ứng hút sát thương, ép kẻ địch ưu tiên nhắm vào mục tiêu này."""

    def __init__(self, duration: int = 2) -> None:
        super().__init__("Khiêu khích", duration, False)

    @property
    def is_taunting(self) -> bool:
        return True

    def apply_turn(self, target: Entity) -> str:
        return f"{target.name} đang kích hoạt hiệu ứng {self._name}."


class ShieldEffect(StatusEffect):
    """Hiệu ứng giáp ảo giúp hấp thụ sát thương nhận vào."""

    def __init__(self, shield_amount: int = 20, duration: int = 2) -> None:
        if shield_amount <= 0:
            raise ValueError("Lượng giáp ảo phải lớn hơn 0.")
        super().__init__("Giáp ảo", duration, False)
        self._shield_amount = shield_amount

    @property
    def shield_amount(self) -> int:
        return self._shield_amount

    @property
    def is_expired(self) -> bool:
        return self._duration <= 0 or self._shield_amount <= 0

    def absorb(self, damage: int) -> int:
        """Hấp thụ sát thương bằng giáp ảo và trả về lượng sát thương còn lại."""
        if damage <= 0:
            return 0
        absorbed = min(self._shield_amount, damage)
        self._shield_amount -= absorbed
        return damage - absorbed

    def apply_turn(self, target: Entity) -> str:
        return f"{target.name} còn {self._shield_amount} giáp ảo ({self._name})."


class StatModifyEffect(StatusEffect):
    def __init__(
        self,
        name: str,
        flat_modify: dict[str, float] | None = None,
        percent_modify: dict[str, float] | None = None,
        duration: int = 2,
    ) -> None:
        self._flat = dict(flat_modify) if flat_modify else {}
        self._percent = dict(percent_modify) if percent_modify else {}
        is_debuff = any(v < 0 for v in self._flat.values()) or any(
            v < 0 for v in self._percent.values()
        )
        super().__init__(name=name, duration=duration, is_debuff=is_debuff)

    @classmethod
    def from_flat(cls, name: str, modifiers: dict[str, int], duration: int = 2) -> StatModifyEffect:
        return cls(
            name=name,
            flat_modify={k: float(v) for k, v in modifiers.items()},
            duration=duration,
        )

    @classmethod
    def from_percent(
        cls, name: str, modifiers: dict[str, float], duration: int = 2
    ) -> StatModifyEffect:
        return cls(name=name, percent_modify=modifiers, duration=duration)

    def apply_turn(self, target: Entity) -> str:
        return f"{target.name} đang chịu hiệu ứng {self._name}."


class Ability(ABC):
    """
    @abstractclass
    Chứa các thông tin về khả năng (nội tại) của mỗi lớp nhân vật VD: Bay, Hồi máu mỗi lượt,...
    Mỗi lớp nhân vặt sẽ có mặc định 1 khả năng, và mỗi khi đánh xong 1 tầng Boss,
    người chơi có thể chọn tùy ý 1 nhân vật để mở thêm 1 ô kĩ năng (nội tại).
    Giới hạn nội tại của nhân vật là 2.
    """

    def __init__(self, name: str = "", description: str = "") -> None:
        self._name = name
        self._description = description

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        """Trả về mô tả ngắn của khả năng (nội tại)."""
        return self._description

    def on_turn_end(self, owner: Entity) -> str:
        """Xử lý tác động của nội tại vào cuối mỗi lượt; trả về chuỗi log."""
        return ""

    def modify_incoming_damage(
        self, owner: Entity, attacker: Entity, damage: int
    ) -> tuple[int, str]:
        """Điều chỉnh sát thương nhận vào; trả về (sát thương mới, chuỗi log)."""
        return (damage, "")

    def target_weight(self) -> float:
        """Trả về hệ số ưu tiên khi quái chọn mục tiêu (1.0 là bình thường)."""
        return 1.0

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Ability):
            return NotImplemented
        return self._name == other._name

    def __hash__(self) -> int:
        return hash(self._name)

    def __str__(self) -> str:
        return f"{self._name}: {self._description}"


class RegenAbility(Ability):
    """Khả năng tự hồi máu vào cuối mỗi lượt."""

    def __init__(self, heal_percent: float = 0.05) -> None:
        if not (0.0 < heal_percent <= 1.0):
            raise ValueError("Tỉ lệ hồi máu phải trong khoảng (0, 1].")
        super().__init__(
            name="Tự hồi máu",
            description=f"Cuối mỗi lượt tự hồi {heal_percent * 100:g}% HP tối đa.",
        )
        self._heal_percent = heal_percent

    def on_turn_end(self, owner: Entity) -> str:
        if not owner.is_alive:
            return ""
        amount = max(1, round(owner.max_hp * self._heal_percent))
        healed = owner.heal(amount)
        if healed <= 0:
            return ""
        return f"{owner.name} hồi {healed} HP nhờ nội tại {self._name}."


class FlyingAbility(Ability):
    """Khả năng bay giúp có tỉ lệ né đòn đánh trực tiếp."""

    def __init__(self, dodge_chance: float = 0.15) -> None:
        if not (0.0 <= dodge_chance <= 1.0):
            raise ValueError("Tỉ lệ né đòn phải trong khoảng [0, 1].")
        super().__init__(
            name="Bay", description=f"Có {dodge_chance * 100:g}% tỉ lệ né hoàn toàn sát thương."
        )
        self._dodge_chance = dodge_chance

    def modify_incoming_damage(
        self, owner: Entity, attacker: Entity, damage: int
    ) -> tuple[int, str]:
        if damage > 0 and random.random() < self._dodge_chance:
            return (0, f"{owner.name} bay lên né được đòn đánh của {attacker.name}!")
        return (damage, "")


class ReflectAbility(Ability):
    """Khả năng phản lại một phần sát thương trực tiếp cho kẻ tấn công."""

    def __init__(self, reflect_percent: float = 0.15) -> None:
        if not (0.0 < reflect_percent <= 1.0):
            raise ValueError("Tỉ lệ phản sát thương phải trong khoảng (0, 1].")
        super().__init__(
            name="Phản sát thương",
            description=(
                f"Phản lại {reflect_percent * 100:g}% sát thương trực tiếp cho kẻ tấn công."
            ),
        )
        self._reflect_percent = reflect_percent

    def modify_incoming_damage(
        self, owner: Entity, attacker: Entity, damage: int
    ) -> tuple[int, str]:
        if damage <= 0:
            return (damage, "")
        reflected = max(1, round(damage * self._reflect_percent))
        actual = attacker.take_damage(reflected)
        return (damage, f"{owner.name} phản {actual} sát thương lại cho {attacker.name}!")


class StealthAbility(Ability):
    """Khả năng tàng hình giúp giảm xác suất bị quái vật chọn làm mục tiêu."""

    def __init__(self, weight: float = 0.4) -> None:
        if not (0.0 < weight <= 1.0):
            raise ValueError("Hệ số mục tiêu phải trong khoảng (0, 1].")
        super().__init__(
            name="Tàng hình",
            description="Giảm khả năng bị quái vật chọn làm mục tiêu tấn công.",
        )
        self._weight = weight

    def target_weight(self) -> float:
        return self._weight
