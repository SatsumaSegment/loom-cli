from loom_cli.providers.ollama_client import prompt_ollama_model
from loom_cli.project import Project
from typing import Any, Iterator
from loom_cli.agent.tools.tool_register import TOOL_REGISTER
from loom_cli.agent.tools.tool_defs import read_file_def, write_file_def, get_file_tree_def, run_command_def

from prompt_toolkit import print_formatted_text, HTML
from html import escape
from textwrap import indent


def prompt_agent(project: Project, message: dict[str, Any]) -> Iterator[str | list[Any]]:
    # TODO: System Prompt!
    model = project.model
    project.append_chat_message(message) # Append letest message to chat history
    chat_history = project.chat_history
    client = project.client
    client_name = project.client_name

    tools = [
        read_file_def,
        write_file_def,
        get_file_tree_def,
        run_command_def
    ]

    # TODO: Need to abstract the client away so this function works with all clients and doesnt need to repeat code
    match client_name.lower():
        case "ollama":

            while True:
                tool_calls = []
                assistant_content = ""

                for chunk in prompt_ollama_model(client, model, chat_history, tools):
                    if isinstance(chunk, list):
                        tool_calls.extend(chunk)
                    else:
                        assistant_content += chunk
                        yield chunk

                if not tool_calls:
                    if assistant_content:
                        project.append_chat_message({
                            "role": "assistant",
                            "content": assistant_content,
                        })
                    break

                project.append_chat_message({
                    "role": "assistant",
                    "content": assistant_content,
                    "tool_calls": tool_calls,
                })

                for call in tool_calls:
                    fn = TOOL_REGISTER.get(call.function.name)
                    print_formatted_text(HTML(f"<bold>Calling tool: <ansiblue>{call.function.name}</ansiblue> Args: <ansigreen>{call.function.arguments}</ansigreen></bold>"))
                    if fn is None:
                        result = "Tool does not exists."
                    else:
                        result = fn(project.path, **call.function.arguments)
                    print_formatted_text(HTML(f"<italic>Tool call result:\n<darkviolet>{escape(indent(result, '\t'))}</darkviolet></italic>\n"))
                    project.append_chat_message({
                        "role": "tool",
                        "tool_name": call.function.name,
                        "content": str(result),
                    })