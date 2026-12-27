import random

import pytest

from rpg_game.ai import AggressiveAI
from rpg_game.battle import Battle, BattleStatus, HeroActionType, HeroCommand
from rpg_game.character import Boss, Monster, Warrior


@pytest.mark.parametrize("style, mult", [("power", 1.0), ("technique", 1.0), ("speed", 2.0)])
def test_effective_speed(style: str, mult: float) -> None:
    hero = Warrior("A")
    goblin = Monster("Goblin", 50, ai_strategy=AggressiveAI())

    cmd = HeroCommand(hero=hero, 
                      action_type=HeroActionType.BASIC_ATTACK, 
                      targets=(goblin,), 
                      attack_style=style)

    assert cmd.effective_speed() == hero.speed * mult


def test_battle_invalid_value() -> None:
    hero = Warrior("A")
    goblin = Monster("Goblin", 50, ai_strategy=AggressiveAI())

    with pytest.raises(ValueError):
        Battle([], [goblin])

    with pytest.raises(ValueError):
        Battle([hero], [])


def test_battle_speed_order_and_win() -> None:
    hero = Warrior("A") # speed = 12
    goblin = Monster("Goblin", 
                     1, 
                     attack=50, 
                     defense=0, 
                     speed=15, 
                     ai_strategy=AggressiveAI())

    battle = Battle([hero], [goblin], rng=random.Random(1))
    cmd = HeroCommand(hero, 
                      HeroActionType.BASIC_ATTACK, 
                      (goblin,), 
                      attack_style="speed")
    battle.execute_turn([cmd])

    assert not goblin.is_alive
    assert hero.hp == hero.max_hp
    assert battle.status == BattleStatus.WIN
    assert battle.is_over is True


def test_battle_on_log() -> None:
    battle_logs: list[str] = []
    hero = Warrior("A") 
    goblin = Monster("Goblin", 100, attack=10, ai_strategy=AggressiveAI())

    battle = Battle([hero], [goblin], rng=random.Random(1), on_log=battle_logs.append)
    battle.execute_turn([HeroCommand(hero, HeroActionType.BASIC_ATTACK, (goblin,))])

    assert len(battle_logs) > 0
    assert tuple(battle_logs) == battle.logs


def test_battle_boss_ultimate() -> None:
    hero = Warrior("A")
    boss = Boss("Dragon", 
                500, attack=10, 
                defense=0, 
                speed=5, 
                ai_strategy=AggressiveAI(), 
                ultimate_cycle=1, 
                ultimate_damage=50, 
                ultimate_name="Fire")

    battle = Battle([hero], [boss], rng=random.Random(1)) 
    cmd = HeroCommand(hero, HeroActionType.BASIC_ATTACK, (boss,))

    battle.execute_turn([cmd])
    assert boss.charge == 1

    battle.execute_turn([cmd]) 
    assert boss.charge == 0 
    assert any("Fire" in line for line in battle.logs)



