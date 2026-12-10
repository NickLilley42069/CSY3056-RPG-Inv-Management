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