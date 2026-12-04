import pytest

from src.InvCapacity import checkSlots
from src.database.connection import get_connection

## Inventory Capacity

@pytest.mark.parametrize("usedSlots, maxSlots, expected", [
    (4, 5, True),
    (5, 5, False),
    (6, 5, False)
])
def test_slotBoundary(usedSlots, maxSlots, expected):
    assert checkSlots(usedSlots, maxSlots) == expected