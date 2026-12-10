import pytest

from src.database.connection import get_connection
from src.equipManagement import equipItem, unequipItem

## T11: Equip a sword
def test_equipItem():
    equipment = {}

    equipItem(equipment, "Hand", "Sword")

    assert equipment["Hand"] == "Sword"

## T12: Unequip a torch
def test_unequipItem():
    equipment = {"Hand": "Torch"}

    unequipItem(equipment, "Hand")

    assert "Hand" not in equipment

## T13: Parameterised equipment slot compatibility

## T16: Add, equip and unequip an item