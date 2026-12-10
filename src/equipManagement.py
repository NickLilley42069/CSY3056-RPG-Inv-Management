from src.database.connection import get_connection

## Equip an item
def equipItem(equipment, slot, item):
    equipment[slot] = item

def unequipItem(equipment, slot):
    del equipment[slot]

def itemCompatibility(itemSlot, targetSlot):
    if itemSlot in ("RHand", "LHand"):
        return targetSlot in ("RHand", "LHand")

    if itemSlot == "BothHands":
        return targetSlot == "BothHands"

    return False