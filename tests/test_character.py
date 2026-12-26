import pytest
from src.rpg_game import character

def test_take_damage() -> None:
    hero = character.Warrior(name = "Chien binh 1")

    lost = hero.take_damage(25)

    assert lost == 25 - hero.defense
    assert hero.hp == hero.max_hp - lost

def test_heal_cannot_go_over_max_hp() -> None:
    hero = character.Warrior(name = "Chien binh 4")

    hero.take_damage(50)
    heal = hero.heal(60)

    assert hero.hp == hero.max_hp

def test_hp_cannot_go_below_zero() -> None:
    hero = character.Warrior(name = "Chien binh 2")
    hero.take_damage(999)
    assert hero.hp == 0
    assert hero.is_alive is False
