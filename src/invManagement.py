from src.database.connection import get_connection
from src.InvCapacity import inventorySlots, overcumbering
from src.InvCapacity import stackItems, isStackable, existingStack

##FR01: Add an Item
def addItem(inventoryId, itemId, quantity=1):

    ##checks the quantity and the weight restrictions
    if quantity <= 0:
        return False

    if not overcumbering(inventoryId, itemId, quantity):
        return False

    ##sets the stack to none so it can be tested in an if statement to determine if this item is stackable stack
    stack = None

    if isStackable(itemId):
        stack = existingStack(inventoryId, itemId)

    ##makes sure if there is no slots in the inventory than the item wont be added
    if stack is not None and not inventorySlots(inventoryId):
        return False

   ##opens the db
    dbConnection = get_connection()

    ##checks that if there is a stack, instead of making a new slot in the inventory for the item, it instead stacks up
    ##and increases the quantity by running an update query
    if stack is not None:
        inventoryItemId, currentQuantity = stack
        newQuantity = stackItems(currentQuantity, quantity)

        dbConnection.execute("""
            UPDATE inventory_item
            SET quantity = ?
            WHERE inventoryItemId = ?
        """, (newQuantity, inventoryItemId))

    ##if there is no stack in the inventory, then it simply inserts into the inventory
    else:
        dbConnection.execute("""
            INSERT INTO inventory_item
            (inventoryId, itemId, quantity)
            VALUES (?, ?, ?)
        """, (inventoryId, itemId, quantity))

    dbConnection.commit()
    dbConnection.close()

    return True

##FR02: Remove an Item
def removeItem(inventoryId, itemId, quantity=1):
    dbConnection = get_connection()

    try:
        result = dbConnection.execute("""
            SELECT inventoryItemId, quantity
            FROM inventory_item
            WHERE inventoryId = ? AND itemId = ?        
        """, (inventoryId, itemId)).fetchone()
        
        if result is None:
            return False

        inventoryItemId, currentQuantity = result

        if quantity <= 0 or quantity > currentQuantity:
            return False

        remainingQuantity = currentQuantity - quantity

        if remainingQuantity == 0:
            dbConnection.execute("""
                DELETE FROM inventory_item
                WHERE inventoryItemId = ?
            """, (inventoryItemId,))

        else:
            dbConnection.execute("""
                UPDATE inventory_item
                SET quantity = ?
                WHERE inventoryItemId = ?
            """, (remainingQuantity, inventoryItemId))
        dbConnection.commit()
        return True

    finally:
        dbConnection.close()

##FR03: Update an Item
def updateItem(inventoryId, itemId, newItemId):
    dbConnection = get_connection()

    dbConnection.execute("""
        UPDATE inventory_item
        SET itemId = ?
        WHERE inventoryId = ? AND itemId = ?        
    """, (newItemId, inventoryId, itemId))

    dbConnection.commit()
    dbConnection.close()