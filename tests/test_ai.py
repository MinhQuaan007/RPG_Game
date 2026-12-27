import random
from collections.abc import Sequence

import pytest

from rpg_game.ai import (
    ActionType,
    AggressiveAI,
    AIDecision,
    DebuffAI,
    DefensiveAI,
    RandomAI,
)
from rpg_game.character import Boss, Entity, Monster, Warrior


class DummyAI:
    @property
    def name(self) -> str:
        return "Dummy"

    def choose_action(
            self, 
            subject: Entity, 
            allies: Sequence[Entity], 
            enemies: Sequence[Entity], 
            rng: random.Random) -> AIDecision:
        return AIDecision(
            action_type=ActionType.ATTACK, 
            targets=(enemies[0],), 
            description="dummy")

@pytest.fixture
def rng() -> random.Random:
    return random.Random(42)


def test_aggressive_ai_focus_low_hp(rng: random.Random) -> None:
    w1 = Warrior("A")
    w2 = Warrior("B")
    w2.take_damage(50)

    ai = AggressiveAI(aoe_chance=0.0, focus_low_hp_chance=1.0)
    goblin = Monster("Goblin", 50, attack=10, ai_strategy=ai)

    decision = ai.choose_action(goblin, [goblin], [w1, w2], rng)

    assert decision.action_type == ActionType.ATTACK
    assert decision.targets == (w2,)


def test_aggressive_ai_no_targets(rng: random.Random) -> None:
    w = Warrior("A")
    w.take_damage(999)
    ai = AggressiveAI()
    goblin = Monster("Goblin", 50, ai_strategy=ai)

    with pytest.raises(ValueError):
        ai.choose_action(goblin, [goblin], [w], rng)


def test_defensive_ai_heal(rng: random.Random) -> None:
    hero = Warrior("A")
    ai = DefensiveAI(heal_threshold=0.5, heal_chance=1.0)
    m1 = Monster("Slime1", 100, defense=0, ai_strategy=ai)
    m2 = Monster("Slime2", 100, defense=0, ai_strategy=ai)

    m2.take_damage(70)
    decision = ai.choose_action(m1, [m1, m2], [hero], rng)

    assert decision.action_type == ActionType.HEAL
    assert decision.targets == (m2,)


def test_defensive_ai_taunt_and_shield(rng: random.Random) -> None:
    hero = Warrior("A")
    ai = DefensiveAI(heal_chance=0.0, taunt_chance=1.0, shield_chance=1.0)
    m1 = Monster("Golem", 100, ai_strategy=ai)
    m2 = Monster("Slime", 100, ai_strategy=ai)

    decision = ai.choose_action(m1, [m1, m2], [hero], rng)
    
    assert decision.action_type == ActionType.BUFF
    assert decision.targets == (m1,)
    assert decision.effect_name == ("taunt", "shield")    


def test_debuff_ai(rng: random.Random) -> None:
    with pytest.raises(ValueError): 
        DebuffAI(debuffs=())
    ai = DebuffAI(debuffs=("poison",), aoe_chance=0.0)

    hero = Warrior("A")
    m = Monster("Golem", 100, ai_strategy=ai)

    decision = ai.choose_action(m, [m], [hero], rng)

    assert decision.action_type == ActionType.DEBUFF
    assert decision.effect_name == ("poison",) 


def test_random_ai_same_seed() -> None:
    hero = Warrior("A") 
    ai = RandomAI()
    m = Monster("Goblin", 60, ai_strategy=ai)
    decision1 = ai.choose_action(m, [m], [hero], random.Random(42)) 
    decision2 = ai.choose_action(m, [m], [hero], random.Random(42))

    assert decision1 == decision2


def test_monster_dummy_and_boss_charge(rng: random.Random) -> None:
    hero = Warrior("A")
    slime = Monster("Slime", 40, ai_strategy=DummyAI()) 
    boss = Boss("Dragon", 
                300, 
                attack=30, 
                ai_strategy=DummyAI(), 
                ultimate_cycle=2, 
                ultimate_damage=80, 
                ultimate_name="Fire")

    assert slime.choose_action([slime], [hero], rng).description == "dummy"

    decision1 = boss.choose_action([boss], [hero], rng)
    assert decision1.action_type == ActionType.ATTACK
    assert boss.charge == 1
    assert boss.turns_til_ult == 1

    decision2 = boss.choose_action([boss], [hero], rng)
    assert decision2.action_type == ActionType.ATTACK
    assert boss.charge == 2
    assert boss.turns_til_ult == 0

    d3 = boss.choose_action([boss], [hero], rng)
    assert d3.action_type == ActionType.ULTIMATE
    assert boss.charge == 0

    with pytest.raises(ValueError):
        Boss("Err", 100, ai_strategy=DummyAI(), ultimate_cycle=0)