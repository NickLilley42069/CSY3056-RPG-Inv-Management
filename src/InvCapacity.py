from src.database.connection import get_connection

## Inventory Capacity
def calcTotalInvWeight(inventory_id):
    dbConnection = get_connection()

    totalWeight = dbConnection.execute("""
        SELECT COALESCE(SUM(i.itemWeight * inv.quantity), 0)
        FROM inventory_item inv
        JOIN item i ON inv.itemId = i.itemId
        WHERE inv.inventoryId = ?
    """, (inventory_id,)).fetchone()[0]

    dbConnection.close()

    return totalWeight

def checkSlots(usedSlots, maxSlots):
    return usedSlots < maxSlots

def inventorySlots(inventory_id):
    dbConnection = get_connection()

    maxSlots = dbConnection.execute("""
        SELECT maxSlots FROM inventory
        WHERE inventoryId = ?
    """, (inventory_id,)).fetchone()[0]

    dbConnection.close()

    usedSlots = calcOccupiedSlots(inventory_id)

    return checkSlots(usedSlots, maxSlots)

## Weight Restriction

def checkWeight(currentWeight, additionalWeight, maxWeight):
    return currentWeight + additionalWeight <= maxWeight

def overcumbering(inventory_id, item_id, quantity=1):
    dbConnection = get_connection()

    maxWeight = dbConnection.execute("""
        SELECT maxWeight from inventory
        WHERE inventoryId = ?
    """, (inventory_id,)).fetchone()[0]

    currentWeight = calcTotalInvWeight(inventory_id)

    additionalWeight = dbConnection.execute("""
        SELECT itemWeight FROM item
        WHERE itemId = ?
    """, (item_id,)).fetchone()[0] * quantity

    dbConnection.close()

    return checkWeight(currentWeight, additionalWeight, maxWeight)

## Item Stacking

def stackItems(currentQuantity, additionalQuantity):
    return currentQuantity + additionalQuantity

def isStackable(item_id):
    dbConnection = get_connection()

    stackable = dbConnection.execute("""
        SELECT stackable FROM item
        WHERE itemId = ?
    """, (item_id,)).fetchone()[0]

    dbConnection.close()

    return bool(stackable)

def existingStack(inventory_id, item_id):
    dbConnection = get_connection()

    result = dbConnection.execute("""
        SELECT inventoryItemId, quantity FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventory_id, item_id)).fetchone()

    dbConnection.close()

    return result

def calcOccupiedSlots(inventory_id):
    dbConnection = get_connection()

    occupiedSlots = dbConnection.execute(
        "SELECT COUNT(*) FROM inventory_item WHERE inventoryId = ?",
        (inventory_id,)
    ).fetchone()[0]

    dbConnection.close()

    return occupiedSlots
