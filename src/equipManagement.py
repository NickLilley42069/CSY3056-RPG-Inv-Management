from src.database.connection import get_connection

## Equip an item
def equipItem(inventoryItemId, slot):
    itemSlot, equippedSlots = getEquipmentSlots(inventoryItemId)


    if not itemCompatibility(itemSlot, slot):
        return False

    if not checkSlotAvailability(equippedSlots, slot):
        return False
    
    dbConnection = get_connection()

    dbConnection.execute("""
        INSERT INTO equipment (inventoryItemId, equipmentSlot)
        VALUES (?, ?)
    """, (inventoryItemId, slot))

    dbConnection.commit()
    dbConnection.close()

    return True

def unequipItem(inventoryItemId):
    dbConnection = get_connection()

    dbConnection.execute("""
        DELETE FROM equipment
        WHERE inventoryItemId = ?
    """, (inventoryItemId,))

    dbConnection.commit()
    dbConnection.close()

def itemCompatibility(itemSlot, targetSlot):
    if itemSlot in ("RHand", "LHand"):
        return targetSlot in ("RHand", "LHand")

    if itemSlot == "BothHands":
        return targetSlot == "BothHands"

    return False


def checkSlotAvailability(itemSlot, targetSlot):
    if "BothHands" in itemSlot:
        return False

    if targetSlot == "BothHands":
        return len(itemSlot) == 0

    return targetSlot not in itemSlot

def getEquipmentSlots(inventoryItemId):
    dbConnection = get_connection()

    itemSlot = dbConnection.execute("""
        SELECT i.equipmentSlot
        FROM inventory_item inv
        JOIN item i ON inv.itemId = i.itemId
        WHERE inv.inventoryItemId = ?
    """, (inventoryItemId,)).fetchone()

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

    dbConnection.close()

    return (
        itemSlot[0] if itemSlot else None,
        [row[0] for row in equippedSlots]
    )