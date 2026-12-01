from loom_cli.providers.ollama_client import get_ollama_client, get_ollama_models, prompt_ollama_model
import ollama


def get_client(client_name: str):
    match client_name.lower():
        case "ollama":
            return get_ollama_client()


def get_available_models(client: ollama.Client) -> list[str]:
    match client:
        case ollama.Client():
            return get_ollama_models(client)



def prompt(messages: list[dict[str, str]], client: ollama.Client) -> str:
    match client:
        case ollama.Client():
            return prompt_ollama_model()