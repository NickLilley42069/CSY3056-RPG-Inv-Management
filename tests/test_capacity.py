import pytest

from src.InvCapacity import checkSlots, checkWeight, stackItems, calcTotalInvWeight
from src.database.connection import get_connection

## T05: Calculate total inventory weight
def test_calculateWeight():
    dbConnection = get_connection()

    dbConnection.execute("INSERT OR IGNORE INTO player VALUES (6, 'player6', 0)")
    dbConnection.execute("INSERT OR IGNORE INTO inventory VALUES (6, 6, 20, 100)")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (7, 'Sword', 'Weapon', 5, 100, 0, 'Hand')")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (8, 'Potion', 'Consumable', 2, 10, 1, NULL)")

    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 6")

    dbConnection.execute("INSERT INTO inventory_item (inventoryId, itemId, quantity) VALUES (6, 7, 1)")
    dbConnection.execute("INSERT INTO inventory_item (inventoryId, itemId, quantity) VALUES (6, 8, 3)")

    dbConnection.commit()
    dbConnection.close()

    assert calcTotalInvWeight(6) == 11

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