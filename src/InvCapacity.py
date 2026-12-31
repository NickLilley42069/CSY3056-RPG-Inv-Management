from src.database.connection import get_connection

##  FR06: Calculate Inventory Weight
def calcTotalInvWeight(inventoryId):
    dbConnection = get_connection()

    ##this query runs to check the total combined weight of all the items within the inventory by its weight and quantity
    totalWeight = dbConnection.execute("""
        SELECT COALESCE(SUM(i.itemWeight * inv.quantity), 0)
        FROM inventory_item inv
        JOIN item i ON inv.itemId = i.itemId
        WHERE inv.inventoryId = ?
    """, (inventoryId,)).fetchone()[0] ##only returns the value so only needs to fetch one value - e.g. the totalWeight

    dbConnection.close()

    return totalWeight

## FR04: Inventory Slots limits

##used in conjunction with inventorySlots to return that the usedSlots are less than the maxSlots
def checkSlots(usedSlots, maxSlots):
    return usedSlots < maxSlots

def inventorySlots(inventoryId):
    dbConnection = get_connection()

    ##checks what the maxSlots in the inventory is
    maxSlots = dbConnection.execute("""
        SELECT maxSlots FROM inventory
        WHERE inventoryId = ?
    """, (inventoryId,)).fetchone()[0]

    dbConnection.close()

    ##using the calcOccupiedSlots function to count how many occupiedSlots are used
    usedSlots = calcOccupiedSlots(inventoryId)

    ##using checkSlots to get the output of the checkslots
    return checkSlots(usedSlots, maxSlots)

def calcOccupiedSlots(inventoryId):
    dbConnection = get_connection()

    ##checks what the count of the inventory is to see what slots are occupied
    occupiedSlots = dbConnection.execute(
        "SELECT COUNT(*) FROM inventory_item WHERE inventoryId = ?",
        (inventoryId,)
    ).fetchone()[0]

    dbConnection.close()

    return occupiedSlots


## FR05: Weight Validations

##used in conjunction with overcumbering to get the weight of items from what there currently is, what is being added and make sure
##it is less than the maxWeight in the inventory
def checkWeight(currentWeight, additionalWeight, maxWeight):

    return currentWeight + additionalWeight <= maxWeight

def overcumbering(inventoryId, itemId, quantity=1):
    dbConnection = get_connection()

    ##using maxWeight to determine what the weight in the inventory is
    maxWeight = dbConnection.execute("""
        SELECT maxWeight from inventory
        WHERE inventoryId = ?
    """, (inventoryId,)).fetchone()[0]

    ##calculates the current weight by using the calcTotalInvWeight function for the inventory
    currentWeight = calcTotalInvWeight(inventoryId)

    ##checks the additional weight with the query and then multiplying it based on the quantity
    additionalWeight = dbConnection.execute("""
        SELECT itemWeight FROM item
        WHERE itemId = ?
    """, (itemId,)).fetchone()[0] * quantity

    dbConnection.close()

    ##returns the weight by calling the checkWeight function
    return checkWeight(currentWeight, additionalWeight, maxWeight)

## FR03: Update Item Quantities - stackable items and validation checking for stacking

##used to determine the current quantity and the additional quantities going to be added
def stackItems(currentQuantity, additionalQuantity):
    return currentQuantity + additionalQuantity

def isStackable(itemId): 
    dbConnection = get_connection()

    ##checks that the item is stackable - this is defining using a Bool datatype to determine this
    stackable = dbConnection.execute("""
        SELECT stackable FROM item
        WHERE itemId = ?
    """, (itemId,)).fetchone()[0]

    dbConnection.close()

    return bool(stackable)

def existingStack(inventoryId, itemId):
    dbConnection = get_connection()

    ##checks the item and its quantity to see if there is an existing stack in the database
    stack = dbConnection.execute("""
        SELECT inventoryItemId, quantity FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventoryId, itemId)).fetchone()

    dbConnection.close()

    return stack