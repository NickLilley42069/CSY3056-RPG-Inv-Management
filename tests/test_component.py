from src.component import add_item


## Adding an Item to the 
def test_addItem():
    assert add_item("Sword") == ["Sword"]