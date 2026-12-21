import pytest
from src.rpg_game.character import Entity, Hero, Warrior

def test_take_damage() -> None:
    hero = Warrior(name = "Chien binh 1", max_hp = 100, attack = 20, defense = 5)

    lost = hero.take_damage(25)

    assert lost == 20
    assert hero.hp == 80

def test_heal_cannot_go_over_max_hp() -> None:
    hero = Warrior(name = "Chien binh 4", max_hp = 100, attack = 20, defense = 5)

    hero.take_damage(50)
    heal = hero.heal(60)

    assert hero.hp == 100

def test_hp_cannot_go_below_zero() -> None:
    hero = Warrior(name = "Chien binh 2", max_hp = 50, defense = 0)
    hero.take_damage(999)
    assert hero.hp == 0
    assert hero.is_alive is False


def test_negative_max_hp_raises_error() -> None:
    with pytest.raises(ValueError):
        Warrior(name = "Chien binh 3", max_hp = -10)
