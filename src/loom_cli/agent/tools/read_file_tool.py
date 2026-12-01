from pathlib import Path


def read_file(path: str) -> str:
    file_path = Path(path).resolve()
    if not file_path.exists():
        return "error: File not found."

    contents = ""
    with open(file_path, "r") as f:
        contents = f.read()

    return contents