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