from src.database.connection import get_connection
from src.InvCapacity import inventorySlots, overcumbering
from src.InvCapacity import stackItems, isStackable, existingStack

## Inventory Management

def addItem(inventory_id, item_id, quantity=1):

 # Check inventory weight capacity
    if not overcumbering(inventory_id, item_id, quantity):
        return False

    # Check whether the item can be stacked
    if isStackable(item_id):
        stack = existingStack(inventory_id, item_id)

        if stack is not None:
            newQuantity = stackItems(stack[1], quantity)

            dbConnection = get_connection()

            dbConnection.execute("""
                UPDATE inventory_item
                SET quantity = ?
                WHERE inventoryItemId = ?
            """, (newQuantity, stack[0]))

            dbConnection.commit()
            dbConnection.close()

            return True

    # Check inventory slot capacity
    if not inventorySlots(inventory_id):
        return False
    
    dbConnection = get_connection()

    dbConnection.execute("""
        INSERT INTO inventory_item
        (inventoryId, itemId, quantity)
        VALUES (?, ?, ?)
    """, (inventory_id, item_id, quantity))

    dbConnection.commit()
    dbConnection.close()

    return True

def removeItem(inventory_id, item_id, quantity=1):
    dbConnection = get_connection()

    dbConnection.execute("""
        UPDATE inventory_item
        SET quantity = quantity - ?
        WHERE inventoryId = ? AND itemId = ?
    """, (quantity, inventory_id, item_id))

    dbConnection.execute("""
        DELETE FROM inventory_item
        WHERE inventoryId = ? AND itemId = ?
        AND quantity <= 0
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