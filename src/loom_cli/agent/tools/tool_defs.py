read_file_def = {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the text content of the given file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Relative path to the file from the workspace root."
                    },
                },
                "required": ["path"]
            }
        }
    }


# write_file_def = {
#         "type": "function",
#         "function": {
#             "name": "write_file",
#             "description": "Writes the supplied file contents to a given file path. Creates an empty file if no file contents is given.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "file_path": {
#                         "type": "string",
#                         "description": "Relative path to the file from the workspace root (must include file name)."
#                     },
#                     "file_contents": {
#                         "type": "string",
#                         "description": "The content to be written to the file."
#                     },
#                 },
#                 "required": ["file_path"]
#             }
#         }
#     }


write_file_def = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": (
            "Delegates code generation to a separate coder model and writes "
            "the file to disk. The coder cannot see other project files unless "
            "you list them in `source_files`."
            "This tool writes a single file only, it must be called per file."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "context_message": {
                    "type": "string",
                    "description": (
                        "Instructions for what to write, including target "
                        "file names, features, and constraints."
                    ),
                },
                "source_files": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": (
                        "Existing files the coder needs to read for matching "
                        "IDs, classes, imports, or edits."
                        "Pass an empty list when source files are not required."
                    ),
                },
            },
            "required": ["context_message", "source_files"],
        },
    },
}

get_file_tree_def = {
        "type": "function",
        "function": {
            "name": "get_file_tree",
            "description": "Gets the project's file tree, starting from the workspace root.",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        }
    }


run_command_def = {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Runs a given bash command from the workspace root.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "minItems": 1,
                        "description": "Command and arguments as a list of strings, e.g. [\"ls\", \"-la\"]."
                    }
                },
                "required": ["command"]
            }
        }
    }