import pytest

from time import perf_counter
from src.invManagement import addItem, isStackable, removeItem
from tests.helpers import testInventoryId, insertTestItem, getItemDetails
from src.InvCapacity import checkSlots, checkWeight, stackItems, calcTotalInvWeight, calcOccupiedSlots
from src.database.connection import get_connection

## T05: Calculate total inventory weight
##use a parameterized test to use the same function but with different values
@pytest.mark.parametrize ("itemName, quantity, weightTotal", [
    ("Sword", 1, 5),
    ("Helmet", 2, 10),
    ("Shield", 2, 40)
])
def test_calculateWeight(itemName, quantity, weightTotal, testInventoryId):
    inventoryId = testInventoryId ##fixture function built to replace hardcoding a value

    itemId = getItemDetails(itemName, "id")

    ##the function insertTestItems is used here to add the inventoryId and the individual id's from the sword, helmet, shield 
    ##along with the quantities of what is present to a fixture
    insertTestItem(inventoryId, itemId, quantity)

    ##checks the inventory weight is 55 via the inventoryId
    assert calcTotalInvWeight(inventoryId) == weightTotal, f"Incorrect total weight for {quantity} of {itemName}"


## T06: Calculate occupied inventory slots
def test_calculateSlots(testInventoryId):
    inventoryId = testInventoryId ##using the fixture function built for adding a test inventory id instead of a hardcoded one
    swordId = getItemDetails("Sword", "id")
    hPotionId = getItemDetails("Health Potion", "id")

    ##makes sure that the inventory is initially empty
    assert calcOccupiedSlots(inventoryId) == 0, "inventory should be empty"

    ##adds the sword into the inventory
    insertTestItem(inventoryId, swordId, 1)

    ##checks that only one slot is used
    assert calcOccupiedSlots(inventoryId) == 1, "Occupied slot should have updated to sword"

    ##checks that the potion is in the inventory
    insertTestItem(inventoryId, hPotionId, 5)

    ##checks that there is 2 slots used in the inventory
    assert calcOccupiedSlots(inventoryId) == 2, "Occupied slots should have updated to sword and potion"

    ##calculates the remaining inventory slots
    maxSlots = 20
    remainingSlots = maxSlots - calcOccupiedSlots(inventoryId)

    ##checks that 18 slots remain available
    assert remainingSlots == 18, "Inventory should have 18 remainign slots"


## T07: Slot capacity boundary testing
@pytest.mark.parametrize("usedSlots, maxSlots, expected", [
    (0, 20, True),
    (15, 20, True),
    (19, 20, True),
    (20, 20, False),
    (21, 20, False)
])
def test_slotBoundary(usedSlots, maxSlots, expected):
    assert checkSlots(usedSlots, maxSlots) == expected, f"Incorrect slot validation for {usedSlots} out of {maxSlots} slots"

## T08: Weight restriction boundary testing
@pytest.mark.parametrize("currentWeight, additionalWeight, maxWeight, expected", [
    (89, 10, 100, True),
    (90, 10, 100, True),
    (91, 10, 100, False),
    (95, 20, 100, False)
])
def test_weightBoundary(currentWeight, additionalWeight, maxWeight, expected):
    assert checkWeight(currentWeight, additionalWeight, maxWeight) == expected, f"Incorrect weight validation for {currentWeight + additionalWeight} against maximum weight of {maxWeight}"

## item stacking

def test_stackItems():
    assert stackItems(3, 2) == 5, "Stack quantity should be 5"

## T09: Add an item that reaches maximum weight
def test_reachMaxWeight(testInventoryId):
    inventoryId = testInventoryId
    swordId = getItemDetails("Sword", "id")
    hPotionId = getItemDetails("Health Potion", "id")

    ##insert the sword to get a current weight in this inventory
    insertTestItem(inventoryId, hPotionId, 50)

    assert calcTotalInvWeight(inventoryId) == 50, "Initial inventory weight should equal 50"

    ##adds three swords and verifies the updated weight
    addItem(inventoryId, swordId, 3) is True
    assert calcTotalInvWeight(inventoryId) == 65, "Inventory weight should equal 65 after adding the swords"

    ##
    addItem(inventoryId, hPotionId, 35) is True
    assert calcTotalInvWeight(inventoryId) == 100, "Inventory weight should equal the maximum weight of 100"

    ##checks to make sure that nothing else can be added to the inventory
    assert addItem(inventoryId, swordId, 2) is False, "Items were incorrectly added beyond the maximum weight"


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
    itemId = getItemDetails(itemName, "id")##using the getItemDetails function that will return the items details but specifically the id attribute

    ##checks that the inventory matches the items and their quantities are corect before calculating the total weight of the inventory
    assert addItem(inventoryId, itemId, quantity) is True, f"Could not add {quantity} of {itemName} to the inventory" 
    assert calcTotalInvWeight(inventoryId) == expectedWeight, f"Incorrect stackability result for {itemName}"

## T15: Check stackability of different item types

##use parametrize to pass itemId and a boolean value of whether that item can be stacked or not
@pytest.mark.parametrize("itemName, expected", [
    ("Sword", False),
    ("Gold", True), 
    ("Greatsword", False),
    ("Health Potion", True),
    ("Potion", True)
])
def test_itemStackability(itemName, expected):
    ##simple test that asserts the isStackable function by passing the itemId and seeing if that item matches the boolean
    ##value of if it can be stacked or not; e.g. if its a non-stackable item, it should return False which would be passed from
    ##parametrized function as False so it matches the expected output.
    itemId = getItemDetails(itemName, "id")
    assert isStackable(itemId) == expected, f"Incorrect stackability result for {itemName}"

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
    assert calcTotalInvWeight(inventoryId) == 10, "Initial inventory weight should equal 10"

    ##checks by calculating occupied slots within this inventory
    assert calcOccupiedSlots(inventoryId) == 2, "Inventory should initially have two occupied slots"

    ##remove the sword
    removeItem(inventoryId, swordId, 1)

    ##recalculates the capacity and checks it should equal 5
    assert calcTotalInvWeight(inventoryId) == 5, "Inventory weight should equal 5 after removing the sword"

    ##recalculates the occupied slots to make sure it matches after the removal
    assert calcOccupiedSlots(inventoryId) == 1, "Inventory should have one occupied slot after removing the sword"

## T23: Weight calculation performance
@pytest.mark.optional
def test_weightCalculationPerformance(testInventoryId):
    inventoryId = testInventoryId
    ##using a list 
    itemNames = [
        "Torch", 
        "Sword",
        "Health Potion",
        "Shield",
        ]

    ##adding items into the inventory ahead of time
    for itemName in itemNames:
        itemId = getItemDetails(itemName, "id")
        assert addItem(inventoryId, itemId, 1), f"Could not add {itemName} during performance test setup"

    ##start the timer
    startTime = perf_counter()

    ##using the inventory now with all the items added via itemId
    totalWeight = calcTotalInvWeight(inventoryId)

    ##end the timer
    endTime = perf_counter()

    ##calculate the total time
    executionTime = endTime - startTime

    ##check that the weight is greater than 0
    assert totalWeight > 0, "Populated inventory should have a weight greater than zero"
    ##check that the time is less than 0.1 seconds
    assert executionTime <= 0.1, f"Weight calculation exceeded 0.1 seconds: {executionTime} seconds"

## T24: Large Inventory Performance
@pytest.mark.optional
def test_largeInventoryPerformance(testInventoryId):
    inventoryId = testInventoryId

    dbConnection = get_connection()
    dbConnection.execute("""
        UPDATE inventory
        SET maxSlots = ?, maxWeight = ?
        WHERE inventoryId = ?
    """, (100, 1000, inventoryId))
    ##increase the maximum slots to 100 and the maximum weight to 1000 for this inventory

    ##commit and close the db
    dbConnection.commit()
    dbConnection.close()

    ##get a non-stackable item like sword
    itemId = getItemDetails("Sword", "id")

    ##using a range to add 100 non-stackable items into the inventory
    for i in range(100):
        assert addItem(inventoryId, itemId, 1), f"Failed to add sword number {i + 1} to the inventory"

    startTime = perf_counter()

    ##calculating the total weight of the inventory
    totalWeight = calcTotalInvWeight(inventoryId)

    endTime = perf_counter()

    executionTime = endTime - startTime

    ##checking the weight of the sword to calculate the total weight before asserting it with a pytest approximate of what that weight would be multiplied by 100
    itemWeight = getItemDetails("Sword", "weight")
    assert totalWeight == pytest.approx(itemWeight * 100), "Incorrect total weight calculated for 100 swords"

    ##checking the time is less than 0.1 seconds
    assert executionTime <= 0.1, f"Weight calculation exceeded 0.1 seconds: {executionTime} seconds"