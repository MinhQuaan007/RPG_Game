# Chứa các lớp nhân vật, quái
from abc import ABC, abstractmethod

class Entity(ABC):
    """
    (Đóng vai trò là 1 Interface)
    Chứa các thông tin về 1 vật thể như con người, quái vật hoặc đồ vật có chức năng
    """
    def __init__(self, name: str = "", hp: int = 0) -> None:
        self_hp = hp
        self._name = name
        self._is_alive = True

class Hero(Entity):
    """
    @abstractclass
    Chứa thông tin về lớp nhân vật anh hùng
    """
    pass

class Warrior(Hero):
    pass

class Mage(Hero):
    pass

class Archer(Hero):
    pass

class Tanker(Hero):
    pass

class Monster(Entity):
    """
    @abstractclass
    Chứa thông tin cơ bản của lớp quái vật
    """
    pass
