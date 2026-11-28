## Functions

## Inventory Management

## NOTE: this may change at the time of hand in but originally, these we're simple RED-GREEN stage level functions, this changes with the SQLite database
def add_item(item, inventory):
    inventory = []
    inventory.append(item)
    return inventory

def remove_item(item, inventory):
    inventory.remove(item)
    return inventory

def update_item(item, new_item, inventory):
    position = inventory.index(item)
    inventory[position] = new_item
    return inventory

## Inventory Capacity


## Equipment Management