from pathlib import Path
from zipfile import ZipFile

##finds the directory release for packages
dist = Path("dist")

##finds the zip files in the release directory
releaseFiles = list(dist.glob("*.zip"))

##checks that there is a zip been generated
if len(releaseFiles) != 1:
    raise ValueError("Expected exactly one ZIP release")

##gets the release path
release = releaseFiles[0]

##opens in read mode
with ZipFile(release, "r") as archive:
    archiveFiles = archive.namelist()

##chooses the files allowed in the release
requiredFiles = [
    "README.md",
    "src/__init__.py",
    "src/equipManagement.py",
    "src/InvCapacity.py",
    "src/invManagement.py",
    "src/database/connection.py",
    "src/database/db.sql"
]

##makes sure that all files are required that have come from the list above
for file in requiredFiles:
    if file not in archiveFiles:
        raise ValueError(f"Missing required file: {file}")

##choses files that are not allowed in the release
forbiddenFiles = [
    "inventory.db",
    "test_inventory.db",
    "__pycache__",
    ".pytest_cache",
    ".pyc"
]

##makes sure that these files are not in the release
for file in archiveFiles:
    for forbidden in forbiddenFiles:
        if forbidden in file:
            raise ValueError(f"Forbidden file detected: {file}")

print("No forbidden files detected")
print("Release integrity validation passed")