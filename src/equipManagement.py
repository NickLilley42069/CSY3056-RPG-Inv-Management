from src.database.connection import get_connection

## Equip an item
def equipItem(equipment, slot, item):
    equipment[slot] = item

def unequipItem(equipment, slot):
    del equipment[slot]