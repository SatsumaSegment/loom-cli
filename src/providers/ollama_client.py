import ollama


def get_available_models() -> list[str]:
    response = ollama.list()
    models = response.get("models", [])
    return [m.model for m in models]