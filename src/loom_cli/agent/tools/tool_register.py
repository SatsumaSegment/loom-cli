from loom_cli.agent.tools.read_file_tool import read_file
from loom_cli.agent.tools.write_file_tool import write_file
from loom_cli.agent.tools.get_file_tree import get_file_tree
from loom_cli.agent.tools.run_command_tool import run_command


TOOL_REGISTER = {
    "read_file": read_file,
    "write_file": write_file,
    "get_file_tree": get_file_tree,
    "run_command": run_command,
}