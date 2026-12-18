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

def insertTestItem(inventoryId, itemId, quantity):
    dbConnection = get_connection()

    inventoryItemId = dbConnection.execute("""
        INSERT INTO inventory_item (inventoryId, itemId, quantity)
        VALUES (?, ?, ?)
    """, (inventoryId, itemId, quantity)).lastrowid

    dbConnection.commit()
    dbConnection.close()

    return inventoryItemId

@pytest.fixture
def add_itemsForTest():
    dbConnection = get_connection() #open the database
    itemIds = [] #create an empty list for storing the temp items id for retrival

    ## I used a list to give the values for the item insert.
    items = [
        ("Shield", "Armour", 20, 100, 0, "RHand"),
        ("Helmet", "Armour", 5, 25, 0, None),
        ("Torch", "Equipment", 2, 10, 0, "LHand")
    ]

    ## used a for loop to implement an item within the items list
    for item in items:
        itemId = dbConnection.execute(
        """INSERT INTO item (
            itemName, itemType, itemWeight,
            itemValue, stackable, equipmentSlot
        )
        VALUES (?, ?, ?, ?, ?, ?)""", item).lastrowid #retrieve the last inserted id

        ## store the item id in the list for when removing items
        itemIds.append(itemId)

    ## commit and close the database
    dbConnection.commit()
    dbConnection.close()

    ## pass itemId using yield so that it can return values in a sequence
    ## before removing it - this is essentially a pause feature of a function.
    yield itemIds

    ##removing the items

    dbConnection = get_connection()

    ## use a for loop for getting an itemId within the list of itemIds to remove them
    for itemId in itemIds:
        dbConnection.execute(
            "DELETE FROM inventory_item WHERE itemId = ?", (itemId,)
        )

        dbConnection.execute(
            "DELETE FROM item WHERE itemId = ?", (itemId,)
        )
        ##need to delete the last insert in inventory_item as it is connected to item via a foreign key
        ## so to preserve data integrity, it follows in that order

    dbConnection.commit()
    dbConnection.close()

def insertTestEquipment(inventoryItemId, slot):
    dbConnection = get_connection()

    dbConnection.execute("""
        INSERT INTO equipment (inventoryItemId, equipmentSlot)
        VALUES (?, ?)
    """, (inventoryItemId, slot))

    dbConnection.commit()
    dbConnection.close()

def getInventoryItemId(inventoryId, itemId):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT inventoryItemId FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    dbConnection.close()

    return result[0] if result is not None else None

def getItemQuantity(inventoryId, itemId):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT quantity FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    dbConnection.close()

    return result[0] if result is not None else None


def getItemStacks(inventoryId, itemId):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT quantity FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchall()

    dbConnection.close()

    return result

def getEquipmentRecords(firstItem, secondItem):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT * FROM equipment
        WHERE inventoryItemId IN (?, ?)
    """, (firstItem, secondItem)).fetchall()

    dbConnection.close()

    return result

def getEquippedSlot(inventoryItemId):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT equipmentSlot FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

    dbConnection.close()

    return result