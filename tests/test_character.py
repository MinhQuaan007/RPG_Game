import pytest

from rpg_game.character import Archer, Mage, Tanker, Warrior
from rpg_game.skill import (
    FlyingAbility,
    PoisonEffect,
    RegenAbility,
    SilenceEffect,
    StatModifyEffect,
    StunEffect,
)


def test_take_damage() -> None:
    hero = Warrior(name="Chien binh 1")

    lost = hero.take_damage(25)

    assert lost == 25 - hero.defense
    assert hero.hp == hero.max_hp - lost


def test_heal_cannot_go_over_max_hp() -> None:
    hero = Warrior(name="Chien binh 4")

    hero.take_damage(50)
    hero.heal(60)

    assert hero.hp == hero.max_hp


def test_hp_cannot_go_below_zero() -> None:
    hero = Warrior(name="Chien binh 2")
    hero.take_damage(999)
    assert hero.hp == 0
    assert hero.is_alive is False


def test_take_damage_minimum_one_and_validation() -> None:
    hero = Warrior(name="Garen")

    assert hero.take_damage(0) == 0
    assert hero.take_damage(5) == 1
    assert hero.hp == hero.max_hp - 1

    with pytest.raises(ValueError):
        hero.take_damage(-10)


def test_heal_negative_raises() -> None:
    hero = Warrior(name="Garen")

    with pytest.raises(ValueError):
        hero.heal(-5)


def test_basic_attack_power_technique_and_invalid_style() -> None:
    attacker = Warrior(name="Garen")
    target = Tanker(name="Braum")

    _, power_dmg = attacker.basic_attack("power", target)
    assert power_dmg == round(attacker.attack * 1.5)

    _, tech_dmg = attacker.basic_attack("technique", target)
    assert tech_dmg == attacker.attack
    assert attacker.rage == pytest.approx(0.2)

    with pytest.raises(ValueError):
        attacker.basic_attack("magic", target)


def test_apply_boss_bonus_and_validation() -> None:
    hero = Warrior(name="Garen")
    old_hp, old_atk = hero.max_hp, hero.attack
    old_def, old_spd = hero.defense, hero.speed

    hero.apply_boss_bonus()

    factor = 1.0 + hero.growth_rate
    assert hero.max_hp == round(old_hp * factor)
    assert hero.attack == round(old_atk * factor)
    assert hero.defense == round(old_def * factor)
    assert hero.speed == round(old_spd * factor)

    with pytest.raises(ValueError):
        hero.apply_boss_bonus(0)


def test_hero_cooldown() -> None:
    hero = Warrior(name="Garen")
    assert hero.can_use_skill("skill_1") is True

    hero.start_cooldown("skill_1", 2)
    assert hero.can_use_skill("skill_1") is False

    hero.reduce_cooldowns()
    assert hero.can_use_skill("skill_1") is False

    hero.reduce_cooldowns()
    assert hero.can_use_skill("skill_1") is True


def test_hero_add_ability_limit_two() -> None:
    hero = Warrior(name="Garen")
    msg_ok = hero.add_ability(FlyingAbility())
    assert "Bay" in msg_ok

    msg_full = hero.add_ability(RegenAbility(heal_percent=0.1))
    assert "2 nội tại" in msg_full


def test_warrior_skills_and_ultimate() -> None:
    hero = Warrior(name="Garen")
    target = Tanker(name="T1")

    hero.skill_1([target])
    assert target.hp < target.max_hp
    assert hero.can_use_skill("skill_1") is False

    with pytest.raises(ValueError):
        hero.skill_1([target])

    hero.skill_2()
    assert hero.can_use_skill("skill_2") is False

    with pytest.raises(ValueError):
        hero.ultimate_skill([target])

    hero.rage = 1.0
    hero.ultimate_skill([target])
    assert hero.rage == 0.0


def test_mage_skills_and_ultimate() -> None:
    hero = Mage(name="Lux")
    t1 = Warrior(name="T1")
    t2 = Warrior(name="T2")

    hero.skill_1([t1])
    assert t1.hp < t1.max_hp
    assert hero.can_use_skill("skill_1") is False

    hero.skill_2([t2])
    assert t2.hp < t2.max_hp
    assert hero.can_use_skill("skill_2") is False

    with pytest.raises(ValueError):
        hero.ultimate_skill([t1, t2])

    hero.rage = 1.0
    hp1_before, hp2_before = t1.hp, t2.hp
    hero.ultimate_skill([t1, t2])
    assert t1.hp < hp1_before
    assert t2.hp < hp2_before
    assert hero.rage == 0.0


def test_archer_skills_and_ultimate() -> None:
    hero = Archer(name="Ashe")
    t1 = Warrior(name="T1")
    t2 = Warrior(name="T2")

    hero.skill_1([t1])
    assert t1.hp < t1.max_hp

    hero.skill_2()
    assert hero.can_use_skill("skill_2") is False

    hero.rage = 1.0
    hp1_before, hp2_before = t1.hp, t2.hp
    hero.ultimate_skill([t1, t2])
    assert t1.hp < hp1_before
    assert t2.hp < hp2_before
    assert hero.rage == 0.0


def test_tanker_skills_and_ultimate() -> None:
    hero = Tanker(name="Braum")
    t1 = Warrior(name="T1")
    t2 = Warrior(name="T2")

    hero.skill_1()
    assert hero.can_use_skill("skill_1") is False

    old_max_hp = hero.max_hp
    hero.skill_2([t1])
    assert hero.max_hp > old_max_hp
    assert t1.hp < t1.max_hp

    hero.rage = 1.0
    hp1_before, hp2_before = t1.hp, t2.hp
    hero.ultimate_skill([t1, t2])
    assert t1.hp < hp1_before
    assert t2.hp < hp2_before
    assert hero.rage == 0.0


def test_status_effects() -> None:
    hero = Warrior(name="Garen")

    poison = PoisonEffect(damage_per_turn=10, duration=2)
    poison.apply_turn(hero)
    assert hero.hp == hero.max_hp - 10

    poison.apply_effect_again(3)
    assert poison.duration == 3
    poison.tick()
    assert poison.duration == 2
    assert poison.is_expired is False

    with pytest.raises(ValueError):
        PoisonEffect(damage_per_turn=0)

    stun = StunEffect(duration=1)
    assert stun.blocks_action is True
    stun.tick()
    assert stun.is_expired is True

    silence = SilenceEffect(duration=1)
    assert silence.block_skills is True

    buff = StatModifyEffect.from_flat("Tăng AD", {"attack": 5}, duration=2)
    debuff = StatModifyEffect.from_percent("Phá Giáp", {"defense": -0.2}, duration=2)
    assert buff.is_debuff is False
    assert debuff.is_debuff is True


def test_abilities_regen_and_flying() -> None:
    hero = Warrior(name="Garen")
    attacker = Mage(name="Lux")

    regen = RegenAbility(heal_percent=0.1)
    # Trả về chuỗi rỗng khi đối tượng đã chết hoặc đang đầy máu
    assert regen.on_turn_end(hero) == ""

    hero.take_damage(50)
    hp_before = hero.hp
    log = regen.on_turn_end(hero)
    assert hero.hp > hp_before
    assert "hồi" in log

    with pytest.raises(ValueError):
        RegenAbility(heal_percent=0.0)

    flying = FlyingAbility(dodge_chance=1.0)
    new_dmg, dodge_log = flying.modify_incoming_damage(hero, attacker, 30)
    assert new_dmg == 0
    assert "né" in dodge_log

    with pytest.raises(ValueError):
        FlyingAbility(dodge_chance=1.5)
