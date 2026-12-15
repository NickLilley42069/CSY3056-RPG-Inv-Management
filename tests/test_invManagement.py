import pytest

from src.invManagement import addItem, removeItem, updateItem
from tests.test_system import testInventoryId, insertTestItem, getItemDetails, getInventoryItemId
from src.database.connection import get_connection

## T01: Add an item
def test_addItem(testInventoryId):
    ##use the inventory Id function that generates a new inventory for tests
    inventoryId = testInventoryId
    swordId = 1 #the sword in the db is assigned to itemId 1 

    ## add a sword to the players inventory
    ##inventoryId is used to make a new inventory, swordId just references the sword in the db
    # and the 1 is for the quantity as the addItem function needs to know the quantity
    swordAddCheck = addItem(inventoryId, swordId, 1)

    ## check that the sword has been added and if not, produces the message below
    assert swordAddCheck is True, "Item was not added to the inventory correctly"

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
    addItem(inventoryId, potionId, 2)

    ##no additional function was made for this as its only used once so a db connection was established
    ##then passed to stackableItemResult as a parameter to select the quantities and pass in the inventoryId
    ##along with the item id to check the quantities of that item are in the inventory
    dbConnection = get_connection()

    stackableItemResult = dbConnection.execute(
        "SELECT quantity FROM inventory_item WHERE inventoryId = ? AND itemId = ?", (inventoryId, potionId)
    ).fetchall() ##using fetchall is required to be able to see all instances of the insert

    dbConnection.close() ##close the db

    ##check that the item can be stackable and for this instance, as there was already 3 quantities of the potion in the inventory
    ##usign the additem has added an extra 2 so this assertion is used to determine that they have stacked correctly
    assert stackableItemResult == [(5,)], "Items were not stacked correctly"

## T10: Remove a stack of health potions
def test_removeStack(testInventoryId):
    ##use the inventory Id function that generates a new inventory for tests
    inventoryId = testInventoryId
    healthPotionId = 5 ##using health potion as it has other quantities in the db and i dont want to keep removing from the basic potion

    ##add the health potion into the db with a quantity of 5
    insertTestItem(inventoryId, healthPotionId, 5)
    ##remove two health potion from the db
    removeItem(inventoryId, healthPotionId, 2)

    ##checking that the stack of health potions still exists
    assert getInventoryItemId(inventoryId, healthPotionId) is not None ##this is a midway test that ensures there is still items within the stack

    removeItem(inventoryId, healthPotionId, 3)

    ##parameter is used here to check that after the last removal, there is no longer a stack in the database
    stackRemoved = getInventoryItemId(inventoryId, healthPotionId)

    assert stackRemoved is None, "Empty item stack was not removed"