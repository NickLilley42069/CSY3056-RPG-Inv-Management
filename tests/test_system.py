import pytest

from src.invManagement import addItem, removeItem
from src.InvCapacity import isStackable, existingStack
from src.database.connection import get_connection

## T18: Inventory management regression testing
def test_invRegression():
    inventoryId = 2
    itemId = 2

    dbConnection = get_connection()

    dbConnection.execute("""
        DELETE FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId))

    dbConnection.commit()

    assert addItem(inventoryId, itemId, 2) is True

    result = dbConnection.execute("""
    SELECT quantity FROM inventory_item WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    assert result == (2,),  f"Expected (2,), got {result}"

    print("Stackable:", isStackable(itemId))
    print("Existing stack:", existingStack(inventoryId, itemId))
    print(addItem(inventoryId, itemId, 3))

    result = dbConnection.execute("""
    SELECT quantity FROM inventory_item WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    assert result == (5,), "Item equals 5"

    removeItem(inventoryId, itemId, 2)

    result = dbConnection.execute("""
    SELECT quantity FROM inventory_item WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    assert result == (3,), "Item equals 3"


    removeItem(inventoryId, itemId, 3)

    result = dbConnection.execute("""
    SELECT quantity FROM inventory_item WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    dbConnection.close()

    assert result is None, "Item no longer exists"

## T19: Equipment management regression testing
def test_equipRegression():
    pass

## T20: Complete inventory system workflow
def test_scenario():
    pass