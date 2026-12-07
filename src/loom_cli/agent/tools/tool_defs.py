read_file_def = {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the text content of the given file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path to the file from the workspace root."
                    },
                },
                "required": ["path"]
            }
        }
    }


write_file_def = {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Writes the supplied file contents to a given file path. Creates an empty file if no file contents is given.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Relative path to the file from the workspace root (must include file name)."
                    },
                    "file_contents": {
                        "type": "string",
                        "description": "The content to be written to the file."
                    },
                },
                "required": ["file_path"]
            }
        }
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