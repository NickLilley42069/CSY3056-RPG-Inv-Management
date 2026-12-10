import pytest

from src.invManagement import addItem, removeItem, updateItem
from src.database.connection import get_connection

## T01: Add an item
def test_addItem():
    ## Open the db connection
    dbConnection = get_connection()

    ## insert a new player value, make space in the inventory for the new item being added and add the new item, all of these with the correct values in the database
    dbConnection.execute("INSERT OR IGNORE INTO player VALUES (1, 'tester', 0)")
    dbConnection.execute("INSERT OR IGNORE INTO inventory VALUES (1, 1, 20, 100)")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (1, 'Sword', 'Weapon', 5, 100, 0, 'Hand')")
    ## commit the insert to the database
    dbConnection.commit()

    ## add a sword to the players inventory
    addItem(1, 1, 1)

    ## use select for the test with the variables result to fetch the values to see if the sword was added
    result = dbConnection.execute("SELECT quantity FROM inventory_item WHERE inventoryId = 1 AND itemId = 1").fetchone()

    ## close the database connection
    dbConnection.close()

    ## check that the sword has been added
    assert result == (1,), "Item was not added to the inventory correctly"

## T02: Remove an Item
def test_removeItem():
    dbConnection = get_connection()

    ## Need to insert fresh values into the database so that it can be removed by the test
    dbConnection.execute("INSERT OR IGNORE INTO player VALUES (2, 'player2', 0)")
    dbConnection.execute("INSERT OR IGNORE INTO inventory VALUES (2, 2, 20, 100)")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (2, 'Potion', 'Consumable', 1, 10, 1, NULL)")
    dbConnection.commit()

    ## add item says to add a potion but then by using remove item, it is removed
    addItem(2, 2, 5)
    removeItem(2, 2)

    ## this is tested by selecting the quantity and seeing if it matches up to the id of the potion
    result = dbConnection.execute("SELECT quantity FROM inventory_item WHERE inventoryId = 2 AND itemId = 2").fetchone()

    dbConnection.close()

    ## checks that the result shows nothing, this is what determines the pass/fail of this test
    assert result is None, "Item was not removed from the inventory"

## TO3: Update an Item
def test_updateItem():
    dbConnection = get_connection()

    dbConnection.execute("INSERT OR IGNORE INTO player VALUES (3, 'player3', 0)")
    dbConnection.execute("INSERT OR IGNORE INTO inventory VALUES (3, 3, 20, 100)")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (3, 'Sword', 'Weapon', 5, 100, 0, 'Hand')")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (4, 'Iron Sword', 'Weapon', 7, 150, 0, 'Hand')")
    dbConnection.commit()

    addItem(3, 3, 1)
    updateItem(3, 3, 4)

    result = dbConnection.execute(
        "SELECT itemId FROM inventory_item WHERE inventoryId = 3"
    ).fetchone()

    dbConnection.close()

    assert result == (4,), "Item was not removed from the inventory"

## T04: Stack multiple quantities of an Item
def test_stackQuantity():
    dbConnection = get_connection()

    dbConnection.execute("INSERT OR IGNORE INTO player VALUES (4, 'player4', 0)")
    dbConnection.execute("INSERT OR IGNORE INTO inventory VALUES (4, 4, 20, 100)")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (5, 'Health Potion', 'Consumable', 1, 20, 1, NULL)")
    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 4 AND itemId = 5")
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

    dbConnection.execute("INSERT OR IGNORE INTO player VALUES (5, 'player5', 0)")
    dbConnection.execute("INSERT OR IGNORE INTO inventory VALUES (5, 5, 20, 100)")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (6, 'Potion', 'Consumable', 1, 20, 1, NULL)")
    dbConnection.commit()

    addItem(5, 6, 1)
    removeItem(5, 6, 1)

    result = dbConnection.execute(
        "SELECT quantity FROM inventory_item WHERE inventoryId = 5 AND itemId = 6"
    ).fetchone()

    dbConnection.close()

    assert result is None, "Empty item stack was not removed"
