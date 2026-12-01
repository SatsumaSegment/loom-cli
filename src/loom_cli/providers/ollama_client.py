import ollama
from httpx import ConnectError
from loom_cli.providers.exceptions import NoModelsAvailableError, LLMClientNotFoundError
from typing import Any, Iterator
import os


def get_ollama_client(host: str | None = None, timeout: float | None = None) -> ollama.Client:
    return ollama.Client(host=host, timeout=timeout)



def get_ollama_models(client: ollama.Client) -> list[str]:
    try:
        response = client.list() # Lists all installed ollama models
        models = response.models or []
        if not models:
            raise NoModelsAvailableError("No Ollama models were found. Pull a model with `ollama pull <model_name>`.")
        return [m.model for m in models]
    except ConnectError:
        raise LLMClientNotFoundError("Ollama service is not available. Start the Ollama server with `ollama serve`.")
    except Exception:
        raise Exception


def prompt_ollama_model(client: ollama.Client, model: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None) -> Iterator[str | list[Any]]:
    try:
        num_ctx = int(os.getenv("CONTEXT_TOKENS", 8192))
    except:
        num_ctx = 8192
    stream = client.chat(model=model,
                        messages=messages,
                        tools=tools, 
                        stream=True,
                        options={
                            "num_ctx": num_ctx
                        },
                        keep_alive=-1)

    tool_calls = []

    for chunk in stream:
        if chunk.message.content:
            yield chunk.message.content

        if chunk.message.tool_calls:
            tool_calls.extend(chunk.message.tool_calls)

    if tool_calls:
        yield tool_calls