from src.loom_cli.cli.args import parse_args
from src.loom_cli.providers.ollama_client import get_available_models
from src.loom_cli.project import Project
from src.loom_cli.cli.prompts import multi_choice


def setup() -> Project:
    # Get full project path
    args = parse_args()
    full_path = args.path.resolve()
    if not full_path.exists():
        raise ValueError("The specified project path does not exist.")

    # Select client & model
    # TODO: Implement more clients
    available_models = get_available_models() # Possibly move this function and use the client name as an argument to get available models for given client.
    multi_choice(available_models)




def run(project: Project):
    return


    # else:



def main():
    project = setup()
    run(project)
