CREATE TABLE player (
  playerId int PRIMARY KEY,
  username varchar(100) NOT NULL,
  gold int DEFAULT 0
); 

CREATE TABLE item (
  itemId int PRIMARY KEY,
  itemName varchar(255) NOT NULL,
  itemType varchar(255) NOT NULL,
  itemWeight real,
  itemValue int,
  stackable BOOLEAN NOT NULL,
  equipmentSlot varchar(9) NULL
); 

CREATE TABLE inventory (
    inventoryId int PRIMARY KEY,
    playerId int FOREIGN KEY,
    maxSlots int,
    maxWeight real
)

CREATE TABLE inventory_item (
    inventoryItemId int PRIMARY KEY,
    inventoryId int FOREIGN KEY,
    itemId int FOREIGN KEY,
    quantity int
)

CREATE TABLE equipment (
    equipmentId int PRIMARY KEY,
    inventoryItemId int FOREIGN KEY,
    equipmentSlot varchar(9) NOT NULL
)