# Chứa các lớp nhân vật, quái
from __future__ import annotations

import random
from abc import ABC, abstractmethod
from src.rpg_game.skill import Ability, StatusEffect


class Entity(ABC):
    """
    (Đóng vai trò là 1 Interface)
    Chứa các thông tin về 1 vật thể như con người hoặc quái vật.
    """

    entity_count: int = 0

    def __init__(self, name: str, max_hp: int, attack: int = 0, defense: int = 0, speed: int = 0, status_resist: float = 0.0, dodge: float = 0) -> None:
        if not name.strip():
            raise ValueError("Tên thực thể không được để trống.")
        if max_hp <= 0:
            raise ValueError("HP tối đa phải lớn hơn 0.")
        if attack < 0 or defense < 0 or speed < 0:
            raise ValueError("Các chỉ số ATK, DEF, SPEED không được âm.")
        if not (0.0 <= status_resist <= 1.0):
            raise ValueError("Chỉ số kháng hiệu ứng phải trong khoảng từ 0.0 đến 1.0 tương ứng với [0, 100]%.")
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
        self.hp = self._hp - actual_damage
        return actual_damage

    def heal(self, amount: int) -> int:
        """Hồi HP (không vượt quá max_hp) và trả về lượng HP thực tế được hồi."""
        if amount < 0:
            raise ValueError("Lượng hồi máu không được âm.")
        old_hp = self._hp
        self.hp = self._hp + amount
        return self._hp - old_hp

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

    growth_rate: float = 0.12 # override lại cho mỗi loại nhân vật
    MAX_ABILITIES = 2

    def __init__(self, name: str, max_hp: int, attack: int = 0, defense: int = 0, speed: int = 0, status_resist: float = 0.0, weapon: str | None = None) -> None:
        super().__init__(name = name, max_hp = max_hp, attack = attack, defense = defense, speed = speed, status_resist = status_resist)
        self._inventory: list[str] = []
        self._weapon: str | None = weapon
        self._armor: str | None = None
        self._ability: list[Ability] = self.add_ability()

    @property
    def weapon(self) -> str | None:
        """Trả về vũ khí đang trang bị."""
        return self._weapon

    @property
    def armor(self) -> str | None:
        """Trả về giáp đang trang bị."""
        return self._armor

    def equip_weapon(self, weapon: str | None) -> None:
        """Trang bị hoặc tháo vũ khí."""
        self._weapon = weapon

    def equip_armor(self, armor: str | None) -> None:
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

    def basic_attack(self, style: str, target: Entity) -> int:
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
            raise ValueError(f"Kiểu đánh không hợp lệ: '{style}'. Chỉ chấp nhận: 'power', 'technique', 'speed'.")
        
        target.take_damage(damage)

        return f"{self.name} đánh thường gây ra {damage} sát thương lên {target.name}.", damage

    def add_ability(self, ability: Ability) -> str:
        if len(self._ability) < 2:
            self._ability.append(ability)
            return f"Đã thêm nội tại \"{ability.name}\" cho nhân vật {self.name}."

        return "Nhân vật đã có 2 nội tại, gỡ 1 nội tại trước khi thêm."

    @abstractmethod
    def add_ability(self, ability: Ability) -> None:
        """Thêm nội tại cho nhân vật."""
        pass

    @abstractmethod
    def skill_1(self, target: list[Entity]) -> str:
        """Kỹ năng thứ nhất của nhân vật. Thực thi kĩ năng lên 1 hoặc nhiều mục tiêu và trả về chuỗi log."""
        pass

    @abstractmethod
    def skill_2(self) -> int:
        """Kỹ năng thứ hai của nhân vật. Thực thi kĩ năng lên 1 hoặc nhiều mục tiêu và trả về chuỗi log."""
        pass

    @abstractmethod
    def ultimate_skill(self) -> int:
        """Kỹ năng tối thượng của nhân vật. Thực thi kĩ năng lên 1 hoặc nhiều mục tiêu và trả về chuỗi log."""
        pass

    def __str__(self) -> str:
        weapon_label = self._weapon if self._weapon else "Không"
        armor_label = self._armor if self._armor else "Không"
        return f"{super().__str__()} | Vũ khí: {weapon_label} | Giáp: {armor_label}"


class Warrior(Hero):
    """Lớp nhân vật Chiến binh. Cân bằng giữa máu và lượng damage gây ra."""
    def __init__(self) -> None:
        set_name = input('Xin mời nhập tên cho nhân vật Chiến binh: ')
        super().__init__(name = set_name, max_hp = 140, attack = 26, defense = 10, speed = 12, weapon = 'Kiếm')

    def skill_1(self, target: Entity) -> int:
        return 10

    def skill_2(self):
        return 20

    def ultimate_skill(self):
        return 30


class Mage(Hero):
    """Lớp nhân vật pháp sư. Máu giấy và lượng damage gây ra lớn."""
    def __init__(self) -> None:
        set_name = input('Xin mời nhập tên cho nhân vật Pháp sư: ')
        super().__init__(name = set_name, max_hp = 95, attack = 32, defense = 5, speed = 14, weapon = 'Trượng')


class Archer(Hero):
    """Lớp nhân vật xạ thủ. Lượng máu và damge gây ra vừa phải, tốc độ đánh nhanh."""
    def __init__(self) -> None:
        set_name = input('Xin mời nhập tên cho nhân vật Xạ thủ: ')
        super().__init__(name = set_name, max_hp = 110, attack = 28, defense = 6, speed = 18, weapon = 'Cung')


class Tanker(Hero):
    def __init__(self) -> None:
        set_name = input('Xin mời nhập tên cho nhân vật Đỡ đòn: ')
        super().__init__(name = set_name, max_hp = 190, attack = 16, defense = 14, speed = 9, weapon = 'Khiên')


class Monster(Entity):
    """
    @abstractclass
    Chứa thông tin cơ bản của lớp quái vật
    """