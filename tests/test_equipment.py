import pytest

from src.database.connection import get_connection
from test_system import testInventoryId, getItemDetails, add_torchForTest, insertTestItem, insertTestEquipment, add_itemsForTest, getInventoryItemId
from src.invManagement import addItem
from src.InvCapacity import overcumbering, inventorySlots
from src.equipManagement import equipItem, unequipItem, itemCompatibility, checkSlotAvailability, getEquipmentSlots

## T11: Equip a sword
def test_equipItem(testInventoryId):
    inventoryId = testInventoryId
    swordId = getItemDetails("Sword", "id") ##uses getItemDetails to call the sword in this function with the id

    ##using insertTestItem to use a test inventory as well as the swordId with a quantity of 1
    inventoryItemId = insertTestItem(inventoryId, swordId, 1) 

    slot = "RHand" ##assign the equipment slot as the Right-hand

    ##check that the sword can be equipt into the right hand
    assert equipItem(inventoryItemId, slot) is True


## T12: Unequip a torch
def test_unequipItem(testInventoryId):
    inventoryId = testInventoryId
    shieldId, helmetId, torchId = getItemDetails("Torch", "id") ##uses torchId to get the torch item within the itemDetails function

    ##calls the torch under a new parameter of inventoryItemId so that it can work with equipItem
    inventoryItemId = insertTestItem(inventoryId, torchId, 1)

    ##checks that the torch is currently equipt in the Left-Hand
    assert equipItem(inventoryItemId, "LHand") is True

    ##unequipts the torch
    unequipItem(inventoryItemId)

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

def test_getEquipmentSlots(testInventoryId):
    ##set some id's from their respective functions
    inventoryId = testInventoryId
    swordId = getItemDetails("Sword", "id")

    ##use inventoryItemId as a parameter to call the insertTestItem which uses the sword
    inventoryItemId = insertTestItem(inventoryId, swordId, 1)

    ##A new insert test used to insert items into the equipment table
    insertTestEquipment(inventoryItemId, "RHand")

    ##pass through the inventoryItemId with itemSlot and equippedSlots - this shows items designed for a slot 
    # as well as items that are currently occupied in a slot within this inventory
    itemSlot, equippedSlots = getEquipmentSlots(inventoryItemId) 

    assert itemSlot == "RHand"  ##checks that the item is able to go into a slot
    assert "RHand" in equippedSlots ## checks that there is nothing in the chosen slot

## T16: Add, equip and unequip an item
def test_addEquipUnequip(testInventoryId, add_itemsForTest):
    inventoryId = testInventoryId
    shieldId, helmetId, torchId = add_itemsForTest

    ## adds the shield to the inventory and checks it happend
    assert addItem(inventoryId, shieldId, 1) is True

    ##passes the inventory item id into inventoryItemId to combine the inventory to the shield id for the checks
    inventoryItemId = getInventoryItemId(inventoryId, shieldId)

    ##checks that the inventory is not empty
    assert inventoryItemId is not None

    ##checks tha the item is equipable by using equipItem and testing the right hand
    assert equipItem(inventoryItemId, "RHand") is True

    ##needs to access the equipment table to search for the record that matches for the shield
    dbConnection = get_connection()

    shieldResult = dbConnection.execute("""
        SELECT equipmentSlot FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone() #retrieves only that record within this table

    dbConnection.close()

    assert shieldResult == ("RHand",) ##checks it can be assigned to the right-hand like it should be

    ## Unequip the shield by calling the unequip item function by the inventoryItemId
    unequipItem(inventoryItemId)

    ##opens another db connection in order to do unequipt
    dbConnection = get_connection()

    ##query that checks there is nothing in that slot
    shieldUnequipResult = dbConnection.execute("""
        SELECT * FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

    dbConnection.close()

    ##checks that the shield has been unequipt
    assert shieldUnequipResult is None

    ##checks that the shield is still in the inventory just unequipt
    assert getInventoryItemId(inventoryId, shieldId) == inventoryItemId