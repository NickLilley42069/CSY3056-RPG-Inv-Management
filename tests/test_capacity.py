import pytest

from src.InvCapacity import checkSlots, checkWeight, stackItems
from src.database.connection import get_connection

## Inventory Capacity

@pytest.mark.parametrize("usedSlots, maxSlots, expected", [
    (4, 5, True),
    (5, 5, False),
    (6, 5, False)
])
def test_slotBoundary(usedSlots, maxSlots, expected):
    assert checkSlots(usedSlots, maxSlots) == expected

## Weight restriction

@pytest.mark.parametrize("currentWeight, additionalWeight, maxWeight, expected", [
    (89, 10, 100, True),
    (90, 10, 100, True),
    (91, 10, 100, False),
    (95, 20, 100, False)
])
def test_weightBoundary(currentWeight, additionalWeight, maxWeight, expected):
    assert checkWeight(currentWeight, additionalWeight, maxWeight) == expected

## item stacking

def test_stackItems():
    assert stackItems(3, 2) == 5