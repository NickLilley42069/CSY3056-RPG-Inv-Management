import pytest

from src.database.connection import get_connection
from src.equipManagement import equipItem, unequipItem, itemCompatibility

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
@pytest.mark.parametrize("itemSlot, targetSlot, expected", [
    ("LHand", "RHand", True),
    ("LHand", "LHand", True),
    ("RHand", "RHand", True),
    ("RHand", "LHand", True),
    ("BothHands", "BothHands", True), 
    ("BothHands", "RHand", False), ## the two below are for deciding the dominant hand for an item that requires both hands like a great sword.
    ("BothHands", "LHand", False),
    (None, "LHand", False), ## this n the one below are for non-equipable items (e.g. potions)
    (None, "RHand", False), 
    ("RHand", "Invalid", False) ## prevents using invalid items in an equipment slot
])
def test_slotCompatibility(itemSlot, targetSlot, expected):
    assert itemCompatibility(itemSlot, targetSlot) == expected

## T16: Add, equip and unequip an item