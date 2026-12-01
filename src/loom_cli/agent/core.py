from loom_cli.providers.ollama_client import prompt_ollama_model
from loom_cli.project import Project
from typing import Any, Iterator

def prompt_agent(project: Project, message: dict[str, Any]) -> Iterator[str | list[Any]]:
    model = project.model
    project.append_chat_message(message) # Append letest message to chat historys
    chat_history = project.chat_history
    client = project.client
    client_name = project.client_name

    tools = None

    # TODO: Need to abstract the client away so this function works with all clients and doesnt need to repeat code
    match client_name.lower():
        case "ollama":
            while True:
                tool_calls = []
                assistant_content = ""

                for chunk in prompt_ollama_model(client, model, chat_history, tools):
                    if isinstance(chunk, list):
                        tool_calls.append(chunk)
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
                    # result = execute_tool(call) TODO: dispatch by call.function.name & call.function.arguments
                    result = None
                    project.append_chat_message({
                        "role": "tool",
                        "tool_name": call.function.name,
                        "content": str(result),
                    })