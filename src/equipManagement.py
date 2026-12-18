from src.database.connection import get_connection

## Equip an item
def equipItem(inventoryItemId, slot):
    itemSlot, equippedSlots = getEquipmentSlots(inventoryItemId)

    print("Item slot:", itemSlot)
    print("Equipped slots:", equippedSlots)
    print("Compatibility:", itemCompatibility(itemSlot, slot))
    print("Availability:", checkSlotAvailability(equippedSlots, slot))

    ##using the function itemCompatibility to assess whether the item belongs in the hand slots and if it doesnt, returns false
    if not itemCompatibility(itemSlot, slot):
        return False

    ##checks that there is slot availability 
    if not checkSlotAvailability(equippedSlots, slot):
        return False
    
    dbConnection = get_connection()

    try:
        ##inserts into equipment
        dbConnection.execute("""
            INSERT INTO equipment (inventoryItemId, equipmentSlot)
            VALUES (?, ?)
        """, (inventoryItemId, slot))

        dbConnection.commit()
        return True

    finally:
        dbConnection.close()

## Unequip Item
def unequipItem(inventoryItemId):
    dbConnection = get_connection()

    try:
        ##checks that the item is currently equipped
        equippedItem = dbConnection.execute("""
            SELECT equipmentId
            FROM equipment
            WHERE inventoryItemId = ?
        """, (inventoryItemId,)).fetchone()
        
        if equippedItem is None:
            return False
        
        ##removes the item in the equipment table
        dbConnection.execute("""
            DELETE FROM equipment
            WHERE inventoryItemId = ?
        """, (inventoryItemId,))

        dbConnection.commit()
        return True
    finally:
        dbConnection.close()

def itemCompatibility(itemSlot, targetSlot):
    ##checks that the item is a one-handed item and can be equipped into either right/left hand
    if itemSlot in ("RHand", "LHand"):
        return targetSlot in ("RHand", "LHand")

    ##checks if both hands can be used as the target slot for the item
    if itemSlot == "BothHands":
        return targetSlot == "BothHands"

    ##if neither condition can be met, it makes the item incomptaible with the equipment system
    return False


def checkSlotAvailability(equiptedSlots, targetSlot):
    ##checks if both hands are occupied in the equipted slots
    if "BothHands" in equiptedSlots:
        return False

    ##checking that both hands are available for being reserved as the target slot by returning the length of equiptedslots
    if targetSlot == "BothHands":
        return len(equiptedSlots) == 0

    ##returning the target slots is not currentl occupied
    return targetSlot not in equiptedSlots

def getEquipmentSlots(inventoryItemId):
    dbConnection = get_connection()

    try:
        ##using a join query to establish whether the item can be equipped through the item table which stores that information
        itemSlot = dbConnection.execute("""
            SELECT i.equipmentSlot
            FROM inventory_item inv
            JOIN item i ON inv.itemId = i.itemId
            WHERE inv.inventoryItemId = ?
        """, (inventoryItemId,)).fetchone()

        ##checking what inventory the item belongs to and then check all occupied equipment slots
        equippedSlots = dbConnection.execute("""
            SELECT e.equipmentSlot
            FROM equipment e
            JOIN inventory_item inv
            ON e.inventoryItemId = inv.inventoryItemId
            WHERE inv.inventoryId = (
                SELECT inventoryId
                FROM inventory_item
                WHERE inventoryItemId = ?
            )
        """, (inventoryItemId,)).fetchall()

        ##returns the compatibility slot and a list of the occupied slots in the inventory
        return (
            itemSlot[0] if itemSlot else None,
            [row[0] for row in equippedSlots]
        )

    finally:
        dbConnection.close()