from pathlib import Path


# TODO: definitely need to do some stuff here.. like stop existing files from being overwritten, or prompt the user to accept if it tried to overwrite a file.
# Probably add a secondary coder LLM call for this type of tool.. use a seperate orcestrator model and code writer.
# Secondary LLM call needs a lot of context to work well.
def write_file(project_path: Path, file_path: str, file_contents: str = ""):
    if not file_path or not isinstance(file_path, str):
        return "error: argument file_path must be a valid string."
    try:
        file_path = file_path.lstrip("/")
        full_path = Path(project_path / file_path).resolve()
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(file_contents, encoding="utf-8")

        return f"Successfully wrote {len(file_contents)} characters to file {file_path}."
    except Exception as e:
        return f"error: could not write to file: {e}."

# import ollama


# def write_file(project_path: Path, file_path: str, instructions: str = "", context: str = "", model: str = "qwen2.5-coder"):
#     file_path = file_path.lstrip("/")
#     full_path = Path(project_path / file_path).resolve()
#     full_path.parent.mkdir(parents=True, exist_ok=True)

#     if not instructions.strip():
#         full_path.write_text("", encoding="utf-8")
#         return f"Successfully wrote 0 characters to file {file_path}."

#     existing = ""
#     if full_path.exists() and full_path.is_file():
#         existing = full_path.read_text(encoding="utf-8")

#     prompt = f"File: {file_path}\nInstructions: {instructions}"
#     if context:
#         prompt += f"\n\nContext:\n{context}"
#     if existing:
#         prompt += f"\n\nExisting file contents:\n{existing}"

#     response = ollama.chat(
#         model=model,
#         messages=[
#             {
#                 "role": "system",
#                 "content": "You are a coding assistant. Output ONLY the raw file contents with no markdown code fences or extra text.",
#             },
#             {"role": "user", "content": prompt},
#         ],
#     )

#     code = response["message"]["content"]
#     if code.startswith("```"):
#         lines = code.splitlines()
#         code = "\n".join(lines[1:-1] if lines and lines[-1].startswith("```") else lines[1:])

#     full_path.write_text(code, encoding="utf-8")
#     return f"Successfully wrote {len(code)} characters to file {file_path}."