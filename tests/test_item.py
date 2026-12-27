import pytest

from rpg_game.character import Warrior
from rpg_game.item import (
    Armor,
    BuffPotion,
    HealingPotion,
    Inventory,
    StatBonus,
    Weapon,
)
from rpg_game.skill import StatModifyEffect


def test_stat_bonus_add_and_str() -> None:
    b1 = StatBonus(max_hp=20, attack=5)
    b2 = StatBonus(attack=3, defense=4, speed=2)
    total = b1 + b2

    assert total == StatBonus(max_hp=20, attack=8, defense=4, speed=2)
    assert "+20 HP" in str(total)
    assert "+8 ATK" in str(total)
    assert str(StatBonus()) == "Không cộng chỉ số"


def test_item_validation() -> None:
    with pytest.raises(ValueError):
        HealingPotion(name="   ", heal_amount=20)

    with pytest.raises(ValueError):
        HealingPotion(name="Bình máu", heal_amount=20, value=-5)

    with pytest.raises(ValueError):
        HealingPotion(name="Bình máu", heal_amount=0)


def test_healing_potion_use() -> None:
    hero = Warrior(name="Garen")
    potion = HealingPotion(name="Bình máu", heal_amount=30, value=15)

    assert potion.is_consumable is True
    hero.take_damage(50)
    hp_before = hero.hp

    log = potion.use(hero)
    assert hero.hp == hp_before + 30
    assert "hồi 30 HP" in log


def test_buff_potion_use() -> None:
    hero = Warrior(name="Garen")
    effect = StatModifyEffect.from_percent("Cuồng Nộ", {"attack": 0.2}, duration=2)
    potion = BuffPotion(name="Thuốc tăng lực", effect=effect, value=25)

    assert potion.is_consumable is True
    log = potion.use(hero)
    assert "Cuồng Nộ" in log
    assert "2 lượt" in log


def test_weapon_and_armor_equip() -> None:
    hero = Warrior(name="Garen")
    sword = Weapon.from_attack(name="Kiếm B.F", attack_bonus=15, value=100)
    armor = Armor.from_defense(name="Giáp Gai", defense_bonus=10, hp_bonus=30, value=120)

    assert sword.is_consumable is False
    assert sword.slot == "weapon"
    assert armor.slot == "armor"

    sword.use(hero)
    assert hero.weapon == sword

    armor.use(hero)
    assert hero.armor == armor