from pathlib import Path
from typing import Any
import ollama
from uuid import uuid4
import json


# TODO: definitely need to do some stuff here.. like stop existing files from being overwritten, or prompt the user to accept if it tried to overwrite a file.
# Probably add a secondary coder LLM call for this type of tool.. use a seperate orcestrator model and code writer.
# Secondary LLM call needs a lot of context to work well.
# def write_file(project_path: Path, file_path: str, file_contents: str = ""):
#     if not file_path or not isinstance(file_path, str):
#         return "error: argument file_path must be a valid string."
#     try:
#         file_path = file_path.lstrip("/")
#         full_path = Path(project_path / file_path).resolve()
#         full_path.parent.mkdir(parents=True, exist_ok=True)
#         full_path.write_text(file_contents, encoding="utf-8")

#         return f"Successfully wrote {len(file_contents)} characters to file {file_path}."
#     except Exception as e:
#         return f"error: could not write to file: {e}."

FILE_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "contents": {"type": "string"},
    },
    "required": ["file_path", "contents"],
    "additionalProperties": False,
}

def write_file(project_path: Path, context_message: str, source_files: list[str] = []):
    try:
        if not context_message or not isinstance(context_message, str):
            return "error: argument context_message must be a valid string."

        user_message = f"# Task\n{context_message}"
        
        if source_files:
            if not isinstance(source_files, list) or not all(isinstance(item, str) for item in source_files):
                return "error: argument source_files must be a valid list of strings."
            user_message += "\n\n# Source Files"
            for file in source_files:
                resolved_file = Path(project_path / file)
                with open(resolved_file, "r") as f:
                    user_message += f"\n\n## {file}\n{f.read()}"

        system_prompt = "Return ONLY a JSON object with keys file_path and contents." # Minimal system prompts like this work well for small coder models.

        response = ollama.chat(
            model="qwen3:latest",
            format=FILE_SCHEMA,
            options={"temperature": 0},
            think=False,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Output a JSON object with keys 'file_path' and 'contents'. "
                        "Put the complete file text in 'contents'."
                    ),
                },
                {"role": "user", "content": user_message},
            ],
        )

        json_response = response["message"]["content"]
        if json_response.startswith("```json"):
            lines = json_response.splitlines()
            json_response = "\n".join(lines[1:-1] if lines and lines[-1].startswith("```") else lines[1:])

        try:
            dict_response = json.loads(json_response)
        except:
            return "error: there was an issue with response formatting, try again." # Not a great solution.

        
        chars_written, path = parse_code_file(project_path, dict_response)

        return f"Successfully wrote {chars_written} characters to file {path}."
 
    except Exception as e:
        return f"error: could not write to file: {e}."


def parse_code_file(project_path: Path, data: dict) -> tuple[int, str]:
    path = data.get("file_path", str(uuid4()))
    contents = data.get("contents", "")
    full_path = Path(project_path / path)
    full_path.write_text(contents, encoding="utf-8")
    return len(contents), full_path

