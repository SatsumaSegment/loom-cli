from pathlib import Path


# TODO: Add some caps like line limits - maybe from line, to line parameters. Lines could be numbered too which will help with files edits (deleting and adding lines at specific locations). 
# Blacklist of files that cannot be read (maybe this should be in a config file so users can easily edit it. Perhaps the config file can be added via args when launching the app or something)
def read_file(project_path: Path, file_path: str) -> str:
    if not file_path or not isinstance(file_path, str):
        return "error: argument file_path must be a valid string."
    try:
        file_path = Path(project_path / file_path).resolve()
        if not file_path.exists():
            return "error: File not found."

        contents = ""
        with open(file_path, "r") as f:
            for n, line in enumerate(f, start=1):
                    contents += f"{n}  {line}"

        return contents
    except Exception as e:
        return f"error: there was an error reading the file: {e}."