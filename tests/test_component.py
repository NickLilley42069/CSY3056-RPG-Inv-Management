from src.component import addItem, removeItem, updateItem, checkSlots
from src.database.connection import get_connection

## Basic CRUD level functionality of the inventory system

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
    assert result == (1,)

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
    assert result is None

def test_updateItem():
    dbConnection = get_connection()

    ## an extra db execution is used to update the item from a generic sword to an iron sword
    dbConnection.execute("INSERT OR IGNORE INTO player VALUES (3, 'player3', 0)")
    dbConnection.execute("INSERT OR IGNORE INTO inventory VALUES (3, 3, 20, 100)")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (3, 'Sword', 'Weapon', 5, 100, 0, 'Hand')")
    dbConnection.execute("INSERT OR IGNORE INTO item VALUES (4, 'Iron Sword', 'Weapon', 7, 150, 0, 'Hand')")
    dbConnection.commit()

    ## add item makes sure there is 
    addItem(3, 3, 1)
    updateItem(3, 3, 4)

    result = dbConnection.execute(
        "SELECT itemId FROM inventory_item WHERE inventoryId = 3"
    ).fetchone()

    dbConnection.close()

    assert result == (4,)


## Inventory Capacity

def test_availableSlots():
    assert checkSlots(4, 5) is True

def test_fullSlots():
    assert checkSlots(5, 5) is False

## Equipment Management