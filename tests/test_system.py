import pytest

from src.invManagement import addItem, removeItem
from src.InvCapacity import calcTotalInvWeight, calcOccupiedSlots
from src.equipManagement import equipItem, unequipItem
from src.database.connection import get_connection

## T18: Inventory management regression testing
def test_invRegression(testInventoryId):
    inventoryId = testInventoryId
    itemId = 2 ##using a basic itemId

    ##adds an item to this inventory and checks the items quantity is equal to 2
    addItem(inventoryId, itemId, 2)
    assert getItemQuantity(inventoryId, itemId) == 2

    ##adds another 3 quantities to that item to equal 5
    addItem(inventoryId, itemId, 3)
    assert getItemQuantity(inventoryId, itemId) == 5

    ##removes 2 potions from the inventory and makes sure it still equals to 3
    removeItem(inventoryId, itemId, 2)
    assert getItemQuantity(inventoryId, itemId) == 3

    ##checks that when the item is removed a final time that it equals to none
    removeItem(inventoryId, itemId, 3)
    assert getInventoryItemId(inventoryId, itemId) is None

## T19: Equipment management regression testing
def test_equipRegression(testInventoryId):
    inventoryId = testInventoryId
    itemId = 1

    ##creates two items and inserts them as test items
    firstItem = insertTestItem(inventoryId, itemId, 1)
    secondItem = insertTestItem(inventoryId, itemId, 1)

    ##checks that the firstItem is currently equipt in the Right hand
    ##and that the second item is not so that it can be verified further down
    assert equipItem(firstItem, "RHand") is True
    assert equipItem(secondItem, "RHand") is False

    ##swaps the order to unequip the first item and equip the second in the right hand slot
    unequipItem(firstItem)
    assert equipItem(secondItem, "RHand") is True

    ##unequips the second item
    unequipItem(secondItem)

    ##using a select query to make sure that there is no records of the items in the equipment table
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT * FROM equipment
        WHERE inventoryItemId IN (?, ?)
    """, (firstItem, secondItem)).fetchall()

    dbConnection.close()

    assert result == [], "Items were not unequipped correctly"
    

## T20: Complete inventory system workflow
def test_systemTrade(testInventoryId):
    inventoryId = testInventoryId
    swordId = 1
    potionId = 5

    ##adding items to the database - 1 sword and 10 potions
    addItem(inventoryId, swordId, 1)
    addItem(inventoryId, potionId, 10)

    ##checking the total inventory weight in this inventory and making sure it only equals to 15
    assert calcTotalInvWeight(inventoryId) == 15
    ##checking that there are only two occupied slots currently
    assert calcOccupiedSlots(inventoryId) == 2

    ##this is where the player would 5 of the items in the database and it recalculates the total inventory weight to be 10
    ##showing that its removed 5 of the potions
    removeItem(inventoryId, potionId, 5)
    assert calcTotalInvWeight(inventoryId) == 10

    ##add 10 more potions so there is currently 15
    addItem(inventoryId, potionId, 10)

    ##checks that there is now 15 potions as well as making sure the weight has added up as well and that there are still only
    ##two occupied slots
    assert getItemQuantity(inventoryId, potionId) == 15
    assert calcTotalInvWeight(inventoryId) == 20
    assert calcOccupiedSlots(inventoryId) == 2

    ##player is attempting to add 81 more potions to their inventory which will return false, this would be because they do not 
    ##have enough space to do that and will return the message that the weight has been exceeded
    assert addItem(inventoryId, potionId, 81) is False, "Weight exceeded"
    assert calcTotalInvWeight(inventoryId) == 20

    ##the player is attempting to put a potion in their equipment slots but this is not allowed so it return false
    potion = getInventoryItemId(inventoryId, potionId)
    assert equipItem(potion, "RHand") is False

    ##when the player tries to equips their sword, this is allowed so it returns True
    sword = getInventoryItemId(inventoryId, swordId)
    assert equipItem(sword, "RHand") is True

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