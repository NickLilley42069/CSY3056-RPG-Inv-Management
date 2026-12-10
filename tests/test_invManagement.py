import pytest

from src.invManagement import addItem, removeItem, updateItem
from src.database.connection import get_connection

## T01: Add an item
def test_addItem():
    ## Open the db connection
    dbConnection = get_connection()

    ## insert a new player value, make space in the inventory for the new item being added and add the new item, all of these with the correct values in the database
    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 8")
    dbConnection.commit()

    ## add a sword to the players inventory
    addItem(8, 1, 1)

    ## use select for the test with the variables result to fetch the values to see if the sword was added
    result = dbConnection.execute("""
        SELECT quantity FROM inventory_item
        WHERE inventoryId = 8 AND itemId = 1
    """).fetchall()

    ## close the database connection
    dbConnection.close()

    ## check that the sword has been added
    assert result == [(1,)], "Item was not added to the inventory correctly"

## T02: Remove an Item
def test_removeItem():
    dbConnection = get_connection()

    ## Need to insert fresh values into the database so that it can be removed by the test
    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 2")
    dbConnection.commit()

    ## add item says to add a potion but then by using remove item, it is removed
    assert addItem(2, 5, 5) is True
    removeItem(2, 5, 1)

    ## this is tested by selecting the quantity and seeing if it matches up to the id of the potion
    result = dbConnection.execute("""
        SELECT quantity FROM inventory_item
        WHERE inventoryId = 2 AND itemId = 5
    """).fetchall()

    dbConnection.close()

    ## Check that one potion was removed
    assert result == [(4,)], "Item was not removed correctly"

## TO3: Update an Item
def test_updateItem():
    dbConnection = get_connection()

    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 3")
    dbConnection.commit()

    addItem(3, 1, 1)
    updateItem(3, 1, 4)

    result = dbConnection.execute("""
        SELECT itemId FROM inventory_item
        WHERE inventoryId = 3
    """).fetchall()

    dbConnection.close()

    assert result == [(4,)], "Item was not removed from the inventory"

## T04: Stack multiple quantities of an Item
def test_stackQuantity():
    dbConnection = get_connection()

    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 4")
    dbConnection.commit()

    addItem(4, 5, 3)
    addItem(4, 5, 2)

    result = dbConnection.execute(
        "SELECT quantity FROM inventory_item WHERE inventoryId=4 AND itemId=5"
    ).fetchall()

    dbConnection.close()

    assert result == [(5,)], "Items were not stacked correctly"

## T10: Remove the final item in a stack
def test_lastItemRemove():
    dbConnection = get_connection()

    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 5")
    dbConnection.commit()

    assert addItem(5, 6, 1) is True
    removeItem(5, 6, 1)

    result = dbConnection.execute(
        "SELECT quantity FROM inventory_item WHERE inventoryId = 5 AND itemId = 6"
    ).fetchall()

    dbConnection.close()

    assert result == [], "Empty item stack was not removed"
