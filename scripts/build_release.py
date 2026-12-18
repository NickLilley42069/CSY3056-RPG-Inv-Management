import shutil
from pathlib import Path

##sets the release version
version = "v1"

##creates a directory output
dist = Path("dist")
dist.mkdir(exist_ok=True)

##temporary packaging directory
release = Path("release")

if release.exists():
    shutil.rmtree(release)

release.mkdir()

##copies files and excludes unneeded ones
shutil.copytree(
    "src",
    release / "src",
    ignore=shutil.ignore_patterns(
        "*.db",
        "*.db-*",
        "__pycache__",
        ".pytest_cache",
        "*.pyc"
    )
)

##include the readme file
shutil.copy("README.md", release)

##packaging the release
shutil.make_archive(
    str(dist / f"rpg-inventory-{version}"),
    "zip",
    root_dir=release
)

##remove the temporary directory
shutil.rmtree(release)