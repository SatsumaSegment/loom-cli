from pathlib import Path


# TODO: definitely need to do some stuff here.. like stop existing files from being overwritten, or prompt the user to accept if it tried to overwrite a file.
# Probably add a secondary coder LLM call for this type of tool.. use a seperate orcestrator model and code writer.
def write_file(project_path: Path, file_path: str, file_contents: str = ""):
    file_path = file_path.lstrip("/")
    full_path = Path(project_path / file_path).resolve()
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(file_contents, encoding="utf-8")

    return f"Successfully wrote {len(file_contents)} characters to file {file_path}."