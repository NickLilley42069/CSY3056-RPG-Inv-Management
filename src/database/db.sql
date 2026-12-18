CREATE TABLE IF NOT EXISTS player (
  playerId INTEGER PRIMARY KEY,
  username VARCHAR(100) NOT NULL,
  gold INTEGER DEFAULT 0
); 

CREATE TABLE IF NOT EXISTS item (
  itemId INTEGER PRIMARY KEY,
  itemName VARCHAR(255) NOT NULL,
  itemType VARCHAR(255) NOT NULL,
  itemWeight REAL,
  itemValue INTEGER,
  stackable BOOLEAN NOT NULL,
  equipmentSlot VARCHAR(9) NULL
); 

CREATE TABLE IF NOT EXISTS inventory (
    inventoryId INTEGER PRIMARY KEY,
    playerId INTEGER UNIQUE,
    maxSlots INTEGER,
    maxWeight REAL,
    FOREIGN KEY (playerId) REFERENCES player(playerId)
);

CREATE TABLE IF NOT EXISTS inventory_item (
    inventoryItemId INTEGER PRIMARY KEY,
    inventoryId INTEGER NOT NULL,
    itemId INTEGER NOT NULL,
    quantity INTEGER,
    FOREIGN KEY (inventoryId) REFERENCES inventory(inventoryId),
    FOREIGN KEY (itemId) REFERENCES item(itemId)
);

CREATE TABLE IF NOT EXISTS equipment (
    equipmentId INTEGER PRIMARY KEY,
    inventoryItemId INTEGER NOT NULL UNIQUE,
    equipmentSlot VARCHAR(9) NOT NULL,
    FOREIGN KEY (inventoryItemId) REFERENCES inventory_item(inventoryItemId)
);

