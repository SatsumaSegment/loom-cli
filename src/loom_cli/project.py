
from typing import Any

class Project:
    def __init__(self, path: str, client: Any, client_name: str, model: str):
        self.path = path
        self.client_name = client_name
        self.model = model
        self.chat_history = []
        self.client = client


    def append_chat_message(self, message: dict[str, Any]):
        self.chat_history.append(message)