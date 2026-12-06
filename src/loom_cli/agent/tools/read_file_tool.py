from pathlib import Path


# TODO: Add some caps like line limits - maybe from line, to line parameters. Lines could be numbered too which will help with files edits (deleting and adding lines at specific locations). 
# Blacklist of files that cannot be read (maybe this should be in a config file so users can easily edit it. Perhaps the config file can be added via args when launching the app or something)
def read_file(project_path: Path, path: str) -> str:
    file_path = Path(project_path / path).resolve()
    if not file_path.exists():
        return "error: File not found."

    contents = ""
    with open(file_path, "r") as f:
        contents = f.read()

    return contents