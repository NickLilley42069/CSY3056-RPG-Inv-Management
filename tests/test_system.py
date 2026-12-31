import pytest

from src.invManagement import addItem, removeItem
from src.InvCapacity import calcTotalInvWeight, calcOccupiedSlots
from src.equipManagement import equipItem, unequipItem
from src.database.connection import get_connection
from tests.helpers import testInventoryId, getItemQuantity, insertTestItem, getInventoryItemId, getEquipmentRecords, getItemDetails

## T18: Inventory management regression testing
def test_invRegression(testInventoryId):
    inventoryId = testInventoryId
    potionId = getItemDetails("Potion", "id") ##using potions for this regression test as it will allow stacking from a logical point better than sword would

    ##adds an item to this inventory and checks the items quantity is equal to 2
    addItem(inventoryId, potionId, 2)
    assert getItemQuantity(inventoryId, potionId) == 2, "Inventory should initially contain two potions"
    assert calcOccupiedSlots(inventoryId) == 1, "Potions should occupy one inventory slot"

    ##adds another 3 quantities to that item to equal 5
    addItem(inventoryId, potionId, 3)
    assert getItemQuantity(inventoryId, potionId) == 5, "Potion stack should contain five potions"
    assert calcOccupiedSlots(inventoryId) == 1, "Stacking potions should not occupy an additional slot"

    ##removes 2 potions from the inventory and makes sure it still equals to 3
    removeItem(inventoryId, potionId, 2)
    assert getItemQuantity(inventoryId, potionId) == 3, "Three potions should remain after removal"
    assert calcOccupiedSlots(inventoryId) == 1, "Partially removing a stack should not free an inventory slot"

    ##checks that when the item is removed a final time that it equals to none
    removeItem(inventoryId, potionId, 3)
    assert getInventoryItemId(inventoryId, potionId) is None, "Potion stack remains after complete removal"
    assert calcOccupiedSlots(inventoryId) == 0, "Inventory slot was not freed after removing the stack"

## T19: Equipment management regression testing
def test_equipRegression(testInventoryId):
    inventoryId = testInventoryId
    itemId = getItemDetails("Sword", "id")

    ##creates two items and inserts them as test items
    ironSword = insertTestItem(inventoryId, itemId, 1)
    steelSword = insertTestItem(inventoryId, itemId, 1)

    ##checks that the firstItem is currently equipt in the Right hand
    ##and that the second item is not so that it can be verified further down
    assert equipItem(ironSword, "RHand") is True, "First sword could not be equipped"
    assert equipItem(steelSword, "RHand") is False, "Second sword was equipped into an occupied slot"

    ##swaps the order to unequip the first item and equip the second in the right hand slot
    unequipItem(ironSword)
    assert equipItem(steelSword, "RHand") is True, "Second sword could not be equipped after freeing the slot"
    ##unequips the second item
    unequipItem(steelSword)

    ##used the function in helpers to get the equipment records and pass in the records of what the first item and second item is as the result
    currentlyEquip = getEquipmentRecords(ironSword, steelSword)

    assert currentlyEquip == [], "Items were not unequipped correctly"
    

## T20: Complete inventory system workflow
def test_systemTrade(testInventoryId):
    inventoryId = testInventoryId
    swordId = getItemDetails("Sword", "id")
    potionId = getItemDetails("Potion", "id")

    ##adding items to the database - 1 sword and 10 potions
    addItem(inventoryId, swordId, 1)
    addItem(inventoryId, potionId, 10)

    ##checking the total inventory weight in this inventory and making sure it only equals to 15
    assert calcTotalInvWeight(inventoryId) == 15, "Initial inventory weight should equal 15"
    ##checking that there are only two occupied slots currently
    assert calcOccupiedSlots(inventoryId) == 2, "Initial inventory should occupy two slots"

    ##this is where the player would 5 of the items in the database and it recalculates the total inventory weight to be 10
    ##showing that its removed 5 of the potions
    removeItem(inventoryId, potionId, 5)
    assert calcTotalInvWeight(inventoryId) == 10, "Inventory weight should equal 10 after removing five potions"

    ##add 10 more potions so there is currently 15
    addItem(inventoryId, potionId, 10)

    ##checks that there is now 15 potions as well as making sure the weight has added up as well and that there are still only
    ##two occupied slots
    assert getItemQuantity(inventoryId, potionId) == 15, "Inventory should contain 15 potions"
    assert calcTotalInvWeight(inventoryId) == 20, "Updated inventory weight should equal 20"
    assert calcOccupiedSlots(inventoryId) == 2, "Stacking additional potions should not increase occupied slots"

    ##player is attempting to add 81 more potions to their inventory which will return false, this would be because they do not 
    ##have enough space to do that and will return the message that the weight has been exceeded
    assert addItem(inventoryId, potionId, 81) is False, "Weight exceeded"
    assert calcTotalInvWeight(inventoryId) == 20, "Inventory weight changed after rejecting an item addition"

    ##the player is attempting to put a potion in their equipment slots but this is not allowed so it return false
    potion = getInventoryItemId(inventoryId, potionId)
    assert equipItem(potion, "RHand") is False, "Non-equippable potion was incorrectly equipped"

    ##when the player tries to equips their sword, this is allowed so it returns True
    sword = getInventoryItemId(inventoryId, swordId)
    assert equipItem(sword, "RHand") is True, "Sword could not be equipped into the right hand"