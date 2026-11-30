from cli.args import parse_args
from providers.ollama_client import get_available_models

from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.shortcuts import choice



def run():
    args = parse_args()
    full_path = args.path.resolve()

    if not full_path.exists():
        print("Path does not exists.")
    else:
        print(f"CWD: {full_path}")
        available_models = get_available_models()
        choices = []
        i = 1
        for model in available_models:
            choices.append((i, model))
            i+=1
        result = choice(
            message="Select your model.",
            options=choices
        )
        print(result)
