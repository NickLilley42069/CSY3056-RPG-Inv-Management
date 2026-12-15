import pytest

from src.invManagement import addItem, removeItem, updateItem
from tests.helpers import testInventoryId, getItemQuantity, insertTestItem, getInventoryItemId, getItemDetails, getItemStacks
from src.database.connection import get_connection

## T01: Add an item
def test_addItem(testInventoryId):
    ##use the inventory Id fixture that generates a new inventory for tests
    inventoryId = testInventoryId
    swordId = 1 #the sword in the db is assigned to itemId 1 

    ## add a sword to the players inventory
    ##inventoryId is used to make a new inventory, swordId just references the sword in the db
    # and the 1 is for the quantity as the addItem function needs to know the quantity
    swordAddCheck = addItem(inventoryId, swordId, 1)

    ## check that the sword has been added and if not, produces the message below
    assert swordAddCheck is True, "Item was not added to the inventory correctly"
    ##this assertion is to check that the sword is in the db and its linked to swordId 1
    assert getItemQuantity(inventoryId, swordId) == 1

## T02: Remove an Item
def test_removeItem(testInventoryId):
    ##use the inventory Id function that generates a new inventory for tests
    inventoryId = testInventoryId
    potionId = 2 #the itemId for the potion is 2 in the db

    ##adding the insertTestItem function allows for a fresh insert so that it can be removed by the parameter below
    insertTestItem(inventoryId, potionId, 5)

    ##using removeItem function with association to the inventory using inventoryId and the potionId and let it only
    ##removing 1 potion from the db
    potionRemovalCheck = removeItem(inventoryId, potionId, 1)

    ##to check that the potion has been removed, its tested against a boolean of True and if not, produces the message below
    assert potionRemovalCheck is True, "Item was not removed correctly"

    ##extra verification to make sure that only ONE potion has been removed and it still exists
    assert getItemQuantity(inventoryId, potionId) == 4

## TO3: Update an Item
def test_updateItem(testInventoryId):
    ##use the inventory Id function that generates a new inventory for tests
    inventoryId = testInventoryId

    oldSwordId = getItemDetails("Iron Sword", "id")
    ##this would work for a scenario where the iron sword has been enchanted
    upgradedSwordId = getItemDetails("(ENCHANTED) Iron Sword", "id")

    ##insert test items using the current inventory for this test, the old item id and the quantity
    insertTestItem(inventoryId, oldSwordId, 1)
    ##using the update item function to access the inventory, call the basic iron sword in by the oldSwordId parameter and then
    ##pass it through as upgradedSwordId to replace it as an item
    updateItem(inventoryId, oldSwordId, upgradedSwordId)

    ## Check that the enchanted sword exists
    enchantSword = getInventoryItemId(inventoryId, upgradedSwordId)

    ##checks that the sword has been updated
    assert enchantSword is not None, "Sword has not been enchanted/upgraded"
    ##double checks that the sword has been updated and replaced in terms of being a parameter
    assert getInventoryItemId(inventoryId, oldSwordId) is None

## T04: Stack multiple quantities of an Item
def test_stackQuantity(testInventoryId):
    inventoryId = testInventoryId
    potionId = 2 ##using the potion from the addItem which is linked to item Id 2

    insertTestItem(inventoryId, potionId, 3)

    ##adding two more potions into the database so the inventory shows 5
    potionStackCheck = addItem(inventoryId, potionId, 2)

    ##checking that there the addItem was successful
    assert potionStackCheck is True

    stackableItemResult = getItemStacks(inventoryId, potionId)

    ##check that the item can be stackable and for this instance, as there was already 3 quantities of the potion in the inventory
    ##usign the additem has added an extra 2 so this assertion is used to determine that they have stacked correctly
    assert stackableItemResult == [(5,)], "Items were not stacked correctly"

## T10: Remove a stack of health potions
def test_removeStack(testInventoryId):
    ##use the inventory Id function that generates a new inventory for tests
    inventoryId = testInventoryId
    healthPotionId = 5 ##using health potion as it has other quantities in the db and i dont want to keep removing from the basic potion

    ##add the health potion into the inventory with a quantity of 5
    insertTestItem(inventoryId, healthPotionId, 5)

    ##checking that the stack of health potions no longer exists
    stackRemovalCheck = removeItem(inventoryId, healthPotionId, 5)

    ##checks that the stack was removed and makes sure that there is no healthpotion that exists in the inventory
    assert stackRemovalCheck is True, "Stack removal was unsuccessful"
    assert getInventoryItemId(inventoryId, healthPotionId) is None
