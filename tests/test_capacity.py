import pytest

from src.invManagement import addItem, isStackable, removeItem
from src.InvCapacity import checkSlots, checkWeight, stackItems, calcTotalInvWeight, calcOccupiedSlots
from src.database.connection import get_connection

## T05: Calculate total inventory weight

## added a pytest fixture to temporarily add a shield and a helmet
## for testing
@pytest.fixture
def add_itemsForTest():
    dbConnection = get_connection() #open the database
    itemIds = [] #create an empty list for storing the temp items id for retrival

    ## I used a list to give the values for the item insert.
    items = [
        ("Shield", "Armour", 20, 100, 0, None),
        ("Helmet", "Armour", 5, 25, 0, None)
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
    yield itemId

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

##use a parameterized test to use the same function but with different values
@pytest.mark.parametrize ("itemName, quantity, weightTotal", [
    ("Sword", 1, 5),
    ("Helmet", 2, 10),
    ("Shield", 2, 40)
])
def test_calculateWeight(itemName, quantity, weightTotal, add_itemsForTest):
    inventoryId = 6 #6 is used as the test inventory for this
    dbConnection = get_connection()

    ## delete the values that reflect to inventoryId from the inventory_item table to stay inline with best practice and data ingrity rules
    dbConnection.execute(
    "DELETE FROM inventory_item WHERE inventoryId = ?",
    (inventoryId,))

    ##use itemId as a parameter to select itemId from the items table when matched with the name in the parametrized function 
    # to fetch the last insert
    itemId = dbConnection.execute("SELECT itemId FROM item WHERE itemName = ?", (itemName,)).fetchone()[0] #fetch the last insert
    ##insert into inventory_item using the values of inventoryId to access that inventory, itemId for getting the individual items
    # quantity is used to get the quantity listed in the parameterized for the assertion
    dbConnection.execute("INSERT INTO inventory_item (inventoryId, itemId, quantity) VALUES (?, ?, ?)", (inventoryId, itemId, quantity))

    dbConnection.commit() #db is commited and closed
    dbConnection.close()

    ## the assert part of this test is done by calling the function; calcTotalInvWeight which uses the inventoryId as a parameter
    # so it stays on the inventory 6 and then it checks the total weight which is the parameters used in the parametrized and added from the fixture;
    # add_itemsForTest
    assert calcTotalInvWeight(inventoryId) == weightTotal


## T06: Calculate occupied inventory slots
def test_calculateSlots():
    inventoryId = 10 #use inventory 10

    dbConnection = get_connection()

    dbConnection.execute("""
    DELETE FROM inventory_item WHERE inventoryId = 10
    """) #delete inventory 10

    #add two items to inventory 10, this is a simple list that uses the inventory id,
    #gives an itemName + quantity as well as 
    items = [
        ("Sword", 1),
        ("Health Potion", 5)
    ]
    for itemName, quantity in items:
        itemId = dbConnection.execute("SELECT itemId FROM item WHERE itemName = ?", (itemName,)).fetchone()[0]

        dbConnection.execute("INSERT INTO inventory_item (inventoryId, itemId, quantity) VALUES (?, ?, ?)", (inventoryId, itemId, quantity))

    dbConnection.commit() #db is commited and closed
    dbConnection.close()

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
def test_reachMaxWeight():
    dbConnection = get_connection() #open db

    ##create a playerId by inserting a player and then retrieving the last insert
    playerId = dbConnection.execute(
        "INSERT INTO player (username, gold) VALUES ('WeightTest', 0)"
    ).lastrowid

    ##create an inventoryId by creating a new inventory
    inventoryId = dbConnection.execute(
        "INSERT INTO inventory (playerId, maxSlots, maxWeight) VALUES (?, 20, 100)",
        (playerId,)).lastrowid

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
        dbConnection = get_connection()

        itemId = dbConnection.execute(
            "SELECT itemId FROM item WHERE itemName = ?",
            (itemName,)
        ).fetchone()[0]

        dbConnection.close()

        assert addItem(inventoryId, itemId, quantity) == True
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
def test_weightQuantities(itemName, quantity, expectedWeight):
    dbConnection = get_connection()

    ##create a player and a new inventory for this test to check the weight quantities are corect when paired with
    ##the parameterized section above
    playerId = dbConnection.execute("""
        INSERT INTO player (username, gold) VALUES ('WeightQuantityTest', 0)"""
    ).lastrowid
    
    inventoryId = dbConnection.execute("""
        INSERT INTO inventory (playerId, maxSlots, maxWeight) VALUES (?, 20, 100)""",(playerId,)
    ).lastrowid

    itemId = dbConnection.execute("""
        SELECT itemId FROM item WHERE itemName = ?""",(itemName,)
    ).fetchone()[0] #retrieve item by its name and only show one result

    dbConnection.commit() #commit and close db
    dbConnection.close()

    ##assert addItem function with the new inventory's id, the items within it and the quantity and make sure it returns
    ##true before calculating the total inventory weight and make sure it matches the expected weight defined in
    ##the parameterized section
    assert addItem(inventoryId, itemId, quantity) == True
    assert calcTotalInvWeight(inventoryId) == expectedWeight

## T15: Check stackability of different item types
@pytest.mark.parametrize("itemId, expected", [
    (1, False),
    (2, True),
    (4, False),
    (5, True),
    (6, True)
])
def test_itemStackability(itemId, expected):
    assert isStackable(itemId) == expected

## T17: Recalculate capacity after removing an item
def test_recalculateCapacity():
    dbConnection = get_connection()

    dbConnection.execute("DELETE FROM inventory_item WHERE inventoryId = 15")
    dbConnection.commit()
    dbConnection.close()

    assert addItem(15, 1, 1) is True
    assert addItem(15, 5, 5) is True

    assert calcTotalInvWeight(15) == 10
    assert calcOccupiedSlots(15) == 2

    removeItem(15, 1, 1)

    assert calcTotalInvWeight(15) == 5
    assert calcOccupiedSlots(15) == 1

    removeItem(15, 5, 1)

    assert calcTotalInvWeight(15) == 4
    assert calcOccupiedSlots(15) == 1