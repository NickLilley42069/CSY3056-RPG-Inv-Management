import pytest

from src.invManagement import addItem, isStackable, removeItem
from src.InvCapacity import checkSlots, checkWeight, stackItems, calcTotalInvWeight, calcOccupiedSlots
from src.database.connection import get_connection

## T05: Calculate total inventory weight
@pytest.fixture
def add_itemsForTest():
    dbConnection = get_connection()
    itemIds = []

    items = [
        ("Shield", "Armour", 20, 100, 0, None),
        ("Helmet", "Armour", 5, 25, 0, None)
    ]

    for item in items:
        itemId = dbConnection.execute(
        """INSERT INTO item (
            itemName, itemType, itemWeight,
            itemValue, stackable, equipmentSlot
        )
        VALUES (?, ?, ?, ?, ?, ?)""", item).lastrowid

        itemIds.append(itemId)

    dbConnection.commit()
    dbConnection.close()

    yield itemId

    ##removing the items

    dbConnection = get_connection()

    for itemId in itemIds:
        dbConnection.execute(
            "DELETE FROM inventory_item WHERE itemId = ?", (itemId,)
        )

        dbConnection.execute(
            "DELETE FROM item WHERE itemId = ?", (itemId,)
        )

    dbConnection.commit()
    dbConnection.close()

@pytest.mark.parametrize ("itemName, quantity, weightTotal", [
    ("Sword", 1, 5),
    ("Helmet", 2, 10),
    ("Shield", 2, 40)
])
def test_calculateWeight(itemName, quantity, weightTotal, add_itemsForTest):
    inventoryId = 6
    dbConnection = get_connection()

    dbConnection.execute(
    "DELETE FROM inventory_item WHERE inventoryId = ?",
    (inventoryId,))

    itemId = dbConnection.execute("SELECT itemId FROM item WHERE itemName = ?", (itemName,)).fetchone()[0]
    dbConnection.execute("INSERT INTO inventory_item (inventoryId, itemId, quantity) VALUES (?, ?, ?)", (inventoryId, itemId, quantity))

    dbConnection.commit()
    dbConnection.close()

    assert calcTotalInvWeight(inventoryId) == weightTotal


## T06: Calculate occupied inventory slots
def test_calculateSlots():
    dbConnection = get_connection()
    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 10")
    dbConnection.commit()
    dbConnection.close()

    addItem(10, 1, 1)
    addItem(10, 5, 5)

    assert calcOccupiedSlots(10) == 2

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
def test_reachMaxWeight():
    dbConnection = get_connection()

    playerId = dbConnection.execute(
        "INSERT INTO player (username, gold) VALUES ('WeightTest', 0)"
    ).lastrowid

    inventoryId = dbConnection.execute(
        "INSERT INTO inventory (playerId, maxSlots, maxWeight) VALUES (?, 20, 100)",
        (playerId,)).lastrowid

    dbConnection.commit()
    dbConnection.close()

    addItem(inventoryId, 5, 90)

    assert calcTotalInvWeight(inventoryId) == 90
    assert addItem(inventoryId, 1, 2) == True
    assert calcTotalInvWeight(inventoryId) == 100

## T14: Parameterised weight calculations
@pytest.mark.parametrize("quantity, expectedWeight", [
    (1, 1),
    (5, 5),
    (10, 10),
    (100, 100)
])
def test_weightQuantities(quantity, expectedWeight):
    dbConnection = get_connection()

    playerId = dbConnection.execute(
        "INSERT INTO player (username, gold) VALUES ('WeightQuantityTest', 0)"
    ).lastrowid

    inventoryId = dbConnection.execute(
        "INSERT INTO inventory (playerId, maxSlots, maxWeight) VALUES (?, 20, 100)",
        (playerId,)
    ).lastrowid

    dbConnection.commit()
    dbConnection.close()

    addItem(inventoryId, 5, quantity)

    assert calcTotalInvWeight(inventoryId) == expectedWeight

## T15: Check stackability of different item types
@pytest.mark.parametrize("itemId, expected", [
    (1, False),
    (2, True),
    (4, False),
    (5, True),
    (6, True)
])
def test_itemStackability(itemId, expected):
    assert isStackable(itemId) == expected

## T17: Recalculate capacity after removing an item
def test_recalculateCapacity():
    dbConnection = get_connection()

    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 15")
    dbConnection.commit()
    dbConnection.close()

    assert addItem(15, 1, 1) is True
    assert addItem(15, 5, 5) is True

    assert calcTotalInvWeight(15) == 10
    assert calcOccupiedSlots(15) == 2

    removeItem(15, 1, 1)

    assert calcTotalInvWeight(15) == 5
    assert calcOccupiedSlots(15) == 1

    removeItem(15, 5, 1)

    assert calcTotalInvWeight(15) == 4
    assert calcOccupiedSlots(15) == 1