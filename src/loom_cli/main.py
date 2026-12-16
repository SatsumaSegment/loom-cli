from loom_cli.cli.args import parse_args
from loom_cli.providers.core import get_available_models, get_client
from loom_cli.project import Project
from loom_cli.cli.prompts import multi_choice, get_user_chat_message
from loom_cli.agent.core import prompt_agent
from loom_cli.cli.markdown_renderer import MarkdownRenderer

from prompt_toolkit import HTML, print_formatted_text


printfm = print_formatted_text
renderer = MarkdownRenderer()


def setup() -> Project:
    # TODO: implement project loading (i.e. if some file is saved in the project then use it to load the project settings and automatically get the client and model for the project (need a way to change models too))
    # Get full project path
    args = parse_args()
    full_path = args.workspace.resolve()
    if not full_path.exists():
        raise ValueError("The specified project path does not exist.")

    # Select client & model
    # TODO: Implement more clients
    clients = ["Ollama"]
    client_choice = multi_choice(clients, "Select your client")
    client = get_client(clients[client_choice])

    available_models = get_available_models(client)
    model_choice = multi_choice(available_models, "Select your model")

    return Project(path=full_path, client=client, client_name=clients[client_choice], model=available_models[model_choice])


def run(project: Project):
    while True:
        user_message = get_user_chat_message()

        printfm(HTML(f"\n\n<purple>[{project.model}]</purple>"), flush=True)

        # TODO: Don't use rich live.. the live markdown rendering is not great.. I'm pretty sure I can make a better one specifically for this app.
        accumulated = ""
        line = ""
        for chunk in prompt_agent(project, user_message):
            accumulated += chunk
            parts = chunk.split("\n")
            for index, part in enumerate(parts):
                if part:
                    line += part
                    print(f"\033[2m{part}\033[22m", end="", flush=True)
                if index < len(parts) - 1:
                    renderer.clear_streamed_line(line)
                    renderer.render_line(line)
                    line = ""

        if line:
            renderer.clear_streamed_line(line)
            renderer.render_line(line)
        renderer.flush()

        print("\n\n")



def main():
    project = setup()
    run(project)
