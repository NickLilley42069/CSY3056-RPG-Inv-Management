from src.database.connection import get_connection

## Functions

## Inventory Management

def addItem(inventory_id, item_id, quantity=1):
    dbConnection = get_connection()

    dbConnection.execute("""
        INSERT INTO inventory_item
        (inventoryId, itemId, quantity)
        VALUES (?, ?, ?)
    """, (inventory_id, item_id, quantity))

    dbConnection.commit()
    dbConnection.close()

def removeItem(inventory_id, item_id, quantity=1):
    dbConnection = get_connection()

    dbConnection.execute("""
        DELETE FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
    """, (inventory_id, item_id))

    dbConnection.commit()
    dbConnection.close()

def updateItem(inventory_id, item_id, new_item_id):
    dbConnection = get_connection()

    dbConnection.execute("""
        UPDATE inventory_item
        SET itemId = ?
        WHERE inventoryId = ? AND itemId = ?        
    """, (new_item_id, inventory_id, item_id))

    dbConnection.commit()
    dbConnection.close()

## Inventory Capacity

def checkSlots(usedSlots, maxSlots):
    return usedSlots < maxSlots

## Equipment Management