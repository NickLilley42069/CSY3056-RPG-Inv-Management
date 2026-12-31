import pytest

from src.database.connection import get_connection

## Function for new test Id's
@pytest.fixture
def testInventoryId():
    dbConnection = get_connection()

    ##create a new player for each new id
    playerId = dbConnection.execute("INSERT INTO player (username, gold) VALUES (?, ?)",
        ("TESTER", 0)).lastrowid

    ##create the new inventory id
    inventoryId = dbConnection.execute("""
        INSERT INTO inventory (playerId, maxSlots, maxWeight)
        VALUES (?, ?, ?)""", (playerId, 20, 100)).lastrowid

    dbConnection.commit() ##close the database
    dbConnection.close()

    ##use yield to basically pause at this stage of using this function
    yield inventoryId

    dbConnection = get_connection() ##reconnect to the db

    ##delete in the order that best protects the data integrity, e.g. inventory_item uses inventoryId as a fk so this needs to be 
    # deleted first
    dbConnection.execute("""
        DELETE FROM equipment
        WHERE inventoryItemId IN (
            SELECT inventoryItemId FROM inventory_item
            WHERE inventoryId = ?
        )
    """, (inventoryId,))
    ##inventory is deleted via the inventory id
    dbConnection.execute("""
        DELETE FROM inventory_item
        WHERE inventoryId = ?
    """, (inventoryId,))

    ##delete the temporary inventory
    dbConnection.execute("""
        DELETE FROM inventory
        WHERE inventoryId = ?
    """, (inventoryId,))

    ##deletes the test player
    dbConnection.execute(
        "DELETE FROM player WHERE playerId = ?",
        (playerId,)
    )

    dbConnection.commit()
    dbConnection.close()

## This function was made to make it easier to get inventory Id's as prior, they were hardcoded within the function so by developing
## this function and importing, it made for better readability by reducing needing to use most of the syntax in this function in the
## other files to create an inventory for a test

##item details function is an array that will look for an items details based on what parameter is needed that matches it in the array
def getItemDetails(itemName, attribute):
    dbConnection = get_connection()

    item = dbConnection.execute("""
        SELECT itemId, itemName, itemWeight, itemValue, stackable
        FROM item WHERE itemName = ?
    """, (itemName,)).fetchone()

    dbConnection.close()

    if item is None:
        raise ValueError("Item not found")

    itemDetails = {
        "id": item[0],
        "name": item[1],
        "weight": item[2],
        "value": item[3],
        "stackable": item[4]
    }

    return itemDetails[attribute]

## this is one of many functions made for the purpose of retrieving item details by seperating the sql syntax and passing the output into a variable
## of an array containing the id, name, weight, value and a bool value of if the item is stackable

def insertTestItem(inventoryId, itemId, quantity):
    dbConnection = get_connection()

    inventoryItemId = dbConnection.execute("""
        INSERT INTO inventory_item (inventoryId, itemId, quantity)
        VALUES (?, ?, ?)
    """, (inventoryId, itemId, quantity)).lastrowid

    dbConnection.commit()
    dbConnection.close()

    return inventoryItemId

## using this function to reducing the sql syntax of simply needing to insert items into the database, it makes it easier to define the
## insert values elsewhere and then call this function when it is required

def insertTestEquipment(inventoryItemId, slot):
    dbConnection = get_connection()

    dbConnection.execute("""
        INSERT INTO equipment (inventoryItemId, equipmentSlot)
        VALUES (?, ?)
    """, (inventoryItemId, slot))

    dbConnection.commit()
    dbConnection.close()

## this function also reduces syntax elsewhere by calling for the need to insert test equipment values and then 

def getInventoryItemId(inventoryId, itemId):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT inventoryItemId FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    dbConnection.close()

    return result[0] if result is not None else None

## gets the inventory item id by calling it from the table where the inventory id matches with the item id

def getItemQuantity(inventoryId, itemId):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT quantity FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    dbConnection.close()

    return result[0] if result is not None else None

## retrieves the quantity from inventory_item table where the inventory id and the item id matches but only needs to call it once - so it uses fetchone

def getItemStacks(inventoryId, itemId):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT quantity FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchall()

    dbConnection.close()

    return result
## unlike the function above, the difference being that it calls the entire stack by calling fetchall instead of fetchone

def getEquipmentRecords(firstItem, secondItem):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT * FROM equipment
        WHERE inventoryItemId IN (?, ?)
    """, (firstItem, secondItem)).fetchall()

    dbConnection.close()

    return result
## this function retrieves everything about an equipment when it matches with the inventoryItemId

def getEquippedSlot(inventoryItemId):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT equipmentSlot FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

    dbConnection.close()

    return result

## by only calling equipmentSlot in this function, it only calls for what item is currently equipped.