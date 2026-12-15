import pytest

from src.invManagement import addItem, isStackable, removeItem
from tests.test_system import testInventoryId, getItemDetails, insertTestItem, add_itemsForTest
from src.InvCapacity import checkSlots, checkWeight, stackItems, calcTotalInvWeight, calcOccupiedSlots
from src.database.connection import get_connection

## T05: Calculate total inventory weight

## added a pytest fixture to temporarily add a shield and a helmet
## for testing

##use a parameterized test to use the same function but with different values
@pytest.mark.parametrize ("itemName, quantity, weightTotal", [
    ("Sword", 1, 5),
    ("Helmet", 2, 10),
    ("Shield", 2, 40)
])
def test_calculateWeight(itemName, quantity, weightTotal, add_itemsForTest, testInventoryId):
    inventoryId = testInventoryId ##fixture function built to replace hardcoding a value

    shieldId, helmetId, torchId = add_itemsForTest ##added the sheidl and helmet from the function used for adding test items
    swordId = getItemDetails("Sword", "id") ##retrieve the sword id from the database

    ##the function insertTestItems is used here to add the inventoryId and the individual id's from the sword, helmet, shield 
    ##along with the quantities of what is present to a fixture
    insertTestItem(inventoryId, swordId, 1)
    insertTestItem(inventoryId, shieldId, 2)
    insertTestItem(inventoryId, helmetId, 2)

    ##checks the inventory weight is 55 via the inventoryId
    assert calcTotalInvWeight(inventoryId) == 55


## T06: Calculate occupied inventory slots
def test_calculateSlots(testInventoryId):
    inventoryId = testInventoryId ##using the fixture function built for adding a test inventory id instead of a hardcoded one

    ##using a list of items to define what they are as well as the quantities for testing 
    items = [
        ("Sword", 1),
        ("Health Potion", 5)
    ]
    ##by using the for loop and the above list to retrieve the values and inserting them whilst passing it into the inventory
    for itemName, quantity in items:
        ##using a for loop to check the items name and the quantities match up by calling the getItemDetails function and 
        # returning the id along with inserting it via insertTestItem
        itemId = getItemDetails(itemName, "id")
        insertTestItem(inventoryId, itemId, quantity)

    ##checks that it caclculates the occupied slots in the inventory and it equals to 2
    assert calcOccupiedSlots(inventoryId) == 2

## T07: Slot capacity boundary testing
@pytest.mark.parametrize("usedSlots, maxSlots, expected", [
    (4, 5, True),
    (5, 5, False),
    (6, 5, False)
])
def test_slotBoundary(usedSlots, maxSlots, expected):
    assert checkSlots(usedSlots, maxSlots) == expected

## T08: Weight restriction boundary testing
@pytest.mark.parametrize("currentWeight, additionalWeight, maxWeight, expected", [
    (89, 10, 100, True),
    (90, 10, 100, True),
    (91, 10, 100, False),
    (95, 20, 100, False)
])
def test_weightBoundary(currentWeight, additionalWeight, maxWeight, expected):
    assert checkWeight(currentWeight, additionalWeight, maxWeight) == expected

## item stacking

def test_stackItems():
    assert stackItems(3, 2) == 5

## T09: Add an item that reaches maximum weight
def test_reachMaxWeight(testInventoryId):
    dbConnection = get_connection() #open db
    inventoryId = testInventoryId

    dbConnection.commit() #commit and close the db
    dbConnection.close()

    ##create a list with the items and their values
    items = [
        ("Health Potion", 90, 90),
        ("Sword", 2, 100)
    ]
    ##for loop to look for items with names, quantities, expected weights in item and fetch it
    ##assert the items from the list above here and allow it to return true as well as caclculate the weight
    ##of this inventory and make sure it totals to the expected weight 
    for itemName, quantity, expectedWeight in items:
        itemId = getItemDetails(itemName, "id")

        assert addItem(inventoryId, itemId, quantity) is True
        assert calcTotalInvWeight(inventoryId) == expectedWeight

## T14: Parameterised weight calculations
@pytest.mark.parametrize("itemName, quantity, expectedWeight", [
    ("Health Potion", 1, 1),
    ("Health Potion", 5, 5),
    ("Health Potion", 10, 10),
    ("Health Potion", 100, 100),
    ("Sword", 1, 5),
    ("Sword", 5, 25),
    ("Sword", 10, 50),
    ("Sword", 20, 100)
])
def test_weightQuantities(itemName, quantity, expectedWeight, testInventoryId):
    inventoryId = testInventoryId
    itemId = getItemDetails(itemName, "id") ##using the getItemDetails function that will return the items details but specifically the id attribute

    ##checks that the inventory matches the items and their quantities are corect before calculating the total weight of the inventory
    assert addItem(inventoryId, itemId, quantity) is True
    assert calcTotalInvWeight(inventoryId) == expectedWeight

## T15: Check stackability of different item types

##use parametrize to pass itemId and a boolean value of whether that item can be stacked or not
@pytest.mark.parametrize("itemId, expected", [
    (1, False),
    (2, True),
    (4, False),
    (5, True),
    (6, True)
])
def test_itemStackability(itemId, expected):
    ##simple test that asserts the isStackable function by passing the itemId and seeing if that item matches the boolean
    ##value of if it can be stacked or not; e.g. if its a non-stackable item, it should return False which would be passed from
    ##parametrized function as False so it matches the expected output.
    assert isStackable(itemId) == expected

## T17: Recalculate capacity after removing an item
def test_recalculateCapacity(testInventoryId):
    inventoryId = testInventoryId

    ##used to call a sword and potion under each parameter by using the getItemDetails function
    swordId = getItemDetails("Sword", "id")
    potionId = getItemDetails("Health Potion", "id")

    ##use the insertTestItem function to add the swordId to the inventory
    insertTestItem(inventoryId, swordId, 1)
    insertTestItem(inventoryId, potionId, 5)

    ##checks by calculating the total inventory weight is equal to 10 by using the id
    assert calcTotalInvWeight(inventoryId) == 10

    ##checks by calculating occupied slots within this inventory
    assert calcOccupiedSlots(inventoryId) == 2

    ##remove the sword
    removeItem(inventoryId, swordId, 1)

    ##recalculates the capacity and checks it should equal 5
    assert calcTotalInvWeight(inventoryId) == 5

    ##recalculates the occupied slots to make sure it matches after the removal
    assert calcOccupiedSlots(inventoryId) == 1