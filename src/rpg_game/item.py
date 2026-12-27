# Chứa các lớp liên quan đến vật phẩm và túi đồ
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING

from rpg_game.skill import StatModifyEffect

if TYPE_CHECKING:
    from rpg_game.character import Hero


@dataclass(frozen=True)
class StatBonus:
    """Gói chỉ số cộng thêm bất biến dùng cho trang bị."""

    max_hp: int = 0
    attack: int = 0
    defense: int = 0
    speed: int = 0

    def __add__(self, other: StatBonus) -> StatBonus:
        """Cộng hai bộ chỉ số bonus lại với nhau."""
        if not isinstance(other, StatBonus):
            return NotImplemented
        return StatBonus(
            max_hp=self.max_hp + other.max_hp,
            attack=self.attack + other.attack,
            defense=self.defense + other.defense,
            speed=self.speed + other.speed,
        )

    def __str__(self) -> str:
        parts: list[str] = []
        if self.max_hp:
            parts.append(f"{self.max_hp:+d} HP")
        if self.attack:
            parts.append(f"{self.attack:+d} ATK")
        if self.defense:
            parts.append(f"{self.defense:+d} DEF")
        if self.speed:
            parts.append(f"{self.speed:+d} SPD")
        return ", ".join(parts) if parts else "Không cộng chỉ số"


class Item(ABC):
    """Lớp cơ sở trừu tượng cho mọi vật phẩm trong trò chơi."""

    def __init__(self, name: str, description: str = "", value: int = 0) -> None:
        if not name.strip():
            raise ValueError("Tên vật phẩm không được để trống.")
        if value < 0:
            raise ValueError("Giá trị vật phẩm không được âm.")
        self._name: str = name.strip()
        self._description: str = description.strip()
        self._value: int = value

    @property
    def name(self) -> str:
        """Trả về tên vật phẩm."""
        return self._name

    @property
    def description(self) -> str:
        """Trả về mô tả vật phẩm."""
        return self._description

    @property
    def value(self) -> int:
        """Trả về giá trị của vật phẩm."""
        return self._value

    @property
    def is_consumable(self) -> bool:
        """Cho biết vật phẩm có bị tiêu hao sau khi dùng hay không."""
        return False

    @abstractmethod
    def use(self, target: Hero) -> str:
        """Sử dụng vật phẩm lên nhân vật mục tiêu và trả về chuỗi log."""

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Item):
            return NotImplemented
        return type(self) is type(other) and self._name == other._name

    def __hash__(self) -> int:
        return hash((type(self), self._name))

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Item):
            return NotImplemented
        return (self._value, self._name) < (other._value, other._name)

    def __str__(self) -> str:
        if self._description:
            return f"{self._name} ({self._value}G): {self._description}"
        return f"{self._name} ({self._value}G)"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self._name!r}, value={self._value})"


class Consumable(Item):
    """Nhóm vật phẩm tiêu hao dùng một lần."""

    @property
    def is_consumable(self) -> bool:
        return True


class HealingPotion(Consumable):
    """Bình thuốc hồi máu trực tiếp cho nhân vật."""

    def __init__(self, name: str, heal_amount: int, description: str = "", value: int = 0) -> None:
        if heal_amount <= 0:
            raise ValueError("Lượng hồi máu phải lớn hơn 0.")
        if not description:
            description = f"Hồi {heal_amount} HP."
        super().__init__(name=name, description=description, value=value)
        self._heal_amount: int = heal_amount

    @property
    def heal_amount(self) -> int:
        """Trả về lượng HP hồi phục."""
        return self._heal_amount

    def use(self, target: Hero) -> str:
        """Hồi HP cho mục tiêu và trả về chuỗi log."""
        healed = target.heal(self._heal_amount)
        return f"{target.name} dùng {self._name}, hồi {healed} HP."


class BuffPotion(Consumable):
    """Bình thuốc gắn hiệu ứng tăng chỉ số tạm thời cho nhân vật."""

    def __init__(
        self, name: str, effect: StatModifyEffect, description: str = "", value: int = 0
    ) -> None:
        if not description:
            description = f"Gắn hiệu ứng {effect.name} ({effect.duration} lượt)."
        super().__init__(name=name, description=description, value=value)
        self._effect: StatModifyEffect = effect

    @property
    def effect(self) -> StatModifyEffect:
        """Trả về hiệu ứng mà bình thuốc gắn lên mục tiêu."""
        return self._effect

    def use(self, target: Hero) -> str:
        """Gắn hiệu ứng lên mục tiêu và trả về chuỗi log."""
        target.add_effect(self._effect)
        return (
            f"{target.name} dùng {self._name}, "
            f"nhận hiệu ứng {self._effect.name} trong {self._effect.duration} lượt."
        )


class Equipment(Item):
    """Lớp cơ sở trừu tượng cho trang bị (vũ khí, giáp)."""

    VALID_SLOTS = ("weapon", "armor")

    def __init__(
        self, name: str, slot: str, bonus: StatBonus, description: str = "", value: int = 0
    ) -> None:
        if slot not in self.VALID_SLOTS:
            raise ValueError(f"Ô trang bị không hợp lệ: '{slot}'.")
        if not description:
            description = str(bonus)
        super().__init__(name=name, description=description, value=value)
        self._slot: str = slot
        self._bonus: StatBonus = bonus

    @property
    def slot(self) -> str:
        """Trả về ô trang bị ('weapon' hoặc 'armor')."""
        return self._slot

    @property
    def bonus(self) -> StatBonus:
        """Trả về gói chỉ số cộng thêm của trang bị."""
        return self._bonus

    def __str__(self) -> str:
        return f"{self._name} [{self._bonus}] ({self._value}G)"


class Weapon(Equipment):
    """Trang bị vũ khí gắn vào ô 'weapon' của anh hùng."""

    def __init__(self, name: str, bonus: StatBonus, description: str = "", value: int = 0) -> None:
        super().__init__(
            name=name, slot="weapon", bonus=bonus, description=description, value=value
        )

    def use(self, target: Hero) -> str:
        """Trang bị vũ khí cho nhân vật."""
        target.equip_weapon(self)
        return f"{target.name} trang bị vũ khí {self._name} ({self._bonus})."

    @classmethod
    def from_attack(cls, name: str, attack_bonus: int, value: int = 0) -> Weapon:
        """Tạo nhanh vũ khí chỉ cộng chỉ số tấn công."""
        return cls(name=name, bonus=StatBonus(attack=attack_bonus), value=value)


class Armor(Equipment):
    """Trang bị giáp gắn vào ô 'armor' của anh hùng."""

    def __init__(self, name: str, bonus: StatBonus, description: str = "", value: int = 0) -> None:
        super().__init__(name=name, slot="armor", bonus=bonus, description=description, value=value)

    @classmethod
    def from_defense(
        cls,
        name: str,
        defense_bonus: int,
        hp_bonus: int = 0,
        value: int = 0,
    ) -> Armor:
        """Tạo nhanh giáp cộng phòng thủ và tùy chọn HP tối đa."""
        return cls(
            name=name,
            bonus=StatBonus(max_hp=hp_bonus, defense=defense_bonus),
            value=value,
        )

    def use(self, target: Hero) -> str:
        """Trang bị giáp cho nhân vật."""
        target.equip_armor(self._name)
        return f"{target.name} trang bị giáp {self._name} ({self._bonus})."


class Inventory:
    """Túi đồ giới hạn sức chứa chứa các vật phẩm của anh hùng."""

    DEFAULT_CAPACITY: int = 10

    def __init__(self, capacity: int = DEFAULT_CAPACITY) -> None:
        if capacity <= 0:
            raise ValueError("Sức chứa túi đồ phải lớn hơn 0.")
        self._capacity: int = capacity
        self._items: list[Item] = []

    @property
    def capacity(self) -> int:
        """Trả về sức chứa tối đa của túi đồ."""
        return self._capacity

    @property
    def is_full(self) -> bool:
        """Kiểm tra túi đồ đã đầy hay chưa."""
        return len(self._items) >= self._capacity

    @property
    def items(self) -> list[Item]:
        """Trả về bản sao danh sách vật phẩm hiện có trong túi."""
        return list(self._items)

    def add(self, item: Item) -> None:
        """Thêm một vật phẩm vào túi đồ."""
        if self.is_full:
            raise ValueError("Túi đồ đã đầy, không thể thêm vật phẩm.")
        self._items.append(item)

    def remove(self, item: Item) -> None:
        """Xóa một vật phẩm khỏi túi đồ."""
        if item not in self._items:
            raise ValueError(f"Không tìm thấy '{item.name}' trong túi đồ.")
        self._items.remove(item)

    def remove_at(self, index: int) -> Item:
        """Xóa và trả về vật phẩm tại vị trí index."""
        if not (0 <= index < len(self._items)):
            raise IndexError(f"Vị trí vật phẩm không hợp lệ: {index}.")
        return self._items.pop(index)

    def use_item(self, index: int, target: Hero) -> str:
        """Dùng vật phẩm tại vị trí index; tự xóa nếu là vật phẩm tiêu hao."""
        if not (0 <= index < len(self._items)):
            raise IndexError(f"Vị trí vật phẩm không hợp lệ: {index}.")
        item = self._items[index]
        log = item.use(target)
        if item.is_consumable:
            self._items.pop(index)
        return log

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item: object) -> bool:
        return item in self._items

    def __str__(self) -> str:
        if not self._items:
            return f"Túi đồ (0/{self._capacity}): Trống"
        lines = [f"Túi đồ ({len(self._items)}/{self._capacity}):"]
        for i, item in enumerate(self._items):
            lines.append(f"  {i + 1}. {item}")
        return "\n".join(lines)
