import ollama
from src.loom_cli.providers.exceptions import NoModelsAvailableError


def get_available_models() -> list[str]:
    response = ollama.list()
    models = response.get("models", [])
    if not models:
        raise NoModelsAvailableError("No Ollama models were found. Pull a model with `ollama pull <model_name>`.")
    return [m.model for m in models]