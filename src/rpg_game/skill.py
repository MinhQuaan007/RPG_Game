# Chứa các lớp liên quan đến chỉ số, kỹ năng và trạng thái
from abc import ABC, abstractmethod
from src.rpg_game.character import Entity, Hero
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
        super().__init__('Độc', duration, True)
        if damage_per_turn <= 0:
            raise ValueError("Sát thương độc mỗi lượt phải lớn hơn 0.")
        self._damage_per_turn = damage_per_turn

    def apply_turn(self, target: Entity) -> str:
        target.hp = target.hp - self._damage_per_turn
        return f"{target.name} bị trừ {self._damage_per_turn} bởi hiệu ứng {self._name}"


class StunEffect(StatusEffect):
    def __init__(self, duration: int = 1) -> None:
        super().__init__('Choáng', duration, True)

    def apply_turn(self, target: Entity) -> str:
        """Xử lí mất lượt khi bị choáng ở trong battle.py, duyệt qua 
        toàn bộ hiệu ứng đang có của vật thể, nếu có một hiệu ứng nào block action thì bỏ qua lượt."""
        return f"{target.name} đang bị choáng"

    @property
    def blocks_action(self):
        return True


class SilenceEffect(StatusEffect):
    def __init__(self, duration: int = 1) -> None:
        super().__init__('Câm lặng', duration, True)

    def apply_turn(self, target: Entity) -> str:
        """Xử lí câm lặng ở trong battle.py, duyệt qua toàn bộ 
        hiệu ứng đang có của nhân vật, nếu có hiệu ứng block skill, nếu lượt đó nhân vật chọn 
        sử dụng skill thì chuyển hành động về đánh thường, nếu hành động lượt đó là đánh thường thì giữ nguyên"""
        return f"{target.name} đang bị câm lặng"

    @property
    def block_skills(self):
        return True

# 1 vài hiệu ứng khác như Taunt, HealReduction, Shield có thể tùy tình huống rồi thêm sau

class StatModifyEffect(StatusEffect):
    def __init__(self, name: str, flat_modify: dict[str, float] | None = None, percent_modify: dict[str, float] | None = None, duration: int = 2) -> None:
        self._flat = dict(flat_modify) if flat_modify else {}
        self._percent = dict(percent_modify) if percent_modify else {}
        is_debuff = any(v < 0 for v in self._flat.values()) or any(v < 0 for v in self._percent.values())
        super().__init__(name = name, duration = duration, is_debuff = is_debuff)

    @classmethod
    def from_flat(cls, name: str, modifiers: dict[str, int], duration: int = 2) -> StatModifyEffect:
        return cls(name = name, flat_modify = modifiers, duration = duration)

    @classmethod
    def from_percent(cls, name: str, modifiers: dict[str, float], duration: int = 2) -> StatModifyEffect:
        return cls(name = name, percent_modify = modifiers, duration = duration)

    def apply_turn(self, target):
        return super().apply_turn(target)
    
    


        



    