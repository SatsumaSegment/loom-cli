
from typing import Any
import os

class Project:
    def __init__(self, path: str, client: Any, client_name: str, model: str):
        self.path = path
        self.client = client
        self.client_name = client_name
        self.model = model

        system_prompt = os.getenv("SYSTEM_PROMPT", "# Role\nYou are a helpful coding assistant. Your job is to help fulfil the user's request using the available tool and your own knowledge.")
        system_message = {"role": "system", "content": system_prompt}
        self.chat_history = [system_message]


    def append_chat_message(self, message: dict[str, Any]):
        self.chat_history.append(message)