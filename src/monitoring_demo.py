from prometheus_client import start_http_server
from src.invManagement import addItem, removeItem
import time

def simulateInventory():
    inventoryId = 1
    itemId = 2

    while True:
        # Successful inventory operations
        addItem(inventoryId, itemId, 1)
        removeItem(inventoryId, itemId, 1)

        # Invalid inventory operations
        addItem(inventoryId, itemId, 0)
        removeItem(inventoryId, itemId, -1)

        time.sleep(5)

if __name__ == "__main__":
    start_http_server(8765)
    print("Inventory monitoring running on port 8765")
    simulateInventory()