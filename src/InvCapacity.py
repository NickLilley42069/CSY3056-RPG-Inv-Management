from src.database.connection import get_connection

## Inventory Capacity

def checkSlots(usedSlots, maxSlots):
    return usedSlots < maxSlots

def inventorySlots(inventory_id):
    dbConnection = get_connection()

    maxSlots = dbConnection.execute("""
        SELECT maxSlots FROM inventory
        WHERE inventoryId = ?          
    """, (inventory_id,)).fetchone()[0]

    usedSlots = dbConnection.execute("""
        SELECT COUNT(*) FROM inventory_item
        WHERE inventoryId = ?          
    """, (inventory_id,)).fetchone()[0]

    dbConnection.close()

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

    currentWeight = dbConnection.execute("""
        SELECT COALESCE(SUM(item.itemWeight * inventory_item.quantity), 0)
        FROM inventory_item
        JOIN item ON inventory_item.itemId = item.itemId
        WHERE inventory_item.inventoryId = ?
    """, (inventory_id,)).fetchone()[0]

    additionalWeight = dbConnection.execute("""
        SELECT itemWeight FROM item
        WHERE itemId = ?
    """, (inventory_id,)).fetchone()[0] * quantity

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