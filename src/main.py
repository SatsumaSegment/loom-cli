from entrypoint import args
from cli.ollama_client import show_models_list

from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.shortcuts import choice



full_path = args.path.resolve()

if not full_path.exists():
    print("Path does not exists.")
else:
    print(f"CWD: {full_path}")
    available_models = show_models_list()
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
