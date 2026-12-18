from src.database.connection import get_connection
from src.InvCapacity import inventorySlots, overcumbering
from src.InvCapacity import stackItems, isStackable, existingStack, calcTotalInvWeight

##this import is used for prometheus monitoring
from src.monitoring import inventoryFunctions, functionFails, errors, duration


##FR01: Add an Item
@duration.labels(functions="addItem").time()
def addItem(inventoryId, itemId, quantity=1):
    inventoryFunctions.labels(functions="addItem").inc()
    ##checks that there is no quantity of this item in the inventory
    if quantity <= 0:
        ##added this for prometheus monitoring to check the quantity
        functionFails.labels(
            functions="addItem",
            reason="invalidQuantity"
        ).inc()
        return False

    ##checks that the players inventory is not exceeding the weight if it is to add this item in
    if not overcumbering(inventoryId, itemId, quantity):
        ##prometheus monitoring label to see if the reason for failure is maxWeight
        functionFails.labels(
            functions="addItem",
            reason="maxWeight"
        ).inc()
        return False

    ##this would be overwritten when the if statement checks that there is an item in the database but for now its purely used
    ##to define the variable stack 
    stack = None

    ##checks if the item exists in the inventory and redefining the stack variable to the function existingStack
    ##within the inventory when accessing this item
    if isStackable(itemId):
        stack = existingStack(inventoryId, itemId)

    ##checks that if there is no stack that it can be placed into another slot in the players inventory slots using the inventorySlots function
    if stack is not None and not inventorySlots(inventoryId):
        return False

    ##opens the db
    dbConnection = get_connection()

    try:
        ##checks that if there is a current stack than it increases the quantity on the current stack
        if stack is not None:
            ##prometheus monitoring to check if the reason for failure is reached maxSlots
            functionFails.labels(
                functions="addItem",
                reason="maxSlots"
            ).inc()
            inventoryItemId, currentQuantity = stack
            newQuantity = stackItems(currentQuantity, quantity)

            ##instead of creating a new item, it simply increases quantity rather than creating a new item
            dbConnection.execute("""
                UPDATE inventory_item
                SET quantity = ?
                WHERE inventoryItemId = ?
            """, (newQuantity, inventoryItemId))

        ##if there is no stack in the inventory, then it simply inserts the item into the inventory
        else:
            dbConnection.execute("""
                INSERT INTO inventory_item
                (inventoryId, itemId, quantity)
                VALUES (?, ?, ?)
            """, (inventoryId, itemId, quantity))

 

        ##commits to the database so it is saved and by using the return True - its to indicate that the function has been successful and changes
        ##changes have been saved to the db
        dbConnection.commit()
        return True

    ##exception in place for prometheus to monitor where this function will fail
    except Exception:
            errors.labels(functions="addItem").inc()
            raise
    ##using a try block will ensure regardless that the db is closed
    finally:
        dbConnection.close()

##FR02: Remove an Item
@duration.labels(functions="removeItem").time()
def removeItem(inventoryId, itemId, quantity=1):
    inventoryFunctions.labels(functions="removeItem").inc()
    dbConnection = get_connection()

    try:
        ##retrieves the item (with the quantity) from the inventory_item table when it matches with the inventory id and the item id
        ##it fetches one record
        item = dbConnection.execute("""
            SELECT inventoryItemId, quantity
            FROM inventory_item
            WHERE inventoryId = ? AND itemId = ?        
        """, (inventoryId, itemId)).fetchone()

        ##if the item is not there than it returns false
        if item is None:
            functionFails.labels(
                functions="removeItem",
                reason="noItem"
            ).inc()
            return False

        ##the returned value of the item and its quantities are passed into inventoryItemId and currentQuantity
        inventoryItemId, currentQuantity = item

        ##checks that the quantity is not 0 and its not greater than whats currently stored in the inventory or db
        if quantity <= 0 or quantity > currentQuantity:
            functionFails.labels(
                functions="removeItem",
                reason="invalidQuantity"
            ).inc()
            return False

        ##calculates the remaining quantity by subtracting quantity from current quantity to see what remains afterwards
        remainingQuantity = currentQuantity - quantity

        ##if there is no remaining quantity than the delete insert runs to remove this insert from the database, which would
        ##be the same as removing the item from the inventory
        if remainingQuantity == 0:
            dbConnection.execute("""
                DELETE FROM inventory_item
                WHERE inventoryItemId = ?
            """, (inventoryItemId,))

        ##if there is a remaining quantity than it updates to be the value of what remains rather than deleting the entire insert
        ##and needing to re-insert into the db
        else:
            dbConnection.execute("""
                UPDATE inventory_item
                SET quantity = ?
                WHERE inventoryItemId = ?
            """, (remainingQuantity, inventoryItemId))
        dbConnection.commit()
        return True

    ##for prometheus monitoring to raise an exception for this function if it fails at the points related to functionFails
    except Exception:
        errors.labels(functions="removeItem").inc()
        raise

    ##by using a try-catch it ensures that the database will close regardless of if items are removed or not
    finally:
        dbConnection.close()

##FR03: Update an Item
def updateItem(inventoryItemId, newItemId):
    inventoryFunctions.labels(functions="updateItem").inc()
    dbConnection = get_connection()

    try:
        ##retrives the item with the quantity to see if it exists currently
        select = dbConnection.execute("""
            SELECT inventoryId, itemId, quantity
            FROM inventory_item
            WHERE inventoryItemId = ?
        """, (inventoryItemId,)).fetchone()

        ##if there is no current item, nothing happens
        if select is None:
            return False

        ##if there is an item than its passed into inventoryId, currentItemId and currentQuantity so be reselected from
        inventoryId, currentItemId, currentQuantity = select

        ##checks that this item does exist by checking the current weight and if it can be stacked
        updatedItem = dbConnection.execute("""
            SELECT itemWeight, stackable
            FROM item
            WHERE itemId = ?
        """, (newItemId,)).fetchone()

        ##if there is no item then it returns false
        if updatedItem is None:
            functionFails.labels(
                functions="updateItem",
                reason="noItem"
            ).inc()
            return False

        ##if there is an item than it can be referenced as newWeight and newStackable
        newWeight, newStackable = updatedItem

        ##checks that the current items weight is over 1 and is not a newStackable and if it is, it returns false
        if currentQuantity > 1 and not newStackable:
            functionFails.labels(
                functions="updateItem",
                reason="invalidQuantity"
            ).inc()
            return False
        
        ##checks the current items weight
        currentWeight = dbConnection.execute("""
            SELECT itemWeight
            FROM item
            WHERE itemId = ?
        """, (currentItemId,)).fetchone()[0]

        ##checks the maximum weight allowed in the inventory
        maxWeight = dbConnection.execute("""
            SELECT maxWeight
            FROM inventory
            WHERE inventoryId = ?
        """, (inventoryId,)).fetchone()[0]

        ##using calcTotalInvWeight, it calculates the weight in the inventory before moving into updatedweight
        totalWeight = calcTotalInvWeight(inventoryId)

        ##updated weight calculates that totalWeight - (currentWeight * currentQuantity) + (newWeight * currentQuantity)
        ##this is because the currentWeight of the item could be 15 but if there is 3 quantities (45), it needs to tally against what the item
        ##will weigh after the update so if its going to weigh an extra 30 because theres 2 quantities. Passing it into the variable updatedWeight
        ##makes this calculation easier
        updatedWeight = (totalWeight - (currentWeight * currentQuantity) + (newWeight * currentQuantity))

        ##checks that the updated weight (lets say 75) is not exceeding the max weight which could be 100 but if it does than it stops and prevents
        ##the update going forwards
        if updatedWeight > maxWeight:
            functionFails.labels(
                functions="updateItem",
                reason="maxWeight"
            ).inc()
            return False

        ##a select query to check what item is currently selected via the equipment table
        equippedItem = dbConnection.execute("""
            SELECT equipmentId
            FROM equipment
            WHERE inventoryItemId = ?
        """, (inventoryItemId,)).fetchone()

        ##prevents the replacement of an item that is currently equipped
        if equippedItem is not None:
            return False

        ##This is finally where the update happens, this is when the inventory_item table runs the update query to allow the newItemId to be accepted
        ##this is after it has run through the checks of equipment validation, weight restrictions and checking for stackability
        dbConnection.execute("""
            UPDATE inventory_item
            SET itemId = ?
            WHERE inventoryItemId = ?
        """, (newItemId, inventoryItemId))

        ##once the update has been ran, it commits to the db and returns True to verify success
        dbConnection.commit()
        return True

    ##used for prometheus logging to identify where the function has failed
    except Exception:
        errors.labels(functions="updateItem").inc()
        raise

    ## Ensures the database connection is closed
    finally:
        dbConnection.close()