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