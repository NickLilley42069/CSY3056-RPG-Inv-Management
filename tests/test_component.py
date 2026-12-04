from src.component import add_item, remove_item, update_item

def test_addItem():
    inventory = []
    assert add_item("Sword", inventory) == ["Sword"]

def test_removeItem():
    inventory = ["Sword", "Shield"]
    assert remove_item("Sword", inventory) == ["Shield"]


def test_updateItem():
    inventory = ["Sword", "Shield"]
    assert update_item("Sword", "Long Sword", inventory) == ["Long Sword", "Shield"]

def test_itemDuplication():
    inventory = ["Sword", "Shield"]
    assert update_item("Sword", "Sword", inventory) == ["Sword", "Shield"]