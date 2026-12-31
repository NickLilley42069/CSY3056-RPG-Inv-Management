import pytest

from src.database.connection import get_connection
from tests.helpers import testInventoryId, insertTestItem, getInventoryItemId, getItemDetails, insertTestEquipment, getEquippedSlot, getItemQuantity
from src.invManagement import addItem
from src.equipManagement import equipItem, unequipItem, itemCompatibility, checkSlotAvailability, getEquipmentSlots

## T11: Equip a sword
def test_equipItem(testInventoryId):
    inventoryId = testInventoryId
    swordId = getItemDetails("Sword", "id") ##uses getItemDetails to call the sword in this function with the id

    ##using insertTestItem to use a test inventory as well as the swordId with a quantity of 1
    inventoryItemId = insertTestItem(inventoryId, swordId, 1) 

    slot = "RHand" ##assign the equipment slot as the Right-hand

    ##check that the sword can be equipt into the right hand
    assert equipItem(inventoryItemId, slot) is True, "Sword could not be equipped into the right hand"


## T12: Unequip a torch
def test_unequipItem(testInventoryId):
    inventoryId = testInventoryId
    torchId = getItemDetails("Torch", "id")

    ##calls the torch under a new parameter of inventoryItemId so that it can work with equipItem
    inventoryItemId = insertTestItem(inventoryId, torchId, 1)

    ##checks that the torch is currently equipt in the Left-Hand
    assert equipItem(inventoryItemId, "LHand") is True, "Torch could not be equipped into the left hand"
    assert getEquippedSlot(inventoryItemId) == ("LHand",), "Torch was not equipped into a suitable slot"

    ##unequipts the torch
    unequipItem(inventoryItemId)

    ##checks that the torch is no longer equipped
    assert getEquippedSlot(inventoryItemId) is None, "Torch remains unequipped after unequipping"

    ##checks that the torch remains in the inventory
    assert getItemQuantity(inventoryId, torchId) == 1, "Torch discrepency detected - investigate availability or quantity changes"

## T13: Parameterised equipment slot compatibility
@pytest.mark.parametrize("itemSlot, targetSlot, expected", [
    ("RHand", "RHand", True), ##compatible hand
    ("RHand", "LHand", True), ##one-handed weapon (left hand)
    ("LHand", "RHand", True), ##one-handed weapon (right hand)
    ("LHand", "LHand", True), ##compatible hand
    ("BothHands", "BothHands", True), ##two-handed weapon
    ("BothHands", "RHand", False), ##would require both hands regardless of trying to be assigned to the right hand
    ("BothHands", "LHand", False), ##same here, needs both hands despite being assigned to the left
    (None, "RHand", False), ##non-equipable item
    (None, "LHand", False), ##non-equippable item
    (None, "BothHands", False), ##non-equippable item
    ("RHand", "Invalid", False) ##invalid item slot
])
def test_slotCompatibility(itemSlot, targetSlot, expected):
    assert itemCompatibility(itemSlot, targetSlot) == expected, f"Incorrect compatibility result for {itemSlot} with {targetSlot}"


@pytest.mark.parametrize("itemSlot, targetSlot, expected", [
    ([], "RHand", True), ##both hands empty
    ([], "LHand", True), ##both hands empty
    ([], "BothHands", True), ##both hands available
    (["RHand"], "LHand", True), ##left hand available
    (["LHand"], "RHand", True), ##right hand available
    (["RHand"], "RHand", False), ##right hand occupied
    (["LHand"], "LHand", False), ##left hand occupied
    (["RHand"], "BothHands", False), ##requires both hands to be free
    (["LHand"], "BothHands", False), ##requires both hands to be free
    (["BothHands"], "RHand", False), ##two handed item equipped
    (["BothHands"], "LHand", False),##two-handed item equipped
    (["BothHands"], "BothHands", False), ##both hands occupied
    (["RHand", "LHand"], "BothHands", False) ##both hands occupied seperately
])
def test_slotAvailability(itemSlot, targetSlot, expected):
    assert checkSlotAvailability(itemSlot, targetSlot) == expected, f"Incorrect availability result for {targetSlot} with occupied slots {itemSlot}"

## T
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

    assert itemSlot == "RHand", "Incorrect equipment slot retrieved for the sword"  ##checks that the item is able to go into a slot
    assert itemSlot in equippedSlots, "Right hand is not occupied" ## checks that there is nothing in the chosen slot

## T16: Add, equip and unequip an item
def test_addEquipUnequip(testInventoryId):
    inventoryId = testInventoryId
    shieldId = getItemDetails("Shield", "id")

    ## adds the shield to the inventory and checks it happend
    assert addItem(inventoryId, shieldId, 1) is True, "Shield could not be added to the inventory"

    ##passes the inventory item id into inventoryItemId to combine the inventory to the shield id for the checks
    inventoryItemId = getInventoryItemId(inventoryId, shieldId)

    ##checks that the inventory is not empty
    assert inventoryItemId is not None, "Shield does not exist in the inventory"

    ##checks that the item is equipable by using equipItem and testing the right hand
    assert equipItem(inventoryItemId, "RHand") is True, "Shield was not equipped into the right hand"

    ##needs to access the equipment table to search for the record that matches for the shield
    shieldResult = getEquippedSlot(inventoryItemId)

    assert shieldResult == ("RHand",), "Shield was not equipped in the right slot" ##checks it can be assigned to the right-hand like it should be

    ## Unequip the shield by calling the unequip item function by the inventoryItemId
    unequipItem(inventoryItemId)

    shieldUnequipResult = getEquippedSlot(inventoryItemId)

    ##checks that the shield has been unequipt
    assert shieldUnequipResult is None

    ##checks that the shield is still in the inventory just unequipt
    assert getInventoryItemId(inventoryId, shieldId) == inventoryItemId, "investigate shield exists in inventory"