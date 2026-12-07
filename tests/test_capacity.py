import pytest

from src.InvCapacity import checkSlots, checkWeight, stackItems, calcTotalInvWeight
from src.database.connection import get_connection

## T05: Calculate total inventory weight
def test_calculateWeight():
    assert calcTotalInvWeight(1) == 80

## T06: Calculate occupied inventory slots

## T07: Slot capacity boundary testing
@pytest.mark.parametrize("usedSlots, maxSlots, expected", [
    (4, 5, True),
    (5, 5, False),
    (6, 5, False)
])
def test_slotBoundary(usedSlots, maxSlots, expected):
    assert checkSlots(usedSlots, maxSlots) == expected

## T08: Weight restriction boundary testing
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


## T09: Add an item that reaches maximum weight

## T14: Parameterised weight calculations

## T15: Check stackability of different item types

## T17: Recalculate capacity after removing an item