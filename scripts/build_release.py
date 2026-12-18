import shutil
from pathlib import Path

version = "v1"

dist = Path("dist")
dist.mkdir(exist_ok=True)

shutil.make_archive(
    str(dist / f"rpg-inventory-{version}"),
    "zip",
    root_dir=".",
    base_dir="src"
)