import pytest

from src.invManagement import addItem, removeItem
from src.InvCapacity import isStackable, existingStack, calcTotalInvWeight, calcOccupiedSlots
from src.equipManagement import equipItem, unequipItem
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
    inventoryId = 7
    itemId = 1

    dbConnection = get_connection()

    dbConnection.execute("""
        DELETE FROM equipment
        WHERE inventoryItemId IN (
            SELECT inventoryItemId FROM inventory_item
            WHERE inventoryId = ?)
    """, (inventoryId,))

    dbConnection.execute("""
        DELETE FROM inventory_item WHERE inventoryId = ?
    """, (inventoryId,))

    dbConnection.commit()

    assert addItem(inventoryId, itemId, 1) is True
    assert addItem(inventoryId, itemId, 1) is True

    items = dbConnection.execute("""
        SELECT inventoryItemId FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchall()

    firstItem = items[0][0]
    secondItem = items[1][0]

    assert equipItem(firstItem, "RHand") is True
    assert equipItem(secondItem, "RHand") is False

    unequipItem(firstItem)

    assert equipItem(secondItem, "RHand") is True

    result = dbConnection.execute("""
        SELECT equipmentSlot FROM equipment
        WHERE inventoryItemId = ?
    """, (secondItem,)).fetchone()

    assert result == ("RHand",)

    unequipItem(secondItem)

    result = dbConnection.execute("""
        SELECT * FROM equipment
        WHERE inventoryItemId IN (?, ?)
    """, (firstItem, secondItem)).fetchall()

    dbConnection.close()
    

## T20: Complete inventory system workflow
def test_systemTrade():
    ##set up the db connection
    dbConnection = get_connection()

    ##creates a new player entry in the db and gives them 100 gold to start with
    playerId = dbConnection.execute("INSERT INTO player (username, gold) VALUES ('SystemTest', 100)").lastrowid
    inventoryId = dbConnection.execute("INSERT INTO inventory (playerId, maxSlots, maxWeight) VALUES (?, 20, 100)", (playerId,)).lastrowid

    dbConnection.commit()

    ##uses the addItem function to add a sword as well as uses calcTotalInvWeight and calcOccupiedSlots to assign the weight of the sword as well as where the sword is in the players usable slots
    assert addItem(inventoryId, 1, 1) is True
    assert addItem(inventoryId, 5, 10) is True
    assert calcTotalInvWeight(inventoryId) == 15
    assert calcOccupiedSlots(inventoryId) == 2

    ##removeItem is used here as if the player has now sold 5 potions and reflects the weight decrease
    removeItem(inventoryId, 5, 5)
    assert calcTotalInvWeight(inventoryId) == 10

    ##this assertion of addItem is a simulation example of the player buying 10 potions and checking it was successful as well as the query below checking it reflects the current quantity in the players inventory
    assert addItem(inventoryId, 5, 10) is True

    result = dbConnection.execute("""
        SELECT quantity FROM inventory_item
        WHERE inventoryId = ? AND itemId = 5
    """, (inventoryId,)).fetchone() ##used to retrieve one record in the database
    assert result == (15,) ##checks that the potions have been added to the existing stack

    ##checks that the weight has been updated correctly
    assert calcTotalInvWeight(inventoryId) == 20
    assert calcOccupiedSlots(inventoryId) == 2

    ##this addItem assertion is when the player attemps to buy 81 potions and calculates the weight to what they currently have and prevents it using False instead of True
    assert addItem(inventoryId, 5, 81) is False
    assert calcTotalInvWeight(inventoryId) == 20

    ##checks that the player CAN NOT equipt a potion in their slots
    potionId = dbConnection.execute("SELECT inventoryItemId FROM inventory_item WHERE inventoryId = ? AND itemId = 5", (inventoryId,)).fetchone()[0]

    ##blocks the potion from being equipted in the right hand
    assert equipItem(potionId, "RHand") is False

    ##checks that the sword can be equip in the Right hand and validates it with the assertion is True
    swordId = dbConnection.execute("SELECT inventoryItemId FROM inventory_item WHERE inventoryId = ? AND itemId = 1", (inventoryId,)).fetchone()[0]
    assert equipItem(swordId, "RHand") is True

    result = dbConnection.execute("""
        SELECT equipmentSlot FROM equipment WHERE inventoryItemId = ?
    """, (swordId,)).fetchone()

    dbConnection.close() ##closes the db
    assert result == ("RHand",) ##final verification of the sword being equip in the correct slot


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
