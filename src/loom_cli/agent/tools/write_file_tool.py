from pathlib import Path

def write_file(project_root: Path, file_path: str, file_contents: str = ""):
    full_path = Path(project_root / file_path).resolve()

    with open(full_path, "w") as f:
        f.write(file_contents)

    return f"Successfully wrote {len(file_contents)} characters to file {file_path}."