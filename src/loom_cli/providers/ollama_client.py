import ollama
from httpx import ConnectError
from loom_cli.providers.exceptions import NoModelsAvailableError, LLMClientNotFoundError


def get_available_models() -> list[str]:
    try:
        response = ollama.list() # Lists all installed ollama models
        models = response.models or []
        if not models:
            raise NoModelsAvailableError("No Ollama models were found. Pull a model with `ollama pull <model_name>`.")
        return [m.model for m in models]
    except ConnectError:
        raise LLMClientNotFoundError("Ollama service is not available. Start the Ollama server with `ollama serve`.")
    except Exception:
        raise Exception