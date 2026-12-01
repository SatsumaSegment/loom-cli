
from typing import Any

class Project:
    def __init__(self, path: str, client: str, model: str):
        self.path = path
        self.client = client
        self.model = model
        self.chat_history = []


    def append_chat_message(self, message: dict[str, Any]):
        self.chat_history.append(message)