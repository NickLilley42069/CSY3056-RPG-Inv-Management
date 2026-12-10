import pytest

from src.database.connection import get_connection
from src.invManagement import addItem
from src.InvCapacity import overcumbering, inventorySlots
from src.equipManagement import equipItem, unequipItem, itemCompatibility, checkSlotAvailability, getEquipmentSlots

## T11: Equip a sword
def test_equipItem():
    inventoryItemId = 1
    slot = "RHand"

    dbConnection = get_connection()

    dbConnection.execute("""
        DELETE FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,))

    dbConnection.commit()

    assert equipItem(inventoryItemId, slot) is True

    result = dbConnection.execute("""
        SELECT equipmentSlot FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

    dbConnection.close()

    assert result is not None
    assert result[0] == "RHand"

## T12: Unequip a torch
def test_unequipItem():
    inventoryItemId = 2
    dbConnection = get_connection()

    dbConnection.execute("""
        DELETE FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,))

    dbConnection.execute("""
        INSERT INTO equipment (inventoryItemId, equipmentSlot)
        VALUES (?, ?)
    """, (inventoryItemId, "LHand"))

    dbConnection.commit()

    unequipItem(inventoryItemId)

    result = dbConnection.execute("""
        SELECT * FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

    dbConnection.close()

    assert result is None

## T13: Parameterised equipment slot compatibility
@pytest.mark.parametrize("itemSlot, targetSlot, expected", [
    ("RHand", "RHand", True),
    ("RHand", "LHand", True),
    ("LHand", "RHand", True),
    ("LHand", "LHand", True),
    ("BothHands", "BothHands", True),
    ("BothHands", "RHand", False),
    ("BothHands", "LHand", False),
    (None, "RHand", False),
    (None, "LHand", False),
    ("RHand", "Invalid", False)
])
def test_slotCompatibility(itemSlot, targetSlot, expected):
    assert itemCompatibility(itemSlot, targetSlot) == expected


@pytest.mark.parametrize("itemSlot, targetSlot, expected", [
    ([], "RHand", True),
    ([], "LHand", True),
    ([], "BothHands", True),
    (["RHand"], "LHand", True),
    (["LHand"], "RHand", True),
    (["RHand"], "RHand", False),
    (["LHand"], "LHand", False),
    (["RHand"], "BothHands", False),
    (["LHand"], "BothHands", False),
    (["BothHands"], "RHand", False),
    (["BothHands"], "LHand", False),
    (["BothHands"], "BothHands", False),
    (["RHand", "LHand"], "BothHands", False)
])
def test_slotAvailability(itemSlot, targetSlot, expected):
    assert checkSlotAvailability(itemSlot, targetSlot) == expected

def test_getEquipmentSlots():
    inventoryItemId = 1
    dbConnection = get_connection()

    dbConnection.execute("""
        DELETE FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,))

    dbConnection.execute("""
        INSERT INTO equipment (inventoryItemId, equipmentSlot)
        VALUES (?, ?)
    """, (inventoryItemId, "RHand"))

    dbConnection.commit()
    dbConnection.close()

    itemSlot, equippedSlots = getEquipmentSlots(inventoryItemId)

    assert itemSlot == "RHand"
    assert "RHand" in equippedSlots

## T16: Add, equip and unequip an item
def test_addEquipUnequip():
    itemId = 1

    dbConnection = get_connection()

    playerId = dbConnection.execute("""
        INSERT INTO player (username, gold)
        VALUES (?, ?)
    """, ("TestPlayer", 100)).lastrowid

    inventoryId = dbConnection.execute("""
        INSERT INTO inventory (playerId, maxSlots, maxWeight)
        VALUES (?, ?, ?)
    """, (playerId, 10, 100)).lastrowid

    dbConnection.commit()
    dbConnection.close()

    assert addItem(inventoryId, itemId, 1) is True

    dbConnection = get_connection()

    inventoryItemId = dbConnection.execute("""
        SELECT inventoryItemId
        FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()[0]

    dbConnection.close()

    assert equipItem(inventoryItemId, "RHand") is True

    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT equipmentSlot FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

    assert result is not None
    assert result[0] == "RHand"

    unequipItem(inventoryItemId)

    result = dbConnection.execute("""
        SELECT * FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

    assert result is None

    result = dbConnection.execute("""
        SELECT * FROM inventory_item
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

    assert result is not None

    dbConnection.close()